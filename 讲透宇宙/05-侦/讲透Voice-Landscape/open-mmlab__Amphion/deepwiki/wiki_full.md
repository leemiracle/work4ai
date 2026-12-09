# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Amphion toolkit, covering its purpose, supported tasks, system architecture, and key components. For detailed information about specific subsystems, refer to:
- System architecture details: [System Architecture](#1.1)
- Installation procedures: [Installation and Setup](#1.2)
- Data preparation: [Data Preparation](#2)
- Specific generation tasks: [Text-to-Speech](#3), [Voice Conversion](#4), [Singing Voice Conversion](#5)
- Training infrastructure: [Training](#7)
- Inference procedures: [Inference](#8)
- Evaluation framework: [Evaluation and Metrics](#9)

Sources: [README.md:1-23]()

## What is Amphion?

**Amphion** (/æmˈfaɪən/) is an open-source toolkit for Audio, Music, and Speech Generation developed to support reproducible research and assist researchers and engineers in the field of audio generation. The toolkit emphasizes both implementation quality and educational value through comprehensive visualizations of model architectures.

**North-Star Objective**: Offer a platform for studying the conversion of any inputs into audio.

Amphion is licensed under the MIT License, making it free for both research and commercial applications.

Sources: [README.md:21-23](), [README.md:189-191]()

## Supported Generation Tasks

Amphion supports the following audio generation tasks:

| Task | Status | Description | Key Models |
|------|--------|-------------|------------|
| **TTS** (Text-to-Speech) | ⛳ Supported | Converting text to natural speech | FastSpeech2, VITS, VALL-E, NaturalSpeech2, Jets, MaskGCT, Vevo-TTS |
| **VC** (Voice Conversion) | ⛳ Supported | Converting voice timbre while preserving content | Vevo-Timbre, Vevo-Voice, FACodec, Noro |
| **AC** (Accent Conversion) | ⛳ Supported | Converting speech accent in zero-shot manner | Vevo-Style |
| **SVC** (Singing Voice Conversion) | ⛳ Supported | Converting singing voice timbre | DiffComoSVC, Vevo1.5, MultipleContentsSVC |
| **TTA** (Text-to-Audio) | ⛳ Supported | Generating audio from text descriptions | AudioLDM-style (AUDIT) |
| **SVS** (Singing Voice Synthesis) | 👨‍💻 Developing | Synthesizing singing voice from text/score | - |
| **TTM** (Text-to-Music) | 👨‍💻 Developing | Generating music from text descriptions | - |

Sources: [README.md:23-32](), [README.md:55-93]()

## High-Level System Architecture

The following diagram illustrates Amphion's modular architecture and the relationships between major components:

```mermaid
graph TB
    subgraph User["User Interface"]
        Scripts["Training/Inference Scripts<br/>bins/tts/, bins/svc/, bins/vc/"]
        Configs["Configuration System<br/>exp_config.json files"]
        CLI["Command Line Tools<br/>preprocess.py, train.py, inference.py"]
    end
    
    subgraph CoreTasks["Core Generation Tasks"]
        TTS["TTS Models<br/>models/tts/*<br/>FastSpeech2, VITS, VALLE<br/>MaskGCT, NaturalSpeech2"]
        VC["VC Models<br/>models/vc/*<br/>Vevo, FACodec, Noro"]
        SVC["SVC Models<br/>models/svc/*<br/>DiffComoSVC, Vevo1.5"]
        TTA["TTA Models<br/>egs/tta/<br/>AudioLDM-style"]
    end
    
    subgraph DataInfra["Data Infrastructure"]
        Emilia["Emilia Dataset<br/>215.6k hours, 6 languages"]
        EmiliaPipe["Emilia-Pipe<br/>preprocessors/Emilia/<br/>6-stage preprocessing"]
        Features["Feature Extraction<br/>processors/acoustic_extractor.py<br/>processors/audio_features_extractor.py"]
        Datasets["Dataset Classes<br/>models/base/base_dataset.py<br/>TTSDataset, SVCDataset"]
    end
    
    subgraph Support["Supporting Systems"]
        Codecs["Neural Codecs<br/>models/codec/<br/>DualCodec, FACodec"]
        Vocoders["Vocoders<br/>models/vocoder/<br/>BigVGAN, HiFi-GAN, Vocos"]
        Metrics["Evaluation Metrics<br/>egs/metrics/<br/>F0, MCD, PESQ, WER"]
        Viz["Visualization<br/>egs/visualization/<br/>SingVisio"]
    end
    
    subgraph Training["Training Infrastructure"]
        Trainers["Trainer Classes<br/>models/base/base_trainer.py<br/>TTSTrainer, VALLETrainer"]
        Optimizers["Optimizers & Schedulers<br/>models/base/optimizer.py<br/>ScaledAdam, Eden"]
        Accelerator["HF Accelerate<br/>Distributed training support"]
    end
    
    CLI --> Configs
    Scripts --> Trainers
    Scripts --> CoreTasks
    
    EmiliaPipe --> Emilia
    Emilia --> Features
    Features --> Datasets
    
    Datasets --> Trainers
    Configs --> Trainers
    
    Codecs --> CoreTasks
    CoreTasks --> Vocoders
    
    Trainers --> CoreTasks
    Optimizers --> Trainers
    Accelerator --> Trainers
    
    Vocoders --> Metrics
    CoreTasks --> Metrics
    CoreTasks -.-> Viz
    
    style CoreTasks fill:#f9f9f9
    style DataInfra fill:#f9f9f9
    style Support fill:#f9f9f9
    style Training fill:#f9f9f9
```

**Amphion System Architecture**: This diagram shows how the major components interact. User scripts and configurations drive the training and inference processes. Core generation tasks consume data from the data infrastructure, utilize supporting systems (codecs, vocoders), and are orchestrated by the training infrastructure. Evaluation metrics and visualization tools provide feedback on generated outputs.

Sources: [README.md:23-125]()

## Core Components

### 1. Core Generation Tasks

Amphion implements state-of-the-art models across multiple generation tasks. The models are organized in task-specific directories:

**Text-to-Speech** (`models/tts/` and `egs/tts/`):
- **FastSpeech2**: Non-autoregressive architecture with duration prediction
- **VITS**: End-to-end VAE with adversarial learning, direct waveform generation
- **VALL-E**: Zero-shot codec language model with AR + NAR stages
- **NaturalSpeech2**: Latent diffusion model for natural-sounding voices
- **Jets**: Joint training of FastSpeech2 and HiFi-GAN with alignment
- **MaskGCT**: Fully non-autoregressive, mask-and-predict, no alignment needed
- **Vevo-TTS**: Zero-shot with controllable timbre and style (AR + Flow-matching)

**Voice Conversion** (`models/vc/`):
- **Vevo-Timbre**: Style-preserved timbre conversion
- **Vevo-Voice**: Style-converted full voice conversion
- **FACodec**: Attribute factorization with subspace decomposition
- **Noro**: Noise-robust zero-shot voice conversion

**Singing Voice Conversion** (`models/svc/`):
- **DiffComoSVC**: Consistency distillation for 1-step sampling
- **Vevo1.5**: Unified speech and singing voice modeling
- **MultipleContentsSVC**: Multiple content features with diffusion

Sources: [README.md:55-88]()

### 2. Data Infrastructure

The data infrastructure enables large-scale speech generation through comprehensive dataset support and preprocessing pipelines:

```mermaid
graph LR
    subgraph RawData["Raw Data Sources"]
        InWild["In-the-wild Audio<br/>Video platforms"]
        Public["Public Datasets<br/>LibriTTS, LJSpeech<br/>M4Singer, Opencpop"]
    end
    
    subgraph Processing["Emilia-Pipe Processing"]
        Step0["Step0: Standardization<br/>preprocessors/Emilia/standardization.py"]
        Step1["Step1: Source Separation<br/>preprocessors/Emilia/source_separation.py"]
        Step2["Step2: Diarization<br/>preprocessors/Emilia/speaker_diarization.py"]
        Step3["Step3: VAD Segmentation<br/>preprocessors/Emilia/vad_segmentation.py"]
        Step4["Step4: ASR<br/>preprocessors/Emilia/asr_transcription.py"]
        Step5["Step5: Filtering<br/>preprocessors/Emilia/filtering.py"]
    end
    
    subgraph Output["Processed Data"]
        Emilia["Emilia Dataset<br/>215.6k hours<br/>6 languages"]
        Metadata["Metadata Files<br/>train.json, valid.json"]
    end
    
    subgraph Features["Feature Extraction"]
        AcousticExt["processors/acoustic_extractor.py<br/>Mel, F0, Energy, Duration"]
        ContentExt["processors/audio_features_extractor.py<br/>Whisper, ContentVec, WeNet"]
    end
    
    InWild --> Step0
    Public --> Metadata
    
    Step0 --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Emilia
    
    Emilia --> Metadata
    Metadata --> AcousticExt
    Metadata --> ContentExt
    
    AcousticExt --> ProcessedFeatures["Processed Features<br/>processed_dir/"]
    ContentExt --> ProcessedFeatures
```

**Data Processing Pipeline**: Shows the flow from raw audio sources through the Emilia-Pipe preprocessing stages to processed features ready for model training.

**Emilia Dataset**: The largest open-source multilingual speech generation dataset
- **Size**: 215.6k hours (101.7k Emilia + 113.9k Emilia-YODAS)
- **Languages**: English (139k hrs), Chinese (50.3k hrs), German (7.2k hrs), French (8.8k hrs), Japanese (2.8k hrs), Korean (7.5k hrs)
- **Sources**: In-the-wild speech from video platforms and podcasts
- **License**: CC BY-NC 4.0 (Emilia), CC BY 4.0 (Emilia-YODAS)

**Emilia-Pipe**: First open-source preprocessing pipeline for in-the-wild speech data
- Transforms raw audio to high-quality training data with annotations
- Six-stage pipeline: standardization → source separation → diarization → VAD → ASR → filtering
- Processes one hour of audio in just a few minutes

Sources: [preprocessors/Emilia/README.md:1-61](), [preprocessors/Emilia/README.md:20-37]()

### 3. Supporting Systems

#### Neural Audio Codecs

Located in `models/codec/`, these components convert continuous audio to discrete tokens:

| Codec | Frame Rate | Vocabulary | Purpose |
|-------|-----------|------------|---------|
| **DualCodec** | 12.5/25Hz | Semantic: 16384<br/>Acoustic: 8-12 quantizers | Semantically-enhanced discrete tokens for efficient speech generation |
| **FACodec** | Variable | Multiple subspaces | Attribute factorization (content, prosody, timbre) for zero-shot VC |

Sources: [README.md:77-79]()

#### Vocoders

Located in `models/vocoder/` and `egs/vocoder/`, vocoders synthesize high-quality waveforms:

| Vocoder Type | Models | Implementation |
|--------------|--------|----------------|
| **GAN-based** | MelGAN, HiFi-GAN, NSF-HiFiGAN, BigVGAN, APNet | `models/vocoder/gan/` |
| **Flow-based** | WaveGlow | `models/vocoder/flow/` |
| **Diffusion-based** | Diffwave | `models/vocoder/diffusion/` |
| **Auto-regressive** | WaveNet, WaveRNN | `models/vocoder/autoregressive/` |

Sources: [README.md:94-101]()

#### Evaluation Metrics

Located in `egs/metrics/`, Amphion provides comprehensive objective evaluation:

| Metric Category | Metrics | Implementation |
|----------------|---------|----------------|
| **F0 Modeling** | F0 Pearson Coefficients, F0 RMSE, V/UV F1 | `egs/metrics/f0_metrics.py` |
| **Energy Modeling** | Energy RMSE, Energy Pearson Coefficients | `egs/metrics/energy_metrics.py` |
| **Intelligibility** | WER, CER (via Whisper) | `egs/metrics/intelligibility.py` |
| **Spectrogram Distortion** | FAD, MCD, MSTFT, PESQ, STOI | `egs/metrics/spectrogram_metrics.py` |
| **Speaker Similarity** | Cosine similarity (RawNet3, WavLM, Resemblyzer) | `egs/metrics/similarity.py` |

Sources: [README.md:103-113]()

#### Visualization Tools

Located in `egs/visualization/`, currently featuring **SingVisio**: an interactive D3.js-based web interface for analyzing diffusion-based singing voice conversion models. SingVisio provides step-wise diffusion process visualization and metric trend analysis.

Sources: [README.md:120-124]()

### 4. Training Infrastructure

The training infrastructure provides robust, scalable model training capabilities:

**Trainer Classes** (`models/base/`):
- `BaseTrainer`: Abstract base class with training loop, checkpointing, logging
- `TTSTrainer`: Specialized for TTS models
- `VALLETrainer`: Multi-stage training for codec language models
- Task-specific trainers in respective model directories

**Key Features**:
- **Distributed Training**: HuggingFace Accelerate support for multi-GPU training
- **Dynamic Batching**: Efficient batch construction in `TTSDataset`, `SVCDataset`
- **Flexible Optimization**: Multiple optimizers (ScaledAdam, Eve, AdamW) and schedulers (Eden, Noam, Cosine) in `models/base/optimizer.py`
- **Checkpoint Management**: Automatic saving, resuming, and best model tracking
- **TensorBoard Logging**: Real-time training metric visualization
- **Configuration System**: JSON-based hierarchical configuration with experiment management

Sources: [README.md:160-171]()

## Development Workflow

The typical development workflow in Amphion follows these stages:

```mermaid
graph TD
    Setup["1. Environment Setup<br/>conda create -n amphion<br/>sh env.sh"]
    DataPrep["2. Data Preparation<br/>bins/tts/preprocess.py<br/>Extract features to processed_dir/"]
    Config["3. Configuration<br/>Create/modify exp_config.json<br/>Set model, data, training params"]
    Train["4. Training<br/>bins/tts/train.py<br/>Output: log_dir/checkpoints/"]
    Infer["5. Inference<br/>bins/tts/inference.py<br/>Output: generated audio files"]
    Eval["6. Evaluation<br/>bins/calc_metrics.py<br/>Output: result.json"]
    
    Setup --> DataPrep
    DataPrep --> Config
    Config --> Train
    Train --> Infer
    Infer --> Eval
    Eval -.->|Iterate| Config
    
    Train -.->|Resume/Finetune| Train
```

**Standard Development Workflow**: Developers start with environment setup, prepare data through preprocessing and feature extraction, configure experiments via JSON files, train models with automatic checkpointing, perform inference on test data, and evaluate results with comprehensive metrics.

### Workflow Details by Stage

**Stage 1: Environment Setup**
- Clone repository from `https://github.com/open-mmlab/Amphion`
- Install via conda + `env.sh` or use Docker image `realamphion/amphion`

**Stage 2: Data Preparation**
- Preprocess raw datasets using task-specific scripts (`bins/tts/preprocess.py`, `bins/svc/preprocess.py`)
- Extract acoustic features (mel-spectrogram, F0, energy, duration)
- Extract content features (Whisper, ContentVec, WeNet)
- Store features in `processed_dir/<dataset>/` directories

**Stage 3: Configuration**
- Create/modify JSON configuration files (`exp_config.json`)
- Specify model architecture, dataset paths, training hyperparameters
- Configure optimizer, scheduler, batch size, distributed training settings

**Stage 4: Training**
- Launch training with `bins/tts/train.py` or `bins/svc/train.py`
- Distributed training supported via HuggingFace Accelerate
- Checkpoints saved to `log_dir/<exp_name>/checkpoint/`
- TensorBoard logs for monitoring training metrics

**Stage 5: Inference**
- Load trained checkpoints
- Run inference with `bins/tts/inference.py` or `bins/svc/inference.py`
- Support for single utterance, batch processing, and Gradio web UI
- Generated audio saved to `output_dir/`

**Stage 6: Evaluation**
- Calculate objective metrics with `bins/calc_metrics.py`
- Compare against ground truth or baseline systems
- Results saved to `result.json`

Sources: [README.md:127-171]()

## Installation Overview

Amphion can be installed through two methods:

### Method 1: Setup Installer (Conda)

```bash
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion

# Create conda environment
conda create --name amphion python=3.9.15
conda activate amphion

# Install dependencies
sh env.sh
```

### Method 2: Docker Image

Requirements: Docker, NVIDIA Driver, NVIDIA Container Toolkit, CUDA

```bash
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion

# Pull and run Docker container
docker pull realamphion/amphion
docker run --runtime=nvidia --gpus all -it -v .:/app realamphion/amphion
```

For detailed installation instructions and troubleshooting, see [Installation and Setup](#1.2).

Sources: [README.md:127-157]()

## Getting Started

After installation, explore Amphion through task-specific documentation:

| Task | Documentation | Quick Start Script |
|------|--------------|-------------------|
| Text-to-Speech | `egs/tts/README.md` | `bins/tts/inference.py` |
| Voice Conversion | `models/vc/vevo/README.md` | `models/vc/vevo/infer_vevo.py` |
| Accent Conversion | `models/vc/vevo/README.md` | `models/vc/vevo/infer_vevo.py` |
| Singing Voice Conversion | `egs/svc/README.md` | `bins/svc/inference.py` |
| Text-to-Audio | `egs/tta/README.md` | `egs/tta/inference.py` |
| Vocoder Training | `egs/vocoder/README.md` | `egs/vocoder/train.py` |
| Evaluation | `egs/metrics/README.md` | `bins/calc_metrics.py` |
| Visualization | `egs/visualization/README.md` | `egs/visualization/SingVisio/` |

The toolkit emphasizes:
- **Reproducibility**: Configuration-driven experiments with version control
- **Scalability**: Multi-GPU distributed training support
- **Modularity**: Reusable components across different tasks
- **Extensibility**: Clear interfaces for adding new models and features
- **Educational Value**: Visualization tools and comprehensive documentation

Sources: [README.md:160-171]()

## Key File and Directory Structure

The following table maps major system components to their code locations:

| Component | Path | Description |
|-----------|------|-------------|
| **TTS Models** | `models/tts/` | Model implementations (FastSpeech2, VITS, VALL-E, etc.) |
| **VC Models** | `models/vc/` | Voice conversion models (Vevo family, FACodec, Noro) |
| **SVC Models** | `models/svc/` | Singing voice conversion models (DiffComoSVC, Vevo1.5) |
| **Neural Codecs** | `models/codec/` | DualCodec, FACodec implementations |
| **Vocoders** | `models/vocoder/` | Vocoder model implementations |
| **Base Classes** | `models/base/` | `BaseTrainer`, `BaseDataset`, `BaseModel` |
| **Feature Extraction** | `processors/` | `acoustic_extractor.py`, `audio_features_extractor.py` |
| **Emilia Pipeline** | `preprocessors/Emilia/` | Six-stage preprocessing pipeline |
| **Training Scripts** | `bins/tts/train.py`, `bins/svc/train.py` | Main training entry points |
| **Inference Scripts** | `bins/tts/inference.py`, `bins/svc/inference.py` | Main inference entry points |
| **Evaluation** | `egs/metrics/` | Comprehensive evaluation metrics |
| **Visualization** | `egs/visualization/` | SingVisio and other tools |
| **Configurations** | `egs/tts/*.json`, `egs/svc/*.json` | Experiment configuration files |

Sources: [README.md:1-212]()

## Research and Citations

Amphion has been accepted at major conferences:
- **IEEE SLT 2024**: Amphion toolkit, Emilia dataset, DSFF-SVC
- **ICLR 2025**: MaskGCT, Vevo
- **ICASSP 2024**: Multi-Scale Constant-Q Transform Discriminator
- **Computers & Graphics**: SingVisio

When using Amphion, please cite the relevant papers as detailed in the repository documentation.

Sources: [README.md:194-211]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/README.md](egs/tts/README.md)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the Amphion toolkit, explaining how the major subsystems are organized and how they interact to support audio, music, and speech generation tasks. It provides a structural overview of the codebase organization, the relationships between components, and the data flow through the system.

For specific task implementations (TTS, VC, SVC), see sections [3](#3), [4](#4), and [5](#5). For data preparation details, see [2](#2). For training and inference workflows, see [7](#7) and [8](#8).

**Sources:** [README.md:1-211](), [preprocessors/Emilia/README.md:1-206](), [egs/tts/README.md:1-14]()

## High-Level Architecture

Amphion is organized into four primary architectural layers that work together to support end-to-end audio generation workflows:

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        TTS["Text-to-Speech<br/>egs/tts/"]
        VC["Voice Conversion<br/>models/vc/"]
        SVC["Singing Voice Conversion<br/>egs/svc/"]
        TTA["Text-to-Audio<br/>egs/tta/"]
    end
    
    subgraph ModelLayer["Model Layer"]
        TTSModels["TTS Models<br/>models/tts/maskgct/<br/>models/tts/valle/<br/>models/tts/vits/"]
        VCModels["VC Models<br/>models/vc/vevo/<br/>models/vc/facodec/"]
        SVCModels["SVC Models<br/>models/svc/vevosing/<br/>models/svc/diffusion/"]
        Codecs["Neural Codecs<br/>models/codec/dualcodec/<br/>models/codec/ns3_codec/"]
    end
    
    subgraph InfrastructureLayer["Infrastructure Layer"]
        Trainers["Training Components<br/>models/base/base_trainer.py<br/>models/tts/base/tts_trainer.py<br/>models/tts/valle/valle_trainer.py"]
        Datasets["Dataset Loaders<br/>models/base/base_dataset.py<br/>models/tts/base/tts_dataset.py<br/>models/base/emilia_dataset.py"]
        Vocoders["Vocoders<br/>models/vocoders/"]
        Metrics["Evaluation Metrics<br/>egs/metrics/"]
    end
    
    subgraph DataLayer["Data Layer"]
        Emilia["Emilia Dataset<br/>preprocessors/Emilia/"]
        Features["Feature Extraction<br/>processors/acoustic_extractor.py<br/>processors/audio_features_extractor.py"]
        Config["Configuration System<br/>JSON-based configs<br/>egs/*/exp_config.json"]
    end
    
    ApplicationLayer --> ModelLayer
    ModelLayer --> InfrastructureLayer
    InfrastructureLayer --> DataLayer
    
    TTSModels -.->|uses| Codecs
    VCModels -.->|uses| Codecs
    SVCModels -.->|uses| Codecs
    
    TTSModels -->|generates mel| Vocoders
    VCModels -->|generates mel| Vocoders
    SVCModels -->|generates mel| Vocoders
    
    Vocoders -->|produces audio| Metrics
    
    Trainers -->|load data| Datasets
    Datasets -->|read features| Features
    Features -->|process| Emilia
    
    Config -->|configure| Trainers
    Config -->|configure| Datasets
```

**Diagram 1: Four-Layer Architecture of Amphion**

The architecture consists of:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application Layer** | Task-specific entry points and recipes | `egs/tts/`, `egs/svc/`, `egs/tta/`, `models/vc/` |
| **Model Layer** | Core generation model implementations | `models/tts/`, `models/svc/`, `models/vc/`, `models/codec/` |
| **Infrastructure Layer** | Training, evaluation, and synthesis components | `models/base/`, `models/vocoders/`, `egs/metrics/` |
| **Data Layer** | Data preprocessing, feature extraction, configuration | `preprocessors/`, `processors/`, JSON configs |

**Sources:** [README.md:21-34](), [README.md:55-125]()

## Directory Structure and Module Organization

The codebase follows a hierarchical organization that separates concerns by functionality:

```
Amphion/
├── egs/                          # Example recipes and entry points
│   ├── tts/                      # TTS training/inference scripts
│   ├── svc/                      # SVC training/inference scripts
│   ├── tta/                      # TTA training/inference scripts
│   ├── vocoder/                  # Vocoder training scripts
│   ├── metrics/                  # Evaluation metric calculators
│   └── visualization/            # Visualization tools (SingVisio)
├── models/                       # Model implementations
│   ├── base/                     # Base classes (trainers, datasets)
│   ├── tts/                      # TTS model architectures
│   │   ├── maskgct/              # MaskGCT implementation
│   │   ├── valle/                # VALL-E implementation
│   │   ├── vits/                 # VITS implementation
│   │   └── naturalspeech2/       # NaturalSpeech2 implementation
│   ├── vc/                       # Voice conversion models
│   │   ├── vevo/                 # Vevo family (Timbre, Voice, Style)
│   │   └── facodec/              # FACodec implementation
│   ├── svc/                      # Singing voice conversion models
│   │   ├── vevosing/             # Vevo1.5 unified speech/singing
│   │   └── diffusion/            # Diffusion-based SVC (DiffComoSVC)
│   ├── codec/                    # Neural audio codecs
│   │   ├── dualcodec/            # DualCodec (12.5/25Hz)
│   │   └── ns3_codec/            # FACodec from NaturalSpeech3
│   └── vocoders/                 # Vocoder implementations
│       ├── bigvgan/              # BigVGAN
│       ├── hifigan/              # HiFi-GAN
│       └── vocos/                # Vocos
├── preprocessors/                # Data preprocessing pipelines
│   └── Emilia/                   # Emilia-Pipe preprocessing
├── processors/                   # Feature extraction utilities
│   ├── acoustic_extractor.py     # Mel, F0, energy extraction
│   └── audio_features_extractor.py  # Content features (Whisper, etc.)
└── bins/                         # Command-line executables
    ├── tts/                      # TTS preprocess/train/inference
    ├── svc/                      # SVC preprocess/train/inference
    └── calc_metrics.py           # Metric calculation script
```

**Sources:** [README.md:1-211](), [egs/tts/README.md:1-14](), [models/svc/vevosing/README.md:1-288]()

## Core Generation Pipeline Architecture

The following diagram illustrates how data flows through the generation pipeline, showing actual class names and file paths:

```mermaid
graph LR
    subgraph Input["Input Stage"]
        RawInput["Text / Audio Input"]
        PhoneExtract["Text Processing<br/>text_to_phone()"]
        AudioLoad["Audio Loading<br/>load_wav()"]
    end
    
    subgraph FeatureExtraction["Feature Extraction<br/>processors/"]
        AcousticExt["AcousticExtractor<br/>acoustic_extractor.py<br/>extract_mel()<br/>extract_pitch()<br/>extract_energy()"]
        ContentExt["ContentExtractor<br/>audio_features_extractor.py<br/>WhisperModel<br/>ContentvecModel<br/>WenetModel"]
    end
    
    subgraph Tokenization["Neural Tokenization<br/>models/codec/"]
        DualCodec["DualCodec<br/>dualcodec/<br/>SemanticEncoder<br/>AcousticEncoder<br/>12.5Hz / 25Hz"]
        VevoTokenizer["Vevo Tokenizers<br/>ContentTokenizer (vocab=32)<br/>ContentStyleTokenizer (vocab=8192)"]
    end
    
    subgraph Generation["Generation Models"]
        ARModel["AR Transformer<br/>T2SLlama (780M)<br/>Text → Semantic codes<br/>forward_one_step()"]
        FMModel["Flow-matching Transformer<br/>DiffLlama (350M)<br/>Semantic → Mel<br/>forward()"]
        DiffModel["Diffusion Model<br/>DiffWaveNetSVC<br/>compute_loss()<br/>denoise_fn()"]
    end
    
    subgraph Synthesis["Audio Synthesis<br/>models/vocoders/"]
        BigVGAN["BigVGAN<br/>bigvgan/<br/>Generator.forward()"]
        HiFiGAN["HiFiGAN<br/>hifigan/<br/>Generator.forward()"]
        Vocos["Vocos<br/>vocos/<br/>decode()"]
    end
    
    subgraph Output["Output Stage"]
        AudioOut["Audio Waveform<br/>*.wav"]
        Evaluation["Evaluation<br/>egs/metrics/<br/>calc_metrics.py"]
    end
    
    RawInput --> PhoneExtract
    RawInput --> AudioLoad
    
    PhoneExtract --> ARModel
    AudioLoad --> AcousticExt
    AudioLoad --> ContentExt
    
    AcousticExt --> DualCodec
    AcousticExt --> DiffModel
    ContentExt --> VevoTokenizer
    
    DualCodec --> ARModel
    VevoTokenizer --> ARModel
    
    ARModel --> FMModel
    ARModel --> DiffModel
    
    FMModel --> BigVGAN
    FMModel --> Vocos
    DiffModel --> HiFiGAN
    DiffModel --> NSFHiFiGAN["NSF-HiFiGAN"]
    
    BigVGAN --> AudioOut
    HiFiGAN --> AudioOut
    Vocos --> AudioOut
    NSFHiFiGAN --> AudioOut
    
    AudioOut --> Evaluation
```

**Diagram 2: Generation Pipeline with Code Entity Mapping**

### Key Pipeline Components

| Component | File Path | Key Classes/Functions |
|-----------|-----------|----------------------|
| **Acoustic Features** | `processors/acoustic_extractor.py` | `extract_mel()`, `extract_pitch()`, `extract_energy()` |
| **Content Features** | `processors/audio_features_extractor.py` | `WhisperModel`, `ContentvecModel`, `WenetModel` |
| **DualCodec** | `models/codec/dualcodec/` | `SemanticEncoder`, `AcousticEncoder` |
| **Vevo Tokenizers** | `models/vc/vevo/` | `ContentTokenizer`, `ContentStyleTokenizer` |
| **AR Transformer** | `models/vc/vevo/` or `models/svc/vevosing/` | `T2SLlama`, `forward_one_step()` |
| **FM Transformer** | `models/vc/vevo/` or `models/svc/vevosing/` | `DiffLlama`, `forward()` |
| **Diffusion Models** | `models/svc/diffusion/` | `DiffWaveNetSVC`, `compute_loss()`, `denoise_fn()` |
| **Vocoders** | `models/vocoders/` | `Generator.forward()`, `decode()` |

**Sources:** [README.md:94-102](), [models/svc/vevosing/README.md:10-26]()

## Training Infrastructure Architecture

The training system is built on a hierarchy of base classes and specialized trainers:

```mermaid
graph TB
    subgraph BaseClasses["Base Classes<br/>models/base/"]
        BaseTrainer["BaseTrainer<br/>base_trainer.py<br/>_train_epoch()<br/>_valid_epoch()<br/>_save_checkpoint()"]
        BaseDataset["BaseDataset<br/>base_dataset.py<br/>__getitem__()<br/>__len__()"]
    end
    
    subgraph SpecializedTrainers["Specialized Trainers<br/>models/tts/base/ & models/tts/valle/"]
        TTSTrainer["TTSTrainer<br/>tts_trainer.py<br/>Inherits BaseTrainer<br/>_train_step()"]
        VALLETrainer["VALLETrainer<br/>valle_trainer.py<br/>Multi-stage AR+NAR<br/>_train_ar()<br/>_train_nar()"]
    end
    
    subgraph SpecializedDatasets["Specialized Datasets"]
        TTSDataset["TTSDataset<br/>tts_dataset.py<br/>Dynamic batching<br/>collate_fn()"]
        EmiliaDataset["EmiliaDataset<br/>emilia_dataset.py<br/>Streaming loader<br/>get_metadata()"]
    end
    
    subgraph TrainingComponents["Training Components"]
        Optimizers["Optimizers<br/>ScaledAdam<br/>Eve<br/>AdamW"]
        Schedulers["Schedulers<br/>Eden<br/>Noam<br/>Cosine"]
        Accelerator["HF Accelerate<br/>Multi-GPU<br/>Distributed training"]
    end
    
    subgraph ConfigSystem["Configuration System"]
        ConfigJSON["exp_config.json<br/>Hierarchical config<br/>Model params<br/>Training params<br/>Data params"]
    end
    
    BaseTrainer --> TTSTrainer
    BaseTrainer --> VALLETrainer
    BaseDataset --> TTSDataset
    BaseDataset --> EmiliaDataset
    
    TTSTrainer --> Optimizers
    TTSTrainer --> Schedulers
    TTSTrainer --> Accelerator
    VALLETrainer --> Optimizers
    VALLETrainer --> Schedulers
    VALLETrainer --> Accelerator
    
    TTSTrainer -.->|loads| TTSDataset
    VALLETrainer -.->|loads| EmiliaDataset
    
    ConfigJSON -->|configures| TTSTrainer
    ConfigJSON -->|configures| VALLETrainer
    ConfigJSON -->|configures| TTSDataset
    ConfigJSON -->|configures| EmiliaDataset
```

**Diagram 3: Training Infrastructure Class Hierarchy**

### Training Script Entry Points

Training workflows are initiated through standardized scripts in the `bins/` directory:

| Task | Preprocessing | Training | Inference |
|------|--------------|----------|-----------|
| **TTS** | `bins/tts/preprocess.py` | `bins/tts/train.py` | `bins/tts/inference.py` |
| **SVC** | `bins/svc/preprocess.py` | `bins/svc/train.py` | `bins/svc/inference.py` |
| **TTA** | `bins/tta/preprocess.py` | `bins/tta/train.py` | `bins/tta/inference.py` |

Each training script:
1. Loads configuration from `exp_config.json`
2. Instantiates appropriate `Trainer` subclass
3. Creates dataset loaders with dynamic batching
4. Configures distributed training via HuggingFace Accelerate
5. Executes training loop with checkpoint management
6. Logs metrics to TensorBoard

**Sources:** [README.md:127-158](), [models/svc/vevosing/README.md:139-256]()

## Data Processing Architecture

The data processing pipeline transforms raw audio into model-ready features through a multi-stage process:

```mermaid
graph TD
    subgraph RawData["Raw Data Sources"]
        InTheWild["In-the-wild Audio<br/>Video platforms<br/>Podcasts"]
        Public["Public Datasets<br/>LibriTTS, LJSpeech<br/>M4Singer, Opencpop"]
    end
    
    subgraph EmiliaPipe["Emilia-Pipe Pipeline<br/>preprocessors/Emilia/"]
        Step0["Step 0: Standardization<br/>standardize.py<br/>24kHz, 16-bit, mono"]
        Step1["Step 1: Source Separation<br/>separate.py<br/>UVR-MDX-NET"]
        Step2["Step 2: Speaker Diarization<br/>diarize.py<br/>pyannote/speaker-diarization-3.1"]
        Step3["Step 3: VAD Segmentation<br/>segment.py<br/>Silero VAD<br/>3-30s segments"]
        Step4["Step 4: ASR<br/>transcribe.py<br/>WhisperX batched"]
        Step5["Step 5: Filtering<br/>filter.py<br/>DNSMOS P.835"]
    end
    
    subgraph ProcessedOutput["Processed Output"]
        MetadataJSON["Metadata JSON<br/>train.json, valid.json<br/>{Path, Duration, Text, Language}"]
        AudioSegments["Audio Segments<br/>*.mp3 files<br/>3-30s single-speaker"]
    end
    
    subgraph FeatureStorage["Feature Storage<br/>processed_dir/"]
        MelFeatures["Mel Spectrogram<br/>mel/*.npy"]
        F0Features["F0/Pitch<br/>f0/*.npy"]
        EnergyFeatures["Energy<br/>energy/*.npy"]
        PhoneFeatures["Phonemes<br/>phone/*.npy"]
        ContentFeatures["Content Features<br/>whisper/*.npy<br/>contentvec/*.npy"]
        Statistics["Statistics<br/>pitch_statistics.json<br/>mel_min_max.npy"]
    end
    
    InTheWild --> Step0
    Public --> MetadataJSON
    
    Step0 --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> MetadataJSON
    Step5 --> AudioSegments
    
    MetadataJSON --> MelFeatures
    MetadataJSON --> F0Features
    MetadataJSON --> EnergyFeatures
    MetadataJSON --> PhoneFeatures
    MetadataJSON --> ContentFeatures
    
    MelFeatures --> Statistics
    F0Features --> Statistics
    EnergyFeatures --> Statistics
```

**Diagram 4: Data Processing Pipeline Architecture**

### Emilia-Pipe Implementation Details

| Stage | Script | External Dependency | Output |
|-------|--------|---------------------|--------|
| **Step 0: Standardization** | `standardize.py` | FFmpeg | 24kHz mono audio |
| **Step 1: Source Separation** | `separate.py` | UVR-MDX-NET-Inst_HQ_3 | Audio without BGM |
| **Step 2: Diarization** | `diarize.py` | pyannote/speaker-diarization-3.1 | Speaker segments |
| **Step 3: VAD Segmentation** | `segment.py` | Silero VAD | 3-30s segments |
| **Step 4: ASR** | `transcribe.py` | WhisperX + faster-whisper | Transcriptions |
| **Step 5: Filtering** | `filter.py` | DNSMOS P.835 | Quality-filtered data |

The Emilia dataset produced by this pipeline contains:
- **215.6k hours** of speech (101.7k Emilia + 113.9k Emilia-YODAS)
- **6 languages**: English, Chinese, German, French, Japanese, Korean
- **Metadata format**: JSON with `Path`, `Duration`, `Text`, `Language` fields

**Sources:** [preprocessors/Emilia/README.md:52-61](), [preprocessors/Emilia/README.md:20-38](), [preprocessors/Emilia/README.md:82-123]()

## Model Architecture Patterns

Amphion implements several architectural patterns that are reused across different generation tasks:

### Two-Stage Generation Pattern

Many models use a two-stage approach separating semantic and acoustic modeling:

| Model Family | Stage 1: Semantic | Stage 2: Acoustic | Shared Component |
|--------------|-------------------|-------------------|------------------|
| **VALL-E** | AR Transformer (Text→Codes) | NAR Transformer (Code refinement) | DualCodec tokens |
| **Vevo** | AR T2SLlama (Text→Content-Style) | FM DiffLlama (Codes→Mel) | Content/Content-Style Tokenizers |
| **MaskGCT** | T2S Transformer (Text→Semantic) | S2A Transformer (Semantic→Acoustic) | Mask-and-predict mechanism |
| **Vevo1.5** | AR with Prosody (Phone→Content-Style) | FM (Content-Style→Mel) | Prosody + Content-Style Tokenizers |

### Tokenizer Hierarchy

Different tokenizers operate at different abstraction levels:

```
High-level (coarse) → Low-level (fine)
├── Content Tokenizer (vocab=32, 12.5Hz)              # Text-like content
├── Prosody Tokenizer (vocab=512, 6.25Hz)             # Melody contour
├── Content-Style Tokenizer (vocab=8192, 12.5Hz)      # Content + style
├── Semantic Tokenizer (vocab=16384, 12.5Hz)          # W2V-BERT based
└── Acoustic Tokenizer (8-12 RVQ levels, 25Hz)        # Acoustic details
```

Each tokenizer is implemented as a VQ-VAE with different codebook sizes and frame rates.

**Sources:** [README.md:56-68](), [models/svc/vevosing/README.md:10-26]()

## Supporting Systems Integration

### Vocoder Layer

All generation paths converge on a unified vocoder layer for final waveform synthesis:

| Vocoder | Type | File Path | Key Method |
|---------|------|-----------|------------|
| **BigVGAN** | GAN-based | `models/vocoders/bigvgan/` | `Generator.forward()` |
| **HiFi-GAN** | GAN-based | `models/vocoders/hifigan/` | `Generator.forward()` |
| **NSF-HiFiGAN** | GAN + source-filter | `models/vocoders/nsfhifigan/` | `Generator.forward()` |
| **Vocos** | Unified speech/singing | `models/vocoders/vocos/` | `decode()` |
| **WaveGlow** | Flow-based | `models/vocoders/waveglow/` | `infer()` |
| **Diffwave** | Diffusion-based | `models/vocoders/diffwave/` | `denoise()` |

Vocoders accept mel-spectrograms and produce audio waveforms. They can be mixed and matched with different generation models.

### Evaluation Metrics System

The evaluation system is organized by metric category in `egs/metrics/`:

| Category | Metrics | Pretrained Model | Script |
|----------|---------|------------------|--------|
| **F0 Modeling** | F0 Pearson Coeff, F0 RMSE, V/UV F1 | - | `pitch_metric.py` |
| **Energy Modeling** | Energy RMSE, Energy Pearson Coeff | - | `energy_metric.py` |
| **Intelligibility** | WER, CER | Whisper | `intelligibility_metric.py` |
| **Spectrogram** | MCD, PESQ, FAD, STOI | BERT (for FAD) | `spectrogram_metric.py` |
| **Speaker Similarity** | Cosine similarity | RawNet3, WavLM, Resemblyzer | `similarity_metric.py` |

Metrics are calculated via `bins/calc_metrics.py`, which loads ground truth and generated audio, computes all requested metrics, and outputs `result.json`.

**Sources:** [README.md:94-114]()

## Configuration System

Amphion uses a hierarchical JSON-based configuration system. Each task has an `exp_config.json` that specifies:

```json
{
  "base_config": "config/base.json",
  "model_type": "VALL_E",
  "dataset": ["emilia"],
  "preprocess": {
    "extract_mel": true,
    "extract_pitch": true,
    "extract_energy": true,
    "extract_whisper_feature": true
  },
  "model": {
    "n_layers": 12,
    "n_heads": 16,
    "d_model": 1024
  },
  "train": {
    "batch_size": 32,
    "num_epochs": 100,
    "optimizer": "ScaledAdam",
    "scheduler": "Eden"
  }
}
```

Configuration files support:
- **Inheritance**: Base configs can be extended
- **Task-specific overrides**: Each model can override parameters
- **Path management**: Automatic path resolution for datasets and checkpoints
- **Distributed training**: GPU/accelerator configuration

**Sources:** [preprocessors/Emilia/README.md:82-123](), [models/svc/vevosing/README.md:150-208]()

## Extension Points

The architecture provides several extension points for adding new models or capabilities:

### Adding a New TTS Model

1. Implement model in `models/tts/<model_name>/`
2. Create trainer subclass inheriting from `TTSTrainer` in `models/tts/base/tts_trainer.py`
3. Add dataset preparation logic to `TTSDataset` in `models/tts/base/tts_dataset.py`
4. Create recipe in `egs/tts/<model_name>/`
5. Add configuration file `exp_config.json`

### Adding a New Vocoder

1. Implement vocoder in `models/vocoders/<vocoder_name>/`
2. Ensure interface provides `forward()` or `decode()` method accepting mel-spectrogram
3. Register vocoder in vocoder registry
4. Add training recipe in `egs/vocoder/<vocoder_name>/`

### Adding a New Evaluation Metric

1. Implement metric calculator in `egs/metrics/<metric_name>_metric.py`
2. Add metric to `bins/calc_metrics.py` registry
3. Specify required pretrained models in configuration
4. Document metric in evaluation README

**Sources:** [README.md:173-174](), [egs/tts/README.md:1-14]()

## Docker Deployment Architecture

Amphion provides containerized deployment via Docker:

```
Docker Image: realamphion/amphion
├── Base: pytorch/pytorch:2.2.2-cuda11.8-cudnn8-devel
├── Python environment with all dependencies
├── Pre-configured CUDA and cuDNN
└── Mount points for datasets via -v flag
```

Example deployment:
```bash
docker pull realamphion/amphion
docker run --runtime=nvidia --gpus all -it -v .:/app realamphion/amphion
```

The Docker image includes all necessary dependencies from `env.sh` and supports GPU-accelerated training and inference.

**Sources:** [README.md:145-158](), [models/codec/dualcodec/Dockerfile:1-18]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/README.md](egs/tts/README.md)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



This document provides detailed instructions for installing and configuring the Amphion toolkit. It covers system prerequisites, installation methods, environment setup, and verification steps to prepare your development environment for audio, music, and speech generation tasks.

For information about the overall system architecture, see [System Architecture](#1.1). For data preparation workflows after installation, see [Data Preparation](#2).

## Prerequisites

Before installing Amphion, ensure your system meets the following requirements:

### System Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating System** | Linux (Ubuntu/Debian, RedHat/CentOS/Fedora) |
| **Python Version** | 3.9.15 or 3.10 |
| **CUDA** | 11.8 or compatible version |
| **GPU** | NVIDIA GPU with CUDA support (required for training) |
| **Storage** | Varies by task (Emilia dataset requires substantial space) |
| **Git** | For cloning repository |

### External System Dependencies

The `espeak-ng` package is required for text-to-phoneme conversion via the `phonemizer` library. Installation varies by distribution:

```bash
# Debian-based (Ubuntu, Mint)
sudo apt-get install espeak-ng

# RedHat-based (CentOS, Fedora)
sudo yum install espeak-ng
```

**Sources:** [models/svc/vevosing/README.md:69-76](), [README.md:127-158]()

## Installation Methods

Amphion supports two primary installation methods: a conda-based setup installer and a Docker image. Choose based on your deployment requirements and familiarity with each approach.

### Installation Method Overview

```mermaid
graph TB
    Start["Installation Start"]
    
    subgraph Prerequisites["Prerequisites Check"]
        SysDeps["System Dependencies<br/>espeak-ng, git"]
        HWCheck["Hardware Check<br/>NVIDIA GPU, CUDA"]
    end
    
    subgraph Method1["Method 1: Conda Setup"]
        Clone1["git clone<br/>open-mmlab/Amphion"]
        CondaEnv["conda create<br/>--name amphion<br/>python=3.9.15"]
        EnvSh["sh env.sh<br/>(Install packages)"]
        Activate1["conda activate amphion"]
    end
    
    subgraph Method2["Method 2: Docker"]
        Clone2["git clone<br/>open-mmlab/Amphion"]
        DockerPull["docker pull<br/>realamphion/amphion"]
        DockerRun["docker run<br/>--runtime=nvidia<br/>--gpus all"]
    end
    
    Verify["Environment Verification"]
    Ready["Ready for Use"]
    
    Start --> SysDeps
    Start --> HWCheck
    
    SysDeps --> Clone1
    SysDeps --> Clone2
    HWCheck --> Clone1
    HWCheck --> Clone2
    
    Clone1 --> CondaEnv
    CondaEnv --> EnvSh
    EnvSh --> Activate1
    Activate1 --> Verify
    
    Clone2 --> DockerPull
    DockerPull --> DockerRun
    DockerRun --> Verify
    
    Verify --> Ready
```

**Sources:** [README.md:127-158]()

### Method 1: Setup Installer (Conda + env.sh)

This method provides fine-grained control over the Python environment and dependencies.

#### Step 1: Clone Repository

```bash
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion
```

#### Step 2: Create Conda Environment

```bash
conda create --name amphion python=3.9.15
conda activate amphion
```

The environment name `amphion` is used throughout the repository's documentation and scripts. Python 3.9.15 is the officially tested version, though 3.10 is also supported for certain models (e.g., Vevo family).

#### Step 3: Install Python Dependencies

```bash
sh env.sh
```

The [env.sh]() script installs all required Python packages, including:
- PyTorch and related CUDA libraries
- Audio processing libraries (librosa, soundfile, etc.)
- Model-specific dependencies
- Training infrastructure (HuggingFace Accelerate, etc.)

**Sources:** [README.md:131-143](), [models/svc/vevosing/README.md:79-85]()

### Method 2: Docker Image

Docker provides an isolated, reproducible environment with all dependencies pre-configured.

#### Step 1: Install Docker Components

Ensure the following are installed:
- [Docker](https://docs.docker.com/get-docker/)
- [NVIDIA Driver](https://www.nvidia.com/download/index.aspx)
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)
- [CUDA](https://developer.nvidia.com/cuda-downloads)

#### Step 2: Clone Repository and Run Container

```bash
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion

docker pull realamphion/amphion
docker run --runtime=nvidia --gpus all -it -v .:/app realamphion/amphion
```

#### Docker Volume Mounting

The `-v .:/app` argument mounts the current directory into the container at `/app`. This is essential for:
- Accessing local datasets
- Persisting trained models
- Sharing configuration files

For dataset-specific mounting, refer to the dataset documentation. Large datasets like Emilia require explicit volume configuration.

**Example Docker configuration for DualCodec:**

The DualCodec model provides a specialized Dockerfile configuration:

```dockerfile
FROM pytorch/pytorch:2.2.2-cuda11.8-cudnn8-devel
ENV VENV_NAME="tts"
# ... environment configuration ...
RUN pip install dualcodec[tts]
```

**Sources:** [README.md:145-157](), [models/codec/dualcodec/Dockerfile:1-18]()

## Environment Configuration Structure

```mermaid
graph LR
    subgraph Repository["Amphion Repository Root"]
        EnvSh["env.sh<br/>(Main dependency installer)"]
        
        subgraph Configs["Configuration Files"]
            TaskConfigs["egs/*/exp_config.json<br/>(Task-specific configs)"]
            EmiliaConfig["preprocessors/Emilia/config.json<br/>(Emilia-Pipe config)"]
        end
        
        subgraph TaskEnvs["Task-Specific Requirements"]
            VevoReq["models/vc/vevo/requirements.txt"]
            CocoReq["egs/codec/coco/*.json"]
        end
    end
    
    subgraph RuntimeEnv["Runtime Environment"]
        CondaEnv["conda environment<br/>(amphion/vevo/AudioPipeline)"]
        PyPkgs["Python packages<br/>(torch, librosa, etc.)"]
        ExtModels["External pretrained models<br/>(W2V-BERT, Whisper, etc.)"]
    end
    
    EnvSh --> PyPkgs
    TaskConfigs --> CondaEnv
    VevoReq --> PyPkgs
    
    PyPkgs --> CondaEnv
    ExtModels -.->|"Downloaded on first run"| CondaEnv
```

**Sources:** [README.md:142](), [models/svc/vevosing/README.md:84](), [preprocessors/Emilia/README.md:62-79]()

## Task-Specific Environment Setup

Different tasks within Amphion may require additional dependencies or specialized environments. The following table summarizes task-specific requirements:

| Task | Environment Name | Python Version | Additional Dependencies | Configuration File |
|------|------------------|----------------|------------------------|-------------------|
| **General TTS/SVC** | `amphion` | 3.9.15 | Standard via `env.sh` | N/A |
| **Vevo Family (VC/TTS)** | `vevo` | 3.10 | `espeak-ng`, Vevo requirements | [models/vc/vevo/requirements.txt]() |
| **Emilia Preprocessing** | `AudioPipeline` | 3.9 | UVR-MDX-NET, DNSMOS models | [preprocessors/Emilia/config.json]() |
| **DualCodec** | `tts` (Docker) | N/A | `dualcodec[tts]` package | [models/codec/dualcodec/Dockerfile]() |

### Vevo Family Setup

The Vevo models (Vevo-Voice, Vevo-Timbre, Vevo-Style, Vevo1.5) require a dedicated environment:

```bash
conda create -n vevo python=3.10
conda activate vevo
pip install -r models/vc/vevo/requirements.txt
```

**Sources:** [models/svc/vevosing/README.md:79-85]()

### Emilia Preprocessing Pipeline Setup

The Emilia-Pipe requires additional pretrained models:

1. **Download Required Models:**
   - [UVR-MDX-NET-Inst_3.onnx](https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/UVR-MDX-NET-Inst_HQ_3.onnx) for source separation
   - [sig_bak_ovr.onnx](https://github.com/microsoft/DNS-Challenge/blob/master/DNSMOS/DNSMOS/sig_bak_ovr.onnx) for DNSMOS quality prediction

2. **Configure HuggingFace Access:**
   Create an access token for [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) following the model's requirements.

3. **Update Configuration:**
   Modify [preprocessors/Emilia/config.json]() with paths to downloaded models and HuggingFace token:

```json
{
    "separate": {
        "step1": {
            "model_path": "/path/to/model/UVR-MDX-NET-Inst_HQ_3.onnx"
        }
    },
    "mos_model": {
        "primary_model_path": "/path/to/model/DNSMOS/sig_bak_ovr.onnx"
    },
    "huggingface_token": "<HUGGINGFACE_ACCESS_TOKEN>"
}
```

**Note:** Silero VAD and WhisperX models download automatically on first run.

**Sources:** [preprocessors/Emilia/README.md:62-123]()

## Pretrained Model Dependencies

```mermaid
graph TB
    subgraph AutoDownload["Auto-Downloaded on First Run"]
        Silero["Silero VAD<br/>(Voice Activity Detection)"]
        WhisperX["WhisperX-medium<br/>(ASR transcription)"]
        W2VBERT["W2V-BERT-2.0<br/>(Semantic features)"]
        PyannoteCache["pyannote models<br/>(cached via HF)"]
    end
    
    subgraph ManualDownload["Manual Download Required"]
        UVRMDN["UVR-MDX-NET-Inst_HQ_3.onnx<br/>(Source separation)"]
        DNSMOS["sig_bak_ovr.onnx<br/>(Quality prediction)"]
    end
    
    subgraph ConfigFiles["Configuration Files"]
        EmiliaConf["preprocessors/Emilia/config.json"]
        TaskConf["egs/*/exp_config.json"]
    end
    
    subgraph Runtime["Runtime Components"]
        FeatureExt["Feature Extraction<br/>processors/*.py"]
        Preprocessing["Emilia-Pipe<br/>preprocessors/Emilia/"]
        Training["Training Scripts<br/>bins/*/train.py"]
    end
    
    UVRMDN -.->|"model_path"| EmiliaConf
    DNSMOS -.->|"primary_model_path"| EmiliaConf
    EmiliaConf --> Preprocessing
    
    Silero --> Preprocessing
    WhisperX --> Preprocessing
    
    W2VBERT --> FeatureExt
    PyannoteCache --> Preprocessing
    
    TaskConf --> Training
    FeatureExt --> Training
```

**Sources:** [preprocessors/Emilia/README.md:76-79](), [README.md:179-186]()

## Environment Verification

After installation, verify the environment is correctly configured:

### Basic Verification

```bash
# Verify conda environment
conda activate amphion
python --version  # Should show 3.9.15 or 3.10

# Verify CUDA availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'CUDA version: {torch.version.cuda}')"

# Verify GPU detection
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}')"
```

### Verify espeak-ng Installation

```bash
espeak-ng --version
```

This should display the espeak-ng version. If not found, reinstall using the distribution-specific command in the Prerequisites section.

### Test Pretrained Model Access

For tasks requiring pretrained models, verify HuggingFace connectivity:

```bash
python -c "from transformers import AutoModel; print('HuggingFace accessible')"
```

Ensure stable connections to GitHub and HuggingFace for automatic model downloads.

**Sources:** [preprocessors/Emilia/README.md:79]()

## GPU and Distributed Training Configuration

For multi-GPU training, configure the `CUDA_VISIBLE_DEVICES` environment variable:

```bash
# Single GPU
export CUDA_VISIBLE_DEVICES=0

# Multiple GPUs
export CUDA_VISIBLE_DEVICES=0,1,2,3
```

Amphion uses HuggingFace Accelerate for distributed training, which automatically detects available GPUs. No additional configuration is typically required beyond setting visible devices.

**Sources:** [preprocessors/Emilia/README.md:132]()

## Directory Structure After Installation

```
Amphion/
├── bins/                    # Executable scripts (preprocess, train, inference)
├── egs/                     # Experiment configurations and recipes
│   ├── tts/                # TTS task configurations
│   ├── svc/                # SVC task configurations
│   ├── vc/                 # VC task configurations
│   ├── vocoder/            # Vocoder configurations
│   └── metrics/            # Evaluation configurations
├── models/                  # Model implementations
│   ├── tts/                # TTS models (MaskGCT, VALL-E, etc.)
│   ├── vc/                 # VC models (Vevo family, FACodec)
│   ├── svc/                # SVC models (DiffComoSVC, Vevo1.5)
│   └── codec/              # Neural codecs (DualCodec, FACodec)
├── preprocessors/           # Data preprocessing pipelines
│   ├── Emilia/             # Emilia-Pipe implementation
│   └── ...
├── processors/              # Feature extraction utilities
├── env.sh                   # Main dependency installer
└── README.md               # Repository documentation
```

**Sources:** [README.md:1-212]()

## Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **CUDA not detected** | `torch.cuda.is_available()` returns `False` | Verify NVIDIA driver, CUDA installation, and PyTorch CUDA version compatibility |
| **espeak-ng missing** | `phonemizer` fails with "espeak-ng not found" | Install `espeak-ng` using distribution package manager |
| **Docker GPU access** | Container doesn't detect GPU | Ensure `--runtime=nvidia --gpus all` flags are used; verify NVIDIA Container Toolkit installation |
| **HuggingFace timeout** | Model download fails | Check internet connectivity; configure HuggingFace mirror or use VPN if needed |
| **Memory errors** | OOM during training | Reduce batch size in configuration files; use gradient accumulation; verify available GPU memory |

### Docker-Specific Mount Issues

When using Docker, ensure datasets are properly mounted:

```bash
# Mount specific dataset directory
docker run --runtime=nvidia --gpus all -it \
    -v /path/to/datasets:/datasets \
    -v .:/app \
    realamphion/amphion
```

For large-scale datasets like Emilia (215.6k hours), plan storage accordingly and use high-performance storage backends.

**Sources:** [README.md:157](), [preprocessors/Emilia/README.md:20-37]()

## Next Steps

After successful installation:

1. **Data Preparation**: See [Emilia Dataset and Preprocessing Pipeline](#2.1) for preparing training data
2. **Feature Extraction**: See [Feature Extraction](#2.2) for extracting acoustic and content features
3. **Model Training**: See [Training](#7) for training workflows
4. **Inference**: See [Inference](#8) for running trained models

For model-specific quickstart guides:
- TTS: [Text-to-Speech](#3)
- Voice Conversion: [Vevo Family](#4.1)
- Singing Voice Conversion: [Vevo1.5 Unified Speech and Singing](#5.1)

**Sources:** [README.md:160-171]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/tts/preprocess.py](bins/tts/preprocess.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py)
- [models/tts/base/tts_dataset.py](models/tts/base/tts_dataset.py)
- [models/tts/debatts/utils/g2p/english.py](models/tts/debatts/utils/g2p/english.py)
- [models/vocoders/gan/generator/apnet.py](models/vocoders/gan/generator/apnet.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)
- [preprocessors/Emilia/main.py](preprocessors/Emilia/main.py)
- [processors/acoustic_extractor.py](processors/acoustic_extractor.py)
- [processors/audio_features_extractor.py](processors/audio_features_extractor.py)
- [processors/descriptive_text_features_extractor.py](processors/descriptive_text_features_extractor.py)
- [processors/text_features_extractor.py](processors/text_features_extractor.py)
- [text/__init__.py](text/__init__.py)
- [utils/io.py](utils/io.py)

</details>



## Purpose and Scope

This document describes Amphion's data preparation infrastructure, which transforms raw audio files into training-ready features for speech generation models. Data preparation encompasses two major components: (1) the **Emilia preprocessing pipeline** for processing in-the-wild speech data, and (2) **feature extraction** for computing acoustic and content features from processed audio.

For information about training models with prepared data, see [Training](#7). For evaluation metrics computed on processed data, see [Evaluation and Metrics](#9).

---

## Data Preparation Pipeline Overview

The following diagram illustrates the complete data preparation workflow in Amphion, from raw audio sources to training-ready features:

```mermaid
graph TB
    RawAudio["Raw Audio Sources<br/>In-the-wild / Public Datasets"]
    
    subgraph EmiliaPipe["Emilia-Pipe (preprocessors/Emilia/)"]
        S0["Step 0: Standardization<br/>standardization()"]
        S1["Step 1: Source Separation<br/>source_separation()"]
        S2["Step 2: Speaker Diarization<br/>speaker_diarization()"]
        S3["Step 3: VAD Segmentation<br/>vad.vad() + cut_by_speaker_label()"]
        S4["Step 4: ASR<br/>asr() - WhisperX"]
        S5["Step 5: Filtering<br/>mos_prediction() + filter()"]
    end
    
    ProcessedAudio["Processed Audio<br/>24kHz, mono, normalized<br/>.mp3 + .json metadata"]
    
    subgraph PreprocessScript["bins/tts/preprocess.py"]
        PrepDataset["preprocess_dataset()"]
        ExtractAcoustic["extract_acoustic_features()"]
        ExtractContent["extract_content_features()"]
        ExtractPhone["extract_phonme_sequences()"]
        CalcStats["Calculate Statistics<br/>pitch, energy, mel min/max"]
    end
    
    subgraph AcousticExtractor["processors/acoustic_extractor.py"]
        MelExt["extract_mel_features()"]
        F0Ext["get_f0()"]
        EnergyExt["energy()"]
        DurationExt["get_duration()"]
    end
    
    subgraph ContentExtractor["processors/audio_features_extractor.py"]
        WhisperExt["WhisperExtractor"]
        ContentVecExt["ContentvecExtractor"]
        WenetExt["WenetExtractor"]
        HubertExt["HubertExtractor"]
    end
    
    FeatureStorage["Feature Storage<br/>processed_dir/&lt;dataset&gt;/<br/>mel/, f0/, energy/, phone/<br/>whisper/, contentvec/, etc."]
    
    MetadataJSON["Metadata Files<br/>train.json, valid.json<br/>singers.json, utt2spk"]
    
    Statistics["Statistics Files<br/>pitch_statistics.json<br/>mel_min_max.npy<br/>energy_stat.npy"]
    
    RawAudio --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> ProcessedAudio
    
    RawAudio --> PrepDataset
    ProcessedAudio --> PrepDataset
    
    PrepDataset --> ExtractAcoustic
    PrepDataset --> ExtractContent
    PrepDataset --> ExtractPhone
    
    ExtractAcoustic --> MelExt
    ExtractAcoustic --> F0Ext
    ExtractAcoustic --> EnergyExt
    ExtractAcoustic --> DurationExt
    
    ExtractContent --> WhisperExt
    ExtractContent --> ContentVecExt
    ExtractContent --> WenetExt
    ExtractContent --> HubertExt
    
    MelExt --> FeatureStorage
    F0Ext --> FeatureStorage
    EnergyExt --> FeatureStorage
    DurationExt --> FeatureStorage
    WhisperExt --> FeatureStorage
    ContentVecExt --> FeatureStorage
    WenetExt --> FeatureStorage
    HubertExt --> FeatureStorage
    
    PrepDataset --> MetadataJSON
    ExtractAcoustic --> CalcStats
    CalcStats --> Statistics
    
    FeatureStorage --> TrainingDataset["TTSDataset / SVCDataset<br/>models/tts/base/tts_dataset.py"]
    MetadataJSON --> TrainingDataset
    Statistics --> TrainingDataset
```

**Sources:**
- [preprocessors/Emilia/main.py:391-451]()
- [bins/tts/preprocess.py:94-227]()
- [processors/acoustic_extractor.py:30-51]()
- [processors/audio_features_extractor.py:32-174]()
- [models/tts/base/tts_dataset.py:31-295]()

---

## Emilia Dataset and Preprocessing Pipeline

### Overview

**Emilia** is a large-scale multilingual speech dataset containing 215.6k hours across 6 languages (English, Chinese, German, French, Japanese, Korean). **Emilia-Pipe** is the preprocessing pipeline that transforms raw in-the-wild audio into high-quality annotated data suitable for training speech generation models.

| Dataset Component | Hours  | License         |
|-------------------|--------|-----------------|
| Emilia            | 101.7k | CC BY-NC 4.0    |
| Emilia-YODAS      | 113.9k | CC BY 4.0       |
| **Total**         | **215.6k** | Mixed       |

**Sources:**
- [preprocessors/Emilia/README.md:20-38]()

### Emilia-Pipe: Six-Stage Processing

Emilia-Pipe processes raw audio through six sequential stages implemented in [preprocessors/Emilia/main.py](). The following diagram shows the detailed workflow with key functions:

```mermaid
graph LR
    subgraph Stage0["Stage 0: Standardization"]
        Input0["Raw Audio File<br/>.mp3/.wav/.flac"]
        Func0["standardization()"]
        Output0["24kHz, mono, 16-bit<br/>Volume normalized<br/>numpy array"]
        Input0 --> Func0
        Func0 --> Output0
    end
    
    subgraph Stage1["Stage 1: Source Separation"]
        Input1["Audio waveform"]
        Func1["source_separation()<br/>UVR-MDX-NET-Inst_HQ_3"]
        Output1["Vocals only<br/>BGM removed"]
        Input1 --> Func1
        Func1 --> Output1
    end
    
    subgraph Stage2["Stage 2: Speaker Diarization"]
        Input2["Audio waveform"]
        Func2["speaker_diarization()<br/>pyannote/speaker-diarization-3.1"]
        Output2["Speaker-labeled segments<br/>pandas DataFrame"]
        Input2 --> Func2
        Func2 --> Output2
    end
    
    subgraph Stage3["Stage 3: VAD Segmentation"]
        Input3["Speaker segments"]
        Func3["vad.vad() + cut_by_speaker_label()<br/>Silero VAD"]
        Output3["3-30s segments<br/>single speaker per segment"]
        Input3 --> Func3
        Func3 --> Output3
    end
    
    subgraph Stage4["Stage 4: ASR"]
        Input4["Audio segments"]
        Func4["asr()<br/>WhisperX batched inference"]
        Output4["Transcriptions + language labels"]
        Input4 --> Func4
        Func4 --> Output4
    end
    
    subgraph Stage5["Stage 5: Filtering"]
        Input5["Transcribed segments"]
        Func5["mos_prediction() + filter()<br/>DNSMOS P.835"]
        Output5["High-quality segments<br/>.mp3 + .json"]
        Input5 --> Func5
        Func5 --> Output5
    end
    
    Output0 --> Input1
    Output1 --> Input2
    Output2 --> Input3
    Output3 --> Input4
    Output4 --> Input5
```

**Sources:**
- [preprocessors/Emilia/main.py:34-94]()
- [preprocessors/Emilia/main.py:96-127]()
- [preprocessors/Emilia/main.py:130-164]()
- [preprocessors/Emilia/main.py:168-234]()
- [preprocessors/Emilia/main.py:237-335]()
- [preprocessors/Emilia/main.py:337-369]()
- [preprocessors/Emilia/main.py:371-389]()

### Stage Details

#### Stage 0: Standardization

The `standardization()` function normalizes audio to consistent specifications:
- **Sample rate**: 24kHz
- **Bit depth**: 16-bit
- **Channels**: Mono
- **Volume normalization**: Target -20 dBFS with gain limited to [-3, +3] dB

**Implementation:** [preprocessors/Emilia/main.py:34-94]()

#### Stage 1: Source Separation

The `source_separation()` function uses the UVR-MDX-NET-Inst_HQ_3 model to separate vocals from background music. Audio is resampled to 44.1kHz for processing, then resampled back to the original rate.

**Configuration:** Model path specified in `config.json` at `separate.step1.model_path`

**Implementation:** [preprocessors/Emilia/main.py:96-127]()

#### Stage 2: Speaker Diarization

The `speaker_diarization()` function uses pyannote/speaker-diarization-3.1 to identify speaker boundaries and assign speaker labels to temporal segments. Returns a pandas DataFrame with columns: `segment`, `label`, `speaker`, `start`, `end`.

**Configuration:** Requires HuggingFace access token in `config.json` at `huggingface_token`

**Implementation:** [preprocessors/Emilia/main.py:130-164]()

#### Stage 3: VAD Segmentation

Voice Activity Detection (VAD) using Silero VAD creates fine-grained segments. The `cut_by_speaker_label()` function post-processes segments with the following constraints:

- **Minimum segment length**: 3 seconds
- **Maximum segment length**: 30 seconds
- **Merge gap threshold**: 2 seconds (segments from same speaker closer than this are merged)
- Segments exceeding 30s are force-split

**Implementation:** 
- [preprocessors/Emilia/main.py:168-234]() for `cut_by_speaker_label()`
- Silero VAD wrapper in pipeline

#### Stage 4: ASR (Automatic Speech Recognition)

The `asr()` function uses WhisperX for batched transcription with language detection:

- **Multilingual mode**: Detects language per segment with probability threshold (0.8)
- **Supported languages**: Configured in `config.json` at `language.supported` (en, zh, de, fr, ja, ko)
- **Batched inference**: Processes multiple segments simultaneously for efficiency
- **Timestamp alignment**: Segments are temporarily adjusted for batching, then restored

**Implementation:** [preprocessors/Emilia/main.py:237-335]()

#### Stage 5: Filtering

Quality filtering using DNSMOS P.835 (Deep Noise Suppression Mean Opinion Score):

1. `mos_prediction()`: Computes DNSMOS overall quality score for each segment
2. `filter()`: Removes segments based on:
   - MOS score thresholds
   - Character duration constraints
   - Total duration limits

**Implementation:** 
- [preprocessors/Emilia/main.py:337-369]() for `mos_prediction()`
- [preprocessors/Emilia/main.py:371-389]() for `filter()`

### Running Emilia-Pipe

#### Configuration

Edit `config.json` to specify paths and parameters:

```json
{
    "language": {
        "multilingual": true,
        "supported": ["zh", "en", "fr", "ja", "ko", "de"]
    },
    "entrypoint": {
        "input_folder_path": "path/to/raw/audio",
        "SAMPLE_RATE": 24000
    },
    "separate": {
        "step1": {
            "model_path": "/path/to/UVR-MDX-NET-Inst_HQ_3.onnx"
        }
    },
    "mos_model": {
        "primary_model_path": "/path/to/sig_bak_ovr.onnx"
    },
    "huggingface_token": "hf_..."
}
```

#### Execution

```bash
conda activate AudioPipeline
export CUDA_VISIBLE_DEVICES=0
python preprocessors/Emilia/main.py
```

#### Output Format

Processed files are saved to `input_folder_path_processed/` with structure:

```
audio_name/
├── audio_name.json          # Metadata array
├── audio_name_0.mp3         # First segment
├── audio_name_1.mp3         # Second segment
└── ...
```

JSON metadata schema:
```json
[
    {
        "text": "Transcription text",
        "start": 67.18,
        "end": 74.41,
        "language": "en",
        "dnsmos": 3.44
    }
]
```

**Sources:**
- [preprocessors/Emilia/main.py:454-575]()
- [preprocessors/Emilia/README.md:82-157]()

---

## Feature Extraction

After preprocessing raw audio (via Emilia-Pipe or directly from public datasets), Amphion extracts two categories of features: **acoustic features** and **content features**. These features are computed by running the preprocessing script [bins/tts/preprocess.py]().

### Preprocessing Script Workflow

The main preprocessing entry point is `preprocess()` function which orchestrates:

```mermaid
graph TB
    Config["Load Config<br/>load_config()"]
    
    subgraph DatasetPrep["For each dataset in cfg.dataset"]
        PrepAlign["prepare_align()<br/>MFA preparation"]
        PrepDataset["preprocess_dataset()<br/>Split train/test"]
    end
    
    CalMeta["cal_metadata()<br/>Generate singers.json, utt2spk"]
    
    subgraph FeatureLoop["For each dataset"]
        ExtractAcoustic["extract_acoustic_features()<br/>Mel, F0, Energy, Duration"]
        CalcMelMinMax["cal_mel_min_max()<br/>Normalization stats"]
        CalcPitchStats["cal_pitch_statistics()<br/>Per-speaker F0 stats"]
        CalcEnergyStats["cal_energy_statistics()<br/>Per-speaker energy stats"]
    end
    
    subgraph ContentLoop["For each dataset"]
        ExtractContent["extract_content_features()<br/>Whisper, ContentVec, etc."]
    end
    
    subgraph PhoneLoop["For each dataset"]
        ExtractPhone["extract_phonme_sequences()<br/>Text to phone conversion"]
    end
    
    Config --> PrepAlign
    PrepAlign --> PrepDataset
    PrepDataset --> CalMeta
    CalMeta --> ExtractAcoustic
    ExtractAcoustic --> CalcMelMinMax
    ExtractAcoustic --> CalcPitchStats
    ExtractAcoustic --> CalcEnergyStats
    CalcEnergyStats --> ExtractContent
    ExtractContent --> ExtractPhone
```

**Execution:**
```bash
python bins/tts/preprocess.py \
    --config config.json \
    --num_workers 8 \
    --prepare_alignment False
```

**Sources:**
- [bins/tts/preprocess.py:94-227]()
- [bins/tts/preprocess.py:28-92]()

### Acoustic Feature Extraction

Acoustic features capture low-level spectral and prosodic characteristics of audio. The `extract_utt_acoustic_features_serial()` function processes each utterance sequentially, calling task-specific extractors.

#### Feature Types

| Feature | Description | Extractor | Output Dir |
|---------|-------------|-----------|------------|
| **Mel Spectrogram** | Log-scale mel-frequency spectrogram | `extract_mel_features()` | `mel_dir/` |
| **F0 (Pitch)** | Fundamental frequency contour | `get_f0()` | `pitch_dir/` |
| **Energy** | Frame-level energy/RMS amplitude | `energy()` or derived from mel | `energy_dir/` |
| **Duration** | Phoneme-level duration alignment | `get_duration()` | `duration_dir/` |
| **UV (Unvoiced)** | Binary voiced/unvoiced flags | Derived from F0 | `uv_dir/` |
| **Linear Spectrogram** | Linear-scale STFT magnitude | `extract_linear_features()` | `linear_dir/` |

#### Implementation: Acoustic Extractor

The following diagram shows the acoustic feature extraction flow for TTS:

```mermaid
graph TB
    Metadata["Metadata<br/>train.json / valid.json"]
    
    ExtractSerial["extract_utt_acoustic_features_serial()"]
    
    subgraph PerUtterance["For each utterance"]
        LoadAudio["Load audio<br/>audio.load_audio_torch()"]
        
        ExtractDuration["extract_duration<br/>get_duration() via MFA"]
        
        ExtractMel["extract_mel<br/>extract_mel_features_tts()"]
        
        ExtractEnergy["extract_energy<br/>From mel or waveform"]
        
        ExtractPitch["extract_pitch<br/>f0.get_f0()"]
        
        ExtractUV["extract_uv<br/>uv = (pitch != 0)"]
        
        ExtractAudio["extract_audio<br/>Save waveform"]
        
        SaveFeatures["save_feature()<br/>Save .npy files"]
    end
    
    CalcStats["Calculate Statistics<br/>Per-speaker normalization"]
    
    Metadata --> ExtractSerial
    ExtractSerial --> LoadAudio
    LoadAudio --> ExtractDuration
    LoadAudio --> ExtractMel
    LoadAudio --> ExtractEnergy
    LoadAudio --> ExtractPitch
    ExtractPitch --> ExtractUV
    LoadAudio --> ExtractAudio
    
    ExtractDuration --> SaveFeatures
    ExtractMel --> SaveFeatures
    ExtractEnergy --> SaveFeatures
    ExtractPitch --> SaveFeatures
    ExtractUV --> SaveFeatures
    ExtractAudio --> SaveFeatures
    
    SaveFeatures --> CalcStats
```

**Key Functions:**

- **`extract_utt_acoustic_features_tts()`**: TTS-specific acoustic extraction
  - [processors/acoustic_extractor.py:225-366]()
- **`extract_mel_features_tts()`**: Mel spectrogram with Tacotron STFT
  - Referenced in [processors/acoustic_extractor.py:286-293]()
- **`get_f0()`**: F0 extraction using various algorithms (PyWorld, CREPE, etc.)
  - Referenced in [processors/acoustic_extractor.py:330]()
- **`save_feature()`**: Save numpy arrays to disk
  - [utils/io.py:12-31]()

**Configuration Options (in `cfg.preprocess`):**

- `extract_mel`: Enable mel spectrogram extraction
- `extract_pitch`: Enable F0 extraction
- `extract_energy`: Enable energy extraction
- `extract_duration`: Enable phoneme duration extraction via MFA
- `extract_uv`: Enable voiced/unvoiced flag extraction
- `mel_extract_mode`: "taco" (Tacotron STFT) or default
- `energy_extract_mode`: "from_mel", "from_waveform", or "from_tacotron_stft"

**Sources:**
- [processors/acoustic_extractor.py:77-95]()
- [processors/acoustic_extractor.py:225-366]()
- [processors/acoustic_extractor.py:368-450]()

#### Statistics Calculation

After feature extraction, per-speaker statistics are computed for normalization during training:

**Pitch Statistics** (`cal_pitch_statistics()`):
- Computes mean, std, min, max, median for each speaker
- Separate stats for voiced positions and total positions (including unvoiced)
- Saved to `pitch_dir/statistics.json` or `phone_pitch_dir/statistics.json`

**Energy Statistics** (`cal_energy_statistics()`):
- Similar to pitch statistics
- Saved to `energy_dir/statistics.json` or `phone_energy_dir/statistics.json`

**Mel Min/Max** (`cal_mel_min_max()`):
- Channel-wise minimum and maximum values for mel spectrograms
- Enables min-max normalization to [-1, 1] range
- Saved to `mel_min_max_stats_dir/mel_min.npy` and `mel_max.npy`

**Sources:**
- [processors/acoustic_extractor.py:669-756]() - `cal_pitch_statistics()`
- [processors/acoustic_extractor.py:758-839]() - `cal_energy_statistics()`
- [processors/acoustic_extractor.py:462-500]() - `cal_mel_min_max()`

### Content Feature Extraction

Content features capture high-level semantic and linguistic information using pretrained self-supervised learning (SSL) models. The `AudioFeaturesExtractor` class provides a unified interface for extracting features from multiple models.

#### Supported Content Features

| Feature | Model | Extractor Class | Output Dimension | Use Case |
|---------|-------|----------------|------------------|----------|
| **Whisper** | OpenAI Whisper (large-v2) | `WhisperExtractor` | Variable (1280 for large) | ASR-based content, multilingual |
| **ContentVec** | ContentVec SSL | `ContentvecExtractor` | 256 or 768 | Speaker-disentangled content |
| **WeNet** | WeNet ASR | `WenetExtractor` | 256 | Mandarin ASR content |
| **HuBERT** | HuBERT clusters | `HubertExtractor` | Clusters + features | Discrete units |

#### Implementation: Content Extractor

The `AudioFeaturesExtractor` class in [processors/audio_features_extractor.py]() provides lazy loading of pretrained models:

```mermaid
graph TB
    AudioInput["Audio Waveform<br/>Tensor [B, T]"]
    
    FeatureExtractor["AudioFeaturesExtractor(cfg)"]
    
    subgraph LazyLoading["Lazy Model Loading"]
        WhisperCheck{"Has whisper_extractor?"}
        WhisperLoad["Load WhisperExtractor<br/>whisper-large-v2"]
        
        ContentVecCheck{"Has contentvec_extractor?"}
        ContentVecLoad["Load ContentvecExtractor"]
        
        WenetCheck{"Has wenet_extractor?"}
        WenetLoad["Load WenetExtractor"]
        
        HubertCheck{"Has hubert_extractor?"}
        HubertLoad["Load HubertExtractor"]
    end
    
    Extract["Extract Features<br/>extract_content_features()"]
    ReTrans["Resample/Interpolate<br/>ReTrans() to target length"]
    
    OutputFeatures["Output Features<br/>Tensor [B, target_len, D]"]
    
    AudioInput --> FeatureExtractor
    FeatureExtractor --> WhisperCheck
    WhisperCheck -->|No| WhisperLoad
    WhisperCheck -->|Yes| Extract
    WhisperLoad --> Extract
    
    FeatureExtractor --> ContentVecCheck
    ContentVecCheck -->|No| ContentVecLoad
    ContentVecCheck -->|Yes| Extract
    ContentVecLoad --> Extract
    
    FeatureExtractor --> WenetCheck
    WenetCheck -->|No| WenetLoad
    WenetCheck -->|Yes| Extract
    WenetLoad --> Extract
    
    FeatureExtractor --> HubertCheck
    HubertCheck -->|No| HubertLoad
    HubertCheck -->|Yes| Extract
    HubertLoad --> Extract
    
    Extract --> ReTrans
    ReTrans --> OutputFeatures
```

**Key Methods:**

- **`get_whisper_features(wavs, target_frame_len)`**: Extract Whisper encoder features
  - [processors/audio_features_extractor.py:103-119]()
- **`get_contentvec_features(wavs, target_frame_len)`**: Extract ContentVec features
  - [processors/audio_features_extractor.py:121-139]()
- **`get_wenet_features(wavs, target_frame_len, wav_lens=None)`**: Extract WeNet features
  - [processors/audio_features_extractor.py:141-158]()
- **`get_hubert_features(wavs)`**: Extract HuBERT clusters and features
  - [processors/audio_features_extractor.py:160-174]()

**Configuration:**

Content feature extraction is enabled via `extract_content_features()` in preprocessing:

```bash
python bins/tts/preprocess.py --config config.json
```

Configuration in `config.json`:
```json
{
    "preprocess": {
        "extract_whisper": true,
        "extract_contentvec": true,
        "extract_wenet": false,
        "whisper_model": "large-v2",
        "contentvec_model": "contentvec_base"
    }
}
```

**Sources:**
- [processors/audio_features_extractor.py:32-174]()
- [bins/tts/preprocess.py:53-73]()

---

## Dataset Classes and Data Loading

After features are extracted and saved to disk, they are loaded during training by dataset classes. The primary dataset class for TTS is `TTSDataset`, which implements lazy loading and dynamic batching.

### TTSDataset Architecture

```mermaid
graph TB
    MetadataFile["Metadata JSON<br/>train.json / valid.json"]
    
    InitDataset["TTSDataset.__init__()"]
    
    subgraph Initialization["Dataset Initialization"]
        LoadMeta["Load metadata<br/>get_metadata()"]
        LoadSpk2ID["Load spk2id, utt2spk<br/>Speaker mappings"]
        BuildPaths["Build feature path maps<br/>utt2mel_path, utt2frame_pitch_path, etc."]
    end
    
    GetItem["__getitem__(index)"]
    
    subgraph FeatureLoading["Feature Loading per Item"]
        LoadMel["Load mel<br/>np.load(utt2mel_path[utt])"]
        NormMel["Normalize mel<br/>cal_normalized_mel()"]
        
        LoadPitch["Load pitch<br/>np.load(utt2frame_pitch_path[utt])"]
        AlignPitch["Align length<br/>align_length()"]
        
        LoadEnergy["Load energy<br/>np.load(utt2frame_energy_path[utt])"]
        AlignEnergy["Align length<br/>align_length()"]
        
        LoadAudio["Load audio<br/>torchaudio.load()"]
        
        LoadPhone["Load phone sequence<br/>self.utt2seq[utt]"]
    end
    
    ReturnFeature["Return single_feature dict"]
    
    Collator["TTSCollator.__call__()"]
    
    subgraph Batching["Batch Collation"]
        PadSequences["Pad sequences<br/>pad_sequence()"]
        CreateMasks["Create masks<br/>For target_len, phone_len"]
    end
    
    BatchOutput["Batched tensors<br/>mel, pitch, energy, phone_seq, masks"]
    
    MetadataFile --> InitDataset
    InitDataset --> LoadMeta
    LoadMeta --> LoadSpk2ID
    LoadSpk2ID --> BuildPaths
    
    BuildPaths --> GetItem
    GetItem --> LoadMel
    LoadMel --> NormMel
    GetItem --> LoadPitch
    LoadPitch --> AlignPitch
    GetItem --> LoadEnergy
    LoadEnergy --> AlignEnergy
    GetItem --> LoadAudio
    GetItem --> LoadPhone
    
    NormMel --> ReturnFeature
    AlignPitch --> ReturnFeature
    AlignEnergy --> ReturnFeature
    LoadAudio --> ReturnFeature
    LoadPhone --> ReturnFeature
    
    ReturnFeature --> Collator
    Collator --> PadSequences
    Collator --> CreateMasks
    PadSequences --> BatchOutput
    CreateMasks --> BatchOutput
```

**Key Components:**

**TTSDataset Class** ([models/tts/base/tts_dataset.py:31-295]()):
- Inherits from `BaseOfflineDataset`
- Constructs feature path mappings during `__init__()`
- Implements `__getitem__()` to load features on-demand
- Supports multiple feature types based on config flags

**Path Mapping Construction:**

The dataset builds dictionaries mapping utterance IDs to feature file paths:

- `utt2mel_path`: Mel spectrogram paths
- `utt2frame_pitch_path`: F0/pitch paths
- `utt2frame_energy_path`: Energy paths
- `utt2audio_path`: Audio waveform paths
- `utt2uv_path`: Voiced/unvoiced flag paths
- `utt2seq`: Phoneme/text sequences (loaded to memory)

Example from [models/tts/base/tts_dataset.py:109-121]():
```python
if cfg.preprocess.use_mel:
    self.utt2mel_path = {}
    for utt_info in self.metadata:
        dataset = utt_info["Dataset"]
        uid = utt_info["Uid"]
        utt = "{}_{}".format(dataset, uid)
        self.utt2mel_path[utt] = os.path.join(
            cfg.preprocess.processed_dir,
            dataset,
            cfg.preprocess.mel_dir,
            uid + ".npy",
        )
```

**Feature Loading in `__getitem__()`:**

Features are loaded from disk and aligned to consistent lengths:

1. Load mel spectrogram: [models/tts/base/tts_dataset.py:231-240]()
2. Apply min-max normalization using `cal_normalized_mel()`
3. Load and align pitch: [models/tts/base/tts_dataset.py:248-266]()
4. Load and align energy: [models/tts/base/tts_dataset.py:268-276]()
5. Load audio waveform: [models/tts/base/tts_dataset.py:278-282]()
6. Load phone sequence: [models/tts/base/tts_dataset.py:284-286]()

**TTSCollator Class** ([models/tts/base/tts_dataset.py:297-306]()):
- Pads variable-length sequences to batch maximum
- Creates attention masks for valid frames
- Returns batched tensors ready for model input

**Sources:**
- [models/tts/base/tts_dataset.py:31-295]()
- [processors/acoustic_extractor.py:452-460]() - `cal_normalized_mel()`

---

## File Organization and Directory Structure

Processed features are organized in a hierarchical directory structure under `cfg.preprocess.processed_dir` (typically `data/` or `processed/`):

```
processed_dir/
├── <dataset_name>/
│   ├── train.json                    # Training metadata
│   ├── valid.json                    # Validation metadata
│   ├── test.json                     # Test metadata (optional)
│   ├── singers.json                  # Speaker ID mapping
│   ├── utt2spk                       # Utterance to speaker mapping
│   ├── spk2id                        # Speaker to numeric ID mapping
│   │
│   ├── mel/                          # Mel spectrograms
│   │   ├── <uid_0>.npy
│   │   ├── <uid_1>.npy
│   │   └── ...
│   │
│   ├── pitch/                        # F0 contours
│   │   ├── <uid_0>.npy
│   │   ├── <uid_1>.npy
│   │   └── ...
│   │
│   ├── energy/                       # Energy contours
│   │   ├── <uid_0>.npy
│   │   └── ...
│   │
│   ├── duration/                     # Phoneme durations
│   │   ├── <uid_0>.npy
│   │   └── ...
│   │
│   ├── uv/                          # Voiced/unvoiced flags
│   │   └── ...
│   │
│   ├── phone/                       # Phone sequences
│   │   ├── <uid_0>.phone
│   │   └── ...
│   │
│   ├── whisper/                     # Whisper features
│   │   └── ...
│   │
│   ├── contentvec/                  # ContentVec features
│   │   └── ...
│   │
│   ├── wenet/                       # WeNet features
│   │   └── ...
│   │
│   ├── mel_min_max_stats_dir/       # Normalization statistics
│   │   ├── mel_min.npy
│   │   └── mel_max.npy
│   │
│   ├── pitch_dir/                   # Pitch statistics
│   │   └── statistics.json
│   │
│   └── energy_dir/                  # Energy statistics
│       └── statistics.json
```

**Metadata JSON Format:**

The `train.json` and `valid.json` files contain utterance-level metadata:

```json
[
    {
        "Dataset": "dataset_name",
        "Singer": "speaker_001",
        "Uid": "speaker_001_utterance_0001",
        "Path": "/path/to/audio.wav",
        "Duration": 5.23,
        "Text": "Transcription text (optional)"
    },
    ...
]
```

**Statistics JSON Format:**

The `statistics.json` files contain per-speaker normalization parameters:

```json
{
    "dataset_speaker_001": {
        "voiced_positions": {
            "mean": 200.5,
            "std": 45.2,
            "median": 198.3,
            "min": 80.0,
            "max": 450.0
        },
        "total_positions": {
            "mean": 150.3,
            "std": 85.6,
            "median": 140.2,
            "min": 0.0,
            "max": 450.0
        }
    }
}
```

**Configuration Paths:**

Directory names are configurable in the preprocessing config:

```json
{
    "preprocess": {
        "processed_dir": "data/processed",
        "mel_dir": "mel",
        "pitch_dir": "pitch",
        "energy_dir": "energy",
        "duration_dir": "duration",
        "uv_dir": "uv",
        "phone_dir": "phone",
        "whisper_dir": "whisper",
        "contentvec_dir": "contentvec",
        "mel_min_max_stats_dir": "mel_min_max",
        "train_file": "train.json",
        "valid_file": "valid.json"
    }
}
```

**Sources:**
- [models/tts/base/tts_dataset.py:44-215]()
- [processors/acoustic_extractor.py:462-500]()
- [processors/acoustic_extractor.py:669-756]()

---

## Common Preprocessing Workflows

### TTS Preprocessing

Standard TTS preprocessing workflow:

```bash
# 1. Configure paths in config
vim egs/tts/<model>/exp_config.json

# 2. Run preprocessing
python bins/tts/preprocess.py \
    --config egs/tts/<model>/exp_config.json \
    --num_workers 8

# Output:
# - train.json, valid.json
# - mel/, pitch/, energy/, duration/
# - Statistics files
```

### SVC Preprocessing

SVC (Singing Voice Conversion) uses similar workflow with different configurations:

```bash
python bins/svc/preprocess.py \
    --config egs/svc/<model>/exp_config.json \
    --num_workers 8

# Additional features for SVC:
# - Multiple content features (Whisper, ContentVec, WeNet)
# - Speaker-specific pitch statistics
```

### Custom Dataset Integration

To integrate a custom dataset:

1. **Prepare raw audio files** in a directory structure
2. **Create metadata** in JSON format (or use Emilia-Pipe for in-the-wild data)
3. **Configure dataset path** in `exp_config.json`:
   ```json
   {
       "dataset": ["my_custom_dataset"],
       "dataset_path": {
           "my_custom_dataset": "/path/to/dataset"
       },
       "use_custom_dataset": ["my_custom_dataset"]
   }
   ```
4. **Run preprocessing** script as usual

**Sources:**
- [bins/tts/preprocess.py:94-227]()
- [README.md:115-119]()

---

## Summary

Amphion's data preparation pipeline provides a comprehensive framework for transforming raw audio into training-ready features:

1. **Emilia-Pipe** processes in-the-wild audio through six stages, producing clean annotated segments
2. **Acoustic feature extraction** computes mel spectrograms, F0, energy, and duration with per-speaker normalization
3. **Content feature extraction** leverages pretrained SSL models (Whisper, ContentVec, WeNet, HuBERT) for high-level representations
4. **Dataset classes** implement efficient lazy loading and dynamic batching for training
5. **Organized file structure** ensures reproducibility and easy integration with various models

This infrastructure supports diverse tasks including TTS, VC, SVC, and TTA, making Amphion a versatile toolkit for audio generation research.

**Key References:**
- [preprocessors/Emilia/README.md:1-206]()
- [bins/tts/preprocess.py:1-245]()
- [processors/acoustic_extractor.py:1-850]()
- [processors/audio_features_extractor.py:1-175]()
- [models/tts/base/tts_dataset.py:1-393]()

---

# Page: Emilia Dataset and Preprocessing Pipeline

# Emilia Dataset and Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py)
- [models/tts/debatts/utils/g2p/english.py](models/tts/debatts/utils/g2p/english.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)
- [preprocessors/Emilia/main.py](preprocessors/Emilia/main.py)
- [processors/audio_features_extractor.py](processors/audio_features_extractor.py)
- [processors/descriptive_text_features_extractor.py](processors/descriptive_text_features_extractor.py)
- [processors/text_features_extractor.py](processors/text_features_extractor.py)
- [text/__init__.py](text/__init__.py)

</details>



## Purpose and Scope

This page documents the **Emilia dataset** and the **Emilia-Pipe preprocessing pipeline**. Emilia is a large-scale, multilingual, in-the-wild speech dataset designed for speech generation tasks. Emilia-Pipe is the open-source preprocessing pipeline that transforms raw audio into high-quality, annotated training data.

For information about feature extraction from preprocessed data (acoustic features like mel spectrograms, F0, energy, and content features from pretrained models), see [Feature Extraction](#2.2).

**Sources:** [README.md:1-53](), [preprocessors/Emilia/README.md:1-52]()

## Emilia Dataset Overview

### Dataset Composition

The **Emilia-Large** dataset combines two components totaling **215.6k hours** of speech data across **6 languages**:

| Language | Emilia Duration | Emilia-YODAS Duration | Total Duration |
|----------|-----------------|----------------------|----------------|
| English  | 46.8k hours     | 92.2k hours         | 139.0k hours   |
| Chinese  | 49.9k hours     | 0.3k hours          | 50.3k hours    |
| German   | 1.6k hours      | 5.6k hours          | 7.2k hours     |
| French   | 1.4k hours      | 7.4k hours          | 8.8k hours     |
| Japanese | 1.7k hours      | 1.1k hours          | 2.8k hours     |
| Korean   | 0.2k hours      | 7.3k hours          | 7.5k hours     |
| **Total**| **101.7k hours**| **113.9k hours**    | **215.6k hours**|

- **Emilia** (101k hours): Licensed under CC BY-NC 4.0, contains diverse in-the-wild speech from video platforms and podcasts
- **Emilia-YODAS** (114k hours): Licensed under CC BY 4.0, extends coverage with additional English and European language data

The dataset covers various speaking styles and content genres including talk shows, interviews, debates, sports commentary, and audiobooks.

**Sources:** [preprocessors/Emilia/README.md:20-38](), [README.md:118]()

### Metadata Structure

Each processed audio segment is annotated with a JSON structure:

```json
[
    {
        "text": "Transcription text",
        "start": 67.18,
        "end": 74.41,
        "language": "en",
        "dnsmos": 3.44
    }
]
```

**Fields:**
- `text`: ASR-generated transcription
- `start` / `end`: Timestamps in seconds
- `language`: Language code (en, zh, de, fr, ja, ko)
- `dnsmos`: DNSMOS P.835 quality score (0-5 scale)

**Sources:** [preprocessors/Emilia/README.md:142-157]()

## Emilia-Pipe Preprocessing Pipeline

### Pipeline Architecture

```mermaid
graph TD
    RawAudio["Raw Audio Files<br/>(MP3, WAV, FLAC, M4A, AAC)"]
    
    Stage0["Stage 0: Standardization<br/>standardization()<br/>24kHz, 16-bit, mono<br/>Volume normalization"]
    
    Stage1["Stage 1: Source Separation<br/>source_separation()<br/>UVR-MDX-NET-Inst_HQ_3<br/>Remove background music"]
    
    Stage2["Stage 2: Speaker Diarization<br/>speaker_diarization()<br/>pyannote/speaker-diarization-3.1<br/>Single-speaker segmentation"]
    
    Stage3["Stage 3: VAD Segmentation<br/>silero_vad.SileroVAD<br/>cut_by_speaker_label()<br/>3-30s segments"]
    
    Stage4["Stage 4: ASR<br/>asr()<br/>WhisperX batched inference<br/>Multi-lingual transcription"]
    
    Stage5["Stage 5: Filtering<br/>mos_prediction()<br/>filter()<br/>DNSMOS P.835 quality control"]
    
    Output["Processed Output<br/>MP3 segments + JSON metadata"]
    
    RawAudio --> Stage0
    Stage0 --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Output
```

**Pipeline Overview:** Emilia-Pipe processes one hour of raw audio into model-ready data in minutes through six sequential stages. Each stage addresses specific challenges in preparing in-the-wild speech data for generation models.

**Sources:** [preprocessors/Emilia/README.md:52-61](), [preprocessors/Emilia/main.py:391-451]()

### Stage 0: Standardization

**Function:** `standardization(audio)` in [preprocessors/Emilia/main.py:34-93]()

**Purpose:** Normalize raw audio files to consistent format and volume levels.

**Operations:**
1. Convert to WAV format at 24kHz sample rate
2. Set bit depth to 16-bit
3. Convert to mono channel
4. Calculate gain for volume normalization (target: -20 dBFS)
5. Apply gain limiting between -3dB and +3dB
6. Normalize waveform amplitude

**Code Flow:**
```python
# Load audio as AudioSegment
audio = audio.set_frame_rate(24000)
audio = audio.set_sample_width(2)  # 16-bit
audio = audio.set_channels(1)  # mono

# Volume normalization
target_dBFS = -20
gain = target_dBFS - audio.dBFS
normalized_audio = audio.apply_gain(min(max(gain, -3), 3))

# Amplitude normalization
waveform = np.array(normalized_audio.get_array_of_samples(), dtype=np.float32)
waveform /= np.max(np.abs(waveform))
```

**Output:** Dictionary with normalized waveform (numpy array, float32), filename, and sample rate.

**Sources:** [preprocessors/Emilia/main.py:34-93]()

### Stage 1: Source Separation

**Function:** `source_separation(predictor, audio)` in [preprocessors/Emilia/main.py:96-126]()

**Purpose:** Remove background music (BGM) from speech to improve quality.

**Model:** UVR-MDX-NET-Inst_HQ_3 (ONNX format)

**Operations:**
1. Resample to 44.1kHz (model requirement)
2. Separate into vocals and non-vocals using predictor
3. Resample vocals back to original sample rate (24kHz)
4. Extract mono channel from stereo vocals

**Configuration:** [preprocessors/Emilia/main.py:549-552]()
```python
separate_predictor1 = separate_fast.Predictor(
    args=cfg["separate"]["step1"], device=device_name
)
```

Model parameters specified in `config.json`:
- `model_path`: Path to UVR-MDX-NET-Inst_HQ_3.onnx
- `denoise`: true
- `margin`: 44100
- `chunks`: 15
- `n_fft`: 6144
- `dim_t`: 8, `dim_f`: 3072

**Sources:** [preprocessors/Emilia/main.py:96-126](), [preprocessors/Emilia/README.md:104-114]()

### Stage 2: Speaker Diarization

**Function:** `speaker_diarization(audio)` in [preprocessors/Emilia/main.py:129-164]()

**Purpose:** Identify and segment audio by speaker to obtain single-speaker segments.

**Model:** `pyannote/speaker-diarization-3.1` via HuggingFace

**Operations:**
1. Convert waveform to torch tensor
2. Apply diarization pipeline
3. Extract segments with speaker labels
4. Create DataFrame with start/end times and speaker IDs

**Code Flow:**
```python
waveform = torch.tensor(audio["waveform"]).to(device)
waveform = torch.unsqueeze(waveform, 0)

segments = dia_pipeline({
    "waveform": waveform,
    "sample_rate": audio["sample_rate"],
    "channel": 0,
})

diarize_df = pd.DataFrame(
    segments.itertracks(yield_label=True),
    columns=["segment", "label", "speaker"]
)
```

**Output:** Pandas DataFrame with columns: `segment`, `label`, `speaker`, `start`, `end`

**Pipeline Initialization:** [preprocessors/Emilia/main.py:526-530]()
```python
dia_pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-3.1",
    use_auth_token=cfg["huggingface_token"],
)
```

**Sources:** [preprocessors/Emilia/main.py:129-164](), [preprocessors/Emilia/main.py:518-530]()

### Stage 3: VAD Segmentation

**Functions:** 
- `silero_vad.SileroVAD.vad()` for Voice Activity Detection
- `cut_by_speaker_label(vad_list)` in [preprocessors/Emilia/main.py:167-233]()

**Purpose:** Create fine-grained speech segments (3-30 seconds) suitable for model training.

**VAD Model:** Silero VAD (automatically downloaded on first run)

**Post-processing Logic in `cut_by_speaker_label()`:**

```mermaid
graph TD
    Input["VAD segments with<br/>speaker labels"]
    
    Check1{"Segment ≥ 30s?"}
    Split["Force split into<br/>30s chunks"]
    
    Check2{"Same speaker as last<br/>AND gap < 2s<br/>AND total < 30s?"}
    Merge["Merge with<br/>previous segment"]
    Keep["Keep as<br/>separate segment"]
    
    Check3{"Duration ≥ 3s?"}
    Filter["Filter out<br/>(too short)"]
    Output["Final segment list"]
    
    Input --> Check1
    Check1 -->|Yes| Split
    Check1 -->|No| Check2
    Split --> Check3
    Check2 -->|Yes| Merge
    Check2 -->|No| Keep
    Merge --> Check3
    Keep --> Check3
    Check3 -->|Yes| Output
    Check3 -->|No| Filter
```

**Constraints:**
- `MERGE_GAP = 2` seconds: segments from same speaker within 2s are merged
- `MIN_SEGMENT_LENGTH = 3` seconds: minimum viable segment length
- `MAX_SEGMENT_LENGTH = 30` seconds: maximum segment length (force split if exceeded)

**Sources:** [preprocessors/Emilia/main.py:167-233]()

### Stage 4: ASR (Automatic Speech Recognition)

**Function:** `asr(vad_segments, audio)` in [preprocessors/Emilia/main.py:236-334]()

**Purpose:** Generate transcriptions for each speech segment with language detection.

**Model:** WhisperX with faster-whisper backend (CTranslate2)

**Processing Modes:**

1. **Multilingual Mode** (`multilingual_flag = true`):
   - Detect language for each segment
   - Filter segments: language must be in supported list AND confidence > 0.8
   - Batch transcribe segments grouped by language
   - Supported languages: en, zh, de, fr, ja, ko

2. **Single Language Mode** (`multilingual_flag = false`):
   - Detect language for entire audio
   - Transcribe all segments if language supported AND confidence > 0.8

**Code Flow:**
```python
# Trim audio to VAD segment boundaries
start_time = vad_segments[0]["start"]
end_time = vad_segments[-1]["end"]
temp_audio = audio["waveform"][start_frame:end_frame]

# Resample to 16kHz for Whisper
temp_audio = librosa.resample(temp_audio, orig_sr=24000, target_sr=16000)

# Detect and filter by language
language, prob = asr_model.detect_language(segment_audio)
if language in supported_languages and prob > 0.8:
    # Batch transcription
    transcribe_result = asr_model.transcribe(
        temp_audio, vad_segments,
        batch_size=batch_size, language=language
    )
```

**ASR Initialization:** [preprocessors/Emilia/main.py:534-542]()
```python
asr_model = whisper_asr.load_asr_model(
    args.whisper_arch,  # default: "medium"
    device_name,
    compute_type=args.compute_type,  # "float16" or "int8"
    threads=args.threads,
    asr_options={"initial_prompt": "..."}  # Filler words for better disfluency handling
)
```

**Initial Prompt:** Contains common filler words in multiple languages to improve transcription of natural speech:
- English: "Um, Uh, Ah. Like, you know. I mean..."
- Chinese: "嗯,呃,就,这样..."
- Japanese: "ええと、あの、ま..."
- German: "äh, hm, so, tja..."
- French: "euh, quoi, bah, ben..."

**Sources:** [preprocessors/Emilia/main.py:236-334](), [preprocessors/Emilia/main.py:533-542]()

### Stage 5: Filtering

**Functions:**
- `mos_prediction(audio, vad_list)` in [preprocessors/Emilia/main.py:337-368]()
- `filter(mos_list)` in [preprocessors/Emilia/main.py:371-388]()

**Purpose:** Quality control using DNSMOS P.835 objective quality metric.

**DNSMOS Model:** Microsoft DNS Challenge P.835 (ONNX format) - predicts Mean Opinion Score for naturalness

#### MOS Prediction

```python
# Resample to 16kHz for DNSMOS
audio = librosa.resample(audio, orig_sr=24000, target_sr=16000)

for vad in vad_list:
    start, end = int(vad["start"] * 16000), int(vad["end"] * 16000)
    segment = audio[start:end]
    
    # Predict quality score (0-5 scale)
    dnsmos = dnsmos_compute_score(segment, 16000, False)["OVRL"]
    vad["dnsmos"] = dnsmos
```

**Initialization:** [preprocessors/Emilia/main.py:555-557]()
```python
dnsmos_compute_score = dnsmos.ComputeScore(
    cfg["mos_model"]["primary_model_path"], device_name
)
```

#### Filtering Logic

**Function:** `filter(mos_list)` calls `calculate_audio_stats()` from `utils.tool`

The filtering removes segments based on:
1. **DNSMOS score**: Segments significantly below average quality
2. **Character duration**: Abnormal text-to-duration ratios (too fast/slow speech)
3. **Total duration**: Segments outside acceptable length range

**Sources:** [preprocessors/Emilia/main.py:337-388](), [preprocessors/Emilia/main.py:554-557]()

## Configuration System

### Configuration File Structure

The pipeline is configured via `config.json` at [preprocessors/Emilia/README.md:86-123]():

```json
{
    "language": {
        "multilingual": true,
        "supported": ["zh", "en", "fr", "ja", "ko", "de"]
    },
    "entrypoint": {
        "input_folder_path": "examples",
        "SAMPLE_RATE": 24000
    },
    "separate": {
        "step1": {
            "model_path": "/path/to/UVR-MDX-NET-Inst_HQ_3.onnx",
            "denoise": true,
            "margin": 44100,
            "chunks": 15,
            "n_fft": 6144,
            "dim_t": 8,
            "dim_f": 3072
        }
    },
    "mos_model": {
        "primary_model_path": "/path/to/sig_bak_ovr.onnx"
    },
    "huggingface_token": "<HUGGINGFACE_ACCESS_TOKEN>"
}
```

**Required Manual Setup:**
1. Download UVR-MDX-NET-Inst_HQ_3.onnx and set path
2. Download DNSMOS sig_bak_ovr.onnx and set path
3. Create HuggingFace access token for pyannote model
4. Set input folder path

**Auto-downloaded Models:**
- Silero VAD
- WhisperX medium

**Sources:** [preprocessors/Emilia/README.md:82-123]()

### Pipeline Execution Flow

```mermaid
graph TB
    Main["main.py __main__<br/>Parse arguments"]
    
    LoadCfg["load_cfg(config.json)<br/>Load configuration"]
    
    DetectGPU["detect_gpu()<br/>Select device"]
    
    InitModels["Model Initialization"]
    
    DiaModel["dia_pipeline<br/>pyannote/speaker-diarization-3.1"]
    ASRModel["asr_model<br/>whisper_asr.load_asr_model()"]
    VADModel["vad<br/>silero_vad.SileroVAD()"]
    SepModel["separate_predictor1<br/>separate_fast.Predictor()"]
    MOSModel["dnsmos_compute_score<br/>dnsmos.ComputeScore()"]
    
    GetFiles["get_audio_files()<br/>Scan input folder"]
    
    Process["For each audio file:<br/>main_process(audio_path)"]
    
    Export["export_to_mp3()<br/>Write MP3 + JSON"]
    
    Main --> LoadCfg
    LoadCfg --> DetectGPU
    DetectGPU --> InitModels
    
    InitModels --> DiaModel
    InitModels --> ASRModel
    InitModels --> VADModel
    InitModels --> SepModel
    InitModels --> MOSModel
    
    DiaModel --> GetFiles
    ASRModel --> GetFiles
    VADModel --> GetFiles
    SepModel --> GetFiles
    MOSModel --> GetFiles
    
    GetFiles --> Process
    Process --> Export
```

**Main Process Function:** [preprocessors/Emilia/main.py:391-451]()

The `main_process(audio_path, save_path=None, audio_name=None)` function orchestrates all six stages:

1. Creates output directory: `{input_folder}_processed/{audio_name}/`
2. Executes stages 0-5 sequentially
3. Calls `export_to_mp3(audio, filtered_list, save_path, audio_name)` to write results
4. Saves JSON metadata as `{audio_name}.json`

**Timing Decorators:** All stage functions use `@time_logger` decorator for performance monitoring.

**Sources:** [preprocessors/Emilia/main.py:391-575]()

## Output Format

### Directory Structure

For input audio `examples/sample.mp3`, the output is structured as:

```
examples_processed/
└── sample/
    ├── sample_0.mp3
    ├── sample_1.mp3
    ├── sample_2.mp3
    ├── ...
    └── sample.json
```

### Segment Files

**Audio Segments:** `{original_name}_{idx}.mp3`
- Format: MP3 (24kHz sample rate by default)
- Duration: 3-30 seconds per segment
- Content: Single-speaker, clean speech without BGM

**Metadata File:** `{original_name}.json`

```json
[
    {
        "text": "Transcription of the speech segment",
        "start": 67.18,
        "end": 74.41,
        "language": "en",
        "dnsmos": 3.44
    },
    {
        "text": "Next segment transcription",
        "start": 75.20,
        "end": 82.15,
        "language": "en",
        "dnsmos": 3.78
    }
]
```

**Index Correspondence:** Array index in JSON corresponds to `idx` in filename (e.g., index 0 → `sample_0.mp3`).

**Sources:** [preprocessors/Emilia/README.md:140-157]()

## Usage

### Basic Usage

```bash
# Activate environment
conda activate AudioPipeline

# Set GPU device
export CUDA_VISIBLE_DEVICES=0

# Run pipeline
python main.py
```

**Default behavior:** Processes all audio files in `input_folder_path` specified in `config.json`.

### Command-Line Arguments

[preprocessors/Emilia/main.py:455-490]()

```bash
python main.py \
    --input_folder_path /path/to/raw/audio \
    --config_path config.json \
    --batch_size 16 \
    --compute_type float16 \
    --whisper_arch medium \
    --threads 4
```

**Arguments:**
- `--input_folder_path`: Overrides config file input path
- `--config_path`: Path to configuration JSON (default: `config.json`)
- `--batch_size`: ASR batch size (default: 16)
- `--compute_type`: Whisper precision - `float16` (GPU) or `int8` (CPU)
- `--whisper_arch`: Whisper model size - tiny/base/small/medium/large
- `--threads`: CPU threads per worker (default: 4)

### Processing Speed

The pipeline can process **one hour of raw audio in just a few minutes** depending on hardware. The ASR stage (Stage 4) typically dominates processing time due to WhisperX inference.

**Performance Tips:**
1. Use GPU for faster processing (`compute_type=float16`)
2. Increase `batch_size` for ASR if GPU memory allows
3. Use smaller Whisper models (base/small) for faster processing at cost of accuracy
4. On CPU, use `compute_type=int8` for better performance

**Sources:** [preprocessors/Emilia/README.md:40-41](), [preprocessors/Emilia/main.py:454-575]()

### Integration with Training Pipeline

After Emilia-Pipe preprocessing, the resulting MP3 segments and JSON metadata serve as input to feature extraction processes documented in [Feature Extraction](#2.2). The extracted features (mel spectrograms, F0, energy, content embeddings) are then used for training speech generation models like MaskGCT, VALL-E, and Vevo.

**Dataset Loading Example:** Models like Vevo1.5 load Emilia data through [models/base/emilia_dataset.py]() which reads the JSON metadata structure produced by Emilia-Pipe.

**Sources:** [models/svc/vevosing/README.md:105-114](), [README.md:34-35]()

## Model Dependencies

The Emilia-Pipe pipeline relies on the following external models:

| Stage | Model | Source | License |
|-------|-------|--------|---------|
| Stage 1 | UVR-MDX-NET-Inst_HQ_3 | [TRvlvr/model_repo](https://github.com/TRvlvr/model_repo) | Open |
| Stage 2 | pyannote/speaker-diarization-3.1 | [HuggingFace](https://huggingface.co/pyannote/speaker-diarization-3.1) | MIT |
| Stage 3 | Silero VAD | [snakers4/silero-vad](https://github.com/snakers4/silero-vad) | MIT |
| Stage 4 | WhisperX (faster-whisper) | [m-bain/whisperX](https://github.com/m-bain/whisperX) | BSD |
| Stage 5 | DNSMOS P.835 | [Microsoft DNS Challenge](https://github.com/microsoft/DNS-Challenge) | MIT |

**HuggingFace Authentication:** Stage 2 requires a HuggingFace access token with permission granted to access `pyannote/speaker-diarization-3.1`. Follow the [access grant instructions](https://huggingface.co/pyannote/speaker-diarization-3.1#requirements).

**Sources:** [preprocessors/Emilia/README.md:174-181](), [preprocessors/Emilia/README.md:76-80]()

---

# Page: Feature Extraction

# Acoustic Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/tts/preprocess.py](bins/tts/preprocess.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py)
- [models/tts/base/tts_dataset.py](models/tts/base/tts_dataset.py)
- [models/tts/debatts/utils/g2p/english.py](models/tts/debatts/utils/g2p/english.py)
- [models/vocoders/gan/generator/apnet.py](models/vocoders/gan/generator/apnet.py)
- [preprocessors/Emilia/main.py](preprocessors/Emilia/main.py)
- [processors/acoustic_extractor.py](processors/acoustic_extractor.py)
- [processors/audio_features_extractor.py](processors/audio_features_extractor.py)
- [processors/descriptive_text_features_extractor.py](processors/descriptive_text_features_extractor.py)
- [processors/text_features_extractor.py](processors/text_features_extractor.py)
- [text/__init__.py](text/__init__.py)
- [utils/io.py](utils/io.py)

</details>



## Overview

Acoustic Feature Extraction is a critical component in the Amphion toolkit that processes audio data into various representations suitable for different audio synthesis tasks. These features serve as inputs to models for tasks such as Text-to-Speech (TTS), Voice Conversion (VC), Singing Voice Conversion (SVC), and Text-to-Audio (TTA).

This page documents the acoustic feature extraction system, its components, supported feature types, extraction methods, and how they integrate with the broader preprocessing pipeline. For text processing and phoneme extraction, see [Text Processing and Phoneme Extraction](#4.2).

Sources: [processors/acoustic_extractor.py:1-5]()

## System Architecture

The acoustic feature extraction system in Amphion is designed to process raw audio data into standardized formats that can be used by various models. The system offers both a functional API (in `acoustic_extractor.py`) and an object-oriented API (in `audio_features_extractor.py`).

```mermaid
flowchart TD
    AudioInput["Raw Audio Input"] --> PreProcess["Audio Preprocessing\n(Resampling, Trimming)"]
    PreProcess --> FeatureExtraction["Feature Extraction Layer"]
    
    subgraph "Feature Extraction Layer"
        MelExtraction["Mel Spectrogram Extraction"]
        PitchExtraction["F0/Pitch Extraction"]
        EnergyExtraction["Energy Extraction"]
        DurationExtraction["Duration Extraction"]
        TokenExtraction["Acoustic Token Extraction"]
        LinearExtraction["Linear Spectrogram Extraction"]
        AmplPhaseExtraction["Amplitude/Phase Extraction"]
    end
    
    FeatureExtraction --> PostProcess["Post-processing\n(Normalization, Statistics)"]
    PostProcess --> FeatureStorage["Feature Storage"]
```

The system follows a modular design where different types of features can be extracted independently based on configuration settings.

Sources: [processors/acoustic_extractor.py:30-51](), [processors/audio_features_extractor.py:1-17]()

## Feature Types

Amphion supports the extraction of various acoustic features from audio:

| Feature Type | Description | Extraction Function | Storage Format |
|--------------|-------------|---------------------|----------------|
| Mel Spectrogram | Time-frequency representation using mel scale | `extract_mel_features()` | NumPy array |
| Linear Spectrogram | Linear-scale spectrogram | `extract_linear_features()` | NumPy array |
| F0/Pitch | Fundamental frequency contour | `f0.get_f0()` | NumPy array |
| Energy | Frame-level energy | `audio.energy()` | NumPy array |
| Duration | Phoneme durations | `duration.get_duration()` | NumPy array |
| UV flag | Voiced/unvoiced flags | From pitch values | NumPy array |
| Acoustic tokens | Discrete tokens (e.g., Encodec) | `extract_encodec_token()` | NumPy array |
| Amplitude/Phase | Complex spectrogram components | `amplitude_phase_spectrum()` | NumPy arrays |

These features can be extracted with different methods and configurations as specified in the preprocessing configuration.

Sources: [processors/acoustic_extractor.py:97-222](), [processors/audio_features_extractor.py:40-102]()

## Feature Extraction Process

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as "Preprocessor (preprocess.py)"
    participant AcousticExtractor as "AcousticExtractor"
    participant AudioUtils as "Audio Utils"
    participant STFT as "STFT Processor"
    participant FeatureStorage as "Feature Storage"

    User->>Preprocessor: Configure and run preprocessing
    Preprocessor->>AcousticExtractor: extract_acoustic_features()
    
    loop For each utterance
        AcousticExtractor->>AudioUtils: load_audio_torch()
        AudioUtils-->>AcousticExtractor: wav_torch
        
        alt Extract Mel Spectrogram
            AcousticExtractor->>STFT: extract_mel_features()
            STFT-->>AcousticExtractor: mel
            AcousticExtractor->>FeatureStorage: save_feature(mel_dir)
        end
        
        alt Extract Pitch
            AcousticExtractor->>AudioUtils: get_f0()
            AudioUtils-->>AcousticExtractor: pitch
            AcousticExtractor->>FeatureStorage: save_feature(pitch_dir)
        end
        
        alt Extract Energy
            AcousticExtractor->>AudioUtils: energy()
            AudioUtils-->>AcousticExtractor: energy
            AcousticExtractor->>FeatureStorage: save_feature(energy_dir)
        end
        
        alt Extract Duration
            AcousticExtractor->>AudioUtils: get_duration()
            AudioUtils-->>AcousticExtractor: durations
            AcousticExtractor->>FeatureStorage: save_feature(duration_dir)
        end
    end
    
    Preprocessor->>AcousticExtractor: Calculate feature statistics
    AcousticExtractor->>FeatureStorage: Save statistics files
```

The feature extraction process is driven by configuration parameters and is typically executed as part of the preprocessing pipeline for a dataset.

Sources: [processors/acoustic_extractor.py:225-365](), [bins/tts/preprocess.py:28-51]()

## Key Components

### Acoustic Extractor

The core component responsible for extracting acoustic features from audio files. It supports various extraction methods and can process either single utterances or batches of utterances.

```mermaid
classDiagram
    class extract_utt_acoustic_features_parallel {
        +extract features using multiple processes
    }
    
    class extract_utt_acoustic_features_serial {
        +extract features serially
    }
    
    class __extract_utt_acoustic_features {
        +extract features for a single utterance
    }
    
    class task_specific_extractors {
        +extract_utt_acoustic_features_tts()
        +extract_utt_acoustic_features_svc()
        +extract_utt_acoustic_features_vocoder()
        +extract_utt_acoustic_features_tta()
    }
    
    extract_utt_acoustic_features_parallel --> __extract_utt_acoustic_features
    extract_utt_acoustic_features_serial --> __extract_utt_acoustic_features
    task_specific_extractors --> __extract_utt_acoustic_features
```

The extractor functions differ slightly based on the task type (TTS, SVC, vocoder, etc.), allowing for task-specific customization of feature extraction.

Sources: [processors/acoustic_extractor.py:30-94](), [processors/acoustic_extractor.py:225-376]()

### AudioFeaturesExtractor Class

A more modern, object-oriented API for feature extraction that can leverage GPU acceleration for faster processing.

```mermaid
classDiagram
    class AudioFeaturesExtractor {
        -cfg
        +__init__(cfg)
        +get_mel_spectrogram(wavs)
        +get_f0(wavs, wav_lens, use_interpolate, return_uv)
        +get_energy(wavs, mel_spec)
        +get_whisper_features(wavs, target_frame_len)
        +get_contentvec_features(wavs, target_frame_len)
        +get_wenet_features(wavs, target_frame_len, wav_lens)
        +get_hubert_features(wavs)
    }
```

This class provides a convenient interface for extracting different types of features and also supports content features from pretrained models.

Sources: [processors/audio_features_extractor.py:32-174]()

## Feature Normalization and Statistics

Amphion provides several methods for normalizing acoustic features and calculating their statistics:

1. **Min-max normalization** for mel spectrograms:
   - Calculates dataset-level min and max values for each mel band
   - Normalizes mel values to the range [-1, 1]

2. **Mean-std normalization** for pitch and energy:
   - Calculates global or speaker-specific statistics
   - Applies z-score normalization

3. **Speaker-level statistics**:
   - Calculates separate statistics for each speaker
   - Enables more natural synthesis by preserving speaker characteristics

```mermaid
flowchart TD
    subgraph "Feature Normalization Flow"
        Extract["Extract Features"] --> CalcStats["Calculate Statistics"]
        CalcStats --> SaveStats["Save Statistics Files"]
        SaveStats --> ApplyNorm["Apply Normalization"]
    end
    
    subgraph "Statistics Types"
        GlobalStats["Global Statistics"]
        SpeakerStats["Speaker-specific Statistics"]
        VoicedStats["Voiced-only Statistics"]
        TotalStats["Complete Statistics"]
    end
    
    CalcStats --> GlobalStats
    CalcStats --> SpeakerStats
    CalcStats --> VoicedStats
    CalcStats --> TotalStats
```

These normalization methods ensure consistent feature scales across datasets and speakers, which is crucial for model training stability.

Sources: [processors/acoustic_extractor.py:452-575](), [processors/acoustic_extractor.py:578-844]()

## Integration with Preprocessing Pipeline

The acoustic feature extraction is integrated into the overall preprocessing pipeline as shown below:

```mermaid
flowchart TD
    subgraph "Preprocessing Pipeline"
        direction LR
        PrepareDatasets["Prepare Datasets"] -->|"train.json, test.json"| ExtractFeatures
        
        subgraph "ExtractFeatures[Feature Extraction]"
            AcousticFeatures["Acoustic Features"] --> FeatureStats["Calculate Statistics"]
            ContentFeatures["Content Features"]
            PhonemeFeatures["Phoneme Sequences"]
        end
        
        ExtractFeatures --> NormalizeFeatures["Normalize Features"]
        NormalizeFeatures --> ReadyForTraining["Ready for Training"]
    end
```

The preprocessing pipeline in `bins/tts/preprocess.py` orchestrates the entire process:
1. Dataset preparation and split into train/test sets
2. Extraction of acoustic features for each utterance
3. Calculation of feature statistics for normalization
4. Optional data augmentation with feature copying
5. Extraction of content features and phoneme sequences

Sources: [bins/tts/preprocess.py:94-226]()

## Configuration Options

Acoustic feature extraction is highly configurable through the `preprocess` section of the configuration file. Key configuration options include:

| Option | Description | Default |
|--------|-------------|---------|
| `sample_rate` | Target audio sample rate | 24000 |
| `n_fft` | FFT size for spectrograms | 1024 |
| `win_size` | Window size for STFT | 1024 |
| `hop_size` | Hop size for STFT | 256 |
| `n_mel` | Number of mel bands | 80 |
| `fmin` | Minimum frequency for mel scale | 0 |
| `fmax` | Maximum frequency for mel scale | 8000 |
| `extract_mel` | Whether to extract mel spectrograms | true |
| `extract_pitch` | Whether to extract pitch | true |
| `extract_energy` | Whether to extract energy | true |
| `extract_duration` | Whether to extract phoneme durations | false |
| `mel_extract_mode` | Method for mel extraction | "taco" |
| `energy_extract_mode` | Method for energy extraction | "from_mel" |
| `pitch_extract_mode` | Method for pitch extraction | "pyin" |
| `mel_min_max_norm` | Whether to apply min-max normalization to mel | false |
| `pitch_norm` | Whether to normalize pitch | false |
| `energy_norm` | Whether to normalize energy | false |

These options allow for flexible customization of the extraction process based on the specific requirements of downstream models.

Sources: [processors/acoustic_extractor.py:97-222](), [bins/tts/preprocess.py:28-51]()

## Usage in Model Training

Extracted acoustic features are used in model training through dataset classes that load and process the features. For example, the `TTSDataset` class loads various acoustic features based on configuration:

```mermaid
flowchart TD
    subgraph "Feature Usage in Models"
        TTSDataset["TTSDataset"] --> LoadConfig["Load Configuration"]
        LoadConfig --> LoadFeatures["Load Features"]
        
        subgraph "Features Loaded"
            MelSpec["Mel Spectrogram"]
            LinearSpec["Linear Spectrogram"]
            Pitch["Pitch/F0"]
            Energy["Energy"]
            Audio["Raw Audio"]
            PhoneSeq["Phone Sequence"]
        end
        
        LoadFeatures --> ProcessFeatures["Process Features\n(Normalize, Align Length)"]
        ProcessFeatures --> ModelInput["Prepare Model Input"]
    end
```

The dataset class handles loading features from disk, applying normalization, and aligning feature lengths to create consistent model inputs.

Sources: [models/tts/base/tts_dataset.py:31-295]()

## Common Usage Examples

### Example: Basic Acoustic Feature Extraction

```python
# In a preprocessing script:
from processors import acoustic_extractor

# Extract features for a dataset
acoustic_extractor.extract_utt_acoustic_features_serial(metadata, dataset_output, cfg)

# Calculate statistics for normalization
acoustic_extractor.cal_mel_min_max(dataset, output_path, cfg)
acoustic_extractor.cal_pitch_statistics(dataset, output_path, cfg)
acoustic_extractor.cal_energy_statistics(dataset, output_path, cfg)
```

### Example: Using the AudioFeaturesExtractor Class

```python
# For on-the-fly feature extraction:
from processors.audio_features_extractor import AudioFeaturesExtractor

# Initialize extractor
extractor = AudioFeaturesExtractor(cfg)

# Extract features
mel_spec = extractor.get_mel_spectrogram(wav_tensor)
f0, uv = extractor.get_f0(wav_tensor, return_uv=True)
energy = extractor.get_energy(wav_tensor, mel_spec)
```

Sources: [processors/audio_features_extractor.py:40-102](), [bins/tts/preprocess.py:162-181]()

## Summary

The acoustic feature extraction system in Amphion provides a comprehensive toolkit for extracting various acoustic features from audio data. These features serve as crucial inputs for audio, speech, and music generation models. The system offers flexibility in feature types, extraction methods, and normalization options, making it adaptable to different task requirements.

Understanding how to configure and use this system is essential for effectively preprocessing data for model training and for implementing custom feature extraction pipelines for specific tasks.

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/README.md](egs/tts/README.md)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This document provides an overview of the Text-to-Speech (TTS) capabilities in Amphion. TTS systems convert written text into natural-sounding speech audio. Amphion supports multiple TTS model architectures, ranging from classical non-autoregressive models to modern zero-shot approaches using neural codecs and diffusion models.

For detailed documentation on specific models:
- MaskGCT: See [MaskGCT](#3.1)
- VALL-E and VALL-E V2: See [VALL-E and VALL-E V2](#3.2)
- VITS: See [VITS](#3.3)
- FastSpeech2, Jets, NaturalSpeech2, Vevo-TTS: See [Other TTS Models](#3.4)

For information on voice conversion (VC) or singing voice conversion (SVC), see [Voice Conversion (VC)](#4) and [Singing Voice Conversion (SVC)](#5).

Sources: [README.md:1-212](), [egs/tts/README.md:1-14]()

## Supported Models

Amphion implements eight distinct TTS architectures, each with different strengths and use cases. The following table summarizes the key characteristics:

| Model | Type | Key Features | Code Reference |
|-------|------|--------------|----------------|
| **MaskGCT** | Non-autoregressive (mask-based) | No alignment needed, two-stage (T2S + S2A), SOTA zero-shot | [models/tts/maskgct/]()|
| **VALL-E / VALL-E V2** | Autoregressive + Non-autoregressive | Codec LM, zero-shot, two-stage (AR + NAR) | [egs/tts/VALLE/]() |
| **VITS** | End-to-end VAE+GAN | Direct waveform generation, no vocoder needed | [egs/tts/VITS/]() |
| **Vevo-TTS** | Autoregressive + Flow-matching | Zero-shot, controllable timbre and style, dual transformers | [models/vc/vevo/]() |
| **FastSpeech2** | Non-autoregressive (duration-based) | Feed-forward Transformer, duration prediction | [egs/tts/FastSpeech2/]() |
| **Jets** | End-to-end (joint training) | FastSpeech2 + HiFi-GAN with alignment module | [egs/tts/Jets/]() |
| **NaturalSpeech2** | Latent diffusion | Natural-sounding, under development | [egs/tts/NaturalSpeech2/]() |
| **DualCodec-VALLE** | Codec LM (low frame rate) | 12.5Hz tokens, super fast generation | [models/codec/dualcodec/]() |

Sources: [README.md:59-67](), [egs/tts/README.md:6-11]()

## Architecture Patterns

### Model Architecture Organization

```mermaid
graph TB
    subgraph NonAR["Non-Autoregressive Models"]
        FS2["FastSpeech2<br/>egs/tts/FastSpeech2/<br/>Duration prediction"]
        MaskGCT["MaskGCT<br/>models/tts/maskgct/<br/>Mask-and-predict"]
    end
    
    subgraph AR["Autoregressive Models"]
        VALLE["VALL-E<br/>egs/tts/VALLE/<br/>AR stage: Semantic tokens"]
        VevoTTS["Vevo-TTS<br/>models/vc/vevo/<br/>T2SLlama: 780M params"]
    end
    
    subgraph NAR["Non-AR Refinement"]
        VALLE_NAR["VALL-E NAR stage<br/>Acoustic tokens"]
        VevoFM["Vevo Flow-matching<br/>DiffLlama: 350M params"]
    end
    
    subgraph EndToEnd["End-to-End Models"]
        VITS["VITS<br/>egs/tts/VITS/<br/>VAE + Flow + GAN"]
        Jets["Jets<br/>egs/tts/Jets/<br/>FS2 + HiFi-GAN"]
    end
    
    subgraph Diffusion["Diffusion Models"]
        NS2["NaturalSpeech2<br/>egs/tts/NaturalSpeech2/<br/>Latent diffusion"]
    end
    
    VALLE -->|"Semantic codes"| VALLE_NAR
    VevoTTS -->|"Content-style tokens"| VevoFM
    
    FS2 -->|"Mel-spectrogram"| Vocoder["Vocoder Layer<br/>BigVGAN/HiFi-GAN/Vocos"]
    MaskGCT -->|"Acoustic tokens → Mel"| Vocoder
    VALLE_NAR -->|"Audio codes → Mel"| Vocoder
    VevoFM -->|"Mel-spectrogram"| Vocoder
    NS2 -->|"Mel-spectrogram"| Vocoder
    
    VITS -->|"Direct waveform"| Output["Audio Output"]
    Jets -->|"Direct waveform"| Output
    Vocoder -->|"Waveform"| Output
```

**Architecture Patterns in TTS Models**

This diagram illustrates how Amphion's TTS models are organized by architectural approach. Non-autoregressive models (FastSpeech2, MaskGCT) generate representations in parallel, while autoregressive models (VALL-E, Vevo-TTS) generate sequentially. Two-stage models combine AR for coarse prediction with non-AR refinement. End-to-end models (VITS, Jets) generate waveforms directly without separate vocoding.

Sources: [README.md:59-67]()

### Two-Stage Generation Pipeline

Several modern TTS models employ a two-stage generation approach:

1. **Text-to-Semantic (T2S)**: Converts text/phonemes to semantic or content representations
2. **Semantic-to-Acoustic (S2A)**: Converts semantic representations to acoustic features (mel-spectrograms)

```mermaid
graph LR
    Input["Text Input<br/>'Hello world'"]
    
    subgraph Stage1["Stage 1: Text-to-Semantic (T2S)"]
        Phone["Phoneme Sequence<br/>phonemizer"]
        T2S["T2S Model<br/>AR Transformer"]
        Semantic["Semantic Tokens<br/>Content/Content-Style"]
    end
    
    subgraph Stage2["Stage 2: Semantic-to-Acoustic (S2A)"]
        S2A["S2A Model<br/>Flow-matching/NAR"]
        Acoustic["Acoustic Features<br/>Mel-spectrogram"]
    end
    
    Vocoder["Vocoder<br/>models/vocoder/"]
    Output["Audio Waveform"]
    
    Input --> Phone
    Phone --> T2S
    T2S --> Semantic
    Semantic --> S2A
    S2A --> Acoustic
    Acoustic --> Vocoder
    Vocoder --> Output
    
    RefAudio["Reference Audio<br/>(Zero-shot)"]
    RefAudio -.->|"Speaker/Style embedding"| S2A
```

**Two-Stage TTS Generation Pipeline**

Models like MaskGCT, VALL-E, and Vevo-TTS use this two-stage approach for better controllability and quality. The T2S stage handles linguistic content while the S2A stage handles acoustic details and speaker characteristics.

Sources: [README.md:65-67]()

## Components and Dependencies

### Neural Audio Codecs and Tokenizers

TTS models in Amphion rely on various tokenization strategies to convert continuous audio into discrete representations:

```mermaid
graph TB
    subgraph AudioInput["Audio Input"]
        Waveform["Speech Waveform<br/>24kHz sampling rate"]
    end
    
    subgraph Extractors["Feature Extractors"]
        W2V["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0<br/>Self-supervised features"]
        Whisper["Whisper<br/>whisper-large-v2<br/>ASR features"]
    end
    
    subgraph Tokenizers["Neural Tokenizers"]
        DualCodec["DualCodec<br/>models/codec/dualcodec/<br/>Semantic: 16384 vocab<br/>Acoustic: 8-12 RVQ<br/>12.5Hz or 25Hz"]
        ContentTok["Content Tokenizer<br/>models/vc/vevo/<br/>Vocab: 32<br/>High-level content"]
        ContentStyleTok["Content-Style Tokenizer<br/>models/vc/vevo/<br/>Vocab: 8192<br/>Content + style"]
    end
    
    subgraph TTSModels["TTS Models"]
        VALLE["VALL-E<br/>Uses DualCodec tokens"]
        MaskGCT["MaskGCT<br/>Uses acoustic tokens"]
        VevoTTS["Vevo-TTS<br/>Uses Content + Content-Style"]
    end
    
    Waveform --> W2V
    Waveform --> Whisper
    
    W2V --> DualCodec
    W2V --> ContentTok
    W2V --> ContentStyleTok
    
    Whisper --> ContentTok
    
    DualCodec -->|"Discrete codes"| VALLE
    DualCodec -->|"Acoustic tokens"| MaskGCT
    ContentTok -->|"32-vocab tokens"| VevoTTS
    ContentStyleTok -->|"8192-vocab tokens"| VevoTTS
```

**Neural Audio Codec Dependencies for TTS**

This diagram shows how different TTS models depend on specific neural audio codecs. DualCodec provides dual-path encoding for VALL-E, while Vevo models use specialized tokenizers with different vocabulary sizes for different levels of information.

Sources: [README.md:78-80](), [models/codec/dualcodec/README.md:1-1]()

### Vocoder Integration

All non-end-to-end TTS models require a vocoder to convert mel-spectrograms to waveforms:

| Vocoder | Type | Use Cases | Implementation |
|---------|------|-----------|----------------|
| **BigVGAN** | GAN-based | High fidelity, general purpose | [egs/vocoder/gan/bigvgan/]() |
| **HiFi-GAN** | GAN-based | Fast, widely used | [egs/vocoder/gan/hifigan/]() |
| **Vocos** | GAN-based | Vevo family default | [egs/vocoder/vocos/]() |
| **WaveGlow** | Flow-based | Invertible, deterministic | [egs/vocoder/flow/waveglow/]() |
| **NSF-HiFiGAN** | GAN-based | Source-filter theory | [egs/vocoder/gan/nsf_hifigan/]() |

Sources: [README.md:96-102]()

## Workflow Overview

### Data Preparation

TTS training relies on the Emilia dataset and preprocessing pipeline:

```mermaid
graph LR
    Raw["Raw Audio<br/>Video platforms"]
    
    subgraph EmiliaPipe["Emilia-Pipe<br/>preprocessors/Emilia/"]
        S0["Standardization<br/>24kHz, mono"]
        S1["Source Separation<br/>Remove BGM"]
        S2["Diarization<br/>Single speaker"]
        S3["VAD<br/>3-30s segments"]
        S4["ASR<br/>WhisperX"]
        S5["Filtering<br/>DNSMOS"]
    end
    
    Emilia["Emilia Dataset<br/>215.6k hours<br/>6 languages"]
    
    Features["Feature Extraction<br/>processors/acoustic_extractor.py<br/>processors/audio_features_extractor.py"]
    
    Processed["Processed Features<br/>processed_dir/<dataset>/<br/>mel/, f0/, energy/"]
    
    Raw --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> Emilia
    Emilia --> Features
    Features --> Processed
```

**TTS Data Preparation Pipeline**

Sources: [preprocessors/Emilia/README.md:52-61](), [README.md:118-119]()

### Training Workflow

```mermaid
graph TB
    Config["Configuration<br/>exp_config.json<br/>Model hyperparameters"]
    
    Dataset["TTSDataset<br/>models/base/base_dataset.py<br/>Dynamic batching<br/>Lazy loading"]
    
    Trainer["TTSTrainer<br/>models/tts/base/tts_trainer.py<br/>OR VALLETrainer<br/>models/tts/valle/valle_trainer.py"]
    
    Components["Training Components"]
    
    subgraph TrainingLoop["Training Loop"]
        Optimizer["Optimizers<br/>ScaledAdam, AdamW<br/>optimizers/"]
        Scheduler["Schedulers<br/>Eden, Noam<br/>schedulers/"]
        Accelerator["HF Accelerate<br/>Multi-GPU support"]
    end
    
    Checkpoint["Model Checkpoints<br/>log_dir/exp_name/checkpoint/<br/>epoch-*.pt"]
    
    TensorBoard["TensorBoard Logs<br/>Training metrics<br/>Loss curves"]
    
    Config --> Trainer
    Dataset --> Trainer
    Trainer --> Components
    Components --> Optimizer
    Components --> Scheduler
    Components --> Accelerator
    
    Trainer --> Checkpoint
    Trainer --> TensorBoard
```

**TTS Training Workflow Architecture**

The training workflow uses hierarchical configuration files, specialized trainer classes for different model types (TTSTrainer for standard models, VALLETrainer for codec-based models), and HuggingFace Accelerate for distributed training across multiple GPUs.

Sources: [README.md:127-171]()

### Inference Pipeline

```mermaid
graph TB
    Input["Input"]
    
    subgraph InputTypes["Input Types"]
        Text["Text<br/>'Hello world'"]
        RefAudio["Reference Audio<br/>Speaker/Style"]
    end
    
    subgraph InferenceScript["Inference Scripts"]
        TTSInfer["bins/tts/inference.py<br/>Standard TTS"]
        VALLEInfer["egs/tts/VALLE/inference.py<br/>VALL-E specific"]
        MaskGCTInfer["models/tts/maskgct/infer_maskgct.py<br/>MaskGCT specific"]
        VevoInfer["models/vc/vevo/infer_vevo_tts.py<br/>Vevo-TTS specific"]
    end
    
    subgraph Processing["Audio Processing"]
        Phonemizer["phonemizer<br/>Text → Phonemes"]
        FeatureExt["Feature Extraction<br/>F0, Energy, Mel"]
        Segmentation["Segmentation<br/>Handle long inputs"]
    end
    
    subgraph Generation["Generation"]
        ModelLoad["Load Model<br/>From checkpoint"]
        T2S["T2S Stage<br/>(if applicable)"]
        S2A["S2A Stage<br/>(if applicable)"]
        Vocoder["Vocoder<br/>Mel → Waveform"]
    end
    
    Output["Generated Audio<br/>output_dir/*.wav"]
    
    Input --> Text
    Input --> RefAudio
    
    Text --> Phonemizer
    RefAudio --> FeatureExt
    
    Phonemizer --> ModelLoad
    FeatureExt --> ModelLoad
    
    ModelLoad --> T2S
    T2S --> S2A
    S2A --> Vocoder
    
    Vocoder --> Output
```

**TTS Inference Pipeline**

Different TTS models have specialized inference scripts but follow a common pattern: text preprocessing, model loading, generation (potentially multi-stage), and vocoding. Zero-shot models additionally process reference audio to extract speaker/style embeddings.

Sources: [README.md:160-171]()

## Training Entry Points

The following scripts serve as entry points for training different TTS models:

| Script | Purpose | Model Type |
|--------|---------|------------|
| [bins/tts/preprocess.py]() | Feature extraction and preprocessing | All models |
| [bins/tts/train.py]() | Standard TTS training | FastSpeech2, Jets, NS2 |
| [egs/tts/VALLE/run.sh]() | VALL-E training pipeline | VALL-E |
| [models/tts/maskgct/train_maskgct.sh]() | MaskGCT training | MaskGCT |
| [models/vc/vevo/README.md]() | Vevo-TTS training recipe | Vevo-TTS |

Sources: [README.md:162-164]()

## Evaluation

TTS model quality is evaluated using multiple metrics across different aspects:

**F0 Modeling**: F0 Pearson Coefficients (fpc), F0 Root Mean Square Error (f0rmse), Voiced/Unvoiced F1 Score (v_uv_f1)

**Energy Modeling**: Energy Root Mean Square Error (energy_rmse), Energy Pearson Coefficients (energy_pc)

**Intelligibility**: Word Error Rate (WER), Character Error Rate (CER) calculated using Whisper

**Spectrogram Distortion**: Mel Cepstral Distortion (MCD), Perceptual Evaluation of Speech Quality (PESQ), Fréchet Audio Distance (FAD), Short Time Objective Intelligibility (STOI)

**Speaker Similarity**: Cosine similarity calculated using RawNet3, WavLM, or Resemblyzer embeddings

Evaluation is performed using [egs/metrics/README.md]() and [bins/calc_metrics.py](). For detailed documentation, see [Evaluation and Metrics](#9).

Sources: [README.md:103-114]()

## Model Comparison

The following table provides guidance on model selection:

| Use Case | Recommended Model | Reason |
|----------|-------------------|--------|
| Zero-shot TTS (SOTA) | MaskGCT | No alignment needed, best zero-shot performance |
| Zero-shot with style control | Vevo-TTS | Controllable timbre and style, dual-stage |
| Fast inference | DualCodec-VALLE | 12.5Hz tokens, super fast generation |
| End-to-end (no vocoder) | VITS | Direct waveform, single-stage |
| Classical approach | FastSpeech2 | Well-established, reliable |
| Research/Development | NaturalSpeech2 | Latest diffusion-based approach |

Sources: [README.md:59-67]()

## Code Organization

TTS-related code is organized as follows:

```
Amphion/
├── models/
│   ├── tts/
│   │   ├── base/
│   │   │   ├── base_tts_dataset.py       # Base dataset class
│   │   │   ├── tts_trainer.py            # Base trainer class
│   │   │   └── tts_inferece.py           # Base inference
│   │   ├── maskgct/                      # MaskGCT implementation
│   │   ├── valle/                        # VALL-E implementation
│   │   │   └── valle_trainer.py          # VALL-E specific trainer
│   │   └── ...
│   ├── vc/vevo/                          # Vevo (includes TTS)
│   └── codec/dualcodec/                  # DualCodec tokenizer
├── egs/
│   └── tts/
│       ├── FastSpeech2/
│       ├── VITS/
│       ├── VALLE/
│       ├── NaturalSpeech2/
│       ├── Jets/
│       └── README.md                     # TTS recipe overview
├── bins/
│   └── tts/
│       ├── preprocess.py                 # Preprocessing script
│       ├── train.py                      # Training script
│       └── inference.py                  # Inference script
└── preprocessors/
    └── Emilia/                           # Emilia dataset preprocessing
```

Sources: [egs/tts/README.md:1-14]()

---

# Page: MaskGCT

# MaskGCT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/tts/maskgct/README.md](models/tts/maskgct/README.md)
- [models/tts/maskgct/gradio_demo.py](models/tts/maskgct/gradio_demo.py)
- [models/tts/maskgct/maskgct_demo.ipynb](models/tts/maskgct/maskgct_demo.ipynb)
- [models/tts/maskgct/maskgct_inference.py](models/tts/maskgct/maskgct_inference.py)
- [models/tts/maskgct/maskgct_utils.py](models/tts/maskgct/maskgct_utils.py)
- [models/tts/maskgct/requirements.txt](models/tts/maskgct/requirements.txt)

</details>



## Purpose and Scope

This page documents **MaskGCT** (Masked Generative Codec Transformer), a fully non-autoregressive zero-shot Text-to-Speech model implemented in Amphion. MaskGCT eliminates the need for explicit text-to-speech alignment information and phone-level duration prediction through a two-stage mask-and-predict paradigm.

For other TTS models in Amphion, see [Other TTS Models](#3.4). For VALL-E's codec language model approach, see [VALL-E and VALL-E V2](#3.2). For the Emilia dataset used to train MaskGCT, see [Emilia Dataset and Preprocessing Pipeline](#2.1).

**Sources:** [models/tts/maskgct/README.md:1-14]()

---

## Architecture Overview

MaskGCT operates in two sequential stages: **Text-to-Semantic (T2S)** and **Semantic-to-Acoustic (S2A)**. The T2S stage predicts semantic tokens from text and prompt semantic tokens, while the S2A stage generates acoustic tokens conditioned on the predicted semantic tokens. Both stages use mask-and-predict generation, enabling parallel token generation during inference.

```mermaid
graph TB
    subgraph Input["Input Data"]
        PromptWav["Prompt Audio<br/>(16kHz for semantic,<br/>24kHz for acoustic)"]
        PromptText["Prompt Text<br/>(transcription)"]
        TargetText["Target Text<br/>(to synthesize)"]
    end
    
    subgraph Preprocessing["Preprocessing & Feature Extraction"]
        G2P["g2p_<br/>phoneme conversion"]
        W2VProcessor["SeamlessM4TFeatureExtractor<br/>facebook/w2v-bert-2.0"]
    end
    
    subgraph SemanticPipeline["Stage 1: Text-to-Semantic (T2S)"]
        W2VBERT["Wav2Vec2BertModel<br/>facebook/w2v-bert-2.0<br/>Extract layer 17 features"]
        Normalize["Normalize<br/>mean/std from stats"]
        RepCodec["RepCodec<br/>Semantic codec<br/>Quantize to codes"]
        MaskGCT_T2S["MaskGCT_T2S<br/>reverse_diffusion()<br/>Predict semantic tokens"]
    end
    
    subgraph AcousticPipeline["Stage 2: Semantic-to-Acoustic (S2A)"]
        CodecEncoder["CodecEncoder<br/>Encode prompt audio"]
        Quantizer["Quantizer<br/>RVQ to acoustic codes"]
        MaskGCT_S2A_1layer["MaskGCT_S2A (1-layer)<br/>Predict first quantizer"]
        MaskGCT_S2A_full["MaskGCT_S2A (full)<br/>Predict all 12 quantizers"]
        CodecDecoder["CodecDecoder<br/>vq2emb + decode<br/>Generate waveform"]
    end
    
    subgraph Output["Output"]
        GeneratedAudio["Generated Audio<br/>24kHz waveform"]
    end
    
    PromptWav -->|16kHz| W2VProcessor
    PromptWav -->|24kHz| CodecEncoder
    PromptText --> G2P
    TargetText --> G2P
    
    W2VProcessor --> W2VBERT
    W2VBERT -->|hidden_states[17]| Normalize
    Normalize --> RepCodec
    
    RepCodec -->|prompt semantic codes| MaskGCT_T2S
    G2P -->|phone_ids| MaskGCT_T2S
    MaskGCT_T2S -->|predicted semantic codes| MaskGCT_S2A_1layer
    
    CodecEncoder --> Quantizer
    Quantizer -->|prompt acoustic codes| MaskGCT_S2A_1layer
    
    MaskGCT_S2A_1layer -->|1st layer codes| MaskGCT_S2A_full
    Quantizer -->|prompt acoustic codes| MaskGCT_S2A_full
    MaskGCT_T2S -->|semantic codes| MaskGCT_S2A_full
    
    MaskGCT_S2A_full -->|12-layer acoustic codes| CodecDecoder
    CodecDecoder --> GeneratedAudio
```

**Diagram: MaskGCT Two-Stage Inference Pipeline**

The pipeline processes prompt audio at two sample rates: 16kHz for semantic feature extraction via W2V-BERT, and 24kHz for acoustic codec encoding. Text inputs are converted to phoneme IDs using the `g2p_()` function. The T2S model performs mask-and-predict diffusion to generate semantic tokens, which then condition the S2A stage. The S2A stage uses a two-pass approach: first predicting the coarse (1st layer) quantizer, then all 12 quantizer layers.

**Sources:** [models/tts/maskgct/maskgct_demo.ipynb:93-243](), [models/tts/maskgct/maskgct_utils.py:75-278](), [models/tts/maskgct/README.md:12-20]()

---

## Model Components

### Semantic Codec System

The semantic codec converts continuous speech representations into discrete semantic tokens using a two-step process: feature extraction with W2V-BERT followed by vector quantization with RepCodec.

```mermaid
graph LR
    subgraph SemanticFeatureExtraction["Semantic Feature Extraction"]
        Audio16k["Audio<br/>16kHz"]
        Processor["SeamlessM4TFeatureExtractor<br/>processor()"]
        InputFeatures["input_features<br/>attention_mask"]
        W2VBERT["Wav2Vec2BertModel<br/>from_pretrained<br/>'facebook/w2v-bert-2.0'"]
        HiddenStates["hidden_states[17]<br/>Layer 17 features"]
        NormMean["semantic_mean<br/>from wav2vec2bert_stats.pt"]
        NormStd["semantic_std<br/>from wav2vec2bert_stats.pt"]
        NormalizedFeat["Normalized features<br/>(feat - mean) / std"]
    end
    
    subgraph VectorQuantization["Vector Quantization"]
        RepCodec["RepCodec<br/>semantic codec model"]
        Quantize["quantize()<br/>method"]
        SemanticCode["semantic_code<br/>Discrete token IDs"]
        RecFeat["rec_feat<br/>Reconstructed features"]
    end
    
    Audio16k --> Processor
    Processor --> InputFeatures
    InputFeatures --> W2VBERT
    W2VBERT -->|output_hidden_states=True| HiddenStates
    HiddenStates --> NormalizedFeat
    NormMean --> NormalizedFeat
    NormStd --> NormalizedFeat
    NormalizedFeat --> Quantize
    RepCodec --> Quantize
    Quantize --> SemanticCode
    Quantize --> RecFeat
```

**Diagram: Semantic Codec Architecture**

The semantic codec is implemented in the `build_semantic_model()` and `build_semantic_codec()` functions. W2V-BERT's layer 17 features are normalized using pre-computed statistics stored in `wav2vec2bert_stats.pt`, then quantized by `RepCodec` to produce discrete semantic token IDs. This provides a semantic representation that captures linguistic content while abstracting away acoustic details.

**Sources:** [models/tts/maskgct/maskgct_utils.py:46-62](), [models/tts/maskgct/maskgct_demo.ipynb:111-163](), [models/tts/maskgct/gradio_demo.py:99-115]()

### Acoustic Codec System

The acoustic codec uses a dual-component architecture to convert speech waveforms to discrete acoustic tokens and reconstruct waveforms from these tokens.

| Component | Class | Purpose | Configuration |
|-----------|-------|---------|---------------|
| Encoder | `CodecEncoder` | Encode 24kHz audio to latent embedding | `cfg.model.acoustic_codec.encoder` |
| Decoder | `CodecDecoder` | Decode acoustic tokens to waveform | `cfg.model.acoustic_codec.decoder` |
| Quantizer | `codec_decoder.quantizer` | RVQ with 12 quantizers | Part of decoder |

The encoder produces a continuous latent representation, which is then quantized by the decoder's RVQ (Residual Vector Quantization) module into 12 layers of discrete codes. During synthesis, `vq2emb()` converts the discrete codes back to embeddings, and the decoder reconstructs the final waveform.

**Sources:** [models/tts/maskgct/maskgct_utils.py:65-72](), [models/tts/maskgct/maskgct_demo.ipynb:128-136](), [models/tts/maskgct/maskgct_demo.ipynb:165-171]()

### MaskGCT T2S Model

`MaskGCT_T2S` implements the Text-to-Semantic stage using mask-and-predict diffusion. The model takes phoneme IDs and prompt semantic codes as input and generates semantic tokens for the target text.

**Key Method: `reverse_diffusion()`**

```mermaid
graph TB
    subgraph Inputs["T2S Inputs"]
        PromptSemantic["prompt_semantic_code<br/>semantic_code[:, :]"]
        TargetLen["target_len<br/>Duration in tokens (50Hz)"]
        PhoneID["phone_id<br/>Concatenated prompt + target"]
        Params["n_timesteps, cfg, rescale_cfg"]
    end
    
    subgraph Generation["Mask-and-Predict Generation"]
        InitMask["Initialize<br/>masked target tokens"]
        Timesteps["Iterate n_timesteps<br/>Gradually unmask"]
        Predict["Predict tokens<br/>at masked positions"]
        CFG["Classifier-Free Guidance<br/>cfg=2.5, rescale_cfg=0.75"]
    end
    
    subgraph Output["T2S Output"]
        PredictedSemantic["predict_semantic<br/>Generated semantic codes"]
        Combined["combine_semantic_code<br/>cat([prompt, predicted])"]
    end
    
    PromptSemantic --> InitMask
    TargetLen --> InitMask
    PhoneID --> Predict
    InitMask --> Timesteps
    Timesteps --> Predict
    Params --> CFG
    Predict --> CFG
    CFG --> PredictedSemantic
    PromptSemantic --> Combined
    PredictedSemantic --> Combined
```

**Diagram: MaskGCT_T2S Generation Process**

The `reverse_diffusion()` method is the core inference function, progressively unmasking semantic tokens over `n_timesteps` iterations. The method uses classifier-free guidance (CFG) to improve generation quality. Target length is specified in tokens at 50Hz frame rate, and can be automatically estimated from the ratio of prompt speech duration to phoneme counts.

**Sources:** [models/tts/maskgct/maskgct_demo.ipynb:174-202](), [models/tts/maskgct/maskgct_utils.py:131-185](), [models/tts/maskgct/gradio_demo.py:159-209]()

### MaskGCT S2A Model

`MaskGCT_S2A` implements the Semantic-to-Acoustic stage with two model variants: a 1-layer model for coarse prediction and a full model for all 12 quantizer layers.

**Two-Pass S2A Generation:**

```mermaid
graph TB
    subgraph Pass1["Pass 1: Coarse Prediction"]
        SemanticCond1["semantic_code<br/>from T2S output"]
        CondEmb1["s2a_model_1layer.cond_emb<br/>Condition embedding"]
        PromptAcoustic1["prompt acoustic_code[:, :, :]"]
        ReverseDiff1["s2a_model_1layer.reverse_diffusion<br/>temp=1.5, filter_thres=0.98<br/>n_timesteps[0] iterations"]
        Predict1Layer["predict_1layer<br/>First quantizer codes"]
    end
    
    subgraph Pass2["Pass 2: Full Prediction"]
        SemanticCond2["semantic_code<br/>same as pass 1"]
        CondEmb2["s2a_model_full.cond_emb<br/>Condition embedding"]
        PromptAcoustic2["prompt acoustic_code[:, :, :]"]
        ReverseDiff2["s2a_model_full.reverse_diffusion<br/>temp=1.5, filter_thres=0.98<br/>n_timesteps list<br/>gt_code=predict_1layer"]
        PredictFull["predict_full<br/>All 12 quantizer codes"]
    end
    
    subgraph Decode["Waveform Synthesis"]
        VQ2Emb["codec_decoder.vq2emb<br/>n_quantizers=12<br/>Convert codes to embeddings"]
        Decoder["codec_decoder<br/>Generate waveform"]
        Audio["recovered_audio<br/>24kHz numpy array"]
    end
    
    SemanticCond1 --> CondEmb1
    CondEmb1 --> ReverseDiff1
    PromptAcoustic1 --> ReverseDiff1
    ReverseDiff1 --> Predict1Layer
    
    SemanticCond2 --> CondEmb2
    CondEmb2 --> ReverseDiff2
    PromptAcoustic2 --> ReverseDiff2
    Predict1Layer -->|gt_code parameter| ReverseDiff2
    ReverseDiff2 --> PredictFull
    
    PredictFull -->|permute(2,0,1)| VQ2Emb
    VQ2Emb --> Decoder
    Decoder --> Audio
```

**Diagram: Two-Pass S2A Generation with Waveform Synthesis**

The S2A stage uses a cascaded approach: the 1-layer model first predicts coarse acoustic structure (1st quantizer), which then guides the full model to predict all 12 quantizers. The `n_timesteps` parameter is a list (default `[25, 10, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]`) specifying diffusion steps for each quantizer layer. Temperature sampling (`temp=1.5`) and top-k filtering (`filter_thres=0.98`) control generation diversity.

**Sources:** [models/tts/maskgct/maskgct_demo.ipynb:205-225](), [models/tts/maskgct/maskgct_utils.py:187-235](), [models/tts/maskgct/gradio_demo.py:212-257]()

---

## Inference Pipeline Implementation

### MaskGCT_Inference_Pipeline Class

The `MaskGCT_Inference_Pipeline` class in [models/tts/maskgct/maskgct_utils.py:75-278]() encapsulates the complete inference workflow. It manages all model components and orchestrates the two-stage generation process.

**Class Structure:**

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize pipeline with models | Store all models, processor, statistics |
| `extract_features()` | Process 16kHz audio | `processor(speech, sampling_rate=16000)` |
| `extract_semantic_code()` | Get semantic tokens from features | W2V-BERT → normalize → RepCodec quantize |
| `extract_acoustic_code()` | Get acoustic tokens from 24kHz audio | CodecEncoder → quantizer → permute codes |
| `text2semantic()` | T2S stage | g2p → extract features → T2S reverse_diffusion |
| `semantic2acoustic()` | S2A stage | 1-layer pass → full pass → vq2emb → decode |
| `maskgct_inference()` | End-to-end inference | Load audio → text2semantic → semantic2acoustic |

**Example Usage Flow:**

```mermaid
graph TB
    subgraph Initialization["1. Initialization"]
        BuildModels["build_semantic_model<br/>build_semantic_codec<br/>build_acoustic_codec<br/>build_t2s_model<br/>build_s2a_model × 2"]
        LoadCkpts["hf_hub_download<br/>safetensors.torch.load_model<br/>Load all checkpoints"]
        CreatePipeline["MaskGCT_Inference_Pipeline<br/>Pass all models"]
    end
    
    subgraph Inference["2. Inference Call"]
        LoadAudio["librosa.load<br/>prompt_wav_path<br/>16kHz and 24kHz"]
        G2PConvert["g2p_<br/>prompt_text, target_text<br/>to phone IDs"]
        T2SCall["pipeline.text2semantic<br/>Generate semantic codes"]
        ExtractAcoustic["pipeline.extract_acoustic_code<br/>From prompt audio"]
        S2ACall["pipeline.semantic2acoustic<br/>Generate acoustic codes"]
        Decode["CodecDecoder<br/>Waveform synthesis"]
    end
    
    subgraph Output["3. Save Output"]
        SaveWav["sf.write<br/>save_path, audio, 24000"]
    end
    
    BuildModels --> LoadCkpts
    LoadCkpts --> CreatePipeline
    CreatePipeline --> LoadAudio
    LoadAudio --> G2PConvert
    G2PConvert --> T2SCall
    LoadAudio --> ExtractAcoustic
    T2SCall --> S2ACall
    ExtractAcoustic --> S2ACall
    S2ACall --> Decode
    Decode --> SaveWav
```

**Diagram: Complete Inference Workflow with Pipeline Class**

**Sources:** [models/tts/maskgct/maskgct_utils.py:75-278](), [models/tts/maskgct/maskgct_inference.py:1-91]()

### Standalone Inference Functions

For simpler use cases, standalone functions are provided in [models/tts/maskgct/gradio_demo.py:78-367]() that operate on global model instances:

- **`g2p_(text, language)`**: Converts text to phoneme IDs, supporting Chinese-English mixed text via `chn_eng_g2p()` or general languages via `g2p()`
- **`extract_features(speech, processor)`**: Returns `input_features` and `attention_mask` for W2V-BERT
- **`extract_semantic_code(semantic_mean, semantic_std, input_features, attention_mask)`**: Returns `semantic_code` and `rec_feat`
- **`extract_acoustic_code(speech)`**: Returns permuted `acoustic_code` with shape `(1, T, 12)`
- **`text2semantic(device, prompt_speech, ...)`**: Full T2S pipeline returning `combine_semantic_code` and `prompt_semantic_code`
- **`semantic2acoustic(device, combine_semantic_code, acoustic_code, ...)`**: Full S2A pipeline returning `combine_audio` and `recovered_audio`
- **`maskgct_inference(prompt_speech_path, target_text, ...)`**: End-to-end wrapper with automatic language detection

**Sources:** [models/tts/maskgct/gradio_demo.py:78-367](), [models/tts/maskgct/maskgct_demo.ipynb:93-243]()

---

## Configuration and Checkpoints

### Model Configuration

MaskGCT uses a hierarchical JSON configuration located at [models/tts/maskgct/config/maskgct.json](). The configuration is loaded via `load_config()` from [utils/util.py]() and accessed through dot notation:

- **`cfg.model.semantic_codec`**: Configuration for RepCodec
- **`cfg.model.acoustic_codec.encoder`**: Configuration for CodecEncoder
- **`cfg.model.acoustic_codec.decoder`**: Configuration for CodecDecoder
- **`cfg.model.t2s_model`**: Configuration for MaskGCT_T2S
- **`cfg.model.s2a_model.s2a_1layer`**: Configuration for 1-layer S2A model
- **`cfg.model.s2a_model.s2a_full`**: Configuration for full S2A model

**Sources:** [models/tts/maskgct/maskgct_inference.py:14-29](), [models/tts/maskgct/maskgct_demo.ipynb:259-272]()

### Pretrained Checkpoints

All pretrained models are hosted on HuggingFace Hub under the `amphion/MaskGCT` repository. The checkpoints are downloaded using `hf_hub_download()` and loaded with `safetensors.torch.load_model()`.

| Checkpoint | HuggingFace Path | Purpose |
|------------|------------------|---------|
| Semantic Codec | `semantic_codec/model.safetensors` | RepCodec for semantic tokenization |
| Acoustic Encoder | `acoustic_codec/model.safetensors` | CodecEncoder for acoustic encoding |
| Acoustic Decoder | `acoustic_codec/model_1.safetensors` | CodecDecoder for waveform synthesis |
| T2S Model | `t2s_model/model.safetensors` | MaskGCT_T2S for text-to-semantic |
| S2A 1-Layer | `s2a_model/s2a_model_1layer/model.safetensors` | MaskGCT_S2A for first quantizer |
| S2A Full | `s2a_model/s2a_model_full/model.safetensors` | MaskGCT_S2A for all 12 quantizers |

Additional required files:
- **`wav2vec2bert_stats.pt`**: Mean and variance statistics for normalizing W2V-BERT features, located at [models/tts/maskgct/ckpt/wav2vec2bert_stats.pt]()

**Mirror Site Support:**

If unable to connect to HuggingFace, set the environment variable:
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

**Sources:** [models/tts/maskgct/maskgct_inference.py:31-64](), [models/tts/maskgct/gradio_demo.py:276-304](), [models/tts/maskgct/README.md:148-164]()

---

## Installation and Setup

### Environment Setup

MaskGCT requires several system-level dependencies before installing Python packages. The setup process is documented in [models/tts/maskgct/README.md:36-104]().

**System Dependencies:**

First, install `espeak-ng` for phonemization:

```bash
# Debian/Ubuntu
sudo apt-get install espeak-ng

# RedHat/CentOS/Fedora
sudo yum install espeak-ng

# Windows: Download .msi installer from
# https://github.com/espeak-ng/espeak-ng/releases
```

**Python Environment:**

Create a conda environment and install requirements from [models/tts/maskgct/requirements.txt]():

```bash
conda create -n maskgct python=3.10
conda activate maskgct
pip install -r models/tts/maskgct/requirements.txt
```

**Key Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.0.1 | Deep learning framework |
| `transformers` | 4.41.2 | W2V-BERT, Whisper models |
| `accelerate` | 0.24.1 | Model loading utilities |
| `librosa` | - | Audio loading and processing |
| `phonemizer` | - | Text to phoneme conversion |
| `g2p_en` | - | English grapheme-to-phoneme |
| `jieba`, `pypinyin` | - | Chinese text processing |
| `pyopenjtalk`, `pykakasi` | - | Japanese text processing |
| `safetensors` | - | Model checkpoint loading |
| `gradio` | - | Web UI demo |
| `openai-whisper` | - | ASR for prompt transcription |

**Sources:** [models/tts/maskgct/requirements.txt:1-29](), [models/tts/maskgct/README.md:79-104]()

### Repository Cloning Options

Users can perform either a partial clone (recommended) or full clone. Partial cloning reduces download size by only fetching MaskGCT-related files using Git sparse-checkout:

```bash
# Partial clone
git clone --no-checkout --filter=blob:none https://github.com/open-mmlab/Amphion.git
cd Amphion
git sparse-checkout init --cone
git sparse-checkout set models/tts/maskgct
git checkout main
git sparse-checkout add models/codec utils

# Full clone
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion
```

**Sources:** [models/tts/maskgct/README.md:48-77]()

---

## Usage Examples

### Jupyter Notebook Interface

The Jupyter notebook at [models/tts/maskgct/maskgct_demo.ipynb]() provides an interactive interface for step-by-step inference. After building models and loading checkpoints, users can call:

```python
# Fixed-length generation
recovered_audio = maskgct_inference(
    prompt_speech_path="path/to/prompt.wav",
    prompt_text="We do not break. We never give in.",
    target_text="In this paper, we introduce MaskGCT...",
    language="en",
    target_language="en",
    target_len=18,  # seconds, or None for auto-estimation
    n_timesteps=25,
    cfg=2.5,
    rescale_cfg=0.75,
    n_timesteps_s2a=[25, 10, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    cfg_s2a=2.5,
    rescale_cfg_s2a=0.75
)
```

The notebook demonstrates:
1. Model building and checkpoint loading
2. Feature extraction from prompt audio
3. T2S generation with configurable timesteps and guidance
4. S2A generation with two-pass approach
5. Audio playback using `IPython.display.Audio`

**Sources:** [models/tts/maskgct/maskgct_demo.ipynb:1-361](), [models/tts/maskgct/README.md:119-123]()

### Command-Line Inference Script

For non-interactive use, [models/tts/maskgct/maskgct_inference.py]() provides a standalone script:

```bash
python -m models.tts.maskgct.maskgct_inference
```

This script:
1. Loads all models from HuggingFace Hub automatically
2. Runs inference on a default example: [models/tts/maskgct/wav/prompt.wav]()
3. Saves output to `generated_audio.wav` at 24kHz

Users can modify the script variables:
- `prompt_wav_path`: Path to prompt audio file
- `prompt_text`: Transcription of prompt audio
- `target_text`: Text to synthesize
- `target_len`: Target duration in seconds (18 by default)

**Sources:** [models/tts/maskgct/maskgct_inference.py:1-91](), [models/tts/maskgct/README.md:125-132]()

### Gradio Web UI

The Gradio demo at [models/tts/maskgct/gradio_demo.py]() provides a browser-based interface with automatic language detection:

```bash
python -m models.tts.maskgct.gradio_demo
```

**Key Features:**

1. **Automatic Language Detection:**
   - Speech language detected via Whisper: `detect_speech_language(speech_file)`
   - Text language detected via py3langid: `detect_text_language(text)`

2. **Automatic Prompt Transcription:**
   - `get_prompt_text()` uses Whisper to transcribe prompt audio
   - Extracts first 4+ seconds as short prompt: `short_prompt_end_ts >= 4`

3. **GPU Acceleration:**
   - Decorated with `@spaces.GPU` for HuggingFace Spaces deployment

4. **Web Interface Inputs:**
   - Upload prompt WAV file
   - Enter target text (any supported language)
   - Set target duration (negative for auto-estimation)
   - Adjust number of timesteps (15-100, default 25)

The demo saves outputs to `./output/output_{idx}.wav` with automatic file rotation (100 files max).

**Sources:** [models/tts/maskgct/gradio_demo.py:1-433](), [models/tts/maskgct/README.md:110-116]()

---

## Training Data and Evaluation

### Emilia Dataset

MaskGCT is trained on the Emilia dataset, a large-scale multilingual in-the-wild speech corpus. The model uses 100K hours total: 50K hours each of English and Chinese data. For complete details on the Emilia dataset and its 6-stage preprocessing pipeline, see [Emilia Dataset and Preprocessing Pipeline](#2.1).

**Dataset Statistics:**
- **Total Duration:** 100K hours (subset of 215.6K hour full dataset)
- **Languages Used:** English (en), Chinese (zh)
- **Data Source:** In-the-wild speech from video platforms
- **Access:** https://huggingface.co/datasets/amphion/Emilia-Dataset

**Sources:** [models/tts/maskgct/README.md:165-168]()

### Evaluation Results

MaskGCT achieves state-of-the-art performance on multiple zero-shot TTS benchmarks. The model is evaluated on:

**Metrics:**
- **SIM-O:** Speaker similarity (higher is better)
- **WER:** Word Error Rate from Whisper ASR (lower is better)
- **FSD:** Fréchet Speech Distance (lower is better)
- **SMOS:** Subjective Mean Opinion Score for quality (1-5 scale)
- **CMOS:** Comparative Mean Opinion Score vs. ground truth

**Benchmark Datasets:**
1. **LibriSpeech test-clean:** Standard English speech benchmark
2. **SeedTTS test-en:** English test set from SeedTTS
3. **SeedTTS test-zh:** Chinese test set from SeedTTS

**Performance Highlights (SeedTTS test-en):**

| System | SIM-O | WER | FSD | SMOS | CMOS |
|--------|-------|-----|-----|------|------|
| Ground Truth | 0.730 | 2.143 | - | 3.92±0.15 | 0.00 |
| CosyVoice | 0.643 | 4.079 | 0.316 | 3.52±0.17 | -0.41±0.18 |
| MaskGCT | **0.717 (0.760)** | **2.623 (1.283)** | **0.188** | **4.24±0.12** | **0.03±0.14** |
| MaskGCT (gt length) | **0.728** | **2.466** | **0.159** | **4.13±0.17** | **0.12±0.15** |

Values in parentheses show performance with ground-truth duration. MaskGCT outperforms strong baselines including VALL-E, VoiceBox, NaturalSpeech 3, VoiceCraft, and XTTS-v2 across most metrics. Full evaluation results are available in [models/tts/maskgct/README.md:170-196]().

**Sources:** [models/tts/maskgct/README.md:170-196]()

---

## Hyperparameter Configuration

### Text-to-Semantic (T2S) Parameters

The T2S stage accepts the following inference parameters in the `text2semantic()` or `t2s_model.reverse_diffusion()` call:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_len` | int or None | None | Target duration in tokens (50Hz). If None, estimated from prompt ratio. |
| `n_timesteps` | int | 25-50 | Number of diffusion denoising steps. Higher = better quality, slower. |
| `cfg` | float | 2.5 | Classifier-free guidance scale. Higher = stronger text conditioning. |
| `rescale_cfg` | float | 0.75 | CFG rescaling factor to prevent over-saturation. |

**Duration Estimation:** When `target_len=None`, the pipeline estimates duration as:
```python
target_len = int((len(prompt_speech) * len(target_phone_id) / len(prompt_phone_id)) / 16000 * 50)
```
This assumes target speech follows a similar phoneme-to-duration ratio as the prompt.

**Sources:** [models/tts/maskgct/maskgct_utils.py:131-185](), [models/tts/maskgct/gradio_demo.py:159-209]()

### Semantic-to-Acoustic (S2A) Parameters

The S2A stage uses separate parameters for the two-pass generation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_timesteps` | list[int] | [25, 10, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] | Diffusion steps per quantizer layer (12 values). |
| `cfg` | float | 2.5 | Classifier-free guidance scale for S2A. |
| `rescale_cfg` | float | 0.75 | CFG rescaling factor for S2A. |
| `temp` | float | 1.5 | Temperature for sampling (hardcoded in reverse_diffusion). |
| `filter_thres` | float | 0.98 | Top-k filtering threshold (hardcoded in reverse_diffusion). |

**n_timesteps List:** Each value corresponds to one of the 12 RVQ quantizers. The first value (25) is used by the 1-layer model for coarse prediction. Subsequent values control refinement steps for each quantizer layer. Lower values (1) for higher layers enable fast refinement.

**Sources:** [models/tts/maskgct/maskgct_utils.py:187-235](), [models/tts/maskgct/maskgct_demo.ipynb:205-225]()

---

## G2P (Grapheme-to-Phoneme) Processing

MaskGCT supports multilingual text input through a flexible G2P system that handles 6 languages: English (en), Chinese (zh), Japanese (ja), Korean (ko), French (fr), and German (de).

### G2P Function Dispatch

The `g2p_()` function in [models/tts/maskgct/maskgct_utils.py:25-29]() serves as a dispatcher:

```python
def g2p_(text, language):
    if language in ["zh", "en"]:
        return chn_eng_g2p(text)  # Mixed Chinese-English handling
    else:
        return g2p(text, sentence=None, language=language)  # Other languages
```

**Return Format:** Both functions return a tuple `(phoneme_list, phoneme_id_list)` where:
- `phoneme_list`: List of phoneme strings
- `phoneme_id_list`: List of integer IDs for model input

### Language-Specific Processing

| Language(s) | Function | Location | Special Handling |
|-------------|----------|----------|------------------|
| zh, en | `chn_eng_g2p()` | [models/tts/maskgct/g2p/g2p_generation.py]() | Mixed code-switching support |
| ja, ko, fr, de | `g2p()` | [models/tts/maskgct/g2p/g2p_generation.py]() | Language-specific phonemizer |

**Chinese-English Mixed Text:** The `chn_eng_g2p()` function segments text into Chinese and English spans, applies language-specific G2P to each span, and concatenates the results. This enables natural handling of code-switched text common in Chinese TTS.

**Dependencies:** The G2P system relies on packages specified in [models/tts/maskgct/requirements.txt:12-18]():
- `phonemizer`: Multi-language phoneme backend
- `g2p_en`: English G2P
- `jieba`, `cn2an`, `pypinyin`: Chinese text processing
- `pyopenjtalk`, `pykakasi`: Japanese text processing

**Sources:** [models/tts/maskgct/maskgct_utils.py:25-29](), [models/tts/maskgct/gradio_demo.py:78-82](), [models/tts/maskgct/requirements.txt:12-18]()

---

## Integration with Amphion Ecosystem

MaskGCT leverages several Amphion-wide components and follows the toolkit's architectural patterns:

**Shared Components:**

```mermaid
graph TB
    subgraph MaskGCT["MaskGCT-Specific"]
        T2S["MaskGCT_T2S<br/>models/tts/maskgct/maskgct_t2s.py"]
        S2A["MaskGCT_S2A<br/>models/tts/maskgct/maskgct_s2a.py"]
        InferPipeline["MaskGCT_Inference_Pipeline<br/>models/tts/maskgct/maskgct_utils.py"]
        G2PGen["g2p, chn_eng_g2p<br/>models/tts/maskgct/g2p/"]
    end
    
    subgraph SharedCodec["Shared Codec Components (6.1)"]
        RepCodec["RepCodec<br/>models/codec/kmeans/repcodec_model.py<br/>Semantic codec"]
        CodecEnc["CodecEncoder<br/>models/codec/amphion_codec/codec.py"]
        CodecDec["CodecDecoder<br/>models/codec/amphion_codec/codec.py"]
    end
    
    subgraph ExternalModels["External Pretrained Models"]
        W2VBERT["Wav2Vec2BertModel<br/>facebook/w2v-bert-2.0<br/>transformers library"]
        Processor["SeamlessM4TFeatureExtractor<br/>facebook/w2v-bert-2.0"]
    end
    
    subgraph Utils["Amphion Utils"]
        LoadConfig["load_config()<br/>utils/util.py<br/>JSON config loading"]
    end
    
    T2S -.->|uses| W2VBERT
    S2A -.->|uses| CodecDec
    InferPipeline -->|builds| T2S
    InferPipeline -->|builds| S2A
    InferPipeline -->|uses| RepCodec
    InferPipeline -->|uses| CodecEnc
    InferPipeline -->|uses| CodecDec
    InferPipeline -->|uses| Processor
    InferPipeline -->|uses| W2VBERT
    InferPipeline -.->|calls| G2PGen
    
    T2S -.->|config| LoadConfig
    S2A -.->|config| LoadConfig
    RepCodec -.->|config| LoadConfig
    CodecEnc -.->|config| LoadConfig
    CodecDec -.->|config| LoadConfig
```

**Diagram: MaskGCT Integration with Amphion Components**

**Design Patterns:**

1. **Codec Reuse:** MaskGCT uses `RepCodec` for semantic tokenization and the Amphion codec (`CodecEncoder`/`CodecDecoder`) for acoustic tokenization, both shared with other Amphion models. See [DualCodec](#6.1) and [Tokenizers](#6.3) for related codec implementations.

2. **Configuration System:** Follows Amphion's JSON-based hierarchical configuration pattern loaded via `load_config()` from [utils/util.py](). This enables consistent configuration management across all models.

3. **External Model Integration:** Leverages HuggingFace's `transformers` library for W2V-BERT-2.0, enabling seamless pretrained model loading and feature extraction.

4. **Checkpoint Management:** Uses `safetensors` format for efficient checkpoint loading, consistent with Amphion's checkpoint conventions. All models are loaded with `safetensors.torch.load_model()`.

**Contrast with Other TTS Models:**
- **VALL-E** ([VALL-E and VALL-E V2](#3.2)): Uses autoregressive + non-autoregressive stages, requires explicit duration prediction
- **VITS** ([VITS](#3.3)): End-to-end VAE+GAN architecture, generates waveforms directly
- **MaskGCT**: Fully non-autoregressive, mask-and-predict paradigm, no explicit alignment needed

**Sources:** [models/tts/maskgct/maskgct_utils.py:1-278](), [models/tts/maskgct/maskgct_inference.py:1-91]()

---

## Advanced Topics

### Prompt Audio Processing

The Gradio demo implements sophisticated prompt audio processing to ensure optimal generation quality:

**Prompt Duration Control (gradio_demo.py:56-75):**

The `get_prompt_text()` function limits prompts to the first 4+ seconds:

```python
for segment in asr_result["segments"]:
    shot_prompt_text = shot_prompt_text + segment["text"]
    short_prompt_end_ts = segment["end"]
    if short_prompt_end_ts >= 4:
        break

# Truncate audio to first 4+ seconds
speech = speech[0 : int(shot_prompt_end_ts * 24000)]
speech_16k = speech_16k[0 : int(shot_prompt_end_ts * 16000)]
```

This prevents overly long prompts from dominating the generation and ensures the model focuses on the most recent speech characteristics.

**Dual Sample Rate Processing:**

Prompt audio is loaded at two sample rates simultaneously:
- **16kHz:** For semantic feature extraction via W2V-BERT
- **24kHz:** For acoustic codec encoding

This dual-rate approach optimizes each processing stage for its native sample rate requirements.

**Sources:** [models/tts/maskgct/gradio_demo.py:56-342]()

### Language Detection and Code-Switching

The Gradio demo includes automatic language detection for both text and speech:

**Speech Language Detection:**
```python
def detect_speech_language(speech_file):
    global whisper_model
    if whisper_model == None:
        whisper_model = whisper.load_model("turbo")
    audio = whisper.load_audio(speech_file)
    audio = whisper.pad_or_trim(audio)
    mel = whisper.log_mel_spectrogram(audio, n_mels=128).to(whisper_model.device)
    _, probs = whisper_model.detect_language(mel)
    return max(probs, key=probs.get)
```

**Text Language Detection:**
```python
def detect_text_language(text):
    return langid.classify(text)[0]
```

These functions enable zero-shot cross-lingual synthesis where prompt and target can be in different languages. The `chn_eng_g2p()` function additionally handles code-switching within a single text input.

**Sources:** [models/tts/maskgct/gradio_demo.py:36-53]()

### Classifier-Free Guidance (CFG)

Both T2S and S2A stages use classifier-free guidance to improve conditioning strength:

**CFG Formula:**
```
output = unconditional_output + cfg * (conditional_output - unconditional_output)
```

**Rescaled CFG:**
```
output = rescale_cfg * output + (1 - rescale_cfg) * conditional_output
```

The `rescale_cfg` parameter (default 0.75) prevents over-saturation that can occur with high CFG values. This two-stage guidance approach balances generation quality with diversity.

**Default Parameters:**
- T2S: `cfg=2.5`, `rescale_cfg=0.75`
- S2A: `cfg=2.5`, `rescale_cfg=0.75`

Higher CFG values strengthen conditioning but may reduce diversity. Lower values increase variability but may weaken alignment to input conditions.

**Sources:** [models/tts/maskgct/maskgct_utils.py:131-235]()

---

## Common Issues and Troubleshooting

### Model Download Issues

**Problem:** Cannot connect to HuggingFace Hub

**Solution:** Use mirror endpoint
```bash
export HF_ENDPOINT=https://hf-mirror.com
python -m models.tts.maskgct.maskgct_inference
```

**Sources:** [models/tts/maskgct/README.md:159-164]()

### Audio Quality Issues

**Problem:** Generated audio has poor quality or unnatural prosody

**Solutions:**
1. **Adjust n_timesteps:** Increase from 25 to 50 for T2S to improve semantic token quality
2. **Tune CFG:** Try `cfg=3.0` or `cfg=2.0` to adjust conditioning strength
3. **Check prompt quality:** Ensure prompt audio is clean, 16kHz/24kHz, and 4-10 seconds duration
4. **Verify target_len:** Explicitly set `target_len` instead of relying on automatic estimation

**Sources:** [models/tts/maskgct/gradio_demo.py:411-424]()

### Language Support

**Problem:** Unsupported language or poor pronunciation

**Solution:** Supported languages are: en, zh, ja, ko, fr, de. For other languages, MaskGCT falls back to English phonemization which may produce poor results. Consider:
1. Using English as target language for unsupported languages
2. Providing high-quality prompt audio in the target language
3. Contributing language-specific G2P to [models/tts/maskgct/g2p/]()

**Sources:** [models/tts/maskgct/gradio_demo.py:409](), [models/tts/maskgct/requirements.txt:12-18]()

### CUDA Out of Memory

**Problem:** GPU memory exhausted during inference

**Solutions:**
1. Reduce batch size to 1 (already default)
2. Use gradient checkpointing (if available in model config)
3. Reduce `n_timesteps` to decrease intermediate activations
4. Use smaller model variants or quantization
5. Process on CPU by setting `device=torch.device("cpu")` (very slow)

The full pipeline requires approximately 8-12GB GPU memory with default settings.

**Sources:** [models/tts/maskgct/maskgct_inference.py:14]()

---

## References and Related Work

### Academic Paper

MaskGCT is described in the following paper, accepted at ICLR 2025:

**Wang, Yuancheng, Haoyue Zhan, Liwei Liu, Ruihong Zeng, Haotian Guo, Jiachen Zheng, Qiang Zhang, Xueyao Zhang, Shunsi Zhang, and Zhizheng Wu.** "MaskGCT: Zero-Shot Text-to-Speech with Masked Generative Codec Transformer." *ICLR* (2025). 

- **arXiv:** https://arxiv.org/abs/2409.00750
- **Demo Page:** https://maskgct.github.io/

**Sources:** [models/tts/maskgct/README.md:197-221]()

### Model Checkpoints and Demos

- **HuggingFace Model Hub:** https://huggingface.co/amphion/maskgct
- **HuggingFace Space Demo:** https://huggingface.co/spaces/amphion/maskgct
- **ModelScope Model:** https://modelscope.cn/models/amphion/MaskGCT
- **ModelScope Space:** https://modelscope.cn/studios/amphion/maskgct
- **Public Beta (Chinese):** https://voice.funnycp.com/

**Sources:** [models/tts/maskgct/README.md:1-10]()

### Related Amphion Models

- **Metis:** Upgraded version supporting multiple speech tasks (TTS, VC, TSE, SE, Lip2Speech) in unified framework. See https://github.com/open-mmlab/Amphion/tree/main/models/tts/metis
- **VALL-E:** Codec language model approach with AR+NAR stages. See [VALL-E and VALL-E V2](#3.2)
- **VITS:** End-to-end VAE+GAN TTS. See [VITS](#3.3)
- **Vevo-TTS:** AR + Flow-matching TTS with style control. See [Other TTS Models](#3.4)

**Sources:** [models/tts/maskgct/README.md:24]()

### Training Dataset

- **Emilia Dataset:** https://huggingface.co/datasets/amphion/Emilia-Dataset
- **Dataset Documentation:** See [Emilia Dataset and Preprocessing Pipeline](#2.1)

**Sources:** [models/tts/maskgct/README.md:165-168]()

---

# Page: VALL-E and VALL-E V2

# VALL-E and VALL-E V2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/valle.json](config/valle.json)
- [egs/tts/README.md](egs/tts/README.md)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VALLE/exp_config.json](egs/tts/VALLE/exp_config.json)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/base/base_sampler.py](models/base/base_sampler.py)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/tts/base/tts_trainer.py](models/tts/base/tts_trainer.py)
- [models/tts/valle/valle_dataset.py](models/tts/valle/valle_dataset.py)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/valle/valle_trainer.py](models/tts/valle/valle_trainer.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



## Purpose and Scope

This document describes VALL-E, a zero-shot text-to-speech (TTS) model implemented in Amphion. VALL-E uses a neural codec language model architecture with discrete acoustic codes to synthesize speech with voice cloning from a single 3-second audio prompt. The system employs a two-stage training approach with an auto-regressive (AR) decoder followed by a non-autoregressive (NAR) decoder.

For information about other TTS models in Amphion, see [Other TTS Models](#3.4). For voice conversion with similar codec-based approaches, see [Vevo Family](#4.1). For the neural audio codec used by VALL-E, see [DualCodec](#6.1).

**Sources:** [egs/tts/VALLE/README.md:1-10](), [models/tts/valle/valle_trainer.py:1-28]()

---

## System Architecture

VALL-E models speech synthesis as a conditional language modeling problem over discrete acoustic tokens. The system consists of two main components:

1. **AR Decoder (Stage 1)**: Generates the first quantizer layer of acoustic tokens conditioned on phoneme sequence and audio prompt
2. **NAR Decoder (Stage 2)**: Generates the remaining 7 quantizer layers in parallel, conditioned on the AR decoder output

The acoustic tokens are extracted using EnCodec, producing 8 quantization layers at 24kHz sample rate with 320 hop size.

### VALL-E Data Flow Diagram

```mermaid
graph TB
    subgraph Input["Input Data"]
        TextInput["Text Input<br/>'Hello world'"]
        AudioPrompt["Audio Prompt<br/>3-sec WAV file"]
        TextPrompt["Text Prompt<br/>Aligned with audio"]
    end
    
    subgraph Preprocessing["Preprocessing Pipeline"]
        PhoneExt["phoneExtractor<br/>espeak backend"]
        PhoneID["phoneIDCollation<br/>Phone → ID"]
        AudioTok["AudioTokenizer<br/>EncodecModel 24kHz"]
    end
    
    subgraph TokenRep["Token Representations"]
        PhoneSeq["phone_seq<br/>shape: [B, T_text]"]
        AcousticToken["acoustic_token<br/>shape: [B, T_audio, 8]<br/>8 quantizers"]
    end
    
    subgraph Model["VALLE Model"]
        ARDecoder["AR Decoder<br/>models/tts/valle/valle.py<br/>Generates Q1 (first quantizer)"]
        NARDecoder["NAR Decoder<br/>Generates Q2-Q8<br/>in parallel"]
    end
    
    subgraph Synthesis["Audio Synthesis"]
        CodecDec["EnCodec Decoder<br/>acoustic_token → waveform"]
        Output["Generated Speech<br/>24kHz WAV"]
    end
    
    TextInput --> PhoneExt
    PhoneExt --> PhoneID
    PhoneID --> PhoneSeq
    
    AudioPrompt --> AudioTok
    AudioTok --> AcousticToken
    
    PhoneSeq --> ARDecoder
    AcousticToken --> ARDecoder
    TextPrompt --> ARDecoder
    
    ARDecoder -->|"Q1 codes"| NARDecoder
    PhoneSeq --> NARDecoder
    AcousticToken --> NARDecoder
    
    NARDecoder -->|"Q1-Q8 codes"| CodecDec
    CodecDec --> Output
```

**Sources:** [models/tts/valle/valle_inference.py:39-113](), [utils/tokenizer.py:18-69](), [egs/tts/VALLE/README.md:1-10]()

---

## Two-Stage Training System

VALL-E requires sequential training of two decoder stages. The training pipeline is controlled by the `--train_stage` parameter.

### Training Stages

| Stage | `--train_stage` | Component | Training Target | Checkpoint Required |
|-------|-----------------|-----------|-----------------|---------------------|
| 1 | `1` | AR Decoder | First quantizer (Q1) | None |
| 2 | `2` | NAR Decoder | Quantizers Q2-Q8 | AR model checkpoint via `--ar_model_ckpt_dir` |

### Stage Management in VALLETrainer

The `VALLETrainer` class extends `TTSTrainer` and implements stage-specific training logic:

```mermaid
graph TB
    subgraph TrainerInit["VALLETrainer Initialization"]
        BuildModel["_build_model()<br/>Creates VALLE instance"]
        BuildOptimizer["_build_optimizer()<br/>Stage-specific parameters"]
        BuildScheduler["_build_scheduler()<br/>Eden, Noam, or Cosine"]
    end
    
    subgraph StageControl["Stage Control Logic"]
        CheckStage{"train_stage<br/>parameter"}
        Stage0["Stage 0:<br/>Train all modules"]
        Stage1["Stage 1:<br/>AR Decoder only"]
        Stage2["Stage 2:<br/>NAR Decoder only"]
    end
    
    subgraph ParamSelection["Parameter Selection"]
        AllParams["model.parameters()"]
        ARParams["model.stage_parameters(1)<br/>AR-specific params"]
        NARParams["model.stage_parameters(2)<br/>NAR-specific params"]
    end
    
    subgraph CheckpointLoad["Stage 2 Checkpoint Loading"]
        CheckCkpt{"Checkpoint<br/>exists?"}
        LoadAR["Load from<br/>ar_model_ckpt_dir"]
        ResumeNAR["Resume NAR<br/>training"]
    end
    
    BuildModel --> BuildOptimizer
    BuildOptimizer --> CheckStage
    
    CheckStage -->|"stage=0"| Stage0
    CheckStage -->|"stage=1"| Stage1
    CheckStage -->|"stage=2"| Stage2
    
    Stage0 --> AllParams
    Stage1 --> ARParams
    Stage2 --> NARParams
    
    Stage2 --> CheckCkpt
    CheckCkpt -->|"No"| LoadAR
    CheckCkpt -->|"Yes"| ResumeNAR
    
    BuildOptimizer --> BuildScheduler
```

**Sources:** [models/tts/valle/valle_trainer.py:25-97](), [models/tts/base/tts_trainer.py:161-194](), [egs/tts/VALLE/README.md:75-92]()

---

## Dataset and Data Loading

### VALLEDataset

The `VALLEDataset` class extends `TTSDataset` and manages acoustic token loading:

**Key Attributes:**
- `utt2acousticToken_path`: Maps utterance IDs to `.npy` files containing 8-layer acoustic tokens
- `num_frame_indices`: Sorted indices by utterance duration for dynamic batching
- `metadata`: List of utterance information from `train.json`/`test.json`

**Data Shape Conventions:**
- `phone_seq`: `[batch_size, text_length]` - Integer phone IDs
- `acoustic_token`: `[batch_size, audio_frames, 8]` - 8 quantizer layers
- `target_len`: `[batch_size]` - Number of audio frames
- `phone_len`: `[batch_size]` - Number of phones

**Sources:** [models/tts/valle/valle_dataset.py:25-108]()

### Dynamic Batching Strategy

VALL-E supports dynamic batch size through the `batch_by_size()` function to handle variable-length sequences efficiently:

```mermaid
graph LR
    subgraph Config["Configuration"]
        MaxTokens["max_tokens=4000<br/>Total frames per batch"]
        MaxSentences["max_sentences=10<br/>Max utterances per batch"]
        UseDynamic["use_dynamic_batchsize=true"]
    end
    
    subgraph Batching["batch_by_size Function"]
        SortByLen["Sort by<br/>num_frames"]
        FillBatch["Fill batch until<br/>max_tokens reached"]
        DropInvalid["Drop batches with<br/>size % num_processes != 0"]
    end
    
    subgraph Sampler["VariableSampler"]
        BatchList["List of<br/>variable-size batches"]
        RandomSample["Optional random<br/>shuffling"]
    end
    
    Config --> SortByLen
    SortByLen --> FillBatch
    FillBatch --> DropInvalid
    DropInvalid --> BatchList
    BatchList --> RandomSample
```

**Sources:** [models/tts/valle/valle_dataset.py:228-291](), [models/tts/valle/valle_trainer.py:265-325](), [egs/tts/VALLE/exp_config.json:29-31]()

---

## Training Infrastructure

### VALLETrainer Components

The `VALLETrainer` class at [models/tts/valle/valle_trainer.py:25-368]() orchestrates training with the following components:

#### Optimizer Support

| Optimizer | Usage | Key Parameters |
|-----------|-------|----------------|
| `ScaledAdam` | Custom optimizer with gradient clipping | `clipping_scale=2.0`, `clipping_update_period=1000` |
| `Eve` | Adaptive learning rate optimizer | `target_rms=0.1` |
| `AdamW` | Standard with weight decay | `weight_decay=1e-2` |
| `Adam` | Baseline optimizer | `betas=(0.9, 0.95)` |

**Implementation:** [models/tts/valle/valle_trainer.py:37-97]()

#### Scheduler Support

| Scheduler | Type | Configuration |
|-----------|------|---------------|
| `Eden` | Custom warmup scheduler | `warmup_batches=16000`, batch-based stepping |
| `Noam` | Transformer-style warmup | Based on `decoder_dim`, step-based |
| `Cosine` | Cosine annealing with warmup | From `diffusers.optimization` |

**Implementation:** [models/tts/valle/valle_trainer.py:99-124]()

#### Training Loop

The training step processes batches with the following data flow:

```python
# Simplified from _train_step
text_tokens = batch["phone_seq"]          # [B, T_text]
text_tokens_lens = batch["phone_len"]     # [B]
audio_features = batch["acoustic_token"]  # [B, T_audio, 8]
audio_features_lens = batch["target_len"] # [B]

loss, losses = model(
    x=text_tokens,
    x_lens=text_tokens_lens,
    y=audio_features,
    y_lens=audio_features_lens,
    train_stage=train_stage  # 1 for AR, 2 for NAR
)

avg_loss = loss / frames_sum  # Normalize by total frames
```

**Sources:** [models/tts/valle/valle_trainer.py:219-248]()

### Multi-Stage Training Workflow

```mermaid
graph TB
    subgraph Stage1["Stage 1: AR Training"]
        S1Start["Start AR Training<br/>sh run.sh --stage 2<br/>--model_train_stage 1"]
        S1Train["Train AR Decoder<br/>Predict Q1 from phones"]
        S1Ckpt["Save AR Checkpoint<br/>epoch-XXXX_step-XXXXXXX"]
    end
    
    subgraph Stage2["Stage 2: NAR Training"]
        S2Start["Start NAR Training<br/>sh run.sh --stage 2<br/>--model_train_stage 2<br/>--ar_model_ckpt_dir [PATH]"]
        S2Load["Load AR weights<br/>resume_type='finetune'"]
        S2Train["Train NAR Decoder<br/>Predict Q2-Q8 from Q1"]
        S2Ckpt["Save NAR Checkpoint<br/>Final model"]
    end
    
    subgraph Resume["Resume Options"]
        ResumeCheck{"Resume from<br/>checkpoint?"}
        LoadState["Load full state<br/>--resume true"]
        Finetune["Load weights only<br/>--resume_type 'finetune'"]
    end
    
    S1Start --> S1Train
    S1Train --> S1Ckpt
    S1Ckpt --> S2Start
    
    S2Start --> S2Load
    S2Load --> S2Train
    S2Train --> S2Ckpt
    
    S1Train --> ResumeCheck
    S2Train --> ResumeCheck
    ResumeCheck -->|"Yes, resume"| LoadState
    ResumeCheck -->|"Yes, finetune"| Finetune
    ResumeCheck -->|"No"| S1Train
```

**Sources:** [egs/tts/VALLE/README.md:75-161](), [models/tts/base/tts_trainer.py:161-194]()

---

## Inference System

### VALLEInference Class

The `VALLEInference` class at [models/tts/valle/valle_inference.py:22-238]() implements zero-shot TTS inference with audio prompting.

#### Core Inference Methods

| Method | Mode | Input | Output |
|--------|------|-------|--------|
| `inference_one_clip()` | Single utterance | text, text_prompt, audio_file | Synthesized audio tensor |
| `inference_for_single_utterance()` | Interactive | Command-line args | Single WAV file |
| `inference_for_batches()` | Batch processing | test_list_file | List of audio tensors |

#### Inference Pipeline

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        Text["Target Text<br/>'Hello world'"]
        TextPrompt["Text Prompt<br/>'But even the...'"]
        AudioPrompt["Audio Prompt WAV<br/>3-sec reference"]
    end
    
    subgraph Tokenization["Tokenization"]
        PhoneSeq["phoneExtractor.extract_phone()<br/>Text → phone list"]
        PhoneID["phoneIDCollation.get_phone_id_sequence()<br/>Phone → ID tensor"]
        AudioEncode["tokenize_audio(audio_tokenizer)<br/>WAV → acoustic_token [T, 8]"]
    end
    
    subgraph ModelInference["Model Inference"]
        CombinePrompt["Combine:<br/>text_prompt + text"]
        PromptEncode["Encode prompt separately<br/>for enroll_x_lens"]
        ModelCall["model.inference()<br/>AR + NAR decoding"]
    end
    
    subgraph Sampling["Sampling Parameters"]
        TopK["top_k=-100<br/>(disabled by default)"]
        Temp["temperature=1.0"]
    end
    
    subgraph Decoding["Audio Decoding"]
        CodecDecode["audio_tokenizer.decode()<br/>Codes → waveform"]
        Output["24kHz Audio Tensor"]
    end
    
    Text --> PhoneSeq
    TextPrompt --> PhoneSeq
    PhoneSeq --> PhoneID
    AudioPrompt --> AudioEncode
    
    PhoneID --> CombinePrompt
    CombinePrompt --> PromptEncode
    PromptEncode --> ModelCall
    AudioEncode --> ModelCall
    
    TopK --> ModelCall
    Temp --> ModelCall
    
    ModelCall --> CodecDecode
    CodecDecode --> Output
```

**Sources:** [models/tts/valle/valle_inference.py:39-129](), [models/tts/valle/valle_inference.py:199-237]()

#### Inference Modes

**Single Utterance Mode:**
```bash
sh egs/tts/VALLE/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/[YourExptName] \
    --infer_output_dir Amphion/ckpts/tts/[YourExptName]/result \
    --infer_mode "single" \
    --infer_text "This is a clip of generated speech..." \
    --infer_text_prompt "But even the unsuccessful dramatist..." \
    --infer_audio_prompt egs/tts/VALLE/prompt_examples/7176_92135_000004_000000.wav
```

**Batch Mode:**
Reads from test list file with format: `text|text_prompt|audio_prompt_path` per line.

**Sources:** [egs/tts/VALLE/README.md:164-194](), [models/tts/valle/valle_inference.py:131-152]()

---

## Configuration System

### Configuration Hierarchy

VALL-E uses a hierarchical configuration system with two levels:

1. **Base Config**: [config/valle.json:1-55]() - Defines default parameters
2. **Experiment Config**: [egs/tts/VALLE/exp_config.json:1-33]() - Overrides for specific experiments

#### Key Configuration Parameters

**Model Architecture** (`config.model`):
```json
{
    "text_token_num": 512,        // Vocabulary size for phones
    "audio_token_num": 1024,      // Vocabulary for each quantizer
    "decoder_dim": 1024,          // Embedding dimension
    "nhead": 16,                  // Attention heads
    "num_decoder_layers": 12,     // Transformer layers
    "num_quantizers": 8,          // EnCodec quantizer layers
    "prefix_mode": 0              // NAR prefix strategy
}
```

**Preprocessing** (`config.preprocess`):
```json
{
    "extract_phone": true,
    "phone_extractor": "espeak",
    "extract_acoustic_token": true,
    "acoustic_token_extractor": "Encodec",
    "sample_rate": 24000,
    "codec_hop_size": 320,
    "min_duration": 0.5,          // Filter short utterances
    "max_duration": 14            // Filter long utterances
}
```

**Training** (`config.train`):
```json
{
    "batch_size": 4,
    "train_stage": 1,             // 1=AR, 2=NAR
    "use_dynamic_batchsize": true,
    "max_tokens": 4000,
    "optimizer": "AdamW",
    "scheduler": "cosine",
    "warmup_steps": 16000,
    "base_lr": 1e-4
}
```

**Sources:** [config/valle.json:1-55](), [egs/tts/VALLE/exp_config.json:1-33]()

### Prefix Mode for NAR Decoder

The `prefix_mode` parameter controls how the NAR decoder conditions on previously generated tokens:

| Mode | Behavior | Use Case |
|------|----------|----------|
| 0 | No prefix | Standard NAR decoding |
| 1 | Prefix from 0 to random position | Training robustness |
| 2 | Prefix from random to random | Advanced conditioning |
| 4 | Chunk from pre/post utterance | Context modeling |

**Sources:** [config/valle.json:31](), [egs/tts/VALLE/exp_config.json:22]()

---

## Audio Tokenization with EnCodec

### AudioTokenizer Class

VALL-E uses the `AudioTokenizer` class at [utils/tokenizer.py:18-69]() which wraps the EnCodec model:

**Specifications:**
- Model: `EncodecModel.encodec_model_24khz()`
- Bandwidth: 6.0 kbps
- Output: 8 quantization layers
- Frame rate: 75 Hz (24000 / 320 hop size)

**Key Methods:**

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `encode(wav)` | Waveform tensor `[B, C, T]` | Encoded frames | Audio → discrete codes |
| `decode(frames)` | Encoded frames | Waveform tensor | Codes → audio |

### Tokenization Process

```mermaid
graph LR
    subgraph LoadAudio["Load Audio"]
        WAVFile["WAV File<br/>any sample rate"]
        TorchaudioLoad["torchaudio.load()"]
        ConvertAudio["convert_audio()<br/>Resample to 24kHz<br/>Convert to mono"]
    end
    
    subgraph Encoding["EnCodec Encoding"]
        EncodecModel["EncodecModel<br/>encodec_model_24khz"]
        VQCodes["VQ Codes<br/>[B, 8, T_frames]"]
        Transpose["Transpose<br/>[B, T_frames, 8]"]
    end
    
    subgraph Storage["Storage Format"]
        NPYFile["UID.npy<br/>Saved in acoustic_tokens/"]
    end
    
    WAVFile --> TorchaudioLoad
    TorchaudioLoad --> ConvertAudio
    ConvertAudio --> EncodecModel
    EncodecModel --> VQCodes
    VQCodes --> Transpose
    Transpose --> NPYFile
```

**Sources:** [utils/tokenizer.py:71-100](), [utils/tokenizer.py:133-150]()

---

## File Organization

### Key Source Files

| File Path | Purpose |
|-----------|---------|
| [models/tts/valle/valle.py]() | VALLE model implementation (AR/NAR decoders) |
| [models/tts/valle/valle_trainer.py]() | Training logic and stage management |
| [models/tts/valle/valle_dataset.py]() | Dataset and collator classes |
| [models/tts/valle/valle_inference.py]() | Inference pipeline for zero-shot TTS |
| [models/tts/base/tts_trainer.py]() | Base trainer with common TTS functionality |
| [utils/tokenizer.py]() | EnCodec audio tokenization utilities |
| [config/valle.json]() | Default configuration template |
| [egs/tts/VALLE/exp_config.json]() | Experiment-specific configuration |
| [egs/tts/VALLE/run.sh]() | Shell script for preprocessing, training, inference |
| [egs/tts/VALLE/README.md]() | User guide and recipe documentation |

**Sources:** Directory structure from file paths in provided files.

---

## Training Command Reference

### Stage 1: AR Decoder Training

```bash
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 1 --name [YourExptName]
```

Creates checkpoints in: `Amphion/ckpts/tts/[YourExptName]/checkpoint/`

### Stage 2: NAR Decoder Training

```bash
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 2 \
    --ar_model_ckpt_dir [ARModelPath] --name [YourExptName]
```

Requires: Trained AR model checkpoint path from Stage 1.

### Resume Training

```bash
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage [1 or 2] --name [YourExptName] \
    --resume true \
    --resume_from_ckpt_path "[CheckpointPath]" \
    --resume_type "resume"  # or "finetune"
```

**Resume Types:**
- `resume`: Loads full training state (optimizer, scheduler, random state)
- `finetune`: Loads only model weights

**Sources:** [egs/tts/VALLE/README.md:75-161]()

---

## Integration with Amphion Training Infrastructure

### HuggingFace Accelerate Integration

VALL-E training uses Accelerate for distributed training. The `VALLETrainer._accelerator_prepare()` method at [models/tts/valle/valle_trainer.py:327-353]() prepares model, optimizer, and scheduler for distributed execution.

**Supported Features:**
- Multi-GPU training via `CUDA_VISIBLE_DEVICES`
- Gradient accumulation via `gradient_accumulation_step`
- Mixed precision training (configurable)
- Automatic checkpoint synchronization

### Checkpoint Management

Checkpoints are saved with naming convention:
```
epoch-{XXXX}_step-{XXXXXXX}_loss-{X.XXXXXX}
```

Checkpoint contents:
- `pytorch_model.bin` - Model state dict
- `optimizer.bin` - Optimizer state
- `scheduler.bin` - Scheduler state
- `random_states_*.pkl` - Random number generator states
- `ckpts.json` - List of saved checkpoint paths

**Sources:** [models/tts/base/tts_trainer.py:398-436](), [models/tts/valle/valle_trainer.py:355-368]()

---

## Pre-trained Models

Amphion provides pre-trained VALL-E models for immediate use:

| Model | Training Data | Hours | Languages | Download |
|-------|---------------|-------|-----------|----------|
| VALL-E | LibriTTS | ~585h | English | [HuggingFace](https://huggingface.co/amphion/valle-libritts) |
| VALL-E | Libri-light (partial) | ~6000h | English | [HuggingFace](https://huggingface.co/amphion/valle_librilight_6k) |

**Usage:** Download and use with inference pipeline by setting `--infer_expt_dir` to the model directory.

**Sources:** [egs/tts/VALLE/README.md:196-198]()

---

## Dataset Requirements

VALL-E expects datasets in Amphion's standard format with the following features:

**Required Files per Dataset:**
- `train.json` / `test.json` - Metadata with Duration, Path, Text fields
- `phone/` directory - Phone sequences (`.phone` files)
- `acoustic_tokens/` directory - EnCodec tokens (`.npy` files with shape `[T, 8]`)

**Recommended Datasets:**
- LibriTTS: Well-suited for initial training (~585 hours)
- Custom datasets: Must provide duration in metadata for dynamic batching

**Data Filtering:**
Utterances are filtered by duration: `0.5s ≤ duration ≤ 14s` (configurable via `min_duration`, `max_duration`)

**Sources:** [models/tts/valle/valle_dataset.py:66-79](), [config/valle.json:18-19]()

---

## Differences from Original VALL-E Paper

While this implementation follows the core VALL-E architecture, there are implementation-specific details:

1. **Acoustic Tokenizer**: Uses EnCodec at 24kHz instead of the original paper's codec
2. **Optimizer Choices**: Supports ScaledAdam and Eve optimizers in addition to standard options
3. **Dynamic Batching**: Implements variable batch size by total frames for efficiency
4. **Prefix Mode Options**: Extends NAR conditioning strategies beyond the original paper

**Sources:** [config/valle.json](), [models/tts/valle/valle_trainer.py:37-97]()

---

# Page: VITS

# VITS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This document provides technical documentation of VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) implementation in the Amphion toolkit. VITS is an end-to-end TTS model that combines a conditional variational autoencoder with adversarial learning for high-quality speech synthesis.

For other TTS models in Amphion, see [FastSpeech2](#2.4) or [VALL-E and VALL-E V2](#2.1).

## Architecture Overview

VITS implements a conditional variational autoencoder with adversarial learning in an end-to-end framework. It eliminates the need for explicit duration modeling by incorporating a stochastic duration predictor.

```mermaid
flowchart TD
    subgraph "VITS Architecture"
        text["Text Input"] --> phoneme["Phoneme Encoder"]
        phoneme --> prior["Prior Encoder"]
        prior --> flow["Flow-based Module"]
        
        audio["Audio Input"] --> posterior["Posterior Encoder"]
        posterior --> flow
        
        flow --> decoder["HiFi-GAN Decoder"]
        
        spkemb["Speaker Embedding"] --> decoder
        
        decoder --> audioout["Audio Output"]
        
        decoder --> disc["Discriminator"]
        audio --> disc
        
        subgraph "Training Losses"
            reconloss["Reconstruction Loss"]
            klloss["KL Divergence"]
            durloss["Duration Loss"]
            advloss["Adversarial Loss"]
            featmatch["Feature Matching Loss"]
        end
    end
```

Sources: [egs/tts/VITS/README.md:6-6]()

## Implementation in Amphion

The VITS implementation in Amphion follows a modular structure with clear separation between training, inference, and data processing components.

```mermaid
classDiagram
    class SynthesizerTrn {
        +forward()
        +infer()
    }
    
    class VitsInference {
        -_build_model()
        -_build_test_dataset()
        +inference_for_batches()
        +inference_for_single_utterance()
    }
    
    class TTSInference {
        +__init__(args, cfg)
    }
    
    class VITSTestDataset {
        +__getitem__(index)
        +__len__()
    }
    
    class VITSTestCollator {
        +__call__(batch)
    }
    
    TTSInference <|-- VitsInference
    VitsInference --> SynthesizerTrn: uses
    VitsInference --> VITSTestDataset: uses
    VitsInference --> VITSTestCollator: uses
```

Sources: [models/tts/vits/vits_inference.py:20-164]()

## Training Process

Training VITS in Amphion follows a four-stage process:

1. **Data preparation**: Configure dataset paths in the config file
2. **Feature extraction**: Extract phonemes and process audio data
3. **Training**: Train the model from scratch or fine-tune existing models
4. **Inference**: Generate speech from text input

### Configuration

VITS training requires configuration in the `exp_config.json` file, which includes dataset paths, preprocessing parameters, and model hyperparameters.

| Configuration Section | Description |
|----------------------|-------------|
| `dataset` | List of datasets to use for training |
| `dataset_path` | Paths to each dataset directory |
| `preprocess` | Feature extraction settings including phoneme extraction method |
| `model` | Model architecture parameters |
| `train` | Training parameters like batch size and optimizer settings |

Sources: [egs/tts/VITS/README.md:29-39](), [egs/tts/VITS/README.md:46-61]()

### Feature Extraction

The preprocessing stage extracts phoneme sequences and prepares the audio data:

```bash
sh egs/tts/VITS/run.sh --stage 1
```

Key preprocessing steps include:
- Phoneme extraction using the specified phoneme extractor (espeak, pypinyin, or lexicon)
- Audio processing and normalization
- Speaker ID extraction for multi-speaker models

Sources: [egs/tts/VITS/README.md:64-72](), [egs/tts/VITS/run.sh:79-83]()

### Model Training

Training can be performed from scratch:

```bash
sh egs/tts/VITS/run.sh --stage 2 --name [YourExptName]
```

Or by resuming from an existing checkpoint:

```bash
sh egs/tts/VITS/run.sh --stage 2 --name [YourExptName] --resume true
```

The training process utilizes adversarial learning with a combination of reconstruction loss, KL divergence, and adversarial loss to optimize the model.

Sources: [egs/tts/VITS/README.md:93-97](), [egs/tts/VITS/README.md:101-132](), [egs/tts/VITS/run.sh:85-117]()

## Inference

VITS supports two inference modes:

### Single Text Inference

For single-speaker models:

```bash
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/[YourExptName] \
    --infer_output_dir Amphion/ckpts/tts/[YourExptName]/result \
    --infer_mode "single" \
    --infer_text "This is a clip of generated speech with the given text from a TTS model."
```

For multi-speaker models:

```bash
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/[YourExptName] \
    --infer_output_dir Amphion/ckpts/tts/[YourExptName]/result \
    --infer_mode "single" \
    --infer_text "This is a clip of generated speech with the given text from a TTS model." \
    --infer_speaker_name "hifitts_92"
```

Sources: [egs/tts/VITS/README.md:167-186](), [egs/tts/VITS/run.sh:163-175]()

### Batch Inference

For generating speech for multiple texts:

```bash
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/[YourExptName] \
    --infer_output_dir Amphion/ckpts/tts/[YourExptName]/result \
    --infer_mode "batch" \
    --infer_dataset "LJSpeech" \
    --infer_testing_set "test"
```

Sources: [egs/tts/VITS/README.md:188-207]()

## Inference Pipeline

The inference process in VITS follows these steps:

```mermaid
flowchart TD
    A["Text Input"] --> B["phoneExtractor.extract_phone()"]
    B --> C["phoneIDCollation.get_phone_id_sequence()"]
    C --> D["phone_id_seq to tensor"]
    
    E["Speaker Name (optional)"] --> F["Speaker ID Lookup from spk2id.json"]
    F --> G["speaker_id to tensor"]
    
    D --> H["model.infer()"]
    G --> H
    
    H --> I["Extract audio from outputs['y_hat']"]
    I --> J["Return audio"]
    
    subgraph "VitsInference.inference_for_single_utterance()"
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```

Sources: [models/tts/vits/vits_inference.py:103-163]()

## Code Structure

The VITS implementation is organized into the following key files:

| File Path | Description |
|-----------|-------------|
| `models/tts/vits/vits.py` | Core model implementation with `SynthesizerTrn` class |
| `models/tts/vits/vits_inference.py` | Inference functionality through `VitsInference` class |
| `models/tts/vits/vits_dataset.py` | Dataset and collator classes for VITS |
| `egs/tts/VITS/run.sh` | Main entry script for preprocessing, training, and inference |
| `egs/tts/VITS/exp_config.json` | Configuration file for model parameters and settings |

### Key Classes and Functions

#### VitsInference

The `VitsInference` class handles model loading and speech generation:

- `_build_model()`: Constructs the VITS model
- `inference_for_batches()`: Generates speech for multiple texts
- `inference_for_single_utterance()`: Generates speech for a single text input

Sources: [models/tts/vits/vits_inference.py:20-163]()

## Mel Spectrogram Processing

VITS uses mel spectrograms as an intermediate representation, processed using functions from `utils/mel.py`:

- `extract_mel_features()`: Converts audio waveforms to mel spectrograms
- `mel_spectrogram_torch()`: Alternative implementation for mel extraction
- `spectral_normalize_torch()`: Applies dynamic range compression to mel spectrograms

Sources: [utils/mel.py:111-170](), [utils/mel.py:55-104]()

## Integration with Other Amphion Components

VITS shares infrastructure with other TTS models in Amphion:

- The text processing pipeline uses the same phoneme extractors as FastSpeech2 and VALL-E
- The training and inference scripts follow a similar structure to other TTS models
- Mel spectrogram processing is shared across vocoder implementations

### Comparison with Other TTS Models

| Model | Architecture | End-to-End | Requires External Vocoder |
|-------|-------------|------------|---------------------------|
| VITS | Conditional VAE + GAN | Yes | No (integrated HiFi-GAN) |
| FastSpeech2 | Feed-forward Transformer | No | Yes |
| VALL-E | Neural codec language model | Yes | No |

Sources: [egs/tts/VITS/README.md:6-6](), [models/tts/fastspeech2/fs2.py:372-462](), [egs/tts/VALLE/README.md:3-3]()

## Pre-trained Models

Amphion provides a pre-trained VITS model trained on LJSpeech, available at [huggingface.co/amphion/vits-ljspeech](https://huggingface.co/amphion/vits-ljspeech). This model can be used directly for inference.

Sources: [egs/tts/VITS/README.md:148-148](), [egs/tts/VITS/README.md:210-210]()

## Reference

```bibtex
@inproceedings{kim2021conditional,
  title={Conditional variational autoencoder with adversarial learning for end-to-end text-to-speech},
  author={Kim, Jaehyeon and Kong, Jungil and Son, Juhee},
  booktitle={International Conference on Machine Learning},
  pages={5530--5540},
  year={2021},
}
```

Sources: [egs/tts/VITS/README.md:213-221]()

---

# Page: Other TTS Models

# Other TTS Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/README.md](egs/tts/README.md)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



This page provides technical documentation for additional text-to-speech (TTS) models in Amphion that don't have dedicated pages. For information about the main TTS models, please refer to [VALL-E and VALL-E V2](#2.1), [MaskGCT](#2.2), [VITS](#2.3), and [FastSpeech2](#2.4).

## Overview of Additional TTS Models

Amphion includes several additional TTS models beyond the primary models covered in separate documentation. These models provide alternative approaches to speech synthesis with different trade-offs in terms of quality, control, and complexity.

```mermaid
flowchart TD
    subgraph "Additional TTS Models"
        DeBaTTS["DeBaTTS"]
        Jets["Jets"]
        NaturalSpeech2["NaturalSpeech2"]
        Vevo["Vevo-TTS"]
    end

    subgraph "Architecture Types"
        AR["Auto-regressive"]
        NAR["Non-autoregressive"]
        Hybrid["Hybrid approaches"]
        Diffusion["Diffusion-based"]
    end

    DeBaTTS --> Hybrid
    Jets --> NAR
    NaturalSpeech2 --> Diffusion
    Vevo --> AR
```

Sources: [README.md:59-66]()

## DeBaTTS

DeBaTTS is a TTS system that uses a multi-stage approach to generate speech from text. It consists of several components working together to transform text into high-quality audio.

### Architecture

DeBaTTS follows a two-stage approach:
1. **Text to Semantic Conversion**: Converting input text to semantic tokens using a LLaMa-based model
2. **Semantic to Acoustic Conversion**: Converting semantic tokens to acoustic tokens using a SoundStorm model
3. **Waveform Generation**: Converting acoustic tokens to waveform using a codec decoder

```mermaid
flowchart LR
    Text["Text Input"] --> G2P["G2P Module"]
    G2P --> PhoneID["Phone IDs"]
    PhoneID --> T2SModel["T2SLlama Model"]
    
    SpeechPrompt["Speech Prompt"] --> FeatureExtractor["Feature Extractor"]
    FeatureExtractor --> InputFeatures["Input Features"]
    InputFeatures --> SemanticModel["Semantic Model"]
    SemanticModel --> SemanticTokens["Semantic Tokens"]
    
    T2SModel --> PredictSemanticTokens["Predicted Semantic Tokens"]
    SemanticTokens --> PredictSemanticTokens
    
    PredictSemanticTokens --> SoundStorm["SoundStorm Model"]
    SpeechPrompt --> AcousticEncoder["Acoustic Encoder"]
    AcousticEncoder --> AcousticCode["Acoustic Code"]
    AcousticCode --> SoundStorm
    
    SoundStorm --> PredictAcousticTokens["Predicted Acoustic Tokens"]
    PredictAcousticTokens --> CodecDecoder["Codec Decoder"]
    CodecDecoder --> GeneratedSpeech["Generated Speech"]
```

Sources: [models/tts/debatts/try_inference_small_samples.py:40-591]()

### Key Components

1. **G2P Module**: Converts text to phonemes
   - Implements language-specific conversions
   - Handles multilingual text (primarily Chinese)

2. **Text-to-Semantic Model (T2SLlama)**: 
   - LLaMa-based architecture
   - Takes phoneme IDs and generates semantic tokens
   - Supports both single prompt and dual prompt mode

3. **SoundStorm Model**:
   - Diffusion-based acoustic model
   - Predicts acoustic tokens from semantic tokens
   - Uses both one-layer and full-layer versions for iterative refinement

4. **Codec Encoder/Decoder**:
   - Converts between acoustic features and waveform
   - Uses multi-quantizer approach for high-quality reconstruction

Sources: [models/tts/debatts/try_inference_small_samples.py:54-147](), [models/tts/debatts/utils/g2p_new/cleaners.py:10-16]()

### Inference Process

The DeBaTTS inference process involves several steps:

1. **Text Processing**:
   - Convert input text to phoneme IDs
   - Process prompt speech to extract features
   - Extract semantic tokens from prompt speech

2. **Text-to-Semantic Generation**:
   - Generate semantic tokens from phoneme IDs
   - Condition on prompt semantic tokens
   - Apply temperature, top-k, and top-p sampling for diversity control

3. **Semantic-to-Acoustic Generation**:
   - Convert semantic tokens to acoustic tokens using SoundStorm
   - First pass with one-layer model for initial prediction
   - Refinement with full model with multiple diffusion steps
   - Convert acoustic tokens to waveform with codec decoder

Sources: [models/tts/debatts/try_inference_small_samples.py:139-305](), [models/tts/debatts/try_inference_small_samples.py:423-591]()

## Jets

Jets is an end-to-end TTS model that jointly trains FastSpeech2 and HiFi-GAN with an alignment module.

### Architecture

```mermaid
flowchart TD
    Text["Text Input"] --> PhoneEmbedding["Phone Embedding"]
    PhoneEmbedding --> EncoderFFT["Encoder FFT Blocks"]
    EncoderFFT --> VAM["Variance Adaptor Module"]
    VAM --> DecoderFFT["Decoder FFT Blocks"]
    DecoderFFT --> Mel["Mel-Spectrogram"]
    Mel --> HiFiGAN["HiFi-GAN Vocoder"]
    HiFiGAN --> Audio["Generated Audio"]
    
    subgraph "Variance Adaptor Module"
        Duration["Duration Predictor"]
        Pitch["Pitch Predictor"]
        Energy["Energy Predictor"]
        LR["Length Regulator"]
    end
    
    subgraph "Joint Training"
        AlignmentLoss["Alignment Loss"]
        DurationLoss["Duration Loss"]
        MelLoss["Mel Loss"]
        AdversarialLoss["Adversarial Loss"]
    end
```

### Key Features

1. **Joint Training**:
   - Trains the acoustic model (FastSpeech2) and vocoder (HiFi-GAN) together
   - Uses a shared alignment module to ensure better synchronization

2. **Alignment Module**:
   - Provides direct alignment between text and speech without external aligners
   - Improves phoneme duration modeling accuracy

3. **End-to-End Optimization**:
   - Optimizes the entire pipeline with a combined loss function
   - Reduces accumulated errors between components

Sources: [README.md:64]()

## NaturalSpeech2

NaturalSpeech2 is a TTS architecture that utilizes a latent diffusion model to generate natural-sounding voices.

### Architecture

```mermaid
flowchart TD
    Text["Text Input"] --> TextEncoder["Text Encoder"]
    TextEncoder --> TextRepresentation["Text Representation"]
    TextRepresentation --> DurationPredictor["Duration Predictor"]
    DurationPredictor --> LengthRegulator["Length Regulator"]
    LengthRegulator --> AlignedTextFeatures["Aligned Text Features"]
    
    AlignedTextFeatures --> LatentDiffusion["Latent Diffusion Model"]
    RefSpeech["Reference Speech"] --> ReferenceEncoder["Reference Encoder"]
    ReferenceEncoder --> SpeakerEmbedding["Speaker Embedding"]
    SpeakerEmbedding --> LatentDiffusion
    
    LatentDiffusion --> LatentRepresentation["Latent Representation"]
    LatentRepresentation --> Decoder["Decoder"]
    Decoder --> Waveform["Generated Waveform"]
```

### Key Features

1. **Latent Diffusion Model**:
   - Operates in latent space rather than raw audio
   - Enables high-quality generation with fewer computational resources

2. **Reference-based Synthesis**:
   - Uses reference audio to capture speaker's voice characteristics
   - Supports zero-shot voice cloning

3. **Progressive Training**:
   - Uses progressive training strategy for stable diffusion model learning
   - Enables high-quality synthesis of long sequences

Sources: [README.md:63]()

## Vevo-TTS

Vevo-TTS is a part of the Vevo voice imitation framework, providing controllable text-to-speech synthesis with the ability to control both timbre and style.

### Architecture

```mermaid
flowchart TD
    Text["Text Input"] --> PhoneTokenizer["Phone Tokenizer"]
    PhoneTokenizer --> PhoneTokens["Phone Tokens"]
    
    subgraph "Style and Timbre Control"
        RefSpeech["Reference Speech"] --> ContentTokenizer["Content Tokenizer"]
        RefSpeech --> ContentStyleTokenizer["Content-Style Tokenizer"]
        ContentTokenizer --> ContentTokens["Content Tokens"]
        ContentStyleTokenizer --> StyleTokens["Style Tokens"]
        ContentStyleTokenizer --> TimbreTokens["Timbre Tokens"]
    end
    
    PhoneTokens --> ARTransformer["Auto-regressive Transformer"]
    ContentTokens --> ARTransformer
    StyleTokens --> ARTransformer
    
    ARTransformer --> ContentStyleTokens["Content-Style Tokens"]
    ContentStyleTokens --> FMTransformer["Flow-matching Transformer"]
    TimbreTokens --> FMTransformer
    
    FMTransformer --> Mel["Mel-Spectrogram"]
    Mel --> Vocoder["Vocoder"]
    Vocoder --> Speech["Generated Speech"]
```

### Key Components

1. **Phone Tokenizer**:
   - Converts input text to phoneme tokens
   - Supports multiple languages

2. **Auto-regressive Transformer**:
   - Takes phone tokens and content tokens as input
   - Predicts content-style tokens with style control
   - 780M parameter model trained on diverse speech data

3. **Flow-matching Transformer**:
   - Predicts mel-spectrogram from content-style tokens
   - Allows for timbre control using reference speech
   - 350M parameter model designed for high fidelity audio

4. **Vocoder**:
   - Converts mel-spectrogram to waveform
   - Uses Vocos-based architecture for high-quality synthesis

Sources: [models/vc/vevo/README.md:16-21](), [models/svc/vevosing/README.md:17-26]()

### Training and Inference

#### Training Process

The Vevo-TTS training process involves:

1. **Content Tokenizer Training**:
   - VQ-VAE based tokenizer with small vocabulary (32)
   - Focuses on content information from speech

2. **Content-Style Tokenizer Training**:
   - VQ-VAE based tokenizer with large vocabulary (8192-16384)
   - Captures both content and style information

3. **Auto-regressive Transformer Training**:
   - Predicts content-style tokens from phone tokens
   - Conditioned on reference content tokens

4. **Flow-matching Transformer Training**:
   - Predicts mel-spectrogram from content-style tokens
   - Allows for fine-grained control of timbre

5. **Vocoder Training**:
   - Joint training on speech and singing data
   - Ensures high-quality waveform generation

Sources: [models/vc/vevo/README.md:82-206](), [models/svc/vevosing/README.md:100-256]()

#### Inference Process

For inference, Vevo-TTS follows these steps:

1. Process input text through the phone tokenizer
2. Extract content and style tokens from reference speech
3. Generate content-style tokens using the auto-regressive transformer
4. Convert to mel-spectrogram using the flow-matching transformer
5. Generate final audio using the vocoder

Vevo-TTS supports both zero-shot voice cloning and style transfer during inference.

Sources: [models/vc/vevo/README.md:66-81](), [models/svc/vevosing/README.md:87-98]()

## Comparison of TTS Models

| Model | Architecture | Key Features | Advantages | Use Cases |
|-------|-------------|--------------|------------|-----------|
| DeBaTTS | Two-stage with LLaMa and SoundStorm | Text-to-semantic-to-acoustic pipeline | High quality with controllable generation | General TTS with expressive speech |
| Jets | Joint FastSpeech2 and HiFi-GAN | End-to-end training with alignment module | No need for external aligners | Fast and robust TTS |
| NaturalSpeech2 | Latent diffusion model | Reference-based synthesis | High naturalness | Zero-shot voice cloning |
| Vevo-TTS | Auto-regressive + Flow-matching transformers | Controllable timbre and style | Fine-grained voice control | Voice cloning and style transfer |

## Implementation Considerations

When choosing between these TTS models, consider the following factors:

1. **Quality Requirements**:
   - For highest quality: NaturalSpeech2 or Vevo-TTS
   - For faster inference: Jets

2. **Control Needs**:
   - For style and timbre control: Vevo-TTS
   - For general purpose: DeBaTTS or Jets

3. **Voice Cloning**:
   - Zero-shot capabilities: NaturalSpeech2 and Vevo-TTS
   - Speaker adaptation: DeBaTTS

4. **Integration with Other Systems**:
   - For voice conversion integration: Vevo-TTS (part of Vevo framework)
   - For standalone TTS: Jets or NaturalSpeech2

Sources: [README.md:58-66](), [models/vc/vevo/README.md:16-21]()

## Extending TTS Models

The modular architecture of Amphion makes it possible to extend these TTS models or create new ones by combining components. For example:

- Use the DeBaTTS text-to-semantic model with different acoustic models
- Replace the vocoder in Jets with other options like BigVGAN or APNet
- Incorporate the flow-matching transformer from Vevo into other TTS pipelines

For training custom TTS models, refer to the training recipes provided in the repository.

---

# Page: Voice Conversion (VC)

# Voice Conversion (VC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



Voice Conversion (VC) is the task of converting a source speaker's voice to sound like a target speaker while preserving linguistic content. Amphion provides multiple VC models capable of zero-shot timbre transformation, style control, and noise-robust conversion.

This page covers voice conversion models and their architectures. For Singing Voice Conversion (SVC), which handles musical voice transformation, see [Singing Voice Conversion](#5). For text-driven speech generation, see [Text-to-Speech](#3). For accent transformation specifically, see the Vevo-Style variant described in section 4.1.

**Sources:** [README.md:69-76](), [models/vc/vevo/README.md:1-23]()

## Supported Voice Conversion Models

Amphion supports three distinct VC approaches, each addressing different conversion scenarios:

| Model | Type | Key Features | Pre-trained Data |
|-------|------|--------------|------------------|
| **Vevo-Timbre** | Style-preserved VC | Zero-shot timbre conversion with style preservation | Emilia 101k hours |
| **Vevo-Voice** | Style-converted VC | Full voice conversion including style transfer | Emilia 101k hours |
| **Vevo-Style** | Accent/Style conversion | Zero-shot accent and emotion conversion | Emilia 101k hours |
| **FACodec** | Attribute factorization | Subspace decomposition for prosody/timbre/content | NaturalSpeech3 training |
| **Noro** | Noise-robust VC | Dual-branch encoding for noisy reference speech | Custom training |

**Sources:** [README.md:69-76](), [models/vc/vevo/README.md:15-22]()

## Vevo Architecture Overview

The Vevo framework uses a hierarchical two-stage generation process with self-supervised tokenization. The architecture separates voice into multiple disentangled representations for controllable generation.

```mermaid
graph TB
    subgraph Input["Input Audio Processing"]
        SrcAudio["Source Audio<br/>(16kHz)"]
        RefAudio["Reference Audio<br/>(Timbre/Style)"]
    end
    
    subgraph Tokenizers["Neural Tokenization Layer"]
        CT["Content Tokenizer<br/>models/codec/vevo/fvq32<br/>Vocab=32, 12.5Hz"]
        CST["Content-Style Tokenizer<br/>models/codec/vevo/fvq8192<br/>Vocab=8192, 12.5Hz"]
        W2VBERT["W2V-BERT-2.0<br/>Layer 17 features<br/>Mean/Std normalization"]
    end
    
    subgraph Stage1["Stage 1: Text2Semantic (T2S)"]
        ARModel["Auto-regressive Transformer<br/>models/tts/text2semantic/t2s_model.py<br/>T2SLlama class<br/>780M parameters"]
        PhoneInput["Phone Sequence<br/>(from text/ASR)"]
        SemTokens["Content/Content-Style Tokens<br/>Semantic representation"]
    end
    
    subgraph Stage2["Stage 2: Semantic2Acoustic (S2A)"]
        FMModel["Flow-matching Transformer<br/>models/vc/flow_matching_transformer/<br/>DiffLlama class<br/>350M parameters"]
        MelSpec["Mel-Spectrogram<br/>100-dim, 22kHz"]
    end
    
    subgraph Vocoder["Vocoder Layer"]
        VocosModel["Vocos Vocoder<br/>egs/vocoder/vocos/<br/>Unified speech+singing"]
        OutputAudio["Generated Audio<br/>24kHz waveform"]
    end
    
    SrcAudio --> W2VBERT
    RefAudio --> W2VBERT
    
    W2VBERT -->|Extract Layer 17| CT
    W2VBERT -->|Extract Layer 17| CST
    
    CT -->|32 discrete codes| ARModel
    CST -->|8192 discrete codes| ARModel
    PhoneInput --> ARModel
    
    ARModel -->|Predict tokens| SemTokens
    
    SemTokens --> FMModel
    CST -.->|Reference style| FMModel
    
    FMModel -->|Flow-matching<br/>Non-autoregressive| MelSpec
    
    MelSpec --> VocosModel
    VocosModel --> OutputAudio
    
    RefAudio -.->|Timbre/Style<br/>conditioning| FMModel
```

**Diagram: Vevo Two-Stage Generation Architecture**

The architecture consists of four main components:

1. **Neural Tokenization**: W2V-BERT features are quantized into discrete tokens at two granularities
2. **Auto-regressive Stage (T2S)**: Predicts semantic tokens from phoneme sequences
3. **Flow-matching Stage (S2A)**: Generates mel-spectrograms from semantic tokens
4. **Vocoder**: Converts mel-spectrograms to audio waveforms

**Sources:** [models/vc/vevo/README.md:7-22](), [models/svc/vevosing/README.md:7-26](), Diagram 2 and Diagram 5 from high-level diagrams

## Tokenizer Design

The Vevo framework employs two specialized tokenizers that extract disentangled speech representations from W2V-BERT features.

### Content Tokenizer

The Content Tokenizer extracts high-level semantic content information:

- **Vocabulary Size**: 32
- **Frame Rate**: 12.5 Hz (80ms per frame)
- **Bit Rate**: 50 bps (bits per second)
- **Architecture**: Single-codebook VQ-VAE with RepCodec
- **Purpose**: Captures linguistic content with minimal style information

**Configuration**: [egs/codec/vevo/fvq32.json]()  
**Training Script**: [egs/codec/vevo/fvq32.sh]()

### Content-Style Tokenizer

The Content-Style Tokenizer captures fine-grained content with style details:

- **Vocabulary Size**: 8192
- **Frame Rate**: 12.5 Hz (80ms per frame)  
- **Bit Rate**: 162.5 bps
- **Architecture**: Single-codebook VQ-VAE with RepCodec
- **Purpose**: Preserves content, prosody, and style information

**Configuration**: [egs/codec/vevo/fvq8192.json:122-132]()  
**Training Script**: [egs/codec/vevo/fvq8192.sh]()

Both tokenizers use W2V-BERT layer 17 features as input, normalized by mean and standard deviation computed on the training data.

```mermaid
graph LR
    subgraph Feature["W2V-BERT Feature Extraction"]
        Audio["Input Audio<br/>16kHz"]
        W2V["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        Layer17["Layer 17 Features<br/>(B, T, 1024)"]
        Norm["Mean/Std<br/>Normalization"]
    end
    
    subgraph CT_Path["Content Tokenizer Path"]
        CT_Encoder["RepCodec Encoder<br/>Vocos-based CNN"]
        CT_VQ["Vector Quantizer<br/>Codebook=32"]
        CT_Decoder["RepCodec Decoder<br/>Vocos-based"]
        CT_Tokens["Content Tokens<br/>Shape: (B, T)"]
    end
    
    subgraph CST_Path["Content-Style Tokenizer Path"]
        CST_Encoder["RepCodec Encoder<br/>Vocos-based CNN"]
        CST_VQ["Vector Quantizer<br/>Codebook=8192"]
        CST_Decoder["RepCodec Decoder<br/>Vocos-based"]
        CST_Tokens["Content-Style Tokens<br/>Shape: (B, T)"]
    end
    
    Audio --> W2V
    W2V --> Layer17
    Layer17 --> Norm
    
    Norm --> CT_Encoder
    CT_Encoder --> CT_VQ
    CT_VQ --> CT_Decoder
    CT_VQ --> CT_Tokens
    
    Norm --> CST_Encoder
    CST_Encoder --> CST_VQ
    CST_VQ --> CST_Decoder
    CST_VQ --> CST_Tokens
```

**Diagram: Tokenizer Architecture**

**Sources:** [models/vc/vevo/README.md:108-133](), [models/svc/vevosing/README.md:22-23](), [models/base/emilia_dataset.py:36-37]()

## Auto-regressive Transformer (T2S)

The T2S stage uses an auto-regressive transformer to predict content-style tokens from input phonemes and reference content tokens.

### Architecture Specifications

| Parameter | Value |
|-----------|-------|
| Model Class | `T2SLlama` |
| Hidden Size | 2048 |
| Intermediate Size | 8192 |
| Number of Layers | Variable (configurable) |
| Attention Heads | 16 |
| Parameter Count | ~780M |
| Input Vocabulary | 1024 (phonemes) |
| Output Vocabulary | 8192 (content-style tokens) |

### Special Token IDs

The model uses special tokens to demarcate different sequence regions:

```python
# From models/tts/text2semantic/t2s_model.py
pad_token_id = 9216
bos_target_id = 9217
eos_target_id = 9218
bos_phone_id = 9219
eos_phone_id = 9220
bos_prompt0_id = 9221  # For style reference
eos_prompt0_id = 9222
```

### Inference Process

The T2S model performs conditional generation:

1. **Input Construction**: Concatenate phoneme sequence with special tokens
2. **Prompt Conditioning**: Use reference audio's content-style tokens as prompt
3. **Auto-regressive Sampling**: Generate target tokens using top-k/top-p sampling
4. **Temperature Control**: Adjust randomness via temperature parameter

**Configuration**: [egs/vc/AutoregressiveTransformer/ar_conversion.json:139-163]()  
**Implementation**: [models/tts/text2semantic/t2s_model.py]()  
**Training Script**: [egs/vc/AutoregressiveTransformer/ar_conversion.sh]()

**Sources:** [models/vc/vevo/README.md:136-176](), [models/tts/debatts/try_inference_small_samples.py:54-72]()

## Flow-matching Transformer (S2A)

The S2A stage uses a non-autoregressive flow-matching transformer to generate mel-spectrograms from content-style tokens.

### Architecture Components

The flow-matching model is implemented as `DiffLlama` in [models/vc/flow_matching_transformer/llama_nar.py:127-397]():

| Component | Description |
|-----------|-------------|
| **Base Architecture** | Modified LlamaModel with adaptive normalization |
| **Hidden Size** | 1024 |
| **Number of Layers** | 16 |
| **Attention Heads** | 16 |
| **Parameter Count** | ~350M |
| **Input** | Content-style tokens (8192 vocab) |
| **Output** | Mel-spectrogram (100-dim) |

### Key Architectural Features

```mermaid
graph TB
    subgraph Input["Input Processing"]
        CSTokens["Content-Style Tokens<br/>from T2S stage"]
        DiffStep["Diffusion Step t<br/>Sinusoidal embedding"]
        Mel["Noisy Mel-Spectrogram<br/>x_t at step t"]
    end
    
    subgraph Conditioning["Conditioning Modules"]
        CondMLP["Condition MLP<br/>models/vc/flow_matching_transformer/<br/>llama_nar.py:166-169"]
        StepMLP["Diffusion Step MLP<br/>llama_nar.py:159-163"]
        MelMLP["Mel Input MLP<br/>llama_nar.py:171-175"]
    end
    
    subgraph Backbone["LlamaNAR Backbone"]
        Layer1["LlamaNARDecoderLayer 1<br/>Adaptive RMSNorm<br/>llama_nar.py:53-124"]
        Layer2["LlamaNARDecoderLayer 2<br/>..."]
        LayerN["LlamaNARDecoderLayer N<br/>Non-causal attention"]
        FinalNorm["LlamaAdaptiveRMSNorm<br/>llama_nar.py:32-50"]
    end
    
    subgraph Output["Output Processing"]
        OutMLP["Mel Output MLP<br/>llama_nar.py:177-181"]
        PredMel["Predicted Clean Mel<br/>x_0 or velocity v"]
    end
    
    CSTokens --> CondMLP
    DiffStep --> StepMLP
    Mel --> MelMLP
    
    CondMLP --> Layer1
    StepMLP -.->|Adaptive norm| Layer1
    MelMLP --> Layer1
    
    Layer1 --> Layer2
    Layer2 --> LayerN
    
    StepMLP -.->|Adaptive norm| FinalNorm
    LayerN --> FinalNorm
    
    FinalNorm --> OutMLP
    OutMLP --> PredMel
```

**Diagram: Flow-matching Transformer Architecture**

### Adaptive Layer Normalization

The model uses `LlamaAdaptiveRMSNorm` [models/vc/flow_matching_transformer/llama_nar.py:32-50]() which conditions normalization on the diffusion step:

- **Standard RMSNorm**: Normalizes variance
- **Adaptive Weight**: Linear layer maps diffusion step embedding to normalization weight
- **Zero Initialization**: Weight initialized to zeros, bias to ones

### Non-causal Attention

Unlike the AR stage, the flow-matching transformer uses non-causal (bidirectional) attention [models/vc/flow_matching_transformer/llama_nar.py:199-234](), allowing each position to attend to all other positions. This enables parallel generation of the entire mel-spectrogram.

**Configuration**: [egs/vc/FlowMatchingTransformer/fm_contentstyle.json:180-197]()  
**Implementation**: [models/vc/flow_matching_transformer/llama_nar.py]()  
**Training Script**: [egs/vc/FlowMatchingTransformer/fm_contentstyle.sh]()

**Sources:** [models/vc/flow_matching_transformer/llama_nar.py](), [models/vc/vevo/README.md:178-204]()

## Vevo Model Variants

The Vevo framework supports multiple task-specific variants by combining tokenizers and transformers differently.

### Vevo-Timbre (Style-preserved VC)

**Task**: Convert source speaker's timbre to target while preserving speaking style (prosody, emotion, accent).

**Pipeline**:
1. Extract content-style tokens from source audio (S2A only)
2. Use reference audio for timbre conditioning
3. Flow-matching transformer generates mel-spectrogram

**Use Case**: Voice anonymization, speaker adaptation with style consistency

**Inference Script**: [models/vc/vevo/infer_vevotimbre.py]()

### Vevo-Voice (Style-converted VC)

**Task**: Full voice conversion including both timbre and style transfer.

**Pipeline**:
1. Text-to-semantic: AR transformer predicts content-style tokens from phonemes
2. Semantic-to-acoustic: FM transformer generates mel-spectrogram
3. Use both content and content-style tokenizers

**Use Case**: Complete voice imitation, voice cloning

**Inference Script**: [models/vc/vevo/infer_vevovoice.py]()

### Vevo-Style (Accent/Emotion Conversion)

**Task**: Convert speaking style (accent, emotion) while preserving timbre.

**Pipeline**:
1. Use flow-matching transformer only
2. Style reference audio conditions generation
3. Source speaker's timbre is preserved

**Use Case**: Accent conversion, emotion transfer, speaking style adaptation

**Inference Script**: [models/vc/vevo/infer_vevostyle.py]()

### Vevo-TTS (Text-to-Speech)

**Task**: Zero-shot TTS with controllable timbre and style.

**Pipeline**:
1. Text → Phonemes → Content-style tokens (AR)
2. Content-style tokens → Mel-spectrogram (FM)
3. Reference audio conditions both timbre and style

**Use Case**: Text-to-speech with voice cloning

**Inference Script**: [models/vc/vevo/infer_vevotts.py]()

```mermaid
graph TB
    subgraph Variants["Vevo Model Variants"]
        direction LR
        
        subgraph Timbre["Vevo-Timbre<br/>(FM only)"]
            T1["Source Audio → CST → FM → Mel"]
            T2["Reference: Timbre only"]
        end
        
        subgraph Voice["Vevo-Voice<br/>(AR + FM)"]
            V1["Text → Phones → AR → CST codes"]
            V2["CST codes → FM → Mel"]
            V3["Reference: Full voice"]
        end
        
        subgraph Style["Vevo-Style<br/>(FM only)"]
            S1["Source Audio → CST → FM → Mel"]
            S2["Reference: Style only"]
        end
        
        subgraph TTS["Vevo-TTS<br/>(AR + FM)"]
            TT1["Text → Phones → AR → CST codes"]
            TT2["CST codes → FM → Mel"]
            TT3["Reference: Timbre + Style"]
        end
    end
    
    subgraph Shared["Shared Components"]
        CT_Shared["Content Tokenizer<br/>vocab=32"]
        CST_Shared["Content-Style Tokenizer<br/>vocab=8192"]
        AR_Shared["AR Transformer<br/>780M"]
        FM_Shared["FM Transformer<br/>350M"]
        Vocos_Shared["Vocos Vocoder"]
    end
    
    Timbre -.-> FM_Shared
    Timbre -.-> CST_Shared
    Timbre -.-> Vocos_Shared
    
    Voice -.-> AR_Shared
    Voice -.-> FM_Shared
    Voice -.-> CT_Shared
    Voice -.-> CST_Shared
    Voice -.-> Vocos_Shared
    
    Style -.-> FM_Shared
    Style -.-> CST_Shared
    Style -.-> Vocos_Shared
    
    TTS -.-> AR_Shared
    TTS -.-> FM_Shared
    TTS -.-> CT_Shared
    TTS -.-> CST_Shared
    TTS -.-> Vocos_Shared
```

**Diagram: Vevo Variant Component Usage**

**Sources:** [models/vc/vevo/README.md:15-21](), [README.md:66-76]()

## FACodec: Attribute Factorization Codec

FACodec decomposes speech into independent subspaces representing content, prosody, and timbre through self-supervised learning.

### Architecture Overview

FACodec uses a subspace decomposition approach:

1. **Encoder**: Projects speech into a high-dimensional latent space
2. **Subspace Factorization**: Decomposes latent into content, prosody, timbre subspaces
3. **Vector Quantization**: Quantizes each subspace separately
4. **Decoder**: Reconstructs speech from quantized codes

### Key Features

- **Zero-shot VC**: Direct manipulation of timbre subspace enables zero-shot conversion
- **Attribute Control**: Independent control over content, prosody, and timbre
- **Compression**: Efficient neural audio codec with factorized representation

**Pre-trained Model**: [HuggingFace amphion/naturalspeech3_facodec](https://huggingface.co/amphion/naturalspeech3_facodec)  
**Paper**: [arXiv:2403.03100](https://arxiv.org/abs/2403.03100)

**Sources:** [README.md:74-75](), [README.md:79]()

## Noro: Noise-Robust Voice Conversion

Noro addresses the challenge of voice conversion when reference audio contains background noise or acoustic artifacts.

### Key Innovations

1. **Dual-branch Reference Encoding**: Separate encoders for clean and noisy references
2. **Noise-agnostic Contrastive Loss**: Encourages similar embeddings for clean/noisy versions of same speaker
3. **Robust Speaker Representation**: Maintains speaker identity despite noise

### Training Strategy

- **Data Augmentation**: Synthetic noise addition during training
- **Contrastive Learning**: Pull together embeddings of same speaker with different noise levels
- **Speaker Loss**: Noise-agnostic speaker similarity metric

**Documentation**: [egs/vc/Noro/README.md]()  
**Paper**: [arXiv:2411.19770](https://arxiv.org/abs/2411.19770)

**Sources:** [README.md:75-76]()

## Inference Pipeline

### Basic Inference Workflow

```mermaid
graph TB
    subgraph Setup["1. Environment Setup"]
        Clone["Clone repository<br/>git clone Amphion"]
        InstallDeps["Install dependencies<br/>pip install requirements"]
        InstallEspeak["Install espeak-ng<br/>phonemizer dependency"]
    end
    
    subgraph Prepare["2. Prepare Inputs"]
        SrcAudio["Source Audio<br/>.wav file"]
        RefAudio["Reference Audio<br/>.wav file"]
        Text["Target Text<br/>(for Vevo-Voice/TTS)"]
    end
    
    subgraph Inference["3. Run Inference"]
        LoadModels["Load Models<br/>Auto-download from HF"]
        ExtractFeats["Extract Features<br/>W2V-BERT processing"]
        Generate["Generate<br/>T2S → S2A → Vocoder"]
        SaveOutput["Save Output<br/>output.wav"]
    end
    
    subgraph Output["4. Generated Audio"]
        OutputWav["Converted Audio<br/>24kHz waveform"]
    end
    
    Clone --> InstallDeps
    InstallDeps --> InstallEspeak
    
    InstallEspeak --> SrcAudio
    SrcAudio --> LoadModels
    RefAudio --> LoadModels
    Text --> LoadModels
    
    LoadModels --> ExtractFeats
    ExtractFeats --> Generate
    Generate --> SaveOutput
    SaveOutput --> OutputWav
```

**Diagram: Inference Pipeline**

### Code Examples

#### Vevo-Timbre Inference

```bash
python -m models.vc.vevo.infer_vevotimbre
```

Default output location: `models/vc/vevo/wav/output*.wav`

#### Vevo-Voice Inference

```bash
python -m models.vc.vevo.infer_vevovoice
```

#### Vevo-Style Inference (Accent Conversion)

```bash
python -m models.vc.vevo.infer_vevostyle
```

### Model Download

Pre-trained models are automatically downloaded from HuggingFace on first run:

- **HuggingFace Repository**: [amphion/Vevo](https://huggingface.co/amphion/Vevo)
- **Model Components**: Tokenizers, AR Transformer, FM Transformer, Vocoder
- **Cache Location**: Default HuggingFace cache directory

**Sources:** [models/vc/vevo/README.md:24-81]()

## Training Pipeline

### Data Preparation

#### Emilia Dataset Setup

The Vevo models are trained on the Emilia dataset. Data loading requires configuration:

1. **Download Dataset**: Follow [Emilia instructions](https://huggingface.co/datasets/amphion/Emilia-Dataset)
2. **Configure Paths**: Edit [models/base/emilia_dataset.py:36-37]():

```python
MNT_PATH = "[Please fill out your emilia data root path]"
CACHE_PATH = "[Please fill out your emilia cache path]"
```

### Training Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: Train Tokenizers"]
        Train_CT["Train Content Tokenizer<br/>egs/codec/vevo/fvq32.sh<br/>Vocab=32"]
        Train_CST["Train Content-Style Tokenizer<br/>egs/codec/vevo/fvq8192.sh<br/>Vocab=8192"]
    end
    
    subgraph Stage2["Stage 2: Train AR Transformer"]
        Config_AR["Configure tokenizer paths<br/>ar_conversion.json"]
        Train_AR["Train AR Model<br/>egs/vc/AutoregressiveTransformer/<br/>ar_conversion.sh<br/>780M params"]
    end
    
    subgraph Stage3["Stage 3: Train FM Transformer"]
        Config_FM["Configure CST path<br/>fm_contentstyle.json"]
        Train_FM["Train FM Model<br/>egs/vc/FlowMatchingTransformer/<br/>fm_contentstyle.sh<br/>350M params"]
    end
    
    subgraph Stage4["Stage 4: Train Vocoder"]
        Train_Vocoder["Train Vocos Vocoder<br/>egs/vocoder/vocos/<br/>emilia.sh"]
    end
    
    subgraph Data["Data: Emilia 101k hours"]
        EmiliaData["6 languages: En, Zh, De, Fr, Ja, Ko<br/>215.6k hours total"]
    end
    
    EmiliaData --> Train_CT
    EmiliaData --> Train_CST
    
    Train_CT --> Config_AR
    Train_CST --> Config_AR
    Config_AR --> Train_AR
    
    Train_CST --> Config_FM
    Config_AR --> Train_FM
    Config_FM --> Train_FM
    
    EmiliaData --> Train_Vocoder
    
    Train_AR --> Inference["Inference Ready"]
    Train_FM --> Inference
    Train_Vocoder --> Inference
```

**Diagram: Training Pipeline Stages**

### Configuration Files

#### Tokenizer Training

**Content Tokenizer** [egs/codec/vevo/fvq32.json]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "codebook_dim": 8,
            ...
        }
    }
}
```

**Content-Style Tokenizer** [egs/codec/vevo/fvq8192.json:122-132]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            ...
        }
    }
}
```

#### AR Transformer Configuration

[egs/vc/AutoregressiveTransformer/ar_conversion.json:139-163]():
```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,
            "pretrained_path": "[path]/model.safetensors"
        },
        "output_repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/model.safetensors"
        }
    }
}
```

#### FM Transformer Configuration

[egs/vc/FlowMatchingTransformer/fm_contentstyle.json:180-197]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/model.safetensors"
        }
    }
}
```

### Training Commands

```bash
# 1. Train Content Tokenizer (Vocab=32)
sh egs/codec/vevo/fvq32.sh

# 2. Train Content-Style Tokenizer (Vocab=8192)
sh egs/codec/vevo/fvq8192.sh

# 3. Train AR Transformer for VC
sh egs/vc/AutoregressiveTransformer/ar_conversion.sh

# 4. Train AR Transformer for TTS
sh egs/vc/AutoregressiveTransformer/ar_synthesis.sh

# 5. Train FM Transformer
sh egs/vc/FlowMatchingTransformer/fm_contentstyle.sh
```

All commands should be run from the Amphion root directory.

**Sources:** [models/vc/vevo/README.md:82-207](), [models/svc/vevosing/README.md:99-256]()

## Vocoder Training

The Vevo framework uses a unified Vocos-based vocoder capable of handling both speech and singing voice.

### Vocoder Specifications

- **Architecture**: Vocos (Voicing-aware Codec)
- **Input**: 100-dimensional mel-spectrogram
- **Output**: 24kHz waveform
- **Parameter Count**: ~250M
- **Training Data**: Emilia 101k hours + optional singing data

### Training Configuration

[egs/vocoder/vocos/emilia_singnet.json]():
```json
{
    "singnet_path": "[path to singing data]/sing400.json"
}
```

### Training Command

```bash
sh egs/vocoder/vocos/emilia_singnet.sh
```

For speech-only vocoder:
```bash
sh egs/vocoder/vocos/emilia.sh
```

**Pre-trained Models**:
- Speech-only: [amphion/Vevo/acoustic_modeling/Vocoder](https://huggingface.co/amphion/Vevo/tree/main/acoustic_modeling/Vocoder)
- Speech+Singing: [amphion/Vevo1.5/acoustic_modeling/Vocoder](https://huggingface.co/amphion/Vevo1.5/tree/main/acoustic_modeling/Vocoder)

**Sources:** [models/vc/vevo/README.md:206-207](), [models/svc/vevosing/README.md:240-256]()

## Training Data Requirements

The Vevo models require substantial training data:

| Component | Training Data | Duration | Languages |
|-----------|---------------|----------|-----------|
| Tokenizers | Emilia | 101k hours | 6 languages (En, Zh, De, Fr, Ja, Ko) |
| AR Transformer | Emilia | 101k hours | 6 languages |
| FM Transformer | Emilia | 101k hours | 6 languages |
| Vocoder | Emilia | 101k hours | 6 languages |
| Vocoder (unified) | Emilia + SingNet | 101k + 7k hours | 6 languages + singing |

The Emilia dataset structure is documented in [Emilia Dataset and Preprocessing Pipeline](#2.1).

**Sources:** [preprocessors/Emilia/README.md:20-37](), [models/svc/vevosing/README.md:28-45]()

## Model Checkpoints and Distribution

All pre-trained Vevo models are distributed via HuggingFace:

```mermaid
graph TB
    subgraph HF["HuggingFace Model Hub"]
        VevoMain["amphion/Vevo<br/>Speech-only models"]
        Vevo15["amphion/Vevo1.5<br/>Speech+Singing models"]
    end
    
    subgraph Components["Model Components"]
        CT_HF["Content Tokenizer<br/>tokenizer/content_fvq32/"]
        CST_HF["Content-Style Tokenizer<br/>tokenizer/contentstyle_fvq8192/"]
        AR_HF["AR Transformer<br/>contentstyle_modeling/ar_*/"]
        FM_HF["FM Transformer<br/>acoustic_modeling/fm_*/"]
        Vocoder_HF["Vocos Vocoder<br/>acoustic_modeling/Vocoder/"]
    end
    
    subgraph Local["Local Inference"]
        AutoDownload["Automatic Download<br/>on first inference"]
        Cache["HF Cache Directory<br/>~/.cache/huggingface/"]
    end
    
    VevoMain --> CT_HF
    VevoMain --> CST_HF
    VevoMain --> AR_HF
    VevoMain --> FM_HF
    VevoMain --> Vocoder_HF
    
    Vevo15 --> CT_HF
    Vevo15 --> CST_HF
    Vevo15 --> AR_HF
    Vevo15 --> FM_HF
    Vevo15 --> Vocoder_HF
    
    CT_HF -.->|Download| AutoDownload
    CST_HF -.->|Download| AutoDownload
    AR_HF -.->|Download| AutoDownload
    FM_HF -.->|Download| AutoDownload
    Vocoder_HF -.->|Download| AutoDownload
    
    AutoDownload --> Cache
```

**Diagram: Model Distribution Architecture**

**Sources:** [models/vc/vevo/README.md:81](), [README.md:43-44]()

---

# Page: Vevo Family

# Vevo Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



The Vevo Family is a collection of zero-shot voice imitation models with controllable timbre and style attributes. This framework enables style-preserved voice conversion, style-converted voice conversion, accent conversion, and controllable text-to-speech synthesis. All variants share a common architecture based on two neural tokenizers and two transformer models.

For unified speech and singing voice modeling with Vevo, see [Vevo1.5 Unified Speech and Singing](#5.1). For other voice conversion approaches, see [Other VC Models](#4.2).

**Sources:** [models/vc/vevo/README.md:1-23](), [README.md:66-84]()

## Overview

### Model Variants

The Vevo family includes four specialized models that leverage different combinations of shared components:

| Model | Task | Description | Components Used |
|-------|------|-------------|-----------------|
| **Vevo-Timbre** | Style-Preserved VC | Converts timbre while preserving prosody and style | FM Transformer only |
| **Vevo-Style** | Accent/Emotion Conversion | Converts style attributes (accent, emotion) in zero-shot manner | FM Transformer only |
| **Vevo-Voice** | Style-Converted VC | Performs full voice conversion with both timbre and style transfer | AR + FM Transformers |
| **Vevo-TTS** | Controllable TTS | Generates speech from text with controllable timbre and style | AR + FM Transformers |

All models are trained on the Emilia dataset (101k hours across 6 languages: English, Chinese, German, French, Japanese, Korean).

**Sources:** [models/vc/vevo/README.md:15-21](), [README.md:72-76]()

### Architecture Diagram: Shared Components

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        Audio["Audio Waveform<br/>16kHz/24kHz"]
        Text["Text/Phonemes<br/>Multi-language"]
    end
    
    subgraph Tokenization["Neural Tokenization Layer"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0<br/>Layer 17 features"]
        
        ContentTok["Content Tokenizer<br/>RepCodec<br/>Vocab=32<br/>High-level content"]
        
        ContentStyleTok["Content-Style Tokenizer<br/>RepCodec<br/>Vocab=8192<br/>Content + style details"]
    end
    
    subgraph ARStage["Auto-regressive Stage (T2S)"]
        PhoneEnc["Phoneme Encoder<br/>Embedding layer"]
        
        T2SLlama["T2SLlama<br/>AR Transformer<br/>780M parameters<br/>Text → Semantic codes"]
        
        SamplingAR["Top-k/Top-p Sampling<br/>Temperature control"]
    end
    
    subgraph FMStage["Flow-matching Stage (S2A)"]
        DiffLlama["DiffLlama<br/>FM Transformer<br/>350M parameters<br/>Semantic → Acoustic"]
        
        CFM["Conditional Flow Matching<br/>Non-autoregressive"]
    end
    
    subgraph Vocoder["Vocoder Layer"]
        Vocos["Vocos<br/>250M parameters<br/>Mel-spec → Waveform"]
    end
    
    Audio -->|"Extract features"| W2VBERT
    W2VBERT -->|"Layer 17<br/>Normalize mean/std"| ContentTok
    W2VBERT -->|"Layer 17<br/>Normalize mean/std"| ContentStyleTok
    
    Text -->|"G2P conversion"| PhoneEnc
    PhoneEnc -->|"Phone IDs"| T2SLlama
    
    ContentTok -->|"Input codes<br/>Vocab=32"| T2SLlama
    ContentStyleTok -->|"Target codes<br/>Vocab=8192"| T2SLlama
    
    T2SLlama --> SamplingAR
    SamplingAR -->|"Predicted<br/>Content-Style codes"| DiffLlama
    
    ContentStyleTok -->|"Condition<br/>Prompt embedding"| DiffLlama
    
    DiffLlama --> CFM
    CFM -->|"Mel-spectrogram<br/>100-dim"| Vocos
    
    Vocos -->|"24kHz"| OutputAudio["Generated Audio"]
    
    style Tokenization fill:#f9f9f9
    style ARStage fill:#f9f9f9
    style FMStage fill:#f9f9f9
```

**Sources:** [models/vc/vevo/README.md:1-23](), [models/svc/vevosing/README.md:17-26]()

## Core Components

### Content Tokenizer

The Content Tokenizer is a single-codebook VQ-VAE with vocabulary size 32, designed to capture high-level linguistic content while discarding style and timbre information.

**Architecture:**
- Base model: `RepCodec` ([models/codec/kmeans/repcodec_model.py]())
- Input: W2V-BERT layer 17 features (normalized by mean/std)
- Output: Discrete codes at frame rate ~50 Hz
- Codebook size: 32
- Hidden size: 1024
- Vocos decoder: 384-dim, 12 layers

**Configuration:** [egs/codec/vevo/fvq32.json]()

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

**Training script:** [egs/codec/vevo/fvq32.sh]()

**Sources:** [models/vc/vevo/README.md:108-133](), [README.md:66-67]()

### Content-Style Tokenizer

The Content-Style Tokenizer is a single-codebook VQ-VAE with vocabulary size 8192, capturing fine-grained content combined with style and prosody attributes.

**Architecture:**
- Base model: `RepCodec` ([models/codec/kmeans/repcodec_model.py]())
- Input: W2V-BERT layer 17 features (normalized by mean/std)
- Output: Discrete codes at frame rate ~50 Hz
- Codebook size: 8192
- Hidden size: 1024
- Vocos decoder: 384-dim, 12 layers

**Configuration:** [egs/codec/vevo/fvq8192.json]()

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

**Training script:** [egs/codec/vevo/fvq8192.sh]()

**Sources:** [models/vc/vevo/README.md:108-133](), [README.md:66-67]()

### Auto-regressive Transformer (T2S)

The AR Transformer predicts content-style tokens from phoneme sequences and content tokens in an auto-regressive manner.

**Architecture:**
- Base model: `T2SLlama` ([models/tts/text2semantic/t2s_model.py]())
- Parameters: 780M
- Input: Phoneme IDs + Content tokens (prompt)
- Output: Content-Style tokens
- Sampling: Top-k, top-p with temperature control

**Key Configuration Parameters:**

```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,
            "pretrained_path": "[path]/content_tokenizer/model.safetensors"
        },
        "output_repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/content_style_tokenizer/model.safetensors"
        }
    }
}
```

**Training scripts:**
- Voice Conversion: [egs/vc/AutoregressiveTransformer/ar_conversion.sh]()
- TTS: [egs/vc/AutoregressiveTransformer/ar_synthesis.sh]()

**Sources:** [models/vc/vevo/README.md:135-177](), [README.md:66-67]()

### Flow-matching Transformer (S2A)

The FM Transformer generates mel-spectrograms from content-style tokens using conditional flow matching in a non-autoregressive manner.

**Architecture:**
- Base model: `DiffLlama` ([models/vc/flow_matching_transformer/llama_nar.py:127-397]())
- Parameters: 350M
- Input: Content-Style tokens
- Output: Mel-spectrogram (100-dim)
- Method: Conditional flow matching (non-autoregressive)

**Key Components:**
- `LlamaNARDecoderLayer`: Decoder layer with adaptive RMS normalization ([models/vc/flow_matching_transformer/llama_nar.py:53-124]())
- `SinusoidalPosEmb`: Diffusion step embedding ([models/vc/flow_matching_transformer/llama_nar.py:17-29]())
- `LlamaAdaptiveRMSNorm`: Adaptive normalization conditioned on diffusion step ([models/vc/flow_matching_transformer/llama_nar.py:32-50]())

**Training script:** [egs/vc/FlowMatchingTransformer/fm_contentstyle.sh]()

**Sources:** [models/vc/vevo/README.md:179-204](), [models/vc/flow_matching_transformer/llama_nar.py:1-398]()

## Model Variant Workflows

### Workflow Diagram: Four Variants

```mermaid
graph TB
    subgraph VevoTimbre["Vevo-Timbre: Style-Preserved VC"]
        direction LR
        VT_Source["Source Audio"]
        VT_Target["Target Audio<br/>(timbre reference)"]
        VT_CS["Content-Style<br/>Tokenizer"]
        VT_FM["FM Transformer"]
        VT_Vocoder["Vocos"]
        VT_Out["Output:<br/>Source content +<br/>Target timbre"]
        
        VT_Source --> VT_CS
        VT_Target --> VT_CS
        VT_CS -->|"Content-style codes"| VT_FM
        VT_FM -->|"Mel-spec"| VT_Vocoder
        VT_Vocoder --> VT_Out
    end
    
    subgraph VevoStyle["Vevo-Style: Accent/Emotion Conversion"]
        direction LR
        VS_Source["Source Audio"]
        VS_Target["Target Audio<br/>(style reference)"]
        VS_CS["Content-Style<br/>Tokenizer"]
        VS_FM["FM Transformer"]
        VS_Vocoder["Vocos"]
        VS_Out["Output:<br/>Source content +<br/>Target style"]
        
        VS_Source --> VS_CS
        VS_Target --> VS_CS
        VS_CS -->|"Content-style codes"| VS_FM
        VS_FM -->|"Mel-spec"| VS_Vocoder
        VS_Vocoder --> VS_Out
    end
    
    subgraph VevoVoice["Vevo-Voice: Style-Converted VC"]
        direction LR
        VV_Source["Source Audio"]
        VV_Target["Target Audio<br/>(voice reference)"]
        VV_C["Content<br/>Tokenizer"]
        VV_CS["Content-Style<br/>Tokenizer"]
        VV_AR["AR Transformer"]
        VV_FM["FM Transformer"]
        VV_Vocoder["Vocos"]
        VV_Out["Output:<br/>Source content +<br/>Target voice"]
        
        VV_Source --> VV_C
        VV_Source --> VV_CS
        VV_Target --> VV_CS
        VV_C -->|"Content codes"| VV_AR
        VV_CS -->|"Target style"| VV_AR
        VV_AR -->|"Predicted codes"| VV_FM
        VV_FM -->|"Mel-spec"| VV_Vocoder
        VV_Vocoder --> VV_Out
    end
    
    subgraph VevoTTS["Vevo-TTS: Controllable TTS"]
        direction LR
        VTT_Text["Input Text"]
        VTT_Ref["Reference Audio<br/>(timbre + style)"]
        VTT_G2P["G2P Conversion"]
        VTT_C["Content<br/>Tokenizer"]
        VTT_CS["Content-Style<br/>Tokenizer"]
        VTT_AR["AR Transformer"]
        VTT_FM["FM Transformer"]
        VTT_Vocoder["Vocos"]
        VTT_Out["Output:<br/>Text content +<br/>Reference voice"]
        
        VTT_Text --> VTT_G2P
        VTT_Ref --> VTT_C
        VTT_Ref --> VTT_CS
        VTT_G2P -->|"Phone IDs"| VTT_AR
        VTT_C -->|"Content codes"| VTT_AR
        VTT_CS -->|"Target style"| VTT_AR
        VTT_AR -->|"Predicted codes"| VTT_FM
        VTT_FM -->|"Mel-spec"| VTT_Vocoder
        VTT_Vocoder --> VTT_Out
    end
```

**Sources:** [models/vc/vevo/README.md:15-21](), [README.md:72-76]()

### Vevo-Timbre: Style-Preserved Voice Conversion

Vevo-Timbre converts the timbre of source audio to match a target speaker while preserving the original prosody and style (emotion, accent).

**Pipeline:**
1. Extract content-style codes from both source and target audio
2. Use FM Transformer to generate mel-spectrogram conditioned on source content-style codes and target timbre embedding
3. Synthesize waveform with Vocos

**Inference script:** [models/vc/vevo/infer_vevotimbre.py]()

**Use cases:**
- Voice cloning with prosody preservation
- Speaker adaptation
- Dubbing with emotion retention

**Sources:** [models/vc/vevo/README.md:17](), [README.md:73]()

### Vevo-Style: Zero-Shot Accent and Emotion Conversion

Vevo-Style performs style-level conversions such as accent conversion and emotion conversion in a zero-shot manner.

**Pipeline:**
1. Extract content-style codes from both source and target audio
2. Use FM Transformer to transfer style attributes while preserving linguistic content
3. Synthesize waveform with Vocos

**Inference script:** [models/vc/vevo/infer_vevostyle.py]()

**Use cases:**
- Accent conversion (e.g., American → British English)
- Emotion transfer (e.g., neutral → happy)
- Cross-lingual prosody transfer

**Sources:** [models/vc/vevo/README.md:18](), [README.md:83-84]()

### Vevo-Voice: Style-Converted Voice Conversion

Vevo-Voice performs full voice conversion, transferring both timbre and style from a target speaker to source content.

**Pipeline:**
1. Extract content codes from source audio
2. Extract content-style codes from target audio
3. Use AR Transformer to predict new content-style codes given source content and target style
4. Use FM Transformer to generate mel-spectrogram
5. Synthesize waveform with Vocos

**Inference script:** [models/vc/vevo/infer_vevovoice.py]()

**Use cases:**
- Complete voice transformation
- Any-to-any voice conversion
- Voice morphing with full attribute transfer

**Sources:** [models/vc/vevo/README.md:19](), [README.md:73]()

### Vevo-TTS: Controllable Text-to-Speech

Vevo-TTS generates speech from text with explicit control over both timbre and style, guided by a reference audio.

**Pipeline:**
1. Convert input text to phoneme sequence via G2P
2. Extract content and content-style codes from reference audio
3. Use AR Transformer to predict content-style tokens from phonemes and reference codes
4. Use FM Transformer to generate mel-spectrogram
5. Synthesize waveform with Vocos

**Inference script:** [models/vc/vevo/infer_vevotts.py]()

**Use cases:**
- Zero-shot TTS with voice cloning
- Expressive speech synthesis
- Multi-speaker TTS with style control

**Sources:** [models/vc/vevo/README.md:20](), [README.md:66-67]()

## Training Pipeline

### Data Preparation

#### Emilia Dataset Setup

1. Download Emilia dataset from HuggingFace:
   - Dataset: [Emilia-Dataset](https://huggingface.co/datasets/amphion/Emilia-Dataset)
   - Size: 101k hours across 6 languages

2. Configure data loading paths in [models/base/emilia_dataset.py:36-37]():
   ```python
   MNT_PATH = "[Please fill out your emilia data root path]"
   CACHE_PATH = "[Please fill out your emilia cache path]"
   ```

**Sources:** [models/vc/vevo/README.md:86-95](), [preprocessors/Emilia/README.md:1-42]()

### Training Sequence Diagram

```mermaid
graph TB
    subgraph Stage1["Stage 1: Tokenizer Training"]
        S1_Data["Emilia Dataset<br/>101k hours"]
        S1_CT["Train Content<br/>Tokenizer<br/>fvq32.sh"]
        S1_CST["Train Content-Style<br/>Tokenizer<br/>fvq8192.sh"]
        S1_Out["Tokenizer<br/>Checkpoints"]
        
        S1_Data --> S1_CT
        S1_Data --> S1_CST
        S1_CT --> S1_Out
        S1_CST --> S1_Out
    end
    
    subgraph Stage2["Stage 2: AR Transformer Training"]
        S2_Config["Configure tokenizer<br/>paths in ar_*.json"]
        S2_Train["Train AR Transformer<br/>ar_conversion.sh or<br/>ar_synthesis.sh"]
        S2_Out["AR Model<br/>Checkpoint<br/>780M params"]
        
        S1_Out --> S2_Config
        S2_Config --> S2_Train
        S2_Train --> S2_Out
    end
    
    subgraph Stage3["Stage 3: FM Transformer Training"]
        S3_Config["Configure tokenizer<br/>path in fm_*.json"]
        S3_Train["Train FM Transformer<br/>fm_contentstyle.sh"]
        S3_Out["FM Model<br/>Checkpoint<br/>350M params"]
        
        S1_Out --> S3_Config
        S3_Config --> S3_Train
        S3_Train --> S3_Out
    end
    
    subgraph Stage4["Stage 4: Vocoder Training"]
        S4_Config["Configure dataset"]
        S4_Train["Train Vocos<br/>emilia_singnet.sh"]
        S4_Out["Vocoder<br/>Checkpoint<br/>250M params"]
        
        S4_Config --> S4_Train
        S4_Train --> S4_Out
    end
    
    S1_Out -.->|"Used by"| Stage4
    
    style Stage1 fill:#f9f9f9
    style Stage2 fill:#f9f9f9
    style Stage3 fill:#f9f9f9
    style Stage4 fill:#f9f9f9
```

**Sources:** [models/vc/vevo/README.md:82-208]()

### Stage 1: Tokenizer Training

Train both content and content-style tokenizers on Emilia:

**Content Tokenizer (Vocab=32):**
```bash
sh egs/codec/vevo/fvq32.sh
```

Configuration: [egs/codec/vevo/fvq32.json]()
- Adjust `codebook_size` parameter for different vocabulary sizes
- Default: 32 tokens for high-level content

**Content-Style Tokenizer (Vocab=8192):**
```bash
sh egs/codec/vevo/fvq8192.sh
```

Configuration: [egs/codec/vevo/fvq8192.json]()
- Adjust `codebook_size` parameter for different vocabulary sizes
- Default: 8192 tokens for fine-grained content and style

**Sources:** [models/vc/vevo/README.md:107-133]()

### Stage 2: Auto-regressive Transformer Training

Configure tokenizer paths in [egs/vc/AutoregressiveTransformer/ar_conversion.json:143-163]():

```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "pretrained_path": "[path]/content_tokenizer/model.safetensors"
        },
        "output_repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            "pretrained_path": "[path]/content_style_tokenizer/model.safetensors"
        }
    }
}
```

**Train for Voice Conversion:**
```bash
sh egs/vc/AutoregressiveTransformer/ar_conversion.sh
```

**Train for TTS:**
```bash
sh egs/vc/AutoregressiveTransformer/ar_synthesis.sh
```

**Sources:** [models/vc/vevo/README.md:135-177]()

### Stage 3: Flow-matching Transformer Training

Configure tokenizer path in [egs/vc/FlowMatchingTransformer/fm_contentstyle.json:185-197]():

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            "pretrained_path": "[path]/content_style_tokenizer/model.safetensors"
        }
    }
}
```

**Train:**
```bash
sh egs/vc/FlowMatchingTransformer/fm_contentstyle.sh
```

**Sources:** [models/vc/vevo/README.md:179-204]()

### Stage 4: Vocoder Training

The Vevo family uses a unified Vocos-based vocoder trained on both speech and singing voice data. See [Vevo1.5 Vocoder Training](#5.1) for details.

Training script: [egs/vocoder/vocos/emilia_singnet.sh]()

**Sources:** [models/vc/vevo/README.md:207](), [models/svc/vevosing/README.md:240-256]()

## Inference

### Environment Setup

**Prerequisites:**

1. Install `espeak-ng` for phonemization:
   ```bash
   # Debian-based (Ubuntu, Mint, etc.)
   sudo apt-get install espeak-ng
   
   # RedHat-based (CentOS, Fedora, etc.)
   sudo yum install espeak-ng
   ```

2. Create conda environment:
   ```bash
   conda create -n vevo python=3.10
   conda activate vevo
   pip install -r models/vc/vevo/requirements.txt
   ```

**Sources:** [models/vc/vevo/README.md:24-63]()

### Inference Scripts

All inference scripts automatically download pretrained models from HuggingFace and save outputs to `models/vc/vevo/wav/output*.wav`.

**Vevo-Timbre (Style-Preserved VC):**
```bash
python -m models.vc.vevo.infer_vevotimbre
```

**Vevo-Style (Accent/Emotion Conversion):**
```bash
python -m models.vc.vevo.infer_vevostyle
```

**Vevo-Voice (Style-Converted VC):**
```bash
python -m models.vc.vevo.infer_vevovoice
```

**Vevo-TTS (Controllable TTS):**
```bash
python -m models.vc.vevo.infer_vevotts
```

To customize output paths, modify the respective scripts in [models/vc/vevo/infer_vevo*.py]().

**Sources:** [models/vc/vevo/README.md:65-81]()

### Inference Data Flow

```mermaid
graph LR
    subgraph Input["Input Stage"]
        InAudio["Input Audio<br/>or Text"]
        RefAudio["Reference Audio"]
    end
    
    subgraph Preprocessing["Preprocessing"]
        G2P["G2P Conversion<br/>phonemizer"]
        W2VBERT["W2V-BERT<br/>Feature Extraction"]
        Normalize["Mean/Std<br/>Normalization"]
    end
    
    subgraph TokenizerInfer["Tokenizer Inference"]
        ContentTokInfer["Content Tokenizer<br/>RepCodec.encode()"]
        ContentStyleTokInfer["Content-Style Tokenizer<br/>RepCodec.encode()"]
    end
    
    subgraph TransformerInfer["Transformer Inference"]
        ARInfer["AR Transformer<br/>T2SLlama.sample_hf()<br/>Top-k/Top-p sampling"]
        FMInfer["FM Transformer<br/>DiffLlama.forward()<br/>Flow matching"]
    end
    
    subgraph VocoderInfer["Vocoder Synthesis"]
        VocosInfer["Vocos<br/>decode()"]
        OutputAudio["Generated Audio<br/>24kHz WAV"]
    end
    
    InAudio -->|"For TTS"| G2P
    InAudio -->|"For VC"| W2VBERT
    RefAudio --> W2VBERT
    
    G2P -->|"Phone IDs"| ARInfer
    W2VBERT --> Normalize
    Normalize --> ContentTokInfer
    Normalize --> ContentStyleTokInfer
    
    ContentTokInfer -->|"Content codes"| ARInfer
    ContentStyleTokInfer -->|"Target codes"| ARInfer
    ContentStyleTokInfer -->|"Condition"| FMInfer
    
    ARInfer -->|"Predicted codes"| FMInfer
    FMInfer -->|"Mel-spectrogram"| VocosInfer
    VocosInfer --> OutputAudio
```

**Sources:** [models/vc/vevo/README.md:65-81]()

## Pre-trained Models

### Available Checkpoints

All pre-trained models are hosted on HuggingFace: [amphion/Vevo](https://huggingface.co/amphion/Vevo)

| Component | Parameters | Training Data | HuggingFace Path |
|-----------|-----------|---------------|------------------|
| Content Tokenizer | - | Emilia 101k | `amphion/Vevo/tokenizer/content_fvq32` |
| Content-Style Tokenizer | - | Emilia 101k | `amphion/Vevo/tokenizer/contentstyle_fvq8192` |
| AR Transformer (Conversion) | 780M | Emilia 101k | `amphion/Vevo/contentstyle_modeling/ar_conversion` |
| AR Transformer (Synthesis) | 780M | Emilia 101k | `amphion/Vevo/contentstyle_modeling/ar_synthesis` |
| FM Transformer | 350M | Emilia 101k | `amphion/Vevo/acoustic_modeling/fm_contentstyle` |
| Vocos Vocoder | 250M | Emilia 101k | `amphion/Vevo/acoustic_modeling/Vocoder` |

**Model Download:**
The inference scripts automatically download models from HuggingFace on first run. For manual download, use:

```python
from huggingface_hub import snapshot_download
snapshot_download(repo_id="amphion/Vevo", local_dir="./pretrained_models")
```

**Sources:** [models/vc/vevo/README.md:3-6](), [models/vc/vevo/README.md:22]()

### Model Architecture Summary

```mermaid
graph TB
    subgraph TokenizerModels["Tokenizer Models"]
        CT_Model["Content Tokenizer<br/>RepCodec<br/>Vocab: 32<br/>Hidden: 1024<br/>Vocos: 384-dim, 12 layers"]
        
        CST_Model["Content-Style Tokenizer<br/>RepCodec<br/>Vocab: 8192<br/>Hidden: 1024<br/>Vocos: 384-dim, 12 layers"]
    end
    
    subgraph TransformerModels["Transformer Models"]
        AR_Model["AR Transformer<br/>T2SLlama<br/>Params: 780M<br/>Input: Phone + Content<br/>Output: Content-Style"]
        
        FM_Model["FM Transformer<br/>DiffLlama<br/>Params: 350M<br/>Input: Content-Style<br/>Output: Mel-spec"]
    end
    
    subgraph VocoderModel["Vocoder Model"]
        Vocos_Model["Vocos Vocoder<br/>Params: 250M<br/>Input: Mel-spec<br/>Output: Waveform 24kHz"]
    end
    
    CT_Model -.->|"Encodes to"| AR_Model
    CST_Model -.->|"Encodes to"| AR_Model
    AR_Model -->|"Predicts"| FM_Model
    CST_Model -.->|"Conditions"| FM_Model
    FM_Model -->|"Generates"| Vocos_Model
```

**Sources:** [models/vc/vevo/README.md:108-208](), [models/svc/vevosing/README.md:17-26]()

## Citations

When using Vevo models, cite the following papers:

**Vevo Paper:**
```bibtex
@inproceedings{vevo,
  author       = {Xueyao Zhang and Xiaohui Zhang and Kainan Peng and Zhenyu Tang and Vimal Manohar and Yingru Liu and Jeff Hwang and Dangna Li and Yuhao Wang and Julian Chan and Yuan Huang and Zhizheng Wu and Mingbo Ma},
  title        = {Vevo: Controllable Zero-Shot Voice Imitation with Self-Supervised Disentanglement},
  booktitle    = {{ICLR}},
  publisher    = {OpenReview.net},
  year         = {2025}
}
```

**Amphion Toolkit:**
```bibtex
@article{amphion2,
  title        = {Overview of the Amphion Toolkit (v0.2)},
  author       = {Jiaqi Li and Xueyao Zhang and Yuancheng Wang and Haorui He and Chaoren Wang and Li Wang and Huan Liao and Junyi Ao and Zeyu Xie and Yiqiao Huang and Junan Zhang and Zhizheng Wu},
  year         = {2025},
  journal      = {arXiv preprint arXiv:2501.15442},
}
```

**Sources:** [models/vc/vevo/README.md:209-238]()

---

# Page: Other VC Models

# Other VC Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/codec/dualcodec/README.md](models/codec/dualcodec/README.md)
- [models/codec/dualcodec/dualcodec/model_codec/dac_layers.py](models/codec/dualcodec/dualcodec/model_codec/dac_layers.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_model.py](models/codec/dualcodec/dualcodec/model_codec/dac_model.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py](models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py)
- [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py](models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py)
- [models/codec/dualcodec/pyproject.toml](models/codec/dualcodec/pyproject.toml)
- [models/codec/dualcodec/setup.py](models/codec/dualcodec/setup.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



This page documents voice conversion models in Amphion that are not part of the Vevo family. These models take alternative approaches to voice conversion, including attribute factorization (FACodec) and noise-robust conversion (Noro). For the Vevo family of models (Vevo-Timbre, Vevo-Voice, Vevo-Style), see [Vevo Family](#4.1).

## Overview

Amphion supports two additional voice conversion approaches beyond the Vevo family:

| Model | Approach | Key Innovation | Zero-Shot Capability |
|-------|----------|----------------|---------------------|
| **FACodec** | Attribute Factorization | Decomposes speech into separate subspaces for content, prosody, and timbre | Yes |
| **Noro** | Noise-Robust VC | Dual-branch encoding with noise-agnostic contrastive learning | Yes |

Both models are designed for zero-shot voice conversion, meaning they can convert voices without requiring training on the target speaker's data.

Sources: [README.md:69-76]()

## FACodec: Attribute Factorization Codec

### Architecture and Design Philosophy

FACodec (Factorized Attribute Codec) is part of the NaturalSpeech3 system and provides voice conversion capabilities through explicit attribute decomposition. The core innovation is the factorization of speech into independent subspaces representing different speech attributes.

```mermaid
graph TB
    Input["Input Speech Waveform"]
    
    subgraph FACodec["FACodec Architecture"]
        Encoder["Speech Encoder"]
        
        subgraph Factorization["Attribute Factorization"]
            ContentSpace["Content Subspace<br/>(linguistic information)"]
            ProsodySpace["Prosody Subspace<br/>(rhythm, pitch contour)"]
            TimbreSpace["Timbre Subspace<br/>(speaker characteristics)"]
        end
        
        Quantize["Vector Quantization"]
        Decoder["Speech Decoder"]
    end
    
    subgraph VCProcess["Voice Conversion Process"]
        SourceTimbre["Source Speech<br/>→ Extract Timbre"]
        TargetTimbre["Target Speaker<br/>→ Extract Timbre"]
        Replace["Replace Timbre Subspace"]
        Reconstruct["Reconstruct Speech"]
    end
    
    Input --> Encoder
    Encoder --> ContentSpace
    Encoder --> ProsodySpace
    Encoder --> TimbreSpace
    
    ContentSpace --> Quantize
    ProsodySpace --> Quantize
    TimbreSpace --> Quantize
    
    Quantize --> Decoder
    Decoder --> Output["Converted Speech"]
    
    SourceTimbre -.->|"Extract"| TimbreSpace
    TargetTimbre -.->|"Replace"| Replace
    Replace --> Reconstruct
```

**Diagram: FACodec Attribute Factorization Architecture**

Sources: [README.md:74-75](), [README.md:79]()

### Subspace Decomposition

FACodec decomposes speech representations into three disentangled subspaces:

1. **Content Subspace**: Captures linguistic and phonetic information while being invariant to speaker identity and prosody
2. **Prosody Subspace**: Encodes suprasegmental features including pitch contour, rhythm, and duration patterns
3. **Timbre Subspace**: Represents speaker-specific characteristics such as voice color, vocal tract configuration, and other speaker identity cues

This explicit factorization enables fine-grained control over individual speech attributes during voice conversion.

### Zero-Shot Voice Conversion

FACodec achieves zero-shot voice conversion through the following process:

```mermaid
graph LR
    SourceAudio["Source Audio<br/>(Content + Prosody + Source Timbre)"]
    RefAudio["Reference Audio<br/>(Target Speaker)"]
    
    subgraph Extraction["Attribute Extraction"]
        ExtractSource["Extract from Source:<br/>Content + Prosody"]
        ExtractRef["Extract from Reference:<br/>Target Timbre"]
    end
    
    subgraph Reconstruction["Reconstruction"]
        Combine["Combine:<br/>Source Content + Source Prosody<br/>+ Target Timbre"]
        Decode["Decode to Waveform"]
    end
    
    SourceAudio --> ExtractSource
    RefAudio --> ExtractRef
    
    ExtractSource --> Combine
    ExtractRef --> Combine
    
    Combine --> Decode
    Decode --> Output["Converted Speech<br/>(Target Speaker's Voice)"]
```

**Diagram: FACodec Zero-Shot Voice Conversion Process**

The factorized representation allows swapping the timbre subspace from a reference speaker while preserving the content and prosody from the source speech.

Sources: [README.md:74-75]()

### Integration and Usage

FACodec is available through the NaturalSpeech3 integration in Amphion. The pretrained model and checkpoints are hosted on HuggingFace:

- **Model Location**: `models/codec/ns3_codec/`
- **HuggingFace Hub**: `amphion/naturalspeech3_facodec`
- **Documentation**: Detailed usage instructions are available in the codec-specific README

Sources: [README.md:50](), [README.md:79]()

## Noro: Noise-Robust Voice Conversion

### Architecture Overview

Noro is designed specifically to handle voice conversion with noisy reference speeches, addressing a common real-world challenge where clean reference audio is unavailable. The system introduces two key innovations: dual-branch reference encoding and noise-agnostic contrastive learning.

```mermaid
graph TB
    SourceAudio["Source Audio<br/>(Clean)"]
    RefAudio["Reference Audio<br/>(Potentially Noisy)"]
    
    subgraph NoroSystem["Noro Architecture"]
        subgraph SourcePath["Source Speech Path"]
            SourceEnc["Source Content Encoder"]
            SourceFeats["Content Features"]
        end
        
        subgraph DualBranch["Dual-Branch Reference Encoding"]
            CleanBranch["Clean Branch<br/>(Denoise + Encode)"]
            NoisyBranch["Noisy Branch<br/>(Direct Encode)"]
            Fusion["Feature Fusion"]
        end
        
        subgraph Contrastive["Noise-Agnostic<br/>Contrastive Speaker Loss"]
            Positive["Positive Pairs:<br/>Same Speaker<br/>(Clean + Noisy)"]
            Negative["Negative Pairs:<br/>Different Speakers"]
            Loss["Contrastive Loss"]
        end
        
        Decoder["VC Decoder"]
    end
    
    SourceAudio --> SourceEnc
    SourceEnc --> SourceFeats
    
    RefAudio --> CleanBranch
    RefAudio --> NoisyBranch
    
    CleanBranch --> Fusion
    NoisyBranch --> Fusion
    
    Fusion --> SpeakerEmbed["Speaker Embedding<br/>(Noise-Robust)"]
    
    SourceFeats --> Decoder
    SpeakerEmbed --> Decoder
    
    SpeakerEmbed -.-> Positive
    SpeakerEmbed -.-> Negative
    Positive --> Loss
    Negative --> Loss
    
    Decoder --> Output["Converted Speech"]
```

**Diagram: Noro Noise-Robust Voice Conversion Architecture**

Sources: [README.md:75-76]()

### Dual-Branch Reference Encoding

The dual-branch reference encoding module processes the reference audio through two parallel pathways:

1. **Clean Branch**: Applies denoising preprocessing before extracting speaker embeddings
2. **Noisy Branch**: Directly encodes the raw reference audio without preprocessing

This dual-path design allows the model to:
- Learn robust speaker representations that work with both clean and noisy references
- Leverage complementary information from both branches
- Adapt to varying noise conditions during inference

The feature fusion layer combines outputs from both branches to create a unified, noise-robust speaker embedding.

### Noise-Agnostic Contrastive Speaker Loss

Noro introduces a specialized contrastive learning objective that enforces noise-invariant speaker representations:

**Positive Pairs**: Multiple recordings of the same speaker (both clean and noisy versions) are pulled together in the embedding space.

**Negative Pairs**: Recordings from different speakers are pushed apart, regardless of their noise characteristics.

This loss function ensures that the speaker embedding remains consistent across different noise conditions, enabling reliable zero-shot voice conversion even when the reference speech contains background noise, reverberation, or other acoustic distortions.

Sources: [README.md:75-76]()

### Zero-Shot Capability

Noro achieves zero-shot voice conversion by:

1. Extracting content features from clean source speech
2. Extracting noise-robust speaker embeddings from potentially noisy reference speech using dual-branch encoding
3. Combining content and speaker information in the decoder
4. Generating converted speech that matches the target speaker's voice characteristics

The noise-robust design makes Noro particularly suitable for real-world applications where high-quality reference audio is not always available.

### Training and Inference

Training details and inference scripts are provided in the Noro-specific documentation:

- **Recipe Location**: `egs/vc/Noro/`
- **Documentation**: `egs/vc/Noro/README.md`

Sources: [README.md:75-76]()

## Comparison: FACodec vs. Noro

The table below compares the two approaches:

| Aspect | FACodec | Noro |
|--------|---------|------|
| **Primary Innovation** | Explicit attribute factorization into separate subspaces | Noise-robust reference encoding with dual-branch architecture |
| **Architecture** | Encoder → Factorized Subspaces → Quantization → Decoder | Dual-branch reference encoder + contrastive learning |
| **Representation** | Separate codebooks for content, prosody, timbre | Unified noise-robust speaker embeddings |
| **Key Strength** | Fine-grained control over individual attributes | Robustness to noisy reference audio |
| **Use Case** | High-quality VC with attribute manipulation | VC in challenging acoustic conditions |
| **Integration** | Part of NaturalSpeech3 codec | Standalone VC system |
| **Controllability** | High (independent control of content, prosody, timbre) | Medium (primarily timbre control) |

### Architectural Comparison

```mermaid
graph TB
    subgraph FACodec_Flow["FACodec Approach"]
        FA_Input["Speech Input"]
        FA_Enc["Single Encoder"]
        FA_Factor["Factorization Layer<br/>(3 separate subspaces)"]
        FA_Quant["Vector Quantization<br/>(per subspace)"]
        FA_Dec["Decoder"]
        FA_Output["Output"]
        
        FA_Input --> FA_Enc
        FA_Enc --> FA_Factor
        FA_Factor --> FA_Quant
        FA_Quant --> FA_Dec
        FA_Dec --> FA_Output
    end
    
    subgraph Noro_Flow["Noro Approach"]
        Noro_Source["Source Input"]
        Noro_Ref["Reference Input<br/>(possibly noisy)"]
        Noro_ContentEnc["Content Encoder"]
        Noro_DualBranch["Dual-Branch<br/>Speaker Encoder"]
        Noro_Fusion["Fusion + Contrastive Loss"]
        Noro_Dec["Decoder"]
        Noro_Output["Output"]
        
        Noro_Source --> Noro_ContentEnc
        Noro_Ref --> Noro_DualBranch
        Noro_ContentEnc --> Noro_Dec
        Noro_DualBranch --> Noro_Fusion
        Noro_Fusion --> Noro_Dec
        Noro_Dec --> Noro_Output
    end
```

**Diagram: Comparison of FACodec and Noro Architectural Flows**

Sources: [README.md:74-76]()

## Integration with Amphion Ecosystem

Both FACodec and Noro integrate with Amphion's broader voice conversion infrastructure:

### Common Dependencies

Both models leverage Amphion's shared components:

- **Feature Extraction**: Use acoustic feature extractors for mel-spectrograms, F0, energy (see [Feature Extraction](#2.2))
- **Vocoders**: Can utilize any of Amphion's vocoders (BigVGAN, HiFi-GAN, Vocos) for final waveform synthesis (see [Vocoders](#6.2))
- **Evaluation**: Use Amphion's comprehensive evaluation metrics for speaker similarity, acoustic quality, and intelligibility (see [Evaluation and Metrics](#9))

### Model Selection Guidelines

**Choose FACodec when:**
- Fine-grained control over speech attributes is required
- High-quality reference audio is available
- The application requires independent manipulation of content, prosody, or timbre
- Integration with the NaturalSpeech3 ecosystem is beneficial

**Choose Noro when:**
- Reference audio may contain noise or acoustic artifacts
- Robustness to real-world recording conditions is critical
- The primary goal is speaker identity conversion rather than attribute manipulation
- Deployment in challenging acoustic environments is anticipated

Sources: [README.md:69-114]()

## Training and Deployment

### FACodec Training

FACodec training follows the NaturalSpeech3 training pipeline. Pretrained models are available on HuggingFace, and the training recipe is documented in the codec-specific README at `models/codec/ns3_codec/README.md`.

### Noro Training

Noro training recipes are provided in `egs/vc/Noro/`. The training process includes:

1. Preparation of paired clean and noisy reference data
2. Training the dual-branch reference encoder
3. Optimizing the noise-agnostic contrastive speaker loss
4. Fine-tuning the complete VC system

Detailed instructions are available in the Noro-specific documentation.

Sources: [README.md:50](), [README.md:75-76]()

## Summary

FACodec and Noro represent complementary approaches to voice conversion in Amphion:

- **FACodec** excels at explicit attribute control through subspace factorization, enabling fine-grained manipulation of speech characteristics
- **Noro** specializes in noise-robust conversion, making it suitable for real-world applications with imperfect reference audio

Together with the Vevo family (see [Vevo Family](#4.1)), these models provide a comprehensive suite of voice conversion capabilities covering diverse use cases from high-fidelity studio conversions to robust in-the-wild applications.

Sources: [README.md:69-76]()

---

# Page: Singing Voice Conversion (SVC)

# Singing Voice Conversion (SVC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

Singing Voice Conversion (SVC) is a specialized audio generation task that transforms the singing voice of a source singer into the voice of a target singer while preserving the original musical content (melody, lyrics, rhythm). Unlike speech-based Voice Conversion (see [Voice Conversion](#4)), SVC must handle the unique characteristics of singing, including extended pitch ranges, vibrato, sustained notes, and musical expressiveness.

Amphion's SVC framework provides multiple model architectures and content feature extractors, enabling state-of-the-art performance across various singing voice conversion scenarios. The toolkit supports both traditional diffusion-based models and accelerated consistency models, as well as a unified speech-singing model (Vevo1.5, see [Vevo1.5 Unified Speech and Singing](#5.1)).

Sources: [README.md:85-88](), [egs/svc/README.md:1-16]()

---

## SVC Architecture Overview

The core pipeline of SVC in Amphion follows a disentanglement-and-synthesis paradigm: first extracting speaker-agnostic representations (content and prosody) from source audio, then injecting target speaker information through an acoustic decoder, and finally synthesizing high-quality waveforms via a vocoder.

### High-Level SVC Pipeline

```mermaid
graph LR
    SourceAudio["Source Audio<br/>(Singer A)"]
    ContentExt["Content Feature<br/>Extraction"]
    ProsodyExt["Prosody Feature<br/>Extraction"]
    SpeakerEmb["Target Speaker<br/>Embedding"]
    AcousticModel["Acoustic Decoder<br/>(DiffWaveNetSVC,<br/>DiffComoSVC, etc.)"]
    Vocoder["Vocoder<br/>(BigVGAN, etc.)"]
    TargetAudio["Target Audio<br/>(Singer B)"]
    
    SourceAudio --> ContentExt
    SourceAudio --> ProsodyExt
    
    ContentExt --> AcousticModel
    ProsodyExt --> AcousticModel
    SpeakerEmb --> AcousticModel
    
    AcousticModel --> Vocoder
    Vocoder --> TargetAudio
```

**Figure 1: High-Level SVC Pipeline**

Sources: [egs/svc/README.md:9-15]()

### Component Breakdown

| Component | Description | Supported Implementations |
|-----------|-------------|---------------------------|
| **Content Extractor** | Extracts speaker-agnostic phonetic/linguistic content | WeNet, Whisper, ContentVec |
| **Prosody Extractor** | Extracts pitch (F0) and energy features | Dio, Harvest, RMVPE algorithms |
| **Speaker Embedding** | Encodes target speaker identity | Speaker Look-Up Table, Reference Encoder (developing) |
| **Acoustic Decoder** | Generates mel-spectrograms from features | DiffWaveNetSVC, DiffComoSVC, TransformerSVC, VitsSVC |
| **Vocoder** | Synthesizes waveforms from spectrograms | BigVGAN, HiFi-GAN, NSF-HiFiGAN |

Sources: [egs/svc/README.md:17-34]()

---

## Content Feature Extraction

Amphion's SVC framework leverages multiple pretrained acoustic models to extract content features. The diversity of these features has been systematically investigated in the MultipleContentsSVC paper, showing that combining features from different models improves conversion quality.

### Supported Content Extractors

#### WeNet Features
- **Source**: ASR-based model trained on multilingual speech
- **Usage**: Extracts phonetic content representations
- **Configuration**: Located in `processors/content_extractor.py`

#### Whisper Features  
- **Source**: OpenAI's multilingual ASR model
- **Model**: `whisper-large-v2` by default
- **Usage**: Robust content extraction with strong multilingual support
- **Extraction**: Implemented in [processors/audio_features_extractor.py]()

#### ContentVec Features
- **Source**: Self-supervised learning model for speech content
- **Usage**: Speaker-agnostic content representations
- **Characteristics**: Particularly effective for disentangling speaker identity from content

### Content Feature Extraction Pipeline

```mermaid
graph TB
    Audio["Source Audio<br/>(.wav, .mp3, .flac)"]
    
    subgraph PretrainedModels["Pretrained Content Models"]
        WeNet["WeNet<br/>ASR-based"]
        Whisper["Whisper<br/>whisper-large-v2"]
        ContentVec["ContentVec<br/>SSL-based"]
    end
    
    subgraph FeatureStorage["Feature Storage"]
        WeNetFeat["wenet/<br/>features.npy"]
        WhisperFeat["whisper/<br/>features.npy"]
        ContentVecFeat["contentvec/<br/>features.npy"]
    end
    
    Audio --> WeNet
    Audio --> Whisper
    Audio --> ContentVec
    
    WeNet --> WeNetFeat
    Whisper --> WhisperFeat
    ContentVec --> ContentVecFeat
    
    WeNetFeat --> CombinedFeatures["Combined Content<br/>Features"]
    WhisperFeat --> CombinedFeatures
    ContentVecFeat --> CombinedFeatures
    
    CombinedFeatures --> AcousticModel["Acoustic Model<br/>Input"]
```

**Figure 2: Content Feature Extraction Architecture**

### Prosody Feature Extraction

In addition to content features, SVC requires prosody features to preserve the musical characteristics of singing:

- **F0 (Fundamental Frequency)**: Extracted using Dio, Harvest, or RMVPE algorithms
- **Energy**: Root Mean Square (RMS) energy computed frame-by-frame
- **Duration**: Phoneme-level timing alignment (optional)

These features are extracted via [processors/acoustic_extractor.py]() and stored in structured directories under `processed_dir/<dataset>/`.

Sources: [README.md:87-88](), [egs/svc/MultipleContentsSVC/README.md:17](), [egs/svc/README.md:19-21]()

---

## Supported Acoustic Models

Amphion implements multiple acoustic decoder architectures for SVC, each with distinct characteristics and trade-offs.

### Model Architecture Comparison

| Model | Architecture Type | Key Features | Inference Speed | Quality |
|-------|------------------|--------------|-----------------|---------|
| **DiffWaveNetSVC** | Diffusion | Bidirectional dilated CNN, DDPM/DDIM/PNDM samplers | 40-1000 steps | High |
| **DiffComoSVC** | Consistency Distillation | Conformer + distilled diffusion | 1 step | High (fast) |
| **TransformerSVC** | Transformer | Non-autoregressive, encoder-only | Fast | Good |
| **VitsSVC** | VAE + Flow + GAN | End-to-end, similar to so-vits-svc | Very fast | High |

Sources: [egs/svc/README.md:25-33]()

### Architecture Details

#### DiffWaveNetSVC (MultipleContentsSVC)

The `DiffWaveNetSVC` model uses a diffusion-based approach with a **Bidirectional Non-Causal Dilated CNN** as the denoising network. The architecture is inspired by WaveNet, DiffWave, and DiffSVC.

**Key Components**:
- **Condition Encoder**: Combines content features, F0, energy, and speaker embeddings via [modules/encoder/condition_encoder.py:ConditionEncoder]()
- **Diffusion Wrapper**: Implements the denoising network at [models/svc/diffusion/diffusion_wrapper.py:DiffusionWrapper]()
- **Noise Schedulers**: Supports DDPM, DDIM, and PNDM via `diffusers` library

```mermaid
graph TB
    subgraph Input["Input Features"]
        ContentFeat["Content Features<br/>(Whisper, ContentVec, etc.)"]
        F0["F0 / Pitch"]
        Energy["Energy"]
        SpkEmb["Speaker Embedding"]
    end
    
    subgraph ConditionEncoder["Condition Encoder"]
        Concat["Feature Concatenation"]
        CondNet["Conditioning Network"]
    end
    
    subgraph DiffusionProcess["Diffusion Process"]
        Noise["Gaussian Noise<br/>ε ~ N(0, I)"]
        TimeStep["Timestep t"]
        DenoisingNet["Bidirectional Dilated CNN<br/>DiffWaveNetSVC"]
        Scheduler["Noise Scheduler<br/>(DDPM/DDIM/PNDM)"]
    end
    
    Output["Mel-Spectrogram<br/>Prediction"]
    
    ContentFeat --> Concat
    F0 --> Concat
    Energy --> Concat
    SpkEmb --> Concat
    
    Concat --> CondNet
    
    CondNet --> DenoisingNet
    Noise --> DenoisingNet
    TimeStep --> DenoisingNet
    
    DenoisingNet --> Scheduler
    Scheduler --> DenoisingNet
    Scheduler --> Output
```

**Figure 3: DiffWaveNetSVC Architecture**

**Inference Configuration**:
- Configurable inference steps: 40 (PNDM), 100 (DDIM), or 1000 (DDPM)
- Set via `diffusion_inference_steps` in [bins/svc/inference.py:206-210]()
- Scheduler selection in configuration: [models/svc/diffusion/diffusion_inference.py:25-39]()

Sources: [egs/svc/MultipleContentsSVC/README.md:17-19](), [models/svc/diffusion/diffusion_inference.py:1-64](), [egs/svc/README.md:27-28]()

#### DiffComoSVC (Consistency Model)

`DiffComoSVC` accelerates diffusion-based SVC through **consistency distillation**, enabling high-quality single-step inference.

**Architecture**:
- **Conformer Encoder**: Generates coarse mel-spectrogram from content features
- **Diffusion Decoder**: Bidirectional dilated CNN refines coarse output
- **Consistency Distillation**: Student model learns to match teacher's multi-step output in one step

**Training Stages**:
1. **Teacher Model Training**: Train full diffusion model with 40 inference steps
   - Configuration: `comosvc.distill = false` in [egs/svc/DiffComoSVC/README.md:84-103]()
   - Uses Karras diffusion scheduling with σ_min=0.002, σ_max=80, ρ=7
2. **Consistency Distillation**: Distill teacher into student model
   - Configuration: `comosvc.distill = true`, specify `teacher_model_path`
   - Student updated via exponential moving average (EMA)
   - Conformer and condition encoder frozen during distillation

```mermaid
graph TB
    subgraph TeacherModel["Teacher Model (Multi-Step)"]
        TeacherConformer["Conformer Encoder<br/>6 layers, 2 heads"]
        TeacherDiffusion["Diffusion Decoder<br/>Bidirectional CNN<br/>40 steps"]
    end
    
    subgraph StudentModel["Student Model (One-Step)"]
        StudentConformer["Conformer Encoder<br/>(Frozen from Teacher)"]
        StudentDiffusion["Diffusion Decoder<br/>(EMA Updated)"]
    end
    
    Input["Content + Prosody<br/>Features"]
    CoarseMel["Coarse Mel-Spec"]
    
    Input --> TeacherConformer
    Input --> StudentConformer
    
    TeacherConformer --> CoarseMel
    StudentConformer --> CoarseMel
    
    CoarseMel --> TeacherDiffusion
    CoarseMel --> StudentDiffusion
    
    TeacherDiffusion --> TeacherOutput["Multi-Step Output<br/>(40 steps)"]
    StudentDiffusion --> StudentOutput["Single-Step Output<br/>(1 step)"]
    
    TeacherOutput -.->|"Consistency Loss"| StudentDiffusion
```

**Figure 4: DiffComoSVC Consistency Distillation**

Sources: [egs/svc/DiffComoSVC/README.md:1-11](), [egs/svc/DiffComoSVC/README.md:80-192]()

#### TransformerSVC

A non-autoregressive, encoder-only Transformer architecture for SVC.

**Characteristics**:
- Faster inference than diffusion models
- Direct mel-spectrogram prediction without iterative refinement
- Encoder-only design for parallel processing

Sources: [egs/svc/README.md:30]()

#### VitsSVC

End-to-end SVC model based on the VITS architecture, adapted from so-vits-svc.

**Architecture Components**:
- **VAE (Variational Autoencoder)**: Encodes mel-spectrograms to latent space
- **Flow**: Normalizing flow for flexible distribution modeling
- **GAN**: Adversarial training for high-fidelity waveform generation
- **Content Encoder**: Replaces VITS text encoder with ContentVec/Whisper features

**Advantages**:
- End-to-end training without separate vocoder
- Direct waveform generation
- Very fast inference (single forward pass)

Sources: [egs/svc/VitsSVC/README.md:1-3](), [egs/svc/README.md:32-33]()

---

## Vevo1.5: Unified Speech and Singing

Vevo1.5 extends the Vevo framework (see [Vevo Family](#4.1)) to support unified modeling of both speech and singing voice. This enables a single model to perform multiple tasks including SVC, VC, TTS, AC, SVS, and voice editing.

### Architecture Components

Vevo1.5 consists of five trainable components:

| Component | Description | Vocabulary Size | Frame Rate | Parameters |
|-----------|-------------|----------------|------------|------------|
| **Prosody Tokenizer** | Coarse-grained prosody/melody contour | 512 | 6.25 Hz | ~56.25 bps |
| **Content-Style Tokenizer** | Fine-grained content-style tokens | 16384 | 12.5 Hz | ~175 bps |
| **AR Transformer** | Predicts content-style from text/prosody | - | - | 780M |
| **FM Transformer** | Generates mel-spec from tokens | - | - | 350M |
| **Vocoder** | Mel-spec to waveform (Vocos-based) | - | - | 250M |

### Two Inference Modes

#### FM-Only Mode (Timbre Control)
Used for standard SVC/VC tasks where only timbre needs to be changed:
- Input: Source audio
- Extract: Content-style tokens + prosody tokens from source
- Condition: Target speaker embedding
- Generate: Mel-spectrogram via FM Transformer
- Synthesize: Audio via Vocoder

```mermaid
graph LR
    SourceAudio["Source Audio"]
    CSTokenizer["Content-Style<br/>Tokenizer"]
    ProsodyTokenizer["Prosody<br/>Tokenizer"]
    FMTransformer["FM Transformer<br/>(350M params)"]
    Vocoder["Vocos Vocoder<br/>(250M params)"]
    Output["Target Audio"]
    
    SourceAudio --> CSTokenizer
    SourceAudio --> ProsodyTokenizer
    
    CSTokenizer --> FMTransformer
    ProsodyTokenizer --> FMTransformer
    TargetSpk["Target Speaker<br/>Embedding"] --> FMTransformer
    
    FMTransformer --> Vocoder
    Vocoder --> Output
```

**Figure 5: Vevo1.5 FM-Only Mode (Timbre Control)**

#### AR+FM Mode (Full Control)
Used for tasks requiring text/prosody/style control (TTS, SVS, voice editing):
- Input: Text (phones) + optional prosody reference
- AR Stage: Predict content-style tokens from text
- FM Stage: Generate mel-spectrogram from tokens
- Synthesize: Audio via Vocoder

```mermaid
graph LR
    Text["Text / Phones"]
    ProsodyRef["Optional Prosody<br/>Reference"]
    ARTransformer["AR Transformer<br/>(780M params)"]
    CSTokens["Content-Style<br/>Tokens"]
    FMTransformer["FM Transformer<br/>(350M params)"]
    Vocoder["Vocos Vocoder<br/>(250M params)"]
    Output["Target Audio"]
    
    Text --> ARTransformer
    ProsodyRef -.->|"Optional"| ARTransformer
    
    ARTransformer --> CSTokens
    CSTokens --> FMTransformer
    TargetSpk["Target Speaker<br/>Embedding"] --> FMTransformer
    
    FMTransformer --> Vocoder
    Vocoder --> Output
```

**Figure 6: Vevo1.5 AR+FM Mode (Full Control)**

### Training Data

Vevo1.5 models are trained on:
- **Emilia-101k**: ~101,000 hours of speech (6 languages)
- **Sing-0.4k**: ~400 hours of singing voice (ACESinger, OpenSinger, M4Singer, etc.)
- **SingNet-7k** (optional): ~7,000 hours of internal singing data

The unified training enables the model to handle both speech and singing voice characteristics within a single framework.

Sources: [models/svc/vevosing/README.md:1-98]()

---

## Training Pipeline

### Workflow Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: Data Preparation"]
        Dataset["Dataset Download<br/>M4Singer, Opencpop,<br/>OpenSinger, SVCC, VCTK"]
        Config["Configure Paths<br/>exp_config.json"]
    end
    
    subgraph Stage2["Stage 2: Feature Extraction"]
        PretrainedDL["Download Pretrained<br/>Models (Whisper, ContentVec)"]
        AcousticExt["Extract Acoustic<br/>Features (F0, Energy, Mel)"]
        ContentExt["Extract Content<br/>Features"]
        Statistics["Compute Statistics<br/>(pitch, mel normalization)"]
    end
    
    subgraph Stage3["Stage 3: Model Training"]
        TrainConfig["Configure Training<br/>Hyperparameters"]
        Training["Train Acoustic Model<br/>(DiffWaveNetSVC, etc.)"]
        Checkpoints["Save Checkpoints<br/>log_dir/exp_name/"]
    end
    
    subgraph Stage4["Stage 4: Optional - Distillation"]
        TeacherTrain["Train Teacher Model<br/>(DiffComoSVC)"]
        Distill["Consistency Distillation<br/>to Student Model"]
    end
    
    subgraph Stage5["Stage 5: Inference"]
        LoadModel["Load Trained Model<br/>+ Vocoder"]
        SourceAudio["Source Audio<br/>Input"]
        Convert["Feature Extraction<br/>+ Conversion"]
        OutputAudio["Output Audio"]
    end
    
    Dataset --> Config
    Config --> PretrainedDL
    
    PretrainedDL --> AcousticExt
    PretrainedDL --> ContentExt
    AcousticExt --> Statistics
    ContentExt --> Statistics
    
    Statistics --> TrainConfig
    TrainConfig --> Training
    Training --> Checkpoints
    
    Checkpoints --> TeacherTrain
    TeacherTrain --> Distill
    
    Checkpoints --> LoadModel
    Distill --> LoadModel
    LoadModel --> Convert
    SourceAudio --> Convert
    Convert --> OutputAudio
```

**Figure 7: Complete SVC Training and Inference Workflow**

### Stage 1: Data Preparation

**Supported Datasets**:
- **M4Singer**: Multi-singer Mandarin singing corpus
- **Opencpop**: Chinese pop singing dataset
- **OpenSinger**: Multi-singer corpus with various styles
- **SVCC**: Singing Voice Conversion Challenge dataset
- **VCTK**: Multi-speaker speech corpus (for mixed speech-singing training)

**Configuration**: Specify dataset paths in `exp_config.json`:
```json
{
    "dataset": ["m4singer", "opencpop", "opensinger", "svcc", "vctk"],
    "dataset_path": {
        "m4singer": "[M4Singer dataset path]",
        "opencpop": "[Opencpop dataset path]",
        ...
    }
}
```

**Custom Dataset Support**: 
Amphion supports custom SVC datasets following a specific file structure. See [egs/svc/MultipleContentsSVC/README.md:83-111]() for details on `use_custom_dataset` configuration.

Sources: [egs/svc/MultipleContentsSVC/README.md:55-111](), [egs/svc/DiffComoSVC/README.md:22-47]()

### Stage 2: Feature Extraction

**Execution**: Run preprocessing stage via shell script:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 1
```

This executes [bins/svc/preprocess.py]() which performs:

1. **Acoustic Feature Extraction**:
   - Mel-spectrogram: n_mels, hop_length configured in `exp_config.json`
   - F0 extraction: Using Dio, Harvest, or RMVPE
   - Energy extraction: Frame-wise RMS computation
   - Implementation: [processors/acoustic_extractor.py]()

2. **Content Feature Extraction**:
   - Parallel extraction from multiple models (Whisper, ContentVec, WeNet)
   - Implementation: [processors/content_extractor.py]()
   - Dataloader-based extraction for efficiency: [bins/svc/inference.py:64-67]()

3. **Statistics Computation**:
   - Pitch statistics: Mean, std per speaker for normalization
   - Mel min-max: For min-max normalization (if enabled)
   - Stored as JSON files in `processed_dir/`

**Feature Storage Structure**:
```
processed_dir/
├── [dataset_name]/
│   ├── train.json
│   ├── valid.json
│   ├── test.json
│   ├── mel/
│   ├── f0/
│   ├── energy/
│   ├── whisper/
│   ├── contentvec/
│   ├── wenet/
│   └── pitch_statistics.json
```

Sources: [egs/svc/MultipleContentsSVC/README.md:112-141](), [bins/svc/inference.py:35-68]()

### Stage 3: Model Training

**Execution**: Run training stage:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] --gpu "0"
```

This invokes [bins/svc/train.py]() with HuggingFace Accelerate for distributed training support.

**Training Configuration**: 
Key hyperparameters in `exp_config.json`:
```json
{
    "train": {
        "batch_size": 32,
        "max_epoch": 1000,
        "adamw": {
            "lr": 2.0e-4
        },
        "exponential_lr": {
            "lr_decay": 0.999
        }
    }
}
```

**Checkpoint Management**:
- Saved to `log_dir/[exp_name]/checkpoint/`
- Includes model weights, optimizer state, scheduler state
- Tensorboard logs saved to `log_dir/[exp_name]/`

**Resume Training**:
```bash
# Resume from latest checkpoint
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] --resume true

# Resume from specific checkpoint
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] \
    --resume true --resume_from_ckpt_path "[checkpoint_path]"

# Fine-tune from another experiment
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] \
    --resume true --resume_from_ckpt_path "[checkpoint_path]" --resume_type "finetune"
```

The difference between `resume` and `finetune`:
- `resume`: Loads all training states (model, optimizer, scheduler, random states)
- `finetune`: Loads only model weights

Sources: [egs/svc/MultipleContentsSVC/README.md:143-209](), [egs/svc/DiffComoSVC/README.md:80-134]()

### Stage 4: Consistency Distillation (DiffComoSVC Only)

For DiffComoSVC, an additional distillation stage accelerates inference:

1. **Train Teacher Model**: Full diffusion model with 40 steps
   - Set `comosvc.distill = false` in config
   - Train until convergence

2. **Distill Student Model**: Single-step model
   - Set `comosvc.distill = true` in config
   - Specify `teacher_model_path` to teacher checkpoint
   - Student learns to match teacher's output in one step via consistency loss
   - Conformer and condition encoder frozen; only diffusion decoder updated via EMA

Sources: [egs/svc/DiffComoSVC/README.md:136-192]()

---

## Inference Pipeline

### Inference Workflow

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        SourceInput["Source Audio<br/>(.wav, .mp3, .flac)"]
        Segmentation["Audio Segmentation<br/>(10s max, 1s overlap)"]
        FeatureExtraction["Feature Extraction<br/>(Content, F0, Energy)"]
    end
    
    subgraph ModelLoading["Model Loading"]
        AcousticModel["Load Acoustic Model<br/>Checkpoint"]
        Vocoder["Load Vocoder<br/>(BigVGAN, etc.)"]
        SpeakerTable["Load Speaker Table<br/>singers.json"]
    end
    
    subgraph Conversion["Conversion"]
        TargetSpkSelect["Select Target<br/>Speaker"]
        KeyShift["Optional Key Shift<br/>(transpose semitones)"]
        AcousticInference["Acoustic Model<br/>Inference"]
        VocoderInference["Vocoder Synthesis"]
    end
    
    subgraph OutputProcessing["Output Processing"]
        MergeSegments["Merge Segments<br/>(with overlap)"]
        OutputAudio["Output Audio<br/>.wav file"]
    end
    
    SourceInput --> Segmentation
    Segmentation --> FeatureExtraction
    
    AcousticModel --> AcousticInference
    Vocoder --> VocoderInference
    SpeakerTable --> TargetSpkSelect
    
    FeatureExtraction --> TargetSpkSelect
    TargetSpkSelect --> KeyShift
    KeyShift --> AcousticInference
    AcousticInference --> VocoderInference
    VocoderInference --> MergeSegments
    MergeSegments --> OutputAudio
```

**Figure 8: SVC Inference Pipeline**

### Running Inference

**Execution**: Run inference stage:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[YourExptName] \
    --infer_output_dir ckpts/svc/[YourExptName]/result \
    --infer_source_audio_dir [Your Audios Folder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift"
```

**Parameters**:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--infer_expt_dir` | Experiment directory containing checkpoint | `ckpts/svc/[YourExptName]` |
| `--infer_output_dir` | Output directory for converted audio | `ckpts/svc/[YourExptName]/result` |
| `--infer_source_file` | JSON file with test utterances | `data/[YourDataset]/test.json` |
| `--infer_source_audio_dir` | Directory with audio files | `[Your Audios Folder]` |
| `--infer_target_speaker` | Target speaker name from `singers.json` | `opencpop_female1` |
| `--infer_key_shift` | Semitone transposition | `autoshift`, `3`, `-3` |
| `--diffusion_inference_steps` | Steps for diffusion models | `40` (PNDM), `1000` (DDPM) |

### Inference Implementation

The inference pipeline is orchestrated by [bins/svc/inference.py]():

1. **Model Initialization**: [bins/svc/inference.py:128-132]()
   - Loads acoustic model checkpoint
   - Loads vocoder checkpoint
   - Builds inference class based on model type:
     - `DiffWaveNetSVC`: [models/svc/diffusion/diffusion_inference.py:DiffusionInference]()
     - `DiffComoSVC`: [models/svc/comosvc/comosvc_inference.py:ComoSVCInference]()
     - `TransformerSVC`: [models/svc/transformer/transformer_inference.py:TransformerInference]()
     - `VitsSVC`: [models/svc/vits/vits_inference.py:VitsInference]()

2. **Audio Preprocessing** (for directory input): [bins/svc/inference.py:35-68]()
   - Segment long audio into chunks (max 10s, 1s overlap)
   - Extract features for each segment
   - Compute per-audio statistics

3. **Batch Inference**: [models/svc/diffusion/diffusion_inference.py:55-63]()
   - Process features through condition encoder
   - Generate mel-spectrograms via acoustic model
   - Synthesize waveforms via vocoder

4. **Post-processing**: [bins/svc/inference.py:71-86]()
   - Merge segmented audio with cross-fade
   - Apply key shift (pitch transposition)
   - Save to output directory

Sources: [bins/svc/inference.py:1-266](), [egs/svc/MultipleContentsSVC/README.md:210-238](), [models/svc/diffusion/diffusion_inference.py:15-64]()

### Vocoder Support

Amphion provides a fine-tuned **BigVGAN vocoder** specifically for singing voice:
- Trained on 120+ hours of singing voice data
- Superior quality for singing compared to general-purpose vocoders
- Download from pretrained models repository
- Configuration: `--infer_vocoder_dir` parameter

For other vocoder options, see [Vocoders](#6.2).

Sources: [egs/svc/MultipleContentsSVC/README.md:213-214](), [egs/svc/DiffComoSVC/README.md:196-197]()

---

## Configuration System

SVC models use JSON-based hierarchical configuration files (`exp_config.json`) that specify all training and inference settings.

### Configuration Structure

```json
{
    "base_config": "config/svc.json",
    "model_type": "DiffWaveNetSVC",
    "dataset": ["m4singer", "opencpop", ...],
    "dataset_path": { ... },
    
    "preprocess": {
        "processed_dir": "data",
        "sample_rate": 24000,
        "use_min_max_norm_mel": true,
        "extract_audio": true,
        "extract_mel": true,
        "extract_pitch": true,
        "extract_energy": true,
        "extract_whisper_feature": true,
        "extract_contentvec_feature": true,
        "pitch_extractor": "dio",
        "f0_min": 50,
        "f0_max": 1100
    },
    
    "model": {
        "condition_encoder": { ... },
        "diffusion": {
            "scheduler_settings": {
                "num_train_timesteps": 1000,
                "beta_start": 0.0001,
                "beta_end": 0.02,
                "beta_schedule": "linear"
            }
        }
    },
    
    "train": {
        "batch_size": 32,
        "max_epoch": 1000,
        "save_checkpoint_stride": [5, 20],
        "adamw": {
            "lr": 2.0e-4
        }
    },
    
    "inference": {
        "diffusion": {
            "scheduler": "pndm",
            "scheduler_settings": {
                "num_inference_timesteps": 40
            }
        }
    }
}
```

### Key Configuration Sections

**Preprocessing Settings**:
- `extract_whisper_feature`, `extract_contentvec_feature`: Enable content extractors
- `pitch_extractor`: Choose F0 algorithm (dio, harvest, rmvpe)
- `f0_min`, `f0_max`: Pitch range for singing (wider than speech)

**Model Settings**:
- `condition_encoder`: Configuration for combining input features
- `diffusion`: Diffusion-specific settings (scheduler, timesteps, beta schedule)
- `comosvc`: DiffComoSVC-specific settings (conformer layers, distillation flag)

**Training Settings**:
- `batch_size`: Samples per batch (adjust based on GPU memory)
- `max_epoch`: Maximum training epochs
- `save_checkpoint_stride`: Checkpoint saving frequency
- Optimizer settings: Learning rate, weight decay, etc.

**Inference Settings**:
- `scheduler`: DDPM, DDIM, or PNDM for diffusion models
- `num_inference_timesteps`: Trade-off between quality and speed

Sources: [egs/svc/MultipleContentsSVC/README.md:63-80](), [egs/svc/DiffComoSVC/README.md:84-176]()

---

## Code Organization

### Key Files and Directories

| Path | Description |
|------|-------------|
| `egs/svc/` | SVC recipe directories (MultipleContentsSVC, DiffComoSVC, etc.) |
| `egs/svc/*/run.sh` | Shell scripts for data prep, training, inference |
| `egs/svc/*/exp_config.json` | Model-specific configuration files |
| `bins/svc/preprocess.py` | Feature extraction entry point |
| `bins/svc/train.py` | Training entry point |
| `bins/svc/inference.py` | Inference entry point |
| `models/svc/diffusion/` | DiffWaveNetSVC implementation |
| `models/svc/comosvc/` | DiffComoSVC implementation |
| `models/svc/transformer/` | TransformerSVC implementation |
| `models/svc/vits/` | VitsSVC implementation |
| `models/svc/vevosing/` | Vevo1.5 implementation |
| `models/svc/base/` | Base SVC classes and utilities |
| `processors/acoustic_extractor.py` | Acoustic feature extraction |
| `processors/content_extractor.py` | Content feature extraction |
| `modules/encoder/condition_encoder.py` | Condition encoder for combining features |

### Model Implementation Classes

```mermaid
graph TB
    SVCInference["SVCInference<br/>(Base Class)<br/>models/svc/base/"]
    
    DiffusionInference["DiffusionInference<br/>models/svc/diffusion/<br/>diffusion_inference.py"]
    ComoSVCInference["ComoSVCInference<br/>models/svc/comosvc/<br/>comosvc_inference.py"]
    TransformerInference["TransformerInference<br/>models/svc/transformer/<br/>transformer_inference.py"]
    VitsInference["VitsInference<br/>models/svc/vits/<br/>vits_inference.py"]
    
    DiffusionWrapper["DiffusionWrapper<br/>models/svc/diffusion/<br/>diffusion_wrapper.py"]
    ConditionEncoder["ConditionEncoder<br/>modules/encoder/<br/>condition_encoder.py"]
    
    DiffusionPipeline["DiffusionInferencePipeline<br/>models/svc/diffusion/<br/>diffusion_inference_pipeline.py"]
    
    Schedulers["Diffusers Schedulers<br/>DDPMScheduler<br/>DDIMScheduler<br/>PNDMScheduler"]
    
    SVCInference --> DiffusionInference
    SVCInference --> ComoSVCInference
    SVCInference --> TransformerInference
    SVCInference --> VitsInference
    
    DiffusionInference --> DiffusionWrapper
    DiffusionInference --> ConditionEncoder
    DiffusionInference --> DiffusionPipeline
    
    ComoSVCInference --> DiffusionWrapper
    ComoSVCInference --> ConditionEncoder
    
    DiffusionPipeline --> Schedulers
```

**Figure 9: SVC Model Class Hierarchy**

Sources: [bins/svc/inference.py:23-32](), [models/svc/diffusion/diffusion_inference.py:15]()

---

## Performance and Quality

### Model Comparison Results

Based on the MultipleContentsSVC paper demonstrations:

- **Content Feature Diversity**: Combining multiple content features (Whisper + ContentVec) improves conversion quality over single features
- **Vocoder Impact**: Fine-tuned BigVGAN significantly outperforms general-purpose vocoders for singing voice
- **Inference Speed**: 
  - DiffWaveNetSVC (PNDM 40 steps): ~5s for 10s audio
  - DiffComoSVC (1 step): ~0.5s for 10s audio (10× faster)
  - VitsSVC: ~0.2s for 10s audio (end-to-end)

### Evaluation Metrics

Amphion provides comprehensive evaluation for SVC (see [Evaluation and Metrics](#9)):
- **Spectrogram Distortion**: MCD, PESQ, FAD, STOI
- **F0 Modeling**: F0 RMSE, F0 Pearson Correlation, V/UV F1
- **Speaker Similarity**: Cosine similarity via RawNet3, WavLM, Resemblyzer

Sources: [README.md:109-113](), [egs/svc/MultipleContentsSVC/README.md:1-5]()

---

## Related Systems

- **Voice Conversion (Speech)**: See [Voice Conversion](#4) for speech-focused VC systems (Vevo-Timbre, Vevo-Voice, FACodec, Noro)
- **Accent Conversion**: See [Accent Conversion](#4) for Vevo-Style zero-shot AC
- **Vocoder**: See [Vocoders](#6.2) for details on BigVGAN, HiFi-GAN, and other neural vocoders
- **Evaluation**: See [Evaluation and Metrics](#9) for comprehensive audio quality assessment
- **Visualization**: See [SingVisio](#10.1) for interactive visualization of diffusion-based SVC models

Sources: [README.md:25-31](), [egs/svc/README.md:34]()

---

# Page: Vevo1.5 Unified Speech and Singing

# Vevo1.5 Unified Speech and Singing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



**Purpose**: This page documents Vevo1.5, a versatile zero-shot voice generation framework that extends [Vevo (4.1)](#4.1) to support unified modeling of both speech and singing voices. Vevo1.5 provides hierarchical control over multiple voice attributes including text, prosody (melody contour), style, and timbre, enabling applications in voice conversion (VC), text-to-speech (TTS), accent conversion (AC), singing voice synthesis (SVS), singing voice conversion (SVC), speech/singing voice editing, and singing style conversion.

**Scope**: This page covers Vevo1.5's architecture, tokenizers, generation pipeline, training data requirements, and inference modes. For speech-only Vevo models (Vevo-Timbre, Vevo-Voice, Vevo-Style, Vevo-TTS), see [Vevo Family (4.1)](#4.1). For diffusion-based SVC approaches, see [DiffComoSVC and MultipleContentsSVC (5.2)](#5.2).

---

## Architecture Overview

Vevo1.5 introduces a hierarchical two-stage generation architecture with prosody control. Unlike the original Vevo which uses only a content-style tokenizer, Vevo1.5 adds a **prosody tokenizer** to capture coarse-grained melodic information separately from fine-grained content-style details. This separation enables better control over pitch contours and melodic structures, critical for singing voice modeling.

### High-Level Architecture

```mermaid
graph TB
    subgraph Input["Input Modalities"]
        TextIn["Text Input<br/>(Phone IDs)"]
        AudioRef["Reference Audio<br/>(Speech or Singing)"]
    end
    
    subgraph Tokenization["Tokenization Layer"]
        ProsodyTok["Prosody Tokenizer<br/>vocab=512, 6.25Hz<br/>56.25 bps"]
        ContentStyleTok["Content-Style Tokenizer<br/>vocab=16384, 12.5Hz<br/>175 bps"]
    end
    
    subgraph Generation["Two-Stage Generation"]
        ARTransformer["Auto-regressive Transformer<br/>T2SLlama, 780M params<br/>Text → Content-Style Tokens"]
        FMTransformer["Flow-matching Transformer<br/>DiffLlama, 350M params<br/>Content-Style → Mel-spec"]
    end
    
    subgraph Synthesis["Audio Synthesis"]
        Vocoder["Vocos-based Vocoder<br/>250M params<br/>Mel-spec → Waveform"]
    end
    
    TextIn --> ARTransformer
    AudioRef --> ProsodyTok
    AudioRef --> ContentStyleTok
    
    ProsodyTok -->|"Prosody Tokens<br/>(Optional Conditioning)"| ARTransformer
    ContentStyleTok -->|"Target for AR Training"| ARTransformer
    
    ARTransformer -->|"Predicted Content-Style Tokens"| FMTransformer
    ContentStyleTok -->|"Condition for FM Training"| FMTransformer
    
    FMTransformer -->|"Mel-spectrogram"| Vocoder
    Vocoder -->|"Audio Output"| AudioOut["Generated Audio<br/>(Speech or Singing)"]
    
    style Tokenization fill:#f9f9f9
    style Generation fill:#fff4e1
    style Synthesis fill:#e8f5e9
```

**Key Components**:

| Component | Parameters | Frame Rate | Purpose |
|-----------|-----------|------------|---------|
| Prosody Tokenizer | - | 6.25 Hz (56.25 bps) | Extracts coarse-grained prosody/melody tokens |
| Content-Style Tokenizer | - | 12.5 Hz (175 bps) | Extracts fine-grained content and style tokens |
| AR Transformer (T2S) | 780M | - | Predicts content-style tokens from phone and prosody |
| FM Transformer (S2A) | 350M | - | Predicts mel-spectrogram from content-style tokens |
| Vocoder | 250M | - | Converts mel-spectrogram to waveform |

Sources: [models/svc/vevosing/README.md:1-27](), [README.md:38-39]()

---

## Prosody Tokenizer

The **prosody tokenizer** is a single-codebook VQ-VAE that converts speech/singing waveforms into coarse-grained prosody tokens representing melody contours. This component is unique to Vevo1.5 and distinguishes it from the original Vevo.

### Prosody Tokenizer Specifications

```mermaid
graph LR
    Waveform["Audio Waveform<br/>24kHz"] --> Encoder["VQ-VAE Encoder"]
    Encoder --> VQ["Vector Quantization<br/>Single Codebook<br/>Vocab Size = 512"]
    VQ --> Tokens["Prosody Tokens<br/>Frame Rate: 6.25Hz<br/>Bit Rate: 56.25 bps"]
    
    Tokens -.->|"Training"| ARModel["AR Transformer<br/>Optional Conditioning"]
```

**Technical Details**:
- **Architecture**: Single-codebook VQ-VAE based on RepCodec design
- **Vocabulary Size**: 512 discrete codes
- **Frame Rate**: 6.25 Hz (downsampled from 12.5 Hz by factor of 2)
- **Bit Rate**: 56.25 bits per second (log2(512) × 6.25)
- **Purpose**: Captures melodic contour, pitch trajectory, and rhythmic patterns
- **Musical Interpretation**: From a musical perspective, prosody tokens represent the melody contour of singing voice

**Training Configuration**:

The prosody tokenizer is trained using configuration file `egs/codec/coco/prosody_fvq512_6.25hz.json`. Key parameters:

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 512,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

Training is launched via: `sh egs/codec/coco/prosody_fvq512_6.25hz.sh`

**Data Requirements**:
- Training requires both speech data (Emilia) and singing data
- Singing metadata must be prepared in JSON format with fields: `Path`, `Duration`, `Text`, `Language`
- Supported languages: `en`, `zh`, `ja`, `ko`, `fr`, `de`

Sources: [models/svc/vevosing/README.md:20-22](), [models/svc/vevosing/README.md:149-166]()

---

## Content-Style Tokenizer

The **content-style tokenizer** extracts fine-grained tokens containing both phonetic content and stylistic/timbre information. This is shared with the original Vevo but adapted for unified speech and singing modeling.

### Content-Style Tokenizer Specifications

```mermaid
graph LR
    Waveform["Audio Waveform<br/>24kHz"] --> Encoder["VQ-VAE Encoder"]
    Encoder --> VQ["Vector Quantization<br/>Single Codebook<br/>Vocab Size = 16384"]
    VQ --> Tokens["Content-Style Tokens<br/>Frame Rate: 12.5Hz<br/>Bit Rate: 175 bps"]
    
    Tokens -->|"Target"| ARModel["AR Transformer"]
    Tokens -->|"Condition"| FMModel["FM Transformer"]
```

**Technical Details**:
- **Architecture**: Single-codebook VQ-VAE (RepCodec variant)
- **Vocabulary Size**: 16384 discrete codes (14-bit quantization)
- **Frame Rate**: 12.5 Hz
- **Bit Rate**: 175 bits per second (log2(16384) × 12.5)
- **Purpose**: Encodes phonetic content, prosodic details, speaker timbre, and singing/speaking style

**Training Configuration**:

Configuration file: `egs/codec/coco/contentstyle_fvq16384_12.5hz.json`

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 16384,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

Training is launched via: `sh egs/codec/coco/contentstyle_fvq16384_12.5hz.sh`

**Comparison with Original Vevo**:

| Property | Vevo (Speech) | Vevo1.5 (Speech+Singing) |
|----------|--------------|--------------------------|
| Vocabulary Size | 8192 | 16384 |
| Frame Rate | 12.5 Hz | 12.5 Hz |
| Bit Rate | 162.5 bps | 175 bps |
| Training Data | Emilia-101k | Emilia-101k + Sing-0.4k/SingNet-7k |

The increased vocabulary size (8192 → 16384) provides additional capacity to model the diverse acoustic characteristics of singing voices alongside speech.

Sources: [models/svc/vevosing/README.md:23-24](), [models/svc/vevosing/README.md:167-183](), [models/vc/vevo/README.md:114-133]()

---

## Auto-regressive Transformer (T2S)

The **auto-regressive transformer** (T2SLlama) predicts content-style tokens from input phoneme sequences and optional prosody tokens. This is the text-to-semantic (T2S) stage of the pipeline.

### AR Transformer Architecture

```mermaid
graph TB
    subgraph Inputs["Input Sequences"]
        Phones["Phone Token IDs<br/>(from text via g2p)"]
        ProsodyOpt["Prosody Tokens<br/>(Optional Reference)"]
        PromptCS["Prompt Content-Style Tokens<br/>(from reference audio)"]
    end
    
    subgraph Embeddings["Embedding Layer"]
        PhoneEmb["Phone Embedding<br/>vocab=1024"]
        ProsodyEmb["Prosody Embedding<br/>vocab=512"]
        CSEmb["Content-Style Embedding<br/>vocab=16384"]
    end
    
    subgraph Transformer["T2SLlama Transformer"]
        direction TB
        CausalAttn["Causal Self-Attention<br/>Autoregressive Generation"]
        FFN["Feed-Forward Network<br/>hidden_size=2048<br/>intermediate_size=8192"]
    end
    
    subgraph Output["Output Layer"]
        Logits["Logits over Vocab<br/>Size: 16384"]
        Sampling["Top-k/Top-p Sampling"]
        Tokens["Generated Content-Style Tokens"]
    end
    
    Phones --> PhoneEmb
    ProsodyOpt --> ProsodyEmb
    PromptCS --> CSEmb
    
    PhoneEmb --> Transformer
    ProsodyEmb -.->|"Optional"| Transformer
    CSEmb --> Transformer
    
    Transformer --> Logits
    Logits --> Sampling
    Sampling --> Tokens
```

**Model Specifications**:
- **Architecture**: T2SLlama (Llama-based autoregressive transformer)
- **Parameters**: 780M
- **Hidden Size**: 2048
- **Intermediate Size**: 8192
- **Number of Layers**: Configurable (typically 16-24)
- **Number of Attention Heads**: Configurable

**Special Token IDs**:
- `pad_token_id`: 9216
- `bos_target_id`: 9217 (begin-of-sequence for target)
- `eos_target_id`: 9218 (end-of-sequence for target)
- `bos_phone_id`: 9219 (begin-of-sequence for phone)
- `eos_phone_id`: 9220 (end-of-sequence for phone)
- `bos_prompt0_id`: 9221 (begin-of-sequence for prosody prompt)
- `eos_prompt0_id`: 9222 (end-of-sequence for prosody prompt)

**Training Configuration**:

Configuration file: `egs/svc/AutoregressiveTransformer/ar_synthesis.json`

Key configuration structure:
```json
{
    "model": {
        "coco_style": {
            "codebook_size": 512,
            "pretrained_path": "[path]/prosody_tokenizer/model.safetensors"
        },
        "coco_content_style": {
            "codebook_size": 16384,
            "pretrained_path": "[path]/contentstyle_tokenizer/model.safetensors"
        }
    },
    "singnet_path": "[path]/sing_metadata.json"
}
```

Training is launched via: `sh egs/svc/AutoregressiveTransformer/ar_synthesis.sh`

**Inference Modes**:

The AR transformer supports different inference configurations:

1. **With Prosody Control**: Uses both phone tokens and prosody tokens as input
2. **Without Prosody Control**: Uses only phone tokens, relying on learned prosody patterns

Sources: [models/svc/vevosing/README.md:24-25](), [models/svc/vevosing/README.md:186-214](), [models/tts/debatts/try_inference_small_samples.py:54-72]()

---

## Flow-matching Transformer (S2A)

The **flow-matching transformer** (DiffLlama) converts content-style tokens into mel-spectrograms using continuous normalizing flows. This is the semantic-to-acoustic (S2A) stage.

### FM Transformer Architecture

```mermaid
graph TB
    subgraph Inputs["Input Representations"]
        CSTokens["Content-Style Tokens<br/>Discrete IDs"]
        DiffStep["Diffusion Step t<br/>(Continuous Time)"]
        NoisyMel["Noisy Mel-spectrogram<br/>x_t"]
    end
    
    subgraph EmbeddingLayer["Embedding and Conditioning"]
        CSEmbed["Content-Style Embedding<br/>vocab=16384 → hidden_size"]
        StepEmbed["Sinusoidal Time Embedding<br/>SinusoidalPosEmb"]
        MelProj["Mel Projection MLP<br/>mel_dim → hidden_size"]
    end
    
    subgraph Transformer["DiffLlama Non-causal Transformer"]
        direction TB
        AdaptiveNorm["Adaptive RMSNorm<br/>Conditioned on Diffusion Step"]
        BiAttn["Bi-directional Self-Attention<br/>Non-autoregressive"]
        FFN["Feed-Forward Network<br/>hidden_size=1024<br/>4x expansion"]
    end
    
    subgraph Output["Output Projection"]
        OutMLP["Output MLP<br/>hidden_size → mel_dim"]
        Denoised["Denoised Mel-spectrogram<br/>x_0 prediction"]
    end
    
    CSTokens --> CSEmbed
    DiffStep --> StepEmbed
    NoisyMel --> MelProj
    
    CSEmbed -->|"Condition"| Transformer
    StepEmbed -->|"Time Conditioning"| AdaptiveNorm
    MelProj --> Transformer
    
    Transformer --> OutMLP
    OutMLP --> Denoised
```

**Model Specifications**:
- **Architecture**: DiffLlama (non-autoregressive Llama with adaptive layer normalization)
- **Parameters**: 350M
- **Hidden Size**: 1024
- **Number of Layers**: 16
- **Number of Attention Heads**: 16
- **Mel Dimension**: 100 (default)
- **Attention Type**: Bi-directional (non-causal) for parallel generation

**Key Architectural Features**:

1. **Adaptive RMSNorm**: Layer normalization conditioned on diffusion timestep
   - Implementation: `LlamaAdaptiveRMSNorm` in [models/vc/flow_matching_transformer/llama_nar.py:32-50]()
   - Converts timestep embedding to layer-wise scale parameters

2. **Sinusoidal Time Embedding**: Continuous diffusion timestep encoding
   - Implementation: `SinusoidalPosEmb` in [models/vc/flow_matching_transformer/llama_nar.py:17-29]()
   - Maps continuous time t ∈ [0, 1] to high-dimensional embedding

3. **Non-causal Attention Mask**: Allows attending to all positions simultaneously
   - Implementation: `_prepare_decoder_attention_mask` in [models/vc/flow_matching_transformer/llama_nar.py:197-234]()

**Training Configuration**:

Configuration file: `egs/svc/FlowMatchingTransformer/fm_contentstyle.json`

Key configuration structure:
```json
{
    "model": {
        "coco": {
            "codebook_size": 16384,
            "hidden_size": 1024,
            "pretrained_path": "[path]/contentstyle_tokenizer/model.safetensors"
        }
    },
    "singnet_path": "[path]/sing_metadata.json"
}
```

Training is launched via: `sh egs/svc/FlowMatchingTransformer/fm_contentstyle.sh`

**Flow Matching Process**:

During training, the model learns to denoise mel-spectrograms via optimal transport flow:
- Forward process: x_0 → x_t = (1-t)x_0 + t·ε, where ε ~ N(0, I)
- Reverse process: Learned vector field predicts velocity v_t to reconstruct x_0

During inference:
- Start with noise ε ~ N(0, I)
- Integrate learned vector field using ODE solver (typically Euler method)
- Generate mel-spectrogram in one or few steps (non-autoregressive)

Sources: [models/svc/vevosing/README.md:25-26](), [models/svc/vevosing/README.md:217-238](), [models/vc/flow_matching_transformer/llama_nar.py:127-397]()

---

## Vocoder

The vocoder converts mel-spectrograms to audio waveforms. Vevo1.5 uses a **Vocos-based** neural vocoder trained on unified speech and singing data.

### Vocoder Specifications

| Property | Value |
|----------|-------|
| Architecture | Vocos (improved HiFi-GAN variant) |
| Parameters | 250M |
| Input | 100-dim mel-spectrogram |
| Output | 24kHz waveform |
| Training Data | Emilia-101k + SingNet (speech+singing) |

**Available Pre-trained Vocoders**:

1. **Speech-only Vocoder**: Trained on Emilia-101k
   - HuggingFace: `amphion/Vevo/tree/main/acoustic_modeling/Vocoder`
   - Optimized for speech generation tasks

2. **Unified Vocoder**: Trained on Emilia-101k + SingNet-3k
   - HuggingFace: `amphion/Vevo1.5/tree/main/acoustic_modeling/Vocoder`
   - Supports both speech and singing voice reconstruction

**Training Configuration**:

Configuration file: `egs/vocoder/vocos/emilia_singnet.json`

```json
{
    "singnet_path": "[path]/sing_metadata.json"
}
```

Training is launched via: `sh egs/vocoder/vocos/emilia_singnet.sh`

The unified vocoder is essential for high-quality singing voice synthesis, as it has been exposed to the diverse acoustic characteristics of both speech and singing during training.

Sources: [models/svc/vevosing/README.md:26-27](), [models/svc/vevosing/README.md:241-256](), [models/vc/vevo/README.md:207]()

---

## Training Data

Vevo1.5 requires both speech and singing voice data for training. The framework supports flexible data loading through JSON metadata files.

### Training Datasets

```mermaid
graph TB
    subgraph SpeechData["Speech Training Data"]
        Emilia["Emilia Dataset<br/>~101k hours<br/>6 languages: en, zh, ja, ko, fr, de"]
    end
    
    subgraph SingingData["Singing Training Data"]
        OpenSource["Open-Source Singing Data<br/>Sing-0.4k (~400 hours)"]
        Internal["Internal Singing Data<br/>SingNet-7k (~7k hours)"]
    end
    
    subgraph Components["Trained Components"]
        ProsodyTok["Prosody Tokenizer<br/>Requires: Emilia + Singing"]
        CSTok["Content-Style Tokenizer<br/>Requires: Emilia + Singing"]
        AR["AR Transformer<br/>Requires: Emilia + Singing"]
        FM["FM Transformer<br/>Requires: Emilia + Singing"]
        Voc["Vocoder<br/>Requires: Emilia + Singing"]
    end
    
    Emilia --> ProsodyTok
    Emilia --> CSTok
    Emilia --> AR
    Emilia --> FM
    Emilia --> Voc
    
    OpenSource --> ProsodyTok
    OpenSource --> CSTok
    OpenSource --> AR
    OpenSource --> FM
    OpenSource --> Voc
    
    Internal -.->|"Optional<br/>Better Quality"| ProsodyTok
    Internal -.->|"Optional<br/>Better Quality"| CSTok
    Internal -.->|"Optional<br/>Better Quality"| AR
    Internal -.->|"Optional<br/>Better Quality"| FM
    Internal -.->|"Optional<br/>Better Quality"| Voc
```

### Open-Source Singing Datasets (Sing-0.4k)

| Dataset | Hours | Notes |
|---------|-------|-------|
| ACESinger | 320.6 | Largest contribution |
| OpenSinger | 45.7 | Multi-singer corpus |
| M4Singer | 28.4 | Multi-style singing |
| Popbutfy | 23.8 | Popular music |
| PopCS | 11.5 | Pop Chinese songs |
| Opencpop | 5.1 | Chinese pop |
| CSD | 3.8 | Children's Song Dataset |
| **Total** | **438.9** | Combined open-source singing data |

### Singing Metadata Format

Users must prepare JSON metadata files for singing voice data with the following structure:

```json
[
    {
        "Path": "/path/to/dataset/audio.wav",
        "Duration": 29.94,
        "Text": "They sing along Look out the window...",
        "Language": "en"
    }
]
```

**Required Fields**:
- `Path`: Absolute path to the audio file
- `Duration`: Duration in seconds
- `Text`: Transcription (typically song lyrics)
- `Language`: Language code (`en`, `zh`, `ja`, `ko`, `fr`, `de`)

**Configuration in Training Scripts**:

All training configuration files include a `singnet_path` field:

```json
{
    "singnet_path": "[path]/sing_metadata.json"
}
```

### Emilia Dataset Integration

Emilia dataset loading is handled by `EmiliaDataset` class. Users must configure paths:

[models/base/emilia_dataset.py:36-37]()
```python
MNT_PATH = "[Please fill out your emilia data root path]"
CACHE_PATH = "[Please fill out your emilia cache path]"
```

For details on Emilia dataset and preprocessing, see [Emilia Dataset and Preprocessing Pipeline (2.1)](#2.1).

Sources: [models/svc/vevosing/README.md:28-45](), [models/svc/vevosing/README.md:104-138](), [models/vc/vevo/README.md:86-96]()

---

## Inference Pipeline

Vevo1.5 supports two primary inference modes depending on the desired level of control.

### Inference Mode Comparison

| Mode | Components Used | Control Level | Use Cases |
|------|----------------|---------------|-----------|
| **FM Only** | Content-Style Tokenizer + FM Transformer + Vocoder | Timbre only | Voice conversion, singing voice conversion |
| **AR + FM** | All components (including Prosody Tokenizer + AR Transformer) | Text + Prosody + Style + Timbre | TTS, SVS, style conversion, voice editing |

### FM-Only Inference (Timbre Control)

This mode is suitable for voice conversion and singing voice conversion tasks where the input content is preserved but the timbre is changed.

```mermaid
sequenceDiagram
    participant Ref as Reference Audio
    participant CS as Content-Style Tokenizer
    participant FM as FM Transformer
    participant Voc as Vocoder
    participant Out as Output Audio
    
    Ref->>CS: Extract content-style tokens
    CS->>FM: Condition on reference tokens
    Note over FM: Flow-matching generation<br/>from content-style tokens
    FM->>Voc: Generated mel-spectrogram
    Voc->>Out: Synthesized audio
```

**Inference Script**: `models/svc/vevosing/infer_vevosing_fm.py`

**Usage**:
```bash
python -m models.svc.vevosing.infer_vevosing_fm
```

**Process**:
1. Load reference audio (target timbre/style)
2. Extract content-style tokens using pre-trained tokenizer
3. Condition FM transformer on extracted tokens
4. Generate mel-spectrogram via flow-matching
5. Synthesize audio using vocoder

This mode is efficient as it bypasses the AR transformer, making it suitable for real-time applications.

### AR + FM Inference (Full Control)

This mode provides complete control over text, prosody, style, and timbre, enabling applications like TTS, SVS, and controllable voice editing.

```mermaid
sequenceDiagram
    participant Text as Text Input
    participant Ref0 as Prosody Reference
    participant Ref1 as Style/Timbre Reference
    participant PT as Prosody Tokenizer
    participant CST as Content-Style Tokenizer
    participant AR as AR Transformer
    participant FM as FM Transformer
    participant Voc as Vocoder
    participant Out as Output Audio
    
    Text->>AR: Phone tokens (via g2p)
    Ref0->>PT: Extract prosody tokens
    PT->>AR: Prosody conditioning (optional)
    Ref1->>CST: Extract content-style tokens
    CST->>AR: Style/timbre prompt
    
    Note over AR: Autoregressive generation<br/>of content-style tokens
    
    AR->>FM: Generated content-style tokens
    FM->>Voc: Generated mel-spectrogram
    Voc->>Out: Synthesized audio
```

**Inference Script**: `models/svc/vevosing/infer_vevosing_ar.py`

**Usage**:
```bash
python -m models.svc.vevosing.infer_vevosing_ar
```

**Process**:
1. Convert input text to phone tokens using g2p (grapheme-to-phoneme)
2. Load prosody reference audio and extract prosody tokens (optional)
3. Load style/timbre reference audio and extract content-style tokens
4. Autoregressively predict content-style tokens using AR transformer
   - Conditioned on: phone tokens, prosody tokens, reference content-style tokens
   - Sampling: top-k/top-p sampling for diversity
5. Convert predicted content-style tokens to mel-spectrogram using FM transformer
6. Synthesize final audio using vocoder

**Controllability**:
- **Text Control**: Modify phone token sequence
- **Prosody Control**: Change prosody reference audio or tokens
- **Style Control**: Change style/timbre reference audio
- **Fine-grained Control**: Edit content-style tokens directly

Sources: [models/svc/vevosing/README.md:87-96]()

---

## Code Organization and File Structure

### Directory Structure

```
models/svc/vevosing/
├── README.md                      # Documentation
├── infer_vevosing_fm.py          # FM-only inference script
└── infer_vevosing_ar.py          # AR+FM inference script

models/vc/vevo/
├── requirements.txt               # Python dependencies
└── config/                        # Pre-computed statistics

models/vc/flow_matching_transformer/
└── llama_nar.py                   # DiffLlama implementation
    ├── SinusoidalPosEmb           # Time embedding
    ├── LlamaAdaptiveRMSNorm       # Adaptive normalization
    ├── LlamaNARDecoderLayer       # Non-autoregressive decoder layer
    └── DiffLlama                  # Main FM transformer model

models/base/
└── emilia_dataset.py              # EmiliaDataset loader

egs/codec/coco/
├── prosody_fvq512_6.25hz.sh      # Prosody tokenizer training script
├── prosody_fvq512_6.25hz.json    # Prosody tokenizer config
├── contentstyle_fvq16384_12.5hz.sh    # Content-style tokenizer training script
└── contentstyle_fvq16384_12.5hz.json  # Content-style tokenizer config

egs/svc/AutoregressiveTransformer/
├── ar_synthesis.sh                # AR transformer training script
└── ar_synthesis.json              # AR transformer config

egs/svc/FlowMatchingTransformer/
├── fm_contentstyle.sh             # FM transformer training script
└── fm_contentstyle.json           # FM transformer config

egs/vocoder/vocos/
├── emilia_singnet.sh              # Unified vocoder training script
└── emilia_singnet.json            # Unified vocoder config
```

### Key Classes and Functions

**Tokenizer Classes**:
- `RepCodec`: VQ-VAE tokenizer implementation for both prosody and content-style
  - Used in prosody tokenizer with vocab=512
  - Used in content-style tokenizer with vocab=16384

**Transformer Classes**:
- `T2SLlama_new`: Auto-regressive transformer for T2S stage
  - Implementation: [models/tts/text2semantic/t2s_model_new.py]()
  - Key method: `sample_hf()` for autoregressive sampling with top-k/top-p
  - Reference usage: [models/tts/debatts/try_inference_small_samples.py:228-246]()

- `DiffLlama`: Flow-matching transformer for S2A stage
  - Implementation: [models/vc/flow_matching_transformer/llama_nar.py:127-397]()
  - Key components:
    - `diff_step_embedding`: Sinusoidal time embedding
    - `cond_mlp`: Condition (content-style) embedding MLP
    - `mel_mlp`: Input mel projection MLP
    - `mel_out_mlp`: Output mel projection MLP
    - `forward()`: Main forward pass with diffusion step conditioning

**Dataset Classes**:
- `EmiliaDataset`: Loads Emilia speech data
  - Path configuration: [models/base/emilia_dataset.py:36-37]()

### Text Processing Utilities

**Grapheme-to-Phoneme (g2p)**:
- Implementation: [models/tts/debatts/utils/g2p_new/g2p_new.py]()
- Cleaner functions: [models/tts/debatts/utils/g2p_new/cleaners.py:10-16]()
- Supported function: `new_g2p(text, language)` returns phoneme IDs
- Language support: Mandarin Chinese (`zh`) with IPA conversion

### HuggingFace Model Hub

Pre-trained Vevo1.5 models are hosted on HuggingFace:

**Base URL**: `https://huggingface.co/amphion/Vevo1.5`

**Model Paths**:
- Prosody Tokenizer: `Vevo1.5/tokenizer/prosody_fvq512_6.25hz`
- Content-Style Tokenizer: `Vevo1.5/tokenizer/contentstyle_fvq16384_12.5hz`
- AR Transformer (Emilia + Sing-0.4k): `Vevo1.5/contentstyle_modeling/ar_emilia101k_sing0.4k`
- AR Transformer (Emilia + SingNet-7k): `Vevo1.5/contentstyle_modeling/ar_emilia101k_singnet7k`
- FM Transformer (Emilia + Sing-0.4k): `Vevo1.5/acoustic_modeling/fm_emilia101k_sing0.4k`
- FM Transformer (Emilia + SingNet-7k): `Vevo1.5/acoustic_modeling/fm_emilia101k_singnet7k`
- Unified Vocoder (Emilia + SingNet-3k): `Vevo1.5/acoustic_modeling/Vocoder`

Inference scripts automatically download models from HuggingFace on first run.

Sources: [models/svc/vevosing/README.md:1-96](), [models/vc/flow_matching_transformer/llama_nar.py:1-398](), [models/tts/debatts/try_inference_small_samples.py:1-622]()

---

## Comparison: Vevo vs Vevo1.5

### Architectural Differences

```mermaid
graph TB
    subgraph Vevo["Vevo (Speech Only)"]
        direction LR
        V_CT["Content Tokenizer<br/>vocab=32"]
        V_CST["Content-Style Tokenizer<br/>vocab=8192"]
        V_AR["AR Transformer<br/>780M"]
        V_FM["FM Transformer<br/>350M"]
    end
    
    subgraph Vevo15["Vevo1.5 (Speech + Singing)"]
        direction LR
        V15_PT["Prosody Tokenizer<br/>vocab=512<br/>NEW"]
        V15_CST["Content-Style Tokenizer<br/>vocab=16384<br/>EXPANDED"]
        V15_AR["AR Transformer<br/>780M<br/>MODIFIED"]
        V15_FM["FM Transformer<br/>350M<br/>SAME"]
    end
    
    style V_CT fill:#f0f0f0
    style V15_PT fill:#ffe1f5
    style V15_CST fill:#fff4e1
    style V15_AR fill:#fff4e1
```

### Key Differences Table

| Feature | Vevo | Vevo1.5 |
|---------|------|---------|
| **Target Domain** | Speech only | Speech + Singing |
| **Tokenizers** | Content (32) + Content-Style (8192) | Prosody (512) + Content-Style (16384) |
| **Prosody Modeling** | Implicit in content-style | Explicit prosody tokenizer |
| **Content-Style Vocab** | 8192 | 16384 (2x expansion) |
| **Bit Rate** | 162.5 bps | 175 bps (content-style) + 56.25 bps (prosody) |
| **Training Data** | Emilia-101k | Emilia-101k + Sing-0.4k/SingNet-7k |
| **Vocoder** | Speech-optimized | Unified speech+singing |
| **Melody Control** | Limited | Explicit via prosody tokens |
| **Applications** | TTS, VC, AC | TTS, VC, AC, SVS, SVC, singing style conversion |

### Shared Components

Both Vevo and Vevo1.5 share:
- AR transformer architecture (T2SLlama)
- FM transformer architecture (DiffLlama)
- Training pipeline infrastructure
- Inference scripts structure
- Data loading mechanisms

Sources: [models/svc/vevosing/README.md:1-27](), [models/vc/vevo/README.md:1-240]()

---

## Applications and Use Cases

Vevo1.5's unified architecture enables a wide range of applications:

### Supported Tasks

| Task | Mode | Description |
|------|------|-------------|
| **Voice Conversion (VC)** | FM Only | Convert speaker timbre while preserving content |
| **Text-to-Speech (TTS)** | AR + FM | Generate speech from text with controllable style |
| **Accent Conversion (AC)** | AR + FM | Convert accent/dialect while preserving identity |
| **Singing Voice Synthesis (SVS)** | AR + FM | Generate singing voice from lyrics and melody |
| **Singing Voice Conversion (SVC)** | FM Only | Convert singer timbre in singing audio |
| **Speech/Singing Voice Editing** | AR + FM | Edit specific segments with controllable attributes |
| **Singing Style Conversion** | AR + FM | Convert singing style (e.g., pop → opera) |

### Control Granularity

**FM-Only Mode (Timbre Control)**:
- Control: Reference audio specifies target timbre/style
- Speed: Fast (single FM forward pass)
- Quality: High for voice conversion tasks

**AR+FM Mode (Full Control)**:
- Control: Separate control over text, prosody, style, timbre
- Speed: Moderate (AR autoregressive + FM parallel)
- Quality: High for synthesis tasks with diverse control

### Example Workflow: Singing Voice Synthesis

1. **Input Preparation**:
   - Lyrics: "They sing along, look out the window..."
   - Prosody reference: Audio with desired melody contour
   - Timbre reference: Target singer's voice sample

2. **Processing**:
   - Convert lyrics to phone tokens using g2p
   - Extract prosody tokens from melody reference
   - Extract content-style tokens from timbre reference
   - AR transformer generates content-style tokens conditioned on all inputs
   - FM transformer converts to mel-spectrogram
   - Vocoder synthesizes final audio

3. **Output**:
   - Singing voice with specified lyrics, melody, and singer timbre

Sources: [models/svc/vevosing/README.md:1-14](), [README.md:38-39]()

---

## Training Requirements and Recommendations

### Compute Requirements

**Tokenizer Training**:
- GPU: 1-4 GPUs (A100 or V100)
- Time: Several days per tokenizer
- Data: Speech + singing audio pairs

**Transformer Training**:
- GPU: 8+ GPUs (A100 recommended)
- Time: Several weeks for full training
- Memory: Large batch size for stability

**Vocoder Training**:
- GPU: 4-8 GPUs
- Time: 1-2 weeks
- Data: High-quality audio for reconstruction

### Data Preparation Checklist

- [ ] Download Emilia dataset from HuggingFace
- [ ] Configure `MNT_PATH` and `CACHE_PATH` in `models/base/emilia_dataset.py`
- [ ] Prepare singing voice data with metadata JSON
- [ ] Verify JSON format: `Path`, `Duration`, `Text`, `Language` fields
- [ ] Update `singnet_path` in all training configuration files
- [ ] Verify audio quality and sampling rate (24kHz recommended)

### Training Order

1. **Prosody Tokenizer** (independent)
2. **Content-Style Tokenizer** (independent)
3. **AR Transformer** (requires both tokenizers)
4. **FM Transformer** (requires content-style tokenizer)
5. **Vocoder** (independent, but benefits from tokenizer features)

Components 1, 2, and 5 can be trained in parallel. Components 3 and 4 must be trained sequentially after their dependencies.

### Monitoring and Checkpoints

- Training scripts use `safetensors` format for checkpoints
- TensorBoard logging available for monitoring
- Checkpoint frequency: Configurable in JSON configs
- Validation metrics: Reconstruction quality, token perplexity, mel STFT distance

Sources: [models/svc/vevosing/README.md:99-256]()

---

## Environment Setup and Dependencies

### Installation

Vevo1.5 shares the same environment requirements as the original Vevo:

**System Requirements**:
- Python 3.10+
- CUDA-capable GPU
- `espeak-ng` for phonemization

**Installation Steps**:

1. Clone the repository:
```bash
git clone https://github.com/open-mmlab/Amphion.git
cd Amphion
```

2. Install `espeak-ng`:
```bash
# Debian/Ubuntu
sudo apt-get install espeak-ng

# RedHat/CentOS
sudo yum install espeak-ng
```

3. Create conda environment:
```bash
conda create -n vevo python=3.10
conda activate vevo
```

4. Install Python dependencies:
```bash
pip install -r models/vc/vevo/requirements.txt
```

### Dependencies

Key Python packages:
- `torch` (with CUDA support)
- `transformers` (for Llama-based models)
- `safetensors` (for model serialization)
- `phonemizer` (for text-to-phoneme conversion)
- `librosa` (for audio processing)
- `accelerate` (for distributed training)
- Audio processing: `soundfile`, `scipy`
- Visualization: `matplotlib`, `tensorboard`

For complete dependency list, see [models/vc/vevo/requirements.txt]().

Sources: [models/svc/vevosing/README.md:56-85](), [models/vc/vevo/README.md:31-63]()

---

## Related Systems

- **[Vevo Family (4.1)](#4.1)**: Original Vevo for speech-only voice conversion and TTS
- **[DiffComoSVC and MultipleContentsSVC (5.2)](#5.2)**: Alternative diffusion-based SVC approaches
- **[DualCodec (6.1)](#6.1)**: Semantic-enhanced neural audio codec (12.5Hz/25Hz)
- **[Vocoders (6.2)](#6.2)**: Various vocoder implementations supported by Amphion
- **[Emilia Dataset (2.1)](#2.1)**: Primary speech training dataset
- **[Feature Extraction (2.2)](#2.2)**: Acoustic and content feature extraction pipelines

---

## References

**Primary Documentation**:
- Vevo1.5 Blog: https://veiled-army-9c5.notion.site/Vevo1-5-1d2ce17b49a280b5b444d3fa2300c93a
- HuggingFace Models: https://huggingface.co/amphion/Vevo1.5
- Vevo Demo Page: https://versavoice.github.io/

**Citations**:
```bibtex
@inproceedings{vevo,
  author       = {Xueyao Zhang and Xiaohui Zhang and Kainan Peng and Zhenyu Tang and Vimal Manohar and Yingru Liu and Jeff Hwang and Dangna Li and Yuhao Wang and Julian Chan and Yuan Huang and Zhizheng Wu and Mingbo Ma},
  title        = {Vevo: Controllable Zero-Shot Voice Imitation with Self-Supervised Disentanglement},
  booktitle    = {{ICLR}},
  publisher    = {OpenReview.net},
  year         = {2025}
}
```

Sources: [models/svc/vevosing/README.md:1-288](), [models/vc/vevo/README.md:1-240]()

---

# Page: DiffComoSVC and MultipleContentsSVC

# DiffComoSVC and MultipleContentsSVC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



This document describes two diffusion-based singing voice conversion (SVC) models implemented in Amphion: **MultipleContentsSVC** and **DiffComoSVC**. Both models utilize diffusion probabilistic models for acoustic generation, but differ in their architectural focus and inference capabilities.

**MultipleContentsSVC** ([egs/svc/MultipleContentsSVC]()) investigates the use of multiple content-based features from different pretrained models for improved SVC performance. **DiffComoSVC** ([egs/svc/DiffComoSVC]()) implements consistency distillation to accelerate diffusion-based inference from 1000 steps to a single step.

For the unified speech and singing framework using flow-matching transformers, see [Vevo1.5 Unified Speech and Singing](#5.1). For general SVC architecture overview, see [Singing Voice Conversion (SVC)](#5).

---

## Overview and Model Comparison

Both models share the core SVC pipeline: extracting speaker-agnostic content and prosody features from source audio, then synthesizing target audio with desired speaker characteristics. However, they differ in implementation and research focus.

```mermaid
graph TB
    subgraph MultipleContentsSVC["MultipleContentsSVC Architecture"]
        MC_Source["Source Audio"] --> MC_Content["Multiple Content Extractors<br/>Whisper + ContentVec + WeNet"]
        MC_Source --> MC_Prosody["Prosody Extractors<br/>F0 + Energy"]
        MC_Content --> MC_CondEnc["Condition Encoder<br/>ConditionEncoder"]
        MC_Prosody --> MC_CondEnc
        MC_Speaker["Target Speaker ID"] --> MC_CondEnc
        MC_CondEnc --> MC_Diffusion["Diffusion Decoder<br/>DiffWaveNetSVC<br/>Bidirectional Dilated CNN"]
        MC_Diffusion --> MC_Mel["Mel-Spectrogram"]
        MC_Mel --> MC_Vocoder["BigVGAN Vocoder"]
        MC_Vocoder --> MC_Output["Target Audio"]
    end
    
    subgraph DiffComoSVC["DiffComoSVC Architecture"]
        DC_Source["Source Audio"] --> DC_Content["Content Extractors<br/>Whisper + ContentVec"]
        DC_Source --> DC_Prosody["Prosody Extractors<br/>F0 + Energy"]
        DC_Content --> DC_CondEnc["Condition Encoder<br/>ConditionEncoder"]
        DC_Prosody --> DC_CondEnc
        DC_Speaker["Target Speaker ID"] --> DC_CondEnc
        DC_CondEnc --> DC_Conformer["Conformer Encoder<br/>6 layers<br/>Coarse Mel Generation"]
        DC_Conformer --> DC_CoarseMel["Coarse Mel-Spectrogram"]
        DC_CoarseMel --> DC_Diffusion["Diffusion Decoder<br/>Karras Diffusion<br/>Consistency Distillation"]
        DC_Diffusion --> DC_Mel["Fine Mel-Spectrogram<br/>1-step inference"]
        DC_Mel --> DC_Vocoder["BigVGAN Vocoder"]
        DC_Vocoder --> DC_Output["Target Audio"]
    end
    
    style MultipleContentsSVC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DiffComoSVC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Comparison of Key Features**

| Feature | MultipleContentsSVC | DiffComoSVC |
|---------|---------------------|-------------|
| **Content Features** | Whisper, ContentVec, WeNet (3 models) | Whisper, ContentVec (2 models) |
| **Acoustic Backend** | Bidirectional Dilated CNN (DiffWaveNetSVC) | Conformer + Diffusion Decoder |
| **Inference Steps** | 40-1000 (configurable with DDPM/DDIM/PNDM) | 1 step (after consistency distillation) |
| **Training Stages** | 2 stages (preprocess + train) | 4 stages (preprocess + teacher + distill + infer) |
| **Research Focus** | Content feature comparison | Fast inference via distillation |
| **Published** | IEEE SLT 2024 | In development |

Sources: [egs/svc/MultipleContentsSVC/README.md:1-20](), [egs/svc/DiffComoSVC/README.md:1-11](), [egs/svc/README.md:8-28]()

---

## MultipleContentsSVC: Multiple Content Features Approach

### Architecture and Components

MultipleContentsSVC is the official implementation of "[Leveraging Diverse Semantic-based Audio Pretrained Models for Singing Voice Conversion](https://arxiv.org/abs/2310.11160)" (IEEE SLT 2024). The key innovation is systematically investigating multiple content-based features from different pretrained acoustic models.

**Content Feature Extractors:**

The model supports three SSL (self-supervised learning) models for content feature extraction:

1. **Whisper** ([github.com/openai/whisper](https://github.com/openai/whisper)) - ASR-based multilingual features
2. **ContentVec** ([github.com/auspicious3000/contentvec](https://github.com/auspicious3000/contentvec)) - HuBERT-based content features
3. **WeNet** ([github.com/wenet-e2e/wenet](https://github.com/wenet-e2e/wenet)) - End-to-end ASR features

**DiffWaveNetSVC Acoustic Model:**

The acoustic decoder uses a bidirectional non-causal dilated CNN architecture, similar to [WaveNet](https://arxiv.org/pdf/1609.03499.pdf), [DiffWave](https://openreview.net/forum?id=a-xFK8Ymz5J), and [DiffSVC](https://ieeexplore.ieee.org/document/9688219). This is implemented as `DiffWaveNetSVC` in the codebase.

```mermaid
graph TB
    subgraph ContentExtraction["Content Feature Extraction Pipeline"]
        Audio["Input Audio<br/>wav/mp3/flac"] --> Whisper["Whisper Extractor<br/>whisper-large-v2<br/>Multilingual ASR"]
        Audio --> ContentVec["ContentVec Extractor<br/>HuBERT-based<br/>Self-supervised"]
        Audio --> WeNet["WeNet Extractor<br/>End-to-end ASR<br/>Chinese/English"]
        
        Whisper --> WhisperFeat["Whisper Features<br/>Dimension: 1024"]
        ContentVec --> ContentVecFeat["ContentVec Features<br/>Dimension: 256"]
        WeNet --> WeNetFeat["WeNet Features<br/>Dimension: 512"]
        
        WhisperFeat --> Concat["Feature Concatenation<br/>or Selection"]
        ContentVecFeat --> Concat
        WeNetFeat --> Concat
        
        Concat --> ContentRepr["Unified Content<br/>Representation<br/>Speaker-agnostic"]
    end
    
    subgraph AcousticGeneration["Acoustic Generation"]
        ContentRepr --> CondEnc["ConditionEncoder<br/>models/svc/diffusion"]
        F0["F0 Contour<br/>Pitch trajectory"] --> CondEnc
        Energy["Energy Contour<br/>RMS amplitude"] --> CondEnc
        SpeakerID["Target Speaker<br/>Look-up table"] --> CondEnc
        
        CondEnc --> Condition["Conditioning Signal"]
        
        Condition --> DiffusionModel["DiffWaveNetSVC<br/>Bidirectional Dilated CNN<br/>Residual blocks"]
        Noise["Gaussian Noise<br/>N(0, I)"] --> DiffusionModel
        
        DiffusionModel -->|"Denoising<br/>40-1000 steps"| MelSpec["Mel-Spectrogram<br/>n_mels: 100"]
    end
    
    subgraph VocoderStage["Vocoder Synthesis"]
        MelSpec --> BigVGAN["BigVGAN Vocoder<br/>Fine-tuned on singing<br/>120+ hours"]
        BigVGAN --> Output["Output Audio<br/>24kHz sampling rate"]
    end
    
    style ContentExtraction fill:#fff4e1,stroke:#333,stroke-width:2px
    style AcousticGeneration fill:#e8f5e9,stroke:#333,stroke-width:2px
    style VocoderStage fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**Key Code Entities:**

| Component | Implementation | Location |
|-----------|---------------|----------|
| Content Extraction | `extract_utt_content_features_dataloader()` | [processors/content_extractor.py]() |
| Acoustic Features | `extract_utt_acoustic_features_serial()` | [processors/acoustic_extractor.py]() |
| Condition Encoder | `ConditionEncoder` | [modules/encoder/condition_encoder.py]() |
| Diffusion Wrapper | `DiffusionWrapper` | [models/svc/diffusion/diffusion_wrapper.py]() |
| Inference Pipeline | `DiffusionInference` | [models/svc/diffusion/diffusion_inference.py:15-64]() |

Sources: [egs/svc/MultipleContentsSVC/README.md:10-19](), [README.md:85-88](), [egs/svc/README.md:19-21]()

### Diffusion Sampling Strategies

MultipleContentsSVC supports three diffusion samplers for flexible trade-offs between quality and speed:

**Supported Samplers:**

```mermaid
graph LR
    subgraph Schedulers["Diffusion Schedulers"]
        DDPM["DDPM<br/>Denoising Diffusion<br/>Probabilistic Models<br/>1000 steps default"]
        DDIM["DDIM<br/>Denoising Diffusion<br/>Implicit Models<br/>40-200 steps"]
        PNDM["PNDM<br/>Pseudo Numerical<br/>Methods<br/>40-100 steps"]
    end
    
    Config["Configuration<br/>exp_config.json"] --> Selection["Scheduler Selection"]
    Selection --> DDPM
    Selection --> DDIM
    Selection --> PNDM
    
    DDPM --> Quality["High Quality<br/>Slow Inference"]
    DDIM --> Balanced["Balanced<br/>Moderate Speed"]
    PNDM --> Fast["Faster<br/>Acceptable Quality"]
    
    InferenceSteps["inference_steps<br/>Parameter"] --> DDPM
    InferenceSteps --> DDIM
    InferenceSteps --> PNDM
```

The scheduler selection is handled in [models/svc/diffusion/diffusion_inference.py:19-39]():

```python
# Scheduler initialization based on configuration
if cfg.inference.diffusion.scheduler.lower() == "ddpm":
    self.scheduler = DDPMScheduler(**settings)
elif cfg.inference.diffusion.scheduler.lower() == "ddim":
    self.scheduler = DDIMScheduler(**settings)
elif cfg.inference.diffusion.scheduler.lower() == "pndm":
    self.scheduler = PNDMScheduler(**settings)
```

The inference pipeline is managed by `DiffusionInferencePipeline` [models/svc/diffusion/diffusion_inference.py:41-45](), which orchestrates the denoising process.

Sources: [models/svc/diffusion/diffusion_inference.py:15-64](), [egs/svc/MultipleContentsSVC/README.md:15-19]()

---

## DiffComoSVC: Consistency Distillation for Fast Inference

### Two-Stage Architecture

DiffComoSVC implements consistency model distillation inspired by "[Consistency Models](https://arxiv.org/abs/2303.01469)" to achieve single-step inference. The architecture follows "[CoMoSpeech: One-Step Speech and Singing Voice Synthesis via Consistency Model](https://comospeech.github.io/)" with modifications for SVC.

**Two-Component Architecture:**

```mermaid
graph TB
    subgraph Stage1["Stage 1: Coarse Spectrogram Generation"]
        S1_Input["Input Features<br/>Content + Prosody + Speaker"] --> S1_Conformer["Conformer Encoder<br/>6 layers<br/>n_heads: 2<br/>filter_channels: 512"]
        S1_Conformer --> S1_Coarse["Coarse Mel-Spectrogram<br/>output_dim: 100<br/>Basic structure"]
    end
    
    subgraph Stage2["Stage 2: Diffusion Refinement"]
        S1_Coarse --> S2_Diffusion["Karras Diffusion<br/>σ_min: 0.002<br/>σ_max: 80<br/>ρ: 7"]
        S2_Condition["Conditioning"] --> S2_Diffusion
        S2_Diffusion --> S2_Fine["Fine Mel-Spectrogram<br/>Polished output"]
    end
    
    subgraph Distillation["Consistency Distillation"]
        Teacher["Teacher Model<br/>Full diffusion<br/>n_timesteps: 40"] -.->|"EMA Update"| Student["Student Model<br/>Consistency Model<br/>1-step inference"]
        Teacher -.->|"Frozen"| S1_Conformer
        Teacher -.->|"Frozen"| CondEncoder["Condition Encoder"]
        Teacher -.->|"Distill"| S2_Diffusion
        Student -->|"Single step"| FastInference["Fast Inference<br/>40x speedup"]
    end
    
    style Stage1 fill:#fff4e1,stroke:#333,stroke-width:2px
    style Stage2 fill:#e8f5e9,stroke:#333,stroke-width:2px
    style Distillation fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Conformer Encoder Configuration:**

The conformer encoder generates a coarse mel-spectrogram with the following architecture [egs/svc/DiffComoSVC/README.md:84-104]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `input_dim` | 384 | Concatenated content feature dimension |
| `output_dim` | 100 | Number of mel bins |
| `n_heads` | 2 | Multi-head attention heads |
| `n_layers` | 6 | Number of conformer layers |
| `filter_channels` | 512 | Feed-forward network dimension |

**Karras Diffusion Parameters:**

The diffusion process follows [Karras et al. 2022](https://arxiv.org/abs/2206.00364) with the following schedule [egs/svc/DiffComoSVC/README.md:95-103]():

| Parameter | Value | Physical Meaning |
|-----------|-------|------------------|
| `P_mean` | -1.2 | Log-normal noise schedule mean |
| `P_std` | 1.2 | Log-normal noise schedule std |
| `sigma_data` | 0.5 | Data standard deviation |
| `sigma_min` | 0.002 | Minimum noise level |
| `sigma_max` | 80 | Maximum noise level |
| `rho` | 7 | Time discretization parameter |
| `n_timesteps` | 40 | Number of inference steps (teacher) |

Sources: [egs/svc/DiffComoSVC/README.md:1-11](), [egs/svc/DiffComoSVC/README.md:84-104]()

### Consistency Distillation Training

The training process consists of two distinct phases: teacher model training and consistency distillation.

```mermaid
graph TB
    subgraph TeacherTraining["Phase 1: Teacher Model Training"]
        TT_Data["Training Data"] --> TT_CondEnc["Condition Encoder<br/>Trainable"]
        TT_Data --> TT_Conformer["Conformer Encoder<br/>Trainable"]
        TT_CondEnc --> TT_Cond["Conditioning"]
        TT_Conformer --> TT_Coarse["Coarse Mel"]
        TT_Cond --> TT_Diffusion["Diffusion Decoder<br/>Trainable"]
        TT_Coarse --> TT_Diffusion
        TT_Noise["Noise Schedule<br/>Karras"] --> TT_Diffusion
        TT_Diffusion --> TT_Loss["MSE Loss<br/>vs Ground Truth"]
        TT_Loss --> TT_Opt["AdamW Optimizer<br/>lr: 2e-4"]
        TT_Opt --> TT_Update["Update All Parameters"]
    end
    
    subgraph DistillationTraining["Phase 2: Consistency Distillation"]
        DT_TeacherCkpt["Teacher Checkpoint<br/>teacher_model_path"] --> DT_Freeze["Freeze Parameters"]
        DT_Freeze --> DT_CondEncFrozen["Condition Encoder<br/>Frozen"]
        DT_Freeze --> DT_ConformerFrozen["Conformer Encoder<br/>Frozen"]
        
        DT_Data["Training Data"] --> DT_CondEncFrozen
        DT_Data --> DT_ConformerFrozen
        DT_CondEncFrozen --> DT_Cond["Conditioning"]
        DT_ConformerFrozen --> DT_Coarse["Coarse Mel"]
        
        DT_Teacher["Teacher Diffusion<br/>Full steps"] --> DT_TeacherOut["Teacher Prediction"]
        DT_Student["Student Diffusion<br/>Trainable<br/>1-step"] --> DT_StudentOut["Student Prediction"]
        
        DT_Cond --> DT_Teacher
        DT_Coarse --> DT_Teacher
        DT_Cond --> DT_Student
        DT_Coarse --> DT_Student
        
        DT_TeacherOut --> DT_DistillLoss["Consistency Loss<br/>MSE between teacher/student"]
        DT_StudentOut --> DT_DistillLoss
        
        DT_DistillLoss --> DT_Opt["AdamW Optimizer<br/>lr: 2e-4"]
        DT_Opt --> DT_EMA["EMA Update<br/>Exponential Moving Average<br/>Student Model Only"]
    end
    
    style TeacherTraining fill:#fff4e1,stroke:#333,stroke-width:2px
    style DistillationTraining fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Training Configuration:**

The distillation process is controlled by the `distill` flag in the configuration [egs/svc/DiffComoSVC/README.md:87-89](), [egs/svc/DiffComoSVC/README.md:146-147]():

```json
{
  "model": {
    "teacher_model_path": "[Your_teacher_model_checkpoint].bin",
    "comosvc": {
      "distill": false,  // false for teacher training, true for distillation
      "input_dim": 384,
      "output_dim": 100,
      // ... other parameters
    }
  }
}
```

**Training Workflow Stages:**

| Stage | Command | Description |
|-------|---------|-------------|
| 1. Preprocessing | `sh run.sh --stage 1` | Extract features (content, F0, energy) |
| 2. Teacher Training | `sh run.sh --stage 2 --name teacher` | Train full diffusion model (`distill: false`) |
| 3. Distillation | `sh run.sh --stage 2 --name student` | Distill to consistency model (`distill: true`, specify `teacher_model_path`) |
| 4. Inference | `sh run.sh --stage 3` | Single-step inference with student model |

Sources: [egs/svc/DiffComoSVC/README.md:80-134](), [egs/svc/DiffComoSVC/README.md:136-192]()

---

## Training Pipeline and Configuration

### Data Preparation and Feature Extraction

Both models share the same preprocessing pipeline, supporting the following datasets by default:

```mermaid
graph TB
    subgraph Datasets["Supported Datasets"]
        M4Singer["M4Singer<br/>Multi-singer<br/>Mandarin pop"]
        Opencpop["Opencpop<br/>Single female<br/>Mandarin pop"]
        OpenSinger["OpenSinger<br/>Multi-singer<br/>Multi-style"]
        SVCC["SVCC<br/>Singing Voice<br/>Conversion Challenge"]
        VCTK["VCTK<br/>Speech corpus<br/>110 speakers"]
    end
    
    subgraph Config["Dataset Configuration"]
        ExpConfig["exp_config.json"] --> DatasetList["dataset list"]
        ExpConfig --> DatasetPath["dataset_path mapping"]
        DatasetList --> M4Singer
        DatasetList --> Opencpop
        DatasetList --> OpenSinger
        DatasetList --> SVCC
        DatasetList --> VCTK
    end
    
    subgraph Preprocessing["Preprocessing Stage"]
        Datasets --> PrepScript["bins/svc/preprocess.py"]
        PrepScript --> AcousticExt["Acoustic Extraction<br/>processors/acoustic_extractor.py"]
        PrepScript --> ContentExt["Content Extraction<br/>processors/content_extractor.py"]
        
        AcousticExt --> Mel["Mel-Spectrogram<br/>n_mels: 100<br/>hop_length: 256"]
        AcousticExt --> F0Feat["F0 Contour<br/>Pitch trajectory<br/>WORLD vocoder"]
        AcousticExt --> EnergyFeat["Energy Contour<br/>RMS amplitude"]
        AcousticExt --> Duration["Duration<br/>Phoneme alignment"]
        
        ContentExt --> WhisperFeat["Whisper Features<br/>whisper-large-v2"]
        ContentExt --> ContentVecFeat["ContentVec Features<br/>Self-supervised"]
        ContentExt --> WeNetFeat["WeNet Features<br/>Optional"]
    end
    
    subgraph ProcessedData["Processed Data Structure"]
        Mel --> FeatureDir["processed_dir/<dataset>/"]
        F0Feat --> FeatureDir
        EnergyFeat --> FeatureDir
        Duration --> FeatureDir
        WhisperFeat --> FeatureDir
        ContentVecFeat --> FeatureDir
        WeNetFeat --> FeatureDir
        
        FeatureDir --> MelDir["mel/<uid>.npy"]
        FeatureDir --> F0Dir["f0/<uid>.npy"]
        FeatureDir --> EnergyDir["energy/<uid>.npy"]
        FeatureDir --> PhoneDir["phone/<uid>.npy"]
        FeatureDir --> WhisperDir["whisper/<uid>.npy"]
        FeatureDir --> ContentVecDir["contentvec/<uid>.npy"]
        
        FeatureDir --> Metadata["train.json, test.json<br/>Utterance metadata"]
        FeatureDir --> Statistics["pitch_statistics.json<br/>mel_min_max.npy<br/>Normalization params"]
    end
    
    style Datasets fill:#fff4e1,stroke:#333,stroke-width:2px
    style Config fill:#e8f5e9,stroke:#333,stroke-width:2px
    style Preprocessing fill:#f3e5f5,stroke:#333,stroke-width:2px
    style ProcessedData fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Configuration Example:**

[egs/svc/MultipleContentsSVC/README.md:63-81](), [egs/svc/DiffComoSVC/README.md:29-47]()

```json
{
  "dataset": ["m4singer", "opencpop", "opensinger", "svcc", "vctk"],
  "dataset_path": {
    "m4singer": "[M4Singer dataset path]",
    "opencpop": "[Opencpop dataset path]",
    "opensinger": "[OpenSinger dataset path]",
    "svcc": "[SVCC dataset path]",
    "vctk": "[VCTK dataset path]"
  },
  "preprocess": {
    "processed_dir": "data",
    "use_min_max_norm_mel": true,
    "sample_rate": 24000
  }
}
```

**Custom Dataset Support:**

Users can add custom datasets by following the file structure requirements and specifying them in `use_custom_dataset` [egs/svc/MultipleContentsSVC/README.md:83-111]():

```json
{
  "use_custom_dataset": ["mydataset"],
  "dataset": ["m4singer", "mydataset"],
  "dataset_path": {
    "m4singer": "[path]",
    "mydataset": "[Your Custom Dataset Path]"
  }
}
```

**Custom dataset naming rules:**
1. Cannot be the same as existing dataset names
2. Cannot contain spaces or underscores (`_`)
3. Must be a valid folder name

Sources: [egs/svc/MultipleContentsSVC/README.md:55-111](), [egs/svc/DiffComoSVC/README.md:21-77]()

### Training Configuration and Hyperparameters

**Default Training Configuration:**

Both models use similar base configurations optimized for single NVIDIA-24GB GPU [egs/svc/MultipleContentsSVC/README.md:143-157](), [egs/svc/DiffComoSVC/README.md:106-117]():

```json
{
  "train": {
    "batch_size": 32,
    "max_epoch": 100,
    "save_checkpoint_stride": [5, 10],
    "adamw": {
      "lr": 2.0e-4,
      "betas": [0.8, 0.99],
      "weight_decay": 0.01
    },
    "gradient_accumulation_step": 1,
    "total_training_steps": 800000,
    "save_summary_steps": 500
  }
}
```

**Resume and Fine-tuning Options:**

The training script [bins/svc/train.py]() supports flexible training continuation:

```mermaid
graph TB
    subgraph ResumeOptions["Training Resume Options"]
        Scratch["Train from Scratch<br/>--resume false"]
        Resume["Resume Training<br/>--resume true<br/>--resume_type resume"]
        Finetune["Fine-tune Model<br/>--resume true<br/>--resume_type finetune"]
    end
    
    subgraph ResumeLoad["Resume: Load Everything"]
        Resume --> LoadModel["Model Weights"]
        Resume --> LoadOpt["Optimizer State"]
        Resume --> LoadSched["Scheduler State"]
        Resume --> LoadRandom["Random Seeds"]
        Resume --> LoadSteps["Training Steps"]
    end
    
    subgraph FinetuneLoad["Finetune: Load Model Only"]
        Finetune --> LoadModelOnly["Model Weights"]
        Finetune --> NewOpt["New Optimizer"]
        Finetune --> NewSched["New Scheduler"]
        Finetune --> NewRandom["New Random Seeds"]
        Finetune --> ResetSteps["Reset Training Steps"]
    end
    
    CheckpointPath["--resume_from_ckpt_path<br/>Optional: Specific checkpoint"] -.-> Resume
    CheckpointPath -.-> Finetune
    
    style ResumeOptions fill:#fff4e1,stroke:#333,stroke-width:2px
    style ResumeLoad fill:#e8f5e9,stroke:#333,stroke-width:2px
    style FinetuneLoad fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**Training Scenarios:**

| Scenario | `--resume` | `--resume_from_ckpt_path` | `--resume_type` |
|----------|-----------|---------------------------|-----------------|
| Train from scratch | not set | not set | not set |
| Resume from latest checkpoint | `true` | not set | not set (default: `resume`) |
| Resume from specific checkpoint | `true` | checkpoint path | not set |
| Fine-tune from another model | `true` | checkpoint path | `finetune` |

Sources: [egs/svc/MultipleContentsSVC/README.md:168-206](), [egs/svc/DiffComoSVC/README.md:119-191]()

---

## Inference Pipeline and Conversion

### Inference Architecture

The inference system supports both dataset-based and file-based conversion with automatic audio segmentation for long files.

```mermaid
graph TB
    subgraph InferenceEntry["Inference Entry Points"]
        InferScript["bins/svc/inference.py"]
        InferConfig["exp_config.json<br/>Inference settings"]
    end
    
    subgraph SourceTypes["Source Type Detection"]
        InferScript --> SourceCheck["Check source type"]
        SourceCheck -->|"JSON file"| DatasetMode["Dataset Mode<br/>from_dataset"]
        SourceCheck -->|"Directory"| FileMode["File Mode<br/>from_file"]
    end
    
    subgraph DatasetInference["Dataset-Based Inference"]
        DatasetMode --> LoadJSON["Load test.json<br/>Pre-extracted features"]
        LoadJSON --> DatasetBatch["Batch processing"]
        DatasetBatch --> DirectInfer["Direct inference<br/>No preprocessing"]
    end
    
    subgraph FileInference["File-Based Inference"]
        FileMode --> AudioSplit["Audio Segmentation<br/>split_audio()<br/>max_duration: 10s<br/>overlap: 1s"]
        AudioSplit --> TempDir["Temporary Directory<br/>processed_dir/<audio_name>/"]
        TempDir --> ExtractAcoustic["Extract Acoustic Features<br/>acoustic_extractor.py"]
        TempDir --> ExtractContent["Extract Content Features<br/>content_extractor.py"]
        ExtractAcoustic --> SegmentFeatures["Segment Features"]
        ExtractContent --> SegmentFeatures
        SegmentFeatures --> SegmentInfer["Inference per Segment"]
        SegmentInfer --> MergeAudio["Merge Segments<br/>merge_segments_encodec()<br/>Handle overlaps"]
        MergeAudio --> CleanCache["Optional: Remove Cache<br/>--keep_cache"]
    end
    
    subgraph ModelInference["Model Inference"]
        DirectInfer --> BuildInfer["build_inference()<br/>Select model type"]
        SegmentInfer --> BuildInfer
        BuildInfer --> DiffusionInfer["DiffusionInference<br/>DiffWaveNetSVC"]
        BuildInfer --> ComoSVCInfer["ComoSVCInference<br/>DiffComoSVC"]
        BuildInfer --> TransformerInfer["TransformerInference<br/>TransformerSVC"]
        BuildInfer --> VitsInfer["VitsInference<br/>VitsSVC"]
        
        DiffusionInfer --> LoadModel["Load Model<br/>Condition Encoder<br/>Diffusion Wrapper"]
        ComoSVCInfer --> LoadModel
        TransformerInfer --> LoadModel
        VitsInfer --> LoadModel
        
        LoadModel --> InferBatch["_inference_each_batch()<br/>Process batch"]
        InferBatch --> Vocoder["Vocoder Synthesis<br/>BigVGAN"]
        Vocoder --> OutputWAV["Output WAV files"]
    end
    
    style InferenceEntry fill:#fff4e1,stroke:#333,stroke-width:2px
    style SourceTypes fill:#e8f5e9,stroke:#333,stroke-width:2px
    style DatasetInference fill:#f3e5f5,stroke:#333,stroke-width:2px
    style FileInference fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ModelInference fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Key Inference Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `main()` | [bins/svc/inference.py:214-262]() | Entry point, route to dataset/file mode |
| `infer()` | [bins/svc/inference.py:128-138]() | Build inference class and execute |
| `build_inference()` | [bins/svc/inference.py:23-32]() | Factory method for inference class selection |
| `prepare_for_audio_file()` | [bins/svc/inference.py:35-68]() | Extract features for audio file |
| `merge_for_audio_segments()` | [bins/svc/inference.py:71-86]() | Merge converted audio segments |
| `split_audio()` | [utils/audio_slicer.py]() | Split long audio into segments |
| `merge_segments_encodec()` | [utils/audio_slicer.py]() | Merge segments with overlap handling |

Sources: [bins/svc/inference.py:1-266](), [models/svc/diffusion/diffusion_inference.py:15-64]()

### Inference Configuration and Usage

**Command-Line Arguments:**

```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
  --infer_expt_dir ckpts/svc/[YourExptName] \
  --infer_output_dir ckpts/svc/[YourExptName]/result \
  --infer_source_audio_dir [Your Audios Folder] \
  --infer_target_speaker "opencpop_female1" \
  --infer_key_shift "autoshift"
```

**Inference Parameters:**

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--infer_expt_dir` | Experiment directory with checkpoints | `ckpts/svc/MultipleContentsSVC` |
| `--infer_output_dir` | Output directory for converted audio | `ckpts/svc/MultipleContentsSVC/result` |
| `--infer_source_file` | JSON file with test utterances | `data/opencpop/test.json` |
| `--infer_source_audio_dir` | Directory with audio files (.wav/.mp3/.flac) | `source_audio/` |
| `--infer_target_speaker` | Target speaker ID (from `singers.json`) | `"opencpop_female1"`, `"m4singer_male1"` |
| `--infer_key_shift` | Pitch shift in semitones | `"autoshift"`, `0`, `3`, `-3` |
| `--diffusion_inference_steps` | Number of diffusion steps (MultipleContentsSVC) | `40`, `100`, `1000` (default) |

**DiffComoSVC Inference Steps Configuration:**

For the teacher model, inference steps are configurable [egs/svc/DiffComoSVC/README.md:223-229]():

```json
{
  "inference": {
    "comosvc": {
      "inference_steps": 40  // Teacher model only; student is always 1-step
    }
  }
}
```

**Speaker Selection:**

The available target speakers are listed in `singers.json` at the experiment directory [egs/svc/MultipleContentsSVC/README.md:225-226]():

```json
{
  "opencpop_female1": 0,
  "m4singer_male1": 1,
  "opensinger_female1": 2,
  // ... more speakers
}
```

Sources: [egs/svc/MultipleContentsSVC/README.md:210-238](), [egs/svc/DiffComoSVC/README.md:193-230](), [bins/svc/inference.py:141-211]()

---

## Vocoder Integration

Both models use the **Amphion Singing BigVGAN** vocoder, which is fine-tuned on over 120 hours of singing voice data from the official BigVGAN pretrained model [egs/svc/MultipleContentsSVC/README.md:212-214](), [egs/svc/DiffComoSVC/README.md:195-197]().

**Vocoder Performance:**

The benefits of fine-tuning the vocoder specifically on singing voice data have been investigated in the MultipleContentsSVC paper. Demo comparisons are available at [https://www.zhangxueyao.com/data/MultipleContentsSVC/vocoder.html](https://www.zhangxueyao.com/data/MultipleContentsSVC/vocoder.html).

**Vocoder Checkpoint:**

Download location: See [Amphion Pretrained Models](#6.2) documentation for BigVGAN checkpoint download instructions.

Default location: `Amphion/pretrained/bigvgan`

The vocoder is automatically integrated during inference [models/svc/base/svc_inference.py]() and converts mel-spectrograms to waveforms at 24kHz sampling rate.

Sources: [egs/svc/MultipleContentsSVC/README.md:212-214](), [egs/svc/DiffComoSVC/README.md:195-197]()

---

## Code Structure and Module Organization

### Model Implementation Hierarchy

```mermaid
graph TB
    subgraph BaseClasses["Base Classes"]
        SVCInference["SVCInference<br/>models/svc/base/svc_inference.py<br/>Base inference class"]
        SVCTrainer["SVCTrainer<br/>models/svc/base/svc_trainer.py<br/>Base training class"]
        BaseDataset["SVCDataset<br/>models/svc/base/svc_dataset.py<br/>Dataset loading"]
    end
    
    subgraph DiffusionImplementation["Diffusion-Based Implementation"]
        DiffusionInference["DiffusionInference<br/>models/svc/diffusion/diffusion_inference.py<br/>MultipleContentsSVC inference"]
        DiffusionTrainer["DiffusionTrainer<br/>models/svc/diffusion/diffusion_trainer.py<br/>Training logic"]
        DiffusionWrapper["DiffusionWrapper<br/>models/svc/diffusion/diffusion_wrapper.py<br/>Model wrapper"]
        DiffusionPipeline["DiffusionInferencePipeline<br/>models/svc/diffusion/diffusion_inference_pipeline.py<br/>Sampling pipeline"]
        
        SVCInference --> DiffusionInference
        SVCTrainer --> DiffusionTrainer
        DiffusionInference --> DiffusionWrapper
        DiffusionInference --> DiffusionPipeline
    end
    
    subgraph ComoSVCImplementation["DiffComoSVC Implementation"]
        ComoSVCInference["ComoSVCInference<br/>models/svc/comosvc/comosvc_inference.py<br/>Consistency model inference"]
        ComoSVCTrainer["ComoSVCTrainer<br/>models/svc/comosvc/comosvc_trainer.py<br/>Distillation training"]
        ComoSVCModel["ComoSVC<br/>models/svc/comosvc/comosvc.py<br/>Model architecture"]
        
        SVCInference --> ComoSVCInference
        SVCTrainer --> ComoSVCTrainer
        ComoSVCInference --> ComoSVCModel
        ComoSVCTrainer --> ComoSVCModel
    end
    
    subgraph SharedModules["Shared Modules"]
        ConditionEncoder["ConditionEncoder<br/>modules/encoder/condition_encoder.py<br/>F0 + Energy + Speaker encoding"]
        ContentExtractor["Content Extractors<br/>processors/content_extractor.py<br/>Whisper, ContentVec, WeNet"]
        AcousticExtractor["Acoustic Extractor<br/>processors/acoustic_extractor.py<br/>Mel, F0, Energy extraction"]
        VocoderInfer["Vocoder Inference<br/>models/vocoder/bigvgan/bigvgan_inference.py<br/>Mel-to-waveform"]
    end
    
    DiffusionWrapper --> ConditionEncoder
    ComoSVCModel --> ConditionEncoder
    BaseDataset --> ContentExtractor
    BaseDataset --> AcousticExtractor
    DiffusionInference --> VocoderInfer
    ComoSVCInference --> VocoderInfer
    
    subgraph InferenceScripts["Entry Scripts"]
        InferenceMain["bins/svc/inference.py<br/>Inference entry point"]
        TrainMain["bins/svc/train.py<br/>Training entry point"]
        PreprocessMain["bins/svc/preprocess.py<br/>Preprocessing entry point"]
        
        InferenceMain --> DiffusionInference
        InferenceMain --> ComoSVCInference
        TrainMain --> DiffusionTrainer
        TrainMain --> ComoSVCTrainer
        PreprocessMain --> ContentExtractor
        PreprocessMain --> AcousticExtractor
    end
    
    style BaseClasses fill:#fff4e1,stroke:#333,stroke-width:2px
    style DiffusionImplementation fill:#e8f5e9,stroke:#333,stroke-width:2px
    style ComoSVCImplementation fill:#f3e5f5,stroke:#333,stroke-width:2px
    style SharedModules fill:#e1f5ff,stroke:#333,stroke-width:2px
    style InferenceScripts fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Key Modules and Their Roles:**

| Module | Path | Responsibility |
|--------|------|----------------|
| `DiffusionInference` | [models/svc/diffusion/diffusion_inference.py]() | MultipleContentsSVC inference with DDPM/DDIM/PNDM |
| `ComoSVCInference` | [models/svc/comosvc/comosvc_inference.py]() | DiffComoSVC 1-step inference |
| `ConditionEncoder` | [modules/encoder/condition_encoder.py]() | Encode F0, energy, speaker ID |
| `DiffusionWrapper` | [models/svc/diffusion/diffusion_wrapper.py]() | Wrap diffusion model with conditioning |
| `ComoSVC` | [models/svc/comosvc/comosvc.py]() | Conformer + diffusion architecture |
| `content_extractor` | [processors/content_extractor.py]() | Extract Whisper/ContentVec/WeNet features |
| `acoustic_extractor` | [processors/acoustic_extractor.py]() | Extract mel/F0/energy features |

Sources: [bins/svc/inference.py:14-20](), [models/svc/diffusion/diffusion_inference.py:9-13]()

---

## Demo and Pre-trained Models

### Online Demos

**MultipleContentsSVC:**

- **Paper:** [arXiv:2310.11160](https://arxiv.org/abs/2310.11160)
- **Demo Page:** [https://www.zhangxueyao.com/data/MultipleContentsSVC/index.html](https://www.zhangxueyao.com/data/MultipleContentsSVC/index.html)
- **HuggingFace Space:** [amphion/singing_voice_conversion](https://huggingface.co/spaces/amphion/singing_voice_conversion)
- **OpenXLab:** [Amphion/singing_voice_conversion](https://openxlab.org.cn/apps/detail/Amphion/singing_voice_conversion)
- **Pre-trained Models:** [HuggingFace Models](https://huggingface.co/amphion/singing_voice_conversion)

**Running Local Demo:**

Users can run the Gradio demo locally using Docker or by duplicating the HuggingFace Space:

1. **Docker:** Visit the HuggingFace Space and enable Docker mode
2. **Private GPU:** Duplicate the Space with a private GPU
3. **Colab:** Community-maintained Colab notebook available at [camenduru/singing-voice-conversion-colab](https://github.com/camenduru/singing-voice-conversion-colab)

Sources: [egs/svc/MultipleContentsSVC/README.md:1-8](), [egs/svc/MultipleContentsSVC/README.md:21-40]()

---

## References and Citations

**MultipleContentsSVC:**

```bibtex
@inproceedings{zhang2024leveraging,
    author={Zhang, Xueyao and Fang, Zihao and Gu, Yicheng and Chen, Haopeng and Zou, Lexiao and Zhang, Junan and Xue, Liumeng and Wu, Zhizheng},
    title={Leveraging Diverse Semantic-based Audio Pretrained Models for Singing Voice Conversion},
    booktitle={{IEEE} Spoken Language Technology Workshop, {SLT} 2024},
    year={2024}
}
```

**DiffComoSVC References:**

- Consistency Models: [arXiv:2303.01469](https://arxiv.org/abs/2303.01469)
- CoMoSpeech: [https://comospeech.github.io/](https://comospeech.github.io/)
- Karras Diffusion: [arXiv:2206.00364](https://arxiv.org/abs/2206.00364)
- Implementation references:
  - [github.com/zhenye234/CoMoSpeech](https://github.com/zhenye234/CoMoSpeech)
  - [github.com/openai/consistency_models](https://github.com/openai/consistency_models)

Sources: [egs/svc/MultipleContentsSVC/README.md:239-248](), [egs/svc/DiffComoSVC/README.md:231-234](), [README.md:85-89]()

---

# Page: Neural Audio Codecs and Supporting Components

# Neural Audio Codecs and Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/codec/dualcodec/README.md](models/codec/dualcodec/README.md)
- [models/codec/dualcodec/dualcodec/model_codec/dac_layers.py](models/codec/dualcodec/dualcodec/model_codec/dac_layers.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_model.py](models/codec/dualcodec/dualcodec/model_codec/dac_model.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py](models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py)
- [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py](models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py)
- [models/codec/dualcodec/pyproject.toml](models/codec/dualcodec/pyproject.toml)
- [models/codec/dualcodec/setup.py](models/codec/dualcodec/setup.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This page documents the neural audio codecs, vocoders, and tokenization components that support Amphion's audio generation models. These components serve three primary functions:

1. **Neural Audio Codecs**: Convert continuous audio into discrete tokens for efficient sequence modeling (e.g., DualCodec, FACodec)
2. **Vocoders**: Synthesize high-quality waveforms from intermediate representations like mel-spectrograms
3. **Tokenizers**: Extract semantic and acoustic features at various granularities for controllable generation

For information about how these components are used in specific generation tasks, see:
- TTS models: [#3]()
- Voice conversion: [#4]()
- Singing voice conversion: [#5]()
- Training infrastructure: [#7]()

---

## System Architecture Overview

The following diagram shows how neural audio codecs and supporting components fit into the Amphion ecosystem:

```mermaid
graph TB
    subgraph External["External Pretrained Models"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        WhisperModel["Whisper<br/>whisper-large-v2"]
    end
    
    subgraph Codecs["Neural Audio Codecs"]
        DualCodec["DualCodec<br/>models/codec/dualcodec/"]
        FACodec["FACodec<br/>models/codec/ns3_codec/"]
    end
    
    subgraph Tokenizers["Tokenizers"]
        ContentTok["Content Tokenizer<br/>Vocab=32, W2V-BERT layer 17"]
        ContentStyleTok["Content-Style Tokenizer<br/>Vocab=8192, W2V-BERT layer 17"]
        ProsodyTok["Prosody Tokenizer<br/>Vocab=512, 6.25Hz"]
        SemanticCodec["Semantic Codec<br/>Vocab=16384, RepCodec"]
    end
    
    subgraph Vocoders["Vocoders"]
        BigVGAN["BigVGAN<br/>models/vocoder/gan/bigvgan/"]
        HiFiGAN["HiFi-GAN<br/>models/vocoder/gan/hifigan/"]
        Vocos["Vocos<br/>models/vocoder/vocos/"]
        WaveGlow["WaveGlow<br/>models/vocoder/flow/waveglow/"]
    end
    
    subgraph GenerationModels["Generation Models"]
        TTS["TTS Models<br/>MaskGCT, VALL-E, Vevo-TTS"]
        VC["VC Models<br/>Vevo family"]
        SVC["SVC Models<br/>Vevo1.5, DiffComoSVC"]
    end
    
    W2VBERT -->|"Extract layer 17 features"| ContentTok
    W2VBERT -->|"Extract layer 17 features"| ContentStyleTok
    W2VBERT -->|"Normalize mean/std"| DualCodec
    WhisperModel -->|"Content features"| GenerationModels
    
    DualCodec -->|"Semantic + Acoustic codes"| GenerationModels
    FACodec -->|"Content + Prosody + Timbre"| GenerationModels
    
    ContentTok -->|"High-level content codes"| GenerationModels
    ContentStyleTok -->|"Fine-grained codes"| GenerationModels
    ProsodyTok -->|"Melody contour codes"| GenerationModels
    SemanticCodec -->|"Semantic codes"| GenerationModels
    
    GenerationModels -->|"Mel-spectrogram"| BigVGAN
    GenerationModels -->|"Mel-spectrogram"| HiFiGAN
    GenerationModels -->|"Mel-spectrogram"| Vocos
    GenerationModels -->|"Mel-spectrogram"| WaveGlow
    
    BigVGAN -->|"Waveform"| Output["Audio Output"]
    HiFiGAN -->|"Waveform"| Output
    Vocos -->|"Waveform"| Output
    WaveGlow -->|"Waveform"| Output
```

**Sources:** [README.md:77-102](), [models/codec/dualcodec/README.md:1-256](), [models/svc/vevosing/README.md:1-289]()

---

## DualCodec: Dual-Path Neural Audio Codec

### Overview

DualCodec is a low-frame-rate (12.5Hz or 25Hz), semantically-enhanced neural audio codec designed for efficient speech generation. It uses a dual-path architecture that separates semantic and acoustic information into distinct encoding branches.

**Key Characteristics:**
- **Frame Rates**: 12.5Hz (56.25 bps semantic + acoustic) or 25Hz (175 bps semantic + acoustic)
- **Semantic Codebook**: 16,384 entries (vocabulary size)
- **Acoustic Codebook**: 4,096 entries (12hz_v1) or 1,024 entries (25hz_v1)
- **RVQ Quantizers**: 1-8 for 12hz_v1, 1-12 for 25hz_v1
- **Training Data**: 100k hours of Emilia dataset

**Sources:** [models/codec/dualcodec/README.md:13-41]()

---

### Architecture Components

The following diagram maps DualCodec's architecture to specific code classes:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        AudioData["Audio Waveform<br/>24kHz, mono"]
        W2VBert["W2V-BERT Encoder<br/>Extract layer 17 features<br/>Normalize with mean/var stats"]
    end
    
    subgraph DualCodecModel["DualCodec Class<br/>models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py"]
        ConvNeXtEnc["ConvNeXtEncoder<br/>convnext_encoder: nn.Sequential<br/>WNConv1d + ConvNeXtBlock"]
        SemanticVQ["Semantic VQ<br/>semantic_vq: ResidualVectorQuantize<br/>n_codebooks=1, size=16384"]
        ConvNeXtDec["ConvNeXtDecoder<br/>convnext_decoder: nn.Sequential<br/>ConvNeXtBlock + WNConv1d"]
        DACBase["DAC Base Model<br/>dac: DAC<br/>Encoder + RVQ + Decoder"]
    end
    
    subgraph DACComponents["DAC Base Components<br/>models/codec/dualcodec/dualcodec/model_codec/dac_model.py"]
        Encoder["Encoder<br/>encoder: Encoder<br/>WNConv1d + EncoderBlock"]
        AcousticVQ["Acoustic RVQ<br/>quantizer: ResidualVectorQuantize<br/>n_codebooks=8-12, size=1024-4096"]
        Decoder["Decoder<br/>decoder: Decoder<br/>DecoderBlock + WNConv1d"]
    end
    
    subgraph Output["Output"]
        SemanticCodes["Semantic Codes<br/>Shape: [B, 1, T]<br/>Vocab: 16384"]
        AcousticCodes["Acoustic Codes<br/>Shape: [B, n_q-1, T]<br/>Vocab: 1024-4096"]
        Reconstructed["Reconstructed Audio<br/>24kHz waveform"]
    end
    
    AudioData --> W2VBert
    AudioData --> Encoder
    
    W2VBert --> ConvNeXtEnc
    ConvNeXtEnc --> SemanticVQ
    SemanticVQ --> SemanticCodes
    SemanticVQ --> ConvNeXtDec
    
    Encoder --> AcousticVQ
    ConvNeXtDec -->|"Subtract from<br/>encoder output"| AcousticVQ
    AcousticVQ --> AcousticCodes
    
    ConvNeXtDec --> Decoder
    AcousticVQ --> Decoder
    Decoder --> Reconstructed
```

**Key Implementation Details:**

1. **Semantic Path** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:71-104]():
   - Processes W2V-BERT layer 17 features through ConvNeXt blocks
   - Single-codebook VQ with large vocabulary (16,384)
   - Captures high-level semantic content

2. **Acoustic Path** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:55-68]():
   - Uses DAC base model with residual vector quantization
   - Encodes residual after subtracting semantic representation
   - Multiple codebooks for fine-grained acoustic details

3. **Quantization** [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]():
   - `ResidualVectorQuantize` class implements RVQ
   - Supports quantizer dropout during training
   - L2-normalized codes for training stability

**Sources:** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:30-215](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:172-413](), [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]()

---

### Available Pre-trained Models

| Model ID | Frame Rate | RVQ Quantizers | Semantic Codebook | Acoustic Codebook | Training Data |
|----------|------------|----------------|-------------------|-------------------|---------------|
| 12hz_v1  | 12.5Hz     | 1-8 (max 8)    | 16,384           | 4,096            | 100k hours Emilia |
| 25hz_v1  | 25Hz       | 1-12 (max 12)  | 16,384           | 1,024            | 100k hours Emilia |

**Sources:** [models/codec/dualcodec/README.md:36-41]()

---

### Encoding and Decoding Pipeline

```mermaid
graph LR
    subgraph Encoding["Encoding Process<br/>DualCodec.encode()"]
        E1["Audio Input<br/>24kHz waveform"]
        E2["W2V-BERT<br/>Feature Extraction"]
        E3["Semantic Branch<br/>ConvNeXt + VQ"]
        E4["Acoustic Branch<br/>DAC Encoder + RVQ"]
        E5["Output Codes<br/>semantic_codes, acoustic_codes"]
    end
    
    subgraph Decoding["Decoding Process<br/>DualCodec.decode_from_codes()"]
        D1["Input Codes<br/>semantic_codes, acoustic_codes"]
        D2["Semantic Dequantization<br/>semantic_vq.from_codes()"]
        D3["Acoustic Dequantization<br/>dac.quantizer.from_codes()"]
        D4["Combine Latents<br/>Add semantic + acoustic"]
        D5["DAC Decoder<br/>Generate waveform"]
        D6["Output Audio<br/>24kHz waveform"]
    end
    
    E1 --> E2
    E1 --> E4
    E2 --> E3
    E3 --> E5
    E4 --> E5
    
    D1 --> D2
    D1 --> D3
    D2 --> D4
    D3 --> D4
    D4 --> D5
    D5 --> D6
```

**Inference Example:**

```python
# Encoding
semantic_codes, acoustic_codes = dualcodec_inference.encode(
    audio,           # [B, 1, T] at 24kHz
    n_quantizers=8   # Use 8 RVQ levels (1 semantic + 7 acoustic)
)
# semantic_codes: [B, 1, T_code] where T_code = T / hop_length
# acoustic_codes: [B, 7, T_code]

# Decoding
reconstructed_audio = dualcodec_inference.decode(
    semantic_codes,
    acoustic_codes
)
# reconstructed_audio: [B, 1, T] at 24kHz
```

**Sources:** [models/codec/dualcodec/README.md:44-110](), [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:120-160]()

---

### Integration with Generation Models

DualCodec serves as the tokenization backend for several generation models:

| Model | Usage | Quantizers | Notes |
|-------|-------|------------|-------|
| **VALL-E** | Codec language model | 8 (12hz_v1) | Semantic codes for AR, acoustic for NAR |
| **DualCodec-VALLE** | Fast TTS | 8 (12hz_v1) | Super-fast generation at 12.5Hz |
| **MultipleContentsSVC** | SVC with multiple features | Configurable | Semantic codes as content features |

**Sources:** [README.md:62-67](), [models/codec/dualcodec/README.md:125-160]()

---

## FACodec: Factorized Attribute Codec

FACodec (from NaturalSpeech3) decomposes speech into subspaces representing different attributes:

- **Content**: Linguistic information (what is said)
- **Prosody**: Intonation, rhythm, stress patterns
- **Timbre**: Speaker identity and voice characteristics

This factorization enables fine-grained control over voice conversion tasks by independently manipulating each attribute.

**Key Features:**
- Attribute disentanglement through subspace decomposition
- Zero-shot voice conversion capability
- Pretrained models available on HuggingFace

**Sources:** [README.md:74-79]()

---

## Tokenizers for Controllable Generation

Amphion provides multiple tokenization schemes for different levels of representation granularity. These are primarily used by the Vevo family of models.

### Tokenizer Comparison

| Tokenizer | Vocabulary | Frame Rate | Purpose | W2V-BERT Layer |
|-----------|------------|------------|---------|----------------|
| **Content** | 32 | N/A | High-level linguistic content | 17 |
| **Content-Style** | 8,192 or 16,384 | 12.5Hz | Fine-grained content + style | 17 |
| **Prosody** | 512 | 6.25Hz | Melody contour / prosody | N/A |
| **Semantic** (DualCodec) | 16,384 | 12.5Hz or 25Hz | Semantic content from SSL | 17 |

**Sources:** [models/svc/vevosing/README.md:17-27]()

---

### Content and Content-Style Tokenizers

```mermaid
graph TB
    subgraph W2VBERTExtraction["W2V-BERT Feature Extraction"]
        Audio["Audio Waveform<br/>24kHz"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        Layer17["Layer 17 Features<br/>1024-dim vectors"]
    end
    
    subgraph ContentTokenizer["Content Tokenizer<br/>Vocab=32"]
        CT_Encoder["Encoder<br/>Conv + Downsampling"]
        CT_VQ["Vector Quantization<br/>Single codebook, 32 entries"]
        CT_Decoder["Decoder<br/>Reconstruction"]
        CT_Output["Content Codes<br/>High-level linguistic units"]
    end
    
    subgraph ContentStyleTokenizer["Content-Style Tokenizer<br/>Vocab=8192 or 16384"]
        CST_Encoder["Encoder<br/>Conv + Downsampling"]
        CST_VQ["Vector Quantization<br/>Single codebook, 8192/16384 entries"]
        CST_Decoder["Decoder<br/>Reconstruction"]
        CST_Output["Content-Style Codes<br/>Fine-grained details"]
    end
    
    Audio --> W2VBERT
    W2VBERT --> Layer17
    
    Layer17 --> CT_Encoder
    CT_Encoder --> CT_VQ
    CT_VQ --> CT_Output
    CT_VQ --> CT_Decoder
    
    Layer17 --> CST_Encoder
    CST_Encoder --> CST_VQ
    CST_VQ --> CST_Output
    CST_VQ --> CST_Decoder
```

**Implementation Notes:**

1. **Content Tokenizer** (vocab=32):
   - Extracts high-level linguistic content
   - Small vocabulary for coarse-grained representation
   - Used as input to auto-regressive transformer in Vevo models

2. **Content-Style Tokenizer** (vocab=8,192 or 16,384):
   - Captures both content and style information
   - Larger vocabulary for fine-grained details
   - Used as target for AR transformer and condition for FM transformer
   - Vevo uses 8,192; Vevo1.5 uses 16,384

**Sources:** [models/svc/vevosing/README.md:22-24]()

---

### Prosody Tokenizer

The prosody tokenizer captures melody contour and prosodic patterns, particularly important for singing voice:

- **Vocabulary Size**: 512
- **Frame Rate**: 6.25Hz (56.25 bps)
- **Architecture**: Single-codebook VQ-VAE
- **Usage**: Optional conditioning for AR transformer in Vevo1.5

**Training Configuration:**
```json
// egs/codec/coco/prosody_fvq512_6.25hz.json
{
    "singnet_path": "[path]/sing400.json",
    // VQ-VAE with single codebook
    // Frame rate: 6.25Hz
}
```

**Sources:** [models/svc/vevosing/README.md:22](), [models/svc/vevosing/README.md:149-166]()

---

### Usage in Vevo Models

The following table shows how different Vevo models utilize these tokenizers:

| Model | Content Tokenizer | Content-Style Tokenizer | Prosody Tokenizer |
|-------|-------------------|-------------------------|-------------------|
| **Vevo-TTS** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✗ |
| **Vevo-Timbre** | ✗ | ✓ Condition for FM | ✗ |
| **Vevo-Voice** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✗ |
| **Vevo-Style** | ✗ | ✓ Condition for FM | ✗ |
| **Vevo1.5** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✓ Optional condition for AR |

**Sources:** [models/svc/vevosing/README.md:1-289]()

---

## Vocoders

Vocoders convert intermediate representations (typically mel-spectrograms) into high-quality audio waveforms. Amphion supports multiple vocoder architectures optimized for different trade-offs between quality, speed, and model size.

### Supported Vocoders by Architecture Type

```mermaid
graph TB
    subgraph GANBased["GAN-Based Vocoders"]
        BigVGAN["BigVGAN<br/>models/vocoder/gan/bigvgan/<br/>High fidelity, larger model"]
        HiFiGAN["HiFi-GAN<br/>models/vocoder/gan/hifigan/<br/>Multi-period discriminator"]
        NSFHiFiGAN["NSF-HiFiGAN<br/>models/vocoder/gan/nsfhifigan/<br/>Source-filter theory"]
        MelGAN["MelGAN<br/>models/vocoder/gan/melgan/<br/>Lightweight, fast"]
        APNet["APNet<br/>models/vocoder/gan/apnet/<br/>Parallel wavenet variant"]
    end
    
    subgraph FlowBased["Flow-Based Vocoders"]
        WaveGlow["WaveGlow<br/>models/vocoder/flow/waveglow/<br/>Invertible transformations"]
    end
    
    subgraph DiffusionBased["Diffusion-Based Vocoders"]
        Diffwave["Diffwave<br/>models/vocoder/diffusion/diffwave/<br/>DDPM-based synthesis"]
    end
    
    subgraph AutoRegressive["Auto-Regressive Vocoders"]
        WaveNet["WaveNet<br/>models/vocoder/autoregressive/wavenet/<br/>Dilated causal convolutions"]
        WaveRNN["WaveRNN<br/>models/vocoder/autoregressive/wavernn/<br/>Recurrent architecture"]
    end
    
    subgraph TaskSpecific["Task-Specific Vocoders"]
        Vocos["Vocos<br/>models/vocoder/vocos/<br/>Unified for Vevo speech+singing"]
    end
    
    subgraph Input["Input Representation"]
        MelSpec["Mel-Spectrogram<br/>Typically 80 or 100 bins<br/>12.5-25ms hop length"]
    end
    
    subgraph Output["Output"]
        Waveform["Audio Waveform<br/>16kHz, 22.05kHz, or 24kHz"]
    end
    
    MelSpec --> BigVGAN
    MelSpec --> HiFiGAN
    MelSpec --> NSFHiFiGAN
    MelSpec --> MelGAN
    MelSpec --> APNet
    MelSpec --> WaveGlow
    MelSpec --> Diffwave
    MelSpec --> WaveNet
    MelSpec --> WaveRNN
    MelSpec --> Vocos
    
    BigVGAN --> Waveform
    HiFiGAN --> Waveform
    NSFHiFiGAN --> Waveform
    MelGAN --> Waveform
    APNet --> Waveform
    WaveGlow --> Waveform
    Diffwave --> Waveform
    WaveNet --> Waveform
    WaveRNN --> Waveform
    Vocos --> Waveform
```

**Sources:** [README.md:94-101]()

---

### Vocoder Selection Guidelines

| Vocoder | Quality | Speed | Model Size | Best For |
|---------|---------|-------|------------|----------|
| **BigVGAN** | Highest | Medium | Large (112M+) | High-fidelity TTS/SVC |
| **HiFi-GAN** | High | Fast | Medium (14M) | General-purpose TTS |
| **NSF-HiFiGAN** | High | Fast | Medium | Singing voice (harmonics) |
| **Vocos** | High | Fast | Large (250M) | Vevo unified speech+singing |
| **MelGAN** | Medium | Very Fast | Small (4M) | Real-time applications |
| **WaveGlow** | High | Slow | Large (87M) | Research, flow-based |
| **Diffwave** | High | Very Slow | Medium | Research, diffusion-based |
| **WaveNet** | Highest | Very Slow | Large | Research, AR baseline |
| **WaveRNN** | High | Medium | Small | Efficient AR synthesis |
| **APNet** | High | Fast | Medium | Parallel waveform generation |

**Sources:** [README.md:94-101]()

---

### GAN-Based Vocoders

#### BigVGAN

BigVGAN achieves state-of-the-art quality through:
- **Periodic activation functions**: Snake activation and anti-aliased filters
- **Multi-scale architecture**: Multiple generator scales for different frequency bands
- **Large receptive field**: Captures long-range dependencies

**Typical Configuration:**
- **Generator**: 112M+ parameters
- **Sample Rate**: 24kHz
- **Hop Length**: 256 samples
- **Mel Bins**: 100

**Sources:** [README.md:97]()

---

#### HiFi-GAN

HiFi-GAN balances quality and efficiency:
- **Multi-period discriminator (MPD)**: Analyzes audio at different periods
- **Multi-scale discriminator (MSD)**: Processes audio at different resolutions
- **Residual blocks**: Skip connections for stable training

**Variants:**
- **V1**: Original architecture with MPD + MSD
- **V2**: Improved training stability
- **V3**: Lightweight variant for faster inference

**Sources:** [README.md:97]()

---

#### Vocos

Vocos is the primary vocoder for Vevo models, designed for unified speech and singing voice:

**Key Features:**
- Trained on both speech (Emilia-101k) and singing (SingNet-3k)
- 250M parameters
- Optimized for Vevo tokenizer outputs

**Pre-trained Models:**
- Speech-only: [Emilia-101k]()
- Speech+Singing: [Emilia-101k + SingNet-3k]()

**Sources:** [models/svc/vevosing/README.md:26]()

---

### Flow-Based and Diffusion-Based Vocoders

#### WaveGlow

WaveGlow uses invertible transformations:
- **Flow architecture**: Glow-based normalizing flow
- **Invertible**: Exact likelihood computation
- **Parallel generation**: All samples generated simultaneously

**Sources:** [README.md:98]()

---

#### Diffwave

Diffwave applies diffusion models to vocoding:
- **DDPM backbone**: Denoising diffusion probabilistic model
- **Iterative refinement**: Gradual denoising process
- **High quality**: State-of-the-art results but slow inference

**Sources:** [README.md:99]()

---

### Multi-Scale Constant-Q Transform Discriminator

Amphion provides an enhanced discriminator for GAN-based vocoders:

**Features** [README.md:101]():
- Constant-Q transform for better frequency resolution
- Multi-scale analysis
- Can enhance any GAN vocoder during training
- No impact on inference speed or memory

**Implementation:** `egs/vocoder/gan/tfr_enhanced_hifigan`

**Sources:** [README.md:101]()

---

## Integration Patterns

### Codec → Generation Model → Vocoder Pipeline

The typical flow for neural codec-based generation:

```mermaid
sequenceDiagram
    participant Input as Input Audio/Text
    participant Codec as Neural Codec<br/>DualCodec/FACodec
    participant GenModel as Generation Model<br/>VALL-E/MaskGCT/Vevo
    participant Vocoder as Vocoder<br/>BigVGAN/Vocos
    participant Output as Output Audio
    
    Note over Input,Codec: Encoding Phase (Training)
    Input->>Codec: Audio waveform
    Codec->>Codec: Extract semantic codes
    Codec->>Codec: Extract acoustic codes
    Codec->>GenModel: Discrete tokens
    
    Note over GenModel: Training Phase
    GenModel->>GenModel: Learn token sequences
    
    Note over Input,GenModel: Generation Phase (Inference)
    Input->>GenModel: Text/Phone/Reference
    GenModel->>GenModel: Generate tokens
    GenModel->>Codec: Discrete codes
    Codec->>Codec: Dequantize to latents
    Codec->>GenModel: Continuous latents
    GenModel->>GenModel: Decode to mel-spec
    GenModel->>Vocoder: Mel-spectrogram
    Vocoder->>Output: High-quality waveform
```

**Sources:** [README.md:56-92]()

---

### Direct Waveform Generation (VITS)

Some models bypass vocoders entirely:

```mermaid
graph LR
    Text["Text Input<br/>Phoneme sequence"]
    VAE["Variational Autoencoder<br/>Posterior encoder"]
    Flow["Normalizing Flow<br/>Transform prior"]
    Generator["Waveform Generator<br/>HiFi-GAN-based decoder"]
    Audio["Audio Output<br/>Direct waveform"]
    
    Text --> VAE
    VAE --> Flow
    Flow --> Generator
    Generator --> Audio
```

**Models Using Direct Synthesis:**
- **VITS**: End-to-end VAE + Flow + GAN
- **VITSInfer**: Optimized inference variant

**Sources:** [README.md:61]()

---

## Training and Finetuning

### DualCodec Training Recipe

**Training from scratch** [models/codec/dualcodec/README.md:168-196]():

```bash
accelerate launch train.py --config-name=dualcodec_train \
    model=dualcodec_12hz_16384_4096_8vq \
    trainer.batch_size=10 \
    data.segment_speech.segment_length=24000
```

**Finetuning on custom data** [models/codec/dualcodec/README.md:199-225]():

```bash
accelerate launch train.py --config-name=dualcodec_ft_12hzv1 \
    trainer.batch_size=10 \
    data.segment_speech.segment_length=24000
```

**Key Training Parameters:**
- **Batch size**: Typically 10+ for stable training
- **Segment length**: 24,000 samples (1 second at 24kHz)
- **Discriminator**: Required for acoustic quality

**Sources:** [models/codec/dualcodec/README.md:168-225]()

---

### Tokenizer Training (Vevo Family)

Training the tokenizers for Vevo models follows a sequential process:

**1. Prosody Tokenizer** [models/svc/vevosing/README.md:149-166]():
```bash
# Configure: egs/codec/coco/prosody_fvq512_6.25hz.json
# Set singnet_path to your singing data JSON
sh egs/codec/coco/prosody_fvq512_6.25hz.sh
```

**2. Content-Style Tokenizer** [models/svc/vevosing/README.md:168-184]():
```bash
# Configure: egs/codec/coco/contentstyle_fvq16384_12.5hz.json
# Set singnet_path to your singing data JSON
sh egs/codec/coco/contentstyle_fvq16384_12.5hz.sh
```

**3. Auto-regressive Transformer** [models/svc/vevosing/README.md:186-214]():
```bash
# Configure: egs/svc/AutoregressiveTransformer/ar_synthesis.json
# Set pretrained tokenizer paths
sh egs/svc/AutoregressiveTransformer/ar_synthesis.sh
```

**4. Flow-matching Transformer** [models/svc/vevosing/README.md:216-238]():
```bash
# Configure: egs/svc/FlowMatchingTransformer/fm_contentstyle.json
# Set pretrained content-style tokenizer path
sh egs/svc/FlowMatchingTransformer/fm_contentstyle.sh
```

**5. Vocoder** [models/svc/vevosing/README.md:240-256]():
```bash
# Configure: egs/vocoder/vocos/emilia_singnet.json
# Set singnet_path to your singing data JSON
sh egs/vocoder/vocos/emilia_singnet.sh
```

**Sources:** [models/svc/vevosing/README.md:99-257]()

---

## Usage Examples

### DualCodec Inference

**Programmatic usage with automatic downloads:**

```python
import dualcodec
import torchaudio

# Load model
model_id = "12hz_v1"  # or "25hz_v1"
dualcodec_model = dualcodec.get_model(model_id)
dualcodec_inference = dualcodec.Inference(
    dualcodec_model=dualcodec_model,
    device="cuda"
)

# Load and resample audio
audio, sr = torchaudio.load("input.wav")
audio = torchaudio.functional.resample(audio, sr, 24000)
audio = audio.reshape(1, 1, -1).to("cuda")

# Encode to discrete codes
semantic_codes, acoustic_codes = dualcodec_inference.encode(
    audio,
    n_quantizers=8  # 1 semantic + 7 acoustic
)
# semantic_codes: [1, 1, T_code]
# acoustic_codes: [1, 7, T_code]

# Decode back to audio
output_audio = dualcodec_inference.decode(
    semantic_codes,
    acoustic_codes
)

# Save output
torchaudio.save("output.wav", output_audio.cpu().squeeze(0), 24000)
```

**Sources:** [models/codec/dualcodec/README.md:44-70]()

---

### Using Vocoders Standalone

Vocoders can be used independently to convert mel-spectrograms to audio:

```python
# Example with BigVGAN vocoder
from models.vocoder.gan.bigvgan import BigVGAN
import torch

# Load pretrained vocoder
vocoder = BigVGAN.from_pretrained("checkpoint_path")
vocoder = vocoder.to("cuda").eval()

# Generate waveform from mel-spectrogram
mel_spec = torch.randn(1, 100, 200).to("cuda")  # [B, n_mels, T]
with torch.no_grad():
    audio = vocoder(mel_spec)  # [B, 1, T_samples]
```

**Sources:** [README.md:94-101]()

---

## Performance Comparison

### Bitrate and Quality Trade-offs

| Codec | Frame Rate | Bitrate | Quality (MOS) | Use Case |
|-------|------------|---------|---------------|----------|
| DualCodec 12hz_v1 | 12.5Hz | ~56 bps (semantic only) | High | Ultra-fast TTS |
| DualCodec 12hz_v1 | 12.5Hz | ~200 bps (8 quantizers) | Very High | High-quality TTS/VC |
| DualCodec 25hz_v1 | 25Hz | ~175 bps (semantic only) | High | Balanced TTS |
| DualCodec 25hz_v1 | 25Hz | ~525 bps (12 quantizers) | Very High | High-quality SVC |
| FACodec | N/A | ~1500 bps | Very High | Attribute-controlled VC |

**Sources:** [models/codec/dualcodec/README.md:36-41]()

---

### Vocoder Inference Speed

Approximate relative speeds (normalized to HiFi-GAN):

| Vocoder | Relative Speed | Real-Time Factor | GPU Memory |
|---------|---------------|------------------|------------|
| MelGAN | 2.0x | >100x | Low |
| HiFi-GAN | 1.0x (baseline) | ~50x | Medium |
| BigVGAN | 0.8x | ~40x | High |
| Vocos | 0.9x | ~45x | High |
| WaveGlow | 0.1x | ~5x | Very High |
| Diffwave | 0.01x | <1x | Medium |
| WaveRNN | 0.3x | ~15x | Low |

*Real-Time Factor: How many times faster than real-time audio duration (higher is better)*

**Sources:** [README.md:94-101]()

---

## Summary

Neural audio codecs and supporting components form the foundation of Amphion's generation pipeline:

1. **Codecs** (DualCodec, FACodec) convert continuous audio to discrete tokens for efficient sequence modeling
2. **Tokenizers** provide multiple granularities of representation (content, content-style, prosody) for controllable generation
3. **Vocoders** synthesize high-quality waveforms from intermediate representations

The modular design allows researchers to:
- Mix and match components (e.g., different vocoders with the same generation model)
- Experiment with different tokenization schemes
- Train custom codecs on domain-specific data
- Optimize for different quality/speed trade-offs

**For next steps:**
- To learn how these components are used in TTS models, see [#3]()
- To understand voice conversion workflows, see [#4]()
- To explore training infrastructure, see [#7]()

**Sources:** [README.md:77-102](), [models/codec/dualcodec/README.md:1-256](), [models/svc/vevosing/README.md:1-289]()

---

# Page: DualCodec

# DualCodec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/codec/dualcodec/README.md](models/codec/dualcodec/README.md)
- [models/codec/dualcodec/dualcodec/model_codec/dac_layers.py](models/codec/dualcodec/dualcodec/model_codec/dac_layers.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_model.py](models/codec/dualcodec/dualcodec/model_codec/dac_model.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py](models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py)
- [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py](models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py)
- [models/codec/dualcodec/pyproject.toml](models/codec/dualcodec/pyproject.toml)
- [models/codec/dualcodec/setup.py](models/codec/dualcodec/setup.py)

</details>



DualCodec is a low-frame-rate (12.5Hz or 25Hz), semantically-enhanced neural audio codec that encodes speech into discrete tokens for efficient speech generation. It separates audio representation into semantic codes (capturing linguistic content) and acoustic codes (capturing acoustic details), enabling flexible generation models that can operate at different levels of granularity.

**Scope**: This page documents the DualCodec architecture, its dual-path encoding/decoding pipeline, quantization mechanisms, and available model variants. For information about using DualCodec in TTS systems, see [VALL-E](#3.2). For information about other neural codecs, see [Vocoders](#6.2). For general tokenization concepts in Vevo models, see [Tokenizers](#6.3).

## Overview

DualCodec addresses two key challenges in neural audio coding: (1) reducing frame rate to enable efficient autoregressive language modeling, and (2) incorporating semantic information from self-supervised learning (SSL) models to improve content representation. The codec achieves 12.5Hz or 25Hz frame rates (compared to typical 50-75Hz in other codecs) while maintaining high reconstruction quality through its dual-path design.

**Available Models**:

| Model ID | Frame Rate | RVQ Quantizers | Semantic Codebook | Acoustic Codebook | Training Data |
|----------|-----------|----------------|-------------------|-------------------|---------------|
| 12hz_v1  | 12.5Hz    | 1-8 (max 8)    | 16384            | 4096              | 100K hours Emilia |
| 25hz_v1  | 25Hz      | 1-12 (max 12)  | 16384            | 1024              | 100K hours Emilia |

Sources: [models/codec/dualcodec/README.md:37-40]()

## Architecture

### High-Level System Architecture

```mermaid
graph TB
    subgraph Input["Input Processing"]
        Audio["Raw Audio<br/>24kHz, mono"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0<br/>Layer 17 features"]
    end
    
    subgraph SemanticPath["Semantic Path"]
        W2VNorm["W2V-BERT Normalization<br/>Mean/Var stats from Emilia"]
        ConvNeXtEnc["ConvNeXt Encoder<br/>convnext_encoder<br/>4-5 layers, dim=768"]
        SemanticVQ["Semantic VQ<br/>semantic_vq<br/>ResidualVectorQuantize<br/>vocab=16384, 1 codebook"]
        ConvNeXtDec["ConvNeXt Decoder<br/>convnext_decoder<br/>Project to latent_dim=1024"]
    end
    
    subgraph AcousticPath["Acoustic Path (DAC)"]
        DACEnc["DAC Encoder<br/>dac.encoder<br/>Strides: [2,4,8,8]<br/>Downsample 256x"]
        Subtract["Subtract Semantic<br/>residual = z - semantic"]
        AcousticVQ["Acoustic VQ<br/>dac.quantizer<br/>ResidualVectorQuantize<br/>7-11 codebooks<br/>vocab=1024/4096"]
        DACDec["DAC Decoder<br/>dac.decoder<br/>Upsample to audio"]
    end
    
    subgraph Output["Output"]
        SemanticCodes["Semantic Codes<br/>[B, 1, T]<br/>First RVQ layer"]
        AcousticCodes["Acoustic Codes<br/>[B, n_q-1, T]<br/>Remaining RVQ layers"]
        ReconAudio["Reconstructed Audio<br/>24kHz waveform"]
    end
    
    Audio --> W2VBERT
    Audio --> DACEnc
    
    W2VBERT --> W2VNorm
    W2VNorm --> ConvNeXtEnc
    ConvNeXtEnc --> SemanticVQ
    SemanticVQ --> ConvNeXtDec
    SemanticVQ --> SemanticCodes
    
    DACEnc --> Subtract
    ConvNeXtDec --> Subtract
    Subtract --> AcousticVQ
    AcousticVQ --> AcousticCodes
    
    SemanticCodes -.Decoding.-> SemanticVQ
    AcousticCodes -.Decoding.-> AcousticVQ
    ConvNeXtDec -.Decoding.-> DACDec
    AcousticVQ -.Decoding.-> DACDec
    DACDec --> ReconAudio
```

**Diagram: DualCodec Dual-Path Architecture**

The architecture consists of two parallel encoding paths that process different aspects of audio:

1. **Semantic Path**: Extracts W2V-BERT features, processes through ConvNeXt layers, and quantizes to semantic codes representing linguistic content
2. **Acoustic Path**: Encodes raw audio through DAC encoder, subtracts semantic representation, and quantizes residual to acoustic codes representing acoustic details

During decoding, semantic codes are dequantized and projected, acoustic codes are dequantized and added to semantic representation, then the combined representation is decoded to waveform.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:30-214]()

### Core Class Structure

```mermaid
graph LR
    subgraph MainModule["DualCodec Module"]
        DualCodec["DualCodec<br/>dualcodec_model.py<br/>Main codec wrapper"]
    end
    
    subgraph SemanticComponents["Semantic Components"]
        ConvNeXtBlock["ConvNeXtBlock<br/>cnn.py<br/>ConvNeXt transformer block"]
        SemanticRVQ["ResidualVectorQuantize<br/>semantic_vq<br/>1 codebook"]
    end
    
    subgraph AcousticComponents["Acoustic Components (DAC)"]
        DAC["DAC<br/>dac_model.py<br/>Acoustic encoder/decoder"]
        Encoder["Encoder<br/>EncoderBlock chain<br/>Downsample audio"]
        Decoder["Decoder<br/>DecoderBlock chain<br/>Upsample to audio"]
        AcousticRVQ["ResidualVectorQuantize<br/>dac.quantizer<br/>n_codebooks-1"]
    end
    
    subgraph Quantization["Quantization Modules"]
        RVQ["ResidualVectorQuantize<br/>dac_quantize.py<br/>Cascade VQ layers"]
        VQ["VectorQuantize<br/>dac_quantize.py<br/>Single VQ layer"]
    end
    
    DualCodec --> ConvNeXtBlock
    DualCodec --> SemanticRVQ
    DualCodec --> DAC
    
    DAC --> Encoder
    DAC --> Decoder
    DAC --> AcousticRVQ
    
    SemanticRVQ --> RVQ
    AcousticRVQ --> RVQ
    RVQ --> VQ
```

**Diagram: DualCodec Class Hierarchy**

The `DualCodec` class in [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:30-214]() wraps the `DAC` acoustic codec and adds semantic encoding layers. The `DAC` class in [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:172-413]() provides the acoustic encoder/decoder. Both semantic and acoustic paths use `ResidualVectorQuantize` from [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]() for vector quantization.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:30-52](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:172-223]()

## Encoding Pipeline

### Semantic Encoding

The semantic encoding path processes W2V-BERT features to extract high-level linguistic content:

```mermaid
graph LR
    W2V["W2V-BERT Features<br/>[B, 1024, T*2]<br/>Layer 17 output"] --> Norm["Normalize<br/>mean/var from Emilia"]
    Norm --> ConvEnc["convnext_encoder<br/>WNConv1d 1024→768<br/>+ 4 ConvNeXtBlock"]
    ConvEnc --> SemLatent["Semantic Latent<br/>[B, 768, T]"]
    SemLatent --> InProj["in_proj<br/>WNConv1d 768→8"]
    InProj --> L2Norm["L2 Normalize"]
    L2Norm --> Codebook["Codebook Lookup<br/>16384 entries<br/>Nearest neighbor"]
    Codebook --> OutProj["out_proj<br/>WNConv1d 8→768"]
    OutProj --> SemQuant["Quantized Semantic<br/>[B, 768, T]"]
    SemQuant --> ConvDec["convnext_decoder<br/>4 ConvNeXtBlock<br/>+ WNConv1d 768→1024"]
    ConvDec --> SemRepr["Semantic Representation<br/>[B, 1024, T]<br/>For subtraction"]
    
    Codebook --> Codes["Semantic Codes<br/>[B, 1, T]<br/>Indices 0-16383"]
```

**Diagram: Semantic Encoding Data Flow**

The semantic path uses a ConvNeXt encoder to process W2V-BERT features, followed by vector quantization with a 16384-entry codebook. The quantized representation is decoded through ConvNeXt layers to produce a 1024-dimensional semantic representation that will be subtracted from the acoustic encoding.

**Key Methods**:
- `DualCodec.semantic_quantize()` [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:108-119](): Encodes semantic features to discrete codes
- `VectorQuantize.forward()` [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:44-80](): Performs single-layer vector quantization with straight-through gradient estimator

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:71-104](), [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:35-80]()

### Acoustic Encoding

The acoustic encoding path captures acoustic details in the residual after semantic subtraction:

```mermaid
graph LR
    Audio["Raw Audio<br/>[B, 1, T_audio]<br/>24kHz"] --> Preprocess["Preprocess<br/>Pad to hop_length"]
    Preprocess --> DACEnc["DAC Encoder<br/>WNConv1d 1→64<br/>+ EncoderBlocks"]
    DACEnc --> Latent["Acoustic Latent<br/>[B, 1024, T]<br/>256x downsampled"]
    
    SemRepr["Semantic Representation<br/>[B, 1024, T]"] --> Sub["Subtract"]
    Latent --> Sub
    
    Sub --> Residual["Residual<br/>[B, 1024, T]"]
    Residual --> RVQ["ResidualVectorQuantize<br/>Cascade 7-11 layers"]
    
    RVQ --> Q1["Quantizer 1<br/>vocab=1024/4096"]
    Q1 --> Q2["Quantizer 2"]
    Q2 --> Qdots["..."]
    Qdots --> Qn["Quantizer n-1"]
    
    Qn --> AcousticCodes["Acoustic Codes<br/>[B, n-1, T]<br/>Stacked indices"]
```

**Diagram: Acoustic Encoding with Residual Quantization**

The DAC encoder downsamples audio 256x (product of strides [2,4,8,8]). The semantic representation is subtracted to form a residual, which is then quantized through a cascade of vector quantizers. Each quantizer quantizes the residual from previous layers, progressively refining the representation.

**Key Configuration**:
- **12hz_v1**: 8 total quantizers (1 semantic + 7 acoustic), acoustic codebook size = 4096
- **25hz_v1**: 12 total quantizers (1 semantic + 11 acoustic), acoustic codebook size = 1024

Sources: [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:89-116](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:262-313]()

### Encode Method API

```mermaid
graph TB
    EncodeAPI["DualCodec.encode()<br/>dualcodec_model.py:121-150"]
    
    Input1["audio_data: [B,1,T_audio]"]
    Input2["semantic_repr: [B,1024,T*2]<br/>W2V-BERT features"]
    Input3["num_quantizers: int<br/>Total quantizers to use"]
    
    Step1["1. Semantic Encoding<br/>convnext_encoder<br/>+ semantic_vq"]
    Step2["2. Check if num_quantizers==1<br/>Return only semantic codes"]
    Step3["3. Acoustic Encoding<br/>dac.encode()<br/>n_quantizers = num_quantizers-1"]
    
    Output1["semantic_codes: [B,1,T]"]
    Output2["acoustic_codes: [B,n-1,T] or None"]
    
    Input1 --> EncodeAPI
    Input2 --> EncodeAPI
    Input3 --> EncodeAPI
    
    EncodeAPI --> Step1
    Step1 --> Step2
    Step2 --> Step3
    
    Step2 -->|num_quantizers==1| Output1
    Step3 --> Output1
    Step3 --> Output2
```

**Diagram: DualCodec.encode() Method Flow**

The `encode()` method in [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:121-150]() orchestrates the encoding process. It first encodes semantic codes, then optionally encodes acoustic codes if `num_quantizers > 1`. The semantic representation is passed to `dac.encode()` via the `subtracted_latent` parameter.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:121-150]()

## Decoding Pipeline

### Decode Method

```mermaid
graph TB
    DecodeAPI["DualCodec.decode_from_codes()<br/>dualcodec_model.py:152-160"]
    
    Input1["semantic_codes: [B,1,T]<br/>Indices 0-16383"]
    Input2["acoustic_codes: [B,n-1,T] or None<br/>Indices 0-1023 or 0-4095"]
    
    Step1["1. Semantic Dequantization<br/>semantic_vq.from_codes()<br/>Lookup + out_proj"]
    Step2["2. ConvNeXt Decode<br/>convnext_decoder<br/>Project to 1024-dim"]
    Step3["3. Acoustic Dequantization<br/>dac.quantizer.from_codes()<br/>Sum all RVQ layers"]
    Step4["4. Add Representations<br/>z = acoustic + semantic"]
    Step5["5. DAC Decode<br/>dac.decoder<br/>Upsample to audio"]
    
    Output["audio: [B,1,T_audio]<br/>24kHz waveform"]
    
    Input1 --> DecodeAPI
    Input2 --> DecodeAPI
    
    DecodeAPI --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Output
```

**Diagram: DualCodec Decoding Process**

Decoding reconstructs audio from discrete codes. The semantic codes are dequantized and decoded to form the base representation. Acoustic codes (if present) are dequantized and added to the semantic representation. The combined representation is then decoded through the DAC decoder to produce the final waveform.

**Key Method**: `decode_from_codes()` in [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:152-160]() handles the complete decoding pipeline.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:152-160](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:315-323]()

## Residual Vector Quantization (RVQ)

### ResidualVectorQuantize Implementation

DualCodec uses cascaded vector quantization where each layer quantizes the residual from previous layers:

```mermaid
graph TB
    Input["Input Latent z<br/>[B, D, T]"]
    
    subgraph Layer1["RVQ Layer 1 (Semantic or First Acoustic)"]
        VQ1["VectorQuantize 1<br/>in_proj: D→codebook_dim<br/>codebook: vocab entries<br/>out_proj: codebook_dim→D"]
        Res1["Residual 1<br/>r1 = z - z_q1"]
        Code1["Code 1: [B,T]<br/>Indices"]
    end
    
    subgraph Layer2["RVQ Layer 2"]
        VQ2["VectorQuantize 2"]
        Res2["Residual 2<br/>r2 = r1 - z_q2"]
        Code2["Code 2: [B,T]"]
    end
    
    subgraph LayerN["RVQ Layer N"]
        VQN["VectorQuantize N"]
        ResN["Residual N<br/>rn = r(n-1) - z_qn"]
        CodeN["Code N: [B,T]"]
    end
    
    Output["Stacked Codes<br/>[B, N, T]<br/>N quantizers"]
    Recon["Reconstruction<br/>z_q = Σ z_qi"]
    
    Input --> VQ1
    VQ1 --> Res1
    VQ1 --> Code1
    Res1 --> VQ2
    VQ2 --> Res2
    VQ2 --> Code2
    Res2 --> VQN
    VQN --> ResN
    VQN --> CodeN
    
    Code1 --> Output
    Code2 --> Output
    CodeN --> Output
    
    VQ1 -.Sum.-> Recon
    VQ2 -.Sum.-> Recon
    VQN -.Sum.-> Recon
```

**Diagram: Residual Vector Quantization Layer Cascade**

The `ResidualVectorQuantize` class in [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]() implements cascaded quantization. Each `VectorQuantize` layer [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:23-104]() performs:
1. Project input to low-dimensional space (`in_proj`)
2. L2-normalize and find nearest codebook entry
3. Project back to original space (`out_proj`)
4. Compute commitment and codebook losses

The residual at each layer becomes input to the next layer.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-240]()

### Quantizer Dropout

During training, quantizer dropout randomly reduces the number of active quantizers:

```mermaid
graph LR
    Training["Training Mode<br/>self.training=True"]
    
    Dropout["Quantizer Dropout<br/>quantizer_dropout rate"]
    
    NumQ["n_quantizers per sample<br/>Random 1 to n_codebooks"]
    
    Mask["Create Mask<br/>mask = (i < n_quantizers)"]
    
    Apply["Apply to each layer<br/>z_q += z_qi * mask<br/>loss += loss_i * mask"]
    
    Training --> Dropout
    Dropout --> NumQ
    NumQ --> Mask
    Mask --> Apply
```

**Diagram: Quantizer Dropout Mechanism**

During training, the `ResidualVectorQuantize.forward()` method [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:164-240]() randomly selects the number of quantizers per sample. This enables the model to learn robust representations at different quantization levels. At inference, a fixed `n_quantizers` is used.

**Configuration**: Set `quantizer_dropout` in the `ResidualVectorQuantize` constructor. Default is `False` for semantic VQ and `True` for acoustic VQ during training.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:203-211]()

## Encoder/Decoder Architecture

### DAC Encoder Structure

```mermaid
graph LR
    Input["Audio [B,1,T]"] --> Conv1["WNConv1d<br/>1→64, k=7"]
    
    Conv1 --> EB1["EncoderBlock<br/>64→128, stride=2"]
    EB1 --> EB2["EncoderBlock<br/>128→256, stride=4"]
    EB2 --> EB3["EncoderBlock<br/>256→512, stride=8"]
    EB3 --> EB4["EncoderBlock<br/>512→1024, stride=8"]
    
    EB4 --> Snake["Snake1d(1024)"]
    Snake --> ConvOut["WNConv1d<br/>1024→latent_dim"]
    
    ConvOut --> Latent["Latent [B,latent_dim,T/256]<br/>256x downsampled"]
    
    subgraph EncoderBlock["EncoderBlock Structure"]
        RU1["ResidualUnit<br/>dilation=1"]
        RU2["ResidualUnit<br/>dilation=3"]
        RU3["ResidualUnit<br/>dilation=9"]
        SnakeEB["Snake1d"]
        DownConv["WNConv1d<br/>Downsample"]
        
        RU1 --> RU2
        RU2 --> RU3
        RU3 --> SnakeEB
        SnakeEB --> DownConv
    end
```

**Diagram: DAC Encoder Architecture**

The `Encoder` class [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:89-116]() progressively downsamples audio through `EncoderBlock` modules [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:68-86](). Each block contains three `ResidualUnit` layers [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:49-65]() with increasing dilation (1, 3, 9) followed by downsampling convolution. The stride configuration [2,4,8,8] results in 256x total downsampling.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:89-116](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:68-86]()

### DAC Decoder Structure

```mermaid
graph LR
    Latent["Latent [B,latent_dim,T]"] --> ConvIn["WNConv1d<br/>latent_dim→1536"]
    
    ConvIn --> DB1["DecoderBlock<br/>1536→768, stride=8"]
    DB1 --> DB2["DecoderBlock<br/>768→384, stride=8"]
    DB2 --> DB3["DecoderBlock<br/>384→192, stride=4"]
    DB3 --> DB4["DecoderBlock<br/>192→96, stride=2"]
    
    DB4 --> SnakeDec["Snake1d(96)"]
    SnakeDec --> ConvOut["WNConv1d<br/>96→1, k=7"]
    ConvOut --> Tanh["Tanh()"]
    
    Tanh --> Audio["Audio [B,1,T*256]<br/>256x upsampled"]
    
    subgraph DecoderBlock["DecoderBlock Structure"]
        SnakeDB["Snake1d"]
        UpConv["WNConvTranspose1d<br/>Upsample"]
        RU1Dec["ResidualUnit<br/>dilation=1"]
        RU2Dec["ResidualUnit<br/>dilation=3"]
        RU3Dec["ResidualUnit<br/>dilation=9"]
        
        SnakeDB --> UpConv
        UpConv --> RU1Dec
        RU1Dec --> RU2Dec
        RU2Dec --> RU3Dec
    end
```

**Diagram: DAC Decoder Architecture**

The `Decoder` class [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:140-169]() mirrors the encoder structure with transposed convolutions. Each `DecoderBlock` [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:119-137]() upsamples through `WNConvTranspose1d` followed by three `ResidualUnit` layers. The decoder rates [8,8,4,2] match the encoder strides in reverse order.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:140-169](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:119-137]()

### ConvNeXt Blocks

The semantic path uses ConvNeXt blocks for feature transformation:

```mermaid
graph TB
    Input["Input [B,D,T]"] --> DWConv["Depthwise Conv<br/>kernel_size=7<br/>padding=3"]
    DWConv --> Norm["LayerNorm"]
    Norm --> Linear1["Linear<br/>D → intermediate_dim"]
    Linear1 --> GELU["GELU Activation"]
    GELU --> Linear2["Linear<br/>intermediate_dim → D"]
    Linear2 --> Scale["Scale & Shift<br/>Learnable gamma/beta"]
    Scale --> Add["Add Residual"]
    Input --> Add
    Add --> Output["Output [B,D,T]"]
```

**Diagram: ConvNeXt Block Structure**

The `ConvNeXtBlock` in [models/codec/dualcodec/dualcodec/model_codec/cnn.py]() implements the ConvNeXt architecture with depthwise convolution, layer normalization, and inverted bottleneck MLP. DualCodec uses 4-5 ConvNeXt blocks in both the semantic encoder and decoder with `dim=768` and `intermediate_dim=2048`.

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:71-104]()

## Training and Loss Functions

### Forward Pass and Loss Computation

```mermaid
graph TB
    Forward["DualCodec.forward()<br/>dualcodec_model.py:162-214"]
    
    Inputs["audio_data: [B,1,T]<br/>semantic_repr: [B,1024,T*2]<br/>n_quantizers: int"]
    
    Semantic["Semantic Path<br/>convnext_encoder<br/>+ semantic_vq"]
    
    Acoustic["Acoustic Path<br/>dac.forward()<br/>with subtracted_latent"]
    
    SemLoss["Semantic Losses<br/>commitment_loss<br/>codebook_loss"]
    
    AcousticLoss["Acoustic Losses<br/>commitment_loss<br/>codebook_loss<br/>reconstruction: x"]
    
    Bypass["Bypass Quantize<br/>Random bypass_quantize_rate<br/>z=0 if bypassed"]
    
    Outputs["acoustic_edict<br/>semantic_edict"]
    
    Inputs --> Forward
    Forward --> Semantic
    Forward --> Acoustic
    
    Semantic --> SemLoss
    Acoustic --> Bypass
    Bypass --> AcousticLoss
    
    SemLoss --> Outputs
    AcousticLoss --> Outputs
```

**Diagram: Training Forward Pass**

During training, the `forward()` method [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:162-214]() computes both paths and returns two `edict` objects with losses:
- **Commitment loss**: MSE between input and quantized output (train encoder)
- **Codebook loss**: MSE between codebook entry and input (update codebook)
- **Bypass quantization**: Randomly sets acoustic codes to zero with probability `bypass_quantize_rate=0.125` to improve robustness

**Key Parameters**:
- `n_quantizers`: Total quantizers to use (1 for semantic-only)
- `bypass_quantize_rate`: Probability of bypassing acoustic quantization
- `possibly_no_quantizer`: Allow training with zero acoustic quantizers

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:162-214](), [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:71-72]()

## Model Configurations

### Constructor Parameters

The `DualCodec` class constructor [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:31-51]() accepts the following configuration parameters:

| Parameter | Type | Description | 12hz_v1 | 25hz_v1 |
|-----------|------|-------------|---------|---------|
| `encoder_dim` | int | Initial DAC encoder dimension | 64 | 64 |
| `encoder_rates` | List[int] | DAC encoder strides | [2,4,8,8] | [2,4,8,8] |
| `latent_dim` | int | DAC latent dimension | 1024 | 1024 |
| `decoder_dim` | int | Initial DAC decoder dimension | 1536 | 1536 |
| `decoder_rates` | List[int] | DAC decoder strides | [8,8,4,2] | [8,8,4,2] |
| `n_codebooks` | int | Total RVQ codebooks (including semantic) | 8 | 12 |
| `codebook_size` | int | Acoustic codebook vocabulary | 4096 | 1024 |
| `semantic_codebook_size` | int | Semantic codebook vocabulary | 16384 | 16384 |
| `codebook_dim` | Union[int,list] | Acoustic codebook dimension | 8 | 8 |
| `semantic_codebook_dim` | int | Semantic codebook dimension | 8 | 8 |
| `quantizer_dropout` | bool | Enable quantizer dropout | False | False |
| `sample_rate` | int | Target sample rate | 24000 | 24000 |
| `convnext_dim` | int | ConvNeXt hidden dimension | 768 | 768 |
| `convnext_layers` | int | Number of ConvNeXt blocks | 4 | 5 |
| `semantic_downsample_factor` | int | Semantic frame rate reduction | 2 | 1 |

**Frame Rate Calculation**:
- Base rate: `sample_rate / np.prod(encoder_rates)` = 24000 / 256 = 93.75 Hz
- After semantic downsampling: 93.75 / 2 = **46.875 Hz** → downsampled to **12.5 Hz** by W2V-BERT processing
- For 25hz_v1: No additional downsampling, W2V-BERT processing results in **25 Hz**

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:31-106]()

## Usage Examples

### Encoding Audio

```python
# Initialize model
dualcodec_model = DualCodec(
    n_codebooks=8,
    codebook_size=4096,
    semantic_codebook_size=16384,
    convnext_layers=4
)
dualcodec_model.eval()

# Prepare inputs
audio = torch.randn(1, 1, 24000)  # 1 second at 24kHz
semantic_repr = w2v_bert_extract(audio)  # [1, 1024, T*2]

# Encode with all quantizers
semantic_codes, acoustic_codes = dualcodec_model.encode(
    audio, 
    num_quantizers=8,
    semantic_repr=semantic_repr
)
# semantic_codes: [1, 1, T]
# acoustic_codes: [1, 7, T]

# Encode semantic only
semantic_codes_only, _ = dualcodec_model.encode(
    audio,
    num_quantizers=1,
    semantic_repr=semantic_repr
)
```

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:121-150]()

### Decoding from Codes

```python
# Decode from all codes
reconstructed_audio = dualcodec_model.decode_from_codes(
    semantic_codes=semantic_codes,
    acoustic_codes=acoustic_codes
)
# reconstructed_audio: [1, 1, 24000]

# Decode from semantic codes only (lower quality)
semantic_only_audio = dualcodec_model.decode_from_codes(
    semantic_codes=semantic_codes_only,
    acoustic_codes=None
)
```

Sources: [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:152-160]()

### Variable Quantizer Usage

DualCodec supports flexible quantizer configurations:

```python
# Use different numbers of quantizers for different samples
for n_q in [1, 2, 4, 8]:
    semantic, acoustic = dualcodec_model.encode(
        audio, 
        num_quantizers=n_q,
        semantic_repr=semantic_repr
    )
    # semantic: [1, 1, T] (always)
    # acoustic: [1, n_q-1, T] or None if n_q==1
    
    reconstructed = dualcodec_model.decode_from_codes(semantic, acoustic)
```

**Quality Trade-offs**:
- `n_quantizers=1`: Semantic only, lowest bitrate (~0.15 kbps @ 12.5Hz), preserves content
- `n_quantizers=2-3`: Basic acoustic details, suitable for intelligibility
- `n_quantizers=4-6`: Good quality for most applications
- `n_quantizers=8 (12hz) or 12 (25hz)`: Full quality reconstruction

Sources: [models/codec/dualcodec/README.md:37-40]()

## Integration with Generation Models

DualCodec tokens are designed for use in various generation models:

### VALL-E Integration

VALL-E uses DualCodec codes for zero-shot TTS:
1. **AR stage**: Generates semantic codes from phonemes
2. **NAR stage**: Generates acoustic codes conditioned on semantic codes

See [VALL-E](#3.2) for details on VALL-E's integration with DualCodec.

### Two-Stage Generation Pattern

```mermaid
graph LR
    Text["Text/Phonemes"] --> T2S["Text-to-Semantic<br/>AR Transformer<br/>Predicts semantic codes"]
    T2S --> SemCodes["Semantic Codes<br/>[B,1,T]"]
    
    SemCodes --> S2A["Semantic-to-Acoustic<br/>Flow-matching or NAR<br/>Predicts acoustic codes"]
    PromptAudio["Prompt Audio"] --> S2A
    
    S2A --> AcCodes["Acoustic Codes<br/>[B,n-1,T]"]
    
    SemCodes --> Decode["DualCodec.decode_from_codes()"]
    AcCodes --> Decode
    
    Decode --> Audio["Generated Audio"]
```

**Diagram: DualCodec in Two-Stage Generation**

DualCodec's semantic-acoustic separation enables efficient two-stage generation:
- Stage 1 models high-level content at low frame rate (semantic)
- Stage 2 adds acoustic details conditioned on semantic representation

This pattern is used in VALL-E, MaskGCT, and other modern TTS systems.

Sources: [models/codec/dualcodec/README.md:125-159]()

## File Structure

```
models/codec/dualcodec/
├── dualcodec/
│   ├── model_codec/
│   │   ├── dualcodec_model.py    # Main DualCodec class
│   │   ├── dac_model.py           # DAC acoustic encoder/decoder
│   │   ├── dac_quantize.py        # RVQ implementation
│   │   ├── dac_layers.py          # Snake1d, WNConv1d utilities
│   │   └── cnn.py                 # ConvNeXt blocks
│   ├── infer/
│   │   ├── valle/                 # VALL-E inference
│   │   └── voicebox/              # Voicebox inference
│   └── app.py                     # Gradio interface
├── README.md                      # Documentation and usage
├── pyproject.toml                 # Package configuration
└── setup.py                       # Setup script
```

Sources: [models/codec/dualcodec/README.md:1-256]()

---

# Page: Vocoders

# Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/tts/preprocess.py](bins/tts/preprocess.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/base/tts_dataset.py](models/tts/base/tts_dataset.py)
- [models/vocoders/gan/generator/apnet.py](models/vocoders/gan/generator/apnet.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)
- [processors/acoustic_extractor.py](processors/acoustic_extractor.py)
- [utils/io.py](utils/io.py)

</details>



Vocoders convert intermediate acoustic representations (typically mel-spectrograms) into high-quality audio waveforms. In Amphion, vocoders serve as the final synthesis stage for all generation tasks including TTS, VC, SVC, AC, and TTA. The toolkit provides implementations of multiple vocoder architectures optimized for different quality-speed trade-offs.

For neural audio codecs that compress audio into discrete tokens, see [DualCodec](#6.1). For semantic and prosody tokenizers used in language modeling approaches, see [Tokenizers](#6.3).

## Vocoder Pipeline Overview

The following diagram illustrates how vocoders fit into the audio generation pipeline:

```mermaid
graph LR
    subgraph Generation["Generation Models"]
        TTS["TTS Models<br/>FastSpeech2, VITS, VALL-E<br/>MaskGCT, Vevo-TTS"]
        VC["VC Models<br/>Vevo-Timbre, Vevo-Voice<br/>FACodec, Noro"]
        SVC["SVC Models<br/>DiffComoSVC, Vevo1.5<br/>MultipleContentsSVC"]
        AC["AC Models<br/>Vevo-Style"]
        TTA["TTA Models<br/>AudioLDM-style"]
    end
    
    subgraph Intermediate["Intermediate Representations"]
        Mel["Mel-Spectrogram<br/>n_mels x T frames<br/>80-100 mel bins"]
        Linear["Linear Spectrogram<br/>n_fft//2+1 x T"]
        Tokens["Acoustic Tokens<br/>DualCodec RVQ codes"]
    end
    
    subgraph Vocoders["Vocoder Layer"]
        GAN["GAN-based<br/>HiFi-GAN, BigVGAN<br/>NSF-HiFiGAN, APNet"]
        Flow["Flow-based<br/>WaveGlow"]
        Diff["Diffusion-based<br/>Diffwave"]
        AR["Autoregressive<br/>WaveNet, WaveRNN"]
    end
    
    Audio["Audio Waveform<br/>sample_rate Hz<br/>16-bit PCM"]
    
    TTS --> Mel
    VC --> Mel
    SVC --> Mel
    AC --> Mel
    TTA --> Mel
    
    TTS -.->|some models| Linear
    TTS -.->|VITS only| Audio
    
    Mel --> GAN
    Mel --> Flow
    Mel --> Diff
    Linear --> AR
    Tokens -.->|via codec decoder| Mel
    
    GAN --> Audio
    Flow --> Audio
    Diff --> Audio
    AR --> Audio
```

**Purpose**: Shows the unified vocoder layer that converts intermediate representations from various generation models into final audio waveforms.

Sources: [README.md:94-102](), [models/svc/vevosing/README.md:26]()

## Supported Vocoder Architectures

Amphion supports four major vocoder architecture families, each with distinct characteristics:

| Architecture Type | Models | Inference Speed | Quality | Memory | Use Cases |
|------------------|--------|----------------|---------|--------|-----------|
| **GAN-based** | HiFi-GAN, BigVGAN, NSF-HiFiGAN, MelGAN, APNet | Fast (real-time+) | High | Low | General-purpose, production deployment |
| **Flow-based** | WaveGlow | Medium | High | Medium | High-quality synthesis when speed is not critical |
| **Diffusion-based** | Diffwave | Slow | Very High | High | Research, highest quality requirements |
| **Autoregressive** | WaveNet, WaveRNN | Very Slow | High | Medium | Legacy, specific applications |

Sources: [README.md:96-101]()

### GAN-based Vocoders

GAN-based vocoders use adversarial training to generate audio. They offer the best speed-quality trade-off for production use.

```mermaid
graph TB
    subgraph HiFiGAN["HiFi-GAN Architecture"]
        HiFiGen["Generator<br/>models/vocoders/gan/generator/hifigan.py"]
        HiFiDisc["Multi-Period Discriminator<br/>Multi-Scale Discriminator"]
    end
    
    subgraph BigVGAN["BigVGAN Architecture"]
        BigGen["Generator with Anti-Aliasing<br/>models/vocoders/gan/generator/bigvgan.py"]
        BigDisc["Multi-Period Discriminator<br/>Multi-Resolution Discriminator"]
    end
    
    subgraph NSF["NSF-HiFiGAN Architecture"]
        NSFGen["Generator + NSF Module<br/>models/vocoders/gan/generator/nsfhifigan.py"]
        NSFDisc["Multi-Period Discriminator"]
        NSFTheory["Source-Filter Theory<br/>Harmonic + Noise Components"]
    end
    
    subgraph APNet["APNet Architecture"]
        APGen["Amplitude Spectrum Prediction<br/>Phase Spectrum Prediction<br/>models/vocoders/gan/generator/apnet.py"]
        ISTFT["ISTFT Module<br/>Complex Spectrogram -> Audio"]
    end
    
    Mel["Mel-Spectrogram Input<br/>[B, n_mels, T]"]
    
    Mel --> HiFiGen
    Mel --> BigGen
    Mel --> NSFGen
    Mel --> APGen
    
    HiFiGen --> HiFiDisc
    BigGen --> BigDisc
    NSFGen --> NSFDisc
    APGen --> ISTFT
    
    NSFTheory -.->|informs| NSFGen
    
    HiFiDisc --> Audio1["Audio Output"]
    BigDisc --> Audio2["Audio Output"]
    NSFDisc --> Audio3["Audio Output"]
    ISTFT --> Audio4["Audio Output"]
```

**Purpose**: Maps GAN-based vocoder variants to their implementation files and architectural components.

**HiFi-GAN** is the most widely-used vocoder in Amphion due to its excellent balance of quality and speed. The generator uses transposed convolutions for upsampling with multi-receptive field fusion (MRF) modules. Training employs multi-period and multi-scale discriminators.

**BigVGAN** extends HiFi-GAN with anti-aliased activation functions and larger models (up to 112M parameters). It provides superior audio quality, particularly for high sample rates (44.1kHz/48kHz).

**NSF-HiFiGAN** incorporates source-filter theory by explicitly modeling harmonic and noise components. This makes it particularly effective for singing voice synthesis and voice conversion tasks where pitch control is important.

**APNet** uniquely predicts amplitude and phase spectra separately, then uses ISTFT to reconstruct audio. This two-stream approach provides fine-grained control over spectral characteristics. The implementation includes custom ISTFT padding to handle edge cases.

Sources: [README.md:96-97](), [models/vocoders/gan/generator/apnet.py:1-400]()

#### APNet Implementation Details

The APNet vocoder ([models/vocoders/gan/generator/apnet.py]()) implements parallel amplitude and phase prediction:

```mermaid
graph LR
    Input["Mel-Spectrogram<br/>[B, n_mels, T]"]
    
    subgraph ASP["Amplitude Spectrum Path"]
        ASPConv["ASP_input_conv<br/>Conv1d"]
        ASPRes["ASP_ResNet<br/>Multiple ASPResBlock"]
        ASPOut["ASP_output_conv<br/>-> [B, n_fft//2+1, T]"]
    end
    
    subgraph PSP["Phase Spectrum Path"]
        PSPConv["PSP_input_conv<br/>Conv1d"]
        PSPRes["PSP_ResNet<br/>Multiple PSPResBlock"]
        PSPR["PSP_output_R_conv<br/>Real component"]
        PSPI["PSP_output_I_conv<br/>Imaginary component"]
        Phase["atan2(I, R)<br/>Phase calculation"]
    end
    
    Combine["Combine Amp & Phase<br/>exp(logamp) * exp(i*phase)"]
    ISTFT["ISTFT Module<br/>n_fft, hop_length, win_length"]
    Output["Audio Waveform<br/>[B, 1, L]"]
    
    Input --> ASPConv
    Input --> PSPConv
    
    ASPConv --> ASPRes
    PSPConv --> PSPRes
    
    ASPRes --> ASPOut
    PSPRes --> PSPR
    PSPRes --> PSPI
    
    PSPR --> Phase
    PSPI --> Phase
    
    ASPOut --> Combine
    Phase --> Combine
    
    Combine --> ISTFT
    ISTFT --> Output
```

**Purpose**: Details the dual-path architecture of APNet showing parallel amplitude and phase spectrum prediction.

The `ISTFT` class ([models/vocoders/gan/generator/apnet.py:16-101]()) provides a custom implementation supporting "same" padding, which is necessary for neural vocoding applications where the NOLA (Nonzero Overlap Add) constraint must be satisfied even at signal edges.

The `ASPResBlock` and `PSPResBlock` ([models/vocoders/gan/generator/apnet.py:108-278]()) use residual connections with multiple dilation rates to capture multi-scale temporal patterns in amplitude and phase, respectively.

Sources: [models/vocoders/gan/generator/apnet.py:16-400]()

### Flow-based Vocoders

**WaveGlow** uses normalizing flows to model the probability distribution of audio waveforms given mel-spectrograms. It is invertible and can generate high-quality audio, but inference is slower than GAN-based methods.

Sources: [README.md:98]()

### Diffusion-based Vocoders

**Diffwave** applies denoising diffusion probabilistic models (DDPM) to vocoding. It iteratively refines Gaussian noise into audio through a learned reverse diffusion process. While computationally expensive, diffusion vocoders can achieve state-of-the-art quality.

Sources: [README.md:99]()

### Autoregressive Vocoders

**WaveNet** and **WaveRNN** generate audio one sample at a time using recurrent or dilated causal convolutions. These models are slow for inference (sampling rate × sequence length operations) but were historically important for demonstrating neural vocoding feasibility.

Sources: [README.md:100]()

## Vocoder Integration with Generation Models

Different generation models produce different intermediate representations that vocoders must handle:

```mermaid
graph TB
    subgraph TTS["TTS Model Outputs"]
        FS2["FastSpeech2<br/>-> Mel-Spectrogram"]
        VITS["VITS<br/>-> Audio (no vocoder)"]
        VALLE["VALL-E<br/>-> Codec Tokens"]
        MaskGCT["MaskGCT<br/>-> Codec Tokens"]
        VevoTTS["Vevo-TTS<br/>-> Mel-Spectrogram"]
    end
    
    subgraph VC["VC Model Outputs"]
        VevoTimbre["Vevo-Timbre<br/>-> Mel-Spectrogram"]
        VevoVoice["Vevo-Voice<br/>-> Mel-Spectrogram"]
        FACodec["FACodec<br/>-> Codec Tokens"]
    end
    
    subgraph SVC["SVC Model Outputs"]
        DiffComo["DiffComoSVC<br/>-> Mel-Spectrogram"]
        Vevo15["Vevo1.5<br/>-> Mel-Spectrogram"]
    end
    
    subgraph VocoderLayer["Vocoder Selection"]
        BigVGAN["BigVGAN<br/>High quality, fast"]
        HiFiGAN["HiFi-GAN<br/>Balanced"]
        Vocos["Vocos<br/>Unified speech+singing<br/>250M params"]
        NSFHiFi["NSF-HiFiGAN<br/>Singing optimized"]
    end
    
    subgraph CodecDec["Codec Decoders"]
        DualDec["DualCodec Decoder<br/>-> Mel-Spectrogram"]
    end
    
    FS2 --> BigVGAN
    FS2 --> HiFiGAN
    
    VITS -.->|no vocoder needed| AudioOut
    
    VALLE --> DualDec
    MaskGCT --> DualDec
    FACodec --> DualDec
    
    DualDec --> BigVGAN
    DualDec --> HiFiGAN
    
    VevoTTS --> Vocos
    VevoTimbre --> Vocos
    VevoVoice --> Vocos
    Vevo15 --> Vocos
    
    DiffComo --> NSFHiFi
    DiffComo --> BigVGAN
    
    BigVGAN --> AudioOut["Final Audio"]
    HiFiGAN --> AudioOut
    Vocos --> AudioOut
    NSFHiFi --> AudioOut
```

**Purpose**: Shows how different generation models route through appropriate vocoders based on task requirements.

**Voco-specific Requirements**: 
- **Vevo models** use the Vocos vocoder trained on Emilia-101k (optionally + SingNet-3k) for unified speech and singing synthesis ([models/svc/vevosing/README.md:26]())
- **Singing Voice models** (SVC) typically prefer NSF-HiFiGAN due to its explicit pitch modeling capability
- **Codec-based models** (VALL-E, MaskGCT) first decode tokens to mel-spectrograms via codec decoders, then apply standard vocoders

Sources: [README.md:60-67](), [models/svc/vevosing/README.md:26]()

## Mel-Spectrogram Extraction for Vocoders

Before training vocoders, mel-spectrograms must be extracted from training audio. Amphion's preprocessing pipeline handles this:

```mermaid
graph LR
    subgraph Input["Raw Audio"]
        WAV["Audio File<br/>.wav, .flac<br/>Variable sample rate"]
    end
    
    subgraph Preprocess["Acoustic Feature Extraction<br/>processors/acoustic_extractor.py"]
        Load["audio.load_audio_torch()<br/>Resample to target SR"]
        STFT["TacotronSTFT<br/>n_fft, hop_size, win_size"]
        MelExtract["extract_mel_features()<br/>n_mel bins, fmin, fmax"]
        Save["save_feature()<br/>processed_dir/mel_dir/*.npy"]
    end
    
    subgraph Stats["Statistics Calculation"]
        MinMax["cal_mel_min_max()<br/>Per-channel min/max"]
        Norm["normalize_mel_channel()<br/>Scale to [-1, 1]"]
    end
    
    subgraph VocoderTraining["Vocoder Training"]
        Dataset["VocoderDataset<br/>Load mel + audio pairs"]
        Trainer["VocoderTrainer<br/>GAN training loop"]
    end
    
    WAV --> Load
    Load --> STFT
    STFT --> MelExtract
    MelExtract --> Save
    
    Save --> MinMax
    MinMax --> Norm
    
    Norm --> Dataset
    Dataset --> Trainer
```

**Purpose**: Maps the mel-spectrogram extraction pipeline from raw audio to vocoder training data.

The extraction process ([processors/acoustic_extractor.py:225-365]()) supports multiple mel extraction modes:
- **"taco"**: Uses `TacotronSTFT` for consistency with Tacotron-style models
- **Standard**: Direct mel-spectrogram computation via librosa-style filters

Key configuration parameters ([processors/acoustic_extractor.py:139-147]()):
- `n_fft`: FFT size (typically 1024 or 2048)
- `hop_size`: Frame shift in samples (typically 256 for 24kHz audio = 10.67ms frames)
- `win_size`: Window size (typically equals `n_fft`)
- `n_mel`: Number of mel bins (80 for TTS, 100 for singing)
- `fmin`/`fmax`: Mel filter bank frequency range

Normalization is critical for vocoder training. Mel-spectrograms are normalized per-channel to [-1, 1] range using dataset statistics ([processors/acoustic_extractor.py:452-543]()):

```python
# Simplified from cal_mel_min_max() and normalize_mel_channel()
mel_min = np.min([np.min(mel, axis=-1) for mel in all_mels], axis=0)  # [n_mels]
mel_max = np.max([np.max(mel, axis=-1) for mel in all_mels], axis=0)  # [n_mels]
mel_normalized = (mel - mel_min) / (mel_max - mel_min + 1e-12) * 2 - 1
```

Sources: [processors/acoustic_extractor.py:225-543](), [bins/tts/preprocess.py:28-51]()

## Vocoder Training Configuration

Vocoder training in Amphion follows a standardized configuration structure. Training scripts are located in `egs/vocoder/`:

| Vocoder | Configuration Path | Training Script | Key Features |
|---------|-------------------|-----------------|--------------|
| HiFi-GAN | `egs/vocoder/gan/hifigan/` | `train.sh` | Multi-period + multi-scale discriminators |
| BigVGAN | `egs/vocoder/gan/bigvgan/` | `train.sh` | Anti-aliased activation, large capacity |
| NSF-HiFiGAN | `egs/vocoder/gan/nsfhifigan/` | `train.sh` | Source-filter modeling for pitch control |
| APNet | `egs/vocoder/gan/apnet/` | `train.sh` | Dual-stream amplitude/phase prediction |
| Vocos | `egs/vocoder/vocos/` | `emilia_singnet.sh` | Unified speech+singing, 250M parameters |

Training typically requires:
1. Preprocessed mel-spectrograms in `processed_dir/{dataset}/mel/`
2. Original audio files for ground truth
3. Dataset metadata in `train.json` and `test.json`
4. Configuration JSON specifying model architecture and training hyperparameters

Example training command:
```bash
cd Amphion
sh egs/vocoder/gan/hifigan/train.sh
```

The vocoder training README provides detailed instructions: `egs/vocoder/README.md`

Sources: [README.md:94-102](), [README.md:169](), [models/svc/vevosing/README.md:240-256]()

## Vocoder Dataset Classes

Amphion provides specialized dataset classes for vocoder training that handle mel-audio pair loading:

```mermaid
graph TB
    subgraph BaseClass["Base Dataset Class"]
        BaseVoc["BaseOfflineDataset<br/>models/base/base_dataset.py"]
    end
    
    subgraph VocDataset["Vocoder Dataset"]
        VocInit["__init__()<br/>Load metadata<br/>Build mel/audio paths"]
        VocGetItem["__getitem__()<br/>Load mel .npy<br/>Load audio .wav<br/>Return paired batch"]
    end
    
    subgraph Collator["Vocoder Collator"]
        VocCollate["__call__()<br/>Pad mel to max_len<br/>Pad audio to max_len<br/>Create attention masks"]
    end
    
    subgraph Loader["DataLoader"]
        PyTorch["torch.utils.data.DataLoader<br/>Batch sampling<br/>Multi-worker loading"]
    end
    
    Config["exp_config.json<br/>Dataset paths<br/>Batch size<br/>num_workers"]
    
    BaseVoc -.->|inherits| VocInit
    
    VocInit --> VocGetItem
    VocGetItem --> VocCollate
    VocCollate --> PyTorch
    
    Config --> VocInit
    Config --> PyTorch
```

**Purpose**: Shows the vocoder dataset loading architecture from configuration to batched data.

The dataset loads mel-spectrograms as NumPy arrays and audio using `torchaudio.load()`. For TTS datasets, the path mapping is defined in `TTSDataset` ([models/tts/base/tts_dataset.py:109-121]()):

```python
if cfg.preprocess.use_mel:
    self.utt2mel_path[utt] = os.path.join(
        cfg.preprocess.processed_dir,
        dataset,
        cfg.preprocess.mel_dir,
        uid + ".npy",
    )
```

Audio loading ([models/tts/base/tts_dataset.py:278-282]()):
```python
if self.cfg.preprocess.use_audio:
    audio, sr = torchaudio.load(self.utt2audio_path[utt])
    audio = audio.cpu().numpy().squeeze()
    single_feature["audio"] = audio
    single_feature["audio_len"] = audio.shape[0]
```

Sources: [models/tts/base/tts_dataset.py:31-393]()

## Multi-Scale Constant-Q Transform Discriminator

Amphion provides an enhanced discriminator for GAN-based vocoders based on the ICASSP 2024 paper. This discriminator can be integrated into any GAN vocoder architecture during training to improve quality without affecting inference speed or memory:

```mermaid
graph TB
    subgraph Training["Training Phase"]
        Gen["Generator<br/>Mel -> Audio"]
        MPD["Multi-Period Discriminator<br/>Standard component"]
        MSD["Multi-Scale Discriminator<br/>Standard component"]
        MSCQTD["Multi-Scale Constant-Q Transform Discriminator<br/>TFR-enhanced, ICASSP 2024"]
        
        GenAudio["Generated Audio"]
        RealAudio["Ground Truth Audio"]
        
        AdvLoss["Adversarial Loss"]
        FeatLoss["Feature Matching Loss"]
    end
    
    subgraph Inference["Inference Phase"]
        GenInfer["Generator Only<br/>No discriminator overhead"]
        FastInfer["Same speed/memory<br/>as baseline"]
    end
    
    Gen --> GenAudio
    GenAudio --> MPD
    GenAudio --> MSD
    GenAudio --> MSCQTD
    
    RealAudio --> MPD
    RealAudio --> MSD
    RealAudio --> MSCQTD
    
    MPD --> AdvLoss
    MSD --> AdvLoss
    MSCQTD --> AdvLoss
    
    MPD --> FeatLoss
    MSD --> FeatLoss
    MSCQTD --> FeatLoss
    
    AdvLoss -.->|backprop| Gen
    FeatLoss -.->|backprop| Gen
    
    Gen -.->|after training| GenInfer
    GenInfer --> FastInfer
```

**Purpose**: Illustrates how the enhanced discriminator improves training quality without affecting inference performance.

The implementation is available at `egs/vocoder/gan/tfr_enhanced_hifigan/` and can be applied to any GAN vocoder by modifying the discriminator configuration during training.

Sources: [README.md:101]()

## Summary

Amphion's vocoder ecosystem provides:

1. **Multiple Architecture Families**: GAN-based (fast, high quality), flow-based (high quality), diffusion-based (highest quality), and autoregressive (legacy)

2. **Task-Specific Optimization**: 
   - General TTS: HiFi-GAN, BigVGAN
   - Singing Voice: NSF-HiFiGAN, Vocos
   - Unified Speech+Singing: Vocos (Vevo models)

3. **Complete Training Pipeline**: From mel extraction ([processors/acoustic_extractor.py]()) to model training ([egs/vocoder/]())

4. **Production-Ready Implementations**: All vocoders include pretrained checkpoints and are integrated with the generation model inference pipelines

5. **Research Extensions**: Multi-Scale Constant-Q Transform Discriminator for enhanced GAN training quality

The unified vocoder interface allows generation models to easily swap vocoders by changing configuration, enabling rapid experimentation with different quality-speed trade-offs.

Sources: [README.md:94-102](), [models/vocoders/gan/generator/apnet.py](), [processors/acoustic_extractor.py](), [models/svc/vevosing/README.md]()

---

# Page: Tokenizers

# Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This page documents the neural audio tokenizers used throughout Amphion for converting continuous audio representations into discrete tokens. These tokenizers enable efficient language model-based generation by transforming speech and singing voice into quantized codes at various granularities. This page covers the **Content Tokenizer** (vocab=32), **Content-Style Tokenizer** (vocab=8192/16384), and **Prosody Tokenizer** (vocab=512) used in the Vevo model family, as well as semantic tokenization approaches using W2V-BERT features.

For the complete DualCodec neural audio codec system which includes both semantic and acoustic tokenization, see [DualCodec](#6.1). For waveform generation from tokenized representations, see [Vocoders](#6.2).

## Tokenizer Architecture Overview

Amphion implements multiple tokenizers operating at different levels of the speech representation hierarchy. The following diagram illustrates how these tokenizers relate to each other and to the generation pipeline:

```mermaid
graph TB
    subgraph Input["Audio Input"]
        RawAudio["Raw Audio Waveform<br/>16kHz or 24kHz"]
    end
    
    subgraph PretrainedFeatures["Pretrained Feature Extractors"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0<br/>Layer 17 features"]
        Whisper["Whisper<br/>whisper-large-v2<br/>Content features"]
    end
    
    subgraph VevoTokenizers["Vevo Tokenizers (for VC/TTS)"]
        ContentTok["Content Tokenizer<br/>Vocab: 32<br/>Frame rate: 12.5Hz<br/>Codebook dim: 8<br/>56.25 bps"]
        ContentStyleTok["Content-Style Tokenizer<br/>Vocab: 8192<br/>Frame rate: 12.5Hz<br/>Codebook dim: 8<br/>162.5 bps"]
    end
    
    subgraph Vevo15Tokenizers["Vevo1.5 Tokenizers (for Speech+Singing)"]
        ProsodyTok["Prosody Tokenizer<br/>Vocab: 512<br/>Frame rate: 6.25Hz<br/>Codebook dim: 8<br/>56.25 bps"]
        ContentStyleTok15["Content-Style Tokenizer<br/>Vocab: 16384<br/>Frame rate: 12.5Hz<br/>Codebook dim: 8<br/>175 bps"]
    end
    
    subgraph SemanticTokenizers["Semantic Tokenizers"]
        SemanticCodec["Semantic Codec<br/>W2V-BERT → VQ<br/>Vocab: 16384<br/>RepCodec/KMeans"]
        DualCodecSemantic["DualCodec Semantic<br/>Vocab: 16384<br/>12.5Hz or 25Hz"]
    end
    
    subgraph VQModels["VQ-VAE Architecture"]
        Encoder["ConvNeXt Encoder<br/>4-5 layers"]
        VQ["Vector Quantization<br/>Single codebook<br/>L2 normalized"]
        Decoder["Vocos Decoder<br/>12 layers"]
    end
    
    subgraph Applications["Model Applications"]
        ARTrans["Auto-regressive Transformer<br/>T2SLlama (780M)<br/>Text/Phone → Tokens"]
        FMTrans["Flow-matching Transformer<br/>DiffLlama (350M)<br/>Tokens → Mel-spec"]
        VALLE["VALL-E Models<br/>Codec LM approach"]
    end
    
    RawAudio --> W2VBERT
    RawAudio --> Whisper
    
    W2VBERT -->|"Normalize mean/std"| ContentTok
    W2VBERT -->|"Normalize mean/std"| ContentStyleTok
    W2VBERT -->|"Normalize mean/std"| ProsodyTok
    W2VBERT -->|"Normalize mean/std"| ContentStyleTok15
    
    ContentTok --> VQModels
    ContentStyleTok --> VQModels
    ProsodyTok --> VQModels
    ContentStyleTok15 --> VQModels
    
    VQModels --> Encoder
    Encoder --> VQ
    VQ --> Decoder
    
    W2VBERT -->|"Layer 17"| SemanticCodec
    W2VBERT -->|"Layer 17"| DualCodecSemantic
    
    ContentTok -->|"Input"| ARTrans
    ContentStyleTok -->|"Target"| ARTrans
    ContentStyleTok15 -->|"Target"| ARTrans
    
    ContentStyleTok -->|"Condition"| FMTrans
    ContentStyleTok15 -->|"Condition"| FMTrans
    ProsodyTok -->|"Condition"| FMTrans
    
    SemanticCodec --> VALLE
    DualCodecSemantic --> VALLE
    
    ARTrans --> FMTrans
```

**Sources:** [README.md:1-211](), [models/vc/vevo/README.md:1-240](), [models/svc/vevosing/README.md:1-288]()

## Tokenizer Comparison Table

The following table summarizes the key characteristics of each tokenizer in Amphion:

| Tokenizer | Vocabulary Size | Frame Rate | Codebook Dim | Bit Rate | Information Captured | Training Data | Use Case |
|-----------|----------------|------------|--------------|----------|---------------------|---------------|----------|
| Content Tokenizer | 32 | 12.5 Hz | 8 | 56.25 bps | High-level content (phonetic) | Emilia-101k | AR transformer input |
| Content-Style Tokenizer (Vevo) | 8192 | 12.5 Hz | 8 | 162.5 bps | Content + style details | Emilia-101k | AR target, FM condition |
| Prosody Tokenizer | 512 | 6.25 Hz | 8 | 56.25 bps | Coarse-grained prosody/melody | Emilia-101k + Sing-0.4k | FM condition (optional) |
| Content-Style Tokenizer (Vevo1.5) | 16384 | 12.5 Hz | 8 | 175 bps | Unified speech+singing | Emilia-101k + SingNet-7k | AR target, FM condition |
| Semantic Codec (RepCodec) | 16384 | 12.5 Hz | Variable | Variable | Semantic content | Depends on SSL model | VALL-E, DualCodec |
| DualCodec Semantic | 16384 | 12.5/25 Hz | Variable | Variable | SSL-enhanced semantic | Custom training | Low frame-rate TTS |

**Sources:** [models/vc/vevo/README.md:15-22](), [models/svc/vevosing/README.md:18-26](), [README.md:77-79]()

## Vevo Content and Content-Style Tokenizers

### Architecture

Both the Content Tokenizer and Content-Style Tokenizer share the same VQ-VAE architecture but differ in vocabulary size and the level of information they capture:

```mermaid
graph LR
    subgraph InputProcessing["Input Processing"]
        Audio["Audio Waveform<br/>24kHz"]
        W2VBERT["W2V-BERT-2.0<br/>Layer 17 features<br/>1024-dim"]
    end
    
    subgraph Normalization["Feature Normalization"]
        StatMeanVar["stat_mean_var.pt<br/>Per-dataset statistics"]
        Normalize["Z-score normalization<br/>(x - mean) / std"]
    end
    
    subgraph RepCodecArch["RepCodec VQ-VAE"]
        ConvNeXtEnc["ConvNeXt Encoder<br/>4-5 layers<br/>1024 hidden_size"]
        VectorQuant["Vector Quantization<br/>L2 normalized<br/>Straight-through estimator"]
        VocosDecoder["Vocos Decoder<br/>12 layers<br/>384 dim"]
    end
    
    subgraph Outputs["Tokenized Outputs"]
        ContentCodes["Content Codes<br/>Vocab=32<br/>High-level phonetic"]
        ContentStyleCodes["Content-Style Codes<br/>Vocab=8192<br/>Detailed prosody+content"]
    end
    
    Audio --> W2VBERT
    W2VBERT --> Normalize
    StatMeanVar --> Normalize
    Normalize --> ConvNeXtEnc
    ConvNeXtEnc --> VectorQuant
    VectorQuant --> VocosDecoder
    
    VectorQuant -->|"codebook_size=32"| ContentCodes
    VectorQuant -->|"codebook_size=8192"| ContentStyleCodes
    
    VocosDecoder -->|"Reconstruct features"| ReconstructedFeatures["Reconstructed W2V-BERT features"]
```

**Sources:** [models/vc/vevo/README.md:107-133](), [egs/codec/vevo/ (training configs)]()

### Content Tokenizer (Vocab=32)

The Content Tokenizer operates with a small vocabulary of 32 codes, designed to capture high-level phonetic content while discarding speaker-specific and prosodic information.

**Configuration Example:**
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

**Key Characteristics:**
- **Input:** W2V-BERT layer 17 features (1024-dim), normalized by dataset statistics
- **Frame Rate:** 12.5 Hz (80ms per frame)
- **Bit Rate:** 56.25 bps (log2(32) × 12.5)
- **Information:** Captures phonetic content, speaker-agnostic
- **Usage:** Input to auto-regressive transformer for text-to-semantic generation

**Training Script:** `sh egs/codec/vevo/fvq32.sh`

**Sources:** [models/vc/vevo/README.md:107-133](), [egs/codec/vevo/fvq32.sh (referenced)]()

### Content-Style Tokenizer (Vocab=8192)

The Content-Style Tokenizer uses a much larger vocabulary (8192 codes) to encode both content and fine-grained prosodic/style information.

**Configuration Example:**
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

**Key Characteristics:**
- **Input:** Same W2V-BERT layer 17 features as Content Tokenizer
- **Frame Rate:** 12.5 Hz (80ms per frame)
- **Bit Rate:** 162.5 bps (log2(8192) × 12.5)
- **Information:** Captures content + speaker timbre + prosody + speaking style
- **Usage:** Target for auto-regressive transformer, condition for flow-matching transformer

**Training Script:** `sh egs/codec/vevo/fvq8192.sh`

**Sources:** [models/vc/vevo/README.md:107-133](), [models/vc/vevo/README.md:180-204]()

### RepCodec Implementation

Both tokenizers use the `RepCodec` class which implements a VQ-VAE with the following components:

```mermaid
graph TB
    subgraph RepCodecModel["RepCodec Class"]
        Init["__init__()<br/>Initialize encoder/decoder/codebook"]
        Forward["forward(features)<br/>Encode → Quantize → Decode"]
        Quantize["quantize(z)<br/>L2 normalization + VQ"]
        Encode["encode(features)<br/>ConvNeXt encoding"]
        Decode["decode(codes)<br/>Vocos decoding"]
    end
    
    subgraph Components["Internal Components"]
        ConvNeXt["ConvNeXt Encoder<br/>conv_layers = 4-5<br/>block_layers per layer"]
        VQCodebook["VQ Codebook<br/>nn.Embedding<br/>L2 normalized vectors"]
        VocosDecoder["Vocos Decoder<br/>ConvNeXt blocks<br/>ISTFTHead"]
    end
    
    Forward --> Encode
    Encode --> ConvNeXt
    ConvNeXt --> Quantize
    Quantize --> VQCodebook
    Quantize --> Decode
    Decode --> VocosDecoder
    VocosDecoder --> ReconOutput["Reconstructed Features"]
    
    VQCodebook -.->|"Codebook loss"| Loss["Commitment loss<br/>Codebook loss"]
```

**Key Implementation Details:**
- **Encoder:** Uses ConvNeXt blocks with layer normalization and GELU activation
- **Quantization:** Applies L2 normalization before VQ lookup with straight-through gradient estimator
- **Decoder:** Vocos-style decoder with ConvNeXt blocks and ISTFT head
- **Loss:** MSE reconstruction + commitment loss (β=0.25) + codebook loss

**Sources:** [models/codec/kmeans/repcodec_model.py (referenced in training)](), [models/vc/vevo/README.md:107-164]()

## Vevo1.5 Extended Tokenizers

Vevo1.5 extends the tokenization framework for unified speech and singing voice modeling, introducing a Prosody Tokenizer and an enhanced Content-Style Tokenizer.

### Prosody Tokenizer (Vocab=512)

The Prosody Tokenizer captures coarse-grained prosody information, which can be interpreted as melody contour from a musical perspective.

**Configuration:**
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 512,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    },
    "preprocess": {
        "sample_rate": 24000
    }
}
```

**Key Characteristics:**
- **Vocabulary:** 512 codes
- **Frame Rate:** 6.25 Hz (160ms per frame, lower than other tokenizers)
- **Bit Rate:** 56.25 bps (log2(512) × 6.25)
- **Training Data:** Emilia-101k + Sing-0.4k (438.9 hours of singing)
- **Usage:** Optional conditioning signal for flow-matching transformer
- **Purpose:** Provides melody/prosody guidance for singing voice generation

**Training Script:** `sh egs/codec/coco/prosody_fvq512_6.25hz.sh`

**Sources:** [models/svc/vevosing/README.md:149-166](), [models/svc/vevosing/README.md:18-26]()

### Content-Style Tokenizer for Singing (Vocab=16384)

Vevo1.5 uses a larger Content-Style Tokenizer (16384 codes) trained on both speech and singing data to capture the unique characteristics of singing voice.

**Configuration:**
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 16384,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    }
}
```

**Key Characteristics:**
- **Vocabulary:** 16384 codes (2× larger than Vevo speech)
- **Frame Rate:** 12.5 Hz
- **Bit Rate:** 175 bps (log2(16384) × 12.5)
- **Training Data:** Emilia-101k + SingNet-7k (7000 hours of singing)
- **Usage:** Target for AR transformer, condition for FM transformer
- **Purpose:** Unified representation for both speech and singing voice

**Training Script:** `sh egs/codec/coco/contentstyle_fvq16384_12.5hz.sh`

**Sources:** [models/svc/vevosing/README.md:167-183](), [models/svc/vevosing/README.md:18-26]()

### Hierarchical Tokenization Strategy

Vevo1.5 employs a hierarchical tokenization strategy for controllable generation:

```mermaid
graph TB
    subgraph HierarchyLevels["Tokenization Hierarchy"]
        Phone["Phone Sequence<br/>Text input<br/>Discrete phonemes"]
        Content["Content Codes<br/>Vocab=32<br/>Phonetic content"]
        Prosody["Prosody Codes<br/>Vocab=512<br/>Melody/pitch contour"]
        ContentStyle["Content-Style Codes<br/>Vocab=16384<br/>Full acoustic detail"]
    end
    
    subgraph GenerationStages["Generation Pipeline"]
        Text2Semantic["Text-to-Semantic (AR)<br/>T2SLlama 780M<br/>Phone + Prosody → Content-Style"]
        Semantic2Acoustic["Semantic-to-Acoustic (FM)<br/>DiffLlama 350M<br/>Content-Style + Prosody → Mel"]
    end
    
    subgraph ControlModes["Control Modes"]
        FullControl["Full Control<br/>Text + Prosody + Timbre"]
        StyleControl["Style Control<br/>Prosody reference only"]
        TimbreControl["Timbre Control<br/>Content-Style reference only"]
    end
    
    Phone -->|"AR input"| Text2Semantic
    Content -.->|"Optional input"| Text2Semantic
    Prosody -->|"Optional condition"| Text2Semantic
    
    Text2Semantic --> ContentStyle
    ContentStyle -->|"FM condition"| Semantic2Acoustic
    Prosody -->|"Optional FM condition"| Semantic2Acoustic
    
    Semantic2Acoustic --> MelSpec["Mel-spectrogram<br/>100-dim"]
    
    Phone --> FullControl
    Prosody --> FullControl
    Prosody --> StyleControl
    ContentStyle --> TimbreControl
    ContentStyle --> FullControl
```

**Sources:** [models/svc/vevosing/README.md:1-98](), [models/svc/vevosing/README.md:186-238]()

## Semantic Tokenization Approaches

### W2V-BERT-Based Semantic Tokenization

Amphion uses W2V-BERT-2.0 as the foundation for semantic feature extraction, which is then quantized using vector quantization or k-means clustering.

```mermaid
graph LR
    subgraph FeatureExtraction["Feature Extraction"]
        Audio16k["Audio Waveform<br/>16kHz resampled"]
        Processor["SeamlessM4TFeatureExtractor<br/>w2v-bert-2.0"]
        W2VBERTModel["Wav2Vec2BertModel<br/>pretrained"]
    end
    
    subgraph LayerSelection["Layer Selection"]
        AllLayers["All hidden states<br/>Layer 0-23"]
        Layer17["Layer 17 features<br/>1024-dim"]
        Normalization["Z-score normalization<br/>Dataset statistics"]
    end
    
    subgraph Quantization["Quantization Methods"]
        RepCodec["RepCodec VQ-VAE<br/>Single codebook<br/>Vocab: 16384"]
        KMeans["KMeans/KMeansEMA<br/>Euclidean distance<br/>Vocab: 8192-16384"]
    end
    
    subgraph Output["Semantic Codes"]
        SemanticTokens["Semantic Token Sequence<br/>12.5Hz or 25Hz<br/>Integer indices"]
    end
    
    Audio16k --> Processor
    Processor --> W2VBERTModel
    W2VBERTModel --> AllLayers
    AllLayers --> Layer17
    Layer17 --> Normalization
    
    Normalization --> RepCodec
    Normalization --> KMeans
    
    RepCodec --> SemanticTokens
    KMeans --> SemanticTokens
```

**Implementation Details:**

1. **Feature Extraction:** The `SeamlessM4TFeatureExtractor` processes 16kHz audio and generates input features for W2V-BERT
2. **Model Forward Pass:** Extract layer 17 hidden states from W2V-BERT (empirically found to be optimal for semantic content)
3. **Normalization:** Apply per-dataset mean/std normalization to stabilize quantization
4. **Quantization:** Use either RepCodec VQ-VAE or KMeans clustering to convert continuous features to discrete codes

**Code Example Pattern:**
```python
# Feature extraction
inputs = processor(speech, sampling_rate=16000, return_tensors="pt")
vq_emb = semantic_model(
    input_features=inputs["input_features"],
    attention_mask=inputs["attention_mask"],
    output_hidden_states=True
)
feat = vq_emb.hidden_states[17]  # Layer 17

# Normalization
feat = (feat - semantic_mean) / semantic_std

# Quantization
semantic_code, _ = kmeans_model.quantize(feat)  # Returns (B, T) integer indices
```

**Sources:** [models/tts/debatts/try_inference_small_samples.py:150-161](), [models/tts/debatts/try_inference_small_samples.py:99-112]()

### KMeans vs RepCodec Quantization

Amphion supports two quantization backends:

| Method | Codebook Learning | Online Updates | Reconstruction | Use Case |
|--------|------------------|----------------|----------------|----------|
| KMeans | Offline clustering | No | Not supported | Fixed vocabulary, fast inference |
| KMeansEMA | Online EMA | Yes | Not supported | Adaptive vocabulary during training |
| RepCodec | VQ-VAE training | Gradient-based | Yes, via decoder | Full reconstruction capability |

**KMeans Configuration:**
```json
{
    "model": {
        "kmeans": {
            "type": "kmeans",
            "kmeans": {
                "num_clusters": 8192,
                "init": "k-means++",
                "n_init": 10
            }
        }
    }
}
```

**RepCodec Configuration:**
```json
{
    "model": {
        "kmeans": {
            "type": "repcodec",
            "repcodec": {
                "codebook_size": 16384,
                "hidden_size": 1024,
                "commitment_cost": 0.25
            }
        }
    }
}
```

**Sources:** [models/tts/debatts/try_inference_small_samples.py:82-96](), [models/codec/kmeans/ (model implementations)]()

## Training Tokenizers

### Data Preparation

Tokenizer training requires prepared metadata files for both speech and singing datasets:

**Emilia Data Loading:**
```python
# Reference implementation pattern from emilia_dataset.py
MNT_PATH = "[Please fill out your emilia data root path]"
CACHE_PATH = "[Please fill out your emilia cache path]"

# Dataset loads Emilia samples with:
# - Audio paths
# - Duration information
# - Text transcriptions
# - Language labels (en, zh, de, fr, ja, ko)
```

**Singing Data Format:**
```json
[
    {
        "Path": "/path/to/vocal/track.wav",
        "Duration": 29.94,
        "Text": "Singing voice lyrics...",
        "Language": "en"
    }
]
```

**Sources:** [models/vc/vevo/README.md:86-95](), [models/svc/vevosing/README.md:116-138]()

### Training Configuration

**Content Tokenizer Training:**
```bash
# Train content tokenizer with vocab=32
sh egs/codec/vevo/fvq32.sh

# Configuration in egs/codec/vevo/fvq32.json:
{
    "model": {
        "repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12
        }
    },
    "train": {
        "batch_size": 32,
        "max_steps": 500000,
        "learning_rate": 1e-4,
        "warmup_steps": 5000
    }
}
```

**Content-Style Tokenizer Training:**
```bash
# Train content-style tokenizer with vocab=8192
sh egs/codec/vevo/fvq8192.sh

# For singing voice (vocab=16384):
sh egs/codec/coco/contentstyle_fvq16384_12.5hz.sh
```

**Prosody Tokenizer Training:**
```bash
# Train prosody tokenizer for singing
sh egs/codec/coco/prosody_fvq512_6.25hz.sh

# Configuration includes singing data path:
{
    "singnet_path": "[path]/sing400.json",
    "model": {
        "repcodec": {
            "codebook_size": 512
        }
    }
}
```

**Sources:** [models/vc/vevo/README.md:107-133](), [models/svc/vevosing/README.md:149-183]()

### Loss Functions

All VQ-VAE-based tokenizers use a combination of losses:

```mermaid
graph TB
    subgraph Losses["Training Losses"]
        ReconLoss["Reconstruction Loss<br/>MSE(features, reconstructed)"]
        CommitmentLoss["Commitment Loss<br/>β * MSE(z, sg(z_q))<br/>β = 0.25"]
        CodebookLoss["Codebook Loss<br/>MSE(sg(z), z_q)"]
        PerceptualLoss["Multi-Resolution Loss<br/>Multiple STFT scales"]
    end
    
    subgraph Components["Loss Components"]
        EncoderOut["Encoder Output z<br/>Continuous features"]
        QuantizedOut["Quantized Output z_q<br/>Codebook vectors"]
        DecoderOut["Decoder Output<br/>Reconstructed features"]
        StopGrad["Stop Gradient sg()<br/>Detach for EMA"]
    end
    
    EncoderOut --> CommitmentLoss
    QuantizedOut --> CommitmentLoss
    QuantizedOut --> CodebookLoss
    EncoderOut --> CodebookLoss
    
    DecoderOut --> ReconLoss
    DecoderOut --> PerceptualLoss
    
    TotalLoss["Total Loss<br/>= Recon + Commitment + Codebook"]
    
    ReconLoss --> TotalLoss
    CommitmentLoss --> TotalLoss
    CodebookLoss --> TotalLoss
```

**Loss Weights:**
- **Reconstruction:** weight = 1.0
- **Commitment:** β = 0.25 (encourages encoder to commit to codebook entries)
- **Codebook:** weight = 1.0 (updates codebook via EMA or gradient)

**Sources:** [models/codec/kmeans/repcodec_model.py (VQ-VAE implementation)](), [egs/codec/vevo/ (training configs)]()

## Integration with Generation Models

### Auto-regressive Transformer Integration

The AR transformer uses tokenizers for text-to-semantic generation:

```mermaid
graph LR
    subgraph Input["AR Transformer Input"]
        PhoneIDs["Phone IDs<br/>G2P conversion<br/>Vocab ~1024"]
        PromptContentStyle["Prompt Content-Style Codes<br/>From reference audio<br/>Vocab 8192/16384"]
    end
    
    subgraph T2SLlama["T2SLlama Model (780M)"]
        PhoneEmb["Phone Embedding<br/>nn.Embedding(1024, 2048)"]
        TokenEmb["Token Embedding<br/>nn.Embedding(8192, 2048)"]
        LlamaLayers["24 Llama Decoder Layers<br/>Causal self-attention"]
        OutputHead["Output Head<br/>Linear(2048, 8192)"]
    end
    
    subgraph Output["AR Transformer Output"]
        PredictedTokens["Predicted Content-Style Tokens<br/>Auto-regressive sampling<br/>Top-k/top-p"]
    end
    
    PhoneIDs --> PhoneEmb
    PromptContentStyle --> TokenEmb
    
    PhoneEmb --> LlamaLayers
    TokenEmb --> LlamaLayers
    LlamaLayers --> OutputHead
    OutputHead --> PredictedTokens
```

**Configuration for AR Training:**
```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,
            "pretrained_path": "[path]/content_tokenizer/model.safetensors"
        },
        "output_repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/contentstyle_tokenizer/model.safetensors"
        },
        "t2s_model": {
            "phone_vocab_size": 1024,
            "target_vocab_size": 8192,
            "hidden_size": 2048,
            "num_layers": 24
        }
    }
}
```

**Training Command:**
```bash
sh egs/vc/AutoregressiveTransformer/ar_conversion.sh
sh egs/vc/AutoregressiveTransformer/ar_synthesis.sh  # For TTS
```

**Sources:** [models/vc/vevo/README.md:135-177](), [models/svc/vevosing/README.md:186-214]()

### Flow-matching Transformer Integration

The FM transformer uses tokenizers for semantic-to-acoustic generation:

```mermaid
graph LR
    subgraph Input["FM Transformer Input"]
        ContentStyleCodes["Content-Style Codes<br/>From AR or encoder<br/>Vocab 8192/16384"]
        ProsodyCodes["Prosody Codes (optional)<br/>For singing voice<br/>Vocab 512"]
        NoisyMel["Noisy Mel-spectrogram<br/>Diffusion timestep t"]
    end
    
    subgraph DiffLlama["DiffLlama Model (350M)"]
        TokenEmb["Token Embedding<br/>nn.Embedding → Linear"]
        MelProj["Mel Projection<br/>Linear(100, 4096)"]
        TimeEmb["Time Embedding<br/>Sinusoidal + MLP"]
        LlamaLayers["16 Llama NAR Layers<br/>Non-causal attention<br/>Adaptive layer norm"]
        MelOut["Mel Output<br/>Linear(1024, 100)"]
    end
    
    subgraph Output["FM Transformer Output"]
        PredictedNoise["Predicted Noise/Velocity<br/>Flow-matching target"]
        DenoisedMel["Denoised Mel-spectrogram<br/>ODE integration"]
    end
    
    ContentStyleCodes --> TokenEmb
    ProsodyCodes -.->|"Optional"| TokenEmb
    NoisyMel --> MelProj
    
    TokenEmb -->|"Condition"| LlamaLayers
    MelProj --> LlamaLayers
    TimeEmb -->|"Adaptive norm"| LlamaLayers
    
    LlamaLayers --> MelOut
    MelOut --> PredictedNoise
    PredictedNoise -->|"ODE solver"| DenoisedMel
```

**Configuration for FM Training:**
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/contentstyle_tokenizer/model.safetensors"
        },
        "coco_style": {
            "codebook_size": 512,
            "pretrained_path": "[path]/prosody_tokenizer/model.safetensors"
        },
        "diffllama": {
            "mel_dim": 100,
            "hidden_size": 1024,
            "num_layers": 16,
            "num_heads": 16
        }
    }
}
```

**Training Command:**
```bash
sh egs/vc/FlowMatchingTransformer/fm_contentstyle.sh
sh egs/svc/FlowMatchingTransformer/fm_contentstyle.sh  # For singing
```

**Sources:** [models/vc/vevo/README.md:178-207](), [models/svc/vevosing/README.md:216-238](), [models/vc/flow_matching_transformer/llama_nar.py:1-398]()

## Inference Usage

### Tokenizer Inference Pattern

The typical inference workflow involves extracting tokens from reference audio and using them for generation:

```mermaid
graph TB
    subgraph ReferenceProcessing["Reference Audio Processing"]
        RefAudio["Reference Audio<br/>Prompt for timbre/style"]
        W2VBERTInfer["W2V-BERT Inference<br/>Extract layer 17"]
        NormalizeInfer["Normalize features<br/>Apply dataset statistics"]
    end
    
    subgraph TokenExtraction["Token Extraction"]
        ContentTokInfer["Content Tokenizer<br/>Extract high-level content"]
        ContentStyleTokInfer["Content-Style Tokenizer<br/>Extract detailed style"]
        ProsodyTokInfer["Prosody Tokenizer<br/>Extract melody contour"]
    end
    
    subgraph GenerationControl["Generation Control"]
        ARGeneration["AR Generation<br/>Phone + tokens → new tokens"]
        FMGeneration["FM Generation<br/>Tokens → mel-spectrogram"]
        VocoderGen["Vocoder<br/>Mel → audio waveform"]
    end
    
    RefAudio --> W2VBERTInfer
    W2VBERTInfer --> NormalizeInfer
    
    NormalizeInfer --> ContentTokInfer
    NormalizeInfer --> ContentStyleTokInfer
    NormalizeInfer --> ProsodyTokInfer
    
    ContentTokInfer -->|"Optional input"| ARGeneration
    ContentStyleTokInfer -->|"Prompt"| ARGeneration
    ProsodyTokInfer -.->|"Optional condition"| ARGeneration
    
    ARGeneration --> FMGeneration
    ContentStyleTokInfer -->|"Condition"| FMGeneration
    ProsodyTokInfer -.->|"Optional condition"| FMGeneration
    
    FMGeneration --> VocoderGen
    VocoderGen --> OutputAudio["Generated Audio"]
```

**Inference Script Examples:**

**Vevo-Timbre (Style-preserved VC):**
```bash
python -m models.vc.vevo.infer_vevotimbre
# Uses: Content-Style tokenizer for prompt, FM transformer only
```

**Vevo-Voice (Style-converted VC):**
```bash
python -m models.vc.vevo.infer_vevovoice
# Uses: Content + Content-Style tokenizers, AR + FM transformers
```

**Vevo-TTS (Controllable TTS):**
```bash
python -m models.vc.vevo.infer_vevotts
# Uses: Content + Content-Style tokenizers, AR + FM transformers
# Input: Text (converted to phones) + reference audio for style
```

**Vevo1.5 (Unified speech+singing):**
```bash
# FM only (timbre control)
python -m models.svc.vevosing.infer_vevosing_fm

# AR + FM (full control)
python -m models.svc.vevosing.infer_vevosing_ar
# Uses: Prosody + Content-Style tokenizers, AR + FM transformers
```

**Sources:** [models/vc/vevo/README.md:65-79](), [models/svc/vevosing/README.md:87-98]()

### Token Extraction Code Pattern

```python
# Pseudo-code pattern for token extraction during inference

# 1. Load pretrained tokenizers
content_tokenizer = RepCodec(codebook_size=32)
content_tokenizer.load_state_dict(torch.load("content_tok.safetensors"))

content_style_tokenizer = RepCodec(codebook_size=8192)
content_style_tokenizer.load_state_dict(torch.load("content_style_tok.safetensors"))

# 2. Extract W2V-BERT features from reference audio
audio_16k = librosa.load(reference_path, sr=16000)[0]
inputs = processor(audio_16k, sampling_rate=16000, return_tensors="pt")
w2vbert_output = w2vbert_model(**inputs, output_hidden_states=True)
features = w2vbert_output.hidden_states[17]  # Layer 17

# 3. Normalize features
features = (features - semantic_mean) / semantic_std

# 4. Extract tokens
content_codes, _ = content_tokenizer.quantize(features)  # (B, T)
content_style_codes, _ = content_style_tokenizer.quantize(features)  # (B, T)

# 5. Use tokens for generation
# AR: phone_ids + content_style_codes -> predicted_content_style_codes
# FM: predicted_content_style_codes -> mel_spectrogram
```

**Sources:** [models/tts/debatts/try_inference_small_samples.py:150-161](), [models/vc/vevo/infer_*.py (inference scripts)]()

## Summary

Amphion's tokenizer ecosystem provides a flexible framework for neural audio generation:

- **Content Tokenizer (32):** Captures phonetic content for controllable synthesis
- **Content-Style Tokenizer (8192/16384):** Encodes detailed acoustic information including timbre, prosody, and style
- **Prosody Tokenizer (512):** Provides coarse-grained melody/pitch control for singing voice
- **Semantic Tokenizers:** W2V-BERT-based quantization for codec language models

All tokenizers share the RepCodec VQ-VAE architecture but differ in vocabulary size and training data, enabling hierarchical control over different aspects of speech and singing voice generation. The modular design allows flexible composition with auto-regressive and flow-matching transformers for various generation tasks including TTS, VC, AC, SVC, and singing voice synthesis.

**Sources:** [README.md:1-211](), [models/vc/vevo/README.md:1-240](), [models/svc/vevosing/README.md:1-288]()

---

# Page: Training

# Training and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/valle.json](config/valle.json)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VALLE/exp_config.json](egs/tts/VALLE/exp_config.json)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/base/base_sampler.py](models/base/base_sampler.py)
- [models/tts/base/tts_trainer.py](models/tts/base/tts_trainer.py)
- [models/tts/valle/valle_dataset.py](models/tts/valle/valle_dataset.py)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/valle/valle_trainer.py](models/tts/valle/valle_trainer.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This page documents the training and inference systems in Amphion, providing a comprehensive overview of how models are trained and used to generate audio outputs. These systems form the core operational components of the Amphion toolkit, enabling users to build, train, and deploy various audio generation models.

For detailed information about specific model architectures, please refer to their respective pages such as [VALL-E and VALL-E V2](#2.1), [VITS](#2.3), or [Voice Conversion Systems](#3).

## Training Architecture

Amphion implements a hierarchical training architecture that provides a consistent interface while allowing for model-specific customizations.

### Trainer Class Hierarchy

```mermaid
classDiagram
    class BaseTrainer {
        +__init__(args, cfg)
        +train_loop()
        +_train_epoch()
        +_valid_epoch()
        +_build_model()*
        +_build_dataset()*
        +_build_dataloader()
        +_build_optimizer()*
        +_build_scheduler()*
        +_train_step()*
        +_valid_step()*
    }
    
    class TTSTrainer {
        +__init__(args, cfg)
        +_build_dataset()
        +_build_criterion()
        +_build_dataloader()
        +_build_speaker_lut()
        +_build_utt2spk_dict()
    }
    
    class VALLETrainer {
        +__init__(args, cfg)
        +_build_model()
        +_build_optimizer()
        +_build_scheduler()
        +_train_step()
        +_valid_step()
        +_build_dataloader()
    }
    
    BaseTrainer <|-- TTSTrainer
    TTSTrainer <|-- VALLETrainer
```

- **BaseTrainer**: The foundational class that defines common functionality for all trainers
- **TTSTrainer**: Extends BaseTrainer with functionality specific to text-to-speech tasks
- **Model-specific Trainers**: Extend TTSTrainer with implementations for specific model architectures (VALLETrainer shown as example)

Methods marked with an asterisk (*) are abstract methods that must be implemented by subclasses.

Sources: [models/tts/base/tts_trainer.py](). [models/tts/valle/valle_trainer.py]()

## Training Pipeline

The training pipeline in Amphion follows a systematic flow from data preparation to model checkpointing.

### Pipeline Overview

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh"
    participant Trainer as "BaseTrainer"
    participant Model
    participant Dataset
    participant Optimizer
    participant Scheduler
    
    User->>RunScript: Execute with parameters
    RunScript->>Trainer: Initialize
    Trainer->>Model: _build_model()
    Trainer->>Dataset: _build_dataset()
    Trainer->>Optimizer: _build_optimizer()
    Trainer->>Scheduler: _build_scheduler()
    
    RunScript->>Trainer: train_loop()
    
    loop For each epoch
        Trainer->>Trainer: _train_epoch()
        loop For each batch
            Trainer->>Model: _train_step()
            Model-->>Trainer: loss
            Trainer->>Optimizer: step()
            Trainer->>Scheduler: step()
        end
        
        Trainer->>Trainer: _valid_epoch()
        loop For each batch
            Trainer->>Model: _valid_step()
            Model-->>Trainer: loss
        end
        
        Trainer->>Trainer: Save checkpoint if needed
    end
    
    Trainer-->>RunScript: Return trained model
    RunScript-->>User: Training complete
```

Sources: [models/tts/base/tts_trainer.py:338-470]()

### Key Components

#### 1. Trainer Initialization

The initialization process sets up all required components for training:

```python
# Main initialization procedure
def __init__(self, args=None, cfg=None):
    # Initialize accelerator for distributed training
    self._init_accelerator()
    
    # Build dataset and dataloader
    self.train_dataloader, self.valid_dataloader = self._build_dataloader()
    
    # Build model
    self.model = self._build_model()
    
    # Build optimizer and scheduler
    self.optimizer = self._build_optimizer()
    self.scheduler = self._build_scheduler()
    
    # Build criterion (loss function)
    self.criterion = self._build_criterion()
    
    # Handle resume/finetune
    self._check_resume()
    
    # Prepare for distributed training
    self._accelerator_prepare()
```

Sources: [models/tts/base/tts_trainer.py:33-159]()

#### 2. Dataset and Dataloader Construction

The standard dataset and dataloader construction process:

```python
def _build_dataloader(self):
    """Build dataloader which merges a series of datasets."""
    # Build dataset instance for each dataset and combine them by ConcatDataset
    Dataset, Collator = self._build_dataset()

    # Build train set
    datasets_list = []
    for dataset in self.cfg.dataset:
        subdataset = Dataset(self.cfg, dataset, is_valid=False)
        datasets_list.append(subdataset)
    train_dataset = ConcatDataset(datasets_list)
    train_collate = Collator(self.cfg)
    _, batch_sampler = build_samplers(train_dataset, self.cfg, self.logger, "train")
    train_loader = DataLoader(
        train_dataset,
        collate_fn=train_collate,
        batch_sampler=batch_sampler,
        num_workers=self.cfg.train.dataloader.num_worker,
        pin_memory=self.cfg.train.dataloader.pin_memory,
    )

    # Build validation set (similar process)
    # ...
    
    return train_loader, valid_loader
```

For models like VALLE, a dynamic batch size approach can be used:

```python
def _build_dataloader(self):
    if not self.cfg.train.use_dynamic_batchsize:
        return super()._build_dataloader()
    
    # Custom batch sampling logic for variable sequence lengths
    batch_sampler = batch_by_size(
        train_dataset.num_frame_indices,
        train_dataset.get_num_frames,
        max_tokens=self.cfg.train.max_tokens * self.accelerator.num_processes,
        max_sentences=self.cfg.train.max_sentences * self.accelerator.num_processes,
        required_batch_size_multiple=self.accelerator.num_processes,
    )
    # ...
```

Sources: [models/tts/base/tts_trainer.py:253-289](), [models/tts/valle/valle_trainer.py:265-325](), [models/tts/valle/valle_dataset.py:238-291]()

#### 3. Training Loop

The main training loop operates at both epoch and step levels:

```python
def train_loop(self):
    """Training loop. The public entry of training process."""
    while self.epoch < self.max_epoch:
        # Train for one epoch
        train_total_loss, train_losses = self._train_epoch()
        
        # Validate for one epoch
        valid_total_loss, valid_losses = self._valid_epoch()
        
        # Log metrics
        self.logger.info("  |- Train/Loss: {:.6f}".format(train_total_loss))
        self.logger.info("  |- Valid/Loss: {:.6f}".format(valid_total_loss))
        self.accelerator.log({"Epoch/Train Loss": train_total_loss, 
                            "Epoch/Valid Loss": valid_total_loss}, 
                            step=self.epoch)
        
        # Save checkpoint if needed
        # ...
        
        # Update epoch counter
        self.epoch += 1
```

Sources: [models/tts/base/tts_trainer.py:338-470]()

#### 4. Model-Specific Training Steps

Each model implements its own training step logic. For example, VALLE:

```python
def _train_step(self, batch, is_training=True):
    text_tokens = batch["phone_seq"].to(self.device)
    text_tokens_lens = batch["phone_len"].to(self.device)
    audio_features = batch["acoustic_token"].to(self.device)
    audio_features_lens = batch["target_len"].to(self.device)
    
    with torch.set_grad_enabled(is_training):
        loss, losses = self.model(
            x=text_tokens,
            x_lens=text_tokens_lens,
            y=audio_features,
            y_lens=audio_features_lens,
            train_stage=self.args.train_stage,
        )
    
    # Loss calculation
    frames_sum = (audio_features_lens).sum()
    avg_loss = loss / frames_sum
    
    # Prepare loss dictionary
    loss_dict = {}
    loss_dict["loss"] = avg_loss.detach().cpu().item()
    for l in losses:
        loss_dict[l] = losses[l].detach().cpu().item() / frames_sum.item()
    
    return avg_loss, loss_dict
```

Sources: [models/tts/valle/valle_trainer.py:219-248]()

## Checkpointing and Resuming Training

Amphion provides robust checkpointing and resumption capabilities to support long training runs and model reuse.

### Checkpoint Management

The trainer automatically manages checkpoints according to configuration:

```python
# Check if it's time to save a checkpoint
save_checkpoint = False
hit_dix = []
for i, num in enumerate(self.save_checkpoint_stride):
    if self.epoch % num == 0:
        save_checkpoint = True
        hit_dix.append(i)
        run_eval |= self.run_eval[i]

# Save checkpoint
if save_checkpoint:
    path = os.path.join(
        self.checkpoint_dir,
        "epoch-{:04d}_step-{:07d}_loss-{:.6f}".format(
            self.epoch, self.step, train_total_loss
        ),
    )
    self.accelerator.save_state(path)
    
    # Manage checkpoint history
    for idx in hit_dix:
        self.checkpoints_path[idx].append(path)
        while len(self.checkpoints_path[idx]) > self.keep_last[idx]:
            to_remove.append((idx, self.checkpoints_path[idx].pop(0)))
```

Sources: [models/tts/base/tts_trainer.py:386-434]()

### Resuming Training

Amphion supports both resuming training and finetuning from checkpoints:

```python
def _load_model(self, checkpoint_dir, checkpoint_path=None, resume_type="resume"):
    """Load model from checkpoint. If a folder is given, it will
    load the latest checkpoint in checkpoint_dir. If a path is given
    it will load the checkpoint specified by checkpoint_path.
    """
    if checkpoint_path is None or checkpoint_path == "":
        ls = [str(i) for i in Path(checkpoint_dir).glob("*")]
        ls.sort(key=lambda x: int(x.split("_")[-3].split("-")[-1]), reverse=True)
        checkpoint_path = ls[0]
    
    if resume_type == "resume":
        # Resume all states (model, optimizer, scheduler, etc.)
        self.accelerator.load_state(checkpoint_path)
        self.epoch = int(checkpoint_path.split("_")[-3].split("-")[-1]) + 1
        self.step = int(checkpoint_path.split("_")[-2].split("-")[-1]) + 1
    elif resume_type == "finetune":
        # Only load model weights
        self.model.load_state_dict(
            torch.load(os.path.join(checkpoint_path, "pytorch_model.bin"))
        )
        self.model.cuda(self.accelerator.device)
    else:
        raise ValueError("Unsupported resume type: {}".format(resume_type))
```

Sources: [models/tts/base/tts_trainer.py:297-335]()

## Inference Architecture

Amphion's inference system is designed to complement the training architecture, providing a similar hierarchical structure for generating outputs from trained models.

### Inference Class Hierarchy

```mermaid
classDiagram
    class TTSInference {
        +__init__(args, cfg)
        +inference_for_single_utterance()*
        +inference_for_batches()*
        +_build_model()*
        +_build_test_dataset()*
    }
    
    class VitsInference {
        +__init__(args, cfg)
        +_build_model()
        +_build_test_dataset()
        +inference_for_single_utterance()
        +inference_for_batches()
    }
    
    class VALLEInference {
        +__init__(args, cfg)
        +_build_model()
        +_build_test_dataset()
        +inference_for_single_utterance()
        +inference_for_batches()
        +inference_one_clip()
    }
    
    TTSInference <|-- VitsInference
    TTSInference <|-- VALLEInference
```

- **TTSInference**: Base class for TTS inference operations
- **Model-specific Inference Classes**: Extend TTSInference with model-specific implementations

Sources: [models/tts/vits/vits_inference.py](), [models/tts/valle/valle_inference.py]()

## Inference Pipeline

The inference pipeline processes inputs through the model to generate audio outputs.

### Pipeline Overview

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh"
    participant Inference as "TTSInference"
    participant Model
    participant TestDataset
    
    User->>RunScript: Execute with parameters
    RunScript->>Inference: Initialize
    Inference->>Model: _build_model()
    Inference->>TestDataset: _build_test_dataset()
    
    alt Single Utterance Inference
        RunScript->>Inference: inference_for_single_utterance()
        Inference->>Model: Process text input
        Inference->>Model: Generate audio
        Model-->>Inference: Return generated audio
        Inference-->>RunScript: Return processed output
    else Batch Inference
        RunScript->>Inference: inference_for_batches()
        loop For each batch
            Inference->>Model: Process batch inputs 
            Inference->>Model: Generate audio
            Model-->>Inference: Return generated audio
        end
        Inference-->>RunScript: Return all outputs
    end
    
    RunScript-->>User: Save outputs to disk
```

Sources: [models/tts/vits/vits_inference.py:53-163](), [models/tts/valle/valle_inference.py:115-151]()

### Inference Modes

Amphion supports two primary inference modes:

#### 1. Single Utterance Inference

Used to generate one audio clip from a given text input:

```python
def inference_for_single_utterance(self):
    text = self.args.text
    
    # Process text to phoneme sequence
    phone_extractor = phoneExtractor(self.cfg)
    phone_seq = phone_extractor.extract_phone(text)
    phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
    
    # Add blank tokens if needed
    if self.cfg.preprocess.add_blank:
        phone_id_seq = intersperse(phone_id_seq, 0)
    
    # Convert to tensor
    phone_id_seq = torch.from_numpy(np.array(phone_id_seq))
    
    # Get speaker ID for multi-speaker models
    speaker_id = None
    if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
        # Load speaker mapping
        with open(spk2id_file, "r") as f:
            spk2id = json.load(f)
            speaker_id = spk2id[self.args.speaker_name]
            speaker_id = torch.from_numpy(np.array([speaker_id])).unsqueeze(0)
    
    # Generate audio
    with torch.no_grad():
        x_tst = phone_id_seq.to(self.device).unsqueeze(0)
        x_tst_lengths = torch.LongTensor([phone_id_seq.size(0)]).to(self.device)
        outputs = self.model.infer(
            x_tst,
            x_tst_lengths,
            sid=speaker_id,
            noise_scale=noise_scale,
            noise_scale_w=noise_scale_w,
            length_scale=length_scale,
        )
        audio = outputs["y_hat"][0, 0].data.cpu().float().numpy()
    
    return audio
```

For models like VALLE that require audio prompts:

```python
def inference_for_single_utterance(self):
    text = self.args.text
    text_prompt = self.args.text_prompt
    audio_file = self.args.audio_prompt
    
    # Generate audio using model-specific method
    audio = self.inference_one_clip(text, text_prompt, audio_file)
    
    return audio
```

Sources: [models/tts/vits/vits_inference.py:103-163](), [models/tts/valle/valle_inference.py:115-129]()

#### 2. Batch Inference

Used to generate multiple audio clips from a dataset:

```python
def inference_for_batches(self):
    n_batch = len(self.test_dataloader)
    self.model.eval()
    
    pred_res = []
    with torch.no_grad():
        for i, batch_data in enumerate(tqdm(self.test_dataloader)):
            # Get speaker ID if needed
            spk_id = None
            if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
                spk_id = batch_data["spk_id"]
            
            # Generate audio
            outputs = self.model.infer(
                batch_data["phone_seq"],
                batch_data["phone_len"],
                spk_id,
                noise_scale=noise_scale,
                noise_scale_w=noise_scale_w,
                length_scale=length_scale,
            )
            
            # Process outputs
            audios = outputs["y_hat"]
            masks = outputs["mask"]
            
            # Extract individual audio clips
            for idx in range(audios.size(0)):
                audio = audios[idx, 0, :].data.cpu().float()
                mask = masks[idx, :, :]
                audio_length = mask.sum([0, 1]).long() * self.cfg.preprocess.hop_size
                audio_length = audio_length.cpu().numpy()
                audio = audio[:audio_length]
                pred_res.append(audio)
    
    return pred_res
```

Sources: [models/tts/vits/vits_inference.py:53-101]()

## Running Training and Inference

Amphion provides shell scripts to streamline the training and inference process.

### Training Execution

The `run.sh` script enables easy model training:

```bash
# Start a new training run
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName

# Resume training from latest checkpoint
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName --resume true

# Fine-tune from a specific checkpoint
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName \
    --resume true \
    --resume_from_ckpt_path "path/to/checkpoint" \
    --resume_type "finetune"
```

For models like VALLE that require multiple training stages:

```bash
# Train AR model (stage 1)
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 1 --name YourExperimentName

# Train NAR model (stage 2)
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 2 \
    --ar_model_ckpt_dir "path/to/AR/model" --name YourExperimentName
```

Sources: [egs/tts/VITS/run.sh:84-118](), [egs/tts/VALLE/run.sh]()

### Inference Execution

The same `run.sh` script provides inference capabilities:

#### Single Utterance Inference

```bash
# VITS single utterance inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence."

# Multi-speaker VITS single utterance inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_speaker_name "speaker_id"

# VALLE single utterance inference (requires text and audio prompts)
sh egs/tts/VALLE/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_text_prompt "This is a prompt sentence." \
    --infer_audio_prompt path/to/prompt/audio.wav
```

#### Batch Inference

```bash
# VITS batch inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "batch" \
    --infer_dataset "LJSpeech" \
    --infer_testing_set "test"
```

Sources: [egs/tts/VITS/run.sh:120-176](), [egs/tts/VALLE/run.sh]()

## Configuration Options

Amphion uses JSON configuration files to control both training and inference behavior. Here's a summary of key configuration options:

### Training Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `model_type` | Type of model to train | `"VALLE"`, `"VITS"` |
| `dataset` | List of datasets to use | `["LJSpeech"]`, `["libritts"]` |
| `train.batch_size` | Batch size for training | `16` |
| `train.optimizer` | Optimizer type | `"Adam"`, `"AdamW"`, `"ScaledAdam"` |
| `train.scheduler` | Learning rate scheduler | `"noam"`, `"cosine"` |
| `train.max_epoch` | Maximum number of epochs | `20` |
| `train.gradient_accumulation_step` | Number of batches to accumulate gradients | `2` |
| `train.save_checkpoint_stride` | When to save checkpoints | `[1, 5]` |
| `model.n_speakers` | Number of speakers (multi-speaker models) | `10` |
| `train.multi_speaker_training` | Enable multi-speaker training | `true` |

### Inference Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `infer_expt_dir` | Path to experiment directory | `"ckpts/tts/YourExptName"` |
| `infer_output_dir` | Where to save generated audio | `"ckpts/tts/YourExptName/result"` |
| `infer_mode` | Inference mode | `"single"`, `"batch"` |
| `infer_text` | Text to synthesize (single mode) | `"This is a test sentence."` |
| `infer_speaker_name` | Speaker to use (multi-speaker models) | `"hifitts_92"` |
| `infer_dataset` | Dataset for batch inference | `"LJSpeech"` |
| `infer_testing_set` | Test set for batch inference | `"test"`, `"golden_test"` |
| `infer_text_prompt` | Text prompt (VALLE) | `"Prompt sentence."` |
| `infer_audio_prompt` | Audio prompt (VALLE) | `"path/to/prompt.wav"` |

Sources: [egs/tts/VITS/exp_config.json](), [egs/tts/VALLE/exp_config.json](), [config/valle.json]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/valle.json](config/valle.json)
- [egs/tts/VALLE/exp_config.json](egs/tts/VALLE/exp_config.json)
- [models/base/base_sampler.py](models/base/base_sampler.py)
- [models/tts/base/tts_trainer.py](models/tts/base/tts_trainer.py)
- [models/tts/valle/valle_dataset.py](models/tts/valle/valle_dataset.py)
- [models/tts/valle/valle_trainer.py](models/tts/valle/valle_trainer.py)

</details>



## Purpose and Scope

This document describes Amphion's training infrastructure, which provides the foundational components for training all generation models in the toolkit. The infrastructure includes base trainer classes, HuggingFace Accelerate integration for distributed training, dynamic batching systems, dataset handling, checkpoint management, and flexible configuration management.

For information about specific model training workflows and multi-stage training procedures, see [Model Training Workflows](#7.2). For details on dataset preparation and feature extraction that occurs before training, see [Data Preparation](#2).

## Trainer Class Hierarchy

Amphion's training infrastructure is built on a hierarchical class structure that promotes code reuse across different model types.

### Class Architecture

```mermaid
graph TB
    BaseTrainer["BaseTrainer<br/>(models/base/new_trainer.py)<br/>Foundation class"]
    TTSTrainer["TTSTrainer<br/>(models/tts/base/tts_trainer.py)<br/>Base for all TTS models"]
    VALLETrainer["VALLETrainer<br/>(models/tts/valle/valle_trainer.py)<br/>VALL-E specific implementation"]
    VCTrainer["VCTrainer<br/>Voice conversion trainer"]
    SVCTrainer["SVCTrainer<br/>Singing voice conversion trainer"]
    
    BaseTrainer --> TTSTrainer
    TTSTrainer --> VALLETrainer
    TTSTrainer --> OtherTTS["FastSpeech2Trainer<br/>VITSTrainer<br/>MaskGCTTrainer"]
    BaseTrainer --> VCTrainer
    BaseTrainer --> SVCTrainer
    
    TTSTrainer -.implements.-> BuildModel["_build_model()"]
    TTSTrainer -.implements.-> BuildDataset["_build_dataset()"]
    TTSTrainer -.implements.-> BuildOptimizer["_build_optimizer()"]
    TTSTrainer -.implements.-> BuildScheduler["_build_scheduler()"]
    TTSTrainer -.implements.-> TrainStep["_train_step()"]
    TTSTrainer -.implements.-> ValidStep["_valid_step()"]
```

**TTSTrainer Base Class**

The `TTSTrainer` class [models/tts/base/tts_trainer.py:27-722]() serves as the foundation for all TTS model training. It provides:

- Initialization with configuration and argument parsing [models/tts/base/tts_trainer.py:33-159]()
- Main training loop orchestration [models/tts/base/tts_trainer.py:338-470]()
- Epoch-level training and validation methods [models/tts/base/tts_trainer.py:473-584]()
- Checkpoint loading and saving infrastructure [models/tts/base/tts_trainer.py:297-335]()
- Speaker and phone lookup table management [models/tts/base/tts_trainer.py:644-721]()

Child classes must implement model-specific methods:
- `_build_model()`: Construct the model architecture
- `_build_dataset()`: Return dataset and collator classes
- `_build_optimizer()`: Configure optimizer
- `_build_scheduler()`: Configure learning rate scheduler
- `_train_step()`: Define forward pass and loss computation
- `_valid_step()`: Define validation step

**VALLETrainer Implementation**

`VALLETrainer` [models/tts/valle/valle_trainer.py:25-368]() extends `TTSTrainer` with VALL-E-specific functionality:

- Multi-stage training support (AR and NAR decoders) [models/tts/valle/valle_trainer.py:355-367]()
- Custom optimizer options (ScaledAdam, Eve) [models/tts/valle/valle_trainer.py:37-97]()
- Custom scheduler options (Eden, Noam) [models/tts/valle/valle_trainer.py:99-124]()
- Dynamic batching support [models/tts/valle/valle_trainer.py:265-325]()

Sources: [models/tts/base/tts_trainer.py:27-722](), [models/tts/valle/valle_trainer.py:25-368]()

## HuggingFace Accelerate Integration

Amphion uses HuggingFace Accelerate to provide transparent distributed training, mixed precision, and gradient accumulation across single-GPU, multi-GPU, and multi-node configurations.

### Accelerate Architecture

```mermaid
graph TB
    subgraph Init["Initialization Phase"]
        InitAccel["_init_accelerator()<br/>models/tts/base/tts_trainer.py:195-214"]
        ProjectConfig["ProjectConfiguration<br/>project_dir<br/>logging_dir"]
        DDPKwargs["DistributedDataParallelKwargs<br/>find_unused_parameters=True"]
        AccelInstance["accelerate.Accelerator<br/>gradient_accumulation_steps<br/>log_with (tensorboard/wandb)"]
    end
    
    subgraph Prepare["Preparation Phase"]
        PrepAccel["_accelerator_prepare()<br/>models/tts/base/tts_trainer.py:216-241"]
        PrepModel["Prepare Model"]
        PrepOptim["Prepare Optimizer"]
        PrepSched["Prepare Scheduler"]
        PrepData["Prepare DataLoaders"]
    end
    
    subgraph Training["Training Phase"]
        TrainLoop["train_loop()"]
        Accumulate["accumulate() context"]
        Backward["accelerator.backward(loss)"]
        WaitAll["wait_for_everyone()"]
    end
    
    subgraph Checkpoint["Checkpoint Phase"]
        SaveState["accelerator.save_state(path)"]
        LoadState["accelerator.load_state(path)"]
    end
    
    InitAccel --> ProjectConfig
    InitAccel --> DDPKwargs
    ProjectConfig --> AccelInstance
    DDPKwargs --> AccelInstance
    
    AccelInstance --> PrepAccel
    PrepAccel --> PrepModel
    PrepAccel --> PrepOptim
    PrepAccel --> PrepSched
    PrepAccel --> PrepData
    
    PrepAccel --> TrainLoop
    TrainLoop --> Accumulate
    Accumulate --> Backward
    Backward --> WaitAll
    
    TrainLoop --> SaveState
    TrainLoop --> LoadState
```

**Initialization**

The accelerator is initialized early in the trainer constructor [models/tts/base/tts_trainer.py:40-41]():

```python
# Initialization sequence
self._init_accelerator()  # Line 40
self.accelerator.wait_for_everyone()  # Line 41
```

The `_init_accelerator()` method [models/tts/base/tts_trainer.py:195-214]() configures:

- **Project directory structure**: Experiment directory and logging directory
- **Gradient accumulation**: `cfg.train.gradient_accumulation_step` batches before optimizer step
- **Distributed settings**: `DistributedDataParallelKwargs(find_unused_parameters=True)`
- **Logging backend**: TensorBoard or Weights & Biases via `cfg.train.tracker`

**Preparation Phase**

After building models, optimizers, schedulers, and dataloaders, they must be wrapped by Accelerate [models/tts/base/tts_trainer.py:216-241](). The preparation process:

1. Wraps models with DistributedDataParallel
2. Configures optimizers for distributed training
3. Wraps schedulers to account for gradient accumulation
4. Prepares dataloaders with distributed samplers

The `VALLETrainer` overrides this method [models/tts/valle/valle_trainer.py:327-353]() to handle dynamic batching, which requires special treatment of dataloaders.

**Training with Gradient Accumulation**

The training loop uses the `accumulate()` context manager [models/tts/base/tts_trainer.py:497-498]():

```python
with self.accelerator.accumulate(self.model):
    total_loss, train_losses, _ = self._train_step(batch)
```

This context automatically handles:
- Gradient accumulation across multiple batches
- No-op backward passes when accumulating
- Proper synchronization in distributed settings

**Synchronization**

Multiple synchronization points ensure consistency across processes:
- `accelerator.wait_for_everyone()` before and after critical sections [models/tts/base/tts_trainer.py:202, 341, 384, 397, 437, 446]()
- Main process checks with `accelerator.is_main_process` for file I/O operations

Sources: [models/tts/base/tts_trainer.py:195-241](), [models/tts/valle/valle_trainer.py:327-353]()

## Configuration System

Amphion uses a hierarchical JSON-based configuration system that supports base configs and experiment-specific overrides.

### Configuration Hierarchy

```mermaid
graph LR
    Base["config/valle.json<br/>Base configuration<br/>Model architecture<br/>Default hyperparameters"]
    
    Exp["egs/tts/VALLE/exp_config.json<br/>Experiment configuration<br/>base_config: config/valle.json<br/>Dataset paths<br/>Overrides"]
    
    Runtime["Runtime Configuration<br/>Merged config object<br/>Passed to trainer"]
    
    Base --> Exp
    Exp --> Runtime
```

**Base Configuration**

The base config [config/valle.json:1-55]() defines:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `model` | Model architecture | `decoder_dim`, `nhead`, `num_decoder_layers`, `num_quantizers` |
| `preprocess` | Data preprocessing | `phone_extractor`, `sample_rate`, `codec_hop_size`, `min_duration`, `max_duration` |
| `train` | Training hyperparameters | `optimizer`, `scheduler`, `base_lr`, `warmup_steps`, `max_epoch` |
| `dataset` | Dataset names | List of dataset identifiers |

**Experiment Configuration**

Experiment configs [egs/tts/VALLE/exp_config.json:1-33]() extend base configs with:

- `base_config`: Path to parent configuration file
- `dataset_path`: Mapping of dataset names to filesystem paths
- Override values for any base config parameters
- Experiment-specific settings (e.g., `train_stage` for multi-stage training)

**Configuration Loading**

The configuration system supports JSON5 format with comments. Configurations are loaded and merged, then validated during trainer initialization [models/tts/base/tts_trainer.py:33-74]().

**Key Configuration Parameters**

| Parameter | Location | Description |
|-----------|----------|-------------|
| `cfg.train.gradient_accumulation_step` | train section | Batches to accumulate before optimizer step |
| `cfg.train.batch_size` | train section | Batch size per GPU |
| `cfg.train.max_epoch` | train section | Maximum training epochs |
| `cfg.train.save_checkpoint_stride` | train section | Epoch intervals for checkpoint saving (list) |
| `cfg.train.keep_last` | train section | Number of recent checkpoints to retain per stride |
| `cfg.train.use_dynamic_batchsize` | train section | Enable dynamic batching based on sequence length |
| `cfg.train.max_tokens` | train section | Maximum tokens per batch (for dynamic batching) |
| `cfg.train.dataloader.num_worker` | train.dataloader | Number of data loading workers |
| `cfg.train.dataloader.pin_memory` | train.dataloader | Enable pinned memory for faster GPU transfer |

Sources: [config/valle.json:1-55](), [egs/tts/VALLE/exp_config.json:1-33](), [models/tts/base/tts_trainer.py:33-74]()

## Training Loop Architecture

The training infrastructure implements a hierarchical loop structure: training loop → epoch → batch → step.

### Training Loop Flow

```mermaid
graph TB
    Entry["train_loop() Entry<br/>models/tts/base/tts_trainer.py:338"]
    
    Init["Initialization<br/>wait_for_everyone()<br/>dump config<br/>epoch = 0"]
    
    EpochCheck{"epoch < max_epoch"}
    
    TrainEpoch["_train_epoch()<br/>Iterate train_dataloader<br/>Returns epoch losses"]
    
    ValidEpoch["_valid_epoch()<br/>Iterate valid_dataloader<br/>Returns epoch losses"]
    
    Log["Log Metrics<br/>accelerator.log()<br/>Train/Valid losses"]
    
    CheckpointCheck{"Save checkpoint?<br/>epoch % save_stride == 0"}
    
    SaveCheckpoint["accelerator.save_state(path)<br/>epoch-{epoch}_step-{step}_loss-{loss}<br/>Save ckpts.json"]
    
    RemoveOld["Remove Old Checkpoints<br/>Keep only keep_last[i] recent<br/>Avoid conflicts"]
    
    IncrEpoch["epoch += 1"]
    
    Final["Save Final Checkpoint<br/>final_epoch-{epoch}_...<br/>accelerator.end_training()"]
    
    Entry --> Init
    Init --> EpochCheck
    EpochCheck -->|Yes| TrainEpoch
    TrainEpoch --> ValidEpoch
    ValidEpoch --> Log
    Log --> CheckpointCheck
    CheckpointCheck -->|Yes| SaveCheckpoint
    CheckpointCheck -->|No| IncrEpoch
    SaveCheckpoint --> RemoveOld
    RemoveOld --> IncrEpoch
    IncrEpoch --> EpochCheck
    EpochCheck -->|No| Final
```

**Main Training Loop**

The `train_loop()` method [models/tts/base/tts_trainer.py:338-470]() orchestrates the entire training process:

1. **Initialization**: Dump configuration, synchronize processes
2. **Epoch Loop**: Iterate until `max_epoch` reached
3. **Training Epoch**: Call `_train_epoch()` to process training batches
4. **Validation Epoch**: Call `_valid_epoch()` to evaluate on validation set
5. **Logging**: Log epoch-level metrics via Accelerate
6. **Checkpointing**: Save checkpoints at configured intervals
7. **Finalization**: Save final checkpoint and end training

**Epoch-Level Training**

The `_train_epoch()` method [models/tts/base/tts_trainer.py:473-544]() implements:

```mermaid
graph TB
    Start["Set model.train()"]
    
    InitVars["Initialize:<br/>epoch_sum_loss = 0<br/>epoch_losses = {}<br/>epoch_step = 0"]
    
    BatchLoop["For batch in train_dataloader"]
    
    Accumulate["with accelerator.accumulate(model)"]
    
    TrainStep["_train_step(batch)<br/>Returns total_loss, train_losses"]
    
    IncrBatch["batch_count += 1"]
    
    GradCheck{"batch_count %<br/>gradient_accumulation == 0"}
    
    ClipGrad["Clip gradients<br/>(if not ScaledAdam/Eve)"]
    
    StepScheduler["scheduler.step()<br/>(multiple times for accumulation)"]
    
    UpdateLoss["epoch_sum_loss += loss<br/>epoch_losses[key] += value"]
    
    LogStep["accelerator.log()<br/>Step/Train Loss<br/>Step/lr"]
    
    IncrStep["step += 1<br/>epoch_step += 1"]
    
    Sync["wait_for_everyone()"]
    
    Normalize["Normalize losses<br/>by dataloader length"]
    
    Return["Return epoch_sum_loss,<br/>epoch_losses"]
    
    Start --> InitVars
    InitVars --> BatchLoop
    BatchLoop --> Accumulate
    Accumulate --> TrainStep
    TrainStep --> IncrBatch
    IncrBatch --> GradCheck
    GradCheck -->|Yes| ClipGrad
    GradCheck -->|No| BatchLoop
    ClipGrad --> StepScheduler
    StepScheduler --> UpdateLoss
    UpdateLoss --> LogStep
    LogStep --> IncrStep
    IncrStep --> BatchLoop
    BatchLoop -->|Done| Sync
    Sync --> Normalize
    Normalize --> Return
```

Key implementation details:

- **Gradient Accumulation**: Only update optimizer every `gradient_accumulation_step` batches [models/tts/base/tts_trainer.py:503-527]()
- **Gradient Clipping**: Applied when not using ScaledAdam or Eve optimizers [models/tts/valle/valle_trainer.py:158-159]()
- **Scheduler Stepping**: Multiple steps for Eden scheduler to account for accumulation [models/tts/valle/valle_trainer.py:161-165]()
- **Progress Tracking**: Uses tqdm with color and dynamic columns [models/tts/base/tts_trainer.py:486-495]()

**Validation Epoch**

The `_valid_epoch()` method [models/tts/base/tts_trainer.py:546-584]() is simpler:

- Sets `model.eval()` mode
- Uses `@torch.inference_mode()` decorator for efficiency
- No gradient accumulation or optimizer stepping
- Returns average loss over validation set

Sources: [models/tts/base/tts_trainer.py:338-584](), [models/tts/valle/valle_trainer.py:126-217]()

## Dataset Loading and Batching

Amphion provides flexible dataset loading with support for standard batching and dynamic batching based on sequence length.

### Dataset Class Hierarchy

```mermaid
graph TB
    TTSDataset["TTSDataset<br/>(models/tts/base/tts_dataset.py)<br/>Base dataset class"]
    VALLEDataset["VALLEDataset<br/>(models/tts/valle/valle_dataset.py:25-108)<br/>__getitem__: Load acoustic tokens<br/>get_num_frames: Duration-based sizing"]
    
    TTSCollator["TTSCollator<br/>Base collator for batching"]
    VALLECollator["VALLECollator<br/>(models/tts/valle/valle_dataset.py:110-116)<br/>Pad sequences to batch"]
    
    ConcatDataset["ConcatDataset<br/>Combines multiple datasets"]
    
    TTSDataset --> VALLEDataset
    TTSCollator --> VALLECollator
    
    VALLEDataset --> ConcatDataset
```

**Standard Batching**

For standard batching [models/tts/base/tts_trainer.py:253-289]():

1. **Dataset Construction**: Create `VALLEDataset` instances for each configured dataset
2. **Concatenation**: Combine datasets with `ConcatDataset`
3. **Sampler**: Use `ScheduledSampler` to handle multiple datasets [models/base/base_sampler.py:18-121]()
4. **Batch Sampler**: Wrap with `BatchSampler` for fixed-size batches
5. **DataLoader**: Create with configured workers and pin_memory

**Dynamic Batching**

Dynamic batching [models/tts/valle/valle_trainer.py:265-325]() optimizes GPU memory by grouping similar-length sequences:

```mermaid
graph TB
    Dataset["VALLEDataset<br/>num_frame_indices: sorted by duration<br/>get_num_frames(idx): returns frame count"]
    
    BatchBySize["batch_by_size()<br/>models/tts/valle/valle_dataset.py:238-291<br/>Groups indices into batches<br/>max_tokens: token budget<br/>max_sentences: max batch size"]
    
    Shuffle["np.random.shuffle(batches)<br/>Randomize batch order"]
    
    DistSplit["Split for DDP:<br/>batches[local_rank::num_processes]<br/>Ensure divisible by num_processes"]
    
    VariableSampler["VariableSampler<br/>models/base/base_sampler.py:139-169<br/>Yields variable-size batches"]
    
    DataLoader["DataLoader<br/>collate_fn=VALLECollator<br/>batch_sampler=VariableSampler"]
    
    Dataset --> BatchBySize
    BatchBySize --> Shuffle
    Shuffle --> DistSplit
    DistSplit --> VariableSampler
    VariableSampler --> DataLoader
```

The `batch_by_size()` function [models/tts/valle/valle_dataset.py:238-291]() implements bucketing:

**Algorithm**:
1. Iterate through sorted indices (by sequence length)
2. Track maximum sequence length in current batch
3. Calculate total tokens: `batch_size * max_length`
4. When `total_tokens > max_tokens` or `batch_size >= max_sentences`, finalize batch
5. Ensure batch size is multiple of `num_processes` for DDP

**Parameters**:
- `max_tokens`: Maximum total tokens (frames) per batch [egs/tts/VALLE/exp_config.json:30]()
- `max_sentences`: Maximum sequences per batch [egs/tts/VALLE/exp_config.json:31]()
- `required_batch_size_multiple`: Typically equal to number of GPUs

**VariableSampler**

The `VariableSampler` [models/base/base_sampler.py:139-169]() handles batches of different sizes:

- Stores pre-computed batches
- Supports random shuffling with `use_random_sampler=True`
- Allows skipping steps for resuming training
- Yields complete batch indices

**Collator**

The `VALLECollator` [models/tts/valle/valle_dataset.py:110-116]() pads sequences in a batch:

- Pads phone sequences, acoustic tokens, and target lengths
- Creates attention masks for variable-length sequences
- Returns tensors ready for model input

Sources: [models/tts/base/tts_trainer.py:253-289](), [models/tts/valle/valle_trainer.py:265-325](), [models/tts/valle/valle_dataset.py:238-291](), [models/base/base_sampler.py:139-169]()

## Optimizer and Scheduler Support

Amphion supports multiple optimizers and learning rate schedulers to accommodate different model architectures and training strategies.

### Supported Optimizers

```mermaid
graph TB
    BuildOptimizer["_build_optimizer()<br/>models/tts/valle/valle_trainer.py:37-97"]
    
    CheckStage{"train_stage specified?"}
    
    GetStageParams["model.stage_parameters(train_stage)<br/>Get parameters for specific stage"]
    GetAllParams["model.parameters()<br/>Get all model parameters"]
    
    CheckType{"optimizer type?"}
    
    ScaledAdam["ScaledAdam<br/>optimizer/optimizers.py<br/>lr, betas=(0.9, 0.95)<br/>clipping_scale=2.0<br/>parameters_names tracking"]
    
    Eve["Eve<br/>optimizer/optimizers.py<br/>lr, betas=(0.9, 0.98)<br/>target_rms=0.1"]
    
    AdamW["torch.optim.AdamW<br/>lr, betas=(0.9, 0.95)<br/>weight_decay=1e-2"]
    
    Adam["torch.optim.Adam<br/>lr, betas=(0.9, 0.95)"]
    
    BuildOptimizer --> CheckStage
    CheckStage -->|Yes| GetStageParams
    CheckStage -->|No| GetAllParams
    GetStageParams --> CheckType
    GetAllParams --> CheckType
    CheckType -->|ScaledAdam| ScaledAdam
    CheckType -->|Eve| Eve
    CheckType -->|AdamW| AdamW
    CheckType -->|Adam| Adam
```

**Optimizer Characteristics**

| Optimizer | Source | Key Features | Use Cases |
|-----------|--------|--------------|-----------|
| `ScaledAdam` | [optimizer/optimizers.py]() | Custom gradient clipping, parameter name tracking, clipping scale adjustment | Large transformer models, VALL-E AR training |
| `Eve` | [optimizer/optimizers.py]() | Target RMS normalization, adaptive learning rates | Stable training with variable gradient scales |
| `AdamW` | PyTorch | Weight decay decoupling, standard optimizer | General-purpose, proven performance |
| `Adam` | PyTorch | No weight decay, baseline optimizer | Simple training scenarios |

The optimizer is selected via `cfg.train.optimizer` [config/valle.json:43]() and configured with `cfg.train.base_lr` [config/valle.json:47]().

### Learning Rate Schedulers

```mermaid
graph TB
    BuildScheduler["_build_scheduler()<br/>models/tts/valle/valle_trainer.py:99-124"]
    
    CheckType{"scheduler type?"}
    
    Eden["Eden<br/>schedulers/scheduler.py<br/>5000 updates, 4 period<br/>warmup_batches"]
    
    Noam["NoamScheduler<br/>schedulers/scheduler.py<br/>Inverse sqrt warmup<br/>decoder_dim scaling"]
    
    Cosine["CosineScheduleWithWarmup<br/>diffusers.optimization<br/>num_warmup_steps<br/>num_training_steps"]
    
    BuildScheduler --> CheckType
    CheckType -->|eden| Eden
    CheckType -->|noam| Noam
    CheckType -->|cosine| Cosine
```

**Scheduler Characteristics**

| Scheduler | Description | Configuration |
|-----------|-------------|---------------|
| `Eden` | Custom scheduler with periodic adjustments | `warmup_batches` from `cfg.train.warmup_steps` [models/tts/valle/valle_trainer.py:101-103]() |
| `Noam` | Transformer-style warmup then inverse sqrt decay | `warmup_steps`, `decoder_dim` scaling [models/tts/valle/valle_trainer.py:105-110]() |
| `Cosine` | Cosine annealing with warmup | `warmup_steps`, `total_training_steps` [models/tts/valle/valle_trainer.py:112-120]() |

**Scheduler Stepping**

Schedulers are stepped differently based on gradient accumulation [models/tts/valle/valle_trainer.py:161-165]():

- **Eden**: Uses `step_batch(step)` method with global step counter
- **Others**: Call `step()` for each accumulated gradient step (multiple times per batch)

The scheduler selection is controlled via `cfg.train.scheduler` [config/valle.json:44]().

Sources: [models/tts/valle/valle_trainer.py:37-124](), [config/valle.json:43-47]()

## Checkpoint Management

Amphion provides sophisticated checkpoint management with configurable retention policies and support for resume and finetune modes.

### Checkpoint Saving Strategy

```mermaid
graph TB
    Check{"epoch % stride[i] == 0<br/>for any stride i?"}
    
    SaveCkpt["accelerator.save_state(path)<br/>epoch-{epoch}_step-{step}_loss-{loss}"]
    
    UpdateList["Add path to checkpoints_path[i]<br/>for each matched stride i"]
    
    CheckRetention{"len(checkpoints_path[i])<br/>> keep_last[i]?"}
    
    RemoveOld["Pop oldest checkpoint<br/>from checkpoints_path[i]"]
    
    CheckConflict{"Checkpoint used by<br/>other stride?"}
    
    KeepCkpt["Keep checkpoint<br/>Reinsert to list"]
    
    DeleteCkpt["shutil.rmtree(path)<br/>Delete checkpoint"]
    
    SaveJSON["Save ckpts.json<br/>Track checkpoint paths"]
    
    Check -->|Yes| SaveCkpt
    Check -->|No| Continue["Continue training"]
    SaveCkpt --> UpdateList
    UpdateList --> SaveJSON
    SaveJSON --> CheckRetention
    CheckRetention -->|Yes| RemoveOld
    CheckRetention -->|No| Continue
    RemoveOld --> CheckConflict
    CheckConflict -->|Yes| KeepCkpt
    CheckConflict -->|No| DeleteCkpt
    KeepCkpt --> Continue
    DeleteCkpt --> Continue
```

**Checkpoint Saving**

Checkpoints are saved at multiple intervals defined by `save_checkpoint_stride` [models/tts/base/tts_trainer.py:387-412]():

1. **Check Strides**: For each stride in `cfg.train.save_checkpoint_stride`, check if `epoch % stride == 0`
2. **Save State**: Call `accelerator.save_state(path)` which saves:
   - Model state dict(s)
   - Optimizer state dict(s)
   - Scheduler state dict(s)
   - Random states
   - Training metadata (epoch, step)
3. **Save Tracking**: Write `ckpts.json` to track checkpoint paths [models/tts/base/tts_trainer.py:407-412]()

**Checkpoint Naming Convention**

Format: `epoch-{epoch:04d}_step-{step:07d}_loss-{loss:.6f}`

Example: `epoch-0010_step-0012345_loss-2.345678`

The final checkpoint uses prefix `final_` [models/tts/base/tts_trainer.py:448-461]().

**Retention Policy**

The `keep_last` parameter [models/tts/base/tts_trainer.py:80-82]() controls how many checkpoints to retain per stride:

- `keep_last[i] > 0`: Keep only the most recent N checkpoints for stride i
- `keep_last[i] <= 0`: Keep all checkpoints (treat as infinity)

**Conflict Resolution** [models/tts/base/tts_trainer.py:421-430]():

When multiple strides reference the same checkpoint, the system prevents deletion until the checkpoint is no longer needed by any stride.

### Checkpoint Loading

```mermaid
graph TB
    LoadModel["_load_model(checkpoint_dir, checkpoint_path, resume_type)<br/>models/tts/base/tts_trainer.py:297-335"]
    
    CheckPath{"checkpoint_path<br/>specified?"}
    
    FindLatest["Find latest checkpoint:<br/>Sort by epoch number<br/>Select highest"]
    
    UsePath["Use provided path"]
    
    CheckType{"resume_type?"}
    
    Resume["resume mode:<br/>accelerator.load_state()<br/>Restore epoch, step counters"]
    
    Finetune["finetune mode:<br/>model.load_state_dict()<br/>Reset epoch, step to 0"]
    
    LoadJSON["Load ckpts.json<br/>Restore checkpoint tracking"]
    
    LoadModel --> CheckPath
    CheckPath -->|No| FindLatest
    CheckPath -->|Yes| UsePath
    FindLatest --> CheckType
    UsePath --> CheckType
    CheckType -->|resume| Resume
    CheckType -->|finetune| Finetune
    Resume --> LoadJSON
    Finetune --> LoadJSON
```

**Resume Mode** [models/tts/base/tts_trainer.py:309-312]():

- Loads complete training state via `accelerator.load_state()`
- Restores epoch and step counters from checkpoint path
- Continues training from exact saved state
- Used for training interruption recovery

**Finetune Mode** [models/tts/base/tts_trainer.py:313-330]():

- Loads only model weights via `load_state_dict()`
- Resets epoch and step to 0
- Keeps optimizer and scheduler in initial state
- Used for transfer learning or multi-stage training

**Multi-Stage Training Resume** [models/tts/base/tts_trainer.py:163-180]():

Special handling for VALL-E stage 2 training:
- If `train_stage == 2` and no stage 2 checkpoints exist
- Loads AR model checkpoint via `ar_model_ckpt_dir` argument
- Sets `resume_type = "finetune"` to initialize NAR decoder training

Sources: [models/tts/base/tts_trainer.py:161-194, 297-335, 387-435](), [models/tts/valle/valle_trainer.py:355-367]()

## Multi-Stage Training

Some models like VALL-E require training different components sequentially. The infrastructure provides multi-stage training support.

### Multi-Stage Architecture

```mermaid
graph TB
    subgraph Stage1["Stage 1: AR Decoder Training"]
        Config1["train_stage: 1<br/>egs/tts/VALLE/exp_config.json:27"]
        Params1["stage_parameters(1)<br/>Get AR decoder parameters only"]
        Train1["Train AR decoder<br/>Text → Semantic codes"]
        Save1["Save AR checkpoint<br/>ar_model_ckpt_dir"]
    end
    
    subgraph Stage2["Stage 2: NAR Decoder Training"]
        Config2["train_stage: 2"]
        LoadAR["Load AR checkpoint<br/>finetune mode"]
        Params2["stage_parameters(2)<br/>Get NAR decoder parameters only"]
        Train2["Train NAR decoders<br/>Semantic → Acoustic codes"]
        Save2["Save complete model"]
    end
    
    Config1 --> Params1
    Params1 --> Train1
    Train1 --> Save1
    Save1 -.->|ar_model_ckpt_dir| LoadAR
    Config2 --> LoadAR
    LoadAR --> Params2
    Params2 --> Train2
    Train2 --> Save2
```

**Training Stage Configuration**

The `train_stage` parameter [models/tts/valle/valle_trainer.py:355-367]() controls which model components are trainable:

| Stage | Description | Parameters |
|-------|-------------|------------|
| 0 | Train all modules | All model parameters |
| 1 | AR Decoder only | Auto-regressive transformer parameters |
| 2 | NAR Decoder(s) only | Non-autoregressive transformer parameters |

**Stage-Specific Parameter Selection**

During optimizer construction [models/tts/valle/valle_trainer.py:38-45]():

```python
if self.args.train_stage:
    model_parameters = model.stage_parameters(self.args.train_stage)
else:
    model_parameters = self.model.parameters()
```

The model implements `stage_parameters()` and `stage_named_parameters()` methods to return only the parameters for the specified stage.

**Stage Transition Workflow**

1. **Stage 1 Training**:
   - Set `train_stage: 1` in config
   - Train until convergence
   - Save checkpoint to known location

2. **Stage 2 Initialization**:
   - Set `train_stage: 2` in config
   - Specify `ar_model_ckpt_dir` pointing to stage 1 checkpoint
   - System automatically loads AR weights in finetune mode [models/tts/base/tts_trainer.py:167-179]()

3. **Stage 2 Training**:
   - AR decoder weights frozen
   - Only NAR decoder parameters updated
   - Can resume stage 2 training normally if interrupted

**Command Line Arguments** [models/tts/valle/valle_trainer.py:355-367]():

- `--train_stage`: Specify which stage (0, 1, or 2)
- `--ar_model_ckpt_dir`: Path to AR model checkpoint for stage 2 initialization

Sources: [models/tts/valle/valle_trainer.py:38-45, 355-367](), [models/tts/base/tts_trainer.py:163-180](), [egs/tts/VALLE/exp_config.json:27]()

## Logging and Monitoring

The training infrastructure integrates with TensorBoard and Weights & Biases for comprehensive monitoring.

### Logging Architecture

| Log Level | Frequency | Content | Method |
|-----------|-----------|---------|--------|
| Step | Every gradient update | Loss components, learning rate | `accelerator.log()` [models/tts/base/tts_trainer.py:521-524]() |
| Epoch | Every epoch | Epoch average losses | `accelerator.log()` [models/tts/base/tts_trainer.py:360-372]() |
| Checkpoint | On save | Training state, hyperparameters | `__dump_cfg()` [models/tts/base/tts_trainer.py:611-620]() |

**Step-Level Logging** [models/tts/valle/valle_trainer.py:178-191]():

For each optimizer step, logs:
- Individual loss components (if dict returned by `_train_step`)
- Total training loss
- Current learning rate: `scheduler.get_last_lr()[0]`

**Epoch-Level Logging** [models/tts/base/tts_trainer.py:356-382]():

After each epoch, logs:
- Training losses averaged over epoch
- Validation losses averaged over validation set
- Separate log entries for each loss component

**Tracker Configuration**

Set via `cfg.train.tracker` in configuration. Initializes tracking backend during accelerator setup [models/tts/base/tts_trainer.py:213-214]():

```python
self.accelerator.init_trackers(self.args.exp_name)
```

**Log Directory Structure**

```
{log_dir}/{exp_name}/
├── log/                    # TensorBoard logs
├── checkpoint/            # Model checkpoints
│   ├── epoch-0001_step-0000100_loss-3.456789/
│   └── epoch-0002_step-0000200_loss-2.345678/
└── args.json             # Saved configuration
```

Sources: [models/tts/base/tts_trainer.py:195-214, 356-382, 611-620](), [models/tts/valle/valle_trainer.py:178-191]()

---

# Page: Model Training Workflows

# Model Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/svc/inference.py](bins/svc/inference.py)
- [config/valle.json](config/valle.json)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VALLE/exp_config.json](egs/tts/VALLE/exp_config.json)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/base/base_sampler.py](models/base/base_sampler.py)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [models/tts/base/tts_trainer.py](models/tts/base/tts_trainer.py)
- [models/tts/valle/valle_dataset.py](models/tts/valle/valle_dataset.py)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/valle/valle_trainer.py](models/tts/valle/valle_trainer.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This page documents the training workflows implemented in Amphion, including training from scratch, resuming interrupted training, fine-tuning from existing checkpoints, multi-stage training procedures, and advanced techniques like consistency distillation. For information about the training infrastructure components (trainers, datasets, optimizers), see [Training Infrastructure](#7.1). For inference procedures, see [Inference Pipeline Overview](#8.1).

## Overview of Training Modes

Amphion supports three primary training modes that apply across all model types (TTS, VC, SVC):

| Mode | Description | Use Case |
|------|-------------|----------|
| **Train from Scratch** | Initialize model with random weights and train | Starting a new experiment |
| **Resume** | Continue training from a checkpoint, loading all training states (optimizer, scheduler, random states) | Interrupted training, extending training epochs |
| **Finetune** | Load only model weights from a checkpoint, reinitialize training states | Adapting a pretrained model to new data or tasks |

All training workflows follow a common execution pattern through shell scripts (e.g., `run.sh`) that invoke `bins/tts/train.py` or `bins/svc/train.py` with appropriate arguments.

**Sources:** [egs/tts/VITS/README.md:99-139](), [egs/tts/VALLE/README.md:95-157](), [models/tts/base/tts_trainer.py:161-194]()

## Training Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialization: run.sh --stage 2
    
    Initialization --> CheckResume: Parse arguments
    
    CheckResume --> TrainFromScratch: --resume false (default)
    CheckResume --> LoadCheckpoint: --resume true
    
    LoadCheckpoint --> DetermineCheckpoint: checkpoint_path specified?
    DetermineCheckpoint --> LoadLatest: No (default)
    DetermineCheckpoint --> LoadSpecific: Yes (--resume_from_ckpt_path)
    
    LoadLatest --> DetermineMode: Load latest checkpoint
    LoadSpecific --> DetermineMode: Load specified checkpoint
    
    DetermineMode --> ResumeTraining: --resume_type resume (default)
    DetermineMode --> FinetuneTraining: --resume_type finetune
    
    TrainFromScratch --> InitializeModel: Random weights
    ResumeTraining --> RestoreFullState: Load model + optimizer + scheduler + step/epoch
    FinetuneTraining --> LoadModelOnly: Load only model weights
    
    InitializeModel --> TrainingLoop
    RestoreFullState --> TrainingLoop: Continue from saved step
    LoadModelOnly --> TrainingLoop: Start from step 0
    
    TrainingLoop --> SaveCheckpoint: Every N steps/epochs
    SaveCheckpoint --> TrainingLoop
    TrainingLoop --> [*]: Max epochs reached
```

**Key Implementation Details:**

- **Checkpoint Loading Logic:** The `_load_model` method in [models/tts/base/tts_trainer.py:297-335]() handles both resume and finetune modes. When `resume_type="resume"`, it calls `self.accelerator.load_state(checkpoint_path)` to restore all training states. When `resume_type="finetune"`, it only loads model weights via `torch.load`.

- **Checkpoint Selection:** If no specific checkpoint path is provided, the system automatically selects the latest checkpoint by sorting directory names [models/tts/base/tts_trainer.py:304-306]().

- **State Restoration:** For resume mode, the epoch and step counters are extracted from the checkpoint directory name and incremented [models/tts/base/tts_trainer.py:311-312]().

**Sources:** [models/tts/base/tts_trainer.py:161-194](), [models/tts/base/tts_trainer.py:297-335](), [egs/tts/VITS/run.sh:86-118]()

## Training from Scratch

Training a new model from scratch involves specifying an experiment name and running the training stage:

```bash
sh egs/tts/VITS/run.sh --stage 2 --name [YourExptName]
```

### Initialization Sequence

The initialization process is orchestrated by `TTSTrainer.__init__`:

1. **Accelerator Setup:** Initialize HuggingFace Accelerate for distributed training [models/tts/base/tts_trainer.py:39-41]()
2. **Dataset Building:** Construct train and validation dataloaders [models/tts/base/tts_trainer.py:96-101]()
3. **Model Building:** Call model-specific `_build_model()` method [models/tts/base/tts_trainer.py:108-117]()
4. **Optimizer & Scheduler:** Initialize training components [models/tts/base/tts_trainer.py:120-128]()
5. **Criterion Building:** Set up loss functions [models/tts/base/tts_trainer.py:131-136]()
6. **Accelerate Preparation:** Wrap components for distributed training [models/tts/base/tts_trainer.py:143-147]()

### Training Loop

The main training loop is implemented in `train_loop()` [models/tts/base/tts_trainer.py:338-470]():

```mermaid
graph TD
    Start["train_loop()"] --> DumpConfig["Dump config to exp_dir"]
    DumpConfig --> EpochLoop["while epoch < max_epoch"]
    
    EpochLoop --> TrainEpoch["_train_epoch()"]
    TrainEpoch --> ValidEpoch["_valid_epoch()"]
    ValidEpoch --> LogMetrics["Log train/valid losses"]
    
    LogMetrics --> CheckSave{"Checkpoint<br/>stride hit?"}
    CheckSave -->|Yes| SaveState["accelerator.save_state(path)"]
    CheckSave -->|No| UpdateEpoch
    SaveState --> ManageOld["Remove old checkpoints<br/>based on keep_last"]
    ManageOld --> UpdateEpoch["epoch += 1"]
    
    UpdateEpoch --> EpochLoop
    EpochLoop -->|epoch >= max_epoch| SaveFinal["Save final checkpoint"]
    SaveFinal --> End["accelerator.end_training()"]
```

Each training epoch processes batches via `_train_epoch()` [models/tts/base/tts_trainer.py:473-544](), which:
- Sets model to train mode
- Iterates through train_dataloader with tqdm progress bar
- Performs forward pass via `_train_step(batch)`
- Accumulates gradients and updates optimizer/scheduler
- Logs step-level metrics to tensorboard

**Sources:** [models/tts/base/tts_trainer.py:33-147](), [models/tts/base/tts_trainer.py:338-470](), [models/tts/base/tts_trainer.py:473-544]()

## Resume and Finetune Workflows

### Resume Training

To resume training from an interrupted experiment:

```bash
sh egs/tts/VITS/run.sh --stage 2 --name [YourExptName] --resume true
```

This continues training from the latest checkpoint, preserving:
- Model weights
- Optimizer state (momentum, learning rate)
- Scheduler state (warmup steps completed)
- Random number generator states
- Current epoch and step counters

### Finetune from Another Checkpoint

To adapt a pretrained model to new data:

```bash
sh egs/tts/VITS/run.sh --stage 2 --name [NewExptName] \
    --resume true \
    --resume_from_ckpt_path "path/to/pretrained/checkpoint" \
    --resume_type "finetune"
```

The key difference: finetune mode resets the optimizer and scheduler, allowing the model to adapt to potentially different data distributions or learning rate schedules.

### Common Scenarios

| Scenario | `--resume` | `--resume_from_ckpt_path` | `--resume_type` |
|----------|-----------|---------------------------|-----------------|
| Machine crashed, restart training | `true` | (empty) | (empty) |
| Latest model overfitting, revert to earlier checkpoint | `true` | Specific checkpoint path | (empty) |
| Adapt model from another experiment | `true` | Another experiment's checkpoint | `"finetune"` |
| Add more training data to existing model | `true` | Latest checkpoint | `"finetune"` |

**Sources:** [egs/tts/VITS/README.md:99-139](), [models/tts/base/tts_trainer.py:161-194](), [egs/svc/MultipleContentsSVC/README.md:167-206]()

## Multi-Stage Training: VALL-E AR/NAR

VALL-E requires a two-stage training procedure where the Auto-Regressive (AR) model is trained first, followed by the Non-Auto-Regressive (NAR) model.

```mermaid
graph TB
    subgraph Stage1["Stage 1: AR Decoder Training"]
        S1Start["--model_train_stage 1"] --> S1Build["Build VALLE model"]
        S1Build --> S1Params["stage_parameters(stage=1):<br/>Returns only AR decoder params"]
        S1Params --> S1Train["Train AR model:<br/>Text + Phone → Semantic codes<br/>(1st quantizer layer)"]
        S1Train --> S1Save["Save AR checkpoint"]
    end
    
    subgraph Stage2["Stage 2: NAR Decoder Training"]
        S2Start["--model_train_stage 2<br/>--ar_model_ckpt_dir [AR checkpoint]"] --> S2Check{"Existing NAR<br/>checkpoints?"}
        S2Check -->|No| S2LoadAR["Load AR checkpoint in finetune mode"]
        S2Check -->|Yes| S2Resume["Resume NAR training"]
        S2LoadAR --> S2Build["Build VALLE model"]
        S2Resume --> S2Build
        S2Build --> S2Params["stage_parameters(stage=2):<br/>Returns only NAR decoder params"]
        S2Params --> S2Train["Train NAR model:<br/>Semantic codes → Acoustic codes<br/>(quantizer layers 2-8)"]
        S2Train --> S2Save["Save NAR checkpoint"]
    end
    
    S1Save -->|Provide path| S2Start
```

### Stage 1: AR Decoder Training

The AR stage trains the model to generate the first quantizer layer of acoustic tokens autoregressively:

```bash
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 1 --name valle_ar
```

**Key Implementation:**
- `--train_stage 1` argument triggers AR-only training [models/tts/valle/valle_trainer.py:355-361]()
- The optimizer is built using only AR decoder parameters via `model.stage_parameters(1)` [models/tts/valle/valle_trainer.py:43]()
- Training loss comes from the AR decoder's cross-entropy loss on the first quantizer

### Stage 2: NAR Decoder Training

The NAR stage trains the model to predict quantizer layers 2-8 in parallel:

```bash
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 2 \
    --ar_model_ckpt_dir path/to/valle_ar/checkpoint \
    --name valle_nar
```

**Key Implementation:**
- The `_check_resume()` method detects `train_stage == 2` and automatically loads the AR checkpoint if no NAR checkpoints exist [models/tts/base/tts_trainer.py:161-193]()
- `--ar_model_ckpt_dir` specifies the AR checkpoint path [models/tts/valle/valle_trainer.py:362-367]()
- The system sets `resume_type="finetune"` to load only model weights (freezing AR, training NAR) [models/tts/base/tts_trainer.py:175-176]()
- NAR parameters are selected via `model.stage_parameters(2)` [models/tts/valle/valle_trainer.py:43]()

### Training Step Implementation

The `_train_step()` method in VALLETrainer handles both stages:

```python
# models/tts/valle/valle_trainer.py:219-248
loss, losses = self.model(
    x=text_tokens,
    x_lens=text_tokens_lens,
    y=audio_features,
    y_lens=audio_features_lens,
    train_stage=self.args.train_stage,  # 1 for AR, 2 for NAR
)
```

The `train_stage` argument determines which decoder is trained and which loss is computed.

**Sources:** [egs/tts/VALLE/README.md:75-153](), [models/tts/valle/valle_trainer.py:25-68](), [models/tts/valle/valle_trainer.py:355-367](), [models/tts/base/tts_trainer.py:161-193]()

## Consistency Distillation: DiffComoSVC

DiffComoSVC implements a two-phase training procedure: first train a teacher diffusion model, then distill it into a one-step student model using consistency distillation.

```mermaid
graph TB
    subgraph Phase1["Phase 1: Teacher Model Training"]
        T1["Set distill: false in config"] --> T2["Train DiffWaveNetSVC with<br/>Karras diffusion schedule<br/>(σ_min=0.002, σ_max=80, ρ=7)"]
        T2 --> T3["Teacher uses 40 inference steps<br/>Generates high-quality samples"]
        T3 --> T4["Save teacher checkpoint"]
    end
    
    subgraph Phase2["Phase 2: Consistency Distillation"]
        S1["Set distill: true in config<br/>Set teacher_model_path"] --> S2["Load teacher model weights"]
        S2 --> S3["Freeze condition encoder<br/>+ conformer"]
        S3 --> S4["Initialize student diffusion decoder<br/>Update via EMA from teacher"]
        S4 --> S5["Training iteration:<br/>1. Sample timesteps (t, t+1)<br/>2. Teacher forward pass<br/>3. Student forward pass<br/>4. Consistency loss<br/>5. EMA update student"]
        S5 --> S6["Student achieves 1-step sampling<br/>~40x faster than teacher"]
    end
    
    T4 -->|Provide checkpoint path| S1
    
    style T2 fill:#f9f9f9
    style S5 fill:#f9f9f9
```

### Phase 1: Teacher Model Training

Train a standard diffusion model as the teacher:

```bash
# Configure exp_config.json
{
  "model": {
    "comosvc": {
      "distill": false,
      "P_mean": -1.2,
      "P_std": 1.2,
      "sigma_data": 0.5,
      "sigma_min": 0.002,
      "sigma_max": 80,
      "rho": 7,
      "n_timesteps": 40
    }
  }
}

# Train teacher
sh egs/svc/DiffComoSVC/run.sh --stage 2 --name teacher_model
```

The teacher model uses Karras diffusion parameterization [egs/svc/DiffComoSVC/README.md:84-104]() with 40 denoising steps during inference for high-quality output.

### Phase 2: Student Model Distillation

Distill the teacher into a one-step model:

```bash
# Configure exp_config.json
{
  "model": {
    "teacher_model_path": "path/to/teacher/checkpoint/pytorch_model.bin",
    "comosvc": {
      "distill": true,
      "P_mean": -1.2,
      "P_std": 1.2,
      "sigma_data": 0.5,
      "sigma_min": 0.002,
      "sigma_max": 80,
      "rho": 7,
      "n_timesteps": 40
    }
  }
}

# Train student
sh egs/svc/DiffComoSVC/run.sh --stage 2 --name student_model
```

**Key Implementation Details:**

- **Frozen Components:** The condition encoder and conformer from the teacher are frozen; only the diffusion decoder is updated [egs/svc/DiffComoSVC/README.md:136-162]()
- **EMA Update:** Student model parameters are updated via exponential moving average from the teacher
- **Consistency Loss:** The student learns to match the teacher's one-step denoising trajectory with the teacher's multi-step trajectory
- **Inference Speedup:** Student performs 1-step sampling vs. teacher's 40 steps, achieving ~40× acceleration [egs/svc/DiffComoSVC/README.md:222-229]()

**Sources:** [egs/svc/DiffComoSVC/README.md:1-234](), [egs/svc/DiffComoSVC/README.md:80-134](), [egs/svc/DiffComoSVC/README.md:136-192]()

## Dynamic Batching

Amphion implements dynamic batching for variable-length sequences, particularly important for VALL-E training where utterances vary significantly in length.

### Enabling Dynamic Batching

Dynamic batching is configured via the training configuration:

```json
{
  "train": {
    "use_dynamic_batchsize": true,
    "max_tokens": 4000,
    "max_sentences": 10
  }
}
```

When enabled, the `_build_dataloader()` method in VALLETrainer uses `batch_by_size()` instead of fixed-size batching [models/tts/valle/valle_trainer.py:265-325]().

### Batch Construction Algorithm

```mermaid
graph TD
    Start["batch_by_size(indices, num_tokens_fn,<br/>max_tokens, max_sentences)"] --> Init["Initialize: batch=[], sample_len=0"]
    Init --> Loop["For each index i in indices"]
    
    Loop --> GetTokens["num_tokens = num_tokens_fn(i)"]
    GetTokens --> UpdateLen["sample_len = max(sample_len, num_tokens)"]
    UpdateLen --> CalcTotal["total_tokens = len(batch) + 1 × sample_len"]
    
    CalcTotal --> CheckFull{"_is_batch_full?<br/>len(batch)==max_sentences<br/>OR total_tokens>max_tokens"}
    CheckFull -->|Yes| EmitBatch["Emit current batch<br/>Reset batch=[]"]
    CheckFull -->|No| AddToBatch["Add index i to batch"]
    
    EmitBatch --> AddToBatch
    AddToBatch --> Loop
    Loop -->|End| EmitFinal["Emit final batch if non-empty"]
    EmitFinal --> Return["Return list of batches"]
```

**Key Properties:**

- **Max Tokens Constraint:** Each batch contains at most `max_tokens` total tokens, where tokens = batch_size × max_sequence_length_in_batch [models/tts/valle/valle_dataset.py:228-292]()
- **Max Sentences Constraint:** Each batch contains at most `max_sentences` utterances
- **Bucketing:** Indices are sorted by length before batching, so similar-length sequences are grouped together
- **Efficiency:** Reduces padding overhead compared to fixed-size batching

### VALLEDataset Integration

The `VALLEDataset` class computes frame counts for each utterance:

```python
# models/tts/valle/valle_dataset.py:102-107
def get_num_frames(self, index):
    utt_info = self.metadata[index]
    return int(
        utt_info["Duration"]
        * (self.cfg.preprocess.sample_rate // self.cfg.preprocess.codec_hop_size)
    )
```

This function is passed to `batch_by_size()` as `num_tokens_fn` to determine the token count for each sample [models/tts/valle/valle_trainer.py:276]().

### VariableSampler

The `VariableSampler` wraps the dynamically-constructed batches for iteration:

```python
# models/base/base_sampler.py:139-169
class VariableSampler(BatchSampler):
    def __init__(self, batches, drop_last: bool, use_random_sampler=False):
        self.data_list = batches  # Pre-constructed batches
        if use_random_sampler:
            self.sampler = RandomSampler(batches)
        else:
            self.sampler = SequentialSampler(batches)
```

During training, batches are shuffled for randomness while maintaining the efficient grouping within each batch [models/tts/valle/valle_dataset.py:282-283]().

**Sources:** [models/tts/valle/valle_dataset.py:228-292](), [models/tts/valle/valle_trainer.py:265-325](), [models/base/base_sampler.py:139-169](), [egs/tts/VALLE/exp_config.json:29-31]()

## Distributed Training with Accelerate

All training workflows support distributed training via HuggingFace Accelerate.

### Accelerator Initialization

The accelerator is initialized in `_init_accelerator()` [models/tts/base/tts_trainer.py:195-214]():

```python
self.accelerator = accelerate.Accelerator(
    gradient_accumulation_steps=self.cfg.train.gradient_accumulation_step,
    log_with=self.cfg.train.tracker,  # tensorboard, wandb, etc.
    project_config=project_config,
    kwargs_handlers=[kwargs],  # DistributedDataParallelKwargs
)
```

### Component Wrapping

Training components are wrapped by accelerate in `_accelerator_prepare()` [models/tts/base/tts_trainer.py:216-241]():

1. **Dataloaders:** Train and validation dataloaders
2. **Model:** Single model or dictionary of models
3. **Optimizer:** Single optimizer or dictionary of optimizers
4. **Scheduler:** Single scheduler or dictionary of schedulers

For VALLETrainer with dynamic batching, only the model, optimizer, and scheduler are wrapped; dataloaders are manually constructed [models/tts/valle/valle_trainer.py:327-353]().

### Multi-GPU Execution

To run training on multiple GPUs:

```bash
# Specify GPUs via environment variable
CUDA_VISIBLE_DEVICES="0,1,2,3" sh egs/tts/VITS/run.sh --stage 2 --name multi_gpu_expt

# Or via --gpu argument
sh egs/tts/VITS/run.sh --stage 2 --name multi_gpu_expt --gpu "0,1,2,3"
```

Accelerate automatically:
- Distributes batches across GPUs
- Synchronizes gradients via `DistributedDataParallel`
- Handles checkpoint saving/loading on the main process only
- Manages process-level barriers with `accelerator.wait_for_everyone()`

### Gradient Accumulation

Gradient accumulation is controlled via configuration:

```json
{
  "train": {
    "gradient_accumulation_step": 4
  }
}
```

The training loop accumulates gradients over multiple batches before updating:

```python
# models/tts/base/tts_trainer.py:496-511
with self.accelerator.accumulate(self.model):
    total_loss, train_losses, _ = self._train_step(batch)
    # Backward pass handled by accelerate

if self.batch_count % self.cfg.train.gradient_accumulation_step == 0:
    self.scheduler.step()
    self.step += 1
```

This effectively increases the batch size by `gradient_accumulation_step` without increasing memory usage.

**Sources:** [models/tts/base/tts_trainer.py:195-214](), [models/tts/base/tts_trainer.py:216-241](), [models/tts/valle/valle_trainer.py:327-353](), [models/tts/base/tts_trainer.py:496-511]()

## Optimizer and Scheduler Options

### Optimizer Selection

Amphion supports multiple optimizers, particularly for VALL-E training:

| Optimizer | Use Case | Key Parameters |
|-----------|----------|----------------|
| **ScaledAdam** | VALL-E training (default) | `lr=1e-4`, `clipping_scale=2.0` |
| **Eve** | Alternative for VALL-E | `lr=1e-4`, `target_rms=0.1` |
| **AdamW** | General TTS/SVC training | `lr=2e-4`, `weight_decay=1e-2` |
| **Adam** | Baseline optimizer | `lr=1e-4` |

The optimizer is built in `_build_optimizer()` [models/tts/valle/valle_trainer.py:37-97]():

```python
if self.cfg.train.optimizer == "ScaledAdam":
    optimizer = ScaledAdam(
        model_parameters,
        lr=self.cfg.train.base_lr,
        betas=(0.9, 0.95),
        clipping_scale=2.0,
        parameters_names=parameters_names,
    )
```

For multi-stage training, only the relevant stage's parameters are optimized [models/tts/valle/valle_trainer.py:43-45]().

### Scheduler Selection

| Scheduler | Use Case | Key Parameters |
|-----------|----------|----------------|
| **Eden** | VALL-E training | `warmup_batches`, `4` update intervals, `5000` base |
| **Noam** | Transformer-based models | `warmup_steps`, scales with `model_dim` |
| **Cosine** | General purpose | `warmup_steps`, `total_training_steps` |

The scheduler is built in `_build_scheduler()` [models/tts/valle/valle_trainer.py:99-124]():

```python
if self.cfg.train.scheduler.lower() == "eden":
    scheduler = Eden(
        self.optimizer, 5000, 4, 
        warmup_batches=self.cfg.train.warmup_steps
    )
elif self.cfg.train.scheduler.lower() == "cosine":
    scheduler = get_cosine_schedule_with_warmup(
        self.optimizer,
        num_warmup_steps=self.cfg.train.warmup_steps * self.accelerator.num_processes,
        num_training_steps=self.cfg.train.total_training_steps * self.accelerator.num_processes,
    )
```

The Eden scheduler is designed for speech synthesis and uses a custom step function [models/tts/valle/valle_trainer.py:162-163]().

**Sources:** [models/tts/valle/valle_trainer.py:37-97](), [models/tts/valle/valle_trainer.py:99-124](), [config/valle.json:42-47]()

## Checkpoint Management

### Checkpoint Saving

Checkpoints are saved at configurable intervals:

```json
{
  "train": {
    "save_checkpoint_stride": [5, 1],  // Save every 5 epochs, then every 1 epoch
    "keep_last": [2, 5]  // Keep last 2 of the first type, last 5 of the second
  }
}
```

The system maintains multiple checkpoint cadences simultaneously [models/tts/base/tts_trainer.py:76-83](), allowing both coarse-grained (e.g., every 5 epochs) and fine-grained (e.g., every epoch) checkpointing.

### Checkpoint Cleanup

Old checkpoints are automatically removed based on `keep_last` settings:

```python
# models/tts/base/tts_trainer.py:414-435
for idx in hit_dix:
    self.checkpoints_path[idx].append(path)
    while len(self.checkpoints_path[idx]) > self.keep_last[idx]:
        to_remove.append((idx, self.checkpoints_path[idx].pop(0)))

# Search conflicts - don't remove checkpoints used by multiple cadences
total = set()
for i in self.checkpoints_path:
    total |= set(i)
do_remove = set()
for idx, path in to_remove[::-1]:
    if path in total:
        self.checkpoints_path[idx].insert(0, path)  # Keep it
    else:
        do_remove.add(path)  # Safe to remove

for path in do_remove:
    shutil.rmtree(path, ignore_errors=True)
```

This ensures that checkpoints shared by multiple cadences are preserved.

### Checkpoint Directory Structure

```
ckpts/tts/[ExptName]/
├── checkpoint/
│   ├── epoch-0000_step-0001000_loss-2.345678/
│   │   ├── pytorch_model.bin           # Model weights
│   │   ├── optimizer.bin               # Optimizer state
│   │   ├── scheduler.bin               # Scheduler state
│   │   ├── random_states_0.pkl         # RNG states for GPU 0
│   │   ├── random_states_1.pkl         # RNG states for GPU 1
│   │   └── ckpts.json                  # Checkpoint history
│   ├── epoch-0005_step-0005000_loss-1.234567/
│   └── final_epoch-0020_step-0020000_loss-0.987654/
├── log/
│   └── tensorboard/                    # Tensorboard logs
├── args.json                           # Training configuration
├── spk2id.json                         # Speaker lookup table
└── symbols.dict                        # Phone symbol dictionary
```

**Sources:** [models/tts/base/tts_trainer.py:386-435](), [models/tts/base/tts_trainer.py:76-83](), [models/tts/base/tts_trainer.py:54-57]()

## Training Configuration Examples

### VALL-E Configuration

```json
{
  "base_config": "config/valle.json",
  "model_type": "VALLE",
  "train": {
    "use_dynamic_batchsize": true,
    "max_tokens": 4000,
    "max_sentences": 10,
    "train_stage": 1,
    "max_epoch": 20,
    "optimizer": "ScaledAdam",
    "scheduler": "cosine",
    "warmup_steps": 16000,
    "base_lr": 1e-4,
    "gradient_accumulation_step": 1
  }
}
```

**Sources:** [egs/tts/VALLE/exp_config.json:1-33](), [config/valle.json:38-55]()

### SVC Configuration

```json
{
  "model_type": "DiffWaveNetSVC",
  "train": {
    "batch_size": 32,
    "max_epoch": 100,
    "adamw": {
      "lr": 2.0e-4
    },
    "gradient_accumulation_step": 1,
    "save_checkpoint_stride": [10, 1],
    "keep_last": [3, 5]
  }
}
```

**Sources:** [egs/svc/MultipleContentsSVC/README.md:143-157](), [egs/svc/DiffComoSVC/README.md:106-117]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [models/tts/maskgct/README.md](models/tts/maskgct/README.md)
- [models/tts/maskgct/gradio_demo.py](models/tts/maskgct/gradio_demo.py)
- [models/tts/maskgct/maskgct_demo.ipynb](models/tts/maskgct/maskgct_demo.ipynb)
- [models/tts/maskgct/maskgct_inference.py](models/tts/maskgct/maskgct_inference.py)
- [models/tts/maskgct/maskgct_utils.py](models/tts/maskgct/maskgct_utils.py)
- [models/tts/maskgct/requirements.txt](models/tts/maskgct/requirements.txt)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This document describes the inference pipeline in Amphion, which is the process of generating audio outputs (speech or singing voice) from trained models. Inference takes input specifications (text, audio prompts, or source audio for conversion) and produces synthesized waveforms using trained acoustic models and vocoders.

For information about model training, see [Training](#7). For evaluation of generated audio, see [Evaluation and Metrics](#9).

---

## Overview of Inference Architecture

Amphion provides inference capabilities for multiple generation tasks:

- **Text-to-Speech (TTS)**: Synthesize speech from text input
- **Singing Voice Conversion (SVC)**: Convert singing voice from source to target speaker
- **Voice Conversion (VC)**: Convert speaking voice timbre and style

All inference workflows share a common architecture pattern, though specific implementations vary by model type.

### Common Inference Components

```mermaid
graph TB
    subgraph Input["Input Sources"]
        TextInput["Text Input<br/>(TTS)"]
        AudioPrompt["Audio Prompt<br/>(Zero-shot TTS)"]
        SourceAudio["Source Audio<br/>(SVC/VC)"]
    end
    
    subgraph BaseInference["Base Inference Classes"]
        TTSInference["TTSInference<br/>models/tts/base/tts_inferece.py"]
        SVCInference["SVCInference<br/>models/svc/base/svc_inference.py"]
    end
    
    subgraph ModelSpecific["Model-Specific Inference"]
        MaskGCTInfer["MaskGCT_Inference_Pipeline<br/>maskgct_utils.py"]
        VALLEInfer["VALLEInference<br/>valle_inference.py"]
        VitsInfer["VitsInference<br/>vits_inference.py"]
        DiffusionInfer["DiffusionInference<br/>diffusion_inference.py"]
    end
    
    subgraph Processing["Audio Processing"]
        FeatureExtract["Feature Extraction<br/>processors/"]
        ModelLoad["Model Loading<br/>_build_model()"]
        Generation["Audio Generation<br/>inference_for_batches()<br/>inference_for_single_utterance()"]
    end
    
    subgraph Output["Output"]
        AudioOut["Generated Audio<br/>.wav files"]
        Vocoder["Vocoder Synthesis<br/>(if needed)"]
    end
    
    TextInput --> TTSInference
    AudioPrompt --> TTSInference
    SourceAudio --> SVCInference
    
    TTSInference --> MaskGCTInfer
    TTSInference --> VALLEInfer
    TTSInference --> VitsInfer
    
    SVCInference --> DiffusionInfer
    SVCInference --> VitsInfer
    
    MaskGCTInfer --> FeatureExtract
    VALLEInfer --> FeatureExtract
    VitsInfer --> FeatureExtract
    DiffusionInfer --> FeatureExtract
    
    FeatureExtract --> ModelLoad
    ModelLoad --> Generation
    
    Generation --> Vocoder
    Vocoder --> AudioOut
    Generation -.->|End-to-end| AudioOut
    
    style BaseInference fill:#f9f9f9
    style ModelSpecific fill:#e8f4f8
    style Processing fill:#fff4e6
```

**Sources:** [models/tts/base/tts_inferece.py](), [models/svc/base/svc_inference.py](), [bins/tts/inference.py](), [bins/svc/inference.py]()

---

## Base Inference Infrastructure

### TTS Inference Base Class

The `TTSInference` class provides common functionality for all TTS models:

| Component | Method | Description |
|-----------|--------|-------------|
| Model Building | `_build_model()` | Abstract method implemented by each model |
| Dataset Loading | `_build_test_dataset()` | Constructs test dataset and collator |
| Checkpoint Loading | `_load_model()` | Loads trained model weights |
| Inference Modes | `inference_for_single_utterance()` | Single text-to-speech conversion |
| | `inference_for_batches()` | Batch processing from test dataset |
| Output Saving | `_save_generated_audio()` | Writes audio to disk |

**Sources:** [models/tts/base/tts_inferece.py:1-200]()

### SVC Inference Base Class

The `SVCInference` class provides common functionality for singing voice conversion:

| Component | Method | Description |
|-----------|--------|-------------|
| Model Building | `_build_model()` | Abstract method for acoustic model and vocoder |
| Feature Extraction | Inherits from processors | Extracts content, F0, energy features |
| Inference Pipeline | `_inference_each_batch()` | Processes each batch through model |
| Audio Segmentation | Uses `split_audio()` | Handles long audio files |
| Output Merging | Uses `merge_segments_encodec()` | Combines segmented outputs |

**Sources:** [models/svc/base/svc_inference.py](), [bins/svc/inference.py:1-266]()

---

## Model-Specific Inference Pipelines

### MaskGCT Inference Pipeline

MaskGCT uses a two-stage inference approach: Text-to-Semantic (T2S) and Semantic-to-Acoustic (S2A).

```mermaid
graph LR
    subgraph Input["Input Stage"]
        PromptWav["Prompt Audio<br/>16kHz + 24kHz"]
        PromptText["Prompt Text<br/>g2p_()"]
        TargetText["Target Text<br/>g2p_()"]
    end
    
    subgraph T2S["Text-to-Semantic Stage"]
        W2VBERT["W2V-BERT-2.0<br/>SeamlessM4TFeatureExtractor"]
        SemanticCodec["RepCodec<br/>semantic_codec.quantize()"]
        T2SModel["MaskGCT_T2S<br/>reverse_diffusion()"]
    end
    
    subgraph S2A["Semantic-to-Acoustic Stage"]
        S2A1Layer["MaskGCT_S2A (1-layer)<br/>s2a_model_1layer"]
        S2AFull["MaskGCT_S2A (full)<br/>s2a_model_full<br/>12 quantizers"]
        AcousticCodec["CodecEncoder/Decoder<br/>24kHz acoustic codes"]
    end
    
    subgraph Output["Output Stage"]
        VQ2EMB["vq2emb()<br/>n_quantizers=12"]
        CodecDec["codec_decoder()"]
        Audio["Generated Audio<br/>24kHz waveform"]
    end
    
    PromptWav -->|extract_features()| W2VBERT
    W2VBERT -->|normalize mean/std| SemanticCodec
    PromptText --> T2SModel
    TargetText --> T2SModel
    SemanticCodec --> T2SModel
    
    T2SModel -->|predict_semantic| S2A1Layer
    PromptWav -->|extract_acoustic_code()| AcousticCodec
    AcousticCodec --> S2A1Layer
    
    S2A1Layer -->|predict_1layer| S2AFull
    S2AFull -->|predict_full| VQ2EMB
    VQ2EMB --> CodecDec
    CodecDec --> Audio
```

**MaskGCT Inference Implementation:**

The `MaskGCT_Inference_Pipeline` class orchestrates the complete pipeline:

```python
# Key methods from models/tts/maskgct/maskgct_utils.py
class MaskGCT_Inference_Pipeline:
    def text2semantic(self, prompt_speech, prompt_text, prompt_language, 
                      target_text, target_language, target_len=None,
                      n_timesteps=50, cfg=2.5, rescale_cfg=0.75)
    
    def semantic2acoustic(self, combine_semantic_code, acoustic_code,
                          n_timesteps=[25,10,1,1,1,1,1,1,1,1,1,1],
                          cfg=2.5, rescale_cfg=0.75)
    
    def maskgct_inference(self, prompt_speech_path, prompt_text, 
                          target_text, language="en", target_len=None)
```

**Inference Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_timesteps` | 25 | T2S diffusion steps |
| `cfg` | 2.5 | Classifier-free guidance scale |
| `rescale_cfg` | 0.75 | CFG rescaling factor |
| `n_timesteps_s2a` | [25,10,1,...,1] | S2A diffusion steps per layer |
| `target_len` | Auto | Target duration in seconds (None for auto-predict) |

**Sources:** [models/tts/maskgct/maskgct_utils.py:75-278](), [models/tts/maskgct/maskgct_inference.py:1-91](), [models/tts/maskgct/gradio_demo.py:159-367]()

---

### VALL-E Inference Pipeline

VALL-E uses a two-stage auto-regressive (AR) and non-auto-regressive (NAR) generation approach with neural audio codecs.

```mermaid
graph TB
    subgraph Input["Input Processing"]
        Text["Text Input"]
        TextPrompt["Text Prompt"]
        AudioPrompt["Audio Prompt<br/>.wav file"]
        
        PhoneExtract["phoneExtractor<br/>extract_phone()"]
        PhoneIDCollate["phoneIDCollation<br/>get_phone_id_sequence()"]
        AudioTokenizer["AudioTokenizer<br/>EncodecModel 24kHz"]
    end
    
    subgraph ARStage["AR Stage: Phone → Semantic Tokens"]
        PhoneSeq["Phone ID Sequence<br/>torch.LongTensor"]
        PromptTokens["Prompt Acoustic Tokens<br/>encoded_frames"]
        ARModel["VALLE.inference()<br/>AR generation"]
        SemanticTokens["Semantic Tokens<br/>First quantizer layer"]
    end
    
    subgraph NARStage["NAR Stage: Semantic → Acoustic"]
        NARModel["VALLE NAR Decoder<br/>Parallel generation"]
        AcousticTokens["Acoustic Tokens<br/>8 quantizer layers"]
    end
    
    subgraph Decoding["Audio Decoding"]
        TokenDecoder["audio_tokenizer.decode()"]
        Waveform["Audio Waveform<br/>24kHz output"]
    end
    
    Text --> PhoneExtract
    TextPrompt --> PhoneExtract
    PhoneExtract --> PhoneIDCollate
    PhoneIDCollate --> PhoneSeq
    
    AudioPrompt --> AudioTokenizer
    AudioTokenizer --> PromptTokens
    
    PhoneSeq --> ARModel
    PromptTokens --> ARModel
    ARModel --> SemanticTokens
    
    SemanticTokens --> NARModel
    PromptTokens --> NARModel
    NARModel --> AcousticTokens
    
    AcousticTokens --> TokenDecoder
    TokenDecoder --> Waveform
```

**VALL-E Inference Implementation:**

Key method from `VALLEInference`:

```python
# models/tts/valle/valle_inference.py
def inference_one_clip(self, text, text_prompt, audio_file, save_name="pred"):
    # 1. Extract phone sequence
    phone_seq = phone_extractor.extract_phone(text)
    phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
    
    # 2. Extract acoustic tokens from prompt
    encoded_frames = tokenize_audio(self.audio_tokenizer, audio_file)
    audio_prompt_token = encoded_frames[0][0].transpose(2, 1)
    
    # 3. AR + NAR inference
    encoded_frames = self.model.inference(
        phone_id_seq, phone_id_seq_len, audio_prompt_token,
        enroll_x_lens=prompt_phone_id_seq_len,
        top_k=self.args.top_k, temperature=self.args.temperature
    )
    
    # 4. Decode to audio
    samples = self.audio_tokenizer.decode([(encoded_frames.transpose(2, 1), None)])
```

**Inference Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--top_k` | -100 | Top-k sampling (if > 0) |
| `--temperature` | 1.0 | Sampling temperature |
| `--continual` | False | Continual generation mode |
| `--copysyn` | False | Copy-synthesis mode for testing |

**Sources:** [models/tts/valle/valle_inference.py:1-238](), [utils/tokenizer.py:18-101]()

---

### VITS Inference Pipeline

VITS performs end-to-end inference directly from phonemes to waveform without an external vocoder.

```mermaid
graph TB
    subgraph Input["Input Processing"]
        TextIn["Text Input"]
        PhoneExt["phoneExtractor"]
        PhoneIDs["Phone ID Sequence<br/>intersperse() with blanks"]
        SpeakerID["Speaker ID<br/>(multi-speaker)"]
    end
    
    subgraph VITSModel["VITS Model: SynthesizerTrn"]
        TextEncoder["Text Encoder<br/>phone_seq → hidden"]
        PosteriorEncoder["Posterior Encoder<br/>(training only)"]
        FlowDecoder["Flow-based Decoder<br/>Normalizing flows"]
        HiFiGAN["HiFi-GAN Generator<br/>Waveform synthesis"]
    end
    
    subgraph InferParams["Inference Parameters"]
        NoiseScale["noise_scale<br/>default=0.667"]
        NoiseScaleW["noise_scale_w<br/>default=0.8"]
        LengthScale["length_scale<br/>default=1.0"]
    end
    
    subgraph Output["Direct Waveform Output"]
        Audio["y_hat: Generated Audio<br/>22050Hz"]
        Mask["mask: Valid length"]
    end
    
    TextIn --> PhoneExt
    PhoneExt --> PhoneIDs
    SpeakerID --> TextEncoder
    
    PhoneIDs --> TextEncoder
    TextEncoder --> FlowDecoder
    
    NoiseScale --> FlowDecoder
    NoiseScaleW --> FlowDecoder
    LengthScale --> FlowDecoder
    
    FlowDecoder --> HiFiGAN
    HiFiGAN --> Audio
    HiFiGAN --> Mask
```

**VITS Inference Implementation:**

```python
# models/tts/vits/vits_inference.py
class VitsInference(TTSInference):
    def inference_for_single_utterance(self, 
                                       noise_scale=0.667, 
                                       noise_scale_w=0.8, 
                                       length_scale=1):
        # 1. Convert text to phone IDs
        phone_seq = phone_extractor.extract_phone(text)
        phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
        
        # 2. Prepare speaker ID (if multi-speaker)
        if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
            speaker_id = torch.from_numpy(np.array([spk2id[speaker_name]]))
        
        # 3. Direct inference to waveform
        outputs = self.model.infer(
            x_tst, x_tst_lengths, sid=speaker_id,
            noise_scale=noise_scale,
            noise_scale_w=noise_scale_w,
            length_scale=length_scale
        )
        
        audio = outputs["y_hat"][0, 0].data.cpu().float().numpy()
```

**VITS Key Features:**

- **End-to-End**: No separate vocoder needed
- **Stochastic Duration**: Controlled by `noise_scale_w`
- **Waveform Variability**: Controlled by `noise_scale`
- **Duration Control**: Controlled by `length_scale`

**Sources:** [models/tts/vits/vits_inference.py:1-164](), [egs/tts/VITS/README.md:144-210]()

---

### SVC Diffusion-Based Inference

Diffusion-based singing voice conversion uses iterative denoising to generate mel-spectrograms.

```mermaid
graph TB
    subgraph InputFeatures["Input Feature Extraction"]
        SourceAudio["Source Audio<br/>singing voice"]
        ContentExt["Content Extractor<br/>Whisper/ContentVec"]
        F0Ext["F0 Extractor<br/>Pitch contour"]
        EnergyExt["Energy Extractor<br/>RMS energy"]
        SpeakerEmb["Speaker Embedding<br/>Target speaker ID"]
    end
    
    subgraph ConditionEnc["Condition Encoder"]
        F0Input["F0 features"]
        EnergyInput["Energy features"]
        SpeakerInput["Speaker embedding"]
        CondEncoder["ConditionEncoder<br/>models/modules/encoder/"]
        CondOut["Conditioning Signal"]
    end
    
    subgraph DiffusionPipeline["Diffusion Inference Pipeline"]
        Scheduler["Scheduler<br/>DDPM/DDIM/PNDM"]
        NoiseInit["Random Noise<br/>torch.randn_like(mel)"]
        DiffModel["DiffusionWrapper<br/>Bidirectional CNN"]
        Denoise["Iterative Denoising<br/>n_timesteps steps"]
    end
    
    subgraph VocoderStage["Vocoder Synthesis"]
        MelOut["Predicted Mel-Spectrogram"]
        BigVGAN["BigVGAN Vocoder<br/>pretrained/bigvgan"]
        AudioOut["Converted Audio"]
    end
    
    SourceAudio --> ContentExt
    SourceAudio --> F0Ext
    SourceAudio --> EnergyExt
    
    ContentExt --> CondEncoder
    F0Ext --> F0Input
    EnergyExt --> EnergyInput
    SpeakerEmb --> SpeakerInput
    
    F0Input --> CondEncoder
    EnergyInput --> CondEncoder
    SpeakerInput --> CondEncoder
    CondEncoder --> CondOut
    
    CondOut --> DiffModel
    NoiseInit --> Scheduler
    Scheduler --> Denoise
    Denoise --> DiffModel
    DiffModel --> MelOut
    
    MelOut --> BigVGAN
    BigVGAN --> AudioOut
```

**Diffusion Inference Implementation:**

```python
# models/svc/diffusion/diffusion_inference.py
class DiffusionInference(SVCInference):
    def __init__(self, args, cfg, infer_type):
        # Initialize scheduler (DDPM, DDIM, or PNDM)
        if cfg.inference.diffusion.scheduler.lower() == "ddpm":
            self.scheduler = DDPMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "ddim":
            self.scheduler = DDIMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "pndm":
            self.scheduler = PNDMScheduler(**settings)
        
        # Build inference pipeline
        self.pipeline = DiffusionInferencePipeline(
            self.model[1], self.scheduler, args.diffusion_inference_steps
        )
    
    def _inference_each_batch(self, batch_data):
        conditioner = self.model[0](batch_data)  # ConditionEncoder
        noise = torch.randn_like(batch_data["mel"], device=device)
        y_pred = self.pipeline(noise, conditioner)  # Denoise
        return y_pred
```

**Diffusion Inference Parameters:**

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `scheduler` | Denoising scheduler | DDPM, DDIM, PNDM |
| `diffusion_inference_steps` | Number of denoising steps | 40-1000 |
| `num_inference_timesteps` | Timestep schedule | Same as training or reduced |

**Sources:** [models/svc/diffusion/diffusion_inference.py:1-64](), [bins/svc/inference.py:128-139]()

---

### DiffComoSVC Inference (Consistency Model)

DiffComoSVC uses consistency distillation for 1-step singing voice conversion.

```mermaid
graph TB
    subgraph TeacherModel["Teacher Model (Training)"]
        TeacherConformer["Conformer Encoder<br/>6 layers, coarse mel"]
        TeacherDiffusion["Karras Diffusion<br/>40 steps"]
    end
    
    subgraph StudentModel["Student Model (Inference)"]
        StudentConformer["Frozen Conformer<br/>From teacher"]
        StudentDiffusion["Consistency Model<br/>1-step sampling"]
    end
    
    subgraph InferenceFlow["Inference Execution"]
        InputFeats["Input Features<br/>Content + F0 + Speaker"]
        CondEnc["Condition Encoder<br/>Frozen from teacher"]
        CoarseMel["Coarse Mel-Spectrogram<br/>Conformer output"]
        OnestepGen["1-Step Generation<br/>Consistency decoder"]
        OutputMel["Final Mel-Spectrogram"]
    end
    
    subgraph Comparison["Inference Speed Comparison"]
        TeacherSpeed["Teacher: 40 steps<br/>~2-3s per utterance"]
        StudentSpeed["Student: 1 step<br/>~0.05-0.1s per utterance"]
    end
    
    InputFeats --> CondEnc
    CondEnc --> StudentConformer
    StudentConformer --> CoarseMel
    CoarseMel --> OnestepGen
    OnestepGen --> OutputMel
    
    TeacherConformer -.->|Distilled| StudentConformer
    TeacherDiffusion -.->|Distilled| StudentDiffusion
```

**DiffComoSVC Configuration:**

```json
// config/comosvc.json
"comosvc": {
    "distill": true,  // Student model uses distillation
    "inference_steps": 40  // Teacher model steps (student always 1)
}
```

**Sources:** [egs/svc/DiffComoSVC/README.md:1-234](), [models/svc/comosvc/comosvc_inference.py]()

---

## Inference Execution Workflows

### Command-Line Inference

All models support command-line inference through shell scripts:

```bash
# TTS Inference (VITS example)
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/tts/[ExptName] \
    --infer_output_dir ckpts/tts/[ExptName]/result \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_speaker_name "speaker_name"  # For multi-speaker

# SVC Inference (MultipleContentsSVC example)
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[ExptName] \
    --infer_output_dir ckpts/svc/[ExptName]/result \
    --infer_source_audio_dir [AudioFolder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift"
```

**Common Arguments:**

| Argument | Used In | Description |
|----------|---------|-------------|
| `--infer_expt_dir` | All | Checkpoint directory |
| `--infer_output_dir` | All | Output audio directory |
| `--infer_mode` | TTS | "single" or "batch" |
| `--infer_text` | TTS | Text to synthesize (single mode) |
| `--infer_dataset` | TTS | Dataset name (batch mode) |
| `--infer_testing_set` | TTS | "test" or "golden_test" |
| `--infer_speaker_name` | TTS | Target speaker (multi-speaker) |
| `--infer_source_audio_dir` | SVC/VC | Source audio folder |
| `--infer_target_speaker` | SVC/VC | Target speaker name |
| `--infer_key_shift` | SVC/VC | Pitch shift in semitones |

**Sources:** [egs/tts/VITS/run.sh:120-179](), [egs/svc/VitsSVC/run.sh:113-160](), [egs/svc/MultipleContentsSVC/README.md:210-238]()

---

### Programmatic Inference

Models can be used programmatically through Python APIs:

#### MaskGCT Programmatic Usage

```python
# models/tts/maskgct/maskgct_inference.py
from models.tts.maskgct.maskgct_utils import *

# 1. Build models
device = torch.device("cuda:0")
semantic_model, semantic_mean, semantic_std = build_semantic_model(device)
semantic_codec = build_semantic_codec(cfg.model.semantic_codec, device)
codec_encoder, codec_decoder = build_acoustic_codec(cfg.model.acoustic_codec, device)
t2s_model = build_t2s_model(cfg.model.t2s_model, device)
s2a_model_1layer = build_s2a_model(cfg.model.s2a_model.s2a_1layer, device)
s2a_model_full = build_s2a_model(cfg.model.s2a_model.s2a_full, device)

# 2. Load checkpoints (from HuggingFace)
safetensors.torch.load_model(semantic_codec, semantic_code_ckpt)
# ... load other models

# 3. Create inference pipeline
pipeline = MaskGCT_Inference_Pipeline(
    semantic_model, semantic_codec, codec_encoder, codec_decoder,
    t2s_model, s2a_model_1layer, s2a_model_full,
    semantic_mean, semantic_std, device
)

# 4. Run inference
recovered_audio = pipeline.maskgct_inference(
    prompt_wav_path="./prompt.wav",
    prompt_text="Source text",
    target_text="Target text to synthesize",
    language="en",
    target_len=18  # seconds, or None for auto
)

# 5. Save output
sf.write("output.wav", recovered_audio, 24000)
```

**Sources:** [models/tts/maskgct/maskgct_inference.py:1-91](), [models/tts/maskgct/maskgct_utils.py:75-278]()

#### VALL-E Programmatic Usage

```python
# Custom inference script
from models.tts.valle.valle_inference import VALLEInference

# Initialize inference class
inference = VALLEInference(args, cfg)

# Single utterance inference
audio = inference.inference_one_clip(
    text="Text to synthesize",
    text_prompt="Prompt text aligned with audio",
    audio_file="prompt_audio.wav",
    save_name="output"
)

# Batch inference from file
pred_res = inference.inference_for_batches()
```

**Sources:** [models/tts/valle/valle_inference.py:39-153]()

---

### Interactive Gradio Demos

Several models provide web-based Gradio interfaces for interactive inference:

#### MaskGCT Gradio Demo

```python
# models/tts/maskgct/gradio_demo.py
def inference(prompt_wav, target_text, target_len, n_timesteps):
    recovered_audio = maskgct_inference(
        prompt_wav, target_text,
        target_len=target_len,
        n_timesteps=int(n_timesteps),
        device=device
    )
    return save_path

iface = gr.Interface(
    fn=inference,
    inputs=[
        gr.Audio(label="Upload Prompt Wav", type="filepath"),
        gr.Textbox(label="Target Text"),
        gr.Number(label="Target Duration (seconds)", value=-1),
        gr.Slider(label="Number of Timesteps", minimum=15, maximum=100, value=25)
    ],
    outputs=gr.Audio(label="Generated Audio")
)

# Launch: python -m models.tts.maskgct.gradio_demo
```

**Sources:** [models/tts/maskgct/gradio_demo.py:370-434](), [models/tts/maskgct/README.md:110-116]()

---

## Audio Processing and Segmentation

### Long Audio Handling (SVC)

SVC inference automatically segments long audio files to prevent memory issues:

```mermaid
graph TB
    subgraph LongAudio["Long Source Audio"]
        FullWav["Full Audio File<br/>>10 seconds"]
    end
    
    subgraph Segmentation["Audio Segmentation"]
        Slicer["split_audio()<br/>utils/audio_slicer.py"]
        MaxDur["max_duration_of_segment<br/>default: 10.0s"]
        OverlapDur["overlap_duration<br/>default: 1.0s"]
        Segments["Audio Segments<br/>segment_0.wav, segment_1.wav..."]
    end
    
    subgraph Processing["Parallel Processing"]
        FeatureExt["Feature Extraction<br/>Per segment"]
        Inference["Model Inference<br/>Per segment"]
        ConvSegments["Converted Segments"]
    end
    
    subgraph Merging["Output Merging"]
        Merger["merge_segments_encodec()<br/>Overlap crossfade"]
        FinalAudio["Final Converted Audio"]
    end
    
    FullWav --> Slicer
    MaxDur --> Slicer
    OverlapDur --> Slicer
    Slicer --> Segments
    
    Segments --> FeatureExt
    FeatureExt --> Inference
    Inference --> ConvSegments
    
    ConvSegments --> Merger
    OverlapDur --> Merger
    Merger --> FinalAudio
```

**Segmentation Configuration:**

```json
// In exp_config.json
"inference": {
    "segments_max_duration": 10.0,  // Max segment length in seconds
    "segments_overlap_duration": 1.0  // Overlap for smooth merging
}
```

**Sources:** [bins/svc/inference.py:35-113](), [utils/audio_slicer.py]()

---

## Inference Modes and Batch Processing

### Single vs. Batch Inference

```mermaid
graph TB
    subgraph SingleMode["Single Utterance Mode"]
        SingleInput["User Input<br/>Text or audio path"]
        SingleProcess["Direct Processing"]
        SingleOutput["Single .wav file"]
    end
    
    subgraph BatchMode["Batch Processing Mode"]
        TestJSON["test.json<br/>Metadata file"]
        TestDataloader["Test DataLoader<br/>Dynamic batching"]
        BatchInfer["Batch Inference Loop<br/>tqdm progress"]
        MultiOutput["Multiple .wav files<br/>Organized by dataset/speaker"]
    end
    
    subgraph InferenceType["Inference Type Selection"]
        FromDataset["from_dataset<br/>Uses preprocessed features"]
        FromFile["from_file<br/>On-the-fly feature extraction"]
    end
    
    SingleInput --> SingleProcess
    SingleProcess --> SingleOutput
    
    TestJSON --> TestDataloader
    TestDataloader --> BatchInfer
    BatchInfer --> MultiOutput
    
    FromDataset --> BatchMode
    FromFile --> SingleMode
```

### Batch Inference Implementation

```python
# From bins/tts/inference.py (generic pattern)
def inference_for_batches(self):
    n_batch = len(self.test_dataloader)
    pred_res = []
    
    with torch.no_grad():
        for i, batch_data in enumerate(tqdm(self.test_dataloader)):
            # Model-specific inference
            outputs = self.model.infer(
                batch_data["phone_seq"],
                batch_data["phone_len"],
                batch_data["spk_id"]  # if multi-speaker
            )
            
            for idx in range(outputs.size(0)):
                audio = outputs[idx].data.cpu().float()
                pred_res.append(audio)
    
    return pred_res
```

**Sources:** [models/tts/vits/vits_inference.py:53-101](), [bins/svc/inference.py:214-262]()

---

## Inference Output Organization

### Output Directory Structure

Generated audio files are organized systematically:

```
output_dir/
├── tts_am_step-[checkpoint_step]_[mode]/
│   ├── data_[dataset_name]/
│   │   └── spk_[speaker_id]/
│   │       ├── [utt_id]_pred.wav
│   │       └── [utt_id]_gt.wav (if available)
│   └── single/
│       └── generated_[timestamp].wav
└── svc/
    └── [experiment_name]/
        └── [source_audio_name]_[target_speaker].wav
```

**TTS Output Path Construction:**

```python
# models/tts/vits/vits_inference.py
def build_save_dir(self, dataset, speaker):
    save_dir = os.path.join(
        self.args.output_dir,
        "tts_am_step-{}_{}".format(self.am_restore_step, self.args.mode)
    )
    if dataset is not None:
        save_dir = os.path.join(save_dir, "data_{}".format(dataset))
    if speaker != -1:
        save_dir = os.path.join(save_dir, "spk_{}".format(speaker))
    os.makedirs(save_dir, exist_ok=True)
    return save_dir
```

**Sources:** [models/tts/vits/vits_inference.py:37-51](), [bins/svc/inference.py:72-86]()

---

## Inference Performance Considerations

### GPU Memory Management

```mermaid
graph TB
    subgraph MemoryOpt["Memory Optimization Strategies"]
        NoGrad["torch.no_grad()<br/>Disable gradient computation"]
        EmptyCache["torch.cuda.empty_cache()<br/>Clear cached memory"]
        Segmentation["Audio Segmentation<br/>Process in chunks"]
        BatchSize["Dynamic Batch Sizing<br/>Adjust per GPU"]
    end
    
    subgraph SpeedOpt["Speed Optimization"]
        FP16["FP16/BF16 Inference<br/>Half precision"]
        Compile["torch.compile()<br/>JIT compilation"]
        ReduceSteps["Reduce Inference Steps<br/>DDIM scheduler"]
        Consistency["Consistency Models<br/>1-step generation"]
    end
    
    subgraph Tradeoffs["Quality vs. Speed Tradeoffs"]
        HighQual["High Quality<br/>1000 diffusion steps<br/>~10s per utterance"]
        MedQual["Medium Quality<br/>50-100 steps<br/>~0.5-1s per utterance"]
        FastGen["Fast Generation<br/>1-10 steps<br/>~0.05-0.1s per utterance"]
    end
    
    NoGrad --> SpeedOpt
    EmptyCache --> MemoryOpt
    ReduceSteps --> FastGen
    Consistency --> FastGen
```

### Inference Speed Benchmarks

| Model | Steps | GPU Time* | RTF** | Quality |
|-------|-------|-----------|-------|---------|
| MaskGCT T2S | 25 | ~0.5s | 0.05x | High |
| MaskGCT S2A | [25,10,1...] | ~1.0s | 0.10x | High |
| VALL-E (AR+NAR) | N/A | ~2.0s | 0.20x | High |
| VITS | N/A | ~0.05s | 0.005x | High |
| DiffWaveNetSVC | 1000 | ~10s | 1.0x | Very High |
| DiffWaveNetSVC | 40 | ~0.5s | 0.05x | High |
| DiffComoSVC (Student) | 1 | ~0.05s | 0.005x | High |

\* On NVIDIA A100 GPU for 10-second audio  
\** Real-Time Factor (lower is faster)

**Sources:** [bins/svc/inference.py:116-126](), [models/svc/diffusion/diffusion_inference.py:16-45]()

---

## Troubleshooting Inference Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Out of Memory** | CUDA OOM error | Reduce batch size, segment audio, use FP16 |
| **Poor Audio Quality** | Distorted/noisy output | Increase diffusion steps, check conditioning |
| **Missing Checkpoint** | FileNotFoundError | Verify `--infer_expt_dir` path, check downloads |
| **Speaker Not Found** | KeyError in spk2id | Check `singers.json`, verify speaker name |
| **Length Mismatch** | Shape mismatch errors | Verify target_len, check feature alignment |
| **Slow Inference** | >10x real-time | Use faster scheduler (DDIM), reduce steps |

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
sh egs/tts/VITS/run.sh --stage 3 \
    --log_level debug \
    --gpu "0"
```

**Sources:** [egs/tts/VITS/run.sh:165-179](), [bins/svc/inference.py:193-210]()

---

This document covers the complete inference infrastructure in Amphion, including model-specific pipelines, execution workflows, and practical usage patterns. For training these models, see [Training](#7). For evaluating inference outputs, see [Evaluation and Metrics](#9).

---

# Page: Inference Pipeline Overview

# Inference Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/tts/maskgct/README.md](models/tts/maskgct/README.md)
- [models/tts/maskgct/gradio_demo.py](models/tts/maskgct/gradio_demo.py)
- [models/tts/maskgct/maskgct_demo.ipynb](models/tts/maskgct/maskgct_demo.ipynb)
- [models/tts/maskgct/maskgct_inference.py](models/tts/maskgct/maskgct_inference.py)
- [models/tts/maskgct/maskgct_utils.py](models/tts/maskgct/maskgct_utils.py)
- [models/tts/maskgct/requirements.txt](models/tts/maskgct/requirements.txt)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



## Purpose and Scope

This page documents the general inference architecture in Amphion, explaining how trained models generate audio from text or other inputs. It covers the common patterns used across all TTS and voice conversion models, including model loading, input preprocessing, feature extraction, and output generation workflows. For details on specific model inference procedures (MaskGCT's T2S→S2A pipeline, VALL-E's AR→NAR generation, etc.), see [Model-Specific Inference](#8.2).

The inference pipeline supports two primary modes:
- **Single utterance inference**: Generate one audio clip from user-provided text or audio
- **Batch inference**: Process an entire test dataset for evaluation

---

## Inference Architecture Overview

The following diagram shows the high-level inference flow common to all Amphion models:

```mermaid
graph TD
    subgraph Input["Input Phase"]
        TextInput["Text Input<br/>(single or batch)"]
        AudioPrompt["Audio Prompt<br/>(for zero-shot models)"]
        Config["Experiment Config<br/>exp_config.json"]
    end
    
    subgraph Loading["Model Loading Phase"]
        LoadCkpt["Load Checkpoint<br/>from exp_dir/checkpoint/"]
        LoadVocoder["Load Vocoder<br/>(if separate)"]
        BuildModel["Build Model Architecture<br/>_build_model()"]
    end
    
    subgraph Preprocessing["Preprocessing Phase"]
        TextPrep["Text Processing"]
        PhoneExt["Phone Extraction<br/>phoneExtractor"]
        PhoneID["Phone ID Conversion<br/>phoneIDCollation"]
        AudioLoad["Audio Loading<br/>librosa.load()"]
        FeatureExt["Feature Extraction<br/>extract_features()"]
    end
    
    subgraph Generation["Generation Phase"]
        ModelInfer["Model Inference<br/>model.infer() or<br/>model.inference()"]
        StageGen["Multi-Stage Generation<br/>(T2S, S2A, AR, NAR)"]
    end
    
    subgraph Postprocessing["Post-processing Phase"]
        Vocoding["Vocoder Synthesis<br/>(if mel-spec generated)"]
        AudioSave["Save Audio<br/>soundfile.write()"]
    end
    
    TextInput --> TextPrep
    AudioPrompt --> AudioLoad
    Config --> LoadCkpt
    
    LoadCkpt --> BuildModel
    LoadVocoder --> BuildModel
    
    TextPrep --> PhoneExt
    PhoneExt --> PhoneID
    AudioLoad --> FeatureExt
    
    PhoneID --> ModelInfer
    FeatureExt --> ModelInfer
    ModelInfer --> StageGen
    
    StageGen --> Vocoding
    Vocoding --> AudioSave
    
    style Input fill:#f9f9f9
    style Loading fill:#f9f9f9
    style Preprocessing fill:#f9f9f9
    style Generation fill:#f9f9f9
    style Postprocessing fill:#f9f9f9
```

**Sources:** [models/tts/base/tts_inferece.py](), [models/tts/vits/vits_inference.py:20-164](), [models/tts/valle/valle_inference.py:22-198]()

---

## Inference Modes: Single vs Batch

Amphion supports two inference modes, controlled by the `--infer_mode` argument in `run.sh` scripts:

### Single Utterance Inference

Generates one audio clip from user-provided text. The inference script accepts parameters directly from command-line arguments.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--text` | Text to synthesize | "This is a test utterance." |
| `--speaker_name` | Target speaker (multi-speaker models) | "hifitts_92" |
| `--text_prompt` | Text prompt (zero-shot models like VALL-E) | "But even the unsuccessful dramatist has his moments." |
| `--audio_prompt` | Audio prompt path (zero-shot models) | "prompt_examples/7176_92135_000004_000000.wav" |

**Implementation:**
- VITS: [models/tts/vits/vits_inference.py:103-163]() - `inference_for_single_utterance()`
- VALL-E: [models/tts/valle/valle_inference.py:115-129]() - `inference_for_single_utterance()`
- MaskGCT: [models/tts/maskgct/maskgct_inference.py:11-91]() - Direct inference with `MaskGCT_Inference_Pipeline`

### Batch Inference

Processes a test dataset split or a custom test list file. Useful for evaluation and generating multiple samples.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--infer_dataset` | Dataset name | "LJSpeech" or "hifitts" |
| `--infer_testing_set` | Test split name | "test" or "golden_test" |
| `--test_list_file` | Custom test list file | Path to file with format `text\|text_prompt\|audio_prompt` |

**Implementation:**
- VITS: [models/tts/vits/vits_inference.py:53-101]() - `inference_for_batches()`
- VALL-E: [models/tts/valle/valle_inference.py:131-152]() - `inference_for_batches()`

**Sources:** [egs/tts/VITS/run.sh:120-179](), [egs/tts/VALLE/README.md:164-195]()

---

## Model Loading Workflow

The following diagram maps the model loading process to specific code entities:

```mermaid
graph LR
    subgraph Experiment["Experiment Directory Structure"]
        ExpDir["exp_dir/<br/>(e.g., ckpts/tts/my_exp)"]
        CkptDir["checkpoint/<br/>epoch-XXXX_step-XXXXXX.pt"]
        ConfigFile["exp_config.json"]
        SpkFile["spk2id.json<br/>(multi-speaker)"]
        SymbolFile["symbols_dict.txt<br/>(phone symbols)"]
    end
    
    subgraph BaseClass["TTSInference Base Class"]
        Init["__init__(args, cfg)"]
        BuildModel["_build_model()"]
        LoadModel["_load_model()"]
        BuildDataset["_build_test_dataset()"]
    end
    
    subgraph ModelSpecific["Model-Specific Classes"]
        VitsInfer["VitsInference<br/>SynthesizerTrn"]
        ValleInfer["VALLEInference<br/>VALLE"]
        MaskGCTInfer["MaskGCT_Inference_Pipeline<br/>MaskGCT_T2S + MaskGCT_S2A"]
    end
    
    subgraph Components["Loaded Components"]
        MainModel["Main Model<br/>(acoustic model)"]
        Vocoder["Vocoder<br/>(BigVGAN, HiFi-GAN, etc.)"]
        Tokenizer["Tokenizer<br/>(phone or audio)"]
        Codec["Neural Codec<br/>(semantic/acoustic)"]
    end
    
    ExpDir --> Init
    CkptDir --> LoadModel
    ConfigFile --> Init
    SpkFile --> BuildDataset
    SymbolFile --> Tokenizer
    
    Init --> BuildModel
    BuildModel --> VitsInfer
    BuildModel --> ValleInfer
    BuildModel --> MaskGCTInfer
    
    VitsInfer --> MainModel
    ValleInfer --> MainModel
    ValleInfer --> Tokenizer
    MaskGCTInfer --> MainModel
    MaskGCTInfer --> Codec
    
    MainModel --> LoadModel
    Vocoder --> LoadModel
```

### Key Loading Steps

1. **Configuration Loading**: Load experiment config from `exp_config.json` using `load_config()` [utils/util.py]()

2. **Model Architecture Construction**: Each inference class implements `_build_model()`:
   - VITS: [models/tts/vits/vits_inference.py:24-32]() - Builds `SynthesizerTrn`
   - VALL-E: [models/tts/valle/valle_inference.py:32-34]() - Builds `VALLE` model
   - MaskGCT: [models/tts/maskgct/maskgct_utils.py:75-101]() - Builds T2S, S2A, and codec models

3. **Checkpoint Loading**: Restore trained weights from `checkpoint/` directory
   - Standard PyTorch: `torch.load()` for `.pt` files
   - SafeTensors: `safetensors.torch.load_model()` for `.safetensors` files (MaskGCT)

4. **Auxiliary Component Loading**:
   - **Phone symbols**: [models/tts/vits/vits_inference.py:108-114]() - Load symbols dictionary
   - **Speaker IDs**: [models/tts/vits/vits_inference.py:133-145]() - Load `spk2id.json` for multi-speaker models
   - **Audio tokenizer**: [models/tts/valle/valle_inference.py:30]() - Initialize `AudioTokenizer` for VALL-E
   - **Pretrained codecs**: [models/tts/maskgct/maskgct_inference.py:17-29]() - Load semantic and acoustic codecs

**Sources:** [models/tts/base/tts_inferece.py](), [models/tts/vits/vits_inference.py:20-51](), [models/tts/valle/valle_inference.py:22-34](), [models/tts/maskgct/maskgct_inference.py:11-65]()

---

## Feature Extraction and Preprocessing

Before generation, input text and audio undergo feature extraction. The pipeline varies by model architecture:

### Text-to-Phone Conversion Pipeline

```mermaid
graph LR
    RawText["Raw Text<br/>'Hello world'"]
    PhoneExtractor["phoneExtractor<br/>(espeak-ng, pypinyin)"]
    PhoneSeq["Phone Sequence<br/>['HH', 'AH0', 'L', 'OW1', ...]"]
    PhoneIDCollation["phoneIDCollation<br/>get_phone_id_sequence()"]
    PhoneIDs["Phone ID Tensor<br/>[34, 12, 56, ...]"]
    Padding["Add Blank/Padding<br/>(if configured)"]
    FinalSeq["Final Phone ID Sequence<br/>torch.Tensor"]
    
    RawText --> PhoneExtractor
    PhoneExtractor --> PhoneSeq
    PhoneSeq --> PhoneIDCollation
    PhoneIDCollation --> PhoneIDs
    PhoneIDs --> Padding
    Padding --> FinalSeq
```

**Key Classes:**
- `phoneExtractor`: [processors/phone_extractor.py]() - Extracts phonemes using backend (espeak, pypinyin, etc.)
- `phoneIDCollation`: [text/text_token_collation.py]() - Converts phone symbols to integer IDs
- Configuration: `cfg.preprocess.phone_extractor`, `cfg.preprocess.symbols_dict`

**Implementation Examples:**
- VITS: [models/tts/vits/vits_inference.py:109-129]()
- VALL-E: [models/tts/valle/valle_inference.py:47-56]()

### Audio Feature Extraction

Different models require different audio features:

| Model | Audio Features | Extraction Method | Frame Rate |
|-------|---------------|-------------------|------------|
| **MaskGCT** | Semantic codes (W2V-BERT layer 17)<br/>Acoustic codes (12-layer RVQ) | `extract_semantic_code()`<br/>`extract_acoustic_code()` | 50Hz semantic<br/>75Hz acoustic |
| **VALL-E** | Acoustic tokens (EnCodec 8 layers) | `tokenize_audio()`<br/>via `AudioTokenizer` | 75Hz |
| **VITS** | Raw mel-spectrogram | On-the-fly during generation | Configurable |

**MaskGCT Feature Extraction Pipeline:**

```mermaid
graph TD
    Audio16k["Audio 16kHz<br/>librosa.load(sr=16000)"]
    Audio24k["Audio 24kHz<br/>librosa.load(sr=24000)"]
    
    Processor["SeamlessM4TFeatureExtractor<br/>facebook/w2v-bert-2.0"]
    W2VBERT["Wav2Vec2BertModel<br/>hidden_states[17]"]
    Normalize["Normalize<br/>(feat - mean) / std"]
    SemanticCodec["RepCodec<br/>semantic_codec.quantize()"]
    SemanticCodes["Semantic Codes<br/>Vocab=16384, ~50Hz"]
    
    CodecEncoder["CodecEncoder<br/>codec_encoder()"]
    CodecQuantizer["RVQ Quantizer<br/>codec_decoder.quantizer()"]
    AcousticCodes["Acoustic Codes<br/>12 layers, ~75Hz"]
    
    Audio16k --> Processor
    Processor --> W2VBERT
    W2VBERT --> Normalize
    Normalize --> SemanticCodec
    SemanticCodec --> SemanticCodes
    
    Audio24k --> CodecEncoder
    CodecEncoder --> CodecQuantizer
    CodecQuantizer --> AcousticCodes
```

**Implementation:**
- Semantic code extraction: [models/tts/maskgct/maskgct_utils.py:110-121]()
- Acoustic code extraction: [models/tts/maskgct/maskgct_utils.py:123-128]()
- W2V-BERT processing: [models/tts/maskgct/gradio_demo.py:128-147]()

**VALL-E Tokenization:**
- Audio tokenizer initialization: [utils/tokenizer.py:18-68]()
- Tokenization function: [utils/tokenizer.py:71-100]()
- EnCodec extraction: [models/tts/valle/valle_inference.py:64]()

**Sources:** [processors/phone_extractor.py](), [text/text_token_collation.py](), [models/tts/maskgct/maskgct_utils.py:103-128](), [utils/tokenizer.py:71-100]()

---

## Generation Pipeline Stages

Generation varies significantly by model architecture. The following table summarizes the stages:

| Model | Stage 1 | Stage 2 | Stage 3 | Output |
|-------|---------|---------|---------|--------|
| **MaskGCT** | T2S: Text → Semantic codes<br/>`t2s_model.reverse_diffusion()` | S2A (1-layer): Semantic → Acoustic layer 1<br/>`s2a_model_1layer.reverse_diffusion()` | S2A (full): Complete acoustic codes<br/>`s2a_model_full.reverse_diffusion()` | Waveform via `codec_decoder` |
| **VALL-E** | AR: Phone IDs → Acoustic tokens (layer 0)<br/>`model.inference()` (top-k sampling) | NAR: Generate remaining layers (1-7)<br/>Parallel generation | - | Waveform via `audio_tokenizer.decode()` |
| **VITS** | Single-pass: Phone IDs → Waveform<br/>`model.infer()` (VAE + Flow + GAN) | - | - | Direct waveform output |

### MaskGCT Generation Flow

```mermaid
graph LR
    subgraph T2S["Text-to-Semantic Stage"]
        PhoneIDs["Phone ID Sequence"]
        PromptSemantic["Prompt Semantic Codes<br/>(from audio prompt)"]
        T2SModel["MaskGCT_T2S<br/>reverse_diffusion()"]
        PredictedSemantic["Generated Semantic Codes<br/>~50 timesteps"]
        CombinedSemantic["Combined:<br/>prompt + generated"]
    end
    
    subgraph S2A1["S2A Stage 1: First Layer"]
        PromptAcoustic["Prompt Acoustic Codes"]
        S2AModel1["MaskGCT_S2A (1-layer)<br/>reverse_diffusion()"]
        Layer1Codes["Acoustic Layer 1 Codes<br/>~25 timesteps"]
    end
    
    subgraph S2AFull["S2A Stage 2: Full Layers"]
        S2AModelFull["MaskGCT_S2A (full)<br/>reverse_diffusion()"]
        FullCodes["12-Layer Acoustic Codes<br/>variable timesteps"]
    end
    
    subgraph Decoding["Waveform Decoding"]
        VQ2Emb["codec_decoder.vq2emb()"]
        Decoder["CodecDecoder<br/>codec_decoder()"]
        Waveform["Output Waveform<br/>24kHz"]
    end
    
    PhoneIDs --> T2SModel
    PromptSemantic --> T2SModel
    T2SModel --> PredictedSemantic
    PredictedSemantic --> CombinedSemantic
    
    CombinedSemantic --> S2AModel1
    PromptAcoustic --> S2AModel1
    S2AModel1 --> Layer1Codes
    
    CombinedSemantic --> S2AModelFull
    PromptAcoustic --> S2AModelFull
    Layer1Codes --> S2AModelFull
    S2AModelFull --> FullCodes
    
    FullCodes --> VQ2Emb
    VQ2Emb --> Decoder
    Decoder --> Waveform
```

**Generation Parameters:**
- `n_timesteps`: Diffusion timesteps for T2S (default: 25)
- `n_timesteps_s2a`: List of timesteps for each S2A layer (e.g., [25,10,1,1,1,1,1,1,1,1,1,1])
- `cfg`: Classifier-free guidance scale (default: 2.5)
- `rescale_cfg`: Rescaling factor for CFG (default: 0.75)
- `target_len`: Target duration in seconds (if None, auto-estimated)

**Implementation:**
- T2S generation: [models/tts/maskgct/maskgct_utils.py:130-185]()
- S2A generation: [models/tts/maskgct/maskgct_utils.py:187-235]()
- Full pipeline: [models/tts/maskgct/maskgct_utils.py:237-277]()

### VALL-E Generation Flow

```mermaid
graph LR
    PhoneIDs["Phone ID Sequence"]
    PromptTokens["Prompt Acoustic Tokens<br/>(8 layers from EnCodec)"]
    PromptPhoneLen["Prompt Phone Length<br/>(for alignment)"]
    
    ARModel["AR Transformer<br/>model.inference()<br/>Top-k sampling"]
    Layer0["Layer 0 Tokens<br/>(coarse acoustic)"]
    
    NARModel["NAR Transformer<br/>Parallel generation<br/>Layers 1-7"]
    FullTokens["Complete 8-Layer<br/>Acoustic Tokens"]
    
    EnCodecDecoder["AudioTokenizer.decode()<br/>EnCodec decoder"]
    Waveform["Output Waveform<br/>24kHz"]
    
    PhoneIDs --> ARModel
    PromptTokens --> ARModel
    PromptPhoneLen --> ARModel
    ARModel --> Layer0
    
    Layer0 --> NARModel
    PhoneIDs --> NARModel
    NARModel --> FullTokens
    
    FullTokens --> EnCodecDecoder
    EnCodecDecoder --> Waveform
```

**Generation Parameters:**
- `top_k`: Top-k sampling for AR generation (default: -100, disabled)
- `temperature`: Sampling temperature (default: 1.0)
- `continual`: Whether to do continual inference (audio continuation)

**Implementation:**
- AR+NAR inference: [models/tts/valle/valle_inference.py:100-107]()
- Continual inference: [models/tts/valle/valle_inference.py:77-82]()
- Decoding: [models/tts/valle/valle_inference.py:109-112]()

### VITS Single-Pass Generation

VITS generates waveforms directly without intermediate stages:

```mermaid
graph LR
    PhoneIDs["Phone ID Sequence"]
    SpeakerID["Speaker ID<br/>(if multi-speaker)"]
    
    VITSModel["SynthesizerTrn.infer()<br/>VAE + Flow + Adversarial"]
    
    PosteriorEncoder["Posterior Encoder<br/>(duration predictor)"]
    FlowModel["Normalizing Flow<br/>(acoustic modeling)"]
    HiFiGANDecoder["HiFi-GAN Decoder<br/>(waveform synthesis)"]
    
    Waveform["Output Waveform<br/>configurable sample rate"]
    
    PhoneIDs --> VITSModel
    SpeakerID --> VITSModel
    
    VITSModel --> PosteriorEncoder
    PosteriorEncoder --> FlowModel
    FlowModel --> HiFiGANDecoder
    HiFiGANDecoder --> Waveform
```

**Generation Parameters:**
- `noise_scale`: Noise scale for flow model (default: 0.667)
- `noise_scale_w`: Noise scale for duration (default: 0.8)
- `length_scale`: Length scaling factor (default: 1.0)

**Implementation:**
- Single utterance: [models/tts/vits/vits_inference.py:103-163]()
- Batch inference: [models/tts/vits/vits_inference.py:53-101]()

**Sources:** [models/tts/maskgct/maskgct_utils.py:130-277](), [models/tts/valle/valle_inference.py:39-113](), [models/tts/vits/vits_inference.py:53-163]()

---

## Test Dataset and Collator Pattern

For batch inference, Amphion uses dataset and collator classes to load and batch test samples:

```mermaid
graph TD
    subgraph BasePattern["Base Test Pattern"]
        BaseTestDataset["BaseTestDataset<br/>models/base/base_dataset.py"]
        BaseTestCollator["BaseTestCollator<br/>Batching and padding"]
    end
    
    subgraph VITSPattern["VITS Implementation"]
        VITSTestDataset["VITSTestDataset<br/>Load phone sequences"]
        VITSTestCollator["VITSTestCollator<br/>Pad phone_seq, phone_len"]
    end
    
    subgraph VALLEPattern["VALL-E Implementation"]
        VALLETestDataset["VALLETestDataset<br/>Load phone + audio tokens"]
        VALLETestCollator["VALLETestCollator<br/>Pad phone_seq, acoustic_token"]
    end
    
    subgraph DataLoading["DataLoader"]
        TestDataLoader["torch.utils.data.DataLoader<br/>Batch size from config"]
    end
    
    BaseTestDataset -.->|inherits| VITSTestDataset
    BaseTestCollator -.->|inherits| VITSTestCollator
    BaseTestDataset -.->|inherits| VALLETestDataset
    BaseTestCollator -.->|inherits| VALLETestCollator
    
    VITSTestDataset --> TestDataLoader
    VITSTestCollator --> TestDataLoader
    VALLETestDataset --> TestDataLoader
    VALLETestCollator --> TestDataLoader
```

**Key Methods:**
- `_build_test_dataset()`: Each inference class specifies its dataset/collator classes
  - VITS: [models/tts/vits/vits_inference.py:34-35]()
  - VALL-E: [models/tts/valle/valle_inference.py:36-37]()

**Dataset Responsibilities:**
1. Load metadata from `test.json` or `valid.json`
2. Load preprocessed features (phone sequences, acoustic features)
3. Return dictionary with model inputs per sample

**Collator Responsibilities:**
1. Batch samples together
2. Pad sequences to same length using `pad_sequence()`
3. Create attention masks
4. Convert to appropriate tensor types

**Base Implementation:**
- Dataset: [models/base/base_dataset.py:443-454]()
- Collator: [models/base/base_dataset.py:457-464]()

**Sources:** [models/base/base_dataset.py:443-464](), [models/tts/vits/vits_inference.py:34-35](), [models/tts/valle/valle_inference.py:36-37]()

---

## Post-Processing and Output

After generation, outputs are saved to disk with appropriate metadata:

### Output Directory Structure

```
output_dir/
├── tts_am_step-XXXXXX_single/          # Single utterance mode
│   └── output_audio.wav
├── tts_am_step-XXXXXX_batch/           # Batch inference mode
│   ├── data_LJSpeech/
│   │   ├── spk_default/
│   │   │   ├── LJSpeech_0001.wav
│   │   │   ├── LJSpeech_0002.wav
│   │   │   └── ...
│   └── data_hifitts/
│       ├── spk_hifitts_92/
│       │   ├── hifitts_92_0001.wav
│       │   └── ...
```

**Directory Construction:**
- VITS: [models/tts/vits/vits_inference.py:37-51]()
- Configured via `--infer_output_dir` argument

### Audio Saving

**Libraries Used:**
- **soundfile**: `sf.write(path, audio, samplerate)` - Used by MaskGCT [models/tts/maskgct/maskgct_inference.py:90]()
- **torchaudio**: `torchaudio.save(path, audio_tensor, sample_rate)` - Used by VALL-E [models/tts/valle/valle_inference.py:75]()

**Sample Rate:**
- MaskGCT: 24kHz
- VALL-E: 24kHz (from EnCodec)
- VITS: Configurable in `cfg.preprocess.sampling_rate`

### Metadata Preservation

For batch inference, the output filename typically preserves the original utterance ID:
- Format: `{dataset}_{uid}.wav`
- Allows easy correspondence with test metadata for evaluation

**Implementation Pattern:**
```python
for idx, audio in enumerate(pred_res):
    utt_info = test_metadata[idx]
    save_path = os.path.join(output_dir, f"{utt_info['Dataset']}_{utt_info['Uid']}.wav")
    save_audio(save_path, audio, sample_rate)
```

**Sources:** [models/tts/vits/vits_inference.py:37-51](), [models/tts/maskgct/maskgct_inference.py:86-90](), [models/tts/valle/valle_inference.py:70-75]()

---

## Inference Execution Entry Points

### Command-Line Scripts

Each model provides a `run.sh` script for inference (stage 3):

**VITS Example:**
```bash
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/my_vits_exp \
    --infer_output_dir Amphion/ckpts/tts/my_vits_exp/result \
    --infer_mode "single" \
    --infer_text "This is a test utterance."
```

**VALL-E Example:**
```bash
sh egs/tts/VALLE/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir Amphion/ckpts/tts/my_valle_exp \
    --infer_output_dir Amphion/ckpts/tts/my_valle_exp/result \
    --infer_mode "single" \
    --infer_text "This is a test utterance." \
    --infer_text_prompt "But even the unsuccessful dramatist has his moments." \
    --infer_audio_prompt egs/tts/VALLE/prompt_examples/7176_92135_000004_000000.wav
```

**Implementation:**
- VITS: [egs/tts/VITS/run.sh:120-179]()
- VALL-E: [egs/tts/VALLE/README.md:164-194]()

### Python Inference Scripts

Direct Python inference without shell scripts:

**MaskGCT:**
```bash
python -m models.tts.maskgct.maskgct_inference
```
- Implementation: [models/tts/maskgct/maskgct_inference.py:11-91]()
- Uses `MaskGCT_Inference_Pipeline` class
- Automatically downloads models from HuggingFace

**Configuration:**
- Modify prompt/target text in script
- Set `target_len` for duration control
- Adjust diffusion timesteps and CFG parameters

### Interactive Demos

**Gradio Web UI (MaskGCT):**
```bash
python -m models.tts.maskgct.gradio_demo
```
- Implementation: [models/tts/maskgct/gradio_demo.py:1-434]()
- Provides web interface at `http://localhost:7860`
- Supports audio upload, text input, and parameter tuning
- Automatic language detection via `whisper` and `py3langid`

**Jupyter Notebook:**
- MaskGCT: [models/tts/maskgct/maskgct_demo.ipynb]()
- Step-by-step inference demonstration
- Useful for experimentation and debugging

**Sources:** [egs/tts/VITS/run.sh:120-179](), [egs/tts/VALLE/README.md:164-194](), [models/tts/maskgct/maskgct_inference.py:11-91](), [models/tts/maskgct/gradio_demo.py:1-434]()

---

## Summary Table: Model Inference Comparison

| Aspect | VITS | VALL-E | MaskGCT |
|--------|------|--------|---------|
| **Stages** | Single-pass | AR → NAR | T2S → S2A (1-layer) → S2A (full) |
| **Input** | Phone IDs, Speaker ID | Phone IDs, Audio tokens | Text, Audio prompt |
| **Output** | Direct waveform | Waveform via EnCodec | Waveform via Codec decoder |
| **Zero-shot** | No (requires speaker ID) | Yes (via audio prompt) | Yes (via audio prompt) |
| **Inference Classes** | `VitsInference` | `VALLEInference` | `MaskGCT_Inference_Pipeline` |
| **Key Methods** | `model.infer()` | `model.inference()` | `text2semantic()`, `semantic2acoustic()` |
| **Configuration** | `noise_scale`, `length_scale` | `top_k`, `temperature` | `n_timesteps`, `cfg`, `target_len` |
| **Batch Support** | Yes (via DataLoader) | Yes (via DataLoader) | Currently single-only |

**Sources:** [models/tts/vits/vits_inference.py:20-164](), [models/tts/valle/valle_inference.py:22-238](), [models/tts/maskgct/maskgct_utils.py:75-278]()

---

# Page: Model-Specific Inference

# Model-Specific Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/tts/maskgct/README.md](models/tts/maskgct/README.md)
- [models/tts/maskgct/gradio_demo.py](models/tts/maskgct/gradio_demo.py)
- [models/tts/maskgct/maskgct_demo.ipynb](models/tts/maskgct/maskgct_demo.ipynb)
- [models/tts/maskgct/maskgct_inference.py](models/tts/maskgct/maskgct_inference.py)
- [models/tts/maskgct/maskgct_utils.py](models/tts/maskgct/maskgct_utils.py)
- [models/tts/maskgct/requirements.txt](models/tts/maskgct/requirements.txt)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)

</details>



This page documents inference procedures for specific models in Amphion, including the two-stage pipelines, sampling strategies, and model-specific configurations. For general inference architecture and shared components, see [Inference Pipeline Overview](#8.1).

## Overview

Amphion supports multiple model architectures, each with distinct inference procedures:

- **MaskGCT**: Two-stage non-autoregressive TTS (T2S → S2A)
- **VALL-E**: Two-stage autoregressive codec language model (AR → NAR)
- **Vevo Family**: Modular voice conversion and TTS with tokenizer-based stages
- **Diffusion-based SVC**: Various diffusion models with different samplers
- **VITS-SVC**: End-to-end VAE+Flow+GAN architecture

---

## MaskGCT Inference

### Architecture Overview

MaskGCT implements a fully non-autoregressive two-stage TTS architecture that eliminates the need for explicit text-speech alignment. The model consists of:

1. **T2S Stage**: Text → Semantic tokens (masked generative approach)
2. **S2A Stage**: Semantic tokens → Acoustic tokens → Waveform

```mermaid
graph TB
    subgraph Input["Input"]
        PromptAudio["Prompt Audio<br/>(16kHz + 24kHz)"]
        PromptText["Prompt Text"]
        TargetText["Target Text"]
    end
    
    subgraph T2S["T2S Stage: MaskGCT_T2S"]
        G2P["g2p_()<br/>Text → Phone IDs"]
        W2VBERT["Wav2Vec2BertModel<br/>Layer 17 features"]
        SemanticCodec["RepCodec<br/>VQ quantization"]
        T2SModel["MaskGCT_T2S.reverse_diffusion()<br/>n_timesteps=25-50<br/>cfg=2.5"]
        
        G2P --> T2SModel
        W2VBERT --> SemanticCodec
        SemanticCodec --> T2SModel
    end
    
    subgraph S2A["S2A Stage: Two-Pass Generation"]
        AcousticCodec["CodecEncoder<br/>Extract acoustic codes"]
        S2A1Layer["MaskGCT_S2A_1layer<br/>First RVQ layer<br/>n_timesteps=[25]"]
        S2AFull["MaskGCT_S2A_full<br/>All 12 RVQ layers<br/>n_timesteps=[25,10,1,...]"]
        CodecDecoder["CodecDecoder.vq2emb()<br/>+ forward()"]
        
        AcousticCodec --> S2A1Layer
        S2A1Layer -->|"gt_code"| S2AFull
        S2AFull --> CodecDecoder
    end
    
    PromptAudio --> W2VBERT
    PromptAudio --> AcousticCodec
    PromptText --> G2P
    TargetText --> G2P
    
    T2SModel -->|"Semantic codes"| S2A1Layer
    T2SModel -->|"Semantic codes"| S2AFull
    
    CodecDecoder --> Output["Generated Audio<br/>24kHz waveform"]
    
    style T2S fill:#f9f9f9
    style S2A fill:#f9f9f9
```

**Diagram: MaskGCT Two-Stage Inference Pipeline**

Sources: [models/tts/maskgct/README.md:1-221](), [models/tts/maskgct/maskgct_utils.py:75-278]()

### T2S Stage Implementation

The Text-to-Semantic stage converts text and prompt audio into semantic token sequences using a masked generative approach.

**Key Components:**

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| G2P | `g2p_()`, `chn_eng_g2p()` | Convert text to phoneme IDs |
| Feature Extractor | `SeamlessM4TFeatureExtractor` | Process 16kHz audio for W2V-BERT |
| Semantic Model | `Wav2Vec2BertModel` from `facebook/w2v-bert-2.0` | Extract layer 17 hidden states |
| Normalization | `semantic_mean`, `semantic_std` | Normalize features (z-score) |
| Quantizer | `RepCodec.quantize()` | VQ codebook (vocab=16384) |
| Generator | `MaskGCT_T2S.reverse_diffusion()` | Masked diffusion generation |

**Inference Process:**

From [models/tts/maskgct/maskgct_utils.py:131-185]():

```python
@torch.no_grad()
def text2semantic(
    prompt_speech,      # 16kHz numpy array
    prompt_text,        # Transcription of prompt
    prompt_language,    # e.g., "en", "zh"
    target_text,        # Text to synthesize
    target_language,
    target_len=None,    # Auto-estimated if None
    n_timesteps=50,     # Diffusion steps
    cfg=2.5,            # Classifier-free guidance
    rescale_cfg=0.75    # CFG rescaling factor
):
```

**Steps:**

1. **Phoneme Conversion**: Convert prompt and target text to phone IDs using `g2p_()` [models/tts/maskgct/maskgct_utils.py:143-144]()
2. **Length Estimation**: If `target_len` is None, estimate based on phoneme ratio: `target_len = (prompt_duration * target_phones / prompt_phones) * 50` [maskgct_utils.py:147-153]()
3. **Feature Extraction**: Extract W2V-BERT features using `extract_features()` [maskgct_utils.py:164-167]()
4. **Semantic Encoding**: Normalize layer 17 features and quantize to semantic codes [maskgct_utils.py:110-121]()
5. **Diffusion Generation**: Run reverse diffusion with CFG to predict target semantic tokens [maskgct_utils.py:169-176]()
6. **Concatenation**: Combine prompt semantic codes with predicted codes [maskgct_utils.py:180-181]()

**Configuration Parameters:**

| Parameter | Default | Range | Effect |
|-----------|---------|-------|--------|
| `n_timesteps` | 50 | 15-100 | More steps → better quality, slower |
| `cfg` | 2.5 | 1.0-5.0 | Higher → stronger conditioning |
| `rescale_cfg` | 0.75 | 0.5-1.0 | Prevents over-saturation from CFG |

Sources: [models/tts/maskgct/maskgct_utils.py:131-185](), [models/tts/maskgct/maskgct_demo.ipynb:174-203]()

### S2A Stage Implementation

The Semantic-to-Acoustic stage converts semantic tokens to acoustic tokens using a two-pass approach with residual vector quantization (RVQ).

**Two-Pass Architecture:**

```mermaid
graph LR
    SemanticCodes["Semantic Codes<br/>(from T2S)"]
    PromptAcoustic["Prompt Acoustic Codes<br/>(12 RVQ layers)"]
    
    subgraph Pass1["First Pass: Coarse Generation"]
        Cond1["s2a_model_1layer.cond_emb()"]
        Gen1["reverse_diffusion()<br/>n_timesteps=[25]<br/>temp=1.5"]
        Out1["Layer 1 Acoustic Codes<br/>(coarse)"]
        
        SemanticCodes --> Cond1
        Cond1 --> Gen1
        PromptAcoustic -->|"prompt"| Gen1
        Gen1 --> Out1
    end
    
    subgraph Pass2["Second Pass: Full Generation"]
        Cond2["s2a_model_full.cond_emb()"]
        Gen2["reverse_diffusion()<br/>n_timesteps=[25,10,1,...]<br/>gt_code from Pass1"]
        Out2["All 12 RVQ Layers"]
        
        SemanticCodes --> Cond2
        Cond2 --> Gen2
        Out1 -->|"guidance"| Gen2
        PromptAcoustic -->|"prompt"| Gen2
        Gen2 --> Out2
    end
    
    Out2 --> Decode["CodecDecoder.vq2emb()<br/>+ forward()"]
    Decode --> Wav["24kHz Waveform"]
    
    style Pass1 fill:#f9f9f9
    style Pass2 fill:#f9f9f9
```

**Diagram: S2A Two-Pass RVQ Generation**

**Implementation Details:**

From [models/tts/maskgct/maskgct_utils.py:187-235]():

**First Pass** (1-layer model):
- Predicts only the first RVQ layer (coarsest quantizer)
- Fast generation with `n_timesteps=[25]`
- Provides coarse acoustic structure

**Second Pass** (full model):
- Predicts all 12 RVQ layers
- Uses first-pass output as `gt_code` guidance
- Variable timesteps per layer: `[25,10,1,1,1,1,1,1,1,1,1,1]`
- Later layers (finer details) use fewer steps

**Key Functions:**

| Function | File | Purpose |
|----------|------|---------|
| `extract_acoustic_code()` | [maskgct_utils.py:123-128]() | Extract RVQ codes from prompt |
| `cond_emb()` | S2A models | Embed semantic codes as conditioning |
| `reverse_diffusion()` | S2A models | Masked diffusion sampling |
| `vq2emb()` | [maskgct_utils.py:223-224]() | Convert VQ codes to embeddings |
| `codec_decoder()` | [maskgct_utils.py:226]() | Decode embeddings to waveform |

**Configuration Parameters:**

| Parameter | Default | Type | Purpose |
|-----------|---------|------|---------|
| `n_timesteps` | `[25,10,1,1,1,1,1,1,1,1,1,1]` | list[int] | Diffusion steps per RVQ layer |
| `temp` | 1.5 | float | Sampling temperature |
| `filter_thres` | 0.98 | float | Top-p filtering threshold |
| `cfg` | 2.5 | float | Classifier-free guidance scale |
| `rescale_cfg` | 0.75 | float | CFG rescaling factor |

Sources: [models/tts/maskgct/maskgct_utils.py:187-235](), [models/tts/maskgct/maskgct_demo.ipynb:205-226]()

### Complete Inference Example

From [models/tts/maskgct/maskgct_inference.py:11-90]():

```python
# 1. Build models
device = torch.device("cuda:0")
semantic_model, semantic_mean, semantic_std = build_semantic_model(device)
semantic_codec = build_semantic_codec(cfg.model.semantic_codec, device)
codec_encoder, codec_decoder = build_acoustic_codec(cfg.model.acoustic_codec, device)
t2s_model = build_t2s_model(cfg.model.t2s_model, device)
s2a_model_1layer = build_s2a_model(cfg.model.s2a_model.s2a_1layer, device)
s2a_model_full = build_s2a_model(cfg.model.s2a_model.s2a_full, device)

# 2. Load checkpoints from HuggingFace
safetensors.torch.load_model(semantic_codec, semantic_code_ckpt)
safetensors.torch.load_model(codec_encoder, codec_encoder_ckpt)
safetensors.torch.load_model(codec_decoder, codec_decoder_ckpt)
safetensors.torch.load_model(t2s_model, t2s_model_ckpt)
safetensors.torch.load_model(s2a_model_1layer, s2a_1layer_ckpt)
safetensors.torch.load_model(s2a_model_full, s2a_full_ckpt)

# 3. Create pipeline
pipeline = MaskGCT_Inference_Pipeline(
    semantic_model, semantic_codec, codec_encoder, codec_decoder,
    t2s_model, s2a_model_1layer, s2a_model_full,
    semantic_mean, semantic_std, device
)

# 4. Run inference
recovered_audio = pipeline.maskgct_inference(
    prompt_wav_path="./prompt.wav",
    prompt_text="We do not break.",
    target_text="This is the generated speech.",
    language="en",
    target_language="en",
    target_len=10  # seconds, or None for auto-estimation
)
```

**Checkpoint Locations:**

Pretrained models are downloaded from HuggingFace `amphion/MaskGCT`:
- `semantic_codec/model.safetensors`
- `acoustic_codec/model.safetensors` and `model_1.safetensors`
- `t2s_model/model.safetensors`
- `s2a_model/s2a_model_1layer/model.safetensors`
- `s2a_model/s2a_model_full/model.safetensors`

Sources: [models/tts/maskgct/maskgct_inference.py:11-90](), [models/tts/maskgct/README.md:136-156]()

---

## Vevo Family Inference

### Architecture Overview

The Vevo family provides a unified framework for voice conversion and TTS with controllable style and timbre. All variants share a common two-stage architecture with different tokenizers and inference modes.

**Model Variants:**

| Variant | Input | Output | Tokenizers Used | Transformers Used |
|---------|-------|--------|----------------|------------------|
| **Vevo-Timbre** | Audio | Audio (style-preserved) | Content-Style | Flow-matching only |
| **Vevo-Style** | Audio | Audio (style-converted) | Content-Style | Flow-matching only |
| **Vevo-Voice** | Audio | Audio (full conversion) | Content + Content-Style | AR + Flow-matching |
| **Vevo-TTS** | Text | Audio | Content + Content-Style | AR + Flow-matching |

**Shared Components:**

```mermaid
graph TB
    subgraph Tokenizers["Neural Tokenizers"]
        CT["Content Tokenizer<br/>Vocab=32<br/>High-level content"]
        CST["Content-Style Tokenizer<br/>Vocab=8192<br/>Content + style details"]
        W2V["W2V-BERT-2.0<br/>Layer 17 features"]
        
        W2V --> CT
        W2V --> CST
    end
    
    subgraph AR["Auto-regressive Stage (T2S)"]
        AR_Model["T2SLlama<br/>780M parameters<br/>Causal LLaMA-based"]
        AR_Sample["Top-k/top-p sampling<br/>Temperature control"]
        
        AR_Model --> AR_Sample
    end
    
    subgraph FM["Flow-matching Stage (S2A)"]
        FM_Model["DiffLlama<br/>350M parameters<br/>Non-causal transformer"]
        FM_Gen["Continuous-time ODE<br/>Parallel generation"]
        
        FM_Model --> FM_Gen
    end
    
    subgraph Vocoder["Vocoder"]
        Vocos["Vocos<br/>Unified speech+singing"]
    end
    
    CT -->|"Input codes"| AR_Model
    CST -->|"Target codes"| AR_Model
    AR_Sample -->|"Semantic codes"| FM_Model
    CST -->|"Condition"| FM_Model
    FM_Gen -->|"Mel-spectrogram"| Vocos
    Vocos --> Output["Audio Output"]
    
    style Tokenizers fill:#f9f9f9
    style AR fill:#f9f9f9
    style FM fill:#f9f9f9
```

**Diagram: Vevo Shared Architecture Components**

Sources: [models/vc/vevo/README.md:1-240](), [models/vc/flow_matching_transformer/llama_nar.py:1-350]()

### Tokenizer Design

**Content Tokenizer (Vocab=32):**
- Captures high-level phonetic content
- Trained with VQ on W2V-BERT layer 17 features
- Small vocabulary for robust content representation
- Used as input to AR transformer

**Content-Style Tokenizer (Vocab=8192):**
- Captures both content and style information
- Larger vocabulary for fine-grained details
- Used as target for AR transformer
- Used as condition for FM transformer

**Training Configuration:**

From [models/vc/vevo/README.md:119-133]():

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,  // or 32 for content tokenizer
            "hidden_size": 1024,
            "codebook_dim": 8,
            "vocos_dim": 384,
            "vocos_intermediate_dim": 2048,
            "vocos_num_layers": 12,
            "pretrained_path": "[tokenizer checkpoint path]"
        }
    }
}
```

Sources: [models/vc/vevo/README.md:108-133]()

### Auto-regressive Transformer (T2S)

The AR transformer predicts content-style tokens autoregressively, supporting both text-to-semantic and audio-to-semantic conversion.

**Model Configuration:**

From [models/vc/vevo/README.md:135-164]():

```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,         // Content tokenizer
            "pretrained_path": "[path to content tokenizer]"
        },
        "output_repcodec": {
            "codebook_size": 8192,       // Content-style tokenizer
            "pretrained_path": "[path to content-style tokenizer]"
        }
    }
}
```

**Inference Characteristics:**
- **Autoregressive**: Sequential token-by-token generation
- **Sampling**: Top-k and top-p filtering with temperature
- **Context**: Uses prompt audio/text for zero-shot adaptation
- **Multi-lingual**: Supports 6 languages (En, Zh, De, Fr, Ja, Ko)

**Typical Sampling Parameters:**
- Temperature: 0.2-1.0 (lower = more conservative)
- Top-k: 20-1000 (limits token candidates)
- Top-p: 0.85-0.95 (nucleus sampling threshold)

Sources: [models/vc/vevo/README.md:135-176]()

### Flow-matching Transformer (S2A)

The flow-matching transformer converts semantic tokens to mel-spectrograms using continuous-time ODEs, implemented with adaptive normalization.

**Architecture Details:**

From [models/vc/flow_matching_transformer/llama_nar.py:127-194]():

**Key Components:**
- `DiffLlama`: Non-autoregressive LLaMA-based transformer
- `LlamaNARDecoderLayer`: Custom decoder with adaptive RMSNorm
- `LlamaAdaptiveRMSNorm`: Normalization conditioned on timestep + semantics
- `SinusoidalPosEmb`: Timestep encoding for diffusion

**Forward Pass Structure:**

```python
class DiffLlama(LlamaModel):
    def __init__(self):
        # Diffusion timestep encoding
        self.diff_step_embedding = SinusoidalPosEmb(hidden_size)
        self.diff_step_mlp = nn.Sequential(...)
        
        # Semantic code conditioning
        self.cond_mlp = nn.Sequential(...)
        
        # Mel-spectrogram projection
        self.mel_mlp = nn.Sequential(...)      # Input
        self.mel_out_mlp = nn.Sequential(...)  # Output
        
        # Adaptive normalization layers
        self.norm = LlamaAdaptiveRMSNorm(...)
```

**Inference Process:**
1. Project mel-spectrogram to hidden dimension
2. Embed diffusion timestep (sinusoidal encoding)
3. Embed semantic codes (from AR stage)
4. Combine embeddings as conditioning
5. Pass through adaptive-norm transformer layers
6. Project back to mel-spectrogram space
7. Decode mel to waveform using Vocos

**Configuration:**

From [models/vc/vevo/README.md:180-204]():

```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[content-style tokenizer path]"
        }
    }
}
```

Sources: [models/vc/flow_matching_transformer/llama_nar.py:127-242](), [models/vc/vevo/README.md:178-204]()

### Inference Scripts

The Vevo family provides separate inference scripts for each variant:

**Available Scripts:**

| Script | Model | Command |
|--------|-------|---------|
| `infer_vevotimbre.py` | Vevo-Timbre | `python -m models.vc.vevo.infer_vevotimbre` |
| `infer_vevostyle.py` | Vevo-Style | `python -m models.vc.vevo.infer_vevostyle` |
| `infer_vevovoice.py` | Vevo-Voice | `python -m models.vc.vevo.infer_vevovoice` |
| `infer_vevotts.py` | Vevo-TTS | `python -m models.vc.vevo.infer_vevotts` |

**Automatic Model Download:**

All inference scripts automatically download pretrained models from HuggingFace `amphion/Vevo`:
- Content tokenizer
- Content-style tokenizer
- AR transformer (780M params)
- FM transformer (350M params)
- Vocos vocoder

**Output Location:**

By default, generated audio is saved to `models/vc/vevo/wav/output*.wav` (configurable in scripts).

Sources: [models/vc/vevo/README.md:66-82](), [models/vc/.gitignore:1-4]()

---

## Diffusion-Based SVC Inference

### Supported Models

Amphion provides multiple diffusion-based singing voice conversion models with different architectural approaches:

```mermaid
graph TB
    subgraph Models["Diffusion-Based SVC Models"]
        DWNSVC["DiffWaveNetSVC<br/>Bidirectional Dilated CNN<br/>DDPM/DDIM/PNDM samplers<br/>1000 → 40 steps"]
        DiffComo["DiffComoSVC<br/>Consistency Distillation<br/>Teacher: 40 steps<br/>Student: 1 step"]
        TransSVC["TransformerSVC<br/>Encoder-only Transformer<br/>Non-autoregressive"]
        VitsSVC["VitsSVC<br/>VAE + Flow + GAN<br/>End-to-end waveform"]
    end
    
    subgraph Inference["Inference Classes"]
        DiffInf["DiffusionInference<br/>bins/svc/inference.py"]
        ComoInf["ComoSVCInference<br/>models/svc/comosvc/comosvc_inference.py"]
        TransInf["TransformerInference<br/>models/svc/transformer/transformer_inference.py"]
        VitsInf["VitsInference<br/>models/svc/vits/vits_inference.py"]
    end
    
    DWNSVC --> DiffInf
    DiffComo --> ComoInf
    TransSVC --> TransInf
    VitsSVC --> VitsInf
    
    DiffInf --> Pipeline["DiffusionInferencePipeline"]
    ComoInf --> Pipeline
    
    Pipeline --> Vocoder["BigVGAN Vocoder<br/>24kHz output"]
    VitsInf --> Output["Direct Waveform Output"]
    
    style Models fill:#f9f9f9
    style Inference fill:#f9f9f9
```

**Diagram: Diffusion-Based SVC Model Variants**

Sources: [bins/svc/inference.py:23-33](), [egs/svc/README.md:7-34]()

### Common Inference Pipeline

All diffusion-based models share a common inference structure implemented in [bins/svc/inference.py:23-139]().

**Model Factory Pattern:**

```python
supported_inference = {
    "DiffWaveNetSVC": DiffusionInference,
    "DiffComoSVC": ComoSVCInference,
    "TransformerSVC": TransformerInference,
    "VitsSVC": VitsInference,
}
inference_class = supported_inference[cfg.model_type]
```

**Inference Steps:**

```mermaid
graph LR
    Input["Source Audio<br/>.wav/.mp3/.flac"]
    
    subgraph Preprocessing["Preprocessing"]
        Split["Audio Slicer<br/>Split to segments<br/>max_duration=10s<br/>overlap=1s"]
        Extract["Feature Extraction<br/>• Mel-spectrogram<br/>• F0 (pitch)<br/>• Energy<br/>• Content features"]
    end
    
    subgraph ModelInference["Model Inference"]
        CondEnc["ConditionEncoder<br/>Combine F0 + Energy + Speaker"]
        Noise["torch.randn_like(mel)"]
        Diffusion["DiffusionInferencePipeline<br/>Denoising process"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        Vocoder["BigVGAN Vocoder<br/>Mel → Waveform"]
        Merge["merge_segments_encodec()<br/>Overlap-add"]
    end
    
    Input --> Split
    Split --> Extract
    Extract --> CondEnc
    Extract --> Noise
    CondEnc --> Diffusion
    Noise --> Diffusion
    Diffusion --> Vocoder
    Vocoder --> Merge
    Merge --> Output["Converted Audio"]
    
    style Preprocessing fill:#f9f9f9
    style ModelInference fill:#f9f9f9
    style Postprocessing fill:#f9f9f9
```

**Diagram: Common SVC Inference Pipeline**

Sources: [bins/svc/inference.py:35-139]()

### Diffusion Schedulers

The diffusion inference pipeline supports three scheduler types, configured via `cfg.inference.diffusion.scheduler`.

**Scheduler Comparison:**

| Scheduler | Class | Characteristics | Use Case |
|-----------|-------|----------------|----------|
| **DDPM** | `DDPMScheduler` | Standard diffusion, stochastic | Highest quality, slowest |
| **DDIM** | `DDIMScheduler` | Deterministic, faster convergence | Balanced speed/quality |
| **PNDM** | `PNDMScheduler` | Pseudo-numerical methods | Fast inference |

**Implementation:**

From [models/svc/diffusion/diffusion_inference.py:15-45]():

```python
class DiffusionInference(SVCInference):
    def __init__(self, args, cfg, infer_type):
        settings = {
            **cfg.model.diffusion.scheduler_settings,
            **cfg.inference.diffusion.scheduler_settings,
        }
        
        if cfg.inference.diffusion.scheduler.lower() == "ddpm":
            self.scheduler = DDPMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "ddim":
            self.scheduler = DDIMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "pndm":
            self.scheduler = PNDMScheduler(**settings)
        
        self.pipeline = DiffusionInferencePipeline(
            self.model[1],
            self.scheduler,
            args.diffusion_inference_steps
        )
```

**Key Parameters:**
- `num_inference_timesteps`: Number of denoising steps (default 1000, can reduce to 40-100)
- `beta_schedule`: Noise schedule ("linear", "scaled_linear", "squaredcos_cap_v2")
- `beta_start`, `beta_end`: Noise schedule endpoints

**Inference Process:**

From [models/svc/diffusion/diffusion_inference.py:55-63]():

```python
def _inference_each_batch(self, batch_data):
    # 1. Build conditioning from F0, energy, speaker
    conditioner = self.model[0](batch_data)
    
    # 2. Initialize noise matching mel shape
    noise = torch.randn_like(batch_data["mel"])
    
    # 3. Run diffusion pipeline
    y_pred = self.pipeline(noise, conditioner)
    
    return y_pred
```

Sources: [models/svc/diffusion/diffusion_inference.py:1-64](), [egs/svc/MultipleContentsSVC/README.md:1-248]()

### DiffWaveNetSVC Details

DiffWaveNetSVC uses a bidirectional dilated CNN architecture, similar to WaveNet, DiffWave, and DiffSVC.

**Architecture:**
- **Encoder**: Bidirectional Non-Causal Dilated CNN
- **Content Features**: Multiple sources (Whisper, ContentVec, WeNet)
- **Conditioning**: F0, energy, speaker embedding
- **Vocoder**: Fine-tuned BigVGAN (120 hours singing data)

**Configuration Example:**

```json
{
    "train": {
        "batch_size": 32,
        "adamw": {"lr": 2.0e-4}
    },
    "inference": {
        "diffusion": {
            "scheduler": "ddim",
            "scheduler_settings": {
                "num_inference_timesteps": 100
            }
        }
    }
}
```

**Command-line Inference:**

```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[ExptName] \
    --infer_output_dir ckpts/svc/[ExptName]/result \
    --infer_source_audio_dir [AudioFolder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift" \
    --diffusion_inference_steps 100
```

Sources: [egs/svc/MultipleContentsSVC/README.md:1-248](), [bins/svc/inference.py:196-211]()

### DiffComoSVC Consistency Distillation

DiffComoSVC accelerates diffusion inference through consistency distillation, achieving 1-step sampling for the student model.

**Teacher-Student Architecture:**

```mermaid
graph TB
    subgraph Teacher["Teacher Model (Karras Diffusion)"]
        TConformer["Conformer Encoder<br/>6 layers<br/>Coarse mel-spectrogram"]
        TDiffusion["Diffusion Decoder<br/>Dilated CNN<br/>40 timesteps"]
        
        TConformer --> TDiffusion
    end
    
    subgraph Student["Student Model (Consistency)"]
        SConformer["Conformer Encoder<br/>(Frozen from teacher)"]
        SConsistency["Consistency Decoder<br/>Same architecture<br/>1 timestep"]
        
        SConformer --> SConsistency
    end
    
    subgraph Training["Distillation Training"]
        EMA["Exponential Moving Average<br/>Update student weights"]
        Loss["Consistency Loss<br/>Match teacher trajectory"]
        
        TDiffusion -->|"guidance"| Loss
        SConsistency -->|"predictions"| Loss
        Loss --> EMA
        EMA --> SConsistency
    end
    
    Teacher -.->|"Initialize"| Student
    
    style Teacher fill:#f9f9f9
    style Student fill:#f9f9f9
    style Training fill:#f9f9f9
```

**Diagram: DiffComoSVC Consistency Distillation**

**Teacher Model Configuration:**

From [egs/svc/DiffComoSVC/README.md:84-103]():

```json
{
    "comosvc": {
        "distill": false,  // Teacher training
        "input_dim": 384,
        "output_dim": 100,
        "n_heads": 2,
        "n_layers": 6,
        "filter_channels": 512,
        // Karras diffusion schedule
        "P_mean": -1.2,
        "P_std": 1.2,
        "sigma_data": 0.5,
        "sigma_min": 0.002,
        "sigma_max": 80,
        "rho": 7,
        "n_timesteps": 40
    }
}
```

**Student Model Configuration:**

From [egs/svc/DiffComoSVC/README.md:139-161]():

```json
{
    "model": {
        "teacher_model_path": "[teacher checkpoint].bin",
        "comosvc": {
            "distill": true,  // Student training
            // Same architecture as teacher
            "n_timesteps": 40  // Only for training
        }
    }
}
```

**Inference Configuration:**

From [egs/svc/DiffComoSVC/README.md:223-229]():

```json
{
    "inference": {
        "comosvc": {
            "inference_steps": 40  // For teacher model
            // Student model: always 1 step
        }
    }
}
```

**Inference Speedup:**

| Model | Inference Steps | Relative Speed |
|-------|----------------|----------------|
| Teacher (40 steps) | 40 | 1x |
| Student (1 step) | 1 | ~40x faster |

Sources: [egs/svc/DiffComoSVC/README.md:1-234]()

### VITS-SVC: End-to-End Architecture

VITS-SVC provides end-to-end singing voice conversion without requiring a separate vocoder, using a VAE+Flow+GAN architecture adapted from so-vits-svc.

**Key Differences:**

| Aspect | VITS-SVC | Diffusion-based SVC |
|--------|----------|-------------------|
| Architecture | VAE + Flow + GAN | Diffusion model |
| Vocoder | Built-in (no external vocoder) | Requires BigVGAN/HiFi-GAN |
| Inference Speed | Fast (single forward pass) | Slower (iterative denoising) |
| Content Feature | ContentVec (primary) | Whisper + ContentVec |
| Output | Direct waveform | Mel → Vocoder → Waveform |

**Architecture Components:**

```mermaid
graph LR
    Input["Source Audio"]
    
    subgraph Encoder["Encoder"]
        ContentVec["ContentVec Encoder<br/>Extract content features"]
        PosteriorEnc["Posterior Encoder<br/>VAE encoder"]
    end
    
    subgraph Generator["Generator"]
        Flow["Flow-based Decoder<br/>Normalizing flows"]
        WaveGen["Waveform Generator<br/>Direct synthesis"]
    end
    
    subgraph Discriminator["Discriminator (Training Only)"]
        MPD["Multi-Period Discriminator"]
        MSD["Multi-Scale Discriminator"]
    end
    
    Input --> ContentVec
    Input --> PosteriorEnc
    ContentVec --> Flow
    PosteriorEnc --> Flow
    Flow --> WaveGen
    WaveGen --> Output["Waveform Output"]
    
    WaveGen -.->|"Training"| MPD
    WaveGen -.->|"Training"| MSD
    
    style Encoder fill:#f9f9f9
    style Generator fill:#f9f9f9
```

**Diagram: VITS-SVC End-to-End Architecture**

**Inference Command:**

From [egs/svc/VitsSVC/run.sh:114-160]():

```bash
sh egs/svc/VitsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[ExptName] \
    --infer_output_dir ckpts/svc/[ExptName]/result \
    --infer_source_audio_dir [AudioFolder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift"
```

Note: No `--infer_vocoder_dir` parameter needed (built-in vocoder).

Sources: [egs/svc/VitsSVC/README.md:1-125](), [egs/svc/VitsSVC/run.sh:1-160]()

---

## Common Inference Patterns

### Feature Extraction Pipeline

All models in Amphion use a common feature extraction pipeline with both acoustic and content features.

**Acoustic Features:**

| Feature | Extractor | Configuration | Purpose |
|---------|-----------|---------------|---------|
| **Mel-spectrogram** | `acoustic_extractor` | `n_mels`, `hop_length` | Primary acoustic representation |
| **F0 (Pitch)** | `acoustic_extractor` | `f0_min`, `f0_max` | Prosody/melody information |
| **Energy** | `acoustic_extractor` | RMS calculation | Loudness/dynamics |
| **Duration** | `acoustic_extractor` | Phoneme alignment | Timing information |

**Content Features:**

| Feature | Model | Layer/Config | Purpose |
|---------|-------|--------------|---------|
| **Whisper** | `whisper-large-v2` | All layers | Multi-lingual ASR features |
| **ContentVec** | Self-supervised SSL | Layer 12 | Speaker-agnostic content |
| **WeNet** | ASR-based | Final layer | Alternative content features |
| **Hubert** | Clustering + features | Discrete units | Quantized content |
| **W2V-BERT** | `facebook/w2v-bert-2.0` | Layer 17 | Semantic features (MaskGCT, Vevo) |

**Extraction Process:**

From [bins/svc/inference.py:35-68]():

```python
def prepare_for_audio_file(args, cfg, num_workers=1):
    # 1. Prepare metadata
    eval_file = prepare_source_eval_file(cfg, temp_audio_dir, audio_name)
    
    # 2. Extract acoustic features
    acoustic_extractor.extract_utt_acoustic_features_serial(
        metadata, temp_audio_dir, cfg
    )
    
    # 3. Calculate statistics (for normalization)
    acoustic_extractor.cal_mel_min_max(...)
    acoustic_extractor.cal_pitch_statistics_svc(...)
    
    # 4. Extract content features
    content_extractor.extract_utt_content_features_dataloader(
        cfg, metadata, num_workers
    )
```

Sources: [bins/svc/inference.py:35-68]()

### Two-Stage Generation Pattern

Most advanced models follow a two-stage generation pattern that separates semantic and acoustic modeling.

**Common Two-Stage Architecture:**

```mermaid
graph LR
    Input["Input<br/>(Text or Audio)"]
    
    subgraph Stage1["Stage 1: Semantic Generation"]
        Text2Phone["Text → Phonemes<br/>(if TTS)"]
        Audio2Content["Audio → Content<br/>(if VC)"]
        SemanticGen["Semantic Token Generation<br/>• AR: Sequential<br/>• NAR: Parallel"]
    end
    
    subgraph Stage2["Stage 2: Acoustic Generation"]
        AcousticGen["Acoustic Token Generation<br/>• Diffusion<br/>• Flow-matching<br/>• VAE+Flow"]
        Decode["Decode to Mel/Waveform"]
    end
    
    Vocoder["Vocoder<br/>(if needed)"]
    
    Input --> Text2Phone
    Input --> Audio2Content
    Text2Phone --> SemanticGen
    Audio2Content --> SemanticGen
    SemanticGen --> AcousticGen
    AcousticGen --> Decode
    Decode --> Vocoder
    Vocoder --> Output["Audio Output"]
    
    style Stage1 fill:#f9f9f9
    style Stage2 fill:#f9f9f9
```

**Diagram: Two-Stage Generation Pattern**

**Model Implementations:**

| Model | Stage 1 (Semantic) | Stage 2 (Acoustic) | Vocoder |
|-------|-------------------|-------------------|---------|
| **MaskGCT** | T2S: Masked diffusion | S2A: Two-pass RVQ | Built-in codec decoder |
| **Vevo-TTS** | AR transformer (780M) | Flow-matching (350M) | Vocos |
| **Vevo-Voice** | AR transformer | Flow-matching | Vocos |
| **VALL-E** | AR codec LM | NAR codec LM | DualCodec decoder |
| **DiffWaveNetSVC** | Content features | Diffusion decoder | BigVGAN |

**Advantages:**
- **Separation of concerns**: Semantic modeling vs. acoustic details
- **Scalability**: Can improve each stage independently
- **Flexibility**: Mix and match stages (e.g., different vocoders)
- **Efficiency**: Semantic stage is often faster/smaller

### Sampling Strategies

Different model types use different sampling strategies during inference.

**Autoregressive Sampling:**

Used in: Vevo AR transformer, VALL-E AR stage

```python
# Top-k + Top-p (nucleus) sampling with temperature
def sample_token(logits, temperature, top_k, top_p):
    # 1. Apply temperature
    logits = logits / temperature
    
    # 2. Top-k filtering
    top_k_logits, top_k_indices = torch.topk(logits, top_k)
    
    # 3. Top-p (nucleus) filtering
    sorted_logits, sorted_indices = torch.sort(top_k_logits, descending=True)
    cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
    sorted_indices_to_remove = cumulative_probs > top_p
    
    # 4. Sample from filtered distribution
    probs = F.softmax(filtered_logits, dim=-1)
    next_token = torch.multinomial(probs, 1)
    
    return next_token
```

**Typical Parameters:**
- Temperature: 0.2-1.0 (lower = more deterministic)
- Top-k: 20-1000 (limits vocabulary)
- Top-p: 0.85-0.95 (cumulative probability threshold)

**Diffusion Sampling:**

Used in: MaskGCT, DiffWaveNetSVC, DiffComoSVC

```python
# Classifier-Free Guidance (CFG)
def diffusion_step(model, x_t, t, condition):
    # 1. Conditional prediction
    eps_cond = model(x_t, t, condition)
    
    # 2. Unconditional prediction
    eps_uncond = model(x_t, t, null_condition)
    
    # 3. Apply CFG
    eps = eps_uncond + cfg_scale * (eps_cond - eps_uncond)
    
    # 4. Optionally rescale (prevent over-saturation)
    eps = rescale_cfg * eps + (1 - rescale_cfg) * eps_cond
    
    return eps
```

**Typical Parameters:**
- `n_timesteps`: 15-1000 (quality vs. speed trade-off)
- `cfg`: 1.0-5.0 (guidance strength)
- `rescale_cfg`: 0.5-1.0 (prevent artifacts)

**Flow-Matching Sampling:**

Used in: Vevo FM transformer

```python
# Continuous-time ODE solving
def flow_matching_sample(model, z_0, condition, n_steps):
    dt = 1.0 / n_steps
    z_t = z_0
    
    for i in range(n_steps):
        t = i * dt
        # Predict velocity field
        v_t = model(z_t, t, condition)
        # Euler integration
        z_t = z_t + dt * v_t
    
    return z_t
```

**Typical Parameters:**
- `n_steps`: 10-100 (fewer than diffusion)
- `solver`: "euler", "rk4", "adaptive"

### Vocoder Integration

Most models require a separate vocoder to convert intermediate representations (mel-spectrograms or latents) to waveforms.

**Supported Vocoders:**

| Vocoder | Type | Sample Rate | Use Cases |
|---------|------|-------------|-----------|
| **BigVGAN** | GAN-based | 24kHz | Primary SVC vocoder, high fidelity |
| **Vocos** | Fourier-based | 24kHz | Vevo family (unified speech+singing) |
| **HiFi-GAN** | GAN-based | 22.05kHz | Alternative, widely compatible |
| **WaveGlow** | Flow-based | 22.05kHz | Invertible, slower |
| **NSF-HiFiGAN** | Source-filter | 24kHz | Better F0 control |
| **Amphion BigVGAN** | Fine-tuned | 24kHz | Optimized for singing (120h data) |

**Vocoder-Free Models:**
- **VITS-SVC**: Built-in waveform generator
- **MaskGCT**: Uses codec decoder (part of acoustic codec)

**Pretrained Checkpoint Locations:**

From [egs/svc/MultipleContentsSVC/README.md:213-214]():

> The final pretrained singing voice vocoder is released here (called `Amphion Singing BigVGAN`)

Default path: `Amphion/pretrained/bigvgan`

**Integration Example:**

```bash
# Inference with custom vocoder
python bins/svc/inference.py \
    --config exp_config.json \
    --acoustics_dir ckpts/svc/[ExptName] \
    --vocoder_dir pretrained/bigvgan \
    --target_singer "singer_name" \
    --source [audio_dir]
```

Sources: [bins/svc/inference.py:161-166](), [egs/svc/MultipleContentsSVC/README.md:213-214]()

---

## Summary Table

**Model Comparison:**

| Model | Stages | AR/NAR | Sampling | Speed | Vocoder | Best For |
|-------|--------|--------|----------|-------|---------|----------|
| **MaskGCT** | T2S → S2A | NAR | Masked diffusion | Medium | Built-in | Zero-shot TTS |
| **Vevo-TTS** | AR → FM | AR + NAR | Top-k/p + Flow | Fast | Vocos | Style-controllable TTS |
| **Vevo-Voice** | AR → FM | AR + NAR | Top-k/p + Flow | Fast | Vocos | Full voice conversion |
| **DiffWaveNetSVC** | Single | NAR | DDPM/DDIM | Slow | BigVGAN | High-quality SVC |
| **DiffComoSVC** | Single | NAR | Consistency (1-step) | Very Fast | BigVGAN | Real-time SVC |
| **VITS-SVC** | Single | NAR | Flow-based | Fast | None | End-to-end SVC |

**Sources**: All sections above.

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/calc_metrics.py](bins/calc_metrics.py)
- [egs/metrics/README.md](egs/metrics/README.md)
- [pretrained/README.md](pretrained/README.md)
- [pretrained/bert-base-uncased/README.md](pretrained/bert-base-uncased/README.md)
- [pretrained/facebook/bart-base/README.md](pretrained/facebook/bart-base/README.md)
- [pretrained/roberta-base/README.md](pretrained/roberta-base/README.md)

</details>



## Purpose and Scope

This document describes Amphion's comprehensive evaluation framework for assessing the quality of generated audio. The system provides objective metrics across five categories: F0 modeling, energy modeling, intelligibility, spectrogram distortion, and speaker similarity. The evaluation infrastructure supports both paired audio comparisons (reference vs. generated) and content-free similarity assessment.

For information about the training pipeline that produces models to be evaluated, see [Training](#7). For details on the inference pipeline that generates audio for evaluation, see [Inference](#8). For visualization of evaluation results in singing voice conversion contexts, see [SingVisio](#10.1).

## Evaluation System Architecture

The evaluation system is orchestrated by `bins/calc_metrics.py`, which provides a unified interface to 16 different objective metrics. The system operates on pairs of audio directories (reference and generated) and produces JSON-formatted results.

```mermaid
graph TB
    subgraph Input["Input Data"]
        RefDir["Reference Audio Directory<br/>ref_dir/*.wav"]
        GenDir["Generated Audio Directory<br/>deg_dir/*.wav"]
        Config["Configuration Parameters<br/>--metrics, --fs, --similarity_model"]
        LTRFile["Optional Transcription File<br/>ltr_path (for gt_content mode)"]
    end
    
    subgraph MainScript["bins/calc_metrics.py"]
        CalcMetric["calc_metric() Function<br/>Lines 64-165"]
        MetricRouter["Metric Router<br/>METRIC_FUNC Dictionary<br/>Lines 44-61"]
    end
    
    subgraph MetricModules["Metric Implementation Modules"]
        subgraph F0Metrics["F0 Metrics<br/>evaluation/metrics/f0/"]
            FPC["extract_fpc()<br/>F0 Pearson Coefficients"]
            F0RMSE["extract_f0rmse()<br/>F0 Root Mean Square Error"]
            PeriodicityRMSE["extract_f0_periodicity_rmse()<br/>F0 Periodicity RMSE"]
            VUVF1["extract_f1_v_uv()<br/>Voiced/Unvoiced F1 Score"]
        end
        
        subgraph EnergyMetrics["Energy Metrics<br/>evaluation/metrics/energy/"]
            EnergyRMSE["extract_energy_rmse()<br/>Energy Root Mean Square Error"]
            EnergyPC["extract_energy_pearson_coeffcients()<br/>Energy Pearson Coefficients"]
        end
        
        subgraph IntellMetrics["Intelligibility Metrics<br/>evaluation/metrics/intelligibility/"]
            WER["extract_wer()<br/>Word Error Rate"]
            CER["extract_cer()<br/>Character Error Rate"]
        end
        
        subgraph SpecMetrics["Spectrogram Metrics<br/>evaluation/metrics/spectrogram/"]
            MCD["extract_mcd()<br/>Mel Cepstral Distortion"]
            PESQ["extract_pesq()<br/>Perceptual Evaluation"]
            FAD["extract_fad()<br/>Frechet Audio Distance"]
            STOI["extract_stoi()<br/>Short Time Intelligibility"]
            MSTFT["extract_mstft()<br/>Multi-Resolution STFT"]
            SISDR["extract_si_sdr()<br/>Scale Invariant SDR"]
            SISNR["extract_si_snr()<br/>Scale Invariant SNR"]
        end
        
        subgraph SimilarityMetrics["Speaker Similarity<br/>evaluation/metrics/similarity/"]
            Similarity["extract_similarity()<br/>Speaker embedding comparison"]
        end
    end
    
    subgraph PretrainedModels["Pretrained Model Dependencies"]
        WhisperModel["Whisper Model<br/>medium.pt<br/>Used for WER/CER transcription"]
        RawNet3Model["RawNet3<br/>model.pt<br/>Speaker embedding extraction"]
        WavLMModel["WavLM<br/>wavlm-base-plus-sv<br/>Default speaker similarity"]
        BERTModels["BERT/RoBERTa/BART<br/>Required for FAD metric"]
    end
    
    subgraph Output["Output"]
        ResultJSON["result.json<br/>Per-metric scores<br/>JSON format"]
    end
    
    RefDir --> CalcMetric
    GenDir --> CalcMetric
    Config --> CalcMetric
    LTRFile -.-> CalcMetric
    
    CalcMetric --> MetricRouter
    
    MetricRouter --> FPC
    MetricRouter --> F0RMSE
    MetricRouter --> PeriodicityRMSE
    MetricRouter --> VUVF1
    MetricRouter --> EnergyRMSE
    MetricRouter --> EnergyPC
    MetricRouter --> WER
    MetricRouter --> CER
    MetricRouter --> MCD
    MetricRouter --> PESQ
    MetricRouter --> FAD
    MetricRouter --> STOI
    MetricRouter --> MSTFT
    MetricRouter --> SISDR
    MetricRouter --> SISNR
    MetricRouter --> Similarity
    
    WhisperModel --> WER
    WhisperModel --> CER
    RawNet3Model -.-> Similarity
    WavLMModel --> Similarity
    BERTModels --> FAD
    
    FPC --> ResultJSON
    F0RMSE --> ResultJSON
    PeriodicityRMSE --> ResultJSON
    VUVF1 --> ResultJSON
    EnergyRMSE --> ResultJSON
    EnergyPC --> ResultJSON
    WER --> ResultJSON
    CER --> ResultJSON
    MCD --> ResultJSON
    PESQ --> ResultJSON
    FAD --> ResultJSON
    STOI --> ResultJSON
    MSTFT --> ResultJSON
    SISDR --> ResultJSON
    SISNR --> ResultJSON
    Similarity --> ResultJSON
```

**Evaluation System Architecture**: This diagram illustrates how `calc_metrics.py` orchestrates the evaluation pipeline. The system accepts reference and generated audio directories, routes metric requests through the `METRIC_FUNC` dictionary, invokes appropriate metric implementations, and aggregates results into a JSON output file. Pretrained models (Whisper, RawNet3, WavLM, BERT family) support specific metrics that require deep learning-based analysis.

Sources: [bins/calc_metrics.py:1-269](), [egs/metrics/README.md:1-172]()

## Metric Categories

### F0 (Fundamental Frequency) Modeling Metrics

F0 metrics assess the accuracy of pitch modeling in generated audio. These metrics are critical for evaluating prosody quality in speech synthesis and voice conversion tasks.

| Metric Key | Full Name | Description | Implementation |
|------------|-----------|-------------|----------------|
| `fpc` | F0 Pearson Coefficients | Measures linear correlation between reference and generated F0 contours | `evaluation/metrics/f0/f0_pearson_coefficients.py` |
| `f0rmse` | F0 Root Mean Square Error | Quantifies absolute pitch deviation in Hertz | `evaluation/metrics/f0/f0_rmse.py` |
| `f0_periodicity_rmse` | F0 Periodicity RMSE | Evaluates periodicity accuracy in voiced regions | `evaluation/metrics/f0/f0_periodicity_rmse.py` |
| `v_uv_f1` | Voiced/Unvoiced F1 Score | Classification accuracy for voiced vs. unvoiced frames | `evaluation/metrics/f0/v_uv_f1.py` |

**Configuration Options**:
- `--f0_subtract_mean`: Whether to compute F0 metrics with mean value subtracted (default: `True`)
- `--align_method`: Method for aligning feature lengths between reference and generated audio (`dtw` or `cut`, default: `dtw`)

**V/UV F1 Special Handling**: The `v_uv_f1` metric accumulates true positives (TP), false positives (FP), and false negatives (FN) across all utterances before computing the final F1 score, as implemented in [bins/calc_metrics.py:108-121]().

Sources: [bins/calc_metrics.py:23-26](), [bins/calc_metrics.py:48-50](), [bins/calc_metrics.py:108-121](), [bins/calc_metrics.py:209-213](), [egs/metrics/README.md:7-11]()

### Energy Modeling Metrics

Energy metrics evaluate the amplitude envelope modeling accuracy, which is essential for capturing dynamics in synthesized speech.

| Metric Key | Full Name | Description | Implementation |
|------------|-----------|-------------|----------------|
| `energy_rmse` | Energy Root Mean Square Error | Measures RMS energy deviation | `evaluation/metrics/energy/energy_rmse.py` |
| `energy_pc` | Energy Pearson Coefficients | Correlation between reference and generated energy contours | `evaluation/metrics/energy/energy_pearson_coefficients.py` |

**Configuration Options**:
- `--db_scale`: Whether to compute energy metrics in dB scale (default: `True`)

Sources: [bins/calc_metrics.py:19-22](), [bins/calc_metrics.py:45-46](), [bins/calc_metrics.py:203-207](), [egs/metrics/README.md:12-14]()

### Intelligibility Metrics

Intelligibility metrics assess the understandability of synthesized speech by measuring transcription accuracy using Whisper ASR models.

| Metric Key | Full Name | Description | Base Model |
|------------|-----------|-------------|------------|
| `wer` | Word Error Rate | Word-level transcription error rate | Whisper (large) |
| `cer` | Character Error Rate | Character-level transcription error rate | Whisper (large) |

**Operating Modes**:

The intelligibility metrics support two evaluation modes, controlled by the `--intelligibility_mode` parameter:

1. **`gt_audio` mode** (default): Transcribes both reference and generated audio, comparing their transcriptions. This mode evaluates both acoustic quality and intelligibility.

2. **`gt_content` mode**: Compares generated audio transcription against ground truth text from a transcription file specified by `--ltr_path`. This mode isolates intelligibility assessment from reference audio quality.

**Transcription File Format** (for `gt_content` mode):
```
filename|transcription text
sample1.wav|Hello world
sample2.wav|This is a test
```

The system preprocesses transcriptions by removing spaces, punctuation (`.,'!-`), and converting to lowercase, as shown in [bins/calc_metrics.py:89-106]().

**Implementation Details**: The system loads the Whisper `large` model on each audio pair iteration [bins/calc_metrics.py:129-148](), which may be inefficient for large-scale evaluation.

Sources: [bins/calc_metrics.py:27-28](), [bins/calc_metrics.py:51-52](), [bins/calc_metrics.py:89-148](), [bins/calc_metrics.py:230-244](), [egs/metrics/README.md:15-18](), [egs/metrics/README.md:71-73]()

### Spectrogram Distortion Metrics

Spectrogram metrics quantify acoustic fidelity by measuring various forms of spectral distortion between reference and generated audio.

| Metric Key | Full Name | Description | Characteristics |
|------------|-----------|-------------|-----------------|
| `mcd` | Mel Cepstral Distortion | dB-scale cepstral distance | Frame-level, perceptually weighted |
| `pesq` | Perceptual Evaluation of Speech Quality | ITU-T P.862 standard | Perceptual quality, range [-0.5, 4.5] |
| `stoi` | Short Time Objective Intelligibility | Intelligibility prediction | Range [0, 1], speech-specific |
| `fad` | Frechet Audio Distance | Distribution distance in embedding space | Requires BERT/RoBERTa/BART models |
| `mstft` | Multi-Resolution STFT Distance | Multi-scale spectral loss | Multiple FFT window sizes |
| `si_sdr` | Scale Invariant Signal-to-Distortion Ratio | Scale-invariant distortion measure | Separation task oriented |
| `si_snr` | Scale Invariant Signal-to-Noise Ratio | Scale-invariant SNR | Separation task oriented |

**FAD Metric Special Requirements**: 

The FAD metric operates on audio distributions rather than paired samples, requiring HuggingFace transformer models for audio embedding extraction. When systems cannot access `huggingface.co`, offline model preparation is necessary:

1. Download models: `bert-base-uncased`, `roberta-base`, `facebook/bart-base`
2. Place in `pretrained/` directory following the structure in [pretrained/README.md:132-215]()
3. Update tokenizer paths in the `laion_clap` library as described in [egs/metrics/README.md:128-171]()

**Directory Structure for Offline FAD**:
```
Amphion/pretrained/
├── bert-base-uncased/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── vocab.txt
├── roberta-base/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── vocab.json
└── facebook/
    └── bart-base/
        ├── config.json
        └── pytorch_model.bin
```

Sources: [bins/calc_metrics.py:30-42](), [bins/calc_metrics.py:54-60](), [egs/metrics/README.md:18-26](), [egs/metrics/README.md:128-171](), [pretrained/README.md:132-215]()

### Speaker Similarity Metrics

Speaker similarity metrics evaluate whether generated audio preserves the target speaker's identity by comparing speaker embeddings extracted from pretrained models.

**Supported Models**:

| Model | Implementation | Embedding Source | Key Parameter |
|-------|----------------|------------------|---------------|
| WavLM | `microsoft/wavlm-base-plus-sv` | Self-supervised speech representation | `--similarity_model wavlm` (default) |
| RawNet3 | `jungjee/RawNet3` | End-to-end speaker verification | `--similarity_model rawnet` |
| Resemblyzer | `resemble-ai/Resemblyzer` | Speaker encoder | `--similarity_model resemblyzer` |

**Operating Modes**:

The `--similarity_mode` parameter controls how speaker similarity is computed:

1. **`pairwith` mode** (default): Computes similarity for paired audio files (same filename in both directories). Use case: Evaluating voice conversion where content is preserved but speaker identity is changed.

2. **`overall` mode**: Computes average similarity across all possible pairs between reference and generated directories (content-free). Use case: Zero-shot TTS evaluation where content differs between reference and generated.

**Model Selection Rationale**:
- **WavLM**: Default choice, balanced performance, pre-trained on speech tasks
- **RawNet3**: Requires manual download from [pretrained/README.md:118-129](), specialized for speaker verification
- **Resemblyzer**: Lightweight alternative, good for real-time applications

**Offline WavLM Setup**: When `huggingface.co` is inaccessible, download the model from `microsoft/wavlm-base-plus-sv` and place files in `pretrained/wavlm/` following [pretrained/README.md:217-227]().

Sources: [bins/calc_metrics.py:29](), [bins/calc_metrics.py:53](), [bins/calc_metrics.py:216-228](), [egs/metrics/README.md:26-31](), [egs/metrics/README.md:103-125](), [pretrained/README.md:118-129](), [pretrained/README.md:217-227]()

## Metric Computation Flow

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        LoadArgs["Parse Arguments<br/>argparse.ArgumentParser<br/>Lines 168-251"]
        BuildMetricList["Build Metric List<br/>--metrics parameter<br/>Lines 184-188"]
        LoadPretrained["Load Pretrained Models<br/>Whisper: Lines 129-133<br/>Speaker models: similarity_model"]
    end
    
    subgraph PairedMetrics["Paired Audio Metrics<br/>Lines 78-159"]
        GlobFiles["Enumerate Generated Files<br/>glob(deg_dir + '/*.wav')<br/>Lines 81-87"]
        PairAudios["Match Reference Files<br/>ref_dir/{uid}.wav<br/>Lines 85-87"]
        LoadGTContent["Optional: Load GT Transcriptions<br/>For gt_content mode<br/>Lines 90-106"]
        
        subgraph PerPairLoop["For Each Audio Pair"]
            ExtractFeature["Extract Features<br/>F0, Energy, Mel<br/>Inside metric functions"]
            AlignFeatures["Align Feature Lengths<br/>DTW or Cut<br/>--align_method"]
            ComputeScore["Compute Metric Score<br/>METRIC_FUNC[metric]()<br/>Lines 138-154"]
            AccumulateTP["Special: Accumulate TP/FP/FN<br/>For v_uv_f1<br/>Lines 113-119"]
        end
        
        AggregateScores["Aggregate Scores<br/>np.mean(scores)<br/>Line 159"]
    end
    
    subgraph DistributionMetrics["Distribution Metrics<br/>Lines 74-76"]
        ComputeFAD["Compute FAD<br/>extract_fad(ref_dir, deg_dir)<br/>Operates on full directories"]
        ComputeSimilarityOverall["Compute Similarity (overall mode)<br/>extract_similarity(ref_dir, deg_dir)<br/>All pairs comparison"]
    end
    
    subgraph OutputPhase["Output Phase<br/>Lines 161-164"]
        BuildJSON["Build Result Dictionary<br/>defaultdict()<br/>Line 71"]
        DumpJSON["Write result.json<br/>json.dumps(result, indent=4)<br/>Lines 161-164"]
    end
    
    LoadArgs --> BuildMetricList
    BuildMetricList --> LoadPretrained
    LoadPretrained --> PairedMetrics
    LoadPretrained --> DistributionMetrics
    
    BuildMetricList -->|"Check if 'fad' or 'similarity'"| DistributionMetrics
    BuildMetricList -->|"Other metrics"| PairedMetrics
    
    PairedMetrics --> GlobFiles
    GlobFiles --> PairAudios
    PairAudios --> LoadGTContent
    LoadGTContent --> PerPairLoop
    
    PerPairLoop --> ExtractFeature
    ExtractFeature --> AlignFeatures
    AlignFeatures --> ComputeScore
    ComputeScore --> AccumulateTP
    AccumulateTP --> AggregateScores
    
    DistributionMetrics --> ComputeFAD
    DistributionMetrics --> ComputeSimilarityOverall
    
    AggregateScores --> BuildJSON
    ComputeFAD --> BuildJSON
    ComputeSimilarityOverall --> BuildJSON
    BuildJSON --> DumpJSON
```

**Metric Computation Flow**: This diagram maps the execution flow of `calc_metrics.py` to specific code locations. The system bifurcates into two paths: paired metrics iterate through matched audio files computing per-sample scores, while distribution metrics (FAD, overall similarity) operate on entire directories. Special handling for `v_uv_f1` accumulates TP/FP/FN globally before computing the final F1 score. Results are aggregated into a JSON dictionary and written to disk.

Sources: [bins/calc_metrics.py:64-269]()

## Usage and Configuration

### Basic Invocation

The evaluation script is invoked via `bins/calc_metrics.py` or the convenience wrapper `egs/metrics/run.sh`:

```bash
cd Amphion

# Direct Python invocation
python bins/calc_metrics.py \
    --ref_dir /path/to/reference/audios \
    --deg_dir /path/to/generated/audios \
    --dump_dir /path/to/output \
    --metrics fpc f0rmse mcd pesq similarity

# Via run.sh wrapper (recommended)
sh egs/metrics/run.sh \
    --reference_folder /path/to/reference/audios \
    --generated_folder /path/to/generated/audios \
    --dump_folder /path/to/output \
    --metrics "fpc f0rmse mcd pesq similarity"
```

### Directory Structure Requirements

The system expects matched audio pairs with identical filenames:

```
reference_folder/
├── sample1.wav
├── sample2.wav
└── sample3.wav

generated_folder/
├── sample1.wav
├── sample2.wav
└── sample3.wav
```

File pairing is based on the basename extracted from generated files [bins/calc_metrics.py:85-86]():
```python
uid = file.split("/")[-1].split(".wav")[0]
file_gt = ref_dir + "/{}.wav".format(uid)
```

Sources: [egs/metrics/README.md:44-56](), [bins/calc_metrics.py:81-87]()

### Configuration Parameters

**Core Parameters** (required):

| Parameter | Type | Description |
|-----------|------|-------------|
| `--ref_dir` / `--reference_folder` | str | Path to reference audio directory |
| `--deg_dir` / `--generated_folder` | str | Path to generated audio directory |
| `--dump_dir` / `--dump_folder` | str | Path to output directory for `result.json` |
| `--metrics` | str[] | Space-separated list of metric keys (e.g., `"fpc mcd pesq"`) |

**Optional Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--fs` | int | None | Sampling rate for all audio (resampling applied if specified) |
| `--align_method` | str | `dtw` | Feature alignment method: `dtw` or `cut` |
| `--db_scale` | bool | True | Compute energy metrics in dB scale |
| `--f0_subtract_mean` | bool | True | Subtract mean from F0 before computing metrics |

**Similarity Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--similarity_model` | str | `wavlm` | Model for speaker similarity: `wavlm`, `rawnet`, or `resemblyzer` |
| `--similarity_mode` | str | `pairwith` | Comparison mode: `pairwith` (paired) or `overall` (all combinations) |

**Intelligibility Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--intelligibility_mode` | str | `gt_audio` | Reference mode: `gt_audio` (transcribe reference) or `gt_content` (use ground truth text) |
| `--ltr_path` | str | None | Path to transcription file (required for `gt_content` mode) |
| `--language` | str | `english` | Language for WER/CER: `english` or `chinese` |

Sources: [bins/calc_metrics.py:168-251](), [bins/calc_metrics.py:254-268](), [egs/metrics/README.md:59-74]()

### Example Workflows

**Example 1: Comprehensive TTS Evaluation**

Evaluate synthesized speech with F0, energy, intelligibility, and similarity metrics:

```bash
sh egs/metrics/run.sh \
    --reference_folder data/reference \
    --generated_folder output/synthesized \
    --dump_folder results/tts_eval \
    --metrics "fpc f0rmse energy_rmse energy_pc wer cer mcd pesq similarity" \
    --similarity_mode pairwith \
    --intelligibility_mode gt_audio
```

**Example 2: Voice Conversion with Ground Truth Content**

Evaluate voice conversion where content is known but different from reference speaker:

```bash
sh egs/metrics/run.sh \
    --reference_folder data/target_speaker \
    --generated_folder output/converted \
    --dump_folder results/vc_eval \
    --metrics "similarity mcd pesq wer" \
    --similarity_mode overall \
    --intelligibility_mode gt_content \
    --ltr_path data/transcriptions.txt
```

**Example 3: Spectrogram-Only Quality Assessment**

Fast evaluation using only spectrogram-based metrics (no deep learning models):

```bash
sh egs/metrics/run.sh \
    --reference_folder data/reference \
    --generated_folder output/generated \
    --dump_folder results/spectral_eval \
    --metrics "mcd mstft pesq stoi si_sdr" \
    --fs 24000
```

Sources: [egs/metrics/README.md:76-125]()

## Pretrained Model Dependencies

### Required Models by Metric

The following table maps metrics to their required pretrained models:

| Metric(s) | Required Model(s) | Download Location | Storage Path |
|-----------|-------------------|-------------------|--------------|
| `wer`, `cer` | Whisper (medium) | [OpenAI Whisper](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) | `pretrained/whisper/medium.pt` |
| `similarity` (RawNet3) | RawNet3 | [HuggingFace](https://huggingface.co/jungjee/RawNet3) | `pretrained/rawnet3/model.pt` |
| `similarity` (WavLM) | WavLM-base-plus-sv | [HuggingFace](https://huggingface.co/microsoft/wavlm-base-plus-sv) | `pretrained/wavlm/` |
| `fad` | BERT-base-uncased<br/>RoBERTa-base<br/>BART-base | [HuggingFace BERT](https://huggingface.co/bert-base-uncased)<br/>[HuggingFace RoBERTa](https://huggingface.co/roberta-base)<br/>[HuggingFace BART](https://huggingface.co/facebook/bart-base) | `pretrained/bert-base-uncased/`<br/>`pretrained/roberta-base/`<br/>`pretrained/facebook/bart-base/` |

### Model Installation

**Whisper Setup**:

```bash
cd Amphion/pretrained
mkdir -p whisper
cd whisper
wget https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt
```

**RawNet3 Setup**:

```bash
cd Amphion/pretrained
mkdir -p rawnet3
cd rawnet3
# Download model.pt from https://huggingface.co/jungjee/RawNet3
```

**WavLM Setup**:

```bash
cd Amphion/pretrained
mkdir -p wavlm
cd wavlm
# Download config.json, preprocessor_config.json, pytorch_model.bin
# from https://huggingface.co/microsoft/wavlm-base-plus-sv
```

**FAD Models Setup** (for offline use):

Download all files for each model from HuggingFace and place in the corresponding directory structure. Then update the `laion_clap` library's tokenizer paths by creating and running the script described in [egs/metrics/README.md:132-171]().

Sources: [pretrained/README.md:97-130](), [pretrained/README.md:132-227](), [egs/metrics/README.md:38-40](), [egs/metrics/README.md:128-172]()

## Output Format

The evaluation system outputs a single JSON file named `result.json` in the specified dump directory. The file contains metric names as keys and their computed values as string-formatted numbers:

```json
{
    "fpc": "0.9234",
    "f0rmse": "12.45",
    "energy_rmse": "2.31",
    "mcd": "4.56",
    "pesq": "3.21",
    "similarity": "0.8765",
    "wer": "0.0523",
    "cer": "0.0189"
}
```

**Note on Value Types**: All metric values are stored as strings [bins/calc_metrics.py:159-164](), requiring parsing if numerical operations are needed downstream.

**Missing Values**: If a metric computation fails or returns `NaN` for a particular audio pair, that pair is excluded from the mean calculation [bins/calc_metrics.py:155-156](). No explicit indication of excluded samples is provided in the output.

Sources: [bins/calc_metrics.py:161-164](), [bins/calc_metrics.py:155-159]()

## Implementation Notes

### Performance Considerations

1. **Whisper Loading**: The system loads the Whisper model inside the loop for each audio pair [bins/calc_metrics.py:129-133](), which is inefficient for large-scale evaluation. Consider modifying the code to load the model once before the loop for better performance.

2. **GPU Utilization**: The script checks for CUDA availability and moves Whisper to GPU if available [bins/calc_metrics.py:131-133](), but this only applies to WER/CER metrics.

3. **FAD and Similarity**: These metrics operate on entire directories rather than individual pairs [bins/calc_metrics.py:74-76](), making them more efficient for large-scale evaluation but requiring all audio to fit in memory.

### Alignment Methods

The `--align_method` parameter controls how feature sequences of different lengths are handled:

- **`dtw` (default)**: Dynamic Time Warping aligns features by finding optimal temporal correspondence
- **`cut`**: Truncates features to the shorter sequence length

DTW is generally more robust for variable-duration audio but computationally more expensive.

Sources: [bins/calc_metrics.py:129-133](), [bins/calc_metrics.py:74-76](), [bins/calc_metrics.py:196-200]()

### Extensibility

To add a new metric to the evaluation framework:

1. Implement the metric function in the appropriate subdirectory under `evaluation/metrics/`
2. Add the function to the `METRIC_FUNC` dictionary in [bins/calc_metrics.py:44-61]()
3. Add any new command-line arguments to the parser in [bins/calc_metrics.py:168-251]()
4. Document the metric in [egs/metrics/README.md]()

The metric function signature should be:
```python
def extract_metric(audio_ref, audio_deg, kwargs=None):
    # Extract features and compute metric
    return score  # float or (tp, fp, fn) tuple for F1 metrics
```

For distribution-level metrics (like FAD), the signature should be:
```python
def extract_metric(ref_dir, deg_dir, kwargs=None):
    # Operate on entire directories
    return score  # float
```

Sources: [bins/calc_metrics.py:44-61](), [bins/calc_metrics.py:64-165]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/visualization/README.md](egs/visualization/README.md)
- [egs/visualization/SingVisio/README.md](egs/visualization/SingVisio/README.md)
- [imgs/visualization/SingVisio_system.jpg](imgs/visualization/SingVisio_system.jpg)
- [preprocessors/Emilia/main_multi.py](preprocessors/Emilia/main_multi.py)
- [visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf](visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf)
- [visualization/SingVisio/webpage/README.md](visualization/SingVisio/webpage/README.md)

</details>



## Purpose and Scope

This document describes Amphion's visualization capabilities, focusing on the **SingVisio** visual analytics system for interactive analysis of diffusion-based singing voice conversion models. SingVisio provides a web-based interface for examining the step-wise generation process, comparing results across different conditions, and evaluating model performance through multiple metrics.

For information about the underlying singing voice conversion models being visualized, see [Singing Voice Conversion (SVC)](#5). For evaluation metrics used in visualization, see [Evaluation and Metrics](#9).

Sources: [egs/visualization/SingVisio/README.md:1-13](), [egs/visualization/README.md:1-19]()

---

## System Overview

SingVisio is designed as an educational and research tool to help users understand the inner workings of diffusion-based generative models, particularly for singing voice conversion. The system visualizes the denoising generation process at each diffusion step, allowing users to observe how the model progressively refines audio from noise to the final output.

### Supported Models

Currently, Amphion provides visualization support for:

| Model | Type | Status | Recipe Path |
|-------|------|--------|-------------|
| **MultipleContentsSVC** | Diffusion-based SVC | Production | `egs/svc/MultipleContentsSVC/` |
| **FastSpeech2** | Transformer-based TTS | In Development | `egs/tts/FastSpeech2/` |
| **VITS** | Flow-based TTS | In Development | `egs/tts/VITS/` |

The primary implementation focuses on **MultipleContentsSVC**, a diffusion-based singing voice conversion model that serves as the back-end generation model for SingVisio.

### Core Capabilities

SingVisio supports five analysis tasks:

- **T1**: Step-wise Diffusion Generation Comparison - Investigate evolution and quality of converted results at each diffusion step
- **T2**: Step-wise Metric Comparison - Examine metric changes throughout diffusion steps
- **T3**: Pair-wise SVC Comparison with Different Target Singers
- **T4**: Pair-wise SVC Comparison with Different Source Singers
- **T5**: Pair-wise SVC Comparison with Different Songs

Sources: [egs/visualization/SingVisio/README.md:39-49](), [egs/visualization/README.md:7-18]()

---

## System Architecture

SingVisio comprises two main components: a web-based front-end user interface and a back-end generation model.

### High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (D3.js)"]
        IndexHTML["index.html<br/>Entry point"]
        ConfigJSON["config/default.json<br/>Configuration"]
        Resources["resources/<br/>JavaScript + CSS"]
        
        InitJS["init.js<br/>Load config, initialize"]
        FunctionJS["function.js<br/>Visualization functions"]
        EventJS["event.js<br/>Event bindings"]
        
        Resources --> InitJS
        Resources --> FunctionJS
        Resources --> EventJS
    end
    
    subgraph Views["View Components"]
        ControlPanel["Control Panel (A)<br/>Mode selection, data choice"]
        StepView["Step View (B)<br/>Diffusion process overview"]
        ComparisonView["Comparison View (C)<br/>Condition comparison"]
        ProjectionView["Projection View (D)<br/>Trajectory visualization"]
        MetricView["Metric View (E)<br/>Objective metrics"]
    end
    
    subgraph Backend["Backend Layer (Python)"]
        FlaskServer["server.py<br/>Flask application<br/>Gunicorn WSGI"]
        DataProc["Data Processing<br/>numpy, scikit-learn"]
    end
    
    subgraph Data["Data Storage"]
        ProcessedData["Processed Data<br/>60-70 GB<br/>Audio, spectrograms, metrics"]
        ReferenceAudio["Reference Audio<br/>WAV files"]
        MetricData["Metric Curves<br/>JSON files"]
    end
    
    subgraph Model["Generation Model"]
        MultipleContentsSVC["MultipleContentsSVC<br/>Diffusion-based SVC<br/>egs/svc/MultipleContentsSVC/"]
    end
    
    ConfigJSON --> InitJS
    IndexHTML --> InitJS
    InitJS --> ControlPanel
    InitJS --> StepView
    InitJS --> ComparisonView
    InitJS --> ProjectionView
    InitJS --> MetricView
    
    FunctionJS --> Views
    EventJS --> Views
    
    Views -->|HTTP Requests| FlaskServer
    FlaskServer --> DataProc
    DataProc --> ProcessedData
    DataProc --> ReferenceAudio
    DataProc --> MetricData
    
    MultipleContentsSVC -->|Generates| ProcessedData
    
    ProcessedData -->|Serves| FlaskServer
```

Sources: [egs/visualization/SingVisio/README.md:15-18](), [visualization/SingVisio/webpage/README.md:13-21]()

### Technology Stack

The frontend is built using modern web technologies:

- **D3.js**: JavaScript library for dynamic, interactive data visualizations
- **Tailwind CSS**: Utility-first CSS framework for styling
- **Flowbite**: Component library built on Tailwind CSS
- **Driver.js**: Library for creating guided tours and tooltips

The backend uses Python with:

- **Flask**: Lightweight web framework
- **Gunicorn**: WSGI HTTP server for production deployment
- **NumPy**: Numerical computing for data processing
- **scikit-learn**: Machine learning utilities for projection and analysis

Sources: [visualization/SingVisio/webpage/README.md:5-10](), [visualization/SingVisio/webpage/README.md:114-117]()

---

## Frontend Architecture

### File Structure and Components

```mermaid
graph TD
    subgraph WebRoot["visualization/SingVisio/webpage/"]
        Index["index.html<br/>Entry point<br/>baseLink configuration"]
        
        subgraph ConfigDir["config/"]
            DefaultJSON["default.json<br/>Data paths, modes<br/>Metric configuration"]
        end
        
        subgraph ImgDir["img/"]
            ImageFiles["Image assets"]
        end
        
        subgraph ResourcesDir["resources/"]
            InitScript["init.js<br/>Load configuration<br/>Initialize variables"]
            FunctionScript["function.js<br/>Visualization functions<br/>D3.js rendering"]
            EventScript["event.js<br/>Mouse/keyboard bindings<br/>Interaction handlers"]
            StyleCSS["CSS styles<br/>Tailwind + custom"]
        end
        
        Dockerfile["Dockerfile<br/>Container deployment"]
    end
    
    Index -->|Loads| DefaultJSON
    Index -->|References| ImgDir
    Index -->|Includes| ResourcesDir
    
    InitScript -->|"Reads config"| DefaultJSON
    InitScript -->|"Calls"| FunctionScript
    EventScript -->|"Binds to"| FunctionScript
```

The webpage is structured as a static site with no build process required. The `index.html` file serves as the entry point and configures the `baseLink` variable to specify the data source location (either a remote server or local `data/` folder).

Sources: [visualization/SingVisio/webpage/README.md:13-21](), [visualization/SingVisio/webpage/README.md:98-108]()

### View Components and User Interface

SingVisio's user interface is organized into five coordinated views:

```mermaid
graph LR
    subgraph UserInterface["SingVisio User Interface"]
        A["(A) Control Panel<br/>- Display mode toggle<br/>- Dataset selection<br/>- Source/target/song choice<br/>- Step slider"]
        
        B["(B) Step View<br/>- Overview of diffusion steps<br/>- Step-wise spectrograms<br/>- Audio playback controls<br/>- Progress visualization"]
        
        C["(C) Comparison View<br/>- Side-by-side comparison<br/>- Different conditions<br/>- Spectrogram overlays<br/>- Audio player sync"]
        
        D["(D) Projection View<br/>- Trajectory visualization<br/>- With/without conditions<br/>- Dimensionality reduction<br/>- Step-wise positions"]
        
        E["(E) Metric View<br/>- Objective metrics display<br/>- Metric curves across steps<br/>- Interactive examination<br/>- Best step highlighting"]
    end
    
    A -->|"Controls display in"| B
    A -->|"Controls display in"| C
    A -->|"Controls display in"| D
    A -->|"Controls display in"| E
    
    B -.->|"Linked selection"| C
    B -.->|"Linked selection"| D
    B -.->|"Linked selection"| E
```

**View Descriptions:**

- **Control Panel (A)**: Enables users to adjust display mode (basic/advanced) and select data for visual analysis including dataset, source singer, target singer, and song choices [egs/visualization/SingVisio/README.md:54]()

- **Step View (B)**: Offers an overview of the diffusion generation process, showing how the model progressively refines audio at each denoising step [egs/visualization/SingVisio/README.md:55]()

- **Comparison View (C)**: Facilitates easy comparison of conversion results under different conditions (different target singers, source singers, or songs) [egs/visualization/SingVisio/README.md:56]()

- **Projection View (D)**: Assists in observing the diffusion steps' trajectory with or without conditions, using dimensionality reduction to visualize the high-dimensional latent space [egs/visualization/SingVisio/README.md:57]()

- **Metric View (E)**: Displays objective metrics evaluated on the diffusion-based SVC model, allowing interactive examination of metric trends across diffusion steps [egs/visualization/SingVisio/README.md:58]()

Sources: [egs/visualization/SingVisio/README.md:52-58]()

---

## Configuration System

SingVisio uses a JSON-based configuration system to specify data paths, modes, and visualization settings.

### Configuration File Structure

The primary configuration file is located at `visualization/SingVisio/webpage/config/default.json`. This file defines:

**Main Configuration Sections:**

| Section | Purpose | Required |
|---------|---------|----------|
| `pathData` | Maps modes to datasets and data paths | Yes |
| `mapToName` | Singer ID to display name mapping | Yes |
| `mapToSong` | Song ID to display name mapping | Yes |
| `mapToSpace` | Space/projection ID mapping | Optional |
| `picTypes` | Supported picture types for visualization | Yes |
| `evaluation_data` | Metric data for each combination | Yes |
| `colorList` | Color palette for visualizations | Yes |
| `histogramData` | Summary metric data for overview | Yes |

### Path Data Configuration

The `pathData` section supports multiple modes, each with its own configuration:

```json
{
    "pathData": {
        "<mode_name>": {
            "users": ["basic", "advanced"],
            "multi": ["<id>"],
            "curve": true,
            "referenceMap": {
                "<sourcesinger_id>": [
                    "<path_to_wav>"
                ]
            },
            "data": [
                {
                    "dataset": "<dataset_name>",
                    "basePath": "<path_to_processed_data>",
                    "pathMap": {
                        "<sourcesinger_id>": {
                            "songs": ["<song_id>"],
                            "targets": ["<target_id>"]
                        }
                    }
                }
            ]
        }
    }
}
```

**Key Configuration Parameters:**

- `users`: Array specifying supported user modes (`"basic"` or `"advanced"`)
- `multi`: Enables multiple choices for configured checkbox (song_id, sourcesinger_id, or target_id)
- `curve`: Boolean flag indicating whether metric curves should be displayed
- `referenceMap`: Maps source singer IDs to reference audio file paths
- `data`: Array of dataset configurations, each containing:
  - `dataset`: Dataset name identifier
  - `basePath`: Root path to processed data
  - `pathMap`: Nested mapping of source singers to their songs and target singers

Sources: [visualization/SingVisio/webpage/README.md:29-96]()

### Data Source Configuration

The system supports both remote and local data sources. The data source is configured in `index.html` at line 15:

```html
<script>
    const baseLink = ''; // Empty string for local, or URL for remote
</script>
```

- **Local Data**: Set `baseLink` to empty string (`''`), system reads from `data/` folder
- **Remote Data**: Set `baseLink` to server URL (without trailing slash)

The total size of pre-processed data is approximately 60-70 GB, including audio files, spectrograms, metrics, and projection data.

Sources: [visualization/SingVisio/webpage/README.md:98-108]()

---

## Backend Server Architecture

### Flask Application Structure

```mermaid
graph TB
    subgraph ServerProcess["server.py Flask Application"]
        GunicornWSGI["Gunicorn WSGI Server<br/>8 workers<br/>Port 8080"]
        FlaskApp["Flask App Instance"]
        
        subgraph Routes["HTTP Routes"]
            StaticRoute["/static/*<br/>Serve static files"]
            DataRoute["/data/*<br/>Serve processed data"]
            APIRoute["/api/*<br/>Data processing endpoints"]
        end
        
        subgraph Processing["Data Processing"]
            NumpyProc["NumPy Operations<br/>Array manipulation"]
            SKLearn["scikit-learn<br/>Projection/clustering"]
            FileIO["File I/O<br/>JSON, WAV, NPY"]
        end
    end
    
    subgraph DataStore["Data Storage"]
        ProcessedDir["processed_data/<br/>- Spectrograms<br/>- Metrics<br/>- Audio files"]
        ConfigData["config/<br/>Configuration JSON"]
    end
    
    subgraph Client["Web Browser"]
        D3Viz["D3.js Visualizations"]
        AudioPlayer["HTML5 Audio Players"]
    end
    
    GunicornWSGI --> FlaskApp
    FlaskApp --> Routes
    Routes --> Processing
    Processing --> DataStore
    
    Client -->|"HTTP GET/POST"| GunicornWSGI
    DataStore -->|"Serves files"| Routes
    Routes -->|"JSON/Audio"| Client
```

The backend server is a Python Flask application deployed using Gunicorn, a production-grade WSGI HTTP server. The server handles:

1. **Static file serving**: HTML, CSS, JavaScript, and image assets
2. **Data file serving**: Processed audio, spectrograms, and metric files
3. **API endpoints**: Data processing and transformation requests
4. **CORS support**: Enabled via `flask_cors` for cross-origin requests

### Server Startup

To start the server, run the following commands from the `visualization/SingVisio/webpage/` directory:

```bash
# Install dependencies
pip install numpy scikit-learn flask flask_cors gunicorn

# Start server with 8 workers on port 8080
gunicorn -w 8 -b 0.0.0.0:8080 server:app
```

The server will be accessible at `http://localhost:8080/`.

Sources: [visualization/SingVisio/webpage/README.md:114-124]()

---

## Data Pipeline and Processing

### Data Generation Workflow

```mermaid
graph TD
    subgraph ModelGeneration["MultipleContentsSVC Model"]
        SVCModel["Diffusion-based SVC Model<br/>egs/svc/MultipleContentsSVC/"]
        DiffusionSteps["Diffusion Steps<br/>0 to 1000 steps<br/>Progressive denoising"]
    end
    
    subgraph FeatureExtraction["Feature Extraction at Each Step"]
        Spectrogram["Mel Spectrogram<br/>Time-frequency representation"]
        Metrics["Objective Metrics<br/>- MCD, PESQ<br/>- F0 metrics<br/>- Speaker similarity"]
        Embeddings["Latent Embeddings<br/>High-dimensional features<br/>For projection"]
    end
    
    subgraph DataPreprocessing["Data Preprocessing"]
        AudioExport["Export Audio Files<br/>WAV format<br/>Per-step outputs"]
        MetricCompute["Compute Metrics<br/>Curve generation<br/>Best step detection"]
        Projection["Dimensionality Reduction<br/>scikit-learn<br/>2D visualization"]
    end
    
    subgraph DataStorage["Processed Data Storage"]
        AudioFiles["Audio Files<br/>data/<mode>/<dataset>/<combination>/audio/"]
        SpectrogramFiles["Spectrogram Images<br/>PNG format"]
        MetricJSON["Metric Data<br/>JSON format<br/>Per-step values"]
        ProjectionData["Projection Coordinates<br/>2D/3D positions"]
    end
    
    SVCModel --> DiffusionSteps
    DiffusionSteps --> Spectrogram
    DiffusionSteps --> Metrics
    DiffusionSteps --> Embeddings
    
    Spectrogram --> AudioExport
    Spectrogram --> SpectrogramFiles
    Metrics --> MetricCompute
    Embeddings --> Projection
    
    AudioExport --> AudioFiles
    MetricCompute --> MetricJSON
    Projection --> ProjectionData
    
    AudioFiles -->|"Serves to"| WebInterface["Web Interface"]
    SpectrogramFiles -->|"Serves to"| WebInterface
    MetricJSON -->|"Serves to"| WebInterface
    ProjectionData -->|"Serves to"| WebInterface
```

### Data Organization

The processed data is organized hierarchically:

```
data/
├── <mode_name>/
│   ├── <dataset_name>/
│   │   ├── <sourcesinger_id>_<song_id>_<target_id>/
│   │   │   ├── audio/
│   │   │   │   ├── step_0000.wav
│   │   │   │   ├── step_0010.wav
│   │   │   │   └── ...
│   │   │   ├── spectrograms/
│   │   │   │   ├── step_0000.png
│   │   │   │   └── ...
│   │   │   ├── metrics.json
│   │   │   └── projection.json
```

This structure allows the frontend to efficiently load and display data based on user selections in the Control Panel.

Sources: [visualization/SingVisio/webpage/README.md:27-59](), [egs/visualization/SingVisio/README.md:28]()

---

## Development Workflow

SingVisio follows a systematic seven-step development workflow for building visualization systems:

### Seven-Step Process

```mermaid
graph TD
    Step1["Step 1: Identify Model<br/>Select model for visualization<br/>(e.g., MultipleContentsSVC)"]
    Step2["Step 2: Task Analysis<br/>Discuss with experts/users<br/>Define visualization goals<br/>Determine what to show"]
    Step3["Step 3: Data & Feature Generation<br/>Produce visualization data<br/>Extract features from model<br/>Real-time or pre-computed"]
    Step4["Step 4: Design User Interface<br/>Design views and layouts<br/>Display model structure<br/>Show data and features"]
    Step5["Step 5: Iterative Refinement<br/>Test with users<br/>Improve UX/UI<br/>Optimize performance"]
    Step6["Step 6: User Study Preparation<br/>Design questionnaires<br/>Evaluate system design<br/>Measure explainability"]
    Step7["Step 7: Evaluation & Improvement<br/>Conduct user study<br/>Case study analysis<br/>Expert feedback"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 -.->|"Iterate"| Step4
    Step5 --> Step6
    Step6 --> Step7
    Step7 -.->|"Major changes"| Step4
```

**Detailed Step Descriptions:**

1. **Identify the Model for Visualization**: Begin by selecting the model to visualize (e.g., diffusion-based SVC, transformer-based TTS)

2. **Task Analysis**: Analyze specific tasks through discussions with domain experts, model builders, and potential users. Determine what to visualize, such as the denoising generation process in diffusion models

3. **Data and Feature Generation**: Produce the data and features necessary for visualization based on the selected model. Can be generated offline or in real-time

4. **Design the User Interface**: Design and develop the user interface to effectively display model structure, data, and features using appropriate visualization techniques

5. **Iterative Refinement**: Iteratively refine the UI design based on user feedback for better visualization experience

6. **User Study Preparation**: Design questionnaires to evaluate the system in terms of system design, functionality, explainability, and user-friendliness

7. **Evaluation and Improvement**: Conduct comprehensive evaluations through user study, case study, and expert study to evaluate, analyze, and improve the system

Sources: [egs/visualization/SingVisio/README.md:20-37]()

### User Study

SingVisio includes a user study component to gather feedback on system effectiveness. The user study evaluates:

- System design and organization
- Functionality and feature completeness
- Model explainability and educational value
- User-friendliness and ease of use

A user study questionnaire is available, and users are encouraged to provide feedback after experiencing the system.

Sources: [egs/visualization/SingVisio/README.md:66-68]()

---

## Deployment Options

### Local Development Server

For development and testing:

```bash
cd visualization/SingVisio/webpage/
gunicorn -w 8 -b 0.0.0.0:8080 server:app
```

### Docker Deployment

The system includes a Dockerfile for containerized deployment:

```
visualization/SingVisio/webpage/
└── Dockerfile
```

This enables consistent deployment across different environments and simplifies production hosting.

### Online Deployment

SingVisio is deployed online and accessible at:
- **OpenXLab Platform**: https://openxlab.org.cn/apps/detail/Amphion/SingVisio
- **Demo Video**: Available via Google Drive

The online deployment hosts the 60-70 GB of pre-processed data on a remote server, with the `baseLink` variable configured to point to this server for efficient data loading.

Sources: [egs/visualization/SingVisio/README.md:3-13](), [visualization/SingVisio/webpage/README.md:21]()

---

## Integration with Amphion Models

### MultipleContentsSVC Integration

SingVisio's primary backend model is MultipleContentsSVC, a diffusion-based singing voice conversion model:

```mermaid
graph LR
    subgraph MultipleContentsSVC["MultipleContentsSVC Model"]
        ModelCode["egs/svc/MultipleContentsSVC/<br/>Model implementation"]
        DiffusionModel["Diffusion-based SVC<br/>DDPM/DDIM/PNDM samplers<br/>1000-step denoising"]
        ContentFeatures["Multiple Content Features<br/>Whisper, ContentVec, etc."]
    end
    
    subgraph VisualizationPipeline["SingVisio Visualization"]
        StepCapture["Capture Intermediate Steps<br/>Save mel-spectrograms<br/>Export audio at each step"]
        MetricComputation["Compute Metrics<br/>Evaluate quality<br/>Track convergence"]
        WebInterface["Web Interface<br/>Interactive exploration"]
    end
    
    ModelCode --> DiffusionModel
    DiffusionModel --> ContentFeatures
    DiffusionModel -->|"During inference"| StepCapture
    StepCapture --> MetricComputation
    MetricComputation --> WebInterface
```

The model generates step-wise outputs during the diffusion process, which are then processed and served by the SingVisio web interface for interactive analysis.

### Future Model Support

Additional models under development for visualization:

- **FastSpeech2** (Transformer-based TTS): Will visualize attention mechanisms, duration prediction, and acoustic feature generation
- **VITS** (Flow-based TTS): Will show flow transformations, VAE latent space, and GAN discriminator behavior

Sources: [egs/visualization/SingVisio/README.md:18](), [egs/visualization/README.md:13-17]()

---

## Resources and Documentation

### Documentation Files

| Document | Location | Purpose |
|----------|----------|---------|
| Main SingVisio README | `egs/visualization/SingVisio/README.md` | Overview, tasks, views, citations |
| Webpage README | `visualization/SingVisio/webpage/README.md` | Installation, configuration, tech stack |
| Visualization Overview | `egs/visualization/README.md` | Supported models, quick start |
| Detailed System Introduction | `visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf` | Comprehensive user guide |

### External Links

- **Paper**: [arXiv](https://arxiv.org/abs/2402.12660) and [Computers & Graphics](https://www.sciencedirect.com/science/article/pii/S0097849324001936)
- **Live System**: [OpenXLab](https://openxlab.org.cn/apps/detail/Amphion/SingVisio)
- **Demo Video**: [Google Drive](https://drive.google.com/file/d/15097SGhQh-SwUNbdWDYNyWEP--YGLba5/view)
- **User Study**: [Questionnaire](https://www.wjx.cn/vm/wkIH372.aspx#)

### Citations

If using SingVisio in research, cite the following papers:

```bibtex
@article{singvisio,
    author={Xue, Liumeng and Wang, Chaoren and Wang, Mingxuan and 
            Zhang, Xueyao and Han, Jun and Wu, Zhizheng},
    title={SingVisio: Visual Analytics of the Diffusion Model 
           for Singing Voice Conversion},
    journal={Computers & Graphics},
    year={2024}
}
```

Sources: [egs/visualization/SingVisio/README.md:62](), [egs/visualization/SingVisio/README.md:70-90]()

---

# Page: SingVisio

# SingVisio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/visualization/README.md](egs/visualization/README.md)
- [egs/visualization/SingVisio/README.md](egs/visualization/SingVisio/README.md)
- [imgs/visualization/SingVisio_system.jpg](imgs/visualization/SingVisio_system.jpg)
- [preprocessors/Emilia/main_multi.py](preprocessors/Emilia/main_multi.py)
- [visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf](visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf)
- [visualization/SingVisio/webpage/README.md](visualization/SingVisio/webpage/README.md)

</details>



**SingVisio** is a visual analytics system designed for analyzing and understanding diffusion-based singing voice conversion (SVC) models. It provides an interactive web-based interface for exploring the step-wise diffusion generation process, comparing conversion results under different conditions, and examining objective quality metrics across diffusion steps.

This system specifically targets the **MultipleContentsSVC** model, a diffusion-based SVC model documented in [section 5.2](#5.2). For general information about singing voice conversion models, see [Singing Voice Conversion (SVC)](#5).

Sources: [egs/visualization/SingVisio/README.md:1-19]()

## System Architecture

SingVisio consists of two primary components operating in a client-server architecture:

```mermaid
graph TB
    subgraph Frontend["Frontend Component"]
        HTML["index.html<br/>Entry point"]
        ConfigLoader["init.js<br/>Configuration loader<br/>Variable initialization"]
        Functions["function.js<br/>Visualization functions<br/>D3.js rendering"]
        Events["event.js<br/>Event handlers<br/>Mouse/keyboard bindings"]
        Config["config/default.json<br/>Data path configuration"]
    end
    
    subgraph BackendModel["Backend Model Component"]
        MultiContent["MultipleContentsSVC<br/>Diffusion-based SVC<br/>egs/svc/MultipleContentsSVC/"]
        ProcessedData["Processed Data<br/>WAV files<br/>Mel spectrograms<br/>Projection embeddings<br/>Metric curves"]
    end
    
    subgraph TechStack["Technology Stack"]
        D3["D3.js<br/>Data visualization"]
        Tailwind["Tailwind CSS<br/>UI styling"]
        Flowbite["Flowbite<br/>UI components"]
        Driver["Driver.js<br/>User guidance"]
    end
    
    HTML -->|"Loads"| Config
    HTML -->|"Includes"| ConfigLoader
    HTML -->|"Includes"| Functions
    HTML -->|"Includes"| Events
    
    ConfigLoader -->|"Parses"| Config
    Config -->|"Points to"| ProcessedData
    Functions -->|"Renders"| ProcessedData
    
    MultiContent -->|"Generates"| ProcessedData
    
    D3 -->|"Used by"| Functions
    Tailwind -->|"Styles"| HTML
    Flowbite -->|"Components in"| HTML
    Driver -->|"Guides users in"| HTML
    
    style Frontend fill:#f9f9f9
    style BackendModel fill:#f0f0f0
    style TechStack fill:#e8e8e8
```

**Architecture: SingVisio Client-Server Components**

### Frontend Web Interface

The frontend is a static web application built with modern JavaScript libraries. The main components are:

| File | Purpose | Key Functionality |
|------|---------|------------------|
| `index.html` | Entry point | Defines layout structure, loads resources, sets `baseLink` for data source |
| `resources/init.js` | Initialization | Loads configuration from JSON, initializes global variables |
| `resources/function.js` | Core logic | Implements D3.js visualization functions, data processing |
| `resources/event.js` | Interaction | Binds mouse/keyboard events to visualization functions |
| `config/default.json` | Configuration | Defines data paths, mode settings, metric configurations |

Sources: [visualization/SingVisio/webpage/README.md:13-21](), [visualization/SingVisio/webpage/README.md:6-11]()

### Backend Generation Model

The backend uses the **MultipleContentsSVC** diffusion model, which is a diffusion-based model for singing voice conversion. This model generates the audio samples and intermediate diffusion steps that SingVisio visualizes.

Sources: [egs/visualization/SingVisio/README.md:18-19](), [egs/visualization/README.md:13-14]()

## Supported Visualization Tasks

SingVisio supports five distinct analytical tasks categorized into two groups:

### Evolution and Quality Analysis Tasks

**T1: Step-wise Diffusion Generation Comparison**
- Investigates the evolution and quality of converted SVC results at each step in the diffusion generation process
- Visualizes intermediate denoising outputs from noisy input to final clean output
- Enables comparison of audio quality progression across diffusion timesteps

**T2: Step-wise Metric Comparison**
- Examines quantitative changes in objective metrics throughout diffusion steps
- Displays metric curves showing how quality improves during denoising
- Supports interactive exploration of metric trends

### Factor Influence Analysis Tasks

**T3: Pair-wise SVC Comparison with Different Target Singers**
- Explores how different target singer timbres affect conversion results
- Keeps source singer and song constant while varying target
- Reveals timbre-specific conversion characteristics

**T4: Pair-wise SVC Comparison with Different Source Singers**
- Analyzes how source singer characteristics influence conversion quality
- Keeps target singer and song constant while varying source
- Identifies source-dependent conversion challenges

**T5: Pair-wise SVC Comparison with Different Songs**
- Investigates how melodic and lyrical content affects conversion
- Keeps source and target singers constant while varying song
- Reveals content-dependent conversion patterns

Sources: [egs/visualization/SingVisio/README.md:39-50]()

## View Components

```mermaid
graph TB
    subgraph UserInterface["SingVisio User Interface"]
        ControlPanel["View A: Control Panel<br/>Mode selection<br/>Source/Target/Song selection<br/>Display configuration"]
        StepView["View B: Step View<br/>Overview of diffusion process<br/>Step-wise audio playback<br/>Waveform/mel spectrogram display"]
        ComparisonView["View C: Comparison View<br/>Side-by-side comparison<br/>Different conditions<br/>Audio player pairs"]
        ProjectionView["View D: Projection View<br/>Trajectory visualization<br/>Diffusion steps in latent space<br/>With/without conditions"]
        MetricView["View E: Metric View<br/>Objective metric display<br/>Interactive trend charts<br/>Cross-step analysis"]
    end
    
    ControlPanel -->|"Configures"| StepView
    ControlPanel -->|"Configures"| ComparisonView
    ControlPanel -->|"Configures"| ProjectionView
    ControlPanel -->|"Configures"| MetricView
    
    StepView -.->|"Detailed view of<br/>selected step"| ComparisonView
    ComparisonView -.->|"Quantified by"| MetricView
    StepView -.->|"Trajectory shown in"| ProjectionView
    
    style ControlPanel fill:#f9f9f9
    style StepView fill:#f0f0f0
    style ComparisonView fill:#f9f9f9
    style ProjectionView fill:#f0f0f0
    style MetricView fill:#f9f9f9
```

**View Components: Interaction Flow in SingVisio Interface**

### View A: Control Panel

The control panel provides user controls for configuring the visualization:

- **Mode Selection**: Switches between different analysis modes defined in configuration
- **Data Selection**: Dropdowns for selecting source singer, target singer, and song
- **Display Mode**: Options for basic vs. advanced user interfaces
- **Multi-selection**: Checkboxes for comparing multiple samples when enabled in config

Sources: [egs/visualization/SingVisio/README.md:54-55](), [visualization/SingVisio/webpage/README.md:38-39]()

### View B: Step View

Displays an overview of the complete diffusion generation process:

- Shows intermediate audio samples at various diffusion steps
- Renders waveforms and mel spectrograms for each step
- Provides audio playback controls for listening to step-wise results
- Visualizes the denoising trajectory from noise to clean output

Sources: [egs/visualization/SingVisio/README.md:55-56]()

### View C: Comparison View

Facilitates detailed pair-wise comparison of conversion results:

- Side-by-side audio players for different conditions (source/target/song)
- Synchronized playback for easier comparison
- Visual display of waveforms and spectrograms for both samples
- Supports tasks T3, T4, and T5 for factor influence analysis

Sources: [egs/visualization/SingVisio/README.md:56-57]()

### View D: Projection View

Visualizes the diffusion process in a reduced-dimensional space:

- Projects diffusion step representations using dimensionality reduction
- Shows trajectory of denoising process from noise to clean audio
- Displays separate trajectories with and without conditioning signals
- Helps understand the path taken through latent space during generation

Sources: [egs/visualization/SingVisio/README.md:57-58]()

### View E: Metric View

Presents objective quality metrics evaluated on the diffusion model:

- Displays metric values across all diffusion steps
- Interactive line charts showing metric trends
- Clicking on metrics highlights corresponding "best" steps
- Configurable metric types via `evaluation_data` in configuration

Sources: [egs/visualization/SingVisio/README.md:58-59]()

## Configuration System

```mermaid
graph LR
    subgraph ConfigFile["config/default.json"]
        PathData["pathData<br/>mode definitions<br/>data paths<br/>reference maps"]
        Mappings["mapToName/Song/Space<br/>ID-to-label mappings<br/>Display formatting"]
        MetricConfig["evaluation_data<br/>Metric definitions<br/>Best step indicators"]
        VisualConfig["colorList<br/>histogramData<br/>Visual styling"]
    end
    
    subgraph RuntimeData["Runtime Data Structure"]
        Mode["mode_name<br/>users: basic/advanced<br/>multi: song/source/target<br/>curve: true/false"]
        Dataset["dataset entry<br/>basePath<br/>pathMap structure"]
        Reference["referenceMap<br/>sourcesinger_id → paths"]
        Metrics["evaluation_data entry<br/>target/source/song<br/>best metrics"]
    end
    
    PathData -->|"Defines"| Mode
    PathData -->|"Contains"| Dataset
    PathData -->|"Contains"| Reference
    MetricConfig -->|"Defines"| Metrics
    
    Mode -->|"Loaded by"| InitJS["init.js"]
    Dataset -->|"Loaded by"| InitJS
    Reference -->|"Loaded by"| InitJS
    Metrics -->|"Loaded by"| InitJS
    
    InitJS -->|"Initializes"| Variables["Global Variables"]
    Variables -->|"Used by"| FunctionJS["function.js<br/>Rendering"]
    Variables -->|"Used by"| EventJS["event.js<br/>Event handling"]
    
    style ConfigFile fill:#f9f9f9
    style RuntimeData fill:#f0f0f0
```

**Configuration Flow: From JSON to Runtime Variables**

The configuration system in SingVisio is based on a JSON file at `config/default.json` that defines all data paths, mode settings, and visualization parameters.

### Configuration Schema

The main configuration sections are:

| Section | Purpose | Key Fields |
|---------|---------|------------|
| `pathData` | Defines data sources and modes | `users`, `multi`, `curve`, `referenceMap`, `data` |
| `mapToName` | Maps IDs to display names | Singer ID → Human-readable name |
| `mapToSong` | Maps song IDs to titles | Song ID → Song title |
| `mapToSpace` | Maps projection space labels | Space ID → Display label |
| `picTypes` | Defines visualization types | Array of picture type strings |
| `evaluation_data` | Metric configuration | `target`, `sourcesinger`, `song`, `best` |
| `colorList` | Color palette | Array of hex color codes |
| `histogramData` | Top-level metric summary | `type`, `name`, `value` |

### PathData Structure

The `pathData` object defines multiple analysis modes. Each mode contains:

```
pathData: {
  "<mode_name>": {
    "users": ["basic", "advanced"],
    "multi": ["<id>"] or false,
    "curve": true/false,
    "referenceMap": {
      "<sourcesinger_id>": ["<path_to_wav>", ...]
    },
    "data": [
      {
        "dataset": "<dataset_name>",
        "basePath": "<path_to_processed_data>",
        "pathMap": {
          "<sourcesinger_id>": {
            "songs": ["<song_id>", ...],
            "targets": ["<target_id>", ...]
          }
        }
      }
    ]
  }
}
```

Sources: [visualization/SingVisio/webpage/README.md:29-96]()

### Base Link Configuration

The data source location is configured in `index.html` via the `baseLink` variable:

```javascript
const baseLink = ''; // Empty for local data, or URL for remote server
```

- **Empty string**: Loads data from local `data` folder
- **URL string**: Loads data from remote host server (for large datasets ~60-70GB)

Sources: [visualization/SingVisio/webpage/README.md:98-108]()

## Installation and Deployment

### Prerequisites

The system requires:
- Python 3.10 or higher
- Required Python packages: `numpy`, `scikit-learn`, `flask`, `flask_cors`, `gunicorn`

### Installation Steps

1. **Install Python dependencies**:
```bash
pip install numpy scikit-learn flask flask_cors gunicorn
```

2. **Start the HTTP server**:
```bash
cd webpage
gunicorn -w 8 -b 0.0.0.0:8080 server:app
```

3. **Access the interface**:
Navigate to `http://localhost:8080/` in a web browser

Sources: [visualization/SingVisio/webpage/README.md:110-124]()

### Docker Deployment

For containerized deployment, a `Dockerfile` is provided at [visualization/SingVisio/webpage/Dockerfile]():

```bash
cd visualization/SingVisio/webpage
docker build -t singvisio .
docker run -p 8080:8080 singvisio
```

Sources: [visualization/SingVisio/webpage/README.md:21-22]()

## Data Preparation Workflow

```mermaid
graph TD
    subgraph ModelTraining["MultipleContentsSVC Training"]
        Train["Train diffusion model<br/>egs/svc/MultipleContentsSVC/"]
        GenerateSteps["Generate intermediate<br/>diffusion steps<br/>0 to T timesteps"]
    end
    
    subgraph DataGeneration["Visualization Data Generation"]
        Audio["WAV files<br/>Step-wise outputs<br/>Source/target pairs"]
        Mel["Mel spectrograms<br/>PNG/NPY format<br/>Visual representation"]
        Projection["Projection embeddings<br/>Dimensionality reduction<br/>Trajectory data"]
        Metrics["Metric curves<br/>Per-step evaluation<br/>JSON format"]
    end
    
    subgraph DataOrganization["Data Directory Structure"]
        BasePath["basePath/<br/>configured in default.json"]
        SourceDir["sourcesinger_id/<br/>song_id/<br/>target_id/"]
        Files["step_N.wav<br/>step_N.png<br/>metrics.json<br/>projection.npy"]
    end
    
    Train --> GenerateSteps
    GenerateSteps --> Audio
    GenerateSteps --> Mel
    GenerateSteps --> Projection
    GenerateSteps --> Metrics
    
    Audio --> SourceDir
    Mel --> SourceDir
    Projection --> SourceDir
    Metrics --> SourceDir
    
    BasePath -->|"Contains"| SourceDir
    SourceDir -->|"Contains"| Files
    
    style ModelTraining fill:#f9f9f9
    style DataGeneration fill:#f0f0f0
    style DataOrganization fill:#e8e8e8
```

**Data Generation: From Model Training to Visualization**

To prepare data for SingVisio visualization:

1. **Train the MultipleContentsSVC model** following the recipe at [egs/svc/MultipleContentsSVC/]()

2. **Generate intermediate diffusion steps** during inference:
   - Save audio outputs at multiple diffusion timesteps (e.g., steps 0, 10, 20, ..., 1000)
   - Extract mel spectrograms for visual display
   - Compute projection embeddings using dimensionality reduction (e.g., UMAP, t-SNE)
   - Calculate objective metrics at each step

3. **Organize data** according to the directory structure expected by `config/default.json`:
   ```
   basePath/
   ├── sourcesinger_id/
   │   ├── song_id/
   │   │   ├── target_id/
   │   │   │   ├── step_0.wav
   │   │   │   ├── step_10.wav
   │   │   │   ├── ...
   │   │   │   ├── step_0.png  (mel spectrogram)
   │   │   │   ├── ...
   │   │   │   ├── metrics.json
   │   │   │   └── projection.npy
   ```

4. **Update configuration**: Modify `config/default.json` to point to the generated data paths

Sources: [egs/visualization/SingVisio/README.md:22-29](), [visualization/SingVisio/webpage/README.md:25-60]()

## Usage Workflow

### Basic Usage Flow

1. **Select Analysis Mode**: Choose from configured modes in the control panel (View A)
2. **Configure Data**: Select source singer, target singer, and song from dropdown menus
3. **Explore Step View** (View B): Navigate through diffusion steps to see intermediate results
4. **Compare Results** (View C): Use comparison view to analyze different conditions side-by-side
5. **Examine Trajectory** (View D): Observe the diffusion path in projection view
6. **Analyze Metrics** (View E): Review objective quality metrics and trends

### Supported Analysis Workflows

| Task | View Combination | Workflow |
|------|-----------------|----------|
| T1: Step-wise generation | Views B + E | Select sample → Browse steps in View B → Check metrics in View E |
| T2: Metric trends | View E | Select sample → Examine metric curves → Identify best steps |
| T3: Target comparison | Views A + C + E | Enable multi-target in View A → Compare in View C → Validate in View E |
| T4: Source comparison | Views A + C + E | Enable multi-source in View A → Compare in View C → Validate in View E |
| T5: Song comparison | Views A + C + E | Enable multi-song in View A → Compare in View C → Validate in View E |

Sources: [egs/visualization/SingVisio/README.md:39-59]()

## System Development Guidelines

For developers extending SingVisio or creating similar visualization systems, the recommended workflow consists of seven steps:

1. **Identify Model**: Select the generative model to visualize
2. **Task Analysis**: Determine visualization requirements through expert consultation
3. **Data Generation**: Produce necessary data and features from the model
4. **Interface Design**: Design user interface to display model structure and data
5. **Iterative Refinement**: Improve interface design based on feedback
6. **User Study Preparation**: Design questionnaires for system evaluation
7. **Evaluation**: Conduct user studies, case studies, and expert studies

This methodology can be applied to visualize other audio generation models beyond MultipleContentsSVC, such as FastSpeech2 or VITS (currently under development).

Sources: [egs/visualization/SingVisio/README.md:20-37](), [egs/visualization/README.md:15-18]()

## Additional Resources

- **System Introduction**: Detailed introduction available at [visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf]()
- **Online Demo**: Experience SingVisio at https://openxlab.org.cn/apps/detail/Amphion/SingVisio
- **Paper**: [arXiv:2402.12660](https://arxiv.org/abs/2402.12660) and [Computers & Graphics](https://www.sciencedirect.com/science/article/pii/S0097849324001936)
- **Demo Video**: Available at Google Drive (see [egs/visualization/SingVisio/README.md:5]())
- **User Study**: Participate in evaluation at https://www.wjx.cn/vm/wkIH372.aspx

Sources: [egs/visualization/SingVisio/README.md:3-13](), [egs/visualization/SingVisio/README.md:60-68]()