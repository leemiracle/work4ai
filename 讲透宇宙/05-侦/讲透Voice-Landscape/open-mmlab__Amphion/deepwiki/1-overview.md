<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 1 Overview · fetched 2026-12-09 -->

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

