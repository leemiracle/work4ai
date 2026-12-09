# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Music Source Separation Training repository, explaining its purpose, capabilities, and architecture. It covers the system's core functionality, supported model types, and main components. For detailed information about specific subsystems, see:

- Installation instructions: [Installation and Setup](#2)
- Training procedures: [Core Training System](#4)
- Model architectures: [Model Architectures](#8)
- Dataset handling: [Dataset System](#7)
- Running inference: [Inference System](#6)

**Sources:** [README.md:1-127]()

## What This Repository Does

The Music Source Separation Training repository is a unified training framework for models that perform audio source separation. Source separation is the task of extracting individual instruments or stems (vocals, drums, bass, other) from a mixed audio recording. This codebase enables researchers and practitioners to:

1. **Train** music source separation models from scratch or fine-tune existing models
2. **Validate** model performance using standard audio separation metrics
3. **Inference** on new audio files to extract individual stems
4. **Ensemble** multiple models to improve separation quality

The repository was originally based on [KUIELab's code](https://github.com/kuielab/sdx23/tree/mdx_AB/my_submission/src) for the SDX23 challenge and has been extended to support 16+ model architectures with a focus on ease of experimentation.

**Sources:** [README.md:1-4]()

## Key Features

| Feature Category | Capabilities |
|-----------------|-------------|
| **Model Support** | 16+ architectures including BS-Roformer, Mel-Band Roformer, HTDemucs4, BSMamba2, Conformer, SCNet, BandIt, Apollo, MDX23C, and segmentation-based models |
| **Training Modes** | Single GPU ([train.py]()), Multi-GPU DDP ([train_ddp.py]()), Multi-GPU Accelerate ([train_accelerate.py]()) |
| **Dataset Types** | 7 different dataset organization formats to handle various data layouts |
| **Augmentation** | Loudness variations, mixup, channel operations, instrument-specific augmentations via `audiomentations` and `pedalboard` |
| **Advanced Training** | LoRA fine-tuning, EMA weight averaging, gradient accumulation, mixed precision (AMP), gradient clipping |
| **Loss Functions** | Multi-resolution spectral losses, L1 time-domain loss, composable multi-loss system |
| **Inference Features** | Chunk-based processing, test-time augmentation (TTA), model ensembling, multi-GPU validation |
| **Experiment Tracking** | Weights & Biases integration with online/offline/disabled modes |
| **User Interfaces** | Command-line scripts and wxPython-based GUI ([gui-wx.py]()) |
| **Pretrained Models** | 50+ available models with SDR ranging from 8.78 to 10.98 dB for vocal separation |

**Sources:** [README.md:5-98](), Diagram 1 from high-level architecture

## System Architecture Overview

The following diagram shows the major components and their relationships:

**System Component Hierarchy**

```mermaid
graph TB
    User["User"]
    
    subgraph interfaces["User Interface Layer"]
        CLI["train.py / inference.py / valid.py"]
        GUI["gui-wx.py"]
    end
    
    subgraph config["Configuration System"]
        YAML["YAML Configs<br/>configs/*.yaml"]
        Settings["utils/settings.py<br/>parse_args_*"]
    end
    
    subgraph training["Training Pipeline"]
        TrainSingle["train.py<br/>Single GPU"]
        TrainDDP["train_ddp.py<br/>Multi-GPU DDP"]
        TrainAccel["train_accelerate.py<br/>Accelerate"]
        Valid["valid.py<br/>Validation"]
    end
    
    subgraph data["Data Pipeline"]
        Dataset["utils/dataset.py<br/>MSSDataset"]
        AudioUtils["utils/audio_utils.py"]
        Augment["Augmentations<br/>audiomentations + pedalboard"]
    end
    
    subgraph models["Model System"]
        Factory["get_model_from_config"]
        ModelImpls["models/*<br/>16+ architectures"]
    end
    
    subgraph infrastructure["Training Infrastructure"]
        ModelUtils["utils/model_utils.py<br/>load/save/demix"]
        Losses["utils/losses.py<br/>choice_loss"]
        Metrics["utils/metrics.py"]
        LoRA["LoRA Support"]
    end
    
    subgraph inference["Inference System"]
        InferScript["inference.py<br/>demix function"]
        TTA["Test-Time Augmentation"]
        Ensemble["ensemble.py"]
    end
    
    User --> CLI
    User --> GUI
    
    CLI --> TrainSingle
    CLI --> TrainDDP
    CLI --> InferScript
    CLI --> Valid
    
    YAML --> Settings
    Settings --> TrainSingle
    Settings --> TrainDDP
    Settings --> TrainAccel
    Settings --> InferScript
    
    TrainSingle --> Dataset
    TrainDDP --> Dataset
    Dataset --> AudioUtils
    Dataset --> Augment
    
    Settings --> Factory
    Factory --> ModelImpls
    
    TrainSingle --> ModelUtils
    TrainDDP --> ModelUtils
    InferScript --> ModelUtils
    
    ModelUtils --> Losses
    ModelUtils --> Metrics
    ModelUtils --> LoRA
    
    TrainSingle --> Valid
    InferScript --> TTA
    InferScript --> Ensemble
```

**Sources:** [README.md:82-93](), Diagram 1 from high-level architecture

## Supported Model Architectures

The system supports 16+ model architectures through a unified factory pattern implemented in `get_model_from_config`. Models are selected via the `model_type` parameter in YAML configuration files.

**Model Type Mapping**

```mermaid
graph LR
    Config["YAML Config<br/>model_type parameter"]
    Factory["get_model_from_config"]
    
    subgraph transformer["Transformer-Based"]
        BSRoformer["bs_roformer<br/>Band-Split RoFormer"]
        MelRoformer["mel_band_roformer<br/>Mel-Band RoFormer"]
        BSConformer["bs_conformer<br/>Band-Split Conformer"]
        Conformer["conformer<br/>Conformer"]
    end
    
    subgraph hybrid["Hybrid Models"]
        HTDemucs["htdemucs<br/>HTDemucs4"]
        Apollo["apollo<br/>Apollo"]
    end
    
    subgraph statespace["State-Space Models"]
        Mamba["bs_mamba2<br/>BSMamba2"]
    end
    
    subgraph vision["Vision-Inspired"]
        MDX["mdx23c<br/>TFC TDF v3"]
        SegmModels["segm_models<br/>Segmentation Models"]
        TorchSeg["torchseg<br/>TorchSeg"]
        Swin["swin_upernet<br/>Swin Upernet"]
    end
    
    subgraph specialized["Specialized"]
        SCNet["scnet<br/>SCNet"]
        SCNetTran["scnet_tran<br/>SCNet Tran"]
        SCNetMasked["scnet_masked<br/>SCNet Masked"]
        BandIt["bandit<br/>BandIt Plus"]
        BandItV2["bandit_v2<br/>BandIt v2"]
    end
    
    Config --> Factory
    Factory --> BSRoformer
    Factory --> MelRoformer
    Factory --> BSConformer
    Factory --> Conformer
    Factory --> HTDemucs
    Factory --> Apollo
    Factory --> Mamba
    Factory --> MDX
    Factory --> SegmModels
    Factory --> TorchSeg
    Factory --> Swin
    Factory --> SCNet
    Factory --> SCNetTran
    Factory --> SCNetMasked
    Factory --> BandIt
    Factory --> BandItV2
```

| Model Type | Key | Architecture Family | Paper Reference |
|-----------|-----|-------------------|----------------|
| BS-Roformer | `bs_roformer` | Transformer | Band-split + Rotary Attention |
| Mel-Band Roformer | `mel_band_roformer` | Transformer | Mel-scale bands + Roformer |
| BS-Conformer | `bs_conformer` | Transformer | Band-split + Conformer blocks |
| Conformer | `conformer` | Transformer | Conformer architecture |
| HTDemucs4 | `htdemucs` | Hybrid | Time-frequency hybrid + CrossTransformer |
| BSMamba2 | `bs_mamba2` | State-Space | Band-split + Mamba2 blocks |
| Apollo | `apollo` | Hybrid | Latest hybrid architecture |
| MDX23C | `mdx23c` | Vision-inspired | TFC TDF v3 (KUIELab) |
| SCNet | `scnet` | Specialized | Sub-band coordinate network |
| BandIt Plus | `bandit` | Specialized | Multi-band processing |
| BandIt v2 | `bandit_v2` | Specialized | Enhanced BandIt |
| Segmentation Models | `segm_models` | Vision-inspired | Multiple encoder options |
| TorchSeg | `torchseg` | Vision-inspired | 800+ timm encoders |
| Swin Upernet | `swin_upernet` | Vision-inspired | Swin Transformer |
| SCNet Tran | `scnet_tran` | Specialized | SCNet variant |
| SCNet Masked | `scnet_masked` | Specialized | SCNet variant |

**Sources:** [README.md:5-30](), Diagram 3 from high-level architecture

## Core System Components

**Training Execution Flow**

```mermaid
flowchart TD
    Start["User initiates training"]
    
    SelectMode{"Training mode?"}
    Start --> SelectMode
    
    SingleGPU["train.py<br/>Single GPU training"]
    MultiDDP["train_ddp.py<br/>torch.multiprocessing.spawn"]
    MultiAccel["train_accelerate.py<br/>Hugging Face Accelerate"]
    
    SelectMode -->|"--device_ids 0"| SingleGPU
    SelectMode -->|"Multiple GPUs"| MultiDDP
    SelectMode -->|"Accelerate backend"| MultiAccel
    
    LoadConfig["utils/settings.py<br/>parse_args_train"]
    SingleGPU --> LoadConfig
    MultiDDP --> LoadConfig
    MultiAccel --> LoadConfig
    
    GetModel["get_model_from_config<br/>Load model architecture"]
    LoadConfig --> GetModel
    
    LoadCheckpoint{"--start_check_point?"}
    GetModel --> LoadCheckpoint
    
    LoadWeights["load_start_checkpoint<br/>Tolerant weight loading"]
    InitWeights["Random initialization"]
    LoadCheckpoint -->|"Yes"| LoadWeights
    LoadCheckpoint -->|"No"| InitWeights
    
    PrepareData["prepare_data<br/>MSSDataset + DataLoader"]
    LoadWeights --> PrepareData
    InitWeights --> PrepareData
    
    TrainLoop["Training loop<br/>Batch iteration + forward + backward"]
    PrepareData --> TrainLoop
    
    ValidRun["valid.py<br/>Compute SDR metrics"]
    TrainLoop --> ValidRun
    
    SaveCheckpoint["save_weights / save_last_weights<br/>Best and last checkpoints"]
    ValidRun --> SaveCheckpoint
    
    MoreEpochs{"More epochs?"}
    SaveCheckpoint --> MoreEpochs
    MoreEpochs -->|"Yes"| TrainLoop
    MoreEpochs -->|"No"| End["Training complete"]
```

The system is organized into several functional layers:

### 1. Configuration Layer
- **YAML Configuration Files** ([configs/*.yaml]()): Define model architecture, training parameters, augmentation settings, and inference options
- **Settings Parser** ([utils/settings.py]()): Functions `parse_args_train`, `parse_args_valid`, `parse_args_inference` parse command-line arguments and merge with YAML configs

### 2. Data Pipeline Layer
- **MSSDataset** ([utils/dataset.py]()): Dispatches to 7 dataset types based on organization format
- **Audio Utilities** ([utils/audio_utils.py]()): Functions like `read_audio_transposed`, `normalize_audio`, `denormalize_audio` for audio I/O and processing
- **Augmentation Pipeline**: Integrates `audiomentations` and `pedalboard` libraries for data augmentation

### 3. Model Layer
- **Model Factory** (`get_model_from_config`): Dynamically instantiates models based on `model_type` parameter
- **Model Implementations** ([models/*]()): Each architecture in separate module (e.g., [models/bs_roformer.py](), [models/htdemucs.py]())

### 4. Training Infrastructure Layer
- **Model Utilities** ([utils/model_utils.py]()): Functions `load_start_checkpoint`, `save_weights`, `demix` for checkpoint management and inference
- **Loss Functions** ([utils/losses.py]()): Function `choice_loss` creates multi-loss compositions
- **Metrics** ([utils/metrics.py]()): Function `get_metrics` provides SDR, SI-SDR, and spectral metrics

### 5. Execution Layer
- **Training Scripts**: [train.py](), [train_ddp.py](), [train_accelerate.py]()
- **Validation Script**: [valid.py]() with function `valid_multi_gpu` for distributed evaluation
- **Inference Script**: [inference.py]() with core `demix` function for stem extraction

**Sources:** [README.md:82-93](), [utils/settings.py:20-180](), Diagrams 1 and 2 from high-level architecture

## Usage Modes

The system supports three primary usage modes:

**Training Mode Comparison**

| Mode | Entry Point | Use Case | Key Features |
|------|-------------|----------|--------------|
| Single GPU | [train.py]() | Development, small models | Simple setup, local debugging |
| Multi-GPU DDP | [train_ddp.py]() | Production training | `torch.multiprocessing.spawn`, NCCL/Gloo backends, distributed data parallel |
| Multi-GPU Accelerate | [train_accelerate.py]() | Hugging Face workflows | Automatic mixed precision, simplified multi-GPU |
| Validation | [valid.py]() | Model evaluation | Computes SDR metrics, supports `valid_multi_gpu` for distributed validation |
| Inference | [inference.py]() | Production separation | Chunk-based processing, TTA, overlap-add reconstruction via `demix` function |
| GUI | [gui-wx.py]() | Non-technical users | wxPython interface, visual model management |

**Typical Training Command**

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model.ckpt \
    --results_path results/ \
    --data_path 'datasets/dataset1' 'datasets/dataset2' \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0
```

**Typical Inference Command**

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/
```

**Sources:** [README.md:32-74](), Diagram 2 from high-level architecture

## Configuration Structure

All system behavior is controlled through YAML configuration files. A typical configuration has five main sections:

**Configuration Section Overview**

```mermaid
graph TB
    ConfigFile["YAML Configuration File<br/>configs/*.yaml"]
    
    Audio["audio:<br/>chunk_size, sample_rate<br/>n_fft, hop_length<br/>num_channels, min_mean_abs"]
    Model["model:<br/>Architecture-specific params<br/>dim, depth, heads, num_stems<br/>flash_attn, dropout"]
    Training["training:<br/>batch_size, lr, optimizer<br/>num_epochs, patience<br/>instruments, use_amp"]
    Augment["augmentations:<br/>enable, loudness<br/>mixup, channel operations<br/>instrument-specific"]
    Inference["inference:<br/>batch_size, dim_t<br/>num_overlap, normalize"]
    
    ConfigFile --> Audio
    ConfigFile --> Model
    ConfigFile --> Training
    ConfigFile --> Augment
    ConfigFile --> Inference
```

**Example: Mel-Band Roformer Configuration Structure**

From [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]():

- **audio**: Defines STFT parameters (`n_fft: 2048`, `hop_length: 441`, `sample_rate: 44100`)
- **model**: Architecture-specific parameters (`dim: 384`, `depth: 6`, `num_bands: 60`, `flash_attn: True`)
- **training**: Optimization settings (`batch_size: 1`, `lr: 1.0e-05`, `optimizer: adam`, `use_amp: true`)
- **augmentations**: Data augmentation configuration (`loudness: true`, `mixup: true`, `channel_shuffle: 0.5`)
- **inference**: Inference-specific settings (`batch_size: 4`, `num_overlap: 2`, `dim_t: 256`)

**Example: SCNet Configuration Structure**

From [configs/config_vocals_scnet.yaml:1-80]():

- **audio**: Audio parameters (`chunk_size: 485100`, `sample_rate: 44100`, `min_mean_abs: 0.000`)
- **model**: SCNet-specific parameters (`dims: [4, 32, 64, 128]`, `nfft: 4096`, `band_SR`, `num_dplayer: 6`)
- **training**: Training configuration (`batch_size: 10`, `lr: 5.0e-04`, `instruments: [vocals, other]`, `ema_momentum: 0.999`)
- **augmentations**: Augmentation settings (`loudness_min: 0.5`, `mixup_probs: [0.2, 0.02]`)
- **inference**: Inference parameters (`batch_size: 8`, `dim_t: 256`, `num_overlap: 4`, `normalize: false`)

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97](), [configs/config_vocals_scnet.yaml:1-80](), Diagram 6 from high-level architecture

## Dependencies and Technology Stack

The system is built on PyTorch 2.0.1+ with the following key dependencies:

| Category | Libraries |
|----------|-----------|
| **Core Framework** | `torch>=2.0.1`, `torchaudio` |
| **Audio Processing** | `librosa`, `soundfile`, `pyaudio` |
| **Augmentation** | `audiomentations==0.24.0`, `pedalboard~=0.8.1`, `torch_audiomentations`, `spafe==0.3.2` |
| **Model Architectures** | `demucs==4.0.0`, `transformers~=4.35.0`, `timm==0.9.2`, `segmentation_models_pytorch==0.3.3`, `asteroid==0.7.0`, `torchseg` |
| **Training Infrastructure** | `accelerate`, `bitsandbytes`, `prodigyopt`, `loralib` |
| **Loss & Metrics** | `auraloss`, `torchmetrics==0.11.4`, `torch_log_wmse` |
| **Experiment Tracking** | `wandb`, `huggingface-hub>=0.23.0` |
| **Configuration** | `omegaconf==2.2.3`, `ml_collections` |
| **Utilities** | `einops==0.8.1`, `rotary_embedding_torch==0.3.5`, `beartype==0.14.1` |
| **User Interface** | `wxpython==4.2.2`, `matplotlib`, `keyboard` |
| **Optimization** | `sageattention==1.0.6`, `hyper_connections==0.1.11` |

**Sources:** [requirements.txt:1-40]()

## Project File Organization

The repository is organized as follows:

| Path | Purpose |
|------|---------|
| [configs/]() | YAML configuration files for each model type and training scenario |
| [models/]() | Model architecture implementations (one file per architecture) |
| [utils/]() | Utility modules for dataset, audio processing, model management, losses, metrics |
| [train.py]() | Single GPU training entry point |
| [train_ddp.py]() | Multi-GPU DDP training entry point |
| [train_accelerate.py]() | Accelerate-based training entry point |
| [inference.py]() | Inference/separation entry point with `demix` function |
| [valid.py]() | Validation entry point with `valid_multi_gpu` support |
| [ensemble.py]() | Model ensembling script |
| [gui-wx.py]() | wxPython-based graphical user interface |
| [docs/]() | Additional documentation (dataset types, augmentations, pretrained models, GUI guide) |

**Sources:** [README.md:82-93]()

## Target Audience

This repository is designed for:

1. **Machine Learning Researchers**: Experimenting with new architectures for music source separation
2. **Audio Engineers**: Training custom separation models for specific instruments or audio types
3. **MLOps Practitioners**: Deploying and managing music separation models in production
4. **Data Scientists**: Fine-tuning pretrained models on domain-specific datasets using LoRA or full fine-tuning

The system assumes familiarity with PyTorch, audio signal processing concepts (STFT, spectrograms), and deep learning training workflows. For users without technical backgrounds, the GUI interface ([gui-wx.py]()) provides a simplified entry point.

**Sources:** [README.md:1-4](), [README.md:109-111]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/gui.md](docs/gui.md)
- [gui/tutorial_screenshot.jpg](gui/tutorial_screenshot.jpg)
- [gui/wx_msst_screen.png](gui/wx_msst_screen.png)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides instructions for installing dependencies, configuring the environment, and verifying the installation of the Music Source Separation Training system. It covers system requirements, core dependencies, optional components, and initial environment setup.

For information about running your first training or inference job, see [Quick Start Guide](#3). For detailed configuration of model parameters and training settings, see [Configuration System](#11). For GUI-specific usage after installation, see [Graphical User Interface](#14.2).

---

## System Requirements

### Python Version

The system requires **Python 3.11** or compatible versions. The GUI documentation specifically references Python 3.11.6 as a tested version.

**Sources:** [docs/gui.md:11]()

### Hardware Requirements

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **GPU** | Not required | NVIDIA GPU with CUDA support | Training is possible on CPU but extremely slow |
| **GPU Memory** | N/A | 48GB (NVIDIA A6000) | Config batch sizes are tuned for A6000; adjust for smaller GPUs |
| **RAM** | 8GB | 16GB+ | Depends on dataset size and caching |
| **Storage** | 10GB | 50GB+ | For datasets, models, and checkpoints |

The system supports multiple execution modes optimized for different hardware configurations:

```mermaid
graph TB
    subgraph "Hardware Configurations"
        CPU["CPU Only<br/>train.py"]
        SingleGPU["Single GPU<br/>train.py"]
        MultiGPU["Multi-GPU<br/>train_ddp.py or train_accelerate.py"]
        MPS["Apple Silicon (MPS)<br/>train.py"]
    end
    
    subgraph "Device Selection"
        DeviceArg["--device_ids parameter"]
        AutoDetect["Automatic CUDA detection"]
    end
    
    CPU --> DeviceArg
    SingleGPU --> DeviceArg
    MultiGPU --> DeviceArg
    MPS --> AutoDetect
    
    DeviceArg --> |"--device_ids 0"| SingleGPU
    DeviceArg --> |"--device_ids 0 1 2 3"| MultiGPU
```

**Sources:** [README.md:79](), [README.md:90]()

### Operating System Support

The system is cross-platform with specific considerations:

- **Windows**: Requires Microsoft Visual C++ 2015-2022 Redistributable and C++ Build Tools for some dependencies
- **Linux**: Native support with standard development tools
- **macOS**: Supports Apple Silicon (MPS) for GPU acceleration

**Sources:** [docs/gui.md:12-14]()

---

## Dependency Installation Flow

```mermaid
graph TB
    Start["Start Installation"] --> CheckPython["Check Python 3.11+"]
    CheckPython --> InstallPyTorch["Install PyTorch with CUDA"]
    InstallPyTorch --> CloneRepo["Clone Repository"]
    CloneRepo --> InstallCore["pip install -r requirements.txt"]
    
    InstallCore --> OptionalChoice{"Optional<br/>Components?"}
    OptionalChoice -->|"GUI"| InstallGUI["Install wxpython"]
    OptionalChoice -->|"Skip"| Verify["Verify Installation"]
    InstallGUI --> Verify
    
    Verify --> Complete["Installation Complete"]
    
    InstallPyTorch -.-> CUDACheck{"CUDA<br/>Available?"}
    CUDACheck -->|"Yes"| CUDAVersion["torch>=2.0.1+cu118"]
    CUDACheck -->|"No"| CPUVersion["torch>=2.0.1+cpu"]
```

**Sources:** [README.md:1-127](), [docs/gui.md:9-19]()

---

## Core Installation Steps

### Step 1: Install Python

Install Python 3.11 or later. For Windows users, download from the official Python website:

```bash
# Verify Python installation
python --version
# Should output: Python 3.11.x or later
```

**Sources:** [docs/gui.md:11]()

### Step 2: Install PyTorch with CUDA Support

PyTorch must be installed **before** other dependencies. Visit [pytorch.org/get-started/locally/](https://pytorch.org/get-started/locally/) to get the installation command for your system.

Example for CUDA 11.8:
```bash
pip install torch>=2.0.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Example for CPU only:
```bash
pip install torch>=2.0.1 torchvision torchaudio
```

The system requires **PyTorch 2.0.1 or later** as the core framework.

**Sources:** [requirements.txt:1](), [docs/gui.md:14]()

### Step 3: Clone the Repository

```bash
git clone https://github.com/ZFTurbo/Music-Source-Separation-Training.git
cd Music-Source-Separation-Training
```

**Sources:** [README.md:1](), [docs/gui.md:15-17]()

### Step 4: Install Core Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages defined in [requirements.txt]().

**Sources:** [README.md:1-127](), [docs/gui.md:18]()

---

## Core Dependencies Overview

The system organizes dependencies into functional categories:

```mermaid
graph TB
    subgraph "Core Framework"
        PyTorch["torch>=2.0.1<br/>torchaudio"]
    end
    
    subgraph "Audio Processing"
        AudioLib["librosa<br/>soundfile<br/>scipy"]
    end
    
    subgraph "Data Augmentation"
        AugmentLib["audiomentations==0.24.0<br/>pedalboard~=0.8.1<br/>torch_audiomentations<br/>spafe==0.3.2"]
    end
    
    subgraph "Model Architectures"
        ModelLib["demucs==4.0.0<br/>transformers~=4.35.0<br/>asteroid==0.7.0<br/>segmentation_models_pytorch==0.3.3<br/>timm==0.9.2<br/>torchseg"]
    end
    
    subgraph "Training Infrastructure"
        TrainLib["accelerate<br/>bitsandbytes<br/>wandb<br/>omegaconf==0.2.3<br/>prodigyopt<br/>loralib<br/>hyper_connections==0.1.11<br/>sageattention==1.0.6"]
    end
    
    subgraph "Loss & Metrics"
        MetricLib["auraloss<br/>torchmetrics==0.11.4<br/>torch_log_wmse"]
    end
    
    subgraph "Configuration & Utilities"
        UtilLib["ml_collections<br/>pandas<br/>numpy<br/>tqdm<br/>beartype==0.14.1<br/>einops==0.8.1<br/>rotary_embedding_torch==0.3.5<br/>protobuf==3.20.3"]
    end
    
    subgraph "Optional: GUI"
        GUILib["wxpython==4.2.2<br/>pyaudio<br/>keyboard<br/>matplotlib"]
    end
    
    PyTorch --> AudioLib
    PyTorch --> TrainLib
    AudioLib --> AugmentLib
    ModelLib --> TrainLib
    TrainLib --> MetricLib
```

### Key Dependency Groups

**Audio Processing Libraries:**
- `librosa`: Audio I/O, resampling, spectrograms
- `soundfile`: High-quality audio file reading/writing
- `torchaudio`: PyTorch-native audio operations

**Augmentation Libraries:**
- `audiomentations==0.24.0`: Pitch shift, EQ, noise, time stretch
- `pedalboard~=0.8.1`: Reverb, chorus, phaser, distortion, bitcrush

**Model Architecture Libraries:**
- `demucs==4.0.0`: HTDemucs4 architecture
- `transformers~=4.35.0`: Transformer components
- `segmentation_models_pytorch==0.3.3`: Encoder options
- `timm==0.9.2`: 800+ encoder options for TorchSeg
- `torchseg`: Vision model backbones

**Training Infrastructure:**
- `accelerate`: Multi-GPU training with Hugging Face library
- `wandb`: Experiment tracking integration
- `omegaconf==0.2.3`: YAML configuration management
- `prodigyopt`: Prodigy optimizer
- `loralib`: LoRA fine-tuning support
- `bitsandbytes`: 8-bit quantized optimizers

**Loss and Metrics:**
- `auraloss`: Perceptual audio loss functions
- `torchmetrics==0.11.4`: SDR and other metrics
- `torch_log_wmse`: Log-weighted MSE loss

**Sources:** [requirements.txt:1-40]()

---

## Windows-Specific Requirements

On Windows, some dependencies require C++ build tools:

### Install Visual C++ Redistributable

Download and install: [Microsoft Visual C++ 2015-2022 Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe)

### Install C++ Build Tools

Download and install: [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)

During installation, select **"Desktop development with C++"**.

**Sources:** [docs/gui.md:12-14]()

---

## Optional: GUI Installation

The system includes an optional graphical user interface based on wxPython.

### Install GUI Dependencies

```bash
pip install wxpython==4.2.2 pyaudio keyboard matplotlib
```

These dependencies are included in [requirements.txt:34-37]() but may be skipped for headless/server installations.

### Launch GUI

```bash
python gui-wx.py
```

The GUI provides a user-friendly interface for model selection, inference, and parameter configuration. See [Graphical User Interface](#14.2) for detailed usage.

**Alternative:** A pre-built Windows executable is available that bundles all dependencies. Place it in the root folder and create a desktop shortcut for easy access.

**Sources:** [docs/gui.md:1-27](), [requirements.txt:34-37]()

---

## Environment Initialization

The system performs automatic environment setup during training or inference:

```mermaid
graph TB
    Start["Script Execution<br/>train.py / inference.py"] --> InitFunc["initialize_environment() or<br/>initialize_environment_ddp()"]
    
    InitFunc --> SetSeed["Set Random Seeds<br/>random, numpy, torch"]
    SetSeed --> ConfigCUDNN["Configure CUDNN<br/>deterministic=False<br/>benchmark=True"]
    ConfigCUDNN --> SetMPMethod["Set Multiprocessing<br/>start_method='spawn'"]
    
    SetMPMethod --> CheckDevice{"Device<br/>Selection"}
    CheckDevice -->|"CUDA"| CUDASetup["Setup CUDA devices<br/>from --device_ids"]
    CheckDevice -->|"CPU"| CPUSetup["Set device='cpu'"]
    CheckDevice -->|"MPS"| MPSSetup["Set device='mps'<br/>Apple Silicon"]
    
    CUDASetup --> Complete["Environment Ready"]
    CPUSetup --> Complete
    MPSSetup --> Complete
```

The initialization functions are automatically called by training and inference scripts. Manual environment configuration is not required.

**Key Functions:**
- `initialize_environment()`: Used by single-GPU training ([train.py]())
- `initialize_environment_ddp()`: Used by distributed training ([train_ddp.py]())

These functions handle:
1. **Reproducibility**: Setting seeds for `random`, `numpy`, and `torch.manual_seed`
2. **CUDNN Configuration**: `torch.backends.cudnn.deterministic = False` and `torch.backends.cudnn.benchmark = True` for performance
3. **Multiprocessing**: `torch.multiprocessing.set_start_method('spawn')` for cross-platform compatibility

**Sources:** [README.md:55](), Diagram 6 from high-level architecture

---

## Verification

### Verify Core Installation

Test that PyTorch and CUDA are properly installed:

```python
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'CUDA Version: {torch.version.cuda if torch.cuda.is_available() else \"N/A\"}')"
```

Expected output (with CUDA):
```
PyTorch: 2.0.1+cu118
CUDA Available: True
CUDA Version: 11.8
```

### Verify Audio Libraries

Test audio processing dependencies:

```python
python -c "import librosa; import soundfile; import torchaudio; print('Audio libraries OK')"
```

### Verify Model Libraries

Test model architecture imports:

```python
python -c "import demucs; import transformers; import segmentation_models_pytorch; print('Model libraries OK')"
```

### Test Import of Core Modules

```python
python -c "from utils.settings import parse_args_train; from utils.model_utils import get_model_from_config; print('Core modules OK')"
```

**Sources:** README.md, requirements.txt

---

## Configuration File Setup

After installation, the system requires YAML configuration files to define model architectures and training parameters. Configuration files are located in the `configs/` directory.

### Example: Checking a Configuration File

```bash
# View available configurations
ls configs/

# Example configurations:
# - config_musdb18_mel_band_roformer_vocals.yaml
# - config_vocals_scnet.yaml
# - config_musdb18_mel_band_roformer_all_stems.yaml
```

Each configuration file defines:
- **audio**: Chunk size, sample rate, STFT parameters
- **model**: Architecture-specific parameters (dimensions, depth, heads)
- **training**: Batch size, learning rate, optimizer, epochs
- **augmentations**: Data augmentation settings
- **inference**: Inference-specific parameters

Example structure from [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]():

```yaml
audio:
  chunk_size: 352800
  sample_rate: 44100
  # ... other audio parameters

model:
  dim: 384
  depth: 6
  num_stems: 4
  # ... other model parameters

training:
  batch_size: 1
  lr: 1.0e-05
  optimizer: adam
  # ... other training parameters

augmentations:
  enable: true
  loudness: true
  mixup: true
  # ... other augmentation settings
```

For detailed configuration documentation, see [Configuration System](#11) and [Configuration File Structure](#11.1).

**Sources:** [README.md:37](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97](), [configs/config_vocals_scnet.yaml:1-80]()

---

## Directory Structure After Installation

```
Music-Source-Separation-Training/
├── configs/                  # YAML configuration files
│   ├── config_*.yaml
├── models/                   # Model architecture implementations
│   ├── bs_roformer.py
│   ├── mel_band_roformer.py
│   ├── htdemucs.py
│   └── ...
├── utils/                    # Utility modules
│   ├── settings.py          # Argument parsing
│   ├── model_utils.py       # Model loading/saving
│   ├── dataset.py           # Dataset classes
│   ├── audio_utils.py       # Audio I/O
│   ├── losses.py            # Loss functions
│   └── metrics.py           # Evaluation metrics
├── train.py                 # Single-GPU training
├── train_ddp.py             # Multi-GPU DDP training
├── train_accelerate.py      # Accelerate-based training
├── inference.py             # Inference script
├── valid.py                 # Validation script
├── ensemble.py              # Model ensembling
├── gui-wx.py                # GUI application
├── requirements.txt         # Python dependencies
└── README.md                # Documentation
```

**Sources:** [README.md:82-94]()

---

## Memory Considerations

Batch sizes in configuration files are tuned for **NVIDIA A6000 (48GB)**. If you have a GPU with less memory:

### Adjust Batch Size

In your config YAML file, modify:
```yaml
training:
  batch_size: 1  # Reduce if out of memory
  gradient_accumulation_steps: 1  # Increase to maintain effective batch size
```

The effective batch size is: `batch_size × gradient_accumulation_steps × num_gpus`

### Enable Gradient Checkpointing

For some models (like Roformer), enable checkpointing to trade compute for memory:
```yaml
model:
  use_torch_checkpoint: true  # Reduces memory but slows training
```

### Mixed Precision Training

Ensure AMP is enabled (usually default):
```yaml
training:
  use_amp: true  # Uses float16 for reduced memory usage
```

**Sources:** [README.md:79](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:42]()

---

## Common Installation Issues

### Issue: PyTorch CUDA Mismatch

**Symptom:** `RuntimeError: CUDA error: no kernel image is available`

**Solution:** Reinstall PyTorch with correct CUDA version matching your system:
```bash
# Check CUDA version
nvidia-smi

# Install matching PyTorch version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Audiomentations Compatibility

**Symptom:** Import errors with audiomentations

**Solution:** Ensure exact version is installed:
```bash
pip install audiomentations==0.24.0
```

### Issue: wxPython Installation Fails

**Symptom:** Build errors when installing wxpython

**Solution:** Install system dependencies (Linux):
```bash
# Ubuntu/Debian
sudo apt-get install libgtk-3-dev

# Then retry
pip install wxpython==4.2.2
```

For Windows, ensure Visual C++ Build Tools are installed as described above.

### Issue: Out of Memory During Training

**Solution:** Reduce batch size and increase gradient accumulation steps in config file to maintain effective batch size.

**Sources:** [README.md:79](), [requirements.txt](), [docs/gui.md:12-14]()

---

## Next Steps

After successful installation:

1. **Prepare Your Dataset**: See [Dataset Types](#7.1) for supported organization formats
2. **Run First Training**: See [Quick Start Guide](#3) for minimal working examples
3. **Configure Training**: See [Configuration System](#11) for detailed parameter documentation
4. **Run Inference**: See [Inference System](#6) for audio separation usage

For distributed training on multiple GPUs, see [Distributed Training](#12).

**Sources:** [README.md:32-127]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [inference.py](inference.py)
- [train.py](train.py)
- [utils/metrics.py](utils/metrics.py)
- [valid.py](valid.py)

</details>



This page provides step-by-step instructions for running your first training, validation, and inference tasks using the Music Source Separation Training system. It covers minimal working examples with commonly-used configurations to help you get started quickly.

**Scope**: This guide focuses on basic usage patterns for the three main workflows. For detailed configuration options, see [Configuration System](#11). For advanced training features like LoRA or distributed training, see [Advanced Training Features](#13) and [Distributed Training](#12). For detailed model architecture information, see [Model Architectures](#8).

---

## Prerequisites Check

Before starting, verify your installation meets these requirements:

| Component | Requirement | Verification Command |
|-----------|-------------|---------------------|
| Python | 3.8+ | `python --version` |
| PyTorch | 2.0.1+ with CUDA | `python -c "import torch; print(torch.__version__)"` |
| CUDA | Compatible with PyTorch | `nvidia-smi` |
| Repository | Cloned locally | `ls train.py inference.py valid.py` |

**Minimum Dataset Structure**: At least one audio dataset organized according to one of the 7 supported types. See [Dataset Types](#7.1) for details.

---

## Quick Start: Training

### Minimal Training Command

The simplest training command requires four arguments:

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --data_path /path/to/training/dataset \
    --valid_path /path/to/validation/dataset
```

**Command-to-Code Mapping**

```mermaid
graph LR
    CMD["python train.py"]
    Args["Command Arguments<br/>--model_type<br/>--config_path<br/>--data_path<br/>--valid_path"]
    Main["train.py:479<br/>if __name__ == '__main__'"]
    TrainModel["train_model()<br/>train.py:272-476"]
    ParseArgs["parse_args_train()<br/>utils/settings.py"]
    InitEnv["initialize_environment()<br/>train.py:298"]
    GetModel["get_model_from_config()<br/>train.py:299"]
    PrepData["prepare_data()<br/>train.py:312<br/>utils/dataset.py"]
    EpochLoop["Epoch Loop<br/>train.py:430"]
    TrainEpoch["train_one_epoch()<br/>train.py:42-169"]
    Valid["valid()<br/>valid.py:472-519"]
    
    CMD --> Main
    Args --> Main
    Main --> TrainModel
    TrainModel --> ParseArgs
    ParseArgs --> InitEnv
    InitEnv --> GetModel
    GetModel --> PrepData
    PrepData --> EpochLoop
    EpochLoop --> TrainEpoch
    EpochLoop --> Valid
    TrainEpoch --> EpochLoop
```

Sources: [train.py:272-480](), [utils/settings.py]()

### Understanding Training Arguments

| Argument | Purpose | Example Value | Required |
|----------|---------|---------------|----------|
| `--model_type` | Architecture selection | `mel_band_roformer`, `htdemucs`, `bs_roformer` | Yes |
| `--config_path` | Model configuration file | `configs/config_mel_band_roformer_vocals.yaml` | Yes |
| `--data_path` | Training dataset location(s) | `datasets/train` or multiple paths | Yes |
| `--valid_path` | Validation dataset location | `datasets/valid` | Yes |
| `--results_path` | Checkpoint save directory | `results/` | No (default: `results/`) |
| `--device_ids` | GPU device IDs | `0` or `0 1 2 3` | No (default: `0`) |
| `--num_workers` | DataLoader worker processes | `4` | No (default: `0`) |
| `--start_check_point` | Resume from checkpoint | `results/model.ckpt` | No |

Sources: [train.py:44-53](), [utils/settings.py]()

### Extended Training Example

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/pretrained_model.ckpt \
    --results_path results/my_experiment/ \
    --data_path datasets/dataset1 datasets/dataset2 \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0 \
    --pin_memory
```

Sources: [README.md:44-53]()

### Training Execution Flow

```mermaid
flowchart TD
    Start["Training Start"]
    Parse["parse_args_train()<br/>Parse CLI arguments"]
    InitEnv["initialize_environment()<br/>Set random seed<br/>Create results directory"]
    LoadConfig["get_model_from_config()<br/>Load YAML config<br/>Instantiate model"]
    LoadCkpt{"start_check_point<br/>provided?"}
    LoadWeights["load_start_checkpoint()<br/>train.py:316<br/>Load weights tolerantly"]
    PrepData["prepare_data()<br/>Create MSSDataset<br/>Create DataLoader"]
    SetupOpt["get_optimizer()<br/>get_scheduler()<br/>Setup training components"]
    WandbInit["wandb_init()<br/>Initialize experiment tracking"]
    EpochLoop["for epoch in range(num_epochs)<br/>train.py:430"]
    TrainEpoch["train_one_epoch()<br/>Batch iteration<br/>Forward/backward passes"]
    ValidRun["valid() or valid_multi_gpu()<br/>Compute metrics on validation set"]
    CheckBest{"Best metric<br/>improved?"}
    SaveBest["save_weights()<br/>Save best checkpoint"]
    SaveLast["save_last_weights()<br/>Save last checkpoint"]
    MoreEpochs{"More epochs?"}
    End["Training Complete"]
    
    Start --> Parse
    Parse --> InitEnv
    InitEnv --> LoadConfig
    LoadConfig --> LoadCkpt
    LoadCkpt -->|Yes| LoadWeights
    LoadCkpt -->|No| PrepData
    LoadWeights --> PrepData
    PrepData --> SetupOpt
    SetupOpt --> WandbInit
    WandbInit --> EpochLoop
    EpochLoop --> TrainEpoch
    TrainEpoch --> ValidRun
    ValidRun --> CheckBest
    CheckBest -->|Yes| SaveBest
    CheckBest -->|No| SaveLast
    SaveBest --> MoreEpochs
    SaveLast --> MoreEpochs
    MoreEpochs -->|Yes| EpochLoop
    MoreEpochs -->|No| End
```

Sources: [train.py:272-476]()

### What Happens During Training

When you execute the training command, the following sequence occurs:

1. **Argument Parsing** [train.py:293](): `parse_args_train()` processes command-line arguments and validates them
2. **Environment Setup** [train.py:298](): `initialize_environment()` sets random seeds for reproducibility
3. **Model Loading** [train.py:299](): `get_model_from_config()` instantiates the model architecture based on `model_type` and config
4. **Checkpoint Loading** [train.py:314-316](): If `start_check_point` is provided, `load_start_checkpoint()` loads pretrained weights with tolerant matching
5. **Data Pipeline** [train.py:312](): `prepare_data()` creates `MSSDataset` and `DataLoader` with configured augmentations
6. **Training Loop** [train.py:430-476](): For each epoch:
   - `train_one_epoch()` [train.py:42-169]() performs forward/backward passes on training batches
   - `valid()` or `valid_multi_gpu()` [train.py:202-204]() computes metrics on validation set
   - `save_weights()` [train.py:229-240]() saves checkpoint if best metric improved
   - Learning rate scheduler adjusts based on validation performance

**Console Output Example**:
```
Train epoch: 0 Learning rate: 0.0001
100%|████████████| 500/500 [05:23<00:00,  1.55it/s, loss=0.0234, avg_loss=0.0245]
Training loss: 0.0245
Metric sdr_vocals: 7.8934
Store weights: results/model_mel_band_roformer_ep_0_sdr_7.8934.ckpt
```

Sources: [train.py:42-169](), [train.py:430-476]()

### Configuration File Structure

Training behavior is controlled by the YAML configuration file. Here's a minimal example:

```yaml
audio:
  chunk_size: 352800      # Audio chunk size in samples
  sample_rate: 44100      # Sample rate in Hz
  num_channels: 2         # Stereo

model:
  dim: 384                # Model dimension
  depth: 6                # Number of transformer layers
  num_stems: 1            # Number of output stems

training:
  batch_size: 4           # Batch size per GPU
  gradient_accumulation_steps: 1
  instruments:            # Target instruments
    - vocals
  lr: 0.00001            # Learning rate
  num_epochs: 1000       # Maximum epochs
  patience: 2            # LR scheduler patience
  reduce_factor: 0.95    # LR reduction factor
  optimizer: adam        # Optimizer type

augmentations:
  enable: true           # Enable augmentations
  loudness: true         # Loudness variation
  mixup: true            # Stem mixing

inference:
  batch_size: 4          # Inference batch size
  num_overlap: 2         # Overlap factor for chunks
```

Sources: [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

---

## Quick Start: Validation

### Minimal Validation Command

Validation evaluates a trained model on a test dataset:

```bash
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --valid_path datasets/musdb18hq/test \
    --device_ids 0
```

**Validation Command-to-Code Mapping**

```mermaid
graph TD
    CMD["python valid.py"]
    Main["valid.py:867<br/>if __name__ == '__main__'"]
    CheckVal["check_validation()<br/>valid.py:834-863"]
    ParseArgs["parse_args_valid()<br/>utils/settings.py"]
    LoadModel["get_model_from_config()<br/>Load model architecture"]
    LoadCkpt["load_start_checkpoint()<br/>valid.py:846<br/>Load weights"]
    MultiGPU{"Multiple<br/>GPUs?"}
    ValidMulti["valid_multi_gpu()<br/>valid.py:695-831"]
    ValidSingle["valid()<br/>valid.py:472-519"]
    GetPaths["get_mixture_paths()<br/>valid.py:29-111<br/>Scan for mixture files"]
    ProcessFiles["process_audio_files()<br/>valid.py:183-382<br/>Demix and compute metrics"]
    ComputeAvg["compute_metric_avg()<br/>valid.py:385-469<br/>Aggregate results"]
    
    CMD --> Main
    Main --> CheckVal
    CheckVal --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> LoadCkpt
    LoadCkpt --> MultiGPU
    MultiGPU -->|Yes| ValidMulti
    MultiGPU -->|No| ValidSingle
    ValidMulti --> GetPaths
    ValidSingle --> GetPaths
    GetPaths --> ProcessFiles
    ProcessFiles --> ComputeAvg
```

Sources: [valid.py:472-519](), [valid.py:695-831](), [valid.py:834-867]()

### Validation Arguments

| Argument | Purpose | Example | Required |
|----------|---------|---------|----------|
| `--model_type` | Model architecture | `mel_band_roformer` | Yes |
| `--config_path` | Configuration file | `configs/config.yaml` | Yes |
| `--start_check_point` | Model checkpoint path | `results/model.ckpt` | Yes |
| `--valid_path` | Validation dataset path(s) | `datasets/test` | Yes |
| `--device_ids` | GPU device IDs | `0 1 2 3` | No (default: `0`) |
| `--store_dir` | Save separated outputs | `validation_outputs/` | No (optional) |
| `--extension` | Audio file extension | `wav`, `flac` | No (default: `wav`) |
| `--use_tta` | Enable test-time augmentation | flag | No |

Sources: [valid.py:834-867](), [utils/settings.py]()

### Understanding Validation Output

**Console Output Example**:
```
Total mixtures: 50
Overlap: 2 Batch size: 4
Instr vocals sdr        : 8.7823 (Std: 1.2341)
Instr vocals si_sdr     : 8.4512 (Std: 1.1892)
Instr vocals l1_freq    : 94.3421 (Std: 2.1023)
Metric avg sdr          : 8.7823
Metric avg si_sdr       : 8.4512
Metric avg l1_freq      : 94.3421
Elapsed time: 342.56 sec
```

**Validation Dataset Structure**: The validation system expects directories containing `mixture.wav` (or `.flac`) files along with corresponding instrument stems:

```
validation_dataset/
├── song1/
│   ├── mixture.wav
│   ├── vocals.wav
│   └── other.wav
├── song2/
│   ├── mixture.wav
│   ├── vocals.wav
│   └── other.wav
...
```

Sources: [valid.py:29-111](), [valid.py:385-469]()

### Available Metrics

The system supports 9+ evaluation metrics, configured via the `--metrics` argument:

| Metric | Key | Description | Range |
|--------|-----|-------------|-------|
| Signal-to-Distortion Ratio | `sdr` | Energy ratio of reference to error | -∞ to +∞ dB |
| Scale-Invariant SDR | `si_sdr` | Scale-invariant version of SDR | -∞ to +∞ dB |
| Bounded SDR | `k_sdr` | Logarithmically bounded SDR | 0 to 100 |
| L1 Frequency | `l1_freq` | L1 loss in STFT domain | 0 to 100 |
| Log-WMSE | `log_wmse` | Weighted mean squared error | Float |
| AuraSTFT | `aura_stft` | STFT loss metric | 0 to 100 |
| AuraMRSTFT | `aura_mrstft` | Multi-resolution STFT loss | 0 to 100 |
| Bleedless | `bleedless` | Measures stem isolation | 0 to 100 |
| Fullness | `fullness` | Measures stem completeness | 0 to 100 |

**Default Metrics**: `sdr`, `si_sdr`, `l1_freq`

Sources: [utils/metrics.py:8-430]()

### Multi-GPU Validation

For faster validation with multiple GPUs:

```bash
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config.yaml \
    --start_check_point results/model.ckpt \
    --valid_path datasets/test \
    --device_ids 0 1 2 3
```

The `valid_multi_gpu()` function [valid.py:695-831]() automatically distributes tracks across available GPUs using multiprocessing with queue-based work distribution.

Sources: [valid.py:695-831]()

---

## Quick Start: Inference

### Minimal Inference Command

Inference performs source separation on new audio files:

```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --input_folder input/songs/ \
    --store_dir output/separated/
```

**Inference Command-to-Code Mapping**

```mermaid
graph TD
    CMD["python inference.py"]
    Main["inference.py:229<br/>if __name__ == '__main__'"]
    ProcFolder["proc_folder()<br/>inference.py:192-226"]
    ParseArgs["parse_args_inference()<br/>utils/settings.py"]
    LoadModel["get_model_from_config()<br/>inference.py:208"]
    LoadCkpt["load_start_checkpoint()<br/>inference.py:213"]
    ToDevice["model.to(device)<br/>inference.py:221"]
    RunFolder["run_folder()<br/>inference.py:29-179"]
    ScanFiles["glob.glob()<br/>inference.py:57-60<br/>Find audio files"]
    ForEach["for path in mixture_paths"]
    LoadAudio["librosa.load()<br/>inference.py:87<br/>Load audio file"]
    Normalize{"normalize<br/>enabled?"}
    NormalizeAudio["normalize_audio()<br/>inference.py:106"]
    Demix["demix()<br/>utils/model_utils.py<br/>Chunk-based separation"]
    TTA{"use_tta?"}
    ApplyTTA["apply_tta()<br/>inference.py:120-127"]
    Denormalize["denormalize_audio()<br/>inference.py:142"]
    SaveOutput["sf.write()<br/>inference.py:170<br/>Save separated stems"]
    
    CMD --> Main
    Main --> ProcFolder
    ProcFolder --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> LoadCkpt
    LoadCkpt --> ToDevice
    ToDevice --> RunFolder
    RunFolder --> ScanFiles
    ScanFiles --> ForEach
    ForEach --> LoadAudio
    LoadAudio --> Normalize
    Normalize -->|Yes| NormalizeAudio
    Normalize -->|No| Demix
    NormalizeAudio --> Demix
    Demix --> TTA
    TTA -->|Yes| ApplyTTA
    TTA -->|No| Denormalize
    ApplyTTA --> Denormalize
    Denormalize --> SaveOutput
    SaveOutput --> ForEach
```

Sources: [inference.py:29-230](), [utils/model_utils.py]()

### Inference Arguments

| Argument | Purpose | Example | Required |
|----------|---------|---------|----------|
| `--model_type` | Model architecture | `mel_band_roformer` | Yes |
| `--config_path` | Configuration file | `configs/config.yaml` | Yes |
| `--start_check_point` | Trained model path | `results/model.ckpt` | Yes |
| `--input_folder` | Input audio directory | `input/songs/` | Yes |
| `--store_dir` | Output directory | `output/separated/` | Yes |
| `--device_ids` | GPU device IDs | `0 1` | No (default: `0`) |
| `--force_cpu` | Force CPU inference | flag | No |
| `--use_tta` | Enable test-time augmentation | flag | No |
| `--extract_instrumental` | Extract instrumental track | flag | No |
| `--pcm_type` | Audio format | `FLOAT`, `PCM_16`, `PCM_24` | No (default: `FLOAT`) |

Sources: [inference.py:192-226](), [utils/settings.py]()

### Extended Inference Example

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/ \
    --use_tta \
    --extract_instrumental \
    --device_ids 0
```

Sources: [README.md:66-72]()

### Output Format and File Naming

The inference system automatically selects output format based on audio peak amplitude:

| Condition | Format | Codec | Subtype | Reason |
|-----------|--------|-------|---------|--------|
| Peak ≤ 1.0 and not FLOAT | FLAC | `flac` | `PCM_16` | Lossless compression |
| Peak > 1.0 or FLOAT | WAV | `wav` | `FLOAT` | No clipping |

**Default File Structure**:
```
output/separated/
├── song1_vocals.flac
├── song1_other.flac
├── song2_vocals.flac
└── song2_other.flac
```

**Custom Filename Template**: Use `--filename_template` to control output structure:

```bash
python inference.py \
    ... \
    --filename_template "{file_name}/{instr}"
```

Creates:
```
output/separated/
├── song1/
│   ├── vocals.flac
│   └── other.flac
└── song2/
    ├── vocals.flac
    └── other.flac
```

Available template variables: `{instr}`, `{file_name}`, `{dir_name}`, `{model_type}`, `{model}`, `{start_time}`

Sources: [inference.py:144-170](), [inference.py:180-190]()

### Chunk-Based Processing

The `demix()` function performs chunk-based processing for memory efficiency:

```mermaid
flowchart LR
    Input["Input Audio<br/>Full Length"]
    Chunk["Split into Chunks<br/>chunk_size from config"]
    Pad["Reflection Padding<br/>For smooth boundaries"]
    Batch["Batch Processing<br/>inference.batch_size"]
    Forward["Model Forward Pass<br/>STFT → Process → iSTFT"]
    Overlap["Overlap-Add<br/>num_overlap: 2-4<br/>Window for smoothness"]
    Output["Output Separated Stems"]
    
    Input --> Chunk
    Chunk --> Pad
    Pad --> Batch
    Batch --> Forward
    Forward --> Overlap
    Overlap --> Output
```

**Configuration Parameters**:
- `inference.batch_size`: Number of chunks processed simultaneously
- `inference.num_overlap`: Overlap factor (2-4, higher = smoother but slower)
- `audio.chunk_size`: Chunk size in samples

Sources: [utils/model_utils.py]()

### Test-Time Augmentation (TTA)

Enable TTA with `--use_tta` flag to improve separation quality by averaging results from augmented inputs:

```mermaid
graph TD
    Original["Original Audio"]
    ChanRev["Channel Reversed<br/>Swap L/R channels"]
    Polarity["Polarity Inverted<br/>Multiply by -1"]
    
    Demix1["demix(original)"]
    Demix2["demix(channel_reversed)"]
    Demix3["demix(polarity_inverted)"]
    
    Avg["Average Results<br/>(result1 + result2 + result3) / 3"]
    Final["Final Output"]
    
    Original --> Demix1
    Original --> ChanRev
    Original --> Polarity
    ChanRev --> Demix2
    Polarity --> Demix3
    
    Demix1 --> Avg
    Demix2 --> Avg
    Demix3 --> Avg
    Avg --> Final
```

**Trade-off**: TTA increases processing time by ~3x but typically improves SDR by 0.1-0.3 dB.

Sources: [inference.py:119-127](), [utils/model_utils.py]()

---

## Common Workflows

### Workflow 1: Training from Scratch

```bash
# 1. Prepare your dataset in one of the supported formats
# 2. Select a configuration file
# 3. Start training
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --data_path /data/training \
    --valid_path /data/validation \
    --results_path results/experiment1/ \
    --device_ids 0
```

Sources: [train.py:479]()

### Workflow 2: Fine-tuning from Pretrained Model

```bash
# Download pretrained model from model zoo (see page #8.6)
# Resume training with pretrained weights
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point pretrained/model_vocals_mel_roformer.ckpt \
    --data_path /data/training \
    --valid_path /data/validation \
    --results_path results/finetuned/
```

Sources: [train.py:314-316](), [README.md:80-81]()

### Workflow 3: Evaluate Trained Model

```bash
# 1. Train or download a model
# 2. Run validation
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --valid_path /data/test_set \
    --store_dir validation_outputs/ \
    --device_ids 0
```

Sources: [valid.py:834-867]()

### Workflow 4: Separate New Songs

```bash
# 1. Collect songs in input folder
# 2. Run inference
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --input_folder ~/Music/to_separate/ \
    --store_dir ~/Music/separated/ \
    --use_tta
```

Sources: [inference.py:192-229]()

---

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `CUDA out of memory` | Batch size too large | Reduce `training.batch_size` in config or increase `gradient_accumulation_steps` |
| `No validation data found` | Incorrect dataset structure | Verify dataset has `mixture.wav` files. See [Dataset Types](#7.1) |
| `Model weights don't match` | Config mismatch | Ensure config matches checkpoint's architecture |
| `Slow training` | Insufficient workers | Increase `--num_workers` (4-8 recommended) |
| `NaN loss` | Learning rate too high | Reduce `training.lr` in config |
| `Cannot read track` | Unsupported format | Convert to WAV or FLAC |
| `ImportError` | Missing dependencies | Run `pip install -r requirements.txt` |

Sources: [train.py:1-480](), [inference.py:1-230]()

---

## Next Steps

After completing the quick start examples:

- **Configure Training**: Learn about all configuration options in [Configuration System](#11)
- **Dataset Preparation**: Understand the 7 dataset types in [Dataset Types](#7.1)
- **Model Selection**: Explore 16+ architectures in [Model Architectures](#8)
- **Advanced Training**: Use LoRA, EMA, and distributed training in [Advanced Training Features](#13)
- **Model Zoo**: Download pretrained models from [Pretrained Models](#8.6)
- **GUI Interface**: Use the graphical interface described in [Graphical User Interface](#14.2)

Sources: [README.md:1-127]()

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



## Purpose and Scope

This document covers the main training pipeline implemented in `train.py`, which is the primary entry point for single-GPU model training. This includes the training loop structure, epoch management, batch processing, gradient computation, checkpoint saving, and integration with the validation system. 

For multi-GPU distributed training strategies, see [Distributed Training](#12). For validation system details, see [Validation System](#5). For dataset preparation and loading, see [Dataset System](#7).

**Sources:** [train.py:1-480]()

---

## Training System Overview

The training system follows a standard PyTorch training pattern with enhancements for multi-loss composition, automatic mixed precision, gradient accumulation, EMA weight averaging, and tight validation integration.

### High-Level Training Flow

```mermaid
flowchart TD
    Entry["train_model()<br/>[train.py:272]"] --> ParseArgs["parse_args_train()<br/>Parse CLI arguments"]
    ParseArgs --> InitEnv["initialize_environment()<br/>Seed RNG, setup paths"]
    InitEnv --> LoadModel["get_model_from_config()<br/>Instantiate model from config"]
    
    LoadModel --> CheckCP{start_check_point<br/>provided?}
    CheckCP -->|Yes| LoadCP["load_start_checkpoint()<br/>Load weights from checkpoint"]
    CheckCP -->|No| RandomInit["Random weight initialization"]
    
    LoadCP --> LoRACheck{LoRA training?}
    RandomInit --> LoRACheck
    LoRACheck -->|Yes| ApplyLoRA["get_lora()<br/>Apply LoRA adapters"]
    LoRACheck -->|No| PrepData["prepare_data()<br/>Create DataLoader"]
    ApplyLoRA --> PrepData
    
    PrepData --> SetupOpt["get_optimizer()<br/>Setup optimizer"]
    SetupOpt --> SetupSched["get_scheduler()<br/>Setup LR scheduler"]
    SetupSched --> SetupLoss["choice_loss()<br/>Create multi-loss function"]
    SetupLoss --> WandbInit["wandb_init()<br/>Initialize experiment tracking"]
    
    WandbInit --> EpochLoop["Epoch Loop<br/>range(start_epoch, num_epochs)"]
    EpochLoop --> TrainEpoch["train_one_epoch()<br/>Execute batch training"]
    TrainEpoch --> SaveLast["save_last_weights()<br/>Save latest checkpoint"]
    SaveLast --> ValidStep["compute_epoch_metrics()<br/>Run validation & compute metrics"]
    
    ValidStep --> CheckBest{Best metric<br/>improved?}
    CheckBest -->|Yes| SaveBest["save_weights()<br/>Save best checkpoint"]
    CheckBest -->|No| UpdateSched["Update scheduler<br/>Adjust learning rate"]
    SaveBest --> UpdateSched
    
    UpdateSched --> MoreEpochs{More epochs?}
    MoreEpochs -->|Yes| EpochLoop
    MoreEpochs -->|No| End["Training Complete"]
    
    style Entry fill:#f9f9f9
    style TrainEpoch fill:#f9f9f9
    style ValidStep fill:#f9f9f9
```

**Sources:** [train.py:272-476](), [utils/settings.py:18-121]()

---

## Training Entry Point

### `train_model()` Function

The `train_model()` function at [train.py:272-476]() is the main entry point that orchestrates the entire training process. It accepts optional arguments and handles both single-GPU and DDP modes.

**Function Signature:**
```python
def train_model(args: Union[argparse.Namespace, None], rank=None, world_size=None) -> None
```

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `args` | `argparse.Namespace` or `None` | Configuration arguments; if None, parsed from CLI |
| `rank` | `int` or `None` | Process rank for DDP training (None for single-GPU) |
| `world_size` | `int` or `None` | Total number of processes for DDP (None for single-GPU) |

### Initialization Sequence

```mermaid
flowchart LR
    subgraph "Argument Parsing"
        A1["parse_args_train()<br/>[settings.py:18]"]
    end
    
    subgraph "Environment Setup"
        B1{DDP mode?}
        B2["initialize_environment_ddp()<br/>[settings.py:500]"]
        B3["initialize_environment()<br/>[settings.py:475]"]
    end
    
    subgraph "Model Loading"
        C1["get_model_from_config()<br/>[settings.py:274]"]
        C2["Model instantiation<br/>Based on model_type"]
    end
    
    subgraph "WandB Setup"
        D1{Rank 0 or<br/>not DDP?}
        D2["wandb_init()<br/>[settings.py:553]"]
    end
    
    A1 --> B1
    B1 -->|Yes| B2
    B1 -->|No| B3
    B2 --> C1
    B3 --> C1
    C1 --> C2
    C2 --> D1
    D1 -->|Yes| D2
```

**Sources:** [train.py:293-310](), [utils/settings.py:18-121](), [utils/settings.py:475-529]()

---

## Training Configuration

### Argument Parser

The `parse_args_train()` function defines all training parameters:

**Core Training Arguments:**
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_type` | `str` | `'mdx23c'` | Model architecture identifier |
| `--config_path` | `str` | Required | Path to YAML configuration file |
| `--start_check_point` | `str` | `''` | Checkpoint path for resuming training |
| `--results_path` | `str` | Required | Directory for saving checkpoints/logs |
| `--data_path` | `List[str]` | Required | Training data directory paths |
| `--dataset_type` | `int` | `1` | Dataset organization type (1-7) |
| `--valid_path` | `List[str]` | Required | Validation data directory paths |
| `--device_ids` | `List[int]` | `[0]` | GPU device IDs for training |
| `--seed` | `int` | `0` | Random seed for reproducibility |

**Checkpoint Loading Arguments:**
| Argument | Type | Description |
|----------|------|-------------|
| `--load_optimizer` | `bool` | Load optimizer state from checkpoint |
| `--load_scheduler` | `bool` | Load scheduler state from checkpoint |
| `--load_epoch` | `bool` | Load epoch number from checkpoint |
| `--load_best_metric` | `bool` | Load best metric value from checkpoint |
| `--load_all_metrics` | `bool` | Load full metric history from checkpoint |
| `--load_all_losses` | `bool` | Load full loss history from checkpoint |

**Sources:** [utils/settings.py:18-121]()

---

## Data Preparation

### DataLoader Creation

After initialization, the system prepares training data through `prepare_data()`:

```python
train_loader = prepare_data(config, args, batch_size)
```

**Batch Size Calculation:**
```mermaid
flowchart LR
    CheckDDP{DDP mode?}
    DDPBatch["batch_size = config.training.batch_size<br/>(per-process batch size)"]
    SingleBatch["batch_size = config.training.batch_size × len(device_ids)<br/>(total batch size across GPUs)"]
    
    CheckDDP -->|Yes| DDPBatch
    CheckDDP -->|No| SingleBatch
```

The `prepare_data()` function (defined in [utils/dataset.py]()) creates a `MSSDataset` instance and wraps it in a `DataLoader` with the following characteristics:

- Handles 7 different dataset organization types
- Applies optional augmentations (loudness, mixup, channel operations)
- Returns batches as `(stems, mixture, [active_stem_ids])` tuples

**Sources:** [train.py:304-312](), [utils/dataset.py]()

---

## Training Loop Architecture

### Main Epoch Loop

The core training loop iterates over epochs, calling `train_one_epoch()` for each:

```python
for epoch in range(start_epoch, config.training.num_epochs):
    if ddp:
        train_loader.sampler.set_epoch(epoch)
    
    train_one_epoch(model, config, args, optimizer, device, device_ids, 
                    epoch, use_amp, scaler, scheduler, 
                    gradient_accumulation_steps, train_loader, multi_loss, 
                    all_losses, world_size, ema_model=ema_model, safe_mode=safe_mode)
```

**Sources:** [train.py:430-436]()

### `train_one_epoch()` Function

The `train_one_epoch()` function at [train.py:42-169]() implements the batch iteration loop:

```mermaid
flowchart TD
    Start["train_one_epoch() entry<br/>[train.py:42]"] --> SetMode["model.train()<br/>Set training mode"]
    SetMode --> PrintEpoch["Print epoch info & LR<br/>[train.py:77]"]
    PrintEpoch --> BatchLoop["Iterate over train_loader<br/>[train.py:99]"]
    
    BatchLoop --> UnpackBatch["Unpack batch data<br/>batch, mixes, [active_stem_ids]"]
    UnpackBatch --> ToDevice["Move to device<br/>x = mixes.to(device)<br/>y = batch.to(device)"]
    ToDevice --> NormCheck{normalize<br/>enabled?}
    NormCheck -->|Yes| NormBatch["normalize_batch(x, y)<br/>[train.py:111]"]
    NormCheck -->|No| ForwardPass
    NormBatch --> ForwardPass["forward_step()<br/>[train.py:30]"]
    
    ForwardPass --> ScaleLoss["loss /= gradient_accumulation_steps<br/>[train.py:122]"]
    ScaleLoss --> Backward["scaler.scale(loss).backward()<br/>[train.py:123]"]
    
    Backward --> AccumCheck{Accumulation<br/>step complete?}
    AccumCheck -->|No| LogStep["Log batch loss<br/>[train.py:156-163]"]
    AccumCheck -->|Yes| UnscaleGrad["scaler.unscale_(optimizer)<br/>[train.py:127]"]
    
    UnscaleGrad --> GradClip{grad_clip<br/>enabled?}
    GradClip -->|Yes| ClipNorm["clip_grad_norm_()<br/>[train.py:130]"]
    GradClip -->|No| OptimizerStep
    ClipNorm --> OptimizerStep["scaler.step(optimizer)<br/>scaler.update()<br/>[train.py:132-133]"]
    
    OptimizerStep --> EMACheck{EMA enabled?}
    EMACheck -->|Yes| UpdateEMA["ema_model.update_parameters()<br/>[train.py:135-139]"]
    EMACheck -->|No| SchedStep
    UpdateEMA --> SchedStep{Scheduler:<br/>linear_scheduler?}
    
    SchedStep -->|Yes| StepSched["scheduler.step()<br/>[train.py:141-142]"]
    SchedStep -->|No| ZeroGrad
    StepSched --> ZeroGrad["optimizer.zero_grad()<br/>[train.py:143]"]
    ZeroGrad --> LogStep
    
    LogStep --> MoreBatches{More batches?}
    MoreBatches -->|Yes| BatchLoop
    MoreBatches -->|No| EpochEnd["Log epoch average loss<br/>[train.py:167-168]"]
    EpochEnd --> Return["Return"]
```

**Sources:** [train.py:42-169]()

---

## Forward Pass and Loss Computation

### `forward_step()` Function

The `forward_step()` function handles two different loss computation strategies:

```python
def forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids):
    if get_internal_loss:
        # For Roformer/Conformer/Mamba models
        loss = model(x, y, active_stem_ids=active_stem_ids)
        if isinstance(device_ids, (list, tuple)):
            loss = loss.mean()  # Average across DataParallel replicas
        return loss
    else:
        # For other models
        y_ = model(x)
        return multi_loss(y_, y, x)
```

**Internal vs External Loss:**

| Model Type | Loss Strategy | Implementation |
|------------|---------------|----------------|
| `mel_band_roformer` | Internal | Loss computed in `model.forward()` |
| `bs_roformer` | Internal | Loss computed in `model.forward()` |
| `bs_mamba2` | Internal | Loss computed in `model.forward()` |
| `mel_band_conformer` | Internal | Loss computed in `model.forward()` |
| `bs_conformer` | Internal | Loss computed in `model.forward()` |
| Other models | External | Loss computed via `multi_loss()` function |

The `get_internal_loss` flag is determined at [train.py:85-91]():

```python
get_internal_loss = (args.model_type in (
    'mel_band_roformer',
    'bs_roformer',
    'bs_mamba2',
    'mel_band_conformer',
    'bs_conformer'
) and not args.use_standard_loss)
```

**Sources:** [train.py:30-38](), [train.py:85-91]()

---

## Gradient Management

### Automatic Mixed Precision (AMP)

The training loop uses PyTorch's automatic mixed precision for efficient training:

```python
with torch.cuda.amp.autocast(enabled=use_amp):
    loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
```

The `use_amp` flag is controlled by the configuration:
```python
use_amp = getattr(config.training, 'use_amp', True)
```

**Sources:** [train.py:114-121](), [train.py:302]()

### Gradient Accumulation

The system supports gradient accumulation to simulate larger batch sizes:

```mermaid
flowchart LR
    Compute["Compute loss<br/>for current batch"] --> Scale["loss /= gradient_accumulation_steps"]
    Scale --> Backward["Scaled backward pass"]
    Backward --> Check{Step counter %<br/>accumulation_steps == 0?}
    Check -->|No| Continue["Continue to next batch"]
    Check -->|Yes| Update["Unscale gradients<br/>Clip gradients<br/>Optimizer step<br/>Zero gradients"]
```

**Effective Batch Size Calculation:**

```
effective_batch_size = batch_size × gradient_accumulation_steps × num_gpus
```

**Sources:** [train.py:122-143](), [train.py:359]()

### Gradient Clipping

When enabled via `config.training.grad_clip`, gradients are clipped before the optimizer step:

```python
if config.training.grad_clip:
    nn.utils.clip_grad_norm_(model.parameters(), config.training.grad_clip)
```

**Sources:** [train.py:129-130]()

---

## Exponential Moving Average (EMA)

### EMA Initialization

If configured, the system maintains an exponentially-weighted moving average of model parameters:

```python
ema_model = None
if hasattr(config.training, 'ema_momentum') and config.training.ema_momentum > 0:
    from torch.optim.swa_utils import AveragedModel, get_ema_multi_avg_fn
    ema_model = AveragedModel(model_module, 
                             multi_avg_fn=get_ema_multi_avg_fn(config.training.ema_momentum))
```

### EMA Updates

After each optimizer step, EMA weights are updated:

```python
if ema_model is not None:
    if ddp:
        ema_model.update_parameters(model.module)
    else:
        ema_model.update_parameters(model)
```

The EMA model is preferred for validation and final checkpoints:

```python
model_to_valid = ema_model if ema_model is not None else model
```

**Sources:** [train.py:342-348](), [train.py:135-139](), [train.py:438]()

---

## Validation Integration

### `compute_epoch_metrics()` Function

After each training epoch, the system runs validation and handles checkpoint saving:

```mermaid
flowchart TD
    Entry["compute_epoch_metrics()<br/>[train.py:171]"] --> RunValid["Run validation"]
    
    RunValid --> DDPCheck{DDP mode?}
    DDPCheck -->|Yes| ValidDDP["valid_multi_gpu()<br/>(already executed in DDP)"]
    DDPCheck -->|No| DeviceCheck{Multiple GPUs?}
    
    DeviceCheck -->|Yes| ValidMulti["valid_multi_gpu()<br/>[valid.py:695]"]
    DeviceCheck -->|No| ValidSingle["valid()<br/>[valid.py:472]"]
    
    ValidDDP --> ExtractMetric
    ValidMulti --> ExtractMetric
    ValidSingle --> ExtractMetric["Extract metric_avg<br/>for scheduler metric"]
    
    ExtractMetric --> CompBest{metric_avg ><br/>best_metric?}
    CompBest -->|Yes| NameCheck{each_metrics_in_name?}
    CompBest -->|No| CheckSaveAll
    
    NameCheck -->|Yes| DetailName["Generate detailed name<br/>with per-stem metrics"]
    NameCheck -->|No| SimpleName["Generate simple name<br/>model_type_ep_metric"]
    
    DetailName --> SaveBest["save_weights()<br/>[model_utils.py]"]
    SimpleName --> SaveBest
    SaveBest --> UpdateBest["best_metric = metric_avg"]
    
    UpdateBest --> CheckSaveAll{save_weights_every_epoch?}
    CheckSaveAll -->|Yes| SaveAll["save_weights()<br/>with all metrics"]
    CheckSaveAll -->|No| UpdateSched
    SaveAll --> UpdateSched
    
    UpdateSched["Update LR scheduler<br/>if ReduceLROnPlateau"] --> LogWandb["Log metrics to wandb"]
    LogWandb --> Return["Return best_metric"]
```

### Validation Modes

The system automatically selects the appropriate validation mode:

| Condition | Validation Function | Description |
|-----------|-------------------|-------------|
| DDP mode | `valid_multi_gpu()` | Already executed; results passed in |
| Multi-GPU (non-DDP) | `valid_multi_gpu()` | Parallel validation across GPUs |
| Single GPU/CPU | `valid()` | Sequential validation |

**Sources:** [train.py:171-269](), [valid.py:472-519](), [valid.py:695-831]()

---

## Checkpoint Management

### Checkpoint Saving Strategy

The system maintains two types of checkpoints:

```mermaid
graph LR
    subgraph "Last Checkpoint"
        L1["save_last_weights()<br/>[train.py:441]"]
        L2["Saved every epoch<br/>last.ckpt"]
        L3["Contains:<br/>- Current weights<br/>- Optimizer state<br/>- Scheduler state<br/>- Epoch number<br/>- All metrics<br/>- All losses"]
    end
    
    subgraph "Best Checkpoint"
        B1["save_weights()<br/>[train.py:229-240]"]
        B2["Saved when metric improves<br/>model_*_ep_*_metric_*.ckpt"]
        B3["Contains same as last"]
    end
    
    L1 --> L2
    L2 --> L3
    B1 --> B2
    B2 --> B3
```

### `save_weights()` Function

The `save_weights()` function stores a complete training snapshot:

```python
def save_weights(store_path, model, device_ids, optimizer, epoch, 
                 all_time_all_metrics, all_losses, best_metric, args, scheduler):
    # Extracts model weights from DataParallel/DDP wrapper if needed
    # Saves state_dict along with training state
```

**Checkpoint Contents:**

| Key | Type | Description |
|-----|------|-------------|
| `state_dict` | `dict` | Model parameters |
| `optimizer_state_dict` | `dict` | Optimizer state |
| `scheduler_state_dict` | `dict` | LR scheduler state |
| `epoch` | `int` | Current epoch number |
| `best_metric` | `float` | Best validation metric achieved |
| `all_metrics` | `dict` | Complete metric history |
| `all_losses` | `dict` | Complete loss history |

**Sources:** [utils/model_utils.py:save_weights](), [train.py:229-259](), [train.py:441]()

### Checkpoint Loading

When resuming training, checkpoints are loaded via `load_start_checkpoint()`:

```python
if args.start_check_point:
    checkpoint = torch.load(args.start_check_point, weights_only=False, map_location='cpu')
    load_start_checkpoint(args, model, checkpoint, type_='train')
```

The function supports tolerant loading (when `--load_only_compatible_weights` is set) to handle architecture changes between checkpoints.

**Optional State Restoration:**

```python
if args.load_optimizer and "optimizer_state_dict" in checkpoint:
    optimizer.load_state_dict(checkpoint["optimizer_state_dict"])

if args.load_scheduler and "scheduler_state_dict" in checkpoint:
    scheduler.load_state_dict(checkpoint["scheduler_state_dict"])

if args.load_epoch and "epoch" in checkpoint:
    start_epoch = checkpoint["epoch"] + 1

if args.load_best_metric and "best_metric" in checkpoint:
    best_metric = checkpoint["best_metric"]
```

**Sources:** [train.py:314-390](), [utils/model_utils.py:load_start_checkpoint]()

---

## Device and Model Placement

### Device Initialization

The system handles device placement differently for DDP and single-GPU modes:

```mermaid
flowchart TD
    Start["Model instantiated"] --> CheckDDP{DDP mode?}
    
    CheckDDP -->|Yes| SetDevice["device = torch.device(f'cuda:{rank}')"]
    SetDevice --> MoveDDP["model.to(device)"]
    MoveDDP --> WrapDDP["model = DistributedDataParallel(<br/>model, device_ids=[rank],<br/>find_unused_parameters=True)"]
    
    CheckDDP -->|No| InitDev["device, model =<br/>initialize_model_and_device(<br/>model, device_ids)"]
    
    WrapDDP --> ExtractModule["model_module = model.module"]
    InitDev --> CheckDP{DataParallel<br/>wrapper?}
    CheckDP -->|Yes| ExtractDP["model_module = model.module"]
    CheckDP -->|No| UseModel["model_module = model"]
```

For single-GPU training, `initialize_model_and_device()` handles:
- CPU-only operation when CUDA is unavailable
- Single-GPU placement
- Multi-GPU DataParallel wrapping

**Sources:** [train.py:332-340](), [utils/model_utils.py:initialize_model_and_device]()

---

## Logging and Monitoring

### Weights & Biases Integration

Training metrics are logged to wandb at multiple levels:

**Batch-Level Logging:**
```python
wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1), 'i': i})
```

**Epoch-Level Logging:**
```python
wandb.log({'train_loss': loss_val / total, 
           'epoch': epoch, 
           'learning_rate': optimizer.param_groups[0]['lr']})
```

**Validation Logging:**
```python
wandb.log({'metric_main': metric_avg, 'best_metric': best_metric})
for metric_name in metrics_avg:
    wandb.log({f'metric_{metric_name}': metrics_avg[metric_name]})
```

### Console Output

The system provides detailed console output at each stage:

```python
print(
    f"Instruments: {config.training.instruments}\n"
    f"Metrics for training: {args.metrics}. Metric for scheduler: {args.metric_for_scheduler}\n"
    f"Patience: {config.training.patience} "
    f"Reduce factor: {config.training.reduce_factor}\n"
    f"Batch size: {batch_size} "
    f"Grad accum steps: {gradient_accumulation_steps} "
    f"Num gpus: {num_gpu} "
    f"Effective batch size: {ef_batch_size}\n"
    f"Dataset type: {args.dataset_type}\n"
    f"Optimizer: {config.training.optimizer}"
)
```

**Sources:** [train.py:156-168](), [train.py:264-268](), [train.py:414-428]()

---

## Training State Management

### State Tracking Variables

The training loop maintains several state dictionaries:

```mermaid
graph TD
    subgraph "Epoch State"
        E1["all_losses<br/>Dict[str, List[float]]"]
        E2["Key: 'epoch_{epoch}'<br/>Value: List of batch losses"]
    end
    
    subgraph "Metric State"
        M1["all_time_all_metrics<br/>Dict[str, Dict]"]
        M2["Key: 'epoch_{epoch}'<br/>Value: All metrics dict"]
    end
    
    subgraph "Optimization State"
        O1["best_metric<br/>float"]
        O2["start_epoch<br/>int"]
        O3["optimizer.state_dict()<br/>Dict"]
        O4["scheduler.state_dict()<br/>Dict"]
    end
```

**Initialization:**
```python
if args.start_check_point and "best_metric" in checkpoint and args.load_best_metric:
    best_metric = checkpoint["best_metric"]
else:
    best_metric = float('-inf')

if args.start_check_point and "all_metrics" in checkpoint and args.load_all_metrics:
    all_time_all_metrics = checkpoint["all_metrics"]
else:
    all_time_all_metrics = {}

if args.start_check_point and "all_losses" in checkpoint and args.load_all_losses:
    all_losses = checkpoint["all_losses"]
else:
    all_losses = {}
```

**Sources:** [train.py:377-390](), [train.py:81]()

---

## Safe Mode and Error Handling

### Safe Mode Training

When `--safe_mode` is enabled, the training loop catches and skips batches that cause errors:

```python
if safe_mode:
    try:
        with torch.cuda.amp.autocast(enabled=use_amp):
            loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
    except Exception as e:
        print(f'Error: {e}')
        continue  # Skip this batch
else:
    with torch.cuda.amp.autocast(enabled=use_amp):
        loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
```

This prevents training interruption from corrupted data or edge cases while still logging errors for debugging.

**Sources:** [train.py:112-121](), [train.py:399]()

---

## Memory Management

### Memory Optimization Features

The system provides several options for memory management:

**Memory Fraction Control:**
```python
if args.set_per_process_memory_fraction:
    torch.cuda.set_per_process_memory_fraction(1.0)
torch.cuda.empty_cache()
```

**DataLoader Memory Options:**
- `--pin_memory`: Enables faster data transfer to GPU
- `--num_workers`: Controls parallel data loading processes
- `--persistent_workers`: Keeps workers alive between epochs
- `--prefetch_factor`: Controls how many batches to prefetch

**Sources:** [train.py:395-397](), [utils/settings.py:59-96]()

---

## LoRA Fine-tuning Support

### LoRA Integration

The training system supports Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning:

```python
model = get_lora(args, config, model)
```

The `get_lora()` function handles two LoRA implementations:

| Implementation | Argument | Description |
|----------------|----------|-------------|
| `peft` (HuggingFace) | `--train_lora_peft` | Uses `peft.get_peft_model()` |
| `loralib` | `--train_lora_loralib` | Uses `bind_lora_to_model()` |

LoRA checkpoints can be loaded separately:
- `--lora_checkpoint_peft`: Load peft LoRA weights
- `--lora_checkpoint_loralib`: Load loralib LoRA weights

**Sources:** [train.py:317](), [utils/model_utils.py:get_lora]()

---

## Layer Freezing

### Selective Layer Training

The system supports freezing specific layers during training:

```python
if args.freeze_layers is not None:
    freeze_layers = []
    train_layers = []
    for name, param in model.named_parameters():
        if any(name.startswith(prefix) for prefix in args.freeze_layers):
            freeze_layers.append(name)
            print('Freezing layer:', name)
            param.requires_grad = False
        else:
            train_layers.append(name)
    print('Trainable layers: {}'.format(len(train_layers)))
    print('Frozen layers: {}'.format(len(freeze_layers)))
```

Example usage:
```bash
python train.py --freeze_layers encoder.layer1 encoder.layer2
```

This freezes all parameters whose names start with "encoder.layer1" or "encoder.layer2".

**Sources:** [train.py:319-330](), [utils/settings.py:101-103]()

---

## Pre-validation

### Initial Validation Run

The system can run validation before training starts:

```python
if args.pre_valid:
    model_to_valid = ema_model if ema_model is not None else model
    if ddp:
        valid_multi_gpu(model_to_valid, args, config, args.device_ids, verbose=False)
    else:
        if torch.cuda.is_available() and len(args.device_ids) > 1:
            valid_multi_gpu(model_to_valid, args, config, args.device_ids, verbose=True)
        else:
            valid(model_to_valid, args, config, device, verbose=True)
```

This is useful for:
- Verifying checkpoint loading correctness
- Establishing baseline metrics
- Testing validation infrastructure

**Sources:** [train.py:349-357](), [utils/settings.py:76]()

---

## Training Loop Summary

### Complete Training Cycle

```mermaid
flowchart TD
    Start([Training Start]) --> Init["1. Initialize environment<br/>2. Load model & config<br/>3. Load checkpoint (optional)<br/>4. Apply LoRA (optional)<br/>5. Prepare data<br/>6. Setup optimizer & scheduler<br/>7. Initialize wandb"]
    
    Init --> PreValid{pre_valid<br/>enabled?}
    PreValid -->|Yes| RunPreValid["Run validation<br/>before training"]
    PreValid -->|No| EpochLoop
    RunPreValid --> EpochLoop["Epoch Loop Start"]
    
    EpochLoop --> SetEpochDDP{DDP mode?}
    SetEpochDDP -->|Yes| SetSampler["Set sampler epoch<br/>for shuffling"]
    SetEpochDDP -->|No| TrainEpoch
    SetSampler --> TrainEpoch["train_one_epoch()"]
    
    TrainEpoch --> BatchIter["Iterate batches:<br/>1. Unpack data<br/>2. Forward pass<br/>3. Loss computation<br/>4. Backward pass<br/>5. Gradient accumulation<br/>6. Optimizer step<br/>7. EMA update<br/>8. Log metrics"]
    
    BatchIter --> SaveLast["save_last_weights()<br/>Latest checkpoint"]
    SaveLast --> RunValid["Run validation:<br/>valid() or valid_multi_gpu()"]
    
    RunValid --> ComputeMetrics["compute_epoch_metrics():<br/>1. Calculate average metrics<br/>2. Compare with best_metric<br/>3. Save best checkpoint<br/>4. Update LR scheduler<br/>5. Log to wandb"]
    
    ComputeMetrics --> CheckEpoch{More epochs<br/>remaining?}
    CheckEpoch -->|Yes| EpochLoop
    CheckEpoch -->|No| Complete([Training Complete])
```

**Sources:** [train.py:272-476]()

---

# Page: Validation System

# Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [train.py](train.py)
- [utils/metrics.py](utils/metrics.py)
- [valid.py](valid.py)

</details>



## Overview

The Validation System evaluates trained source separation models by measuring performance on validation datasets. The system is implemented primarily in [valid.py](valid.py) and integrates tightly with the training loop to enable metric-based model selection and learning rate scheduling. The validation system supports three execution modes: single-device, multi-GPU via multiprocessing, and distributed data parallel (DDP).

**Key Functions:**
- `valid()`: Single-device validation entry point
- `valid_multi_gpu()`: Multi-GPU validation dispatcher
- `process_audio_files()`: Core audio processing and metric computation
- `get_mixture_paths()`: Validation dataset discovery
- `compute_metric_avg()`: Metric aggregation and logging

Sources: [valid.py:1-868]()

## Integration with Training

The validation system is called at the end of each training epoch to compute metrics for model selection and learning rate scheduling. The training loop in [train.py](train.py) calls either `valid_multi_gpu()` or `valid()` depending on available hardware.

**Validation During Training Flow:**

```mermaid
flowchart TD
    TrainEpoch["train_one_epoch()"] --> CompMetrics["compute_epoch_metrics()"]
    CompMetrics --> CheckMultiGPU{{"len(device_ids) > 1?"}}
    CheckMultiGPU -->|Yes| ValidMulti["valid_multi_gpu()"]
    CheckMultiGPU -->|No| ValidSingle["valid()"]
    ValidMulti --> MetricsAvg["metrics_avg dict"]
    ValidSingle --> MetricsAvg
    MetricsAvg --> CheckBest{{"metric_avg > best_metric?"}}
    CheckBest -->|Yes| SaveBest["save_weights()"]
    CheckBest -->|No| CheckSaveEvery{{"save_weights_every_epoch?"}}
    SaveBest --> UpdateScheduler["scheduler.step()"]
    CheckSaveEvery -->|Yes| SaveEvery["save_weights()"]
    CheckSaveEvery -->|No| UpdateScheduler
    SaveEvery --> UpdateScheduler
```

Sources: [train.py:171-269](), [train.py:430-476]()

The `compute_epoch_metrics()` function in [train.py:171-269]() coordinates validation execution and checkpoint saving based on the returned `metrics_avg` dictionary. The metric specified by `args.metric_for_scheduler` (default: `sdr`) determines whether the current model is the best seen so far.

Sources: [train.py:207-241]()

## Core Validation Functions

### valid() - Single-Device Validation

The `valid()` function is the single-device entry point for validation. It orchestrates dataset discovery, audio processing, and metric computation.

**Function Signature:**

```python
def valid(
    model: torch.nn.Module,
    args,
    config: ConfigDict,
    device: torch.device,
    verbose: bool = False
) -> Tuple[dict, dict]
```

**Workflow:**

```mermaid
flowchart TD
    Start["valid()"] --> Eval["model.eval().to(device)"]
    Eval --> GetPaths["get_mixture_paths()"]
    GetPaths --> ProcessFiles["process_audio_files()"]
    ProcessFiles --> ComputeAvg["compute_metric_avg()"]
    ComputeAvg --> Return["Return (metrics_avg, all_metrics)"]
```

Sources: [valid.py:472-520]()

The function returns two dictionaries:
- `metrics_avg`: `{metric_name: float}` - average score per metric
- `all_metrics`: `{metric_name: {instrument: [values]}}` - per-track scores

Sources: [valid.py:498-519]()

### valid_multi_gpu() - Multi-Device Validation Dispatcher

The `valid_multi_gpu()` function provides a unified API for multi-GPU validation, automatically detecting execution mode based on whether `torch.distributed` is initialized.

**Function Signature:**

```python
def valid_multi_gpu(
    model: torch.nn.Module,
    args,
    config: ConfigDict,
    device_ids: Optional[List[int]] = None,
    verbose: bool = False
) -> Tuple[Dict[str, float], Dict]
```

**Execution Mode Selection:**

```mermaid
flowchart TD
    ValidMultiGPU["valid_multi_gpu()"] --> CheckDDP{{"dist.is_initialized()?"}}
    CheckDDP -->|True| DDPMode["DDP Mode:<br/>block_bounds() partitioning<br/>dist.all_gather()"]
    CheckDDP -->|False| CheckDevices{{"len(device_ids) > 1?"}}
    CheckDevices -->|True| MPMode["Multiprocessing Mode:<br/>run_parallel_validation()<br/>Queue-based workers"]
    CheckDevices -->|False| SingleMode["Single-Device Mode:<br/>process_audio_files()"]
    DDPMode --> GatherRank0{{"rank == 0?"}}
    GatherRank0 -->|Yes| ReturnMetrics["Return (metrics_avg, all_metrics)"]
    GatherRank0 -->|No| ReturnNone["Return (None, None)"]
    MPMode --> Aggregate["Aggregate from return_dict"]
    SingleMode --> Aggregate
    Aggregate --> ReturnMetrics
```

Sources: [valid.py:695-832]()

## Execution Modes

### Mode 1: DDP (Distributed Data Parallel)

When `torch.distributed.is_initialized()` returns `True`, validation runs in DDP mode. This mode is used during distributed training to validate on all GPUs simultaneously.

**Data Partitioning with block_bounds():**

The `block_bounds()` function splits the validation dataset into equal contiguous blocks for each rank:

```python
def block_bounds(num_tracks: int, world_size: int, rank: int) -> Tuple[int, int]:
    """Returns (start, end) indices for this rank's data block."""
    if num_tracks % world_size != 0:
        raise ValueError(f"n ({num_tracks}) must be divisible by world_size ({world_size})")
    chunk = num_tracks // world_size
    start = rank * chunk
    end = start + chunk
    return start, end
```

Sources: [valid.py:654-692]()

**DDP Validation Workflow:**

```mermaid
flowchart TD
    GetPaths["all_mixtures_path = get_mixture_paths()"] --> Pad["Pad to world_size multiple"]
    Pad --> Partition["start, end = block_bounds()"]
    Partition --> PerRank["per_rank_data = paths[start:end]"]
    PerRank --> LocalProcess["process_audio_files(per_rank_data)"]
    LocalProcess --> LocalMetrics["local_metrics (dict per rank)"]
    LocalMetrics --> Tensorize["Convert to tensors"]
    Tensorize --> AllGather["dist.all_gather(gathered_list, local_tensor)"]
    AllGather --> Concat["cat_vals = torch.cat(gathered_list)"]
    Concat --> Rank0Check{{"rank == 0?"}}
    Rank0Check -->|Yes| ComputeAvg["compute_metric_avg()"]
    Rank0Check -->|No| ReturnNone["Return (None, None)"]
```

Sources: [valid.py:746-813]()

### Mode 2: Multiprocessing (Multiple GPUs, Non-DDP)

When DDP is not initialized but `len(device_ids) > 1`, validation uses Python multiprocessing with queue-based task distribution.

**Queue-Based Worker Pattern:**

```mermaid
flowchart TD
    Start["run_parallel_validation()"] --> CreateQueue["queue = torch.multiprocessing.Queue()"]
    CreateQueue --> SpawnWorkers["Spawn validate_in_subprocess() for each device"]
    SpawnWorkers --> Populate["queue.put((i, path)) for each mixture"]
    Populate --> Sentinel["queue.put((None, None)) × num_workers"]
    
    subgraph Worker["validate_in_subprocess(proc_id, queue, ...)"]
        Dequeue["current_step, path = queue.get()"] --> CheckSentinel{{"path is None?"}}
        CheckSentinel -->|Yes| Exit["break"]
        CheckSentinel -->|No| ProcessOne["process_audio_files([path])"]
        ProcessOne --> UpdateShared["return_dict[proc_id] += metrics"]
        UpdateShared --> Dequeue
    end
    
    Sentinel -.-> Worker
    Exit --> Join["p.join() for all processes"]
    Join --> MergeResults["Merge return_dict by proc_id"]
```

Sources: [valid.py:590-651](), [valid.py:522-588]()

### Mode 3: Single-Device

When only one device is available, `process_audio_files()` is called directly without parallelization.

Sources: [valid.py:816-831]()

## Dataset Discovery

### get_mixture_paths()

The `get_mixture_paths()` function recursively discovers validation mixture files from one or more root directories.

**Discovery Pattern:**

```mermaid
flowchart TD
    Start["get_mixture_paths(args, verbose, config, extension)"] --> ParsePaths["valid_paths = args.valid_path"]
    ParsePaths --> Iterate["For each root in valid_paths"]
    Iterate --> Rglob["Path(root).rglob('mixture.wav')<br/>+ .rglob('mixture.flac')<br/>+ .rglob(f'mixture.{extension}')"]
    Rglob --> Extend["all_mixtures_path.extend(part)"]
    Extend --> Sort["sorted(all_mixtures_path)"]
    Sort --> Return["Return List[str]"]
```

Sources: [valid.py:29-111]()

The function searches for files named `mixture.wav`, `mixture.flac`, or `mixture.{extension}` in all subdirectories of the specified validation paths. This supports the standard dataset organization where each song has its own directory containing `mixture.ext`, `vocals.ext`, `drums.ext`, etc.

Sources: [valid.py:74-89]()

## Audio Processing Pipeline

### process_audio_files()

The `process_audio_files()` function is the core processing loop that separates sources and computes metrics for a list of mixture files.

**Function Signature:**

```python
def process_audio_files(
    mixture_paths: List[str],
    model: torch.nn.Module,
    args: Any,
    config: ConfigDict,
    device: torch.device,
    verbose: bool = False,
    is_tqdm: bool = True
) -> Dict[str, Dict[str, Union[Dict[str, float], List[float]]]]
```

**Per-File Processing:**

```mermaid
flowchart TD
    Init["Initialize all_metrics structure"] --> Loop["For path in mixture_paths"]
    Loop --> Load["mix, sr = read_audio_transposed(path)"]
    Load --> CheckSR{{"sr != config.audio.sample_rate?"}}
    CheckSR -->|Yes| Resample["librosa.resample()"]
    CheckSR -->|No| CheckNorm{{"config.inference.normalize?"}}
    Resample --> CheckNorm
    CheckNorm -->|Yes| Normalize["mix, norm_params = normalize_audio(mix)"]
    CheckNorm -->|No| Demix["waveforms_orig = demix(config, model, mix, device)"]
    Normalize --> Demix
    Demix --> CheckTTA{{"use_tta?"}}
    CheckTTA -->|Yes| ApplyTTA["waveforms_orig = apply_tta(...)"]
    CheckTTA -->|No| InstrLoop["For instr in instruments"]
    ApplyTTA --> InstrLoop
    InstrLoop --> LoadGT["track, sr1 = read_audio_transposed(folder/instr.ext)"]
    LoadGT --> BackResample["Resample estimates to original sr"]
    BackResample --> Denorm{{"norm_params?"}}
    Denorm -->|Yes| DenormEstimates["denormalize_audio(estimates)"]
    Denorm -->|No| SaveCheck{{"store_dir?"}}
    DenormEstimates --> SaveCheck
    SaveCheck -->|Yes| SaveFiles["sf.write() FLAC/WAV based on peak"]
    SaveCheck -->|No| GetMetrics["track_metrics = get_metrics(...)"]
    SaveFiles --> GetMetrics
    GetMetrics --> UpdateMetrics["update_metrics_and_pbar()"]
    UpdateMetrics --> NextInstr{{"More instruments?"}}
    NextInstr -->|Yes| InstrLoop
    NextInstr -->|No| NextFile{{"More files?"}}
    NextFile -->|Yes| Loop
    NextFile -->|No| ReturnMetrics["Return all_metrics"]
```

Sources: [valid.py:183-382]()

**Key Processing Steps:**

1. **Resampling**: If input sample rate differs from `config.audio.sample_rate`, the mixture is resampled using `librosa.resample()` with `res_type='kaiser_best'`
2. **Normalization**: When `config.inference.normalize` is True, audio is normalized via `normalize_audio()` and parameters are stored for later denormalization
3. **Source Separation**: The `demix()` function from [utils/model_utils.py](utils/model_utils.py) performs chunk-based separation
4. **Test-Time Augmentation**: Optional TTA via `apply_tta()` averages results from channel-reversed and polarity-inverted versions
5. **Metric Computation**: Ground truth is loaded and compared with estimates using `get_metrics()` from [utils/metrics.py](utils/metrics.py)
6. **Output Saving**: When `store_dir` is set, separated stems are saved as FLAC (PCM_16) if peak ≤ 1.0, else WAV (FLOAT)

Sources: [valid.py:271-343]()

## Metrics Collection and Aggregation

### update_metrics_and_pbar()

This function updates the metrics accumulator and optionally displays progress via tqdm. It handles both DDP and non-DDP storage formats.

**Storage Format:**

| Mode | Data Structure |
|------|----------------|
| Non-DDP | `all_metrics[metric][instr]` → `List[float]` |
| DDP | `all_metrics[metric][instr]` → `Dict[path, float]` |

```python
# Non-DDP: append to list
all_metrics[metric_name][instr].append(metric_value)

# DDP: store by path key
all_metrics[metric_name][instr][path] = metric_value
```

Sources: [valid.py:114-181](), [valid.py:164-173]()

### compute_metric_avg()

The `compute_metric_avg()` function computes per-instrument averages and an overall average across all instruments.

**Computation:**

```mermaid
flowchart TD
    Start["compute_metric_avg()"] --> InitSum["metric_sum = {}"]
    InitSum --> InstrLoop["For instr in instruments"]
    InstrLoop --> MetricLoop["For metric_name in all_metrics"]
    MetricLoop --> GetValues["values_obj = all_metrics[metric][instr]"]
    GetValues --> CheckType{{"isinstance(values_obj, dict)?"}}
    CheckType -->|Yes| ExtractDict["vals = list(values_obj.values())"]
    CheckType -->|No| ExtractList["vals = list(values_obj)"]
    ExtractDict --> ComputeStats["mean_val = arr.mean()<br/>std_val = arr.std()"]
    ExtractList --> ComputeStats
    ComputeStats --> LogInstr["Log 'Instr {instr} {metric}: {mean} (Std: {std})'"]
    LogInstr --> AccumSum["metric_sum[metric] += mean_val"]
    AccumSum --> NextMetric{{"More metrics?"}}
    NextMetric -->|Yes| MetricLoop
    NextMetric -->|No| NextInstr{{"More instruments?"}}
    NextInstr -->|Yes| InstrLoop
    NextInstr -->|No| CalcAvg["metric_avg[m] = metric_sum[m] / len(instruments)"]
    CalcAvg --> LogAvg["Log 'Metric avg {metric}: {avg}'"]
    LogAvg --> WriteFile{{"store_dir?"}}
    WriteFile -->|Yes| WriteResults["write_results_in_file(store_dir, logs)"]
    WriteFile -->|No| Return["Return metric_avg"]
    WriteResults --> Return
```

Sources: [valid.py:385-469]()

**Note:** The averaging method sums per-instrument means and divides by the number of instruments, which differs from computing the mean of all individual track scores.

Sources: [valid.py:428-462]()

## Metrics System

### Supported Metrics

The validation system supports nine evaluation metrics implemented in [utils/metrics.py](utils/metrics.py):

| Metric | Function | Description | Range |
|--------|----------|-------------|-------|
| `sdr` | `sdr()` | Signal-to-Distortion Ratio | dB (unbounded) |
| `k_sdr` | `k_sdr()` | Bounded SDR using log scaling with K=10 | 0-100 |
| `si_sdr` | `si_sdr()` | Scale-Invariant SDR | dB (unbounded) |
| `l1_freq` | `L1Freq_metric()` | L1 loss on STFT magnitude | 0-100 (inverted) |
| `log_wmse` | `LogWMSE_metric()` | Logarithmic Weighted MSE | Metric value |
| `aura_stft` | `AuraSTFT_metric()` | Auraloss STFT loss | 0-100 (inverted) |
| `aura_mrstft` | `AuraMRSTFT_metric()` | Multi-resolution STFT loss | 0-100 (inverted) |
| `bleedless` | `bleed_full()` | Measures spectral bleed | 0-100 |
| `fullness` | `bleed_full()` | Measures spectral fullness | 0-100 |

Sources: [utils/metrics.py:1-430]()

### get_metrics()

The `get_metrics()` function computes requested metrics by comparing estimated sources with ground truth references.

**Function Signature:**

```python
def get_metrics(
    metrics: List[str],
    reference: np.ndarray,  # Shape: (channels, samples)
    estimate: np.ndarray,   # Shape: (channels, samples)
    mix: np.ndarray,        # Shape: (channels, samples)
    device: str = 'cpu',
    k: float = 10
) -> Dict[str, float]
```

Sources: [utils/metrics.py:359-429]()

**Metric Computation Flow:**

```mermaid
flowchart TD
    GetMetrics["get_metrics(metrics, reference, estimate, mix)"] --> AlignLength["Trim all to min_length"]
    AlignLength --> CheckSDR{{"'sdr' or 'k_sdr' in metrics?"}}
    CheckSDR -->|Yes| ComputeSDR["sdr_val = sdr(references, estimates)<br/>k_sdr_val = k_sdr(sdr_val, k)"]
    CheckSDR -->|No| CheckSISDR{{"'si_sdr' in metrics?"}}
    ComputeSDR --> CheckSISDR
    CheckSISDR -->|Yes| ComputeSISDR["si_sdr(reference, estimate)"]
    CheckSISDR -->|No| CheckL1{{"'l1_freq' in metrics?"}}
    ComputeSISDR --> CheckL1
    CheckL1 -->|Yes| ComputeL1["L1Freq_metric(reference, estimate, device)"]
    CheckL1 -->|No| CheckLogWMSE{{"'log_wmse' in metrics?"}}
    ComputeL1 --> CheckLogWMSE
    CheckLogWMSE -->|Yes| ComputeLogWMSE["LogWMSE_metric(reference, estimate, mix, device)"]
    CheckLogWMSE -->|No| CheckAuraSTFT{{"'aura_stft' in metrics?"}}
    ComputeLogWMSE --> CheckAuraSTFT
    CheckAuraSTFT -->|Yes| ComputeAuraSTFT["AuraSTFT_metric(reference, estimate, device)"]
    CheckAuraSTFT -->|No| CheckBleed{{"'bleedless' or 'fullness' in metrics?"}}
    ComputeAuraSTFT --> CheckBleed
    CheckBleed -->|Yes| ComputeBleed["bleedless, fullness = bleed_full(...)"]
    CheckBleed -->|No| ReturnResult["Return result dict"]
    ComputeBleed --> ReturnResult
```

Sources: [utils/metrics.py:394-429]()

The `k` parameter (default 10) controls the bounded SDR calculation: `k_sdr = 100 * log(1 + sdr + k) / log(1 + 2k)`, which maps SDR values in [-k, k] to [0, 100].

Sources: [utils/metrics.py:37-40](), [valid.py:346-354]()

## Command-Line Usage

### Standalone Validation Script

The `check_validation()` function provides a command-line entry point for validating models outside of training.

**Basic Usage:**

```bash
python valid.py \
  --model_type bs_roformer \
  --config_path configs/config_bs_roformer.yaml \
  --start_check_point results/model_bs_roformer_ep_100_sdr_9.85.ckpt \
  --valid_path datasets/MUSDB18-HQ/test \
  --metrics sdr si_sdr \
  --device_ids 0
```

Sources: [valid.py:834-867]()

### Key Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--model_type` | str | Model architecture identifier |
| `--config_path` | str | Path to YAML configuration file |
| `--start_check_point` | str | Path to model checkpoint (.ckpt) |
| `--valid_path` | str or list | Validation dataset root(s) |
| `--metrics` | list | Metrics to compute (default: ['sdr']) |
| `--store_dir` | str | Optional output directory for stems |
| `--device_ids` | list | GPU device IDs for parallelization |
| `--use_tta` | flag | Enable test-time augmentation |
| `--extension` | str | Audio file extension (default: 'wav') |
| `--lora_checkpoint_peft` | str | Optional PEFT LoRA checkpoint path |

Sources: [utils/settings.py](utils/settings.py) (`parse_args_valid()`)

### Multi-GPU Execution

```bash
# Multi-GPU via multiprocessing (non-DDP)
python valid.py \
  --model_type mel_band_roformer \
  --config_path configs/config_mel_band_roformer.yaml \
  --start_check_point model.ckpt \
  --valid_path datasets/validation \
  --device_ids 0 1 2 3 \
  --metrics sdr si_sdr l1_freq
```

When `len(device_ids) > 1`, the system automatically uses multiprocessing mode with queue-based task distribution across GPUs.

Sources: [valid.py:818-831](), [valid.py:854-863]()

## Output and Logging

### Console Output

During validation, progress information is displayed differently based on execution mode:

**Single-device verbose mode:**
```
Total mixtures: 50
Overlap: 4 Batch size: 4
Song: /path/to/song Shape: (2, 441000)
Instr: vocals
Metric sdr         value: 9.8456
Metric si_sdr      value: 9.1234
Time for song: 3.42 sec
...
Instr vocals sdr: 9.8234 (Std: 0.4521)
Instr drums sdr: 8.9123 (Std: 0.3876)
Metric avg sdr       : 9.3679
Elapsed time: 172.34 sec
```

Sources: [valid.py:282-464]()

**Multi-GPU with progress bar:**
```
100%|████████| 50/50 [02:45<00:00,  3.31s/it, sdr_vocals=9.85, si_sdr_vocals=9.12]
```

Sources: [valid.py:562-584]()

### File Output

When `--store_dir` is specified, validation creates:

1. **Separated stems**: One file per instrument per mixture
   - Format: FLAC (PCM_16) if peak ≤ 1.0, else WAV (FLOAT)
   - Naming: `{basename}_{instrument}.{flac|wav}`

2. **results.txt**: Text log with all computed metrics
   - Per-instrument mean and standard deviation
   - Overall averages
   - Runtime statistics

Sources: [valid.py:330-343](), [valid.py:466-468]()

### Optional Spectrogram Visualization

When `--draw_spectro <duration>` is set, mel spectrograms are generated using `draw_2_mel_spectrogram()`:

```python
draw_2_mel_spectrogram(
    estimates.T,  # Predicted audio
    track.T,      # Ground truth
    sr,
    draw_spec,    # Duration in seconds
    base          # Output path prefix
)
```

This creates side-by-side mel spectrogram comparison images.

Sources: [valid.py:342-343]()

## LoRA Support

The validation system supports loading PEFT (Parameter-Efficient Fine-Tuning) LoRA checkpoints via the `--lora_checkpoint_peft` argument.

**LoRA Loading Flow:**

```mermaid
flowchart TD
    LoadModel["model, config = get_model_from_config()"] --> LoadCkpt["load_start_checkpoint(model, checkpoint)"]
    LoadCkpt --> CheckLoRA{{"lora_checkpoint_peft?"}}
    CheckLoRA -->|Yes| LoadPEFT["from peft import PeftModel<br/>model = PeftModel.from_pretrained()"]
    CheckLoRA -->|No| ValidateBase["Validate base model"]
    LoadPEFT --> Merge["model = model.merge_and_unload()"]
    Merge --> ValidateMerged["Validate merged model"]
```

Sources: [valid.py:847-850]()

**Example:**

```bash
python valid.py \
  --model_type bs_roformer \
  --config_path configs/config.yaml \
  --start_check_point base_model.ckpt \
  --lora_checkpoint_peft lora_weights/ \
  --valid_path datasets/test
```

The `merge_and_unload()` call merges LoRA adapters into the base model weights for efficient inference.

Sources: [valid.py:847-850]()

## Usage Examples

### Basic Validation

To validate a model with default settings:

```bash
python valid.py --model_type mdx23c \
  --config_path configs/config_mdx23c.yaml \
  --start_check_point weights/mdx23c_model.ckpt \
  --valid_path datasets/validation_data \
  --metrics sdr si_sdr
```

### Advanced Validation with Output Saving

To perform validation with multiple metrics and save the separated stems and spectrograms:

```bash
python valid.py --model_type bs_roformer \
  --config_path configs/config_bs_roformer.yaml \
  --start_check_point weights/bs_roformer_model.ckpt \
  --valid_path datasets/validation_data \
  --store_dir validation_results \
  --draw_spectro 5.0 \
  --metrics sdr si_sdr l1_freq neg_log_wmse aura_stft \
  --use_tta
```

### Multi-GPU Validation

To accelerate validation using multiple GPUs:

```bash
python valid.py --model_type htdemucs \
  --config_path configs/config_htdemucs.yaml \
  --start_check_point weights/htdemucs_model.ckpt \
  --valid_path datasets/validation_data \
  --device_ids 0 1 2 3 \
  --metrics sdr
```

### Validation with LoRA

To validate a model with LoRA weights:

```bash
python valid.py --model_type scnet \
  --config_path configs/config_scnet.yaml \
  --start_check_point weights/scnet_model.ckpt \
  --lora_checkpoint weights/lora_scnet.ckpt \
  --valid_path datasets/validation_data \
  --metrics sdr si_sdr
```

Sources: [docs/LoRA.md:78-87]()

## Conclusion

The Validation Pipeline is a comprehensive system for evaluating music source separation models. It offers flexibility in model architecture, metrics, and processing options, making it a powerful tool for assessing model performance. The pipeline's modular design and support for features like test-time augmentation and multi-GPU processing make it suitable for both research and production environments.

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/metrics.py](utils/metrics.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



## Overview

The Inference System processes audio files through trained source separation models to extract individual instrument stems. The system is implemented in [inference.py]() and supports batch processing, chunk-based demixing, test-time augmentation, and flexible output formatting. The core separation logic resides in the `demix()` function in [utils/model_utils.py:18-168]().

## System Architecture

### Entry Points and Control Flow

```mermaid
flowchart TD
    CLI[Command Line] --> proc_folder["proc_folder()"]
    GUI[gui-wx.py] --> proc_folder
    
    proc_folder --> parse_args["parse_args_inference()"]
    proc_folder --> get_model["get_model_from_config()"]
    proc_folder --> load_checkpoint["load_start_checkpoint()"]
    
    load_checkpoint --> run_folder["run_folder()"]
    
    run_folder --> scan["glob.glob() recursive scan"]
    scan --> loop["For each audio file"]
    
    loop --> librosa_load["librosa.load()"]
    librosa_load --> normalize["normalize_audio() (optional)"]
    normalize --> demix["demix()"]
    demix --> apply_tta["apply_tta() (optional)"]
    apply_tta --> extract_inst["Extract instrumental (optional)"]
    extract_inst --> save["sf.write()"]
    save --> draw_spec["draw_spectrogram() (optional)"]
```

The inference system has two primary entry points:
- **CLI**: `proc_folder(None)` called from `__main__` [inference.py:228-229]()
- **GUI**: `proc_folder(dict_args)` called from wxPython interface

Sources: [inference.py:192-229](), [inference.py:29-179]()

## Core Components

### Argument Parsing and Configuration

The `parse_args_inference()` function in [utils/settings.py]() processes command-line arguments and configuration files. Arguments can be passed as command-line strings or as a dictionary for programmatic invocation.

**Key Arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `model_type` | str | required | Model architecture identifier (e.g., 'bs_roformer', 'htdemucs') |
| `config_path` | str | required | Path to YAML configuration file |
| `start_check_point` | str | required | Path to model checkpoint (.ckpt or .pth) |
| `input_folder` | str | required | Directory containing audio files to process |
| `store_dir` | str | required | Output directory for separated stems |
| `device_ids` | list/int | [0] | GPU device IDs for inference |
| `force_cpu` | bool | False | Force CPU inference even if CUDA available |
| `use_tta` | bool | False | Enable test-time augmentation |
| `extract_instrumental` | bool | False | Generate instrumental track (mixture - vocals) |
| `disable_detailed_pbar` | bool | False | Disable detailed progress bar in demix |
| `pcm_type` | str | 'PCM_16' | PCM format for FLAC output |
| `draw_spectro` | float | 0 | If > 0, generate spectrogram images |
| `filename_template` | str | '{file_name}/{instr}' | Output filename pattern |

Sources: [inference.py:192-203](), [utils/settings.py]()

### Model Loading and Device Placement

**Model Instantiation:**

```mermaid
flowchart TD
    get_model["get_model_from_config(model_type, config_path)"] --> load_config["Load YAML config"]
    load_config --> factory["Model factory instantiation"]
    factory --> model_instance["Model instance (random weights)"]
    
    checkpoint["torch.load(start_check_point)"] --> load_start["load_start_checkpoint(args, model, checkpoint, type_='inference')"]
    
    load_start --> strict_check{"Checkpoint format"}
    strict_check -->|"htdemucs/apollo"| extract_state["Extract from checkpoint['state'] or ['state_dict']"]
    strict_check -->|"standard"| direct_load["Direct load_state_dict()"]
    
    extract_state --> state_dict["Model with loaded weights"]
    direct_load --> state_dict
    
    state_dict --> lora_check{"LoRA checkpoint?"}
    lora_check -->|"Yes"| load_lora["load_lora_weights()"]
    lora_check -->|"No"| device_placement
    load_lora --> device_placement["Move to device"]
    
    device_placement --> multi_gpu{"len(device_ids) > 1?"}
    multi_gpu -->|"Yes"| data_parallel["nn.DataParallel(model, device_ids)"]
    multi_gpu -->|"No"| single_device["model.to(device)"]
    
    data_parallel --> ready["Model ready for inference"]
    single_device --> ready
```

The system supports three device modes:
- **CUDA**: `f'cuda:{device_ids[0]}'` if `torch.cuda.is_available()`
- **MPS**: `"mps"` for Apple Silicon (if available)
- **CPU**: `"cpu"` as fallback or when `force_cpu=True`

For multi-GPU inference with `len(device_ids) > 1`, the model is wrapped with `nn.DataParallel` [inference.py:217-219]().

Sources: [inference.py:194-223](), [utils/model_utils.py:551-608](), [utils/model_utils.py:507-528]()

## Audio Processing Pipeline

### File Discovery and Loading

The `run_folder()` function [inference.py:29-178]() performs recursive file discovery and processes each audio file:

1. **File Discovery**: `glob.glob(os.path.join(args.input_folder, "**/*.*"), recursive=True)` [inference.py:57-60]()
2. **Audio Loading**: `librosa.load(path, sr=sample_rate, mono=False)` [inference.py:87]()
3. **Channel Handling**: Mono audio is duplicated to stereo if `config.audio.num_channels == 2` [inference.py:94-99]()

The system preserves relative directory structure from input to output folders.

### Per-File Processing Workflow

```mermaid
flowchart TD
    load["librosa.load(path, sr=sample_rate, mono=False)"] --> mono_check{"Mono audio?"}
    mono_check -->|"Yes + num_channels==2"| duplicate["np.concatenate([mix, mix])"]
    mono_check -->|"No"| copy["mix_orig = mix.copy()"]
    duplicate --> copy
    
    copy --> norm_check{"config.inference.normalize?"}
    norm_check -->|"True"| normalize["mix, norm_params = normalize_audio(mix)"]
    norm_check -->|"False"| demix
    normalize --> demix["waveforms_orig = demix(config, model, mix, device, model_type, pbar)"]
    
    demix --> tta_check{"args.use_tta?"}
    tta_check -->|"True"| tta["waveforms_orig = apply_tta(...)"]
    tta_check -->|"False"| inst_check
    tta --> inst_check{"args.extract_instrumental?"}
    
    inst_check -->|"True"| calc_inst["waveforms_orig['instrumental'] = mix_orig - waveforms_orig['vocals']"]
    inst_check -->|"False"| save_loop
    calc_inst --> save_loop["For each instrument in instruments:"]
    
    save_loop --> denorm_check{"Was normalized?"}
    denorm_check -->|"True"| denorm["estimates = denormalize_audio(estimates, norm_params)"]
    denorm_check -->|"False"| format_check
    denorm --> format_check{"peak <= 1.0 AND pcm_type != 'FLOAT'?"}
    
    format_check -->|"True"| flac["codec = 'flac'"]
    format_check -->|"False"| wav["codec = 'wav'"]
    
    flac --> format_fname
    wav --> format_fname["format_filename(filename_template, ...)"]
    format_fname --> write["sf.write(output_path, estimates.T, sr, subtype=pcm_type)"]
    
    write --> spectro_check{"args.draw_spectro > 0?"}
    spectro_check -->|"True"| draw["draw_spectrogram(estimates.T, sr, ...)"]
    spectro_check -->|"False"| next
    draw --> next["Next file"]
```

Sources: [inference.py:79-176](), [utils/audio_utils.py]()

## The `demix()` Function

The `demix()` function [utils/model_utils.py:18-168]() is the core inference engine. It performs chunk-based processing with overlap-add reconstruction to avoid boundary artifacts.

### Processing Mode Selection

```mermaid
flowchart LR
    model_type{"model_type"}
    model_type -->|"htdemucs"| demucs_mode["mode = 'demucs'"]
    model_type -->|"all others"| generic_mode["mode = 'generic'"]
    
    demucs_mode --> demucs_params["chunk_size = samplerate * segment<br>num_overlap from config<br>step = chunk_size // num_overlap"]
    
    generic_mode --> generic_params["chunk_size from config.inference or config.audio<br>fade_size = chunk_size // 10<br>step = chunk_size // num_overlap<br>border = chunk_size - step"]
    
    generic_params --> padding["Add reflection padding: border samples on each side"]
```

**Mode Differences:**
- **Demucs mode**: Uses time-domain processing with simpler chunking [utils/model_utils.py:61-65]()
- **Generic mode**: Applies windowing with fade-in/fade-out and reflection padding [utils/model_utils.py:66-81]()

Sources: [utils/model_utils.py:56-82]()

### Chunk-Based Processing with Overlap-Add

```mermaid
flowchart TD
    init["Initialize result and counter tensors:<br>shape = (num_instruments, channels, time)"] --> loop_start["i = 0"]
    
    loop_start --> batch_loop{"i < mix.shape[1]?"}
    batch_loop -->|"No"| normalize_result
    batch_loop -->|"Yes"| extract["part = mix[:, i:i+chunk_size].to(device)"]
    
    extract --> pad_check{"chunk_len > chunk_size // 2?"}
    pad_check -->|"Yes (generic mode)"| reflect_pad["pad with mode='reflect'"]
    pad_check -->|"No"| constant_pad["pad with mode='constant', value=0"]
    
    reflect_pad --> batch_append
    constant_pad --> batch_append["batch_data.append(part)<br>batch_locations.append((i, chunk_len))"]
    
    batch_append --> increment["i += step"]
    increment --> batch_full{"len(batch_data) >= batch_size OR i >= mix.shape[1]?"}
    
    batch_full -->|"No"| batch_loop
    batch_full -->|"Yes"| stack["arr = torch.stack(batch_data, dim=0)"]
    
    stack --> inference["x = model(arr)"]
    inference --> apply_window{"mode == 'generic'?"}
    
    apply_window -->|"Yes"| create_window["window = _getWindowingArray(chunk_size, fade_size)"]
    apply_window -->|"No"| accumulate
    
    create_window --> edge_check{"First or last chunk?"}
    edge_check -->|"First"| no_fadein["window[:fade_size] = 1"]
    edge_check -->|"Last"| no_fadeout["window[-fade_size:] = 1"]
    edge_check -->|"Middle"| accumulate
    
    no_fadein --> accumulate
    no_fadeout --> accumulate["For each batch location:<br>result[..., start:start+seg_len] += x[j, ..., :seg_len] * window[..., :seg_len]<br>counter[..., start:start+seg_len] += window[..., :seg_len]"]
    
    accumulate --> clear["batch_data.clear()<br>batch_locations.clear()"]
    clear --> batch_loop
    
    normalize_result["estimated_sources = result / counter<br>np.nan_to_num(estimated_sources)"] --> remove_padding{"mode == 'generic' AND border > 0?"}
    
    remove_padding -->|"Yes"| trim["estimated_sources = estimated_sources[..., border:-border]"]
    remove_padding -->|"No"| return_dict
    trim --> return_dict["Return dict mapping instruments to waveforms"]
```

**Key Features:**
- **Batching**: Processes multiple chunks simultaneously for GPU efficiency [utils/model_utils.py:83-119]()
- **Windowing**: Linear fade-in/fade-out prevents clicks at chunk boundaries [utils/model_utils.py:124-128]()
- **Overlap-Add**: Weighted averaging combines overlapping regions [utils/model_utils.py:130-136]()
- **AMP Support**: Uses `torch.cuda.amp.autocast` for mixed precision [utils/model_utils.py:85-87]()

Sources: [utils/model_utils.py:18-168](), [utils/model_utils.py:379-411]()

## Test-Time Augmentation (TTA)

The `apply_tta()` function [utils/model_utils.py:332-376]() improves separation quality by processing augmented versions of the input and averaging results.

### TTA Processing Pipeline

```mermaid
flowchart TD
    original["waveforms_orig = demix(config, model, mix, device, model_type)"] --> create_aug["Create augmentation list"]
    
    create_aug --> aug1["Augmentation 1: mix[::-1].copy()<br>(Channel reversal)"]
    create_aug --> aug2["Augmentation 2: -1.0 * mix.copy()<br>(Polarity inversion)"]
    
    aug1 --> demix1["waveforms1 = demix(config, model, mix[::-1], device, model_type)"]
    aug2 --> demix2["waveforms2 = demix(config, model, -mix, device, model_type)"]
    
    demix1 --> reverse["For each instrument:<br>waveforms_orig[el] += waveforms1[el][::-1].copy()"]
    demix2 --> negate["For each instrument:<br>waveforms_orig[el] -= waveforms2[el]"]
    
    reverse --> average
    negate --> average["For each instrument:<br>waveforms_orig[el] /= 3"]
    
    average --> return["Return averaged waveforms"]
```

**TTA Strategy:**
1. Process original mixture → get `waveforms_orig`
2. Process channel-reversed mixture → reverse output channels back → add to `waveforms_orig`
3. Process polarity-inverted mixture → negate output → add to `waveforms_orig`
4. Divide by 3 to average

**Performance Impact:**
- Increases processing time by 3x (3 forward passes per file)
- Typically improves SDR by 0.2-0.5 dB
- Most effective for vocals and drums

Sources: [utils/model_utils.py:332-376](), [inference.py:119-127]()

## Output Generation

### Filename Templating

The `format_filename()` function [inference.py:180-190]() generates output paths from templates with variable substitution:

**Template Variables:**
- `{instr}`: Instrument name (e.g., 'vocals', 'drums')
- `{file_name}`: Input filename without extension
- `{dir_name}`: Relative directory from input folder
- `{model_type}`: Model architecture identifier
- `{model}`: Checkpoint filename (stem)
- `{start_time}`: Unix timestamp when inference started

**Example:**
- Template: `"{dir_name}/{file_name}/{instr}"`
- Input: `input_folder/subdir/song.wav`
- Output: `store_dir/subdir/song/vocals.flac`

Sources: [inference.py:180-190](), [inference.py:153-169]()

### Codec Selection and Format

The system automatically selects output format based on audio characteristics:

```mermaid
flowchart LR
    check_peak["peak = float(np.abs(estimates).max())"] --> peak_test{"peak <= 1.0 AND pcm_type != 'FLOAT'?"}
    
    peak_test -->|"True"| flac["codec = 'flac'<br>subtype = pcm_type (PCM_16 or PCM_24)"]
    peak_test -->|"False"| wav["codec = 'wav'<br>subtype = pcm_type (FLOAT by default)"]
    
    flac --> write["sf.write(output_path, estimates.T, sr, subtype=subtype)"]
    wav --> write
```

**Codec Logic:**
- **FLAC**: Used when audio peak ≤ 1.0 and `pcm_type != 'FLOAT'` [inference.py:144-148]()
  - Lossless compression saves disk space (~40-60% reduction)
  - Default subtype: `PCM_16` (can be set to `PCM_24`)
- **WAV**: Used when audio exceeds ±1.0 or `pcm_type == 'FLOAT'`
  - Prevents clipping by using float format
  - No compression

Sources: [inference.py:144-170]()

### Optional Features

**Instrumental Extraction:**
Generates instrumental track by subtracting primary instrument (usually vocals) from original mixture:
```python
instr = 'vocals' if 'vocals' in instruments else instruments[0]
waveforms_orig['instrumental'] = mix_orig - waveforms_orig[instr]
```
[inference.py:130-134]()

**Spectrogram Visualization:**
When `draw_spectro > 0`, generates mel-spectrogram images for visual inspection using `draw_spectrogram()` from [utils/audio_utils.py]().

Sources: [inference.py:130-134](), [inference.py:172-176]()

## Multi-GPU Inference

For multi-GPU inference, pass multiple device IDs to `--device_ids`:

```bash
python inference.py --model_type bs_roformer --config_path configs/config_bs_roformer.yaml \
    --start_check_point model.ckpt --input_folder input/ --store_dir output/ \
    --device_ids 0 1 2 3
```

The model is wrapped with `nn.DataParallel(model, device_ids=device_ids)` [inference.py:217-219](), which:
- Replicates the model on each specified GPU
- Splits batch dimensions across GPUs
- Automatically gathers results

**Performance Considerations:**
- Most effective with large `batch_size` in `config.inference.batch_size`
- Speedup is sublinear due to communication overhead
- Single GPU is often sufficient for inference unless processing large batches

Sources: [inference.py:217-219]()

## Ensembling

The `ensemble.py` script (not detailed here) combines outputs from multiple models to improve separation quality. It supports:
- **Simple averaging**: Mean of waveforms from different models
- **Weighted averaging**: Models weighted by validation performance
- **Median ensembling**: More robust to outliers

Typical ensemble workflow:
1. Run inference with multiple models, saving to separate directories
2. Use `ensemble.py` to combine results
3. Ensemble typically improves SDR by 0.5-1.5 dB over best single model

Sources: [ensemble.py]()

## Usage Examples

### Basic Inference

```bash
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point results/model_bs_roformer_ep_30_sdr_10.1234.ckpt \
    --input_folder /path/to/audio/files \
    --store_dir /path/to/output
```

### Advanced Options

```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer.yaml \
    --start_check_point model.ckpt \
    --input_folder input/ \
    --store_dir output/ \
    --use_tta \
    --extract_instrumental \
    --pcm_type PCM_24 \
    --device_ids 0 1 \
    --filename_template "{dir_name}/{model}/{instr}/{file_name}"
```

### Programmatic Usage

```python
from inference import proc_folder

args = {
    'model_type': 'htdemucs',
    'config_path': 'configs/config_htdemucs.yaml',
    'start_check_point': 'htdemucs_model.pth',
    'input_folder': 'test_audio/',
    'store_dir': 'separated/',
    'use_tta': True,
    'force_cpu': False,
    'device_ids': [0]
}

proc_folder(args)
```

Sources: [inference.py:192-229]()

## Key Configuration Parameters

The inference pipeline's behavior is controlled by both command-line arguments and the model configuration file:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_type` | string | Type of model architecture to use |
| `config_path` | string | Path to model configuration file |
| `start_check_point` | string | Path to model weights |
| `input_folder` | string | Directory containing audio files to process |
| `store_dir` | string | Directory to save separated stems |
| `use_tta` | boolean | Enable test-time augmentation for better quality |
| `extract_instrumental` | boolean | Generate instrumental track by subtracting vocals |
| `draw_spectro` | float | If > 0, generate spectrograms (value = duration in seconds) |
| `flac_file` | boolean | Save as FLAC instead of WAV |
| `pcm_type` | string | PCM type for FLAC files ('PCM_16' or 'PCM_24') |

Sources: [inference.py:122-164]()

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/changes.md](docs/changes.md)
- [docs/dataset_types.md](docs/dataset_types.md)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)

</details>



The Dataset System handles loading, preprocessing, and augmenting audio data for training music source separation models. This system provides flexible support for diverse dataset organizations through 7 different dataset types, efficient metadata caching, chunk-based loading strategies, and an extensive augmentation pipeline.

## System Overview

The dataset system is organized around three main components:

1. **Data Loading Infrastructure** - The `MSSDataset` class and `prepare_data` function handle dataset initialization, metadata collection, and batch creation
2. **Dataset Type Handlers** - Seven different loading strategies accommodate various data organization schemes
3. **Processing Pipeline** - Audio loading, normalization, augmentation, and batch assembly

### High-Level Data Flow

```mermaid
flowchart TB
    Entry["prepare_data()"] --> InitCheck{"DDP<br>Initialized?"}
    InitCheck -->|"Yes"| DDPDataset["MSSDataset with<br>DistributedSampler"]
    InitCheck -->|"No"| RegularDataset["MSSDataset with<br>regular DataLoader"]
    
    DDPDataset --> MSSInit["MSSDataset.__init__()"]
    RegularDataset --> MSSInit
    
    MSSInit --> MetaLoad["get_metadata()"]
    MetaLoad --> MetaCache["metadata_<type>.pkl"]
    
    MetaLoad --> TypeCheck{"Dataset<br>Type?"}
    TypeCheck -->|"5,4,6 with chunks"| ChunkInit["_initialize_chunks_metadata()"]
    TypeCheck -->|"7"| ClassBalance["_build_class_to_tracks()"]
    TypeCheck -->|"1,2,3"| Ready
    
    ChunkInit --> ChunkCache["metadata_<type>_chunks.pkl"]
    ClassBalance --> ClassCache["class_to_tracks_cache.json"]
    
    ChunkCache --> Ready["Dataset Ready"]
    ClassCache --> Ready
    MetaCache --> Ready
    
    Ready --> GetItem["__getitem__(index)"]
    GetItem --> LoadAudio["Load audio chunks"]
    LoadAudio --> Augment["Apply augmentations"]
    Augment --> BatchOut["Return (stems, mix)"]
```

Sources: [utils/dataset.py:30-97](), [utils/dataset.py:179-226](), [utils/dataset.py:687-819]()

## Dataset Types

The system supports 7 dataset organization types, each optimized for different data layouts and training strategies:

| Type | Name | Description | Use Case |
|------|------|-------------|----------|
| 1 | MUSDB | Song folders containing stem files | Standard MUSDB18 structure |
| 2 | Stems | Instrument folders with audio files | Custom stem collections |
| 3 | CSV | Metadata-driven file list | Distributed file locations |
| 4 | Aligned | Aligned loading from song folders | Position-synchronized training |
| 5 | Precomputed | Pre-chunked with 50% overlap | Fast iteration with chunk filtering |
| 6 | Explicit Mixture | Aligned with mixture.wav files | Teacher-student / distillation training |
| 7 | Class-Balanced | Balanced sampling of rare instruments | Multi-instrument datasets with imbalance |

For detailed specifications of each dataset type, see [Dataset Types](#7.1).

Sources: [docs/dataset_types.md:1-153](), [utils/dataset.py:206-226]()

## MSSDataset Class

The `MSSDataset` class is the core PyTorch Dataset implementation that orchestrates all data loading operations. It dispatches to different loading methods based on the configured dataset type.

### MSSDataset Class Structure

```mermaid
classDiagram
    class MSSDataset {
        -config: ConfigDict
        -data_path: str | list
        -dataset_type: int
        -metadata: dict | list
        -chunk_size: int
        -min_mean_abs: float
        -aug: bool
        +__init__(config, data_path, metadata_path, dataset_type, batch_size, verbose)
        +__len__()
        +__getitem__(index)
        +get_metadata()
        +read_from_metadata_cache(track_paths, instr)
        +load_source(metadata, instr)
        +load_random_mix()
        +load_aligned_data()
        +load_class_balanced_aligned()
        +_load_chunk_by_offset(track_path, offset)
        +_initialize_chunks_metadata()
        +_build_class_to_tracks()
        +augm_data(source, instr)
    }
    
    class DataLoader {
        +batch_size
        +num_workers
        +pin_memory
    }
    
    class DistributedSampler {
        +num_replicas
        +rank
        +shuffle
    }
    
    MSSDataset --> DataLoader: "wrapped by"
    MSSDataset --> DistributedSampler: "used in DDP"
    MSSDataset --> load_chunk: "uses"
    MSSDataset --> process_chunk_worker: "multiprocessing"
```

Sources: [utils/dataset.py:178-469]()

### Initialization Parameters

The `MSSDataset.__init__` method accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | ConfigDict/OmegaConf | Full configuration including audio, training, and augmentation settings |
| `data_path` | str or list[str] | Path(s) to dataset root directory |
| `metadata_path` | str | Path to metadata cache file (e.g., `metadata_1.pkl`) |
| `dataset_type` | int | Dataset type (1-7) |
| `batch_size` | int | Batch size (optional, defaults to config value) |
| `verbose` | bool | Enable progress output |

The initialization process:
1. Stores configuration parameters
2. Checks for augmentation settings in config
3. Calls `get_metadata()` to load or build metadata cache
4. For types 5, 4 (with chunks), and 6: initializes chunk precomputation via `_initialize_chunks_metadata()`
5. For type 7: builds class-to-tracks mapping via `_build_class_to_tracks()`

Sources: [utils/dataset.py:179-226]()

## Data Loading Pipeline

The data loading pipeline is invoked via `__getitem__` and dispatches to different loading methods based on dataset type:

### __getitem__ Dispatch Logic

```mermaid
flowchart TB
    GetItem["__getitem__(index)"] --> TypeSwitch{"dataset_type?"}
    
    TypeSwitch -->|"7"| Type7["load_class_balanced_aligned()"]
    TypeSwitch -->|"5"| Type5["chunks_metadata[index]<br>_load_chunk_by_offset()"]
    TypeSwitch -->|"1, 2, 3"| Type123["load_random_mix()"]
    TypeSwitch -->|"4 or 6"| Type46Check{"do_chunks?"}
    
    Type46Check -->|"Yes"| Type46Chunk["Random from chunks_metadata<br>_load_chunk_by_offset()"]
    Type46Check -->|"No"| Type46Align["load_aligned_data()"]
    
    Type7 --> LoadComplete["Audio loaded"]
    Type5 --> LoadComplete
    Type123 --> LoadComplete
    Type46Chunk --> LoadComplete
    Type46Align --> LoadComplete
    
    LoadComplete --> AugCheck{"aug enabled?"}
    AugCheck -->|"Yes"| Loudness["Apply loudness scaling<br>per-stem random uniform"]
    AugCheck -->|"No"| MixCalc
    
    Loudness --> MixCalc{"Type 6 or 7?"}
    MixCalc -->|"Yes"| MixPre["mix already loaded"]
    MixCalc -->|"No"| MixSum["mix = res.sum(0)"]
    
    MixPre --> MP3Check{"mp3_compression_<br>on_mixture?"}
    MixSum --> MP3Check
    
    MP3Check -->|"Yes"| MP3["Apply AU.Mp3Compression"]
    MP3Check -->|"No"| TargetCheck
    
    MP3 --> TargetCheck{"target_instrument<br>specified?"}
    TargetCheck -->|"Yes"| ReturnSingle["Return (res[index], mix)"]
    TargetCheck -->|"No"| ReturnAll["Return (res, mix)"]
```

Sources: [utils/dataset.py:233-289]()

## Metadata and Caching System

The dataset system implements sophisticated caching to avoid repeated file I/O operations during training.

### Metadata Collection Process

The `get_metadata()` method collects track paths and lengths, using multiprocessing for parallel file scanning:

```mermaid
flowchart TB
    Start["get_metadata()"] --> TypeCheck{"dataset_type?"}
    
    TypeCheck -->|"1,4,5,6,7"| ScanFolders["Scan data_path for<br>song folders"]
    TypeCheck -->|"2"| ScanStems["Scan data_path/<instrument><br>for audio files"]
    TypeCheck -->|"3"| ReadCSV["Read CSV file(s)<br>with instrum,path columns"]
    
    ScanFolders --> CacheCheck1["read_from_metadata_cache()"]
    ScanStems --> CacheCheck2["read_from_metadata_cache()"]
    ReadCSV --> CacheCheck3["read_from_metadata_cache()"]
    
    CacheCheck1 --> NewTracks1["Remaining uncached tracks"]
    CacheCheck2 --> NewTracks2["Remaining uncached tracks"]
    CacheCheck3 --> NewTracks3["Remaining uncached tracks"]
    
    NewTracks1 --> MPCheck{"read_metadata_procs<br>> 1?"}
    NewTracks2 --> MPCheck
    NewTracks3 --> MPCheck
    
    MPCheck -->|"Yes"| Parallel["ThreadPoolExecutor/<br>multiprocessing.Pool"]
    MPCheck -->|"No"| Sequential["Sequential loop"]
    
    Parallel --> GetLength["get_track_set_length() or<br>get_track_length()"]
    Sequential --> GetLength
    
    GetLength --> Combine["Combine with cached metadata"]
    Combine --> Save["pickle.dump to<br>metadata_<type>.pkl"]
    Save --> Return["Return metadata"]
```

Sources: [utils/dataset.py:687-819](), [utils/dataset.py:119-147]()

### Chunk Precomputation

For dataset types 4, 5, and 6, the system can precompute valid chunks with configurable loudness filtering:

**Type 5 (Precomputed Chunks):** All tracks are split into overlapping chunks with 50% overlap. The system processes tracks in parallel using `multiprocessing.Pool` with `process_chunk_worker`, filtering out chunks below the `min_mean_abs` threshold.

**Type 4/6 with `precompute_chunks=True`:** A fixed number of random chunks are sampled and validated. This creates a deterministic training set of known-good chunks.

The chunk metadata is cached to `metadata_<type>_chunks.pkl` with configuration validation to ensure cache invalidation when chunk_size, min_mean_abs, or instruments change.

Sources: [utils/dataset.py:471-660]()

### Audio Chunk Loading

The `load_chunk()` function handles reading audio segments:

```python
# Loads a chunk from an audio file at a random or specified offset
def load_chunk(path, length, chunk_size, offset=None):
    if chunk_size <= length:
        if offset is None:
            offset = np.random.randint(length - chunk_size + 1)
        x = sf.read(path, dtype='float32', start=offset, frames=chunk_size)[0]
    else:
        # Zero-pad if file is shorter than chunk_size
        x = sf.read(path, dtype='float32')[0]
        pad = np.zeros((chunk_size - length, x.shape[-1]) if len(x.shape) > 1 else (chunk_size - length,))
        x = np.concatenate([x, pad], axis=0)
    # Convert mono to stereo format
    if len(x.shape) == 1:
        x = np.expand_dims(x, axis=1)
    return x.T  # Return as (channels, time)
```

Sources: [utils/dataset.py:100-116]()

### Loading Strategies by Type

Different dataset types use different loading strategies:

| Type | Method | Description |
|------|--------|-------------|
| 1, 2, 3 | `load_random_mix()` | Random chunks from random tracks per instrument |
| 4 | `load_aligned_data()` | All instruments from same song position |
| 5 | `_load_chunk_by_offset()` | Direct chunk access by precomputed offset |
| 6 | `load_aligned_data()` | Aligned loading with explicit mixture.wav |
| 7 | `load_class_balanced_aligned()` | Class-balanced sampling with aligned loading |

Sources: [utils/dataset.py:233-289](), [utils/dataset.py:855-879](), [utils/dataset.py:882-907](), [utils/dataset.py:389-468]()

## Data Augmentation Overview

The dataset system integrates an extensive augmentation pipeline to increase training data variety. Augmentations are controlled via the `augmentations` section in the configuration file and are applied during `__getitem__`.

### Augmentation Integration Points

Augmentations are applied at two stages:

1. **Per-stem augmentation** - During individual stem loading (in `load_source()` or after loading aligned data)
2. **Batch-level augmentation** - After all stems are loaded (loudness scaling, mixup, MP3 compression on mixture)

The system provides:
- Global augmentations applied to all instruments
- Instrument-specific augmentations configured per stem type
- Mixup augmentation that combines multiple instances of the same instrument
- MP3 compression on the final mixture

For detailed documentation of all available augmentations and their parameters, see [Data Augmentation](#7.2).

Sources: [utils/dataset.py:252-289](), [utils/dataset.py:850-879]()

## Batch Assembly

The final step in dataset handling is assembling batches for training:

1. Audio stems are loaded (either randomly or aligned)
2. Augmentations are applied to individual stems
3. Optional loudness adjustments are applied to each stem
4. The mix is created by summing all stems
5. Optional MP3 compression can be applied to the mixture
6. The batch is returned as a tuple of (stems, mix)

Sources: [dataset.py:627-669]()

## Configuration

Dataset handling is highly configurable through the configuration file. Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `dataset_type` | Type of dataset structure (1-4) |
| `audio.chunk_size` | Size of audio chunks to load |
| `audio.min_mean_abs` | Threshold for skipping silent chunks |
| `training.batch_size` | Batch size for training |
| `training.instruments` | List of instruments to separate |
| `augmentations.enable` | Enable/disable augmentations |
| Various augmentation parameters | Control specific augmentation behaviors |

Sources: [dataset.py:74-113]()

This flexible configuration system allows researchers to experiment with different dataset structures, augmentation strategies, and training approaches without modifying the code.

---

# Page: Dataset Types

# Dataset Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/changes.md](docs/changes.md)
- [docs/dataset_types.md](docs/dataset_types.md)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)

</details>



This document provides detailed technical documentation of the seven supported dataset organization formats in the Music Source Separation Training system. Each dataset type defines how audio files are structured on disk and how the training system loads and processes them.

**Scope**: This page covers dataset organization formats and file structure patterns. For information about data augmentation applied after loading, see [Data Augmentation](#7.2). For audio file I/O operations, see [Audio Utilities](#7.3). For the overall dataset system architecture, see [Dataset System](#7).

**Sources**: [utils/dataset.py:1-1305](), [docs/dataset_types.md:1-153]()

---

## Overview

The `MSSDataset` class supports seven distinct dataset organization patterns, each optimized for different data collection scenarios and training workflows. The dataset type is specified via the `--dataset_type` argument and fundamentally changes how audio files are discovered and loaded.

**Sources**: [utils/dataset.py:178-226]()

### Dataset Type Characteristics

| Type | Name | Structure | Random Sampling | Chunk Alignment | Typical Use Case |
|------|------|-----------|-----------------|-----------------|------------------|
| 1 | MUSDB | Song folders with stems | Per-instrument random | No | Standard MUSDB18-HQ format |
| 2 | Stems | Instrument folders | Per-instrument random | No | Large collections of isolated stems |
| 3 | CSV | Metadata-driven paths | Per-instrument random | No | Heterogeneous file locations |
| 4 | Aligned | Song folders with stems | Same position all stems | Yes | Consistent multi-stem training |
| 5 | Precomputed | Song folders with stems | Deterministic chunks | Yes | Fast epoch iteration, 50% overlap |
| 6 | Explicit Mixture | Song folders + mixture.wav | Same position all stems | Yes | Teacher-student, distillation training |
| 7 | Class-Balanced | Song folders + mixture.wav | Balanced class sampling | Yes | Rare instrument optimization |

**Sources**: [utils/dataset.py:233-289](), [docs/dataset_types.md:1-153]()

### Dataset Type Selection in Code

```mermaid
graph TB
    Init["MSSDataset.__init__<br/>dataset_type parameter"]
    
    GetMeta["get_metadata()<br/>Scan filesystem"]
    
    Type1["Type 1/4/5/6/7:<br/>glob(data_path + '/*')<br/>Find song folders"]
    Type2["Type 2:<br/>glob(data_path + '/instr/*.wav')<br/>Find stem files"]
    Type3["Type 3:<br/>pd.read_csv(data_path)<br/>Load CSV paths"]
    
    Chunks{"Types 4/5/6<br/>+ precompute?"}
    ChunkInit["_initialize_chunks_metadata()<br/>Precompute valid chunks"]
    
    ClassBal{"Type 7?"}
    BuildClass["_build_class_to_tracks()<br/>Map instruments to tracks"]
    
    GetItem["__getitem__(index)"]
    
    Dispatch{"dataset_type?"}
    
    Load1["load_random_mix()<br/>Random per-instrument"]
    Load4["load_aligned_data()<br/>Same offset all stems"]
    Load5["_load_chunk_by_offset()<br/>Use precomputed offset"]
    Load7["load_class_balanced_aligned()<br/>Class-balanced sampling"]
    
    Init --> GetMeta
    GetMeta --> Type1
    GetMeta --> Type2
    GetMeta --> Type3
    
    Type1 --> Chunks
    Type2 --> GetItem
    Type3 --> GetItem
    
    Chunks -->|Yes| ChunkInit
    Chunks -->|No| ClassBal
    ChunkInit --> ClassBal
    
    ClassBal -->|Yes| BuildClass
    ClassBal -->|No| GetItem
    BuildClass --> GetItem
    
    GetItem --> Dispatch
    
    Dispatch -->|"1,2,3"| Load1
    Dispatch -->|"4,6 no chunks"| Load4
    Dispatch -->|"4,5,6 with chunks"| Load5
    Dispatch -->|7| Load7
```

**Sources**: [utils/dataset.py:178-289](), [utils/dataset.py:687-819]()

---

## Type 1: MUSDB Format

Type 1 follows the MUSDB18-HQ dataset organization, where each song is a folder containing separate stem files.

### File Structure

```
data_path/
├── Song_001/
│   ├── vocals.wav
│   ├── bass.wav
│   ├── drums.wav
│   └── other.wav
├── Song_002/
│   ├── vocals.wav
│   ├── bass.wav
│   ├── drums.wav
│   └── other.wav
└── Song_003/
    └── ...
```

### Loading Behavior

- **Random sampling**: Each instrument is loaded from a random song and random offset independently
- **No alignment**: The vocals chunk may come from Song_001 at offset 50000, while drums come from Song_002 at offset 120000
- **Mixture creation**: The mixture is computed as `sum(stems)` after loading
- **File formats**: Supports both `.wav` and `.flac` extensions

**Sources**: [utils/dataset.py:700-741](), [utils/dataset.py:822-879](), [docs/dataset_types.md:3-24]()

### Implementation Details

```mermaid
graph LR
    GetItem["__getitem__(index)"]
    LoadRandom["load_random_mix()"]
    
    subgraph "Per Instrument"
        LoadSource["load_source(metadata, instr)"]
        ChooseTrack["random.choice(metadata)<br/>Pick random track"]
        ChooseOffset["np.random.randint()<br/>Pick random offset"]
        LoadChunk["load_chunk(path, length, chunk_size)"]
        CheckLoud["np.abs(source).mean() >= min_mean_abs"]
    end
    
    Stack["torch.stack(res)"]
    Mix["mix = res.sum(0)"]
    
    GetItem --> LoadRandom
    LoadRandom --> LoadSource
    LoadSource --> ChooseTrack
    ChooseTrack --> ChooseOffset
    ChooseOffset --> LoadChunk
    LoadChunk --> CheckLoud
    CheckLoud -->|"Too quiet"| ChooseTrack
    CheckLoud -->|"Loud enough"| Stack
    Stack --> Mix
```

The metadata collection process scans all folders and caches track lengths:

**Sources**: [utils/dataset.py:855-879](), [utils/dataset.py:119-141]()

---

## Type 2: Stems Format

Type 2 organizes files by instrument, where each instrument has its own folder containing multiple audio files of that instrument only.

### File Structure

```
data_path/
├── vocals/
│   ├── vocal_001.wav
│   ├── vocal_002.wav
│   └── vocal_003.wav
├── bass/
│   ├── bass_001.wav
│   ├── bass_002.wav
│   └── bass_003.wav
├── drums/
│   ├── drum_001.wav
│   └── drum_002.wav
└── other/
    └── ...
```

### Loading Behavior

- **Per-instrument pools**: Each instrument has its own file list in metadata
- **Random sampling**: Each instrument is loaded from its own pool independently
- **No alignment**: Similar to Type 1, stems come from different files
- **Use case**: Large-scale collections where stems are already separated by instrument type

**Sources**: [utils/dataset.py:742-771](), [docs/dataset_types.md:26-46]()

### Metadata Structure

For Type 2, `metadata` is a dictionary keyed by instrument name:

```python
metadata = {
    'vocals': [('/path/to/vocal_001.wav', length1), ('/path/to/vocal_002.wav', length2), ...],
    'bass': [('/path/to/bass_001.wav', length3), ...],
    'drums': [...],
    'other': [...]
}
```

**Sources**: [utils/dataset.py:742-771](), [utils/dataset.py:822-853]()

---

## Type 3: CSV Metadata

Type 3 uses CSV files to explicitly specify which audio files belong to which instrument, allowing complete flexibility in file organization.

### CSV Format

```csv
instrum,path
vocals,/path/to/dataset1/vocals_track1.wav
vocals,/path/to/dataset2/vocals_track2.wav
bass,/path/to/dataset1/bass_track1.wav
drums,/path/to/other_location/drums_file.wav
other,/yet/another/path/other_stem.wav
```

### Loading Behavior

- **Flexible paths**: Files can be located anywhere in the filesystem
- **Per-instrument metadata**: Similar to Type 2, each instrument has its own file list
- **Multiple CSVs**: The `data_path` argument can accept a list of CSV files to merge datasets
- **Use case**: Heterogeneous data sources, legacy datasets, or complex organizational schemes

**Sources**: [utils/dataset.py:772-815](), [docs/dataset_types.md:48-61]()

### Implementation Details

The CSV loading process:

1. Reads CSV using `pandas.read_csv()`
2. Filters rows by `instrum` column matching `config.training.instruments`
3. Validates that each path exists with `os.path.isfile()`
4. Retrieves audio length using `sf.info(path).frames`
5. Skips missing or corrupted files with error logging

**Sources**: [utils/dataset.py:772-815]()

---

## Type 4: Aligned Format

Type 4 uses the same folder structure as Type 1, but enforces that all stems are loaded from the same song at the same temporal offset.

### File Structure

```
data_path/
├── Song_001/
│   ├── vocals.wav
│   ├── bass.wav
│   ├── drums.wav
│   └── other.wav
└── Song_002/
    └── ...
```

### Loading Behavior

- **Aligned chunks**: All instruments loaded from the same track at identical offset
- **Realistic mixtures**: The mixture naturally represents the original song structure
- **Optional chunk precomputation**: Can use `precompute_chunks` to validate chunks ahead of time
- **Use case**: Training on coherent multi-stem combinations, realistic musical context

**Sources**: [utils/dataset.py:206-224](), [docs/dataset_types.md:63-64]()

### Aligned Loading Flow

```mermaid
graph TB
    LoadAligned["load_aligned_data()"]
    ChooseTrack["random.choice(metadata)<br/>Select random track"]
    ChooseOffset["np.random.randint(track_length - chunk_size + 1)<br/>Select random offset"]
    
    subgraph "Load All Stems"
        IterInstr["for instr in instruments"]
        FindFile["Find vocals.wav / vocals.flac"]
        LoadChunkAligned["load_chunk(path, length, chunk_size, offset)"]
        AppendRes["res.append(source)"]
    end
    
    Stack["torch.stack(res)"]
    CalcMix["mix = res.sum(0)"]
    
    LoadAligned --> ChooseTrack
    ChooseTrack --> ChooseOffset
    ChooseOffset --> IterInstr
    IterInstr --> FindFile
    FindFile --> LoadChunkAligned
    LoadChunkAligned --> AppendRes
    AppendRes --> IterInstr
    IterInstr -->|Done| Stack
    Stack --> CalcMix
```

**Sources**: [utils/dataset.py:1072-1145]()

---

## Type 5: Precomputed Chunks

Type 5 precomputes all valid chunks from the dataset with 50% overlap, creating deterministic epoch iterations and faster data loading.

### File Structure

Same as Type 1, but chunk metadata is precomputed and cached.

### Chunk Computation Process

The precomputation algorithm:

1. **Scan all tracks**: Iterate through all song folders
2. **Split with overlap**: For each track, create chunks at `offset = i * (chunk_size // 2)` where `i` increments
3. **Validate loudness**: Check that all stems in the chunk meet `min_mean_abs` threshold
4. **Cache valid chunks**: Store `(track_path, offset)` tuples for passing chunks only
5. **Save to disk**: Persist chunk metadata in `metadata_{dataset_type}_chunks.pkl`

**Sources**: [utils/dataset.py:529-556](), [docs/dataset_types.md:67-68]()

### Chunk Metadata Structure

```mermaid
graph TB
    ChunkCache["chunks_metadata list"]
    
    subgraph "Cache Entry"
        Entry["(track_path, offset)"]
        TrackPath["'/path/to/Song_001'"]
        Offset["44100 (samples)"]
    end
    
    Access["__getitem__(index)"]
    Lookup["chunks_metadata[index]"]
    LoadOffset["_load_chunk_by_offset(track_path, offset)"]
    
    ChunkCache --> Entry
    Entry --> TrackPath
    Entry --> Offset
    
    Access --> Lookup
    Lookup --> LoadOffset
```

**Sources**: [utils/dataset.py:471-510](), [utils/dataset.py:529-591](), [utils/dataset.py:882-908]()

### Parallel Chunk Validation

Type 5 uses multiprocessing for efficient chunk validation:

```python
# Worker function processes chunk loudness in parallel
def process_chunk_worker(args):
    task, instruments, file_types, min_mean_abs, chunk_size = args
    track_path, track_length, offset, chunk_size = task
    
    # Load and validate all instruments
    for instrument in instruments:
        source = load_chunk(path, track_length, offset, chunk_size)
        if np.abs(source).mean() < min_mean_abs:
            return (track_path, offset, False)
    
    return (track_path, offset, True)
```

**Sources**: [utils/dataset.py:150-176](), [utils/dataset.py:606-629]()

### Dataset Length Behavior

Type 5 is the only dataset type with a deterministic length:

```python
def __len__(self):
    if self.dataset_type == 5:
        return len(self.chunks_metadata)  # Actual chunk count
    return self.config.training.num_steps * self.batch_size  # Synthetic length
```

**Sources**: [utils/dataset.py:227-230]()

---

## Type 6: Explicit Mixture

Type 6 extends Type 4 by requiring (or optionally providing) a `mixture.wav` file that is loaded explicitly rather than computed from stems.

### File Structure

```
data_path/
├── Song_001/
│   ├── vocals.wav
│   ├── bass.wav
│   ├── drums.wav
│   ├── other.wav
│   └── mixture.wav      # Explicit mixture
└── Song_002/
    └── ...
```

### Loading Behavior

- **Explicit mixture loading**: The mixture is read from `mixture.wav` if present
- **Fallback computation**: If `mixture.wav` is missing, falls back to `sum(stems)`
- **Aligned chunks**: Same alignment behavior as Type 4
- **Use case**: Teacher-student training, distillation, consistency losses, or cases where mixture ≠ sum(stems)

**Sources**: [utils/dataset.py:206-224](), [utils/dataset.py:262-263](), [docs/dataset_types.md:70-96]()

### Mixture Loading Logic

```mermaid
graph TB
    LoadData["load_aligned_data()"]
    ChooseTrack["Select random track + offset"]
    
    LoadMix{"mixture.wav<br/>exists?"}
    ReadMix["load_chunk('mixture.wav', offset)"]
    ComputeMix["mix = None"]
    
    LoadStems["Load all instrument stems"]
    
    CheckMix{"mix is None?"}
    SumStems["mix = res.sum(0)"]
    UseMix["Use loaded mixture"]
    
    Return["return (res, mix)"]
    
    LoadData --> ChooseTrack
    ChooseTrack --> LoadMix
    LoadMix -->|Yes| ReadMix
    LoadMix -->|No| ComputeMix
    ReadMix --> LoadStems
    ComputeMix --> LoadStems
    LoadStems --> CheckMix
    CheckMix -->|Yes| SumStems
    CheckMix -->|No| UseMix
    SumStems --> Return
    UseMix --> Return
```

**Sources**: [utils/dataset.py:1072-1145](), [utils/dataset.py:262-263]()

---

## Type 7: Class-Balanced Aligned

Type 7 implements class-balanced sampling to address instrument frequency imbalance in multi-stem datasets, particularly useful when training on sparse or rare instruments.

### File Structure

Same as Type 6:

```
data_path/
├── Song_001/
│   ├── flute.wav
│   ├── violin.wav
│   └── mixture.wav
├── Song_002/
│   ├── vocals.wav
│   ├── piano.wav
│   └── mixture.wav
└── Song_003/
    └── ...
```

### Class Balancing Mechanism

Type 7 performs class-balanced sampling to prevent dominant instruments from overwhelming training:

1. **Build class-to-tracks mapping**: Scan all tracks and record which instruments appear in each
2. **Filter frequent classes**: Exclude instruments appearing in more than `max_class_presence_ratio` (default 0.4) of tracks
3. **Balanced sampling**: Randomly select an instrument, then randomly select a track containing that instrument
4. **Return active stems**: The `__getitem__` method returns `(res, mix, active_stem_ids)` indicating which stems are present

**Sources**: [utils/dataset.py:225-226](), [utils/dataset.py:292-388](), [utils/dataset.py:389-468](), [docs/dataset_types.md:98-131]()

### Class-Balanced Loading Flow

```mermaid
graph TB
    BuildClass["_build_class_to_tracks()<br/>One-time initialization"]
    
    ScanTracks["Scan all tracks"]
    MapInstr["For each track, record which instruments exist"]
    
    ComputeRatio["ratio = count / total_tracks"]
    FilterFreq{"ratio ><br/>max_ratio?"}
    KeepClass["Add to class_to_tracks[instr]"]
    SkipClass["Exclude instrument"]
    
    Cache["Save to class_to_tracks_cache.json"]
    
    GetItem["__getitem__(index)"]
    ChooseClass["instr = random.choice(available_classes)"]
    ChooseTrack["track = random.choice(class_to_tracks[instr])"]
    
    LoadAligned["Load aligned chunk from track"]
    
    CheckStem["For each instrument in config"]
    StemExists{"File exists?"}
    LoadStem["Load stem, add idx to active_stem_ids"]
    ZeroStem["Create zero stem"]
    
    Return["return (res, mix, active_stem_ids)"]
    
    BuildClass --> ScanTracks
    ScanTracks --> MapInstr
    MapInstr --> ComputeRatio
    ComputeRatio --> FilterFreq
    FilterFreq -->|"> threshold"| SkipClass
    FilterFreq -->|"<= threshold"| KeepClass
    KeepClass --> Cache
    SkipClass --> Cache
    
    Cache --> GetItem
    GetItem --> ChooseClass
    ChooseClass --> ChooseTrack
    ChooseTrack --> LoadAligned
    
    LoadAligned --> CheckStem
    CheckStem --> StemExists
    StemExists -->|Yes| LoadStem
    StemExists -->|No| ZeroStem
    LoadStem --> CheckStem
    ZeroStem --> CheckStem
    CheckStem -->|Done| Return
```

**Sources**: [utils/dataset.py:292-388](), [utils/dataset.py:389-468]()

### Active Stem IDs

Type 7 returns an additional value indicating which stems are actually present:

```python
# Example return values
res: torch.Tensor      # Shape: (num_instruments, 2, chunk_size)
mix: torch.Tensor      # Shape: (2, chunk_size)
active_stem_ids: list  # Example: [0, 2, 5] - indices of present instruments
```

This allows models to:
- Compute loss only on active stems
- Use conditional or multi-head architectures
- Track per-class metrics during training

**Sources**: [utils/dataset.py:286-288](), [utils/dataset.py:429-454]()

### Configuration Parameters

```yaml
training:
  max_class_presence_ratio: 0.4  # Default, excludes instruments in >40% of tracks
```

**Sources**: [utils/dataset.py:299](), [docs/dataset_types.md:116-120]()

---

## Metadata Caching System

All dataset types cache metadata to avoid repeated filesystem scans on subsequent runs.

### Cache Files

```
results_path/
├── metadata_1.pkl          # Type 1 cache
├── metadata_2.pkl          # Type 2 cache
├── metadata_5.pkl          # Type 5 cache
├── metadata_5_chunks.pkl   # Type 5 chunk cache
├── metadata_4_chunks.pkl   # Type 4 chunk cache (if precompute enabled)
└── class_to_tracks_cache.json  # Type 7 class mapping cache
```

**Sources**: [utils/dataset.py:57](), [utils/dataset.py:83](), [utils/dataset.py:189](), [utils/dataset.py:296](), [utils/dataset.py:473]()

### Metadata Cache Structure

```python
# For Types 1, 4, 5, 6, 7 (folder-based)
metadata = [
    ('/path/to/Song_001', 264600),  # (track_path, length_in_frames)
    ('/path/to/Song_002', 441000),
    ...
]

# For Types 2, 3 (stem-based)
metadata = {
    'vocals': [('/path/to/vocal_1.wav', 264600), ...],
    'bass': [('/path/to/bass_1.wav', 441000), ...],
    ...
}
```

**Sources**: [utils/dataset.py:662-684](), [utils/dataset.py:817-819]()

### Chunk Cache Structure

For Types 4, 5, 6 with chunk precomputation:

```python
cache_data = {
    'chunks_metadata': [
        ('/path/to/Song_001', 0),
        ('/path/to/Song_001', 22050),    # 50% overlap for Type 5
        ('/path/to/Song_001', 44100),
        ('/path/to/Song_002', 0),
        ...
    ],
    'config': {
        'chunk_size': 352800,
        'min_mean_abs': 0.001,
        'instruments': ['vocals', 'bass', 'drums', 'other']
    }
}
```

The cache is invalidated and regenerated if configuration parameters change.

**Sources**: [utils/dataset.py:471-527]()

### Cache Validation Flow

```mermaid
graph TB
    Init["Dataset initialization"]
    CacheExists{"Cache file<br/>exists?"}
    
    LoadCache["Load cached metadata"]
    ConfigMatch{"Config<br/>matches?"}
    
    UseCache["Use cached metadata"]
    RebuildCache["Rebuild metadata"]
    
    ScanFS["Scan filesystem"]
    SaveCache["pickle.dump(metadata, cache_path)"]
    
    Init --> CacheExists
    CacheExists -->|No| RebuildCache
    CacheExists -->|Yes| LoadCache
    LoadCache --> ConfigMatch
    ConfigMatch -->|Yes| UseCache
    ConfigMatch -->|No| RebuildCache
    
    RebuildCache --> ScanFS
    ScanFS --> SaveCache
```

**Sources**: [utils/dataset.py:479-506](), [utils/dataset.py:662-684]()

---

## Dataset Type Selection Guidelines

### Choosing the Right Dataset Type

| Scenario | Recommended Type | Rationale |
|----------|------------------|-----------|
| MUSDB18-HQ training | Type 1 | Native format, maximum randomization |
| Large stem collections | Type 2 | Efficient per-instrument organization |
| Heterogeneous sources | Type 3 | Flexible path specification |
| Coherent musical training | Type 4 | Aligned stems preserve song structure |
| Fast iteration, deterministic training | Type 5 | Precomputed chunks, no redundant validation |
| Teacher-student training | Type 6 | Explicit mixture allows distillation |
| Rare instrument optimization | Type 7 | Class balancing prevents dominant class bias |

**Sources**: [docs/dataset_types.md:1-153]()

### Performance Considerations

```mermaid
graph LR
    Type1["Type 1<br/>Random sampling"]
    Type2["Type 2<br/>Random sampling"]
    Type3["Type 3<br/>CSV lookup"]
    Type4["Type 4<br/>Aligned loading"]
    Type5["Type 5<br/>Precomputed"]
    Type6["Type 6<br/>Aligned + mixture"]
    Type7["Type 7<br/>Class-balanced"]
    
    Fast["Fastest<br/>iteration"]
    Slow["Slower<br/>first epoch"]
    
    Type5 --> Fast
    Type1 --> Slow
    Type2 --> Slow
    Type3 --> Slow
    Type4 --> Slow
    Type6 --> Slow
    Type7 --> Slow
```

- **Type 5**: Fastest training iteration after initial chunk computation
- **Types 4/6/7**: Slightly slower due to aligned loading from same track
- **Types 1/2/3**: Random access pattern, more disk seeks
- **Type 7**: Additional overhead from class mapping, but benefits rare instrument learning

**Sources**: [utils/dataset.py:529-591]()

---

## Validation Dataset Requirements

All training dataset types are supported, but **validation always requires Type 1 format with explicit mixture files**:

```
valid_path/
├── Song_001/
│   ├── vocals.wav
│   ├── bass.wav
│   ├── drums.wav
│   ├── other.wav
│   └── mixture.wav    # Required for validation
└── Song_002/
    └── ...
```

The validation dataset must include `mixture.wav` for each song to compute separation metrics against the original mixture.

**Sources**: [docs/dataset_types.md:133-153]()

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)

</details>



This document describes the augmentation pipeline implemented in the Music Source Separation Training system. Augmentations are applied during training to increase model robustness and generalization by artificially expanding the dataset with modified audio samples.

For information about the dataset loading system that applies these augmentations, see [Dataset System](#7). For audio processing utilities used by augmentations, see [Audio Utilities](#7.3).

## Overview

The augmentation system is implemented primarily in the `MSSDataset` class and operates on audio stems during training. Augmentations are configured via YAML config files and applied conditionally based on the `augmentations.enable` flag. The system integrates two external libraries—`audiomentations` and `pedalboard`—to provide a comprehensive set of audio transformations.

The augmentation pipeline is structured in three tiers:
1. **Global augmentations**: Applied to all stems (loudness, mixup)
2. **Channel operations**: Applied to all instruments (shuffle, inverse, polarity)
3. **Instrument-specific augmentations**: Applied per instrument type (vocals receive different augmentations than other instruments)

Sources: [utils/dataset.py:193-202](), [utils/dataset.py:252-289]()

## Augmentation Pipeline Architecture

```mermaid
graph TB
    LoadData["MSSDataset.__getitem__<br/>Load audio chunks"]
    CheckAug{"self.aug<br/>enabled?"}
    
    LoadData --> CheckAug
    
    subgraph "Global Augmentations"
        Loudness["Loudness Augmentation<br/>lines 252-261<br/>Random scaling per stem"]
        Mixup["Mixup Augmentation<br/>lines 855-877<br/>Blend multiple stems"]
        MP3Comp["MP3 Compression<br/>lines 266-279<br/>Applied to mixture"]
    end
    
    CheckAug -->|"Yes"| Loudness
    CheckAug -->|"No"| Output["Return res, mix"]
    
    Loudness --> SumMix["Compute mixture<br/>mix = res.sum(0)"]
    SumMix --> MP3Comp
    
    subgraph "Per-Stem Processing"
        AugmData["augm_data method<br/>lines 882-1029"]
        
        subgraph "Channel Operations"
            ChannelShuffle["Channel Shuffle<br/>p=0.5<br/>Swap L/R channels"]
            RandomInverse["Random Inverse<br/>p=0.1<br/>Reverse time axis"]
            RandomPolarity["Random Polarity<br/>p=0.5<br/>Multiply by -1"]
        end
        
        subgraph "Instrument-Specific"
            VocalAug["Vocal Augmentations<br/>lines 908-967"]
            OtherAug["Other Instrument Augs<br/>lines 968-1003"]
        end
        
        AugmData --> ChannelShuffle
        ChannelShuffle --> RandomInverse
        RandomInverse --> RandomPolarity
        RandomPolarity --> CheckInstr{"Instrument<br/>type?"}
        CheckInstr -->|"vocals"| VocalAug
        CheckInstr -->|"other"| OtherAug
    end
    
    MP3Comp --> AugmData
    VocalAug --> Output
    OtherAug --> Output
    
    subgraph "External Libraries"
        AudiomentLib["audiomentations<br/>Pitch, EQ, noise, stretch"]
        PedalboardLib["pedalboard<br/>Reverb, chorus, phaser"]
    end
    
    VocalAug -.uses.-> AudiomentLib
    VocalAug -.uses.-> PedalboardLib
    OtherAug -.uses.-> AudiomentLib
```

Sources: [utils/dataset.py:233-289](), [utils/dataset.py:850-877](), [utils/dataset.py:882-1029]()

## Global Augmentations

### Loudness Augmentation

Loudness augmentation randomly scales the amplitude of each stem independently, simulating variations in instrument volume levels. This is the first augmentation applied in the pipeline.

**Implementation**: [utils/dataset.py:252-261]()

The augmentation multiplies each stem by a random value uniformly sampled from `[loudness_min, loudness_max]`:

```python
loud_values = np.random.uniform(
    low=self.config['augmentations']['loudness_min'],
    high=self.config['augmentations']['loudness_max'],
    size=(len(res),)
)
res *= loud_values[:, None, None]
```

**Default configuration**:
- `loudness_min`: 0.5 (50% volume)
- `loudness_max`: 1.5 (150% volume)
- Applied independently per stem

Sources: [utils/dataset.py:252-261](), [configs/config_vocals_scnet.yaml:64-66]()

### Mixup Augmentation

Mixup augmentation blends multiple stems of the same instrument type with probabilistic sampling. This augmentation is applied during the `load_source` method for dataset types 1, 2, and 3.

**Implementation**: [utils/dataset.py:860-877]()

The algorithm:
1. Load primary stem `s1`
2. For each probability in `mixup_probs`, potentially load additional stems
3. Apply loudness variations to all stems
4. Average the stems to create the final mixed stem

```python
mixup = [s1]
for prob in self.config.augmentations.mixup_probs:
    if random.uniform(0, 1) < prob:
        s2 = self.load_source(self.metadata, instr)
        mixup.append(s2)
mixup = torch.stack(mixup, dim=0)
# Apply loudness then average
s1 = mixup.mean(dim=0, dtype=torch.float32)
```

**Default configuration**:
- `mixup_probs`: [0.2, 0.02] - 20% chance of adding 2nd stem, 2% chance of adding 3rd
- Independent loudness applied with range `[mixup_loudness_min, mixup_loudness_max]`

Sources: [utils/dataset.py:860-877](), [configs/config_vocals_scnet.yaml:67-73]()

### MP3 Compression

MP3 compression augmentation is applied to the mixture (not individual stems) to simulate lossy compression artifacts encountered in real-world audio.

**Implementation**: [utils/dataset.py:266-279]()

Uses the `audiomentations.Mp3Compression` transform with configurable bitrate range. The augmentation:
1. Converts mixture to numpy array
2. Applies MP3 compression/decompression simulation
3. Handles potential shape changes due to compression
4. Converts back to tensor

**Configuration parameters**:
- `mp3_compression_on_mixture`: probability (e.g., 0.5)
- `mp3_compression_on_mixture_bitrate_min`: minimum bitrate (e.g., 64 kbps)
- `mp3_compression_on_mixture_bitrate_max`: maximum bitrate (e.g., 320 kbps)
- `mp3_compression_on_mixture_backend`: 'pydub' or 'lameenc'

Sources: [utils/dataset.py:266-279]()

## Channel Operations

Channel operations are applied to all instruments uniformly and modify the spatial/temporal characteristics of the audio. These are configured in the `augmentations.all` section of the config.

### Augmentation Method Structure

```mermaid
graph LR
    Input["source<br/>(2, chunk_size)"]
    
    subgraph "augm_data method"
        ChannelShuffle["channel_shuffle<br/>swap L/R<br/>p=0.5"]
        RandomInverse["random_inverse<br/>reverse time<br/>p=0.1"]
        RandomPolarity["random_polarity<br/>multiply by -1<br/>p=0.5"]
        
        InstrCheck{"instrument<br/>=='vocals'?"}
        
        VocalPath["apply_vocal_augmentations"]
        OtherPath["apply_other_augmentations"]
    end
    
    Input --> ChannelShuffle
    ChannelShuffle --> RandomInverse
    RandomInverse --> RandomPolarity
    RandomPolarity --> InstrCheck
    InstrCheck -->|Yes| VocalPath
    InstrCheck -->|No| OtherPath
    
    VocalPath --> Output["augmented source"]
    OtherPath --> Output
```

**Channel Shuffle**: [utils/dataset.py:887-890]()
- Swaps left and right channels with probability `channel_shuffle`
- Default: 0.5 (50% probability)

**Random Inverse**: [utils/dataset.py:893-896]()
- Reverses the time axis (plays audio backwards) with probability `random_inverse`
- Default: 0.1 (10% probability)
- Lower probability recommended to avoid unnatural artifacts

**Random Polarity**: [utils/dataset.py:899-902]()
- Multiplies waveform by -1 with probability `random_polarity`
- Default: 0.5 (50% probability)
- Flips the polarity without changing perceived audio

Sources: [utils/dataset.py:887-902](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:88-91]()

## Instrument-Specific Augmentations

### Vocal Augmentations

Vocal stems receive a rich set of augmentations from both `audiomentations` and `pedalboard` libraries. The augmentation probability is determined by `augmentation_vocal` config parameter.

**Implementation**: [utils/dataset.py:908-967]()

| Augmentation | Library | Probability | Parameters | Purpose |
|--------------|---------|-------------|------------|---------|
| **PitchShift** | audiomentations | 0.5 | min: -3, max: 3 semitones | Simulate pitch variations |
| **SevenBandParametricEQ** | audiomentations | 0.5 | min: -5, max: 5 dB per band | Frequency response variations |
| **TanhDistortion** | audiomentations | 0.5 | min: 0.1, max: 0.3 | Subtle harmonic distortion |
| **Reverb** | pedalboard | 0.5 | room_size: 0.1-0.3 | Spatial ambience |
| **Chorus** | pedalboard | 0.5 | rate: 1.0-5.0 Hz | Chorus effect |
| **PitchShift** | pedalboard | 0.5 | -3 to 3 semitones | Alternative pitch shift |
| **Phaser** | pedalboard | 0.3 | rate: 1.0-3.0 Hz | Phasing effect |
| **Distortion** | pedalboard | 0.3 | drive: 5-15 dB | Distortion |
| **MP3Compressor** | pedalboard | 0.3 | vbr_quality: 2-5 | Lossy compression |
| **Bitcrush** | pedalboard | 0.3 | bit_depth: 8-14 | Bit depth reduction |

The augmentations are applied sequentially with individual probability checks. The cumulative effect creates realistic variations in vocal recordings.

Sources: [utils/dataset.py:908-967]()

### Other Instrument Augmentations

Non-vocal instruments receive a different set of augmentations focused on noise, dynamics, and temporal modifications.

**Implementation**: [utils/dataset.py:968-1003]()

| Augmentation | Library | Probability | Parameters | Purpose |
|--------------|---------|-------------|------------|---------|
| **AddGaussianNoise** | audiomentations | 0.5 | min: 0.001, max: 0.005 | Background noise |
| **GainTransition** | audiomentations | 0.5 | min: -6, max: 6 dB | Volume changes |
| **PitchShift** | audiomentations | 0.3 | min: -3, max: 3 semitones | Pitch variations |
| **TimeStretch** | audiomentations | 0.3 | min: 0.9, max: 1.1 | Tempo variations |

These augmentations are less aggressive than vocal augmentations to preserve the natural characteristics of instruments like drums, bass, and other instrumental tracks.

Sources: [utils/dataset.py:968-1003]()

## Configuration Structure

Augmentation configuration is defined in the `augmentations` section of YAML config files. The configuration uses a hierarchical structure:

```yaml
augmentations:
  enable: true                    # Master switch
  
  # Global augmentations
  loudness: true
  loudness_min: 0.5
  loudness_max: 1.5
  
  mixup: true
  mixup_probs: [0.2, 0.02]
  mixup_loudness_min: 0.5
  mixup_loudness_max: 1.5
  
  # Optional MP3 compression on mixture
  mp3_compression_on_mixture: 0.5
  mp3_compression_on_mixture_bitrate_min: 64
  mp3_compression_on_mixture_bitrate_max: 320
  mp3_compression_on_mixture_backend: "pydub"
  
  # Channel operations
  all:
    channel_shuffle: 0.5
    random_inverse: 0.1
    random_polarity: 0.5
  
  # Instrument-specific probabilities
  augmentation_vocal: 0.5
  augmentation_other: 0.5
```

**Key configuration parameters**:
- `enable`: Master switch to disable all augmentations
- `loudness`, `mixup`: Enable/disable specific global augmentations
- `all`: Channel operations applied to all instruments
- `augmentation_vocal`, `augmentation_other`: Probability of applying instrument-specific augmentations

Sources: [configs/config_vocals_scnet.yaml:62-73](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:76-92]()

## Augmentation Flow in Training

```mermaid
graph TB
    InitDataset["MSSDataset.__init__<br/>Read config"]
    CheckConfig{"augmentations<br/>section exists?"}
    EnableCheck{"enable<br/>== true?"}
    
    InitDataset --> CheckConfig
    CheckConfig -->|Yes| EnableCheck
    CheckConfig -->|No| DisableAug["self.aug = False<br/>Print warning"]
    
    EnableCheck -->|Yes| EnableAug["self.aug = True<br/>Print message"]
    EnableCheck -->|No| DisableAug
    
    subgraph "Training Iteration"
        GetItem["__getitem__(index)"]
        LoadChunk["Load chunk/aligned data"]
        
        AugCheck1{"self.aug?"}
        ApplyLoudness["Apply loudness<br/>lines 252-261"]
        
        SumMixture["mix = res.sum(0)"]
        
        AugCheck2{"self.aug?"}
        ApplyMP3["Apply MP3 compression<br/>lines 266-279"]
        
        LoopStems["For each stem"]
        AugCheck3{"self.aug?"}
        CallAugmData["augm_data(source, instr)<br/>lines 882-1029"]
        
        GetItem --> LoadChunk
        LoadChunk --> AugCheck1
        AugCheck1 -->|Yes| ApplyLoudness
        AugCheck1 -->|No| SumMixture
        ApplyLoudness --> SumMixture
        
        SumMixture --> AugCheck2
        AugCheck2 -->|Yes| ApplyMP3
        AugCheck2 -->|No| LoopStems
        ApplyMP3 --> LoopStems
        
        LoopStems --> AugCheck3
        AugCheck3 -->|Yes| CallAugmData
        AugCheck3 -->|No| ReturnData
        CallAugmData --> ReturnData["Return res, mix"]
    end
    
    EnableAug --> GetItem
    DisableAug --> GetItem
```

The augmentation system is initialized during dataset construction [utils/dataset.py:194-202]() and applied during each training iteration in `__getitem__`. The `self.aug` flag controls all augmentation behavior, allowing quick disabling for debugging or fast validation.

**Initialization flow**:
1. Check if `augmentations` section exists in config
2. Check if `enable` is `True`
3. Set `self.aug` flag accordingly
4. Print status message (only on rank 0 in distributed training)

**Per-sample flow**:
1. Load audio chunk
2. Apply loudness augmentation (if enabled)
3. Compute mixture from stems
4. Apply MP3 compression to mixture (if configured)
5. For aligned data loading in `load_aligned_data` [utils/dataset.py:882-906](), call `augm_data` per stem
6. Return augmented stems and mixture

Sources: [utils/dataset.py:193-202](), [utils/dataset.py:233-289](), [utils/dataset.py:850-877]()

## Dataset Type Compatibility

Different dataset types support augmentations differently:

| Dataset Type | Loudness | Mixup | Channel Ops | Instrument-Specific |
|--------------|----------|-------|-------------|---------------------|
| Type 1 (MUSDB) | ✓ | ✓ | ✓ | ✓ |
| Type 2 (Stems) | ✓ | ✓ | ✓ | ✓ |
| Type 3 (CSV) | ✓ | ✓ | ✓ | ✓ |
| Type 4 (Aligned) | ✓ | ✗ | ✓ | ✓ |
| Type 5 (Precomputed) | ✓ | ✗ | ✓ | ✓ |
| Type 6 (Explicit Mix) | ✓ | ✗ | ✓ | ✓ |
| Type 7 (Class-Balanced) | ✓ | ✗ | ✓ | ✓ |

**Notes**:
- Mixup augmentation only works for dataset types 1, 2, and 3 where random stem loading is performed
- For aligned datasets (types 4-7), mixup is disabled because stems must come from the same track at the same time offset
- All other augmentations work across all dataset types

Sources: [utils/dataset.py:860-877](), [utils/dataset.py:460-468]()

## Performance Considerations

### Caching and Efficiency

Augmentations are applied on-the-fly during training without pre-computation. This approach:
- **Advantages**: Infinite variety of augmented samples, no storage overhead
- **Disadvantages**: Additional CPU computation per sample

The system uses multiprocessing for data loading (`num_workers` parameter) to parallelize augmentation computation and minimize GPU idle time.

### Memory Usage

Most augmentations operate in-place or with minimal memory overhead. The exception is:
- **Mixup augmentation**: Requires loading multiple additional stems, increasing memory usage proportionally
- **MP3 compression**: Requires CPU buffer for encoding/decoding simulation

### Reproducibility

Augmentations use random sampling, making individual batches non-reproducible. For reproducible training:
1. Set random seeds with `torch.manual_seed()`, `np.random.seed()`, `random.seed()`
2. Disable augmentations by setting `augmentations.enable: false`
3. Use deterministic algorithms where possible

Sources: [utils/dataset.py:179-227]()

## Disabling Augmentations

To disable all augmentations:

**Method 1**: Configuration file
```yaml
augmentations:
  enable: false
```

**Method 2**: Remove augmentations section
```yaml
# No augmentations section
training:
  batch_size: 10
  ...
```

When augmentations are disabled, the dataset prints a warning message: "There is no augmentations block in config. Augmentations disabled for training..." [utils/dataset.py:201-202]()

Disabling augmentations is useful for:
- Fast validation/testing
- Debugging training issues
- Comparing augmented vs. non-augmented training
- Inference/evaluation (augmentations are never applied during inference)

Sources: [utils/dataset.py:193-202]()

---

# Page: Audio Utilities

# Audio Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)
- [utils/metrics.py](utils/metrics.py)

</details>



This page documents the audio processing utilities that handle reading, writing, normalization, and visualization of audio data throughout the system. These utilities are primarily implemented in [utils/audio_utils.py]() and are used extensively during inference, validation, and data visualization. For information about data augmentation operations on audio, see [Data Augmentation](#7.2). For details about dataset-level audio loading during training, see [Dataset Types](#7.1).

## Overview

The audio utilities module provides low-level audio operations that are essential for the entire pipeline:

- **Reading audio files** with automatic format conversion
- **Normalization/denormalization** for stable training and inference
- **Channel format handling** (mono to stereo conversion)
- **Spectrogram visualization** for analysis and debugging
- **File I/O operations** with format selection based on audio characteristics

These utilities abstract away format-specific details and provide a consistent interface for audio processing across the training, validation, and inference pipelines.

Sources: [utils/audio_utils.py:1-390]()

## Audio Loading and Format Handling

### Read Audio Transposed

The `read_audio_transposed` function is the primary utility for loading audio files with automatic format standardization.

```mermaid
graph TB
    Input["read_audio_transposed(path, instr, skip_err)"]
    
    ReadFile["sf.read(path)"]
    Input --> ReadFile
    
    CheckError{Error<br/>occurred?}
    ReadFile --> CheckError
    
    CheckSkip{skip_err<br/>= True?}
    CheckError -->|Yes| CheckSkip
    
    ReturnNone["Return (None, None)"]
    CheckSkip -->|Yes| ReturnNone
    
    RaiseError["Raise RuntimeError"]
    CheckSkip -->|No| RaiseError
    
    CheckMono{Audio is<br/>mono?}
    CheckError -->|No| CheckMono
    
    ExpandDims["np.expand_dims(mix, axis=-1)"]
    CheckMono -->|Yes| ExpandDims
    
    Transpose["mix.T"]
    CheckMono -->|No| Transpose
    ExpandDims --> Transpose
    
    Output["Return (audio, sr)<br/>Shape: (channels, length)"]
    Transpose --> Output
```

**Function Behavior:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `path` | str | Path to audio file to load |
| `instr` | Optional[str] | Instrument name for error messages |
| `skip_err` | bool | If True, return (None, None) on error instead of raising |
| **Returns** | Tuple | `(audio_array, sample_rate)` where audio is shape `(channels, length)` |

**Key Features:**

1. **Automatic Mono Conversion**: Mono audio (1D) is expanded to shape `(1, length)` [utils/audio_utils.py:45-46]()
2. **Transposed Output**: Audio is always returned as `(channels, length)` rather than `(length, channels)` [utils/audio_utils.py:47]()
3. **Error Handling**: Controlled by `skip_err` flag for graceful degradation [utils/audio_utils.py:38-41]()
4. **DDP-Aware Printing**: Only rank 0 prints messages in distributed training [utils/audio_utils.py:33]()

Sources: [utils/audio_utils.py:11-47]()

### Load Chunk Function

The `load_chunk` function in the dataset module provides efficient chunk-based audio loading for training.

```mermaid
graph LR
    subgraph "load_chunk Parameters"
        Path["path: audio file"]
        Length["length: total frames"]
        ChunkSize["chunk_size: frames to load"]
        Offset["offset: start position<br/>(None = random)"]
    end
    
    subgraph "Loading Logic"
        CheckSize{chunk_size<br/><= length?}
        
        RandomOffset["offset = random.randint(0, length - chunk_size)"]
        CheckSize -->|Yes, offset=None| RandomOffset
        
        ReadChunk["sf.read(path, start=offset, frames=chunk_size)"]
        CheckSize -->|Yes| ReadChunk
        RandomOffset --> ReadChunk
        
        ReadFull["sf.read(path)<br/>+ zero padding"]
        CheckSize -->|No| ReadFull
        
        Output["Return x.T<br/>Shape: (channels, chunk_size)"]
        ReadChunk --> Output
        ReadFull --> Output
    end
    
    Path --> CheckSize
    Length --> CheckSize
    ChunkSize --> CheckSize
    Offset --> CheckSize
```

**Chunk Loading Features:**

- **Random Offset Selection**: When `offset=None`, a random position is chosen [utils/dataset.py:103]()
- **Automatic Padding**: Short files are zero-padded to `chunk_size` [utils/dataset.py:109-112]()
- **Mono Fix**: 1D arrays are expanded to shape `(1, length)` [utils/dataset.py:114-116]()
- **Consistent Output**: Always returns `(channels, chunk_size)` shape

Sources: [utils/dataset.py:100-116]()

## Normalization and Denormalization

Audio normalization is critical for training stability and is applied optionally during inference for consistent processing.

```mermaid
graph TB
    subgraph "Normalization Flow"
        AudioIn["Input Audio<br/>(channels, time)"]
        
        ComputeMono["mono = audio.mean(0)<br/>Average across channels"]
        AudioIn --> ComputeMono
        
        ComputeStats["mean = mono.mean()<br/>std = mono.std()"]
        ComputeMono --> ComputeStats
        
        Normalize["normalized = (audio - mean) / std"]
        ComputeStats --> Normalize
        
        StoreParams["norm_params = {'mean': mean, 'std': std}"]
        ComputeStats --> StoreParams
        
        ReturnNorm["Return (normalized, norm_params)"]
        Normalize --> ReturnNorm
        StoreParams --> ReturnNorm
    end
    
    subgraph "Denormalization Flow"
        NormAudio["Normalized Audio"]
        NormParams["norm_params dict"]
        
        Denorm["denormalized = audio * std + mean"]
        NormAudio --> Denorm
        NormParams --> Denorm
        
        ReturnDenorm["Return denormalized audio"]
        Denorm --> ReturnDenorm
    end
```

### normalize_audio Function

Normalizes audio using channel-averaged statistics for consistent scale across different recordings.

**Algorithm:**
1. Compute mono mix by averaging all channels [utils/audio_utils.py:66]()
2. Calculate mean and standard deviation from mono [utils/audio_utils.py:67]()
3. Apply z-score normalization: `(audio - mean) / std` [utils/audio_utils.py:68]()
4. Return normalized audio and parameters for later reversal

**Usage Pattern:**

| Context | Normalization Applied | Purpose |
|---------|----------------------|---------|
| **Training** | Not typically used | Raw audio preserves dynamic range |
| **Inference** | Optional (config-controlled) | Enables consistent model behavior [inference.py:104-106]() |
| **Validation** | Optional (config-controlled) | Matches training conditions |

Sources: [utils/audio_utils.py:50-68]()

### denormalize_audio Function

Reverses normalization by applying stored parameters to restore original audio scale.

**Algorithm:**
```
denormalized = audio * norm_params["std"] + norm_params["mean"]
```

**Key Properties:**
- **Exact Reversal**: Mathematically inverts normalization [utils/audio_utils.py:87]()
- **Scale Restoration**: Returns audio to original amplitude range
- **Required for Output**: Used after inference to produce properly scaled results [inference.py:140-142]()

Sources: [utils/audio_utils.py:71-87]()

## Audio I/O During Inference

The inference pipeline uses a sophisticated approach to audio loading and saving that handles various formats and edge cases.

```mermaid
graph TB
    subgraph "Audio Loading (inference.py)"
        InputPath["Input Audio File"]
        
        LoadLibrosa["librosa.load(path, sr=sample_rate, mono=False)"]
        InputPath --> LoadLibrosa
        
        CheckMono{len(mix.shape)<br/>== 1?}
        LoadLibrosa --> CheckMono
        
        ExpandMono["mix = np.expand_dims(mix, axis=0)"]
        CheckMono -->|Yes| ExpandMono
        
        CheckConfig{num_channels<br/>== 2?}
        ExpandMono --> CheckConfig
        
        DuplicateChannel["mix = np.concatenate([mix, mix], axis=0)<br/>Convert mono to stereo"]
        CheckConfig -->|Yes| DuplicateChannel
        
        ProcessReady["Audio Ready for Processing<br/>Shape: (channels, length)"]
        CheckMono -->|No| ProcessReady
        DuplicateChannel --> ProcessReady
        CheckConfig -->|No| ProcessReady
    end
    
    subgraph "Audio Saving (inference.py)"
        EstimatesIn["Separated Audio<br/>(channels, length)"]
        
        CheckPeak{peak <= 1.0<br/>AND not FLOAT?}
        EstimatesIn --> CheckPeak
        
        UseFLAC["codec = 'flac'<br/>subtype = PCM_16<br/>Lossless compression"]
        CheckPeak -->|Yes| UseFLAC
        
        UseWAV["codec = 'wav'<br/>subtype = FLOAT<br/>No clipping"]
        CheckPeak -->|No| UseWAV
        
        WriteFile["sf.write(output_path, estimates.T, sr, subtype=subtype)"]
        UseFLAC --> WriteFile
        UseWAV --> WriteFile
    end
```

### Audio Loading Strategy

The inference pipeline uses `librosa.load` with specific configurations:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `sr` | From config (typically 44100) | Automatic resampling to model's expected rate [inference.py:87]() |
| `mono` | False | Preserve stereo information [inference.py:87]() |

**Mono to Stereo Conversion:**
- Detected when `mix.shape` is 1D [inference.py:94]()
- Audio is duplicated to both channels if model expects stereo [inference.py:97-99]()
- Prevents dimension mismatch errors during processing

Sources: [inference.py:79-100]()

### Audio Saving Strategy

The system intelligently selects output format based on audio characteristics:

**Format Selection Logic:**
```python
peak = float(np.abs(estimates).max())
if peak <= 1.0 and args.pcm_type != 'FLOAT':
    codec = "flac"  # Lossless compression for normal range
else:
    codec = "wav"   # Preserve out-of-range values without clipping
```

**Format Comparison:**

| Condition | Format | Subtype | Rationale |
|-----------|--------|---------|-----------|
| Peak ≤ 1.0 | FLAC | PCM_16 (configurable) | Lossless compression, smaller files [inference.py:145-146]() |
| Peak > 1.0 | WAV | FLOAT | Avoid clipping, preserve full dynamic range [inference.py:148]() |

**Note:** Audio is transposed back to `(time, channels)` before saving: `estimates.T` [inference.py:170]()

Sources: [inference.py:144-170]()

## Spectrogram Visualization

The module provides three visualization functions for analyzing audio in the time-frequency domain.

```mermaid
graph TB
    subgraph "Visualization Functions"
        Func1["draw_spectrogram<br/>(STFT-based)"]
        Func2["draw_mel_spectrogram<br/>(Mel-scale)"]
        Func3["draw_2_mel_spectrogram<br/>(Comparison view)"]
    end
    
    subgraph "draw_spectrogram Flow"
        Input1["waveform: (time, channels)<br/>sample_rate: int<br/>length: float (seconds)<br/>output_file: str"]
        
        ConvertMono1["x.mean(axis=-1)<br/>Convert to mono"]
        Input1 --> ConvertMono1
        
        STFT["X = librosa.stft(x)<br/>Short-Time Fourier Transform"]
        ConvertMono1 --> STFT
        
        ToDB1["Xdb = librosa.amplitude_to_db(abs(X))<br/>Convert to dB scale"]
        STFT --> ToDB1
        
        Plot1["librosa.display.specshow<br/>cmap='plasma'<br/>y_axis='linear'"]
        ToDB1 --> Plot1
        
        Save1["plt.savefig(output_file)"]
        Plot1 --> Save1
    end
    
    subgraph "draw_mel_spectrogram Flow"
        Input2["waveform, sample_rate,<br/>length, output_file"]
        
        ConvertMono2["mono = waveform.mean(axis=-1)"]
        Input2 --> ConvertMono2
        
        MelSpec["S = librosa.feature.melspectrogram<br/>(y=mono, sr=sample_rate)"]
        ConvertMono2 --> MelSpec
        
        ToDB2["S_db = librosa.power_to_db(S)"]
        MelSpec --> ToDB2
        
        Plot2["librosa.display.specshow<br/>y_axis='mel'"]
        ToDB2 --> Plot2
        
        Waveform["plot_waveform_basic<br/>Companion waveform plot"]
        Plot2 --> Waveform
        
        Save2["Save spectrogram + waveform"]
        Waveform --> Save2
    end
```

### draw_spectrogram Function

Creates a linear-frequency STFT spectrogram suitable for technical analysis.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `waveform` | np.ndarray | Shape `(time, channels)` - note this is opposite of standard internal format |
| `sample_rate` | int | Sampling rate in Hz |
| `length` | float | Duration in seconds to include in spectrogram |
| `output_file` | str | Output image path |

**Processing Steps:**
1. Truncate to specified `length` [utils/audio_utils.py:113]()
2. Convert to mono by averaging channels [utils/audio_utils.py:114]()
3. Compute STFT using `librosa.stft` [utils/audio_utils.py:114]()
4. Convert magnitude to dB scale [utils/audio_utils.py:115]()
5. Display with 'plasma' colormap and linear frequency axis [utils/audio_utils.py:118-125]()

**Usage in Inference:**
```python
if args.draw_spectro > 0:
    draw_spectrogram(estimates.T, sr, args.draw_spectro, output_img_path)
```

Sources: [utils/audio_utils.py:90-130](), [inference.py:173-176]()

### draw_mel_spectrogram Function

Creates a mel-scale spectrogram with perceptually-relevant frequency bins, plus a companion waveform plot.

**Differences from draw_spectrogram:**

| Feature | draw_spectrogram | draw_mel_spectrogram |
|---------|-----------------|---------------------|
| Frequency Scale | Linear | Mel (perceptual) [utils/audio_utils.py:337]() |
| Transform | STFT | Mel spectrogram [utils/audio_utils.py:322-325]() |
| Additional Output | None | Waveform plot via `plot_waveform_basic` [utils/audio_utils.py:347]() |
| Frequency Representation | Full spectrum | 128 mel bins (default) |

**Mel Scale Advantages:**
- Better represents human frequency perception
- More compact representation
- Emphasizes lower frequencies where music energy concentrates

Sources: [utils/audio_utils.py:296-348]()

### draw_2_mel_spectrogram Function

Creates side-by-side comparison visualizations for estimated vs. original audio, generating two separate images.

**Output Images:**

1. **Spectrograms Image** (`{output_base}_spectrograms.jpg`):
   - 2 rows: Estimated (top) and Original (bottom)
   - Mel-scale spectrograms with 128 bins [utils/audio_utils.py:187-191]()
   - Plasma colormap for visibility

2. **Waveforms Image** (`{output_base}_waveforms.jpg`):
   - 2 rows: Estimated and Original waveforms
   - Time-domain amplitude visualization [utils/audio_utils.py:232-279]()
   - Filled area under curve for emphasis

**Optimization Features:**

| Long Audio Handling | Implementation |
|--------------------|----------------|
| **Decimation** | For audio > 60 seconds, take every 2nd sample [utils/audio_utils.py:171-174]() |
| **Plot Simplification** | For > 100k samples, plot every 10th point [utils/audio_utils.py:245-254]() |
| **Reduced DPI** | Save at 150 DPI instead of default [utils/audio_utils.py:228]() |

Sources: [utils/audio_utils.py:132-294]()

### plot_waveform_basic Function

Renders a simple waveform visualization with customizable themes.

**Supported Themes:**

| Theme | Background | Waveform Color | Use Case |
|-------|------------|---------------|----------|
| `'dark'` | #0f0f0f | #00ff88 | Default, good for presentations [utils/audio_utils.py:357]() |
| `'light'` | white | #2563eb | Documentation, printing [utils/audio_utils.py:358]() |
| `'purple'` | #1a1a2e | #e94560 | Alternative aesthetic [utils/audio_utils.py:359]() |

**Rendering Features:**
- Fill area under waveform for visual prominence [utils/audio_utils.py:369]()
- Grid overlay for reference [utils/audio_utils.py:379]()
- Time axis in seconds [utils/audio_utils.py:366]()
- High DPI output (200 DPI) [utils/audio_utils.py:385]()

Sources: [utils/audio_utils.py:350-389]()

## Integration with System Components

### Usage in Inference Pipeline

```mermaid
graph LR
    Load["librosa.load<br/>Load audio file"]
    
    Norm["normalize_audio<br/>(optional)"]
    Load --> Norm
    
    Demix["demix function<br/>Process with model"]
    Norm --> Demix
    
    Denorm["denormalize_audio<br/>(if normalized)"]
    Demix --> Denorm
    
    Save["sf.write<br/>Save separated stems"]
    Denorm --> Save
    
    Viz["draw_spectrogram<br/>(optional)"]
    Save --> Viz
```

**Configuration Controls:**

| Feature | Config Key | Location |
|---------|-----------|----------|
| Normalization | `config.inference.normalize` | [inference.py:104-106]() |
| Spectrogram | `args.draw_spectro` | [inference.py:173]() |
| PCM Type | `args.pcm_type` | [inference.py:145-150]() |

Sources: [inference.py:29-178]()

### Usage in Dataset Loading

During training, the dataset uses direct `soundfile` reads for efficiency:

```mermaid
graph TB
    GetItem["MSSDataset.__getitem__"]
    
    LoadChunk["load_chunk<br/>sf.read with offset"]
    GetItem --> LoadChunk
    
    Augment["augm_data<br/>Apply augmentations"]
    LoadChunk --> Augment
    
    Stack["torch.stack<br/>Batch creation"]
    Augment --> Stack
    
    Return["Return (sources, mix)"]
    Stack --> Return
```

**No Normalization in Training:** The training pipeline does not use `normalize_audio` by default, preserving the original dynamic range for the model to learn from [utils/dataset.py:1-990]().

Sources: [utils/dataset.py:100-116](), [utils/dataset.py:822-852]()

### Usage in Validation

The validation pipeline inherits inference utilities for consistent audio handling:

- Audio loading via `librosa` or `soundfile`
- Optional normalization matching training/inference settings
- Metrics computation on raw or normalized audio
- No spectrogram generation (performance optimization)

Sources: [inference.py:1-230]()

## File Format Support

### Supported Input Formats

The system supports multiple audio formats through `librosa` and `soundfile`:

| Format | Extension | Loading Method | Notes |
|--------|-----------|---------------|-------|
| WAV | .wav | `librosa.load` or `sf.read` | Uncompressed, fastest |
| FLAC | .flac | `librosa.load` or `sf.read` | Lossless compression |
| MP3 | .mp3 | `librosa.load` | Lossy, decoded on-the-fly |

**Dataset File Type Handling:**

The dataset searches for audio files in order: `['wav', 'flac']` [utils/dataset.py:188]().

Sources: [utils/dataset.py:188](), [inference.py:57-60]()

### Output Format Selection

The inference system automatically selects the optimal output format:

**Decision Tree:**
```
if peak_amplitude <= 1.0 AND pcm_type != 'FLOAT':
    output_format = FLAC (with configurable PCM subtype)
else:
    output_format = WAV (FLOAT subtype)
```

**Common PCM Subtypes:**

| Subtype | Bit Depth | Range | Use Case |
|---------|-----------|-------|----------|
| `PCM_16` | 16-bit | [-1, 1] | Standard quality, small files |
| `PCM_24` | 24-bit | [-1, 1] | Higher quality |
| `FLOAT` | 32-bit float | Unlimited | Prevents clipping, larger files |

Sources: [inference.py:144-170]()

## Error Handling and Edge Cases

### Distributed Training Awareness

All utility functions check for distributed training context before printing:

```python
should_print = not dist.is_initialized() or dist.get_rank() == 0
```

This prevents duplicate log messages when multiple processes are running [utils/audio_utils.py:33]().

### Mono/Stereo Handling

| Scenario | Handling | Code Location |
|----------|----------|---------------|
| Load mono, model expects stereo | Duplicate channel [inference.py:97-99]() |
| Load mono during training | Expand dims to (1, length) [utils/dataset.py:114-116]() |
| Save multi-channel | Transpose to (time, channels) [inference.py:170]() |

### Zero Padding for Short Files

When audio files are shorter than `chunk_size`:

1. Read entire file [utils/dataset.py:106]()
2. Create zero-padding array matching shape [utils/dataset.py:109-111]()
3. Concatenate along time axis [utils/dataset.py:112]()

This ensures consistent tensor shapes for batch processing.

Sources: [utils/dataset.py:105-116](), [inference.py:94-99](), [utils/audio_utils.py:33]()

## Performance Considerations

### Memory Efficiency

| Operation | Memory Impact | Optimization |
|-----------|---------------|--------------|
| Spectrogram generation | High (STFT matrices) | Decimation for long audio [utils/audio_utils.py:171-174]() |
| Waveform plotting | Medium | Plot every Nth sample for large files [utils/audio_utils.py:245-254]() |
| Audio loading | Variable | Chunk-based loading in datasets [utils/dataset.py:100-116]() |

### I/O Optimization

**Soundfile vs. Librosa:**
- `soundfile` is faster for direct reads without resampling [utils/dataset.py:104]()
- `librosa` provides convenient resampling but is slower [inference.py:87]()

**Training Uses Soundfile:** Dataset loading uses `sf.read` for maximum throughput [utils/dataset.py:104]().

**Inference Uses Librosa:** Inference uses `librosa.load` for automatic resampling [inference.py:87]().

Sources: [utils/dataset.py:104](), [inference.py:87](), [utils/audio_utils.py:171-174]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)

</details>



This page documents the model architecture ecosystem in the Music Source Separation Training repository. The system supports 16+ different model architectures through a unified factory pattern, allowing flexible model selection via configuration files. Each architecture implements a specific approach to the source separation problem, from transformer-based attention mechanisms to state-space models and vision-inspired segmentation networks.

## Model Factory System

All models are instantiated through the `get_model_from_config` function in [utils/settings.py:274-375](), which provides a centralized factory pattern for model creation.

**Model Factory Dispatch Flow**

```mermaid
flowchart TD
    LoadConfig["load_config()<br>utils/settings.py:242-271"] --> GetModel["get_model_from_config()<br>utils/settings.py:274-375"]
    
    GetModel --> CheckType{"model_type<br>from config"}
    
    CheckType -->|"mdx23c"| MDX["TFC_TDF_net<br>models/mdx23c_tfc_tdf_v3.py"]
    CheckType -->|"htdemucs"| HTD["get_model()<br>models/demucs4ht.py"]
    CheckType -->|"mel_band_roformer"| MBR["MelBandRoformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_roformer"| BSR["BSRoformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"mel_band_conformer"| MBC["MelBandConformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_conformer"| BSC["BSConformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_mamba2"| Mamba["BSMamba2Model<br>models/bs_mamba2_code/bs_mamba2.py"]
    CheckType -->|"scnet"| SCN["SCNet<br>models/scnet/scnet.py"]
    CheckType -->|"scnet_tran"| SCT["SCNet_Tran<br>models/scnet/scnet_tran.py"]
    CheckType -->|"scnet_masked"| SCM["SCNet (masked)<br>models/scnet/scnet_masked.py"]
    CheckType -->|"apollo"| APL["BaseModel.apollo<br>models/look2hear/models"]
    CheckType -->|"bandit"| BND["MultiMaskMultiSourceBandSplitRNNSimple<br>models/bandit/core/model.py"]
    CheckType -->|"bandit_v2"| BNV["Bandit<br>models/bandit_v2/bandit.py"]
    CheckType -->|"segm_models"| SEG["Segm_Models_Net<br>models/segm_models.py"]
    CheckType -->|"torchseg"| TSG["Torchseg_Net<br>models/torchseg_models.py"]
    CheckType -->|"swin_upernet"| SWN["Swin_UperNet_Model<br>models/upernet_swin_transformers.py"]
    CheckType -->|"conformer"| CNF["ConformerMSS<br>models/conformer_model.py"]
```

The factory function reads a YAML configuration file, extracts the `model_type` parameter, and dynamically imports and instantiates the corresponding model class with configuration parameters.

Sources: [utils/settings.py:274-375](), [README.md:5-27]()

## Supported Model Architectures Overview

The repository implements 16+ model architectures organized into five categories:

| Category | Model Types | Key Characteristics |
|----------|-------------|---------------------|
| **Transformer-Based** | `bs_roformer`, `mel_band_roformer`, `bs_conformer`, `mel_band_conformer` | Band-split processing with attention mechanisms |
| **Hybrid Time-Frequency** | `htdemucs`, `apollo` | Combined time-domain and frequency-domain processing |
| **State-Space Models** | `bs_mamba2` | Mamba2 state-space model with bidirectional processing |
| **Vision-Inspired** | `mdx23c`, `segm_models`, `torchseg`, `swin_upernet` | CNN-based and segmentation architectures |
| **Specialized** | `scnet`, `scnet_tran`, `scnet_masked`, `bandit`, `bandit_v2` | Task-specific optimizations |

**Model Architecture Taxonomy**

```mermaid
flowchart TD
    Root["Model Architectures<br>16+ Implementations"]
    
    Root --> TF["Transformer-Based Models<br>4 variants"]
    Root --> HY["Hybrid Models<br>2 variants"]
    Root --> SS["State-Space Models<br>1 variant"]
    Root --> VI["Vision-Inspired Models<br>4 variants"]
    Root --> SP["Specialized Models<br>5+ variants"]
    
    TF --> TF1["BSRoformer<br>Fixed band splits"]
    TF --> TF2["MelBandRoformer<br>Mel-scale bands"]
    TF --> TF3["BSConformer<br>Conformer blocks"]
    TF --> TF4["MelBandConformer<br>Mel + Conformer"]
    
    HY --> HY1["HTDemucs4<br>Hybrid Transformer"]
    HY --> HY2["Apollo<br>Latest architecture"]
    
    SS --> SS1["BSMamba2Model<br>Bidirectional Mamba2"]
    
    VI --> VI1["TFC_TDF_net<br>MDX23C"]
    VI --> VI2["Segm_Models_Net<br>SMP encoders"]
    VI --> VI3["Torchseg_Net<br>Timm encoders"]
    VI --> VI4["Swin_UperNet_Model<br>Swin Transformer"]
    
    SP --> SP1["SCNet<br>Sparse compression"]
    SP --> SP2["SCNet_Tran<br>With transformer"]
    SP --> SP3["SCNet masked<br>Masked variant"]
    SP --> SP4["BandIt<br>Multi-band RNN"]
    SP --> SP5["BandIt v2<br>Improved version"]
```

Sources: [README.md:9-27](), [utils/settings.py:300-373]()

## Common Processing Pipeline

Most models follow a consistent time-frequency processing pipeline, though implementation details vary by architecture.

**Typical Forward Pass Pipeline**

```mermaid
flowchart TD
    Input["Raw Audio Input<br>shape: (batch, channels, time)"]
    
    Input --> STFT["torch.stft()<br>n_fft, hop_length, win_length"]
    STFT --> Complex["Complex Spectrogram<br>shape: (batch, channels, freq, time)"]
    
    Complex --> ModelProc["Model-Specific Processing"]
    
    subgraph ModelProc["Model-Specific Processing"]
        direction TB
        BandSplit["Band Splitting<br>(Roformer/Mamba2)"]
        Encoder["Encoder Blocks<br>(SCNet/MDX23C)"]
        Attention["Attention Layers<br>(Transformers)"]
        
        BandSplit -.-> Attention
        Encoder -.-> Attention
    end
    
    ModelProc --> MaskGen["Mask Generation<br>Complex-valued masks"]
    MaskGen --> Apply["Mask Application<br>complex_mask * stft_repr"]
    Apply --> ISTFT["torch.istft()<br>return_complex=False"]
    ISTFT --> Output["Separated Audio<br>shape: (batch, num_stems, channels, time)"]
```

The STFT parameters (`n_fft`, `hop_length`, `win_length`, `normalized`) are configurable in each model's YAML configuration file under the `audio` or `model` section.

**Key Differences Across Architectures:**

- **Roformer/Conformer models**: Use `BandSplit` module to partition frequency bins into bands before processing [models/bs_roformer/bs_roformer.py:273-304]()
- **Mamba2 model**: Uses `BandSplit` with `DEFAULT_FREQS_PER_BANDS` tuple [models/bs_mamba2_code/bs_mamba2.py:334-397]()
- **SCNet**: Applies sparse downsampling with different strides per frequency band [models/scnet/scnet.py:230-373]()
- **MDX23C**: Processes STFT directly without band splitting, using TFC-TDF blocks [models/mdx23c_tfc_tdf_v3.py:100-242]()
- **HTDemucs**: Uses both time-domain and frequency-domain branches with CrossTransformer [models/demucs4ht.py]()

Sources: [models/bs_roformer/bs_roformer.py:447-622](), [models/bs_mamba2_code/bs_mamba2.py:592-730](), [models/scnet/scnet.py:366-373]()

## Transformer-Based Models

The transformer-based model family includes four main variants that use attention mechanisms for source separation. All variants share a common architecture pattern: band splitting → hierarchical transformers → mask estimation.

### Band-Split RoFormer (BSRoformer)

The `BSRoformer` class [models/bs_roformer/bs_roformer.py:315-363]() implements fixed-band frequency splitting with Rotary Position Embeddings (RoPE).

**BSRoformer Architecture Flow**

```mermaid
flowchart TD
    Input["Audio Input<br>(batch, channels, time)"] --> STFT["torch.stft()"]
    STFT --> ViewReal["torch.view_as_real()<br>Convert complex to (real, imag)"]
    
    ViewReal --> Rearrange1["rearrange()<br>'b c f t p -> b t (f c p)'"]
    Rearrange1 --> BandSplit["BandSplit module<br>Split into DEFAULT_FREQS_PER_BANDS<br>~60 bands"]
    
    BandSplit --> Layers["Depth layers (configurable)"]
    
    subgraph Layers["Processing Layers"]
        direction LR
        TimeProc["Transformer (time)<br>with rotary_embed"]
        FreqProc["Transformer (freq)<br>with rotary_embed"]
        TimeProc --> FreqProc
    end
    
    Layers --> FinalNorm["RMSNorm"]
    FinalNorm --> MaskEst["MaskEstimator<br>Per-stem MLPs"]
    
    MaskEst --> Rearrange2["rearrange()<br>'b n t (f p) -> b n f t p'"]
    Rearrange2 --> ViewComplex["torch.view_as_complex()"]
    ViewComplex --> Multiply["Complex multiplication<br>mask * stft_repr"]
    Multiply --> ISTFT["torch.istft()"]
    ISTFT --> Output["Separated stems<br>(batch, num_stems, channels, time)"]
```

**Key Configuration Parameters** (from config files):

```yaml
model:
  dim: 384                      # Model dimension
  depth: 6                      # Number of transformer layers
  time_transformer_depth: 1     # Layers per time transformer
  freq_transformer_depth: 1     # Layers per frequency transformer
  dim_head: 64                  # Attention head dimension
  heads: 8                      # Number of attention heads
  attn_dropout: 0.1            # Attention dropout
  ff_dropout: 0.1              # Feedforward dropout
  flash_attn: true             # Use Flash Attention
  num_stems: 1                 # Number of output stems
```

The `DEFAULT_FREQS_PER_BANDS` tuple defines how many frequency bins belong to each band, progressively increasing from 2 bins per band at low frequencies to 128-129 bins at high frequencies.

Sources: [models/bs_roformer/bs_roformer.py:315-363](), [models/bs_roformer/bs_roformer.py:447-622](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Mel-Band RoFormer (MelBandRoformer)

The `MelBandRoformer` class [models/bs_roformer/mel_band_roformer.py:364-428]() uses mel-scale frequency bands computed via `librosa.filters.mel`.

**Key Differences from BSRoformer:**

| Component | BSRoformer | MelBandRoformer |
|-----------|------------|-----------------|
| Band calculation | Fixed `DEFAULT_FREQS_PER_BANDS` tuple | `librosa.filters.mel(num_bands=60)` |
| Band overlap | No overlap | Overlapping mel bands |
| Mask averaging | Direct application | Averaging for overlapped frequencies |
| Class location | `models/bs_roformer/bs_roformer.py` | `models/bs_roformer/mel_band_roformer.py` |

The mel-band approach provides better perceptual alignment since mel-scale approximates human frequency perception. Configuration parameters are similar to BSRoformer but add:

```yaml
model:
  num_bands: 60              # Number of mel bands
  dim_freqs_in: 1025         # STFT frequency dimension
  sample_rate: 44100         # Needed for mel filter bank
```

Sources: [models/bs_roformer/mel_band_roformer.py:364-428](), [models/bs_roformer/mel_band_roformer.py:480-668](), [docs/mel_roformer_experiments.md:1-21]()

### Conformer Models (BSConformer, MelBandConformer)

The Conformer variants (`BSConformer` and `MelBandConformer` in [models/bs_roformer/__init__.py]()) replace the transformer blocks with Conformer blocks, which combine convolution and attention for improved local and global modeling.

**Conformer Block Structure** differs from standard Transformer:
- Macaron-Net style feedforward layers (before and after attention)
- Depthwise separable convolutions for local context
- Multi-head self-attention with relative positional encoding
- GLU-based feedforward layers

The Conformer models use identical band-splitting strategies as their Roformer counterparts but substitute `Conformer` blocks for `Transformer` blocks in the processing pipeline.

There is also a standalone `ConformerMSS` class [models/conformer_model.py:361-368]() which wraps a `NeuralModel` core with STFT processing.

Sources: [models/bs_roformer/__init__.py](), [models/conformer_model.py](), [README.md:23]()

## State-Space Models

### BSMamba2 (BSMamba2Model)

The `BSMamba2Model` class [models/bs_mamba2_code/bs_mamba2.py:400-731]() implements band-split processing with Mamba2 state-space models instead of transformers. Mamba models provide efficient sequence modeling with linear complexity.

**BSMamba2 Module Type Selection**

```mermaid
flowchart TD
    Config["Config parameter:<br>module_type"] --> Choice{"module_type value"}
    
    Choice -->|"transformer"| Trans["Transformer blocks<br>Time + Freq dimensions<br>with RotaryEmbedding"]
    Choice -->|"mamba"| M1["MambaBlock with Mamba<br>Bidirectional processing"]
    Choice -->|"mamba2"| M2["MambaBlock with Mamba2<br>Bidirectional processing<br>expand=4"]
    Choice -->|"mamba2-roformer"| Hybrid["MambaBlock (time) +<br>Transformer (freq)<br>Hybrid approach"]
    
    Trans --> Layers["depth layers"]
    M1 --> Layers
    M2 --> Layers
    Hybrid --> Layers
    
    Layers --> Output["Final output"]
```

**Key Classes and Configuration:**

- `MambaBlock` [models/bs_mamba2_code/bs_mamba2.py:93-161](): Wraps Mamba/Mamba2 mixers with bidirectional processing
- `BandSplit` [models/bs_mamba2_code/bs_mamba2.py:264-284](): Same band-splitting as Roformer models
- `MaskEstimator` [models/bs_mamba2_code/bs_mamba2.py:306-331](): Per-band mask generation

Configuration parameters:
```yaml
model:
  dim: 256
  depth: 6                        # Number of processing layers
  module_type: mamba2             # transformer | mamba | mamba2 | mamba2-roformer
  mamba_gmlp: false              # Add GatedMLP after Mamba blocks
  time_module_depth: 1
  freq_module_depth: 1
  stft_n_fft: 2048
  stft_hop_length: 441
  num_stems: 1
```

The `forward` method [models/bs_mamba2_code/bs_mamba2.py:592-730]() computes both time-domain L1 loss and multi-resolution STFT loss during training, similar to Roformer models.

Sources: [models/bs_mamba2_code/bs_mamba2.py:400-731](), [configs/config_bs_mamba2_vocals.yaml:1-104]()

## Specialized Architectures

### SCNet Family (SCNet, SCNet_Tran, SCNet masked)

The SCNet family implements sparse compression with band-specific downsampling. The base `SCNet` class [models/scnet/scnet.py:230-373]() uses a U-Net style encoder-decoder with frequency-band-specific compression ratios.

**SCNet Architecture Components**

```mermaid
flowchart TD
    Input["STFT Input<br>(batch, channels*2, freq, time)"] --> SD["Sparse Downsample Layers"]
    
    subgraph SD["Encoder: Sparse Downsample"]
        SD1["SD Layer 0<br>band_SR[0], stride[0]=1<br>dims[0]=4"]
        SD2["SD Layer 1<br>band_SR[1], stride[1]=4<br>dims[1]=32"]
        SD3["SD Layer 2<br>band_SR[2], stride[2]=16<br>dims[2]=64"]
        SD4["SD Layer 3<br>dims[3]=128"]
        
        SD1 --> SD2 --> SD3 --> SD4
    end
    
    SD4 --> Bottleneck["TFGridNet Separation<br>Dual-Path RNN<br>num_dplayer=6"]
    
    subgraph SU["Decoder: Sparse Upsample + Fusion"]
        SU1["SU Layer 0<br>+ skip connection"]
        SU2["SU Layer 1<br>+ skip connection"]
        SU3["SU Layer 2<br>+ skip connection"]
        
        Bottleneck --> SU1 --> SU2 --> SU3
    end
    
    SU3 --> Output["Output masks<br>per source"]
```

**SCNet Variants:**

| Variant | Class | Key Feature | Location |
|---------|-------|-------------|----------|
| **SCNet** | `SCNet` | Base architecture with dual-path RNN | [models/scnet/scnet.py:230-373]() |
| **SCNet_Tran** | `SCNet_Tran` | Uses transformer instead of RNN in bottleneck | [models/scnet/scnet_tran.py]() |
| **SCNet masked** | `SCNet` (masked variant) | Masked convolutions for improved performance | [models/scnet/scnet_masked.py]() |

Configuration parameters define band compression:
```yaml
model:
  dims: [4, 32, 64, 128]           # Channel dimensions at each layer
  band_SR: [0.175, 0.392, 0.433]   # Band split ratios
  band_stride: [1, 4, 16]          # Compression stride per band
  band_kernel: [3, 4, 16]          # Kernel sizes
  num_dplayer: 6                   # Dual-path RNN layers
  nfft: 4096
  hop_size: 1024
```

The `band_SR` parameter defines frequency band boundaries, and `band_stride` controls compression: low frequencies (stride=1) preserve detail, high frequencies (stride=16) compress aggressively.

Sources: [models/scnet/scnet.py:230-373](), [configs/config_vocals_scnet.yaml:1-80](), [models/scnet/separation.py:86-113]()

### BandIt Models (BandIt, BandIt v2)

The BandIt architecture (`MultiMaskMultiSourceBandSplitRNNSimple` in [models/bandit/core/model.py]()) uses multi-band processing with RNN-based modeling. BandIt v2 (`Bandit` in [models/bandit_v2/bandit.py]()) provides an improved version.

Key features:
- Multi-band frequency splitting
- RNN (LSTM/GRU) for temporal modeling
- Multiple mask estimation heads for different sources
- Efficient processing for real-time applications

Sources: [models/bandit/core/model.py](), [models/bandit_v2/bandit.py](), [README.md:18]()

## Hybrid Models

### HTDemucs (HTDemucs4)

The `HTDemucs` model (accessed via `get_model()` in [models/demucs4ht.py]()) implements a hybrid architecture combining time-domain and frequency-domain processing with CrossTransformer attention.

**HTDemucs Hybrid Architecture:**

The model processes audio in both time and frequency domains simultaneously:
- **Time encoder/decoder**: Processes raw waveform directly
- **Frequency encoder/decoder**: Processes STFT representation
- **CrossTransformer**: Bridges time and frequency representations in the bottleneck

Configuration is loaded via `OmegaConf` (not standard YAML):
```python
config = OmegaConf.load(config_path)  # For htdemucs only
```

Key characteristics:
- Dual processing streams (time + frequency)
- CrossTransformer for cross-domain attention
- Pre-trained models available from Facebook Research
- Typically used for 4-stem or 6-stem separation

Sources: [models/demucs4ht.py](), [utils/settings.py:263-264](), [utils/settings.py:303-305]()

### Apollo

The `Apollo` model (accessed via `BaseModel.apollo()` in [models/look2hear/models]()) represents a recent architecture designed for audio restoration and source separation tasks.

Configuration example:
```python
model = BaseModel.apollo(**config.model)  # Factory method
```

Apollo is particularly suited for audio restoration tasks like MP3 artifact removal and quality enhancement.

Sources: [models/look2hear/models](), [utils/settings.py:351-353](), [docs/pretrained_models.md:33]()

## Vision-Inspired Models

These models treat spectrograms as 2D images and apply computer vision architectures.

### MDX23C (TFC_TDF_net)

The `TFC_TDF_net` class [models/mdx23c_tfc_tdf_v3.py:141-242]() implements the TFC-TDF v3 architecture from the SDX23 challenge.

**TFC-TDF Block Structure:**

```mermaid
flowchart TD
    Input["Spectrogram Input"] --> FirstConv["First convolution"]
    
    FirstConv --> Encoder["Encoder Branch"]
    subgraph Encoder
        E1["TFC_TDF block<br>TFC: 2D conv<br>TDF: Linear on freq"]
        E2["Downscale 2x"]
        E3["TFC_TDF block"]
        E4["Downscale 2x"]
        E1 --> E2 --> E3 --> E4
    end
    
    E4 --> Bottleneck["Bottleneck<br>TFC_TDF blocks"]
    
    Bottleneck --> Decoder["Decoder Branch"]
    subgraph Decoder
        D1["Upscale 2x"]
        D2["+ Skip connection"]
        D3["TFC_TDF block"]
        D4["Upscale 2x"]
        D5["+ Skip connection"]
        D6["TFC_TDF block"]
        D1 --> D2 --> D3 --> D4 --> D5 --> D6
    end
    
    D6 --> Final["Final conv"]
    Final --> Output["Separated masks"]
```

The `TFC` (Temporal Feature-wise Convolution) and `TDF` (Time-Domain Feedback) blocks are defined in [models/mdx23c_tfc_tdf_v3.py:100-138]().

Sources: [models/mdx23c_tfc_tdf_v3.py:100-242]()

### Segmentation Models (Segm_Models_Net, Torchseg_Net)

The `Segm_Models_Net` [models/segm_models.py:52-255]() and `Torchseg_Net` [models/torchseg_models.py:52-255]() classes wrap image segmentation architectures.

**Supported Encoders:**
- `Segm_Models_Net`: Uses `segmentation_models_pytorch` library with encoders like ResNet, EfficientNet, VGG, etc.
- `Torchseg_Net`: Uses `timm` library with 800+ encoder options

**Supported Decoders:**
- UNet
- UNet++
- FPN (Feature Pyramid Network)
- PSPNet
- DeepLabV3/DeepLabV3+
- MANet
- Linknet
- PAN (Pyramid Attention Network)

Processing flow:
1. Convert STFT to "image" format via `cac2cws()` function [models/segm_models.py:6-50]()
2. Apply encoder-decoder architecture
3. Convert back via `cws2cac()` function
4. Inverse STFT to audio

Sources: [models/segm_models.py:52-255](), [models/torchseg_models.py:52-255]()

### Swin Upernet (Swin_UperNet_Model)

The `Swin_UperNet_Model` class [models/upernet_swin_transformers.py]() uses Swin Transformer as the encoder with UperNet decoder, adapting vision transformers for audio separation.

Key features:
- Swin Transformer encoder (hierarchical vision transformer)
- UperNet decoder with multi-scale feature fusion
- Pre-trained on ImageNet, fine-tuned for audio

Sources: [models/upernet_swin_transformers.py](), [utils/settings.py:333-335]()

## Model Selection via Configuration

Models are selected via the `--model_type` argument in training/inference commands or the `model_type` parameter in configuration files. The factory function `get_model_from_config()` [utils/settings.py:274-375]() handles instantiation.

**Complete Model Type Reference:**

| Model Type Key | Class Name | Module Path |
|----------------|------------|-------------|
| `mdx23c` | `TFC_TDF_net` | `models/mdx23c_tfc_tdf_v3.py` |
| `htdemucs` | `get_model()` | `models/demucs4ht.py` |
| `segm_models` | `Segm_Models_Net` | `models/segm_models.py` |
| `torchseg` | `Torchseg_Net` | `models/torchseg_models.py` |
| `mel_band_roformer` | `MelBandRoformer` | `models/bs_roformer/__init__.py` |
| `bs_roformer` | `BSRoformer` | `models/bs_roformer/__init__.py` |
| `mel_band_conformer` | `MelBandConformer` | `models/bs_roformer/__init__.py` |
| `bs_conformer` | `BSConformer` | `models/bs_roformer/__init__.py` |
| `swin_upernet` | `Swin_UperNet_Model` | `models/upernet_swin_transformers.py` |
| `bandit` | `MultiMaskMultiSourceBandSplitRNNSimple` | `models/bandit/core/model.py` |
| `bandit_v2` | `Bandit` | `models/bandit_v2/bandit.py` |
| `scnet` | `SCNet` | `models/scnet/scnet.py` |
| `scnet_tran` | `SCNet_Tran` | `models/scnet/scnet_tran.py` |
| `scnet_masked` | `SCNet` | `models/scnet/scnet_masked.py` |
| `apollo` | `BaseModel.apollo()` | `models/look2hear/models` |
| `bs_mamba2` | `BSMamba2Model` | `models/bs_mamba2_code/bs_mamba2.py` |
| `conformer` | `ConformerMSS` | `models/conformer_model.py` |

Example usage:
```bash
python train.py --model_type mel_band_roformer --config_path configs/config.yaml
```

The configuration file must match the model type. Each model has specific required parameters in its config (see [Configuration System](#11)).

Sources: [utils/settings.py:274-375](), [README.md:9-27](), [README.md:32-53]()

## Performance Characteristics

Model performance varies by architecture, task, and dataset. The following metrics are from MUSDB18HQ test set evaluations.

**Multi-Stem Separation (4 stems: bass, drums, vocals, other):**

| Model | Average SDR | Config | Checkpoint |
|-------|-------------|--------|------------|
| SCNet XL IHF | 10.08 | [config](config_musdb18_scnet_xl_more_wide_v5.yaml) | [weights](model_scnet_ep_36_sdr_10.0891.ckpt) |
| SCNet XL | 9.80 | [config](config_musdb18_scnet_xl.yaml) | [weights](model_scnet_ep_54_sdr_9.8051.ckpt) |
| SCNet Large | 9.70 | [config](config_musdb18_scnet_large.yaml) | [weights](model_scnet_sdr_9.3244.ckpt) |
| BS Roformer | 9.65 | [config](config_bs_roformer_384_8_2_485100.yaml) | [weights](model_bs_roformer_ep_17_sdr_9.6568.ckpt) |
| SCNet Small | 9.03 | [config](config_musdb18_scnet.yaml) | [weights](scnet_checkpoint_musdb18.ckpt) |
| Mel-Band Roformer | 8.94* | [config](config_mel_384_8_4_485100_big_fft_4096_skip_connect.yaml) | Large file (3GB+) |
| BS Mamba2 | 8.82 | [config](config_bs_mamba2_vocals.yaml) | [weights](bs_mamba2_vocals.ckpt) |
| HTDemucs4 | 9.16 | [config](config_musdb18_htdemucs.yaml) | [weights](955717e8-8726e21a.th) |
| MDX23C | 7.15 | [config](config_musdb18_mdx23c.yaml) | [weights](model_mdx23c_ep_168_sdr_7.0207.ckpt) |

*Note: Large model, potentially undertrained

**Vocal Separation (2 stems: vocals, other):**

| Model | SDR vocals | Config | Checkpoint |
|-------|-----------|--------|------------|
| Mel-Band Roformer (KJ) | 10.98 | [config](config_vocals_mel_band_roformer_kj.yaml) | [weights](MelBandRoformer.ckpt) |
| BS Roformer (viperx) | 10.87 | [config](model_bs_roformer_ep_317_sdr_12.9755.yaml) | [weights](model_bs_roformer_ep_317_sdr_12.9755.ckpt) |
| MDX23C | 10.17 | [config](config_vocals_mdx23c.yaml) | [weights](model_vocals_mdx23c_sdr_10.17.ckpt) |
| Segm Models | 9.77 | [config](config_vocals_segm_models.yaml) | [weights](model_vocals_segm_models_sdr_9.77.ckpt) |
| Mel-Band Roformer (viperx) | 9.67 | [config](model_mel_band_roformer_ep_3005_sdr_11.4360.yaml) | [weights](model_mel_band_roformer_ep_3005_sdr_11.4360.ckpt) |
| BS Mamba2 | 8.82 | [config](config_bs_mamba2_vocals.yaml) | [weights](bs_mamba2_vocals.ckpt) |
| HTDemucs4 | 8.78 | [config](config_vocals_htdemucs.yaml) | [weights](model_vocals_htdemucs_sdr_8.78.ckpt) |

**Performance Factors:**

- **SDR (Signal-to-Distortion Ratio)**: Primary metric, higher is better
- **Model Size**: Ranges from ~80MB (HTDemucs) to 3GB+ (large Mel-Roformers)
- **Computational Requirements**: SCNet models are most efficient; transformer models require more memory
- **Training Data**: Models trained on larger/diverse datasets generally perform better
- **Task Specificity**: Vocal-specific models outperform multi-stem models on vocals

For complete pretrained model catalog, see [Pretrained Models](#8.6).

Sources: [docs/pretrained_models.md:7-73]()

## Model Configuration Parameters

Each model architecture has specific configuration parameters in YAML files:

```yaml
# Example for SCNet configuration
model:
  sources:
    - drums
    - bass
    - other
    - vocals
  audio_channels: 2
  dims: [4, 32, 64, 128]  # Network width at each layer
  nfft: 4096
  hop_size: 1024
  win_size: 4096
  normalized: True
  band_SR: [0.175, 0.392, 0.433]  # Band proportions
  band_stride: [1, 4, 16]  # Compression rates
  band_kernel: [3, 4, 16]  # Kernel sizes
  conv_depths: [3, 2, 1]   # Convolution depths
  compress: 4
  conv_kernel: 3
  num_dplayer: 6  # Dual-path layers
  expand: 1
```

Sources: [configs/config_musdb18_scnet.yaml:1-42]()

## Hyperparameter Impact on Mel Roformer

Experiments with Mel-Band Roformer show the impact of various hyperparameters on performance:

| Parameter | Impact on Performance |
|-----------|------------------------|
| Model Dimension | Higher dimensions (256-384) yield better performance (8.2-8.9 SDR vs 5.1-6.7 SDR for 64-128) |
| Depth | Deeper models (6-8 layers) outperform shallow ones (2-4 layers) |
| FFT Size | Larger FFT sizes (4096) generally provide better results than smaller ones (2048) |
| Skip Connections | Models with skip connections typically perform better |
| Chunk Size | Larger chunk sizes (352800-485100 samples) usually lead to better performance |

Sources: [docs/mel_roformer_experiments.md:7-19]()

## Common Model Components

Despite architectural differences, several components are shared across models:

1. **STFT Processing**: All models convert audio to time-frequency domain
2. **Multi-resolution STFT Loss**: Most models use this during training
3. **Skip Connections**: Nearly all models incorporate some form of skip connections
4. **Mask-based Separation**: Models generate masks to extract sources rather than predicting sources directly

Sources: [models/bs_roformer/bs_roformer.py:595-617](), [models/bs_roformer/mel_band_roformer.py:645-667](), [models/scnet/scnet.py:366-373]()

---

# Page: Band-Split Roformer Models

# Band-Split Roformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [models/bs_roformer/bs_conformer.py](models/bs_roformer/bs_conformer.py)
- [models/bs_roformer/bs_roformer.py](models/bs_roformer/bs_roformer.py)
- [models/bs_roformer/mel_band_conformer.py](models/bs_roformer/mel_band_conformer.py)
- [models/bs_roformer/mel_band_roformer.py](models/bs_roformer/mel_band_roformer.py)

</details>



This page documents the Band-Split Roformer (BS-Roformer) and Mel-Band Roformer architectures, two transformer-based models for music source separation. These models split the frequency spectrum into bands, process each band with transformer blocks in both time and frequency dimensions, and estimate complex-valued masks for separation. For Conformer-based variants using similar band-splitting strategies, see [Conformer Models](#8.2).

**Sources:** [README.md:15-16](), [models/bs_roformer/bs_roformer.py:1-663](), [models/bs_roformer/mel_band_roformer.py:1-708]()

## Architecture Variants

The repository implements two band-split Roformer variants that differ in their frequency band organization strategy:

| Model Type | Key | Class Name | Band Strategy | Use Case |
|------------|-----|------------|---------------|----------|
| Band-Split Roformer | `bs_roformer` | `BSRoformer` | Fixed frequency bands | Standard separation tasks |
| Mel-Band Roformer | `mel_band_roformer` | `MelBandRoformer` | Mel-scale frequency bands | Perceptually-motivated separation |

**Key Differences:**

**BSRoformer** uses a predefined tuple of frequencies per band (`DEFAULT_FREQS_PER_BANDS`), dividing the spectrum into ~60 bands with increasing bandwidth at higher frequencies. This matches the original paper's approach.

**MelBandRoformer** uses librosa's mel filter bank to create overlapping mel-scale bands (`num_bands` parameter, default 60). Mel-scale spacing aligns with human auditory perception, with finer resolution at lower frequencies. Overlapping bands require averaging of estimated masks where bands overlap.

**Sources:** [models/bs_roformer/bs_roformer.py:328-337](), [models/bs_roformer/bs_roformer.py:340-663](), [models/bs_roformer/mel_band_roformer.py:337-708](), [models/bs_roformer/mel_band_roformer.py:421-441]()

## High-Level Architecture Flow

```mermaid
graph TB
    RawAudio["Raw Audio<br/>(b, s, t)"]
    STFT["STFT Transform<br/>torch.stft<br/>(b, f, t, c=2)"]
    BandSplit["BandSplit Module<br/>Split into bands<br/>(b, t, num_bands, d)"]
    
    subgraph "Transformer Processing (depth iterations)"
        LinearTrans["Optional Linear Transformer<br/>linear_transformer_depth"]
        TimeTrans["Time Transformer<br/>time_transformer_depth<br/>RotaryEmbedding"]
        FreqTrans["Frequency Transformer<br/>freq_transformer_depth<br/>RotaryEmbedding"]
    end
    
    MaskEst["Mask Estimators<br/>num_stems MLPs<br/>(b, n, f, t, c=2)"]
    ComplexMul["Complex Multiplication<br/>stft_repr * mask"]
    ISTFT["Inverse STFT<br/>torch.istft"]
    ReconAudio["Reconstructed Audio<br/>(b, n, s, t)"]
    
    RawAudio --> STFT
    STFT --> BandSplit
    BandSplit --> LinearTrans
    LinearTrans --> TimeTrans
    TimeTrans --> FreqTrans
    FreqTrans --> MaskEst
    MaskEst --> ComplexMul
    STFT -.->|"Original STFT"| ComplexMul
    ComplexMul --> ISTFT
    ISTFT --> ReconAudio
    
    style BandSplit fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaskEst fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: End-to-End Processing Pipeline**

Both architectures follow this general flow:
1. Transform raw audio to STFT representation
2. Split frequency bands and project to feature dimension
3. Apply hierarchical transformers along time and frequency axes
4. Generate per-stem complex masks via MLPs
5. Modulate STFT with masks and reconstruct via iSTFT

**Sources:** [models/bs_roformer/bs_roformer.py:465-627](), [models/bs_roformer/mel_band_roformer.py:498-657]()

## Core Components

### STFT Processing

Both models begin by converting raw audio to Short-Time Fourier Transform (STFT) representation:

**Configuration Parameters:**
- `stft_n_fft`: FFT size (default: 2048)
- `stft_hop_length`: Hop length (default: 512, ~10ms at 44.1kHz)
- `stft_win_length`: Window length (default: 2048)
- `stft_normalized`: Whether to normalize STFT (default: False)
- `stft_window_fn`: Window function (default: `torch.hann_window`)

The STFT produces complex-valued representations with shape `(batch, freq, time, complex=2)`. For stereo audio (`stereo=True`), channels are merged into the frequency dimension: `(batch, freq*channels, time, complex=2)`.

**Sources:** [models/bs_roformer/bs_roformer.py:415-423](), [models/bs_roformer/bs_roformer.py:496-521](), [models/bs_roformer/mel_band_roformer.py:412-417](), [models/bs_roformer/mel_band_roformer.py:529-541]()

### Band Splitting

```mermaid
graph LR
    subgraph "BSRoformer Band Split"
        STFT1["STFT Features<br/>(b, f*s, t, c=2)<br/>Flattened"]
        Split1["Split by<br/>freqs_per_bands"]
        Linear1["Per-band Linear<br/>RMSNorm + Linear"]
        Stack1["Stack Bands<br/>(b, t, num_bands, d)"]
    end
    
    subgraph "MelBandRoformer Band Split"
        STFT2["STFT Features<br/>(b, f*s, t, c=2)"]
        Index2["Index by<br/>freq_indices"]
        Linear2["Per-band Linear<br/>RMSNorm + Linear"]
        Stack2["Stack Bands<br/>(b, t, num_bands, d)"]
    end
    
    STFT1 --> Split1 --> Linear1 --> Stack1
    STFT2 --> Index2 --> Linear2 --> Stack2
```

**Diagram: Band Splitting Strategies**

The `BandSplit` module ([models/bs_roformer/bs_roformer.py:235-263](), [models/bs_roformer/mel_band_roformer.py:244-272]()) transforms frequency-domain features into per-band representations:

**BSRoformer Approach:**
1. Flatten complex STFT to `(batch, time, freq*channels*complex)`
2. Split into bands using `dim_inputs` tuple (e.g., `(4, 4, 4, ..., 256, 258)` for 2-channel audio with complex values)
3. Apply per-band normalization (`RMSNorm`) and linear projection to `dim`
4. Stack bands: `(batch, time, num_bands, dim)`

**MelBandRoformer Approach:**
1. Compute mel filter bank using `librosa.filters.mel` with `num_bands` mel bands
2. Binarize filter bank (`mel_filter_bank > 0`) to determine band membership
3. Create `freq_indices` mapping from flat array to band-specific indices
4. Index STFT features by `freq_indices` to gather band-specific frequencies (with potential overlap)
5. Apply per-band normalization and projection
6. Stack bands (overlapping frequencies appear in multiple bands)

**Sources:** [models/bs_roformer/bs_roformer.py:426-435](), [models/bs_roformer/bs_roformer.py:523-528](), [models/bs_roformer/mel_band_roformer.py:421-466](), [models/bs_roformer/mel_band_roformer.py:543-558]()

### Transformer Blocks

```mermaid
graph TB
    Input["Band Features<br/>(b, t, f, d)"]
    
    subgraph "Optional Linear Attention"
        LinAttn["LinearAttention<br/>Flatten (t,f) → n<br/>Process all positions"]
    end
    
    subgraph "Time Processing"
        Rearrange1["Rearrange<br/>b t f d → b f t d"]
        Pack1["Pack bands<br/>* t d"]
        TimeAttn["Attention<br/>+ RotaryEmbedding<br/>+ FeedForward"]
        Unpack1["Unpack"]
    end
    
    subgraph "Frequency Processing"
        Rearrange2["Rearrange<br/>b f t d → b t f d"]
        Pack2["Pack time<br/>* f d"]
        FreqAttn["Attention<br/>+ RotaryEmbedding<br/>+ FeedForward"]
        Unpack2["Unpack"]
    end
    
    Input --> LinAttn
    LinAttn --> Rearrange1
    Rearrange1 --> Pack1
    Pack1 --> TimeAttn
    TimeAttn --> Unpack1
    Unpack1 --> Rearrange2
    Rearrange2 --> Pack2
    Pack2 --> FreqAttn
    FreqAttn --> Unpack2
    Unpack2 --> Output["Output<br/>(b, t, f, d)"]
    
    SkipAdd["Skip Connections<br/>(if enabled)"]
    Input -.->|"skip_connection=True"| SkipAdd
    Output -.-> SkipAdd
```

**Diagram: Hierarchical Transformer Processing per Depth Layer**

Each depth layer consists of up to three sequential transformer blocks:

1. **Linear Transformer** (optional, `linear_transformer_depth > 0`): Processes all time-frequency positions jointly after flattening
2. **Time Transformer** (`time_transformer_depth`): Processes time dimension for each band independently
3. **Frequency Transformer** (`freq_transformer_depth`): Processes frequency (band) dimension for each time step independently

**Attention Module** ([models/bs_roformer/bs_roformer.py:78-123]()):
- Multi-head attention with `heads` and `dim_head`
- `RMSNorm` pre-normalization
- Rotary positional embeddings (`RotaryEmbedding`) for time/freq axes
- Gated attention output: `output = attention(q, k, v) * sigmoid(gates)`
- Optional flash attention (`flash_attn=True`)

**FeedForward Module** ([models/bs_roformer/bs_roformer.py:56-76]()):
- `RMSNorm` → `Linear(dim, dim*mult)` → `GELU` → `Dropout` → `Linear(dim*mult, dim)` → `Dropout`
- Default expansion factor `mult=4`

**Optional Skip Connections** (`skip_connection=True`): Each layer's output is added to all previous layers' outputs before processing.

**Sources:** [models/bs_roformer/bs_roformer.py:386-411](), [models/bs_roformer/bs_roformer.py:532-573](), [models/bs_roformer/mel_band_roformer.py:398-408](), [models/bs_roformer/mel_band_roformer.py:560-603]()

### Mask Estimation

```mermaid
graph TB
    Features["Processed Features<br/>(b, t, num_bands, d)"]
    Unbind["Unbind bands<br/>List of (b, t, d)"]
    
    subgraph "Per-Stem MLP (num_stems)"
        subgraph "Per-Band MLP"
            MLP1["MLP<br/>depth layers<br/>d → dim_in*2"]
            GLU1["GLU<br/>dim_in*2 → dim_in"]
        end
    end
    
    Concat["Concatenate bands<br/>(b, t, total_freq*c)"]
    Reshape["Reshape<br/>(b, n, f, t, c=2)"]
    Complex["View as complex<br/>(b, n, f, t)"]
    
    Features --> Unbind
    Unbind --> MLP1
    MLP1 --> GLU1
    GLU1 --> Concat
    Concat --> Reshape
    Reshape --> Complex
    
    style MLP1 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Mask Estimation Architecture**

The `MaskEstimator` module ([models/bs_roformer/bs_roformer.py:290-324](), [models/bs_roformer/mel_band_roformer.py:299-333]()) generates complex-valued masks for each stem:

**Process:**
1. Create `num_stems` separate mask estimators
2. For each stem, unbind band dimension: `(b, t, num_bands, d)` → list of `num_bands` tensors `(b, t, d)`
3. For each band, apply MLP:
   - `depth` layers with hidden dimension `dim * mlp_expansion_factor`
   - Output dimension: `dim_in * 2` (for real and imaginary parts)
   - Final GLU activation: `dim_in * 2` → `dim_in`
4. Concatenate all band outputs along frequency dimension
5. Reshape to `(batch, num_stems, freq, time, complex=2)`
6. Convert to complex-valued masks

**For MelBandRoformer**, estimated masks must be averaged where bands overlap:
- Use `scatter_add_` to sum masks into expanded STFT representation
- Divide by `num_bands_per_freq` to average overlapping estimates

**Sources:** [models/bs_roformer/bs_roformer.py:437-448](), [models/bs_roformer/bs_roformer.py:576-600](), [models/bs_roformer/mel_band_roformer.py:468-479](), [models/bs_roformer/mel_band_roformer.py:604-643]()

## Forward Pass Implementation

### BSRoformer Forward Pass

```python
def forward(
    self,
    raw_audio,           # (b, s, t) or (b, t)
    target=None,         # (b, n, s, t) for training
    active_stem_ids=None, # Optional stem subset
    return_loss_breakdown=False
):
```

**Key Steps** ([models/bs_roformer/bs_roformer.py:465-663]()):

1. **Input validation**: Ensure mono/stereo matches `self.stereo`
2. **STFT**: `torch.stft` with configured parameters → `(b, s, f, t, c=2)`
3. **Band split**: Merge channels into frequency, apply `BandSplit`
4. **Transformer layers**: Iterate `depth` times, applying linear/time/freq transformers
5. **Mask estimation**: Generate masks for active stems (or all stems if `active_stem_ids=None`)
6. **Complex multiplication**: `stft_repr * mask` element-wise
7. **DC filtering** (optional, `zero_dc=True`): Set DC bin to 0
8. **iSTFT**: `torch.istft` → `(b, n, s, t)`
9. **Loss computation** (if `target` provided): L1 time + multi-resolution STFT loss

**MPS Device Handling**: The code includes try-except blocks to handle MPS (Apple Silicon) devices, which may require CPU fallback for STFT operations.

**Sources:** [models/bs_roformer/bs_roformer.py:465-663]()

### MelBandRoformer Forward Pass

The MelBandRoformer forward pass ([models/bs_roformer/mel_band_roformer.py:498-708]()) follows a similar structure with these key differences:

1. **Band indexing**: Uses `freq_indices` buffer to gather band-specific frequencies from STFT
2. **Mask averaging**: After mask estimation, uses `scatter_add_` to sum overlapping masks, then divides by `num_bands_per_freq`
3. **Output length matching** (optional): If `match_input_audio_length=True`, pads output to match input length

**Sources:** [models/bs_roformer/mel_band_roformer.py:498-708]()

## Loss Computation

Both models compute a composite loss during training:

```mermaid
graph TB
    Recon["Reconstructed Audio<br/>(b, n, s, t)"]
    Target["Target Audio<br/>(b, n, s, t)"]
    
    L1Time["L1 Time Loss<br/>F.l1_loss(recon, target)"]
    
    subgraph "Multi-Resolution STFT Loss"
        Window1["Window size: 4096"]
        Window2["Window size: 2048"]
        Window3["Window size: 1024"]
        Window4["Window size: 512"]
        Window5["Window size: 256"]
        
        STFT1["torch.stft<br/>Compare spectrograms"]
        L1Freq["Sum L1 losses<br/>across resolutions"]
    end
    
    Recon --> L1Time
    Target --> L1Time
    
    Recon --> Window1 --> STFT1
    Target --> Window1
    Window1 --> L1Freq
    Window2 --> L1Freq
    Window3 --> L1Freq
    Window4 --> L1Freq
    Window5 --> L1Freq
    
    L1Time --> TotalLoss["Total Loss<br/>L1_time + weight * L1_freq"]
    L1Freq --> TotalLoss
```

**Diagram: Composite Loss Computation**

**Loss Components:**

1. **Time-Domain L1 Loss**: Direct L1 loss between reconstructed and target audio
   ```python
   loss = F.l1_loss(recon_audio, target_sel)
   ```

2. **Multi-Resolution STFT Loss**: L1 loss in frequency domain across multiple window sizes
   - Default window sizes: `(4096, 2048, 1024, 512, 256)`
   - Each resolution computes STFT of both reconstructed and target
   - Losses are summed across resolutions
   - Weighted by `multi_stft_resolution_loss_weight` (default: 1.0)

**Total Loss:**
```python
total_loss = loss + weighted_multi_resolution_loss
```

The multi-resolution STFT loss encourages the model to match target spectrograms at multiple time-frequency resolutions, improving perceptual quality.

**Sources:** [models/bs_roformer/bs_roformer.py:628-662](), [models/bs_roformer/mel_band_roformer.py:663-707]()

## Configuration Parameters

### Model Configuration

| Parameter | BSRoformer | MelBandRoformer | Description |
|-----------|------------|-----------------|-------------|
| `dim` | Required | Required | Feature dimension for transformer |
| `depth` | Required | Required | Number of hierarchical transformer layers |
| `stereo` | `False` | `False` | Whether to process stereo (2-channel) audio |
| `num_stems` | `1` | `1` | Number of separation targets |
| `time_transformer_depth` | `2` | `2` | Layers in time transformer |
| `freq_transformer_depth` | `2` | `2` | Layers in frequency transformer |
| `linear_transformer_depth` | `0` | `0` | Optional initial linear attention layers |
| `freqs_per_bands` | `DEFAULT_FREQS_PER_BANDS` | N/A | Tuple defining band frequencies (BSRoformer only) |
| `num_bands` | N/A | `60` | Number of mel bands (MelBandRoformer only) |
| `sample_rate` | N/A | `44100` | Sample rate for mel filter bank (MelBandRoformer only) |
| `dim_head` | `64` | `64` | Dimension per attention head |
| `heads` | `8` | `8` | Number of attention heads |
| `attn_dropout` | `0.` | `0.1` | Dropout in attention |
| `ff_dropout` | `0.` | `0.1` | Dropout in feedforward |
| `flash_attn` | `True` | `True` | Use flash attention optimization |
| `mask_estimator_depth` | `2` | `1` | MLP depth in mask estimator |
| `mlp_expansion_factor` | `4` | `4` | Hidden dim expansion in mask MLP |
| `use_torch_checkpoint` | `False` | `False` | Enable gradient checkpointing to save memory |
| `skip_connection` | `False` | `False` | Enable skip connections between layers |
| `zero_dc` | `True` | `True` | Zero out DC frequency bin |
| `match_input_audio_length` | N/A | `False` | Pad output to match input length (MelBandRoformer only) |

**Sources:** [models/bs_roformer/bs_roformer.py:343-377](), [models/bs_roformer/mel_band_roformer.py:340-376](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:11-43]()

### STFT Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `stft_n_fft` | `2048` | FFT size |
| `stft_hop_length` | `512` | Hop length (~11.6ms at 44.1kHz) |
| `stft_win_length` | `2048` | Window length |
| `stft_normalized` | `False` | Whether to normalize STFT |
| `stft_window_fn` | `torch.hann_window` | Window function |

**Sources:** [models/bs_roformer/bs_roformer.py:360-365](), [models/bs_roformer/mel_band_roformer.py:358-363]()

### Multi-Resolution Loss Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `multi_stft_resolution_loss_weight` | `1.0` | Weight for frequency-domain loss |
| `multi_stft_resolutions_window_sizes` | `(4096, 2048, 1024, 512, 256)` | Window sizes for multi-resolution STFT |
| `multi_stft_hop_size` | `147` | Hop length for multi-resolution STFT |
| `multi_stft_normalized` | `False` | Normalization for multi-resolution STFT |
| `multi_stft_window_fn` | `torch.hann_window` | Window function |

**Sources:** [models/bs_roformer/bs_roformer.py:369-373](), [models/bs_roformer/mel_band_roformer.py:366-370]()

## Key Implementation Details

### Memory Optimization

**Gradient Checkpointing** (`use_torch_checkpoint=True`): Trades compute for memory by recomputing activations during backward pass instead of storing them. Applied to:
- `BandSplit` module
- Linear transformer (if present)
- Time transformer
- Frequency transformer
- Mask estimators

Example usage: [models/bs_roformer/bs_roformer.py:525-528](), [models/bs_roformer/bs_roformer.py:539-567]()

### Skip Connections

When `skip_connection=True`, each transformer layer's output is added to all previous layers' outputs before processing:

```python
store = [None] * len(self.layers)
for i, transformer_block in enumerate(self.layers):
    if self.skip_connection:
        # Sum all previous layers
        for j in range(i):
            x = x + store[j]
    
    # Process current layer
    x = transformer_block(x)
    
    if self.skip_connection:
        store[i] = x
```

This can improve gradient flow and potentially speed up training.

**Sources:** [models/bs_roformer/bs_roformer.py:532-573](), [models/bs_roformer/mel_band_roformer.py:562-603]()

### Active Stem Selection

Both models support processing a subset of stems during inference via `active_stem_ids`:

```python
if active_stem_ids is None:
    heads = self.mask_estimators  # All stems
    stem_ids = list(range(len(self.mask_estimators)))
else:
    heads = [self.mask_estimators[i] for i in active_stem_ids]
    stem_ids = active_stem_ids
```

This allows selective separation when only specific stems are needed, reducing computation.

**Sources:** [models/bs_roformer/bs_roformer.py:576-582](), [models/bs_roformer/mel_band_roformer.py:604-610]()

### Default Band Configuration

The `DEFAULT_FREQS_PER_BANDS` for BSRoformer ([models/bs_roformer/bs_roformer.py:328-337]()) divides 1025 frequency bins (from 2048-point FFT) into ~60 bands:
- Low frequencies: 24 bands × 2 bins = 48 bins (0-2.1 kHz)
- Low-mid frequencies: 12 bands × 4 bins = 48 bins (2.1-4.2 kHz)
- Mid frequencies: 8 bands × 12 bins = 96 bins (4.2-8.7 kHz)
- High-mid frequencies: 8 bands × 24 bins = 192 bins (8.7-17.6 kHz)
- High frequencies: 8 bands × 48 bins = 384 bins (17.6-35.2 kHz)
- Very high frequencies: 2 bands of 128 and 129 bins = 257 bins (35.2-44.1 kHz)

This progressive increase in bandwidth reflects the decreasing perceptual resolution at higher frequencies.

**Sources:** [models/bs_roformer/bs_roformer.py:328-337](), [models/bs_roformer/bs_conformer.py:413-422]()

### Rotary Embeddings

Both architectures use rotary positional embeddings (`RotaryEmbedding`) for time and frequency axes independently:

```python
time_rotary_embed = RotaryEmbedding(dim=dim_head)
freq_rotary_embed = RotaryEmbedding(dim=dim_head)
```

These provide position information without requiring absolute position indices, and they work well with variable-length sequences.

**Sources:** [models/bs_roformer/bs_roformer.py:398-399](), [models/bs_roformer/mel_band_roformer.py:395-396]()

### Normalization Strategy

All models use `RMSNorm` (Root Mean Square Normalization) instead of LayerNorm:

```python
class RMSNorm(Module):
    def __init__(self, dim):
        super().__init__()
        self.scale = dim ** 0.5
        self.gamma = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        return F.normalize(x, dim=-1) * self.scale * self.gamma
```

RMSNorm is computationally simpler than LayerNorm (no mean subtraction) while providing similar regularization benefits.

**Sources:** [models/bs_roformer/bs_roformer.py:44-52](), [models/bs_roformer/mel_band_roformer.py:53-61]()

---

# Page: Conformer Models

# Conformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [models/bs_roformer/bs_conformer.py](models/bs_roformer/bs_conformer.py)
- [models/bs_roformer/bs_roformer.py](models/bs_roformer/bs_roformer.py)
- [models/bs_roformer/mel_band_conformer.py](models/bs_roformer/mel_band_conformer.py)
- [models/bs_roformer/mel_band_roformer.py](models/bs_roformer/mel_band_roformer.py)

</details>



## Purpose and Scope

This page documents the Conformer-based model architectures available in the Music Source Separation Training system. Conformer models combine self-attention mechanisms with convolutional layers to capture both global context and local patterns in audio spectrograms. The system provides two variants: **BS-Conformer** (Band-Split Conformer) with fixed frequency bands, and **Mel-Band Conformer** with mel-scale frequency bands.

For information about the related Band-Split RoFormer models that use pure transformer blocks instead of conformer blocks, see [Band-Split Roformer Models](#8.1). For other model architectures, see [Model Architectures](#8).

---

## Architecture Overview

Conformer models follow the same high-level structure as RoFormer models but replace transformer blocks with conformer blocks that integrate convolution modules. The processing pipeline consists of:

1. **STFT transformation** of raw audio into frequency-domain representation
2. **Band splitting** into frequency bands (fixed or mel-scale)
3. **Conformer processing** along time and frequency axes
4. **Mask estimation** for each stem/instrument
5. **Inverse STFT** to reconstruct separated audio

The key innovation is the **ConformerBlock**, which combines self-attention with depth-wise separable convolution in a Macaron-style feedforward configuration.

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Raw Audio<br/>(batch, channels, time)"]
        STFT["torch.stft()<br/>Complex STFT"]
        Reshape["Merge channels/freqs<br/>rearrange(b s f t c -> b (f s) t c)"]
    end
    
    subgraph "Band Splitting"
        BS_Choice{Band Split<br/>Strategy?}
        FixedBands["BandSplit<br/>Fixed freqs_per_bands"]
        MelBands["BandSplit<br/>Mel filter bank<br/>librosa.filters.mel"]
    end
    
    subgraph "Conformer Processing Layers"
        LinearOpt["Optional Linear Transformer<br/>linear_conformer_depth > 0"]
        TimeConf["Time-Axis Conformer<br/>time_conformer_depth layers<br/>Rotary embeddings"]
        FreqConf["Frequency-Axis Conformer<br/>freq_conformer_depth layers<br/>Rotary embeddings"]
        SkipConn["Optional Skip Connections<br/>Sum previous layer outputs"]
    end
    
    subgraph "Mask Generation"
        MaskEst["MaskEstimator<br/>Per-band MLPs"]
        MaskList["Per-stem masks<br/>mask_estimators[i]"]
        ComplexMul["Complex multiplication<br/>stft_repr * mask"]
    end
    
    subgraph "Reconstruction"
        ISTFT["torch.istft()<br/>Separate stems"]
        Output["Separated Audio<br/>(batch, stems, channels, time)"]
    end
    
    Input --> STFT
    STFT --> Reshape
    
    Reshape --> BS_Choice
    BS_Choice -->|bs_conformer| FixedBands
    BS_Choice -->|mel_band_conformer| MelBands
    
    FixedBands --> LinearOpt
    MelBands --> LinearOpt
    
    LinearOpt --> TimeConf
    TimeConf --> FreqConf
    FreqConf --> SkipConn
    SkipConn -->|depth iterations| LinearOpt
    
    SkipConn --> MaskEst
    MaskEst --> MaskList
    MaskList --> ComplexMul
    ComplexMul --> ISTFT
    ISTFT --> Output
    
    style TimeConf fill:#f9f9f9
    style FreqConf fill:#f9f9f9
    style MaskEst fill:#f0f0f0
```

**Sources:** [models/bs_roformer/bs_conformer.py:424-735](), [models/bs_roformer/mel_band_conformer.py:415-737]()

---

## Conformer Block Structure

The **ConformerBlock** is the core architectural component that distinguishes conformer models from transformer-based models. Each block consists of four sequential modules arranged in a specific order:

1. **First Macaron-style feedforward** (half-step)
2. **Multi-head self-attention** with rotary embeddings
3. **Convolution module** with depthwise separable convolution
4. **Second Macaron-style feedforward** (half-step)
5. **Output normalization** (RMSNorm)

All modules use residual connections (add input to output).

```mermaid
graph TB
    subgraph "ConformerBlock Forward Pass"
        X_in["Input x<br/>(batch, seq_len, dim)"]
        
        FF1["MacaronFF (scale=0.5)<br/>RMSNorm → Linear → GELU → Linear<br/>Output scaled by 0.5"]
        Add1["x = x + ff1(x)"]
        
        Attn["Attention Module<br/>RMSNorm → Q,K,V projection<br/>Rotary embeddings<br/>Flash attention<br/>Gated output"]
        Add2["x = x + attn(x)"]
        
        Conv["ConformerConvModule<br/>RMSNorm → Pointwise Conv<br/>GLU → Depthwise Conv<br/>BatchNorm → SiLU<br/>Pointwise Conv"]
        Add3["x = x + conv(x)"]
        
        FF2["MacaronFF (scale=0.5)<br/>Second feedforward<br/>Output scaled by 0.5"]
        Add4["x = x + ff2(x)"]
        
        Norm["RMSNorm<br/>Final normalization"]
        X_out["Output x"]
    end
    
    X_in --> FF1
    FF1 --> Add1
    Add1 --> Attn
    Attn --> Add2
    Add2 --> Conv
    Conv --> Add3
    Add3 --> FF2
    FF2 --> Add4
    Add4 --> Norm
    Norm --> X_out
    
    style FF1 fill:#f9f9f9
    style FF2 fill:#f9f9f9
    style Conv fill:#f0f0f0
    style Attn fill:#e8e8e8
```

**Sources:** [models/bs_roformer/bs_conformer.py:263-304](), [models/bs_roformer/mel_band_conformer.py:265-305]()

### Macaron-Style Feedforward

The **MacaronFF** module wraps a standard feedforward network but scales the output by 0.5. This design, inspired by Macaron networks, splits the feedforward computation into two half-steps that sandwich the attention layer, improving gradient flow and model capacity.

**Sources:** [models/bs_roformer/bs_conformer.py:231-240](), [models/bs_roformer/mel_band_conformer.py:233-241]()

### Convolution Module

The **ConformerConvModule** implements a depthwise separable convolution sequence:

1. **RMSNorm** normalization
2. **Pointwise convolution** (1x1) that expands channels by `expansion_factor` (default: 2)
3. **GLU activation** (Gated Linear Unit) that halves the channels
4. **Depthwise convolution** with configurable kernel size (default: 31)
5. **BatchNorm1d** normalization
6. **SiLU activation** (Sigmoid Linear Unit)
7. **Pointwise convolution** (1x1) that projects back to original dimension

The sequence is dimension-rearranged from `(batch, seq, dim)` to `(batch, dim, seq)` for convolution operations, then back.

**Sources:** [models/bs_roformer/bs_conformer.py:241-262](), [models/bs_roformer/mel_band_conformer.py:243-263]()

---

## BS-Conformer Model

The **BSConformer** class implements the Band-Split Conformer architecture with fixed frequency bands. It is instantiated with `model_type: bs_conformer` in configuration files.

### Class Structure

```mermaid
graph LR
    subgraph "BSConformer Class"
        Constructor["__init__()<br/>Initialize components"]
        Forward["forward()<br/>Main processing"]
    end
    
    subgraph "Core Components"
        BandSplit_Comp["BandSplit<br/>Per-band projections"]
        Layers["ModuleList layers<br/>depth iterations"]
        MaskEstimators["ModuleList mask_estimators<br/>num_stems masks"]
        FinalNorm["final_norm<br/>RMSNorm"]
    end
    
    subgraph "Each Layer Contains"
        OptLinear["Optional Transformer<br/>linear_conformer_depth"]
        TimeConf_Comp["Conformer<br/>time_conformer_depth"]
        FreqConf_Comp["Conformer<br/>freq_conformer_depth"]
    end
    
    Constructor --> BandSplit_Comp
    Constructor --> Layers
    Constructor --> MaskEstimators
    Constructor --> FinalNorm
    
    Layers --> OptLinear
    Layers --> TimeConf_Comp
    Layers --> FreqConf_Comp
    
    Forward --> BandSplit_Comp
    Forward --> Layers
    Forward --> MaskEstimators
```

**Sources:** [models/bs_roformer/bs_conformer.py:424-735]()

### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | Required | Feature dimension for conformer processing |
| `depth` | int | Required | Number of conformer layer iterations |
| `time_conformer_depth` | int | 2 | Number of conformer blocks per time-axis pass |
| `freq_conformer_depth` | int | 2 | Number of conformer blocks per frequency-axis pass |
| `linear_conformer_depth` | int | 0 | Optional linear attention blocks before conformer |
| `freqs_per_bands` | Tuple[int] | DEFAULT_FREQS_PER_BANDS | Frequency bin allocation per band |
| `ff_mult` | int | 4 | Feedforward expansion factor in conformer blocks |
| `conv_expansion_factor` | int | 2 | Channel expansion in convolution module |
| `conv_kernel_size` | int | 31 | Kernel size for depthwise convolution (must be odd) |
| `use_torch_checkpoint` | bool | False | Enable gradient checkpointing to reduce memory |
| `skip_connection` | bool | False | Add skip connections between layer outputs |

**Sources:** [models/bs_roformer/bs_conformer.py:426-462]()

### Default Frequency Bands

The `DEFAULT_FREQS_PER_BANDS` tuple defines the frequency bin allocation:

- **Low frequencies (0-96 Hz)**: 24 bands × 2 bins each = 48 bins
- **Mid-low frequencies**: 12 bands × 4 bins each = 48 bins  
- **Mid frequencies**: 8 bands × 12 bins each = 96 bins
- **Mid-high frequencies**: 8 bands × 24 bins each = 192 bins
- **High frequencies**: 8 bands × 48 bins each = 384 bins
- **Highest frequencies**: 2 bands × 128/129 bins = 257 bins

Total: 1025 frequency bins (matching default STFT with n_fft=2048)

**Sources:** [models/bs_roformer/bs_conformer.py:413-422]()

### Processing Flow

The forward pass implements axial processing along time and frequency dimensions:

```mermaid
graph TB
    Input["raw_audio input"]
    STFT_Proc["STFT Processing<br/>torch.stft → view_as_real<br/>Merge stereo into freq"]
    BandSplit_Proc["Band Splitting<br/>band_split(x)<br/>Shape: (b, t, bands, d)"]
    
    subgraph "Depth Loop (i = 0 to depth-1)"
        OptLinearProc["If linear_conformer_depth > 0:<br/>Flatten → Linear Transformer → Unflatten"]
        SkipAdd["If skip_connection:<br/>x += store[0:i]"]
        TimeProc["Time-axis Processing<br/>rearrange(b t f d -> b f t d)<br/>Pack → time_encoder → Unpack"]
        FreqProc["Frequency-axis Processing<br/>rearrange(b f t d -> b t f d)<br/>Pack → freq_encoder → Unpack"]
        Store["store[i] = x"]
    end
    
    FinalNorm_Proc["final_norm(x)"]
    MaskGen["Generate masks<br/>mask_estimators[stem_id](x)<br/>Stack masks"]
    ComplexMul_Proc["Complex multiply<br/>stft_repr * masks"]
    ISTFT_Proc["torch.istft<br/>Reconstruct audio"]
    Loss["Optional loss computation<br/>L1 + multi-STFT"]
    
    Input --> STFT_Proc
    STFT_Proc --> BandSplit_Proc
    BandSplit_Proc --> OptLinearProc
    OptLinearProc --> SkipAdd
    SkipAdd --> TimeProc
    TimeProc --> FreqProc
    FreqProc --> Store
    Store -->|Next iteration| OptLinearProc
    Store --> FinalNorm_Proc
    FinalNorm_Proc --> MaskGen
    MaskGen --> ComplexMul_Proc
    ComplexMul_Proc --> ISTFT_Proc
    ISTFT_Proc --> Loss
```

**Sources:** [models/bs_roformer/bs_conformer.py:560-735]()

---

## Mel-Band Conformer Model

The **MelBandConformer** class uses mel-scale frequency bands instead of fixed bands. It is instantiated with `model_type: mel_band_conformer` or similar configuration.

### Mel-Scale Band Splitting

Unlike BS-Conformer's fixed frequency bands, Mel-Band Conformer uses a mel filter bank from librosa to create perceptually-motivated frequency bands:

1. Generate mel filter bank using `librosa.filters.mel(sr, n_fft, n_mels)`
2. Create binary mask where `mel_filter_bank > 0`
3. Extract frequency indices for each band
4. Handle overlapping frequencies by averaging masks during reconstruction

```mermaid
graph TB
    subgraph "Mel Filter Bank Creation"
        SR["sample_rate<br/>(e.g., 44100)"]
        NFFT["stft_n_fft<br/>(e.g., 2048)"]
        NumBands["num_bands<br/>(e.g., 60)"]
        
        LibrosaFilter["librosa.filters.mel()<br/>Generate mel filter bank"]
        Binary["Binary mask: mel_filter_bank > 0<br/>Shape: (num_bands, freqs)"]
        Indices["Extract freq_indices<br/>for each band"]
    end
    
    subgraph "Band Processing"
        IndexOut["Index operation<br/>x = stft_repr[batch_arange, freq_indices]"]
        ToFeatures["BandSplit.to_features<br/>Per-band projections"]
    end
    
    subgraph "Mask Reconstruction"
        EstMasks["Estimate per-band masks"]
        ScatterAdd["scatter_add_(freq_indices)<br/>Sum overlapping masks"]
        Average["Divide by num_bands_per_freq<br/>Average overlapping regions"]
    end
    
    SR --> LibrosaFilter
    NFFT --> LibrosaFilter
    NumBands --> LibrosaFilter
    LibrosaFilter --> Binary
    Binary --> Indices
    
    Indices --> IndexOut
    IndexOut --> ToFeatures
    
    ToFeatures --> EstMasks
    EstMasks --> ScatterAdd
    ScatterAdd --> Average
```

**Sources:** [models/bs_roformer/mel_band_conformer.py:421-451](), [models/bs_roformer/mel_band_conformer.py:630-678]()

### Differences from BS-Conformer

| Aspect | BS-Conformer | Mel-Band Conformer |
|--------|--------------|-------------------|
| Band definition | Fixed frequency bins per band | Mel-scale filter bank |
| Band overlap | No overlap | Bands can overlap |
| Mask averaging | Not needed | Required for overlapping bands |
| Configuration | `freqs_per_bands` tuple | `num_bands` integer |
| Frequency resolution | Uniform across spectrum | Finer at low freq, coarser at high freq |
| Parameters | `freq_indices` buffer | `freq_indices`, `freqs_per_band`, `num_freqs_per_band`, `num_bands_per_freq` buffers |

**Sources:** [models/bs_roformer/bs_conformer.py:424-735](), [models/bs_roformer/mel_band_conformer.py:415-737]()

### Configuration Parameters

Mel-Band Conformer shares most parameters with BS-Conformer but uses `num_bands` instead of `freqs_per_bands`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_bands` | int | 60 | Number of mel-scale frequency bands |
| `sample_rate` | int | 44100 | Needed for mel filter bank generation |
| `match_input_audio_length` | bool | False | Pad output to match input length |

All other parameters (conformer-specific and training-related) are identical to BS-Conformer.

**Sources:** [models/bs_roformer/mel_band_conformer.py:417-455]()

---

## Model Instantiation and Usage

### Configuration Example

The conformer models are selected via the `model_type` configuration parameter and require conformer-specific parameters in the `model` section:

```yaml
model:
  # BS-Conformer specific
  dim: 384
  depth: 6
  time_conformer_depth: 2
  freq_conformer_depth: 2
  linear_conformer_depth: 0
  
  # Conformer block configuration
  ff_mult: 4
  conv_expansion_factor: 2
  conv_kernel_size: 31
  
  # For BS-Conformer: use freqs_per_bands
  freqs_per_bands: [2, 2, 2, ..., 128, 129]
  
  # For Mel-Band Conformer: use num_bands
  num_bands: 60
  sample_rate: 44100
  
  # Shared parameters
  stereo: true
  num_stems: 1
  heads: 8
  dim_head: 64
  attn_dropout: 0.1
  ff_dropout: 0.1
```

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Factory Integration

Conformer models are instantiated through the model factory system in `get_model_from_config()`:

- `model_type: 'bs_conformer'` → `BSConformer` class
- `model_type: 'conformer'` → Base conformer implementation (if separate)
- `model_type: 'mel_band_conformer'` → `MelBandConformer` class

The factory loads the configuration and passes all parameters to the model constructor.

**Sources:** [README.md:23-24]()

---

## Architectural Components Detail

### Attention Module

The attention module is shared with RoFormer models and includes:

- **RMSNorm** pre-normalization
- **Q, K, V projections** to `heads × dim_head` dimensions
- **Rotary embeddings** applied to queries and keys
- **Flash attention** for efficient computation (if enabled)
- **Gated output** using learnable per-head gates with sigmoid activation

**Sources:** [models/bs_roformer/bs_conformer.py:86-128](), [models/bs_roformer/mel_band_conformer.py:88-131]()

### Linear Attention (Optional)

When `linear_conformer_depth > 0`, a linear attention transformer processes the full sequence before axial conformer processing:

- Uses **LinearAttention** instead of standard attention
- L2-normalized queries and keys
- Learnable temperature parameter per head
- Processes flattened `(batch, time × freq, dim)` representation

**Sources:** [models/bs_roformer/bs_conformer.py:133-173](), [models/bs_roformer/mel_band_conformer.py:135-175]()

### Mask Estimation

The **MaskEstimator** module generates complex-valued masks for each frequency band:

1. **Unbind** the band dimension: `x.unbind(dim=-2)`
2. **Per-band MLPs**: Each band has dedicated `MLP → GLU` layers
3. **Concatenate** all band outputs: `torch.cat(..., dim=-1)`
4. **Reshape** to complex representation: `(batch, stems, freq, time, 2)`

For Mel-Band Conformer, masks from overlapping bands are averaged during reconstruction.

**Sources:** [models/bs_roformer/bs_conformer.py:388-408](), [models/bs_roformer/mel_band_conformer.py:390-410]()

---

## Loss Computation

Conformer models support multi-resolution STFT loss identical to RoFormer models:

1. **Time-domain L1 loss**: `F.l1_loss(recon_audio, target)`
2. **Multi-resolution STFT loss**: For each window size in `multi_stft_resolutions_window_sizes`:
   - Compute STFT of reconstructed and target audio
   - Compute L1 loss between STFT magnitudes
   - Sum losses across all resolutions
3. **Total loss**: `time_loss + weight × multi_stft_loss`

The loss is computed internally during training when `target` is provided to `forward()`.

**Sources:** [models/bs_roformer/bs_conformer.py:698-735](), [models/bs_roformer/mel_band_conformer.py:698-737]()

---

## Comparison: Conformer vs. RoFormer

### Architectural Differences

| Component | RoFormer | Conformer |
|-----------|----------|-----------|
| Core block | Transformer (Attention + FF) | ConformerBlock (MacaronFF + Attention + Conv + MacaronFF) |
| Feedforward | Single full-scale FF after attention | Two half-scale FFs before and after attention |
| Convolution | None | Depthwise separable convolution module |
| Local context | Captured only by attention | Explicitly captured by convolution |
| Parameters | Fewer (no conv module) | More (additional conv layers) |

### When to Use Which

**Use Conformer models when:**
- Training data contains strong local patterns (e.g., percussive sounds)
- You need better time-frequency resolution
- You have sufficient GPU memory for additional convolution parameters
- You want to capture both local and global context explicitly

**Use RoFormer models when:**
- Computational resources are limited
- Global context is more important than local patterns
- Faster inference is required
- You want simpler architecture with fewer hyperparameters

**Sources:** [models/bs_roformer/bs_roformer.py:340-662](), [models/bs_roformer/bs_conformer.py:424-735]()

---

## Memory and Computational Considerations

### Gradient Checkpointing

Set `use_torch_checkpoint: True` to enable PyTorch gradient checkpointing:

- Reduces GPU memory consumption during training
- Increases training time due to recomputation
- Applied to: `band_split`, `linear_transformer`, `time_encoder`, `freq_encoder`, `mask_estimators`

**Sources:** [models/bs_roformer/bs_conformer.py:608-649](), [models/bs_roformer/mel_band_conformer.py:608-649]()

### Skip Connections

Set `skip_connection: True` to enable skip connections between transformer layers:

- Sums outputs from all previous layers before processing current layer
- Improves gradient flow in deep networks
- Increases memory usage (must store all intermediate outputs)
- May accelerate convergence

**Sources:** [models/bs_roformer/bs_conformer.py:629-631](), [models/bs_roformer/mel_band_conformer.py:628-630]()

### Parameter Count

Conformer models have more parameters than RoFormer due to:
- Convolution module weights (depthwise + pointwise convolutions)
- Additional BatchNorm parameters in convolution module
- Duplicate feedforward layers (Macaron structure)

Approximate parameter increase: **+30% to +50%** compared to equivalent RoFormer configuration.

**Sources:** [models/bs_roformer/bs_conformer.py:241-262](), [models/bs_roformer/mel_band_conformer.py:243-263]()

---

## Training Configuration Example

Below is a minimal configuration for training a Mel-Band Conformer model:

```yaml
audio:
  chunk_size: 352800
  sample_rate: 44100

model:
  dim: 384
  depth: 6
  stereo: true
  num_stems: 1
  time_conformer_depth: 2
  freq_conformer_depth: 2
  linear_conformer_depth: 0
  num_bands: 60
  dim_head: 64
  heads: 8
  attn_dropout: 0.1
  ff_dropout: 0.1
  ff_mult: 4
  conv_expansion_factor: 2
  conv_kernel_size: 31
  flash_attn: true
  stft_n_fft: 2048
  stft_hop_length: 441
  use_torch_checkpoint: false
  skip_connection: false

training:
  batch_size: 4
  lr: 1.0e-05
  optimizer: adam
  num_epochs: 1000
  use_amp: true
```

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

---

## Implementation Files

| File | Purpose |
|------|---------|
| [models/bs_roformer/bs_conformer.py]() | BS-Conformer implementation with fixed bands |
| [models/bs_roformer/mel_band_conformer.py]() | Mel-Band Conformer implementation with mel-scale bands |
| [models/bs_roformer/attend.py]() | Attention mechanism (flash attention support) |

**Sources:** [models/bs_roformer/bs_conformer.py:1-736](), [models/bs_roformer/mel_band_conformer.py:1-738]()

---

# Page: BSMamba2 Architecture

# BSMamba2 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)

</details>



## Purpose and Scope

This document describes the **BSMamba2** model architecture, a state-space model-based approach for music source separation that uses Mamba2 blocks with band-splitting. BSMamba2 is one of the 16+ model architectures supported by the training system. For an overview of all available model architectures, see [Model Architectures](#8). For other band-split models like BS-Roformer, see [Band-Split Roformer Models](#8.1).

## Overview

BSMamba2 (Band-Split Mamba2) is a model architecture that combines band-splitting strategy with Mamba/Mamba2 state-space models for efficient music source separation. The model is accessed using the model type key `bs_mamba2` in the configuration system.

**Key Features:**
- **State-Space Models**: Uses Mamba or Mamba2 blocks instead of traditional transformers for sequence modeling
- **Band-Splitting**: Divides frequency spectrum into bands similar to BS-Roformer architecture
- **Bidirectional Processing**: Implements bidirectional Mamba blocks for better context modeling
- **Flexible Module Types**: Supports four processing modes - transformer, mamba, mamba2, and hybrid mamba2-roformer
- **Multi-Resolution Loss**: Uses multi-STFT resolution loss for improved frequency domain accuracy

The model is based on the paper "BSMamba2" (arXiv:2508.14556) and repository at [EuiYeonKim/BSMamba2](https://github.com/EuiYeonKim/BSMamba2).

Sources: [README.md:22](), [docs/pretrained_models.md:13]()

## Architecture Overview

```mermaid
graph TB
    Input["Raw Audio<br/>b × c × t"]
    STFT["STFT Transform<br/>torch.stft"]
    Reshape1["Reshape Complex<br/>b × (f c) × t × 2"]
    BandSplit["BandSplit Module<br/>60+ frequency bands<br/>Per-band normalization"]
    
    subgraph "Processing Layers"
        TimeModule["Time Processing<br/>MambaBlock/Transformer<br/>Process temporal axis"]
        FreqModule["Frequency Processing<br/>MambaBlock/Transformer<br/>Process spectral axis"]
    end
    
    FinalNorm["RMSNorm<br/>Final normalization"]
    
    subgraph "Mask Estimation"
        MaskEst["Mask Estimators<br/>Per-stem MLPs<br/>num_stems heads"]
    end
    
    ApplyMask["Apply Complex Masks<br/>stft_repr * mask"]
    iSTFT["iSTFT Transform<br/>torch.istft"]
    Output["Separated Stems<br/>b × n × c × t"]
    
    Input --> STFT
    STFT --> Reshape1
    Reshape1 --> BandSplit
    BandSplit --> TimeModule
    TimeModule --> FreqModule
    FreqModule --> TimeModule
    TimeModule --> FinalNorm
    FinalNorm --> MaskEst
    MaskEst --> ApplyMask
    Reshape1 -.->|Original STFT| ApplyMask
    ApplyMask --> iSTFT
    iSTFT --> Output
```

**Architecture Flow:**
1. **STFT**: Convert input audio to frequency domain
2. **Band-Split**: Divide spectrum into bands and normalize per-band
3. **Axial Processing**: Alternate between time and frequency processing through multiple layers
4. **Mask Estimation**: Generate complex-valued masks per stem
5. **Reconstruction**: Apply masks and convert back to time domain

Sources: [models/bs_mamba2_code/bs_mamba2.py:400-730]()

## Core Components

### BSMamba2Model Class

The main model class is `BSMamba2Model` defined in [models/bs_mamba2_code/bs_mamba2.py:400]().

**Primary Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `stereo` | bool | Whether to process stereo (2-channel) or mono audio |
| `num_stems` | int | Number of output stems (instruments) to separate |
| `dim` | int | Hidden dimension size for processing |
| `depth` | int | Number of processing layers (time-freq pairs) |
| `layers` | ModuleList | List of (time_module, freq_module) pairs |
| `band_split` | BandSplit | Band splitting module for frequency bands |
| `mask_estimators` | ModuleList | Per-stem mask estimation heads |

**STFT Configuration:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `stft_n_fft` | 2048 | FFT size for STFT |
| `stft_hop_length` | 512 | Hop length between STFT windows |
| `stft_win_length` | 2048 | Window length for STFT |
| `stft_normalized` | False | Whether to normalize STFT |

Sources: [models/bs_mamba2_code/bs_mamba2.py:400-431](), [configs/config_bs_mamba2_vocals.yaml:11-38]()

### BandSplit Module

The `BandSplit` class [models/bs_mamba2_code/bs_mamba2.py:264-284]() divides the frequency spectrum into bands with different resolutions.

```mermaid
graph LR
    Input["Complex STFT<br/>b × t × (f × p)"]
    Split["Split by<br/>dim_inputs"]
    
    subgraph "Per-Band Processing"
        B1["Band 1: Low freq<br/>RMSNorm + Linear"]
        B2["Band 2: Mid freq<br/>RMSNorm + Linear"]
        B3["Band 3: High freq<br/>RMSNorm + Linear"]
        Bn["Band N<br/>RMSNorm + Linear"]
    end
    
    Stack["Stack Bands<br/>b × t × bands × d"]
    
    Input --> Split
    Split --> B1
    Split --> B2
    Split --> B3
    Split --> Bn
    B1 --> Stack
    B2 --> Stack
    B3 --> Stack
    Bn --> Stack
```

**Band Configuration:**
- Default uses 60 bands with variable frequency resolution (DEFAULT_FREQS_PER_BANDS)
- Low frequencies: 2 bins per band (bands 0-23)
- Mid frequencies: 4 bins per band (bands 24-35), 12 bins per band (bands 36-43)
- High frequencies: 24-48 bins per band (bands 44-51), up to 128-129 bins for highest bands

Each band is independently normalized using RMSNorm and projected to the model dimension `dim`.

Sources: [models/bs_mamba2_code/bs_mamba2.py:264-284](), [models/bs_mamba2_code/bs_mamba2.py:334-397]()

## Module Types

BSMamba2 supports four different processing module types, selected via the `module_type` configuration parameter:

### 1. Transformer Mode (`module_type: "transformer"`)

Uses standard Transformer blocks with rotary positional embeddings for both time and frequency processing.

**Components:**
- `Attention` class with flash attention support [models/bs_mamba2_code/bs_mamba2.py:163-212]()
- Rotary embeddings for position encoding
- Feed-forward networks with GELU activation
- Gated output mechanism

```mermaid
graph TB
    Input["Input b × t × f × d"]
    
    subgraph "Time Transformer"
        TReshape1["Reshape: b × f × t × d"]
        TAttn["Multi-Head Attention<br/>+ Rotary Embedding"]
        TFF["Feed-Forward Network<br/>4× expansion"]
        TAdd["Residual Connection"]
    end
    
    subgraph "Freq Transformer"
        FReshape["Reshape: b × t × f × d"]
        FAttn["Multi-Head Attention<br/>+ Rotary Embedding"]
        FFF["Feed-Forward Network<br/>4× expansion"]
        FAdd["Residual Connection"]
    end
    
    Output["Output b × t × f × d"]
    
    Input --> TReshape1
    TReshape1 --> TAttn
    TAttn --> TFF
    TFF --> TAdd
    TAdd --> FReshape
    FReshape --> FAttn
    FAttn --> FFF
    FFF --> FAdd
    FAdd --> Output
```

Sources: [models/bs_mamba2_code/bs_mamba2.py:469-487](), [models/bs_mamba2_code/bs_mamba2.py:215-260]()

### 2. Mamba Mode (`module_type: "mamba"`)

Uses bidirectional Mamba (v1) blocks for processing. Mamba is a linear-time state-space model that provides efficient sequence modeling without quadratic attention complexity.

**MambaBlock Structure:**
- Forward pass: processes sequence in forward direction
- Backward pass: processes reversed sequence in backward direction
- Concatenates forward and backward outputs
- Linear projection to combine bidirectional features

```mermaid
graph TB
    Input["Input Sequence"]
    Clone["Clone for Forward Path"]
    
    subgraph "Forward Processing"
        ForwardBlocks["Forward Mamba Blocks<br/>n_layer iterations"]
        ForwardRes["Forward Residual"]
    end
    
    subgraph "Backward Processing"
        Flip1["Flip Sequence<br/>torch.flip"]
        BackwardBlocks["Backward Mamba Blocks<br/>n_layer iterations"]
        BackwardRes["Backward Residual"]
        Flip2["Flip Back<br/>torch.flip"]
    end
    
    Concat["Concatenate<br/>Forward + Backward"]
    Linear["Linear Projection<br/>2×dim → dim"]
    AddInput["Add Input<br/>Residual Connection"]
    Output["Output"]
    
    Input --> Clone
    Clone --> ForwardBlocks
    ForwardBlocks --> ForwardRes
    
    Clone --> Flip1
    Flip1 --> BackwardBlocks
    BackwardBlocks --> BackwardRes
    BackwardRes --> Flip2
    
    ForwardRes --> Concat
    Flip2 --> Concat
    Concat --> Linear
    Linear --> AddInput
    Input -.-> AddInput
    AddInput --> Output
```

Sources: [models/bs_mamba2_code/bs_mamba2.py:93-160](), [models/bs_mamba2_code/bs_mamba2.py:488-513]()

### 3. Mamba2 Mode (`module_type: "mamba2"`)

Uses the improved Mamba2 architecture with bidirectional processing. Mamba2 provides better performance than Mamba v1 with optimized state-space computations.

**Key Improvements over Mamba:**
- More efficient implementation with Triton kernels
- Better gradient flow
- Improved long-range dependency modeling
- Requirement: `dim * expand / headdim` must be multiple of 8

**Configuration:**
- Same bidirectional structure as Mamba mode
- Uses `Mamba2` class from `mamba_ssm.modules.mamba2`
- Optional GatedMLP with `mamba_gmlp: true`

Sources: [models/bs_mamba2_code/bs_mamba2.py:514-540](), [configs/config_bs_mamba2_vocals.yaml:18]()

### 4. Mamba2-Roformer Hybrid Mode (`module_type: "mamba2-roformer"`)

Combines Mamba2 for time processing with Transformer for frequency processing, creating a hybrid architecture.

**Structure:**
- **Time Processing**: Bidirectional Mamba2 blocks
- **Frequency Processing**: Transformer with rotary embeddings
- Leverages strengths of both architectures

```mermaid
graph TB
    Input["Input b × t × f × d"]
    
    subgraph "Time: Mamba2"
        TReshape["Reshape: b × f × t × d"]
        TMamba["Bidirectional Mamba2<br/>Forward + Backward"]
        TRes["Residual Connection"]
    end
    
    subgraph "Freq: Transformer"
        FReshape["Reshape: b × t × f × d"]
        FAttn["Multi-Head Attention<br/>+ Rotary Embedding"]
        FFF["Feed-Forward Network"]
        FRes["Residual Connection"]
    end
    
    Output["Output b × t × f × d"]
    
    Input --> TReshape
    TReshape --> TMamba
    TMamba --> TRes
    TRes --> FReshape
    FReshape --> FAttn
    FAttn --> FFF
    FFF --> FRes
    FRes --> Output
```

Sources: [models/bs_mamba2_code/bs_mamba2.py:541-566]()

## Processing Pipeline

### Forward Pass Flow

The forward pass in `BSMamba2Model.forward()` [models/bs_mamba2_code/bs_mamba2.py:592-730]() implements the complete separation pipeline:

**Step 1: STFT Transformation**
```mermaid
graph LR
    Audio["Raw Audio<br/>b × c × t"]
    Pack["Pack Channels<br/>* × t"]
    STFT["torch.stft<br/>n_fft=2048<br/>hop=441"]
    Unpack["Unpack<br/>b × c × f × t"]
    ViewReal["View as Real<br/>b × c × f × t × 2"]
    Rearrange["Rearrange<br/>b × (f c) × t × 2"]
    Flatten["Flatten<br/>b × t × (f p)"]
    
    Audio --> Pack
    Pack --> STFT
    STFT --> Unpack
    Unpack --> ViewReal
    ViewReal --> Rearrange
    Rearrange --> Flatten
```

**Step 2: Band-Split and Processing**
```mermaid
graph TB
    Input["Flattened STFT<br/>b × t × (f × 2)"]
    BS["BandSplit<br/>b × t × bands × d"]
    
    subgraph "Layer Loop (depth iterations)"
        TR["Time Reshape<br/>b × f × t × d"]
        TProc["Time Module<br/>Mamba/Transformer"]
        FR["Freq Reshape<br/>b × t × f × d"]
        FProc["Freq Module<br/>Mamba/Transformer"]
    end
    
    FinalNorm["Final RMSNorm"]
    
    Input --> BS
    BS --> TR
    TR --> TProc
    TProc --> FR
    FR --> FProc
    FProc -.->|Next Layer| TR
    FProc --> FinalNorm
```

**Step 3: Mask Estimation and Reconstruction**
```mermaid
graph TB
    Features["Normalized Features<br/>b × t × bands × d"]
    
    subgraph "Per-Stem Mask Estimation"
        ME1["Mask Estimator 1<br/>Stem 1"]
        ME2["Mask Estimator 2<br/>Stem 2"]
        MEn["Mask Estimator N<br/>Stem N"]
    end
    
    Stack["Stack Masks<br/>b × n × t × (f p)"]
    Reshape["Reshape<br/>b × n × f × t × 2"]
    ToComplex["View as Complex"]
    Multiply["Multiply with STFT<br/>stft * mask"]
    iSTFT["torch.istft<br/>Inverse STFT"]
    Output["Separated Stems<br/>b × n × c × t"]
    
    Features --> ME1
    Features --> ME2
    Features --> MEn
    ME1 --> Stack
    ME2 --> Stack
    MEn --> Stack
    Stack --> Reshape
    Reshape --> ToComplex
    ToComplex --> Multiply
    Multiply --> iSTFT
    iSTFT --> Output
```

Sources: [models/bs_mamba2_code/bs_mamba2.py:592-694]()

### Mask Estimator Architecture

The `MaskEstimator` class [models/bs_mamba2_code/bs_mamba2.py:306-331]() generates complex-valued masks for each frequency band.

**Structure:**
- One MLP per frequency band
- MLP: Linear → ... → Linear → GLU
- Depth configurable (default: 2)
- Expansion factor: 4× (configurable via `mlp_expansion_factor`)
- Output: 2 values per frequency bin (real and imaginary parts)

**Per-Band Processing:**
```mermaid
graph LR
    BandFeatures["Band Features<br/>b × t × d"]
    MLP1["MLP Layer 1<br/>d → 4d"]
    MLPn["MLP Layer n<br/>4d → dim_in×2"]
    GLU["GLU Activation<br/>dim_in×2 → dim_in"]
    Output["Complex Mask<br/>b × t × dim_in"]
    
    BandFeatures --> MLP1
    MLP1 --> MLPn
    MLPn --> GLU
    GLU --> Output
```

The masks are applied element-wise to the STFT representation, enabling frequency-selective filtering for each stem.

Sources: [models/bs_mamba2_code/bs_mamba2.py:306-331]()

## Configuration Parameters

### Model Configuration

Key parameters in the `model:` section of the configuration file:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 256 | Hidden dimension for processing |
| `depth` | int | 6 | Number of time-freq layer pairs |
| `stereo` | bool | true | Process stereo (2-channel) audio |
| `num_stems` | int | 1 | Number of output stems |
| `time_module_depth` | int | 1 | Depth of time processing module |
| `freq_module_depth` | int | 1 | Depth of frequency processing module |
| `mask_estimator_depth` | int | 2 | MLP depth in mask estimator |
| `module_type` | str | "mamba2" | Processing type: transformer/mamba/mamba2/mamba2-roformer |

### Transformer-Specific Parameters

Only used when `module_type` is `"transformer"` or `"mamba2-roformer"`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim_head` | int | 48 | Dimension per attention head |
| `heads` | int | 8 | Number of attention heads |
| `ff_dropout` | float | 0.1 | Feed-forward dropout rate |
| `attn_dropout` | float | 0.1 | Attention dropout rate |
| `flash_attn` | bool | true | Use flash attention for efficiency |

### Mamba-Specific Parameters

Only used when `module_type` includes `"mamba"`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mamba_gmlp` | bool | false | Add GatedMLP after each Mamba block |

### STFT Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stft_n_fft` | int | 2048 | FFT size |
| `stft_hop_length` | int | 441 | Hop length (stride) |
| `stft_win_length` | int | 2048 | Window length |
| `stft_normalized` | bool | false | Normalize STFT output |

Sources: [configs/config_bs_mamba2_vocals.yaml:11-38]()

## Multi-Resolution STFT Loss

BSMamba2 uses a multi-resolution STFT loss for training [models/bs_mamba2_code/bs_mamba2.py:707-723](). This loss computes L1 distance in the frequency domain across multiple window sizes.

**Loss Components:**

1. **Time-Domain L1 Loss**:
   ```
   loss = L1(reconstructed_audio, target_audio)
   ```

2. **Multi-Resolution STFT Loss**:
   - Computes STFT with multiple window sizes (default: 4096, 2048, 1024, 512, 256)
   - For each window size: `L1(STFT(recon), STFT(target))`
   - Sum losses across all window sizes
   - Weighted by `multi_stft_resolution_loss_weight` (default: 1.0)

3. **Total Loss**:
   ```
   total_loss = time_loss + (multi_stft_weight × multi_stft_loss)
   ```

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multi_stft_resolution_loss_weight` | float | 1.0 | Weight for multi-resolution loss |
| `multi_stft_resolutions_window_sizes` | tuple | (4096, 2048, 1024, 512, 256) | Window sizes for multi-resolution STFT |
| `multi_stft_hop_size` | int | 147 | Hop size for multi-resolution STFT |
| `multi_stft_normalized` | bool | false | Normalize multi-resolution STFT |

**Advantages:**
- Captures frequency content at multiple time resolutions
- Helps preserve both transient and sustained components
- Improves perceptual quality of separated audio

Sources: [models/bs_mamba2_code/bs_mamba2.py:707-730](), [configs/config_bs_mamba2_vocals.yaml:30-38]()

## Training Configuration

### Example Training Configuration

From [configs/config_bs_mamba2_vocals.yaml:40-98]():

**Basic Training Parameters:**
```yaml
training:
  batch_size: 6
  gradient_accumulation_steps: 1
  grad_clip: 0
  instruments: ['vocals', 'other']
  target_instrument: vocals
  num_epochs: 1000
  optimizer: adam
  lr: 1.0e-5
  ema_momentum: 0.999
  use_amp: true
```

**Optimizer Options:**
- Adam with lr=1e-5 (default)
- Prodigy with lr=1.0 (alternative, commented out)

**Memory Optimization:**
- Batch size 6 fits on consumer GPUs (24GB+)
- AMP (Automatic Mixed Precision) enabled by default
- Gradient accumulation can be increased for smaller batches

Sources: [configs/config_bs_mamba2_vocals.yaml:40-58]()

## Inference Configuration

### Inference Parameters

From [configs/config_bs_mamba2_vocals.yaml:99-104]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `chunk_size` | 352800 | Audio chunk size for processing (8 seconds at 44.1kHz) |
| `batch_size` | 4 | Number of chunks processed simultaneously |
| `dim_t` | 1101 | Time dimension (computed from chunk_size and hop_length) |
| `num_overlap` | 2 | Number of overlapping chunks for smooth reconstruction |
| `normalize` | false | Whether to normalize audio before processing |

**Chunk-Based Processing:**
- Input audio is divided into chunks with overlap
- Each chunk is processed independently
- Overlapping regions are blended using windowing
- Larger `num_overlap` produces smoother results but slower processing

Sources: [configs/config_bs_mamba2_vocals.yaml:99-104]()

## Comparison with Other Band-Split Models

### BSMamba2 vs BS-Roformer

| Aspect | BSMamba2 | BS-Roformer |
|--------|----------|-------------|
| **Core Module** | Mamba/Mamba2 (state-space) | Transformer (attention) |
| **Complexity** | Linear in sequence length | Quadratic in sequence length |
| **Memory** | More efficient for long sequences | Higher memory for long sequences |
| **Position Encoding** | Implicit in state-space | Rotary embeddings |
| **Bidirectionality** | Explicit forward+backward pass | Implicit in attention |
| **Training Speed** | Potentially faster | Standard transformer speed |

### Module Type Comparison

| Module Type | Time Complexity | Memory | Best For |
|-------------|----------------|---------|----------|
| `transformer` | O(n²) | High | Short sequences, proven performance |
| `mamba` | O(n) | Medium | Long sequences, efficiency |
| `mamba2` | O(n) | Medium | Long sequences, better performance |
| `mamba2-roformer` | O(n) time + O(n²) freq | Medium-High | Hybrid approach, combining strengths |

**Performance Notes:**
- Transformer mode: Most established, proven results
- Mamba2 mode: Better efficiency, newer research
- Hybrid mode: Balances efficiency and performance

Sources: [models/bs_mamba2_code/bs_mamba2.py:454-569]()

## Model Loading and Integration

### Factory Integration

BSMamba2 is integrated into the model factory system [utils/model_utils.py]() through the `get_model_from_config()` function.

**Loading Example:**
```python
# In config YAML
model_type: bs_mamba2

# In Python code
config = load_config(config_path)
model = get_model_from_config(model_type='bs_mamba2', config_dict=config)
```

The model is instantiated with:
- Audio configuration from `config.audio`
- Model configuration from `config.model`
- Returns `BSMamba2Model` instance ready for training or inference

### Active Stem Selection

The model supports processing only a subset of stems during inference using `active_stem_ids` parameter [models/bs_mamba2_code/bs_mamba2.py:657-662]():

```python
# Process only stem 0 (e.g., vocals)
output = model(audio, active_stem_ids=[0])

# Process stems 0 and 2 (e.g., vocals and drums)
output = model(audio, active_stem_ids=[0, 2])
```

This enables efficient inference when not all stems are needed.

Sources: [models/bs_mamba2_code/bs_mamba2.py:592-694]()

## Pretrained Models

Currently available pretrained BSMamba2 model:

| Model | Instruments | Metrics (SDR) | Training Dataset | Config | Weights |
|-------|-------------|---------------|------------------|--------|---------|
| BS Mamba2 Vocals | vocals / other | SDR vocals: 8.82 | MUSDB18HQ only | [Config](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.19/config_bs_mamba2_vocals.yaml) | [Weights](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.19/bs_mamba2_vocals.ckpt) |

**Note:** This model was trained only on MUSDB18HQ dataset (100 training songs), making it useful as a starting point for fine-tuning on larger datasets.

Sources: [docs/pretrained_models.md:13]()

## Usage Example

### Training

```bash
python train.py \
    --model_type bs_mamba2 \
    --config_path configs/config_bs_mamba2_vocals.yaml \
    --data_path datasets/my_dataset \
    --valid_path datasets/musdb18hq/test \
    --results_path results/bs_mamba2_experiment \
    --num_workers 4 \
    --device_ids 0
```

### Inference

```bash
python inference.py \
    --model_type bs_mamba2 \
    --config_path configs/config_bs_mamba2_vocals.yaml \
    --start_check_point results/bs_mamba2_vocals.ckpt \
    --input_folder input/audio \
    --store_dir output/separated
```

Sources: [README.md:43-53](), [README.md:65-72]()

## Implementation Notes

### Requirements

BSMamba2 requires the following additional dependencies:
- `mamba-ssm`: Provides `Mamba` and `Mamba2` modules
- `causal-conv1d`: Required by mamba-ssm
- `rotary-embedding-torch`: For rotary position embeddings
- `einops`: For tensor reshaping operations
- `beartype`: For type checking

### Memory Considerations

**GPU Memory Usage:**
- Batch size 6 with dim=256, depth=6: ~24GB VRAM
- Larger models (dim=384+): Require 40GB+ VRAM
- Mixed precision (AMP) enabled by default to reduce memory

**Optimization Strategies:**
- Reduce `batch_size` for smaller GPUs
- Increase `gradient_accumulation_steps` to maintain effective batch size
- Use smaller `dim` or `depth` for memory-constrained scenarios

### Bidirectional Processing

The bidirectional Mamba implementation [models/bs_mamba2_code/bs_mamba2.py:143-160]():
1. Processes input in forward direction
2. Flips input sequence and processes backward direction
3. Flips backward output back to original order
4. Concatenates forward and backward features
5. Projects concatenated features back to original dimension
6. Adds residual connection with input

This ensures the model can capture both past and future context effectively.

Sources: [models/bs_mamba2_code/bs_mamba2.py:93-160]()

---

# Page: HTDemucs Architecture

# HTDemucs Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_htdemucs_6stems.yaml](configs/config_htdemucs_6stems.yaml)
- [configs/config_musdb18_htdemucs.yaml](configs/config_musdb18_htdemucs.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_htdemucs.yaml](configs/config_vocals_htdemucs.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)

</details>



## Overview

HTDemucs (Hybrid Transformer Demucs) is a state-of-the-art music source separation architecture that combines time-domain and frequency-domain processing with transformer-based attention mechanisms. The model is identified by the key `htdemucs` in the configuration system and implements the Demucs4HT architecture described in the paper "Hybrid Transformers for Music Source Separation" (arXiv:2211.08553).

The hybrid nature of HTDemucs refers to its dual-branch processing approach: it simultaneously processes audio in both the time domain (through 1D convolutions) and the frequency domain (through STFT-based spectral processing), allowing it to capture both temporal patterns and spectral characteristics of different instruments. The transformer component (CrossTransformer) operates at the bottleneck of the encoder-decoder structure, enabling the model to capture long-range dependencies in the audio.

HTDemucs is instantiated through the model factory system via `get_model_from_config()` when the configuration specifies `model: htdemucs`. The implementation is located in the demucs module, as referenced in the configuration files.

Sources: [README.md:12](), [configs/config_vocals_htdemucs.yaml:43-45]()

## Architecture Overview

HTDemucs follows a U-Net-style encoder-decoder architecture with several specialized components for audio processing:

**Diagram: HTDemucs Overall Architecture**

```mermaid
flowchart TD
    Input["Input Mixture<br/>(B, C, T)"] --> STFT["STFT Transform<br/>nfft: 4096<br/>num_subbands: 1"]
    
    STFT --> Encoder["Encoder Stack<br/>depth: 4<br/>channels: 48<br/>growth: 2"]
    
    Encoder --> TimeBranch["Time Branch<br/>1D Convolutions<br/>kernel_size: 8<br/>stride: 4"]
    Encoder --> FreqBranch["Frequency Branch<br/>freq_emb: 0.2<br/>emb_scale: 10"]
    
    TimeBranch --> Bottleneck["Bottleneck<br/>bottom_channels: 512"]
    FreqBranch --> Bottleneck
    
    Bottleneck --> CrossTrans["CrossTransformer<br/>t_layers: 5<br/>t_heads: 8<br/>t_hidden_scale: 4.0"]
    
    CrossTrans --> Decoder["Decoder Stack<br/>depth: 4<br/>Symmetric to encoder"]
    
    DConv["DConv Residual<br/>dconv_mode: 3<br/>dconv_depth: 2<br/>dconv_comp: 8"] -.->|Skip Connection| Decoder
    
    Decoder --> iSTFT["Inverse STFT"]
    iSTFT --> Output["Separated Stems<br/>(B, Sources, C, T)"]
    
    Encoder -.->|Skip Connections| Decoder
```

Sources: [configs/config_vocals_htdemucs.yaml:45-123](), [configs/config_musdb18_htdemucs.yaml:41-118]()

## HTDemucs Core Components
</thinking>

HTDemucs combines convolutional layers with transformer blocks to process audio in both time and frequency domains. The model processes the input through a series of specialized modules designed for effective source separation.
</old_str>
<new_str>
### 1. STFT Processing and Spectral Representation

HTDemucs combines convolutional layers with transformer blocks to process audio in both time and frequency domains. The model processes the input through a series of specialized modules designed for effective source separation.

The first stage of HTDemucs converts the input waveform into a time-frequency representation using the Short-Time Fourier Transform (STFT). This allows the model to operate on spectral features that are more interpretable for music separation tasks.

**Configuration parameters:**
- `nfft`: 4096 - FFT window size, providing high frequency resolution
- `num_subbands`: 1 - Number of subbands for multi-band processing (typically 1 for full-band)
- `wiener_iters`: 0 - Iterations for Wiener filtering post-processing
- `wiener_residual`: false - Whether to use residual Wiener filtering

The STFT parameters are shared between the forward and inverse transforms to ensure perfect reconstruction when no processing is applied.

Sources: [configs/config_vocals_htdemucs.yaml:51-56](), [configs/config_musdb18_htdemucs.yaml:47-52]()

### 2. Encoder-Decoder Structure with Channel Growth

The encoder-decoder forms the backbone of HTDemucs, progressively downsampling the input to capture hierarchical features at different temporal scales, then upsampling to reconstruct the separated sources.

**Diagram: Encoder-Decoder Channel Growth**

```mermaid
flowchart LR
    Input["Input<br/>C=48"] --> E1["Encoder Layer 1<br/>C=48<br/>stride=4"]
    E1 --> E2["Encoder Layer 2<br/>C=96<br/>stride=4"]
    E2 --> E3["Encoder Layer 3<br/>C=192<br/>stride=4"]
    E3 --> E4["Encoder Layer 4<br/>C=384<br/>stride=4"]
    
    E4 --> BN["Bottleneck<br/>C=512<br/>CrossTransformer"]
    
    BN --> D4["Decoder Layer 4<br/>C=384"]
    D4 --> D3["Decoder Layer 3<br/>C=192"]
    D3 --> D2["Decoder Layer 2<br/>C=96"]
    D2 --> D1["Decoder Layer 1<br/>C=48"]
    D1 --> Output["Output"]
    
    E1 -.->|Skip| D1
    E2 -.->|Skip| D2
    E3 -.->|Skip| D3
    E4 -.->|Skip| D4
```

**Key configuration parameters:**
- `channels`: 48 - Base number of channels in the first encoder layer
- `growth`: 2 - Factor by which channels multiply at each encoder layer (48→96→192→384)
- `depth`: 4 - Number of encoder/decoder layers
- `stride`: 4 - Downsampling factor per encoder layer (time axis shrinks by 4×)
- `time_stride`: 2 - Additional stride specifically for time-domain processing

The encoder progressively reduces the temporal resolution while increasing the channel dimension, allowing the model to capture increasingly abstract features. Skip connections between corresponding encoder and decoder layers help preserve fine-grained details.

Sources: [configs/config_vocals_htdemucs.yaml:46-49, 62-69](), [configs/config_musdb18_htdemucs.yaml:43-45, 62-69]()

### 3. Hybrid Time-Frequency Processing

HTDemucs processes audio through two parallel branches that operate on different representations:

**Diagram: Dual-Branch Processing**

```mermaid
flowchart TB
    Encoded["Encoded Features"] --> Split{Branch Split}
    
    Split --> TimeBranch["Time Branch"]
    Split --> FreqBranch["Frequency Branch"]
    
    subgraph "Time Domain Processing"
        TimeBranch --> TC1["1D Convolutions<br/>kernel_size: 8<br/>time_stride: 2"]
        TC1 --> TC2["Context: 1<br/>Local temporal patterns"]
    end
    
    subgraph "Frequency Domain Processing"
        FreqBranch --> FC1["Frequency Embeddings<br/>freq_emb: 0.2"]
        FC1 --> FC2["Multi-frequency Processing<br/>multi_freqs: []<br/>multi_freqs_depth: 3"]
        FC2 --> FC3["Embedding Scaling<br/>emb_scale: 10<br/>emb_smooth: true"]
    end
    
    TC2 --> Merge["Merge Branches"]
    FC3 --> Merge
    
    Merge --> Bottleneck["Bottleneck<br/>bottom_channels: 512"]
```

**Time branch parameters:**
- `kernel_size`: 8 - Kernel size for 1D convolutions
- `time_stride`: 2 - Stride for temporal downsampling
- `context`: 1 - Context size for local processing
- `context_enc`: 0 - Context size for encoder-specific operations

**Frequency branch parameters:**
- `freq_emb`: 0.2 - Proportion of channels used for frequency embeddings
- `emb_scale`: 10 - Scaling factor for embeddings
- `emb_smooth`: true - Whether to smooth frequency embeddings
- `multi_freqs`: [] - List of frequency scales for multi-scale processing
- `multi_freqs_depth`: 3 - Depth of multi-frequency processing layers

The time branch captures temporal dynamics and transients, while the frequency branch captures spectral characteristics and harmonic content. This dual processing is a key distinguishing feature of the "hybrid" architecture.

Sources: [configs/config_vocals_htdemucs.yaml:61-70](), [configs/config_musdb18_htdemucs.yaml:57-66]()

### 4. CrossTransformer Module

The CrossTransformer is the core attention-based component of HTDemucs, operating at the bottleneck of the U-Net architecture. It enables the model to capture long-range dependencies and cross-instrument relationships.

**Diagram: CrossTransformer Configuration**

```mermaid
flowchart TB
    Input["Bottleneck Features<br/>bottom_channels: 512"] --> PosEmb["Positional Embedding<br/>t_emb: sin"]
    
    PosEmb --> NormIn{t_norm_in: true}
    NormIn -->|Yes| InputNorm["Input Normalization<br/>t_norm_in_group: false"]
    NormIn -->|No| TransStack
    InputNorm --> TransStack
    
    subgraph "Transformer Stack"
        TransStack["t_layers: 5"] --> Layer1["Layer 1"]
        Layer1 --> Layer2["Layer 2"]
        Layer2 --> Layer3["..."]
        Layer3 --> Layer5["Layer 5"]
    end
    
    subgraph "Per-Layer Processing"
        SelfAttn["Self Attention<br/>t_heads: 8<br/>t_dropout: 0.0"]
        CrossAttn["Cross Attention<br/>Between time/freq"]
        FFN["Feed-Forward<br/>t_hidden_scale: 4.0<br/>t_gelu: true"]
        
        LayerNorm["Layer Normalization<br/>t_norm_first: true<br/>t_group_norm: false"]
        LayerScale["Layer Scale<br/>t_layer_scale: true"]
    end
    
    Layer5 --> NormOut{t_norm_out: true}
    NormOut -->|Yes| OutputNorm["Output Normalization"]
    NormOut -->|No| Output["To Decoder"]
    OutputNorm --> Output
```

**CrossTransformer parameters:**

| Category | Parameter | Default | Description |
|----------|-----------|---------|-------------|
| **Structure** | `t_layers` | 5 | Number of transformer layers |
| | `t_heads` | 8 | Number of attention heads per layer |
| | `t_hidden_scale` | 4.0 | FFN hidden dimension = dim × scale |
| **Regularization** | `t_dropout` | 0.0 | Dropout probability |
| | `t_layer_scale` | true | Enable layer-scale for stable training |
| **Activation** | `t_gelu` | true | Use GELU activation instead of ReLU |
| **Positional Encoding** | `t_emb` | "sin" | Embedding type: sin/cape/scaled |
| | `t_max_positions` | 10000 | Max positions for scaled embeddings |
| | `t_max_period` | 10000.0 | Period for sinusoidal embeddings |
| | `t_weight_pos_embed` | 1.0 | Weight for positional embeddings |
| **CAPE Options** | `t_cape_mean_normalize` | true | Normalize CAPE embeddings |
| | `t_cape_augment` | true | Augment CAPE during training |
| | `t_cape_glob_loc_scale` | [5000.0, 1.0, 1.4] | CAPE global/local/scale params |
| **Normalization** | `t_norm_in` | true | Normalize before transformer stack |
| | `t_norm_in_group` | false | Use group norm for input normalization |
| | `t_group_norm` | false | Use group norm inside layers |
| | `t_norm_first` | true | Pre-norm architecture (norm before attention) |
| | `t_norm_out` | true | Normalize after transformer stack |
| **Sparsity** | `t_sparse_self_attn` | false | Use sparse self-attention |
| | `t_sparse_cross_attn` | false | Use sparse cross-attention |
| | `t_mask_type` | "diag" | Sparsity mask pattern |
| | `t_sparse_attn_window` | 400 | Window size for sparse attention |
| | `t_global_window` | 100 | Global window for sparse patterns |
| | `t_sparsity` | 0.95 | Target sparsity ratio |
| **Ordering** | `t_cross_first` | false | Apply cross-attention before self-attention |

The CrossTransformer can be configured for sparse attention patterns to reduce computational cost for long sequences. The `t_sparse_self_attn` and `t_sparse_cross_attn` flags enable windowed attention with configurable window sizes.

Sources: [configs/config_vocals_htdemucs.yaml:82-121](), [configs/config_musdb18_htdemucs.yaml:78-117]()

### 5. DConv Residual Branch

The Depthwise Convolutional (DConv) residual branch adds an additional processing path that enhances the model's representational capacity without significantly increasing parameters.

**Configuration parameters:**
- `dconv_mode`: 3 - Operating mode for DConv blocks
- `dconv_depth`: 2 - Number of DConv layers
- `dconv_comp`: 8 - Compression factor for DConv channels
- `dconv_init`: 1e-3 - Weight initialization scale

The DConv branch operates in parallel to the main encoder-decoder path and provides residual connections to the decoder, helping with gradient flow and feature refinement.

Sources: [configs/config_vocals_htdemucs.yaml:75-79](), [configs/config_musdb18_htdemucs.yaml:71-75]()

### 6. Normalization Strategy

HTDemucs uses a carefully designed normalization strategy to stabilize training:

- `norm_starts`: 4 - Layer index where normalization begins
- `norm_groups`: 4 - Number of groups for group normalization
- `cac`: true - Complex as Channels (treats real/imaginary parts as separate channels)

The normalization parameters control when and how features are normalized throughout the network, balancing training stability with model expressiveness.

Sources: [configs/config_vocals_htdemucs.yaml:73-74, 56](), [configs/config_musdb18_htdemucs.yaml:69-70, 52]()

## Complete Configuration Reference

HTDemucs provides extensive configuration options organized into several categories. All parameters are specified under the `htdemucs:` section of the YAML configuration file.

**Diagram: Configuration Parameter Mapping**

```mermaid
flowchart TB
    Config["htdemucs: section<br/>in YAML config"] --> ChannelParams["Channel Parameters"]
    Config --> STFTParams["STFT Parameters"]
    Config --> StructParams["Structure Parameters"]
    Config --> ConvParams["Convolution Parameters"]
    Config --> TransParams["Transformer Parameters"]
    Config --> NormParams["Normalization Parameters"]
    
    ChannelParams --> CP1["channels: 48<br/>channels_time: null<br/>growth: 2<br/>bottom_channels: 512"]
    
    STFTParams --> SP1["nfft: 4096<br/>num_subbands: 1<br/>wiener_iters: 0<br/>end_iters: 0<br/>wiener_residual: false<br/>cac: true"]
    
    StructParams --> SR1["depth: 4<br/>rewrite: true<br/>rescale: 0.1"]
    
    ConvParams --> CV1["kernel_size: 8<br/>stride: 4<br/>time_stride: 2<br/>context: 1<br/>context_enc: 0"]
    
    TransParams --> TP1["t_layers: 5<br/>t_heads: 8<br/>t_hidden_scale: 4.0<br/>t_emb: sin<br/>...21 more params"]
    
    NormParams --> NP1["norm_starts: 4<br/>norm_groups: 4<br/>t_norm_in: true<br/>t_norm_first: true"]
```

### Complete Parameter Table

| Category | Parameter | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| **Channels** | `channels` | int | 48 | Initial number of channels |
| | `channels_time` | int/null | null | Channels for time processing (null uses same as channels) |
| | `growth` | float | 2 | Channel growth factor per layer |
| | `bottom_channels` | int | 512 | Channels at bottleneck (0 disables CrossTransformer) |
| **STFT** | `nfft` | int | 4096 | FFT size |
| | `num_subbands` | int | 1 | Number of frequency subbands |
| | `wiener_iters` | int | 0 | Wiener filtering iterations |
| | `end_iters` | int | 0 | Additional end iterations |
| | `wiener_residual` | bool | false | Use residual Wiener filtering |
| | `cac` | bool | true | Complex as Channels mode |
| **Structure** | `depth` | int | 4 | Number of encoder/decoder layers |
| | `rewrite` | bool | true | Enable rewrite mode |
| | `rescale` | float | 0.1 | Weight initialization rescaling |
| **Frequency** | `multi_freqs` | list | [] | Multi-frequency scales |
| | `multi_freqs_depth` | int | 3 | Depth of multi-freq processing |
| | `freq_emb` | float | 0.2 | Frequency embedding proportion |
| | `emb_scale` | float | 10 | Embedding scale factor |
| | `emb_smooth` | bool | true | Smooth frequency embeddings |
| **Convolutions** | `kernel_size` | int | 8 | Convolution kernel size |
| | `stride` | int | 4 | Encoder/decoder stride |
| | `time_stride` | int | 2 | Time-specific stride |
| | `context` | int | 1 | Local context size |
| | `context_enc` | int | 0 | Encoder context size |
| **Normalization** | `norm_starts` | int | 4 | Layer where normalization starts |
| | `norm_groups` | int | 4 | Groups for group normalization |
| **DConv** | `dconv_mode` | int | 3 | DConv operating mode |
| | `dconv_depth` | int | 2 | Number of DConv layers |
| | `dconv_comp` | int | 8 | DConv compression factor |
| | `dconv_init` | float | 1e-3 | DConv weight initialization |

*Note: CrossTransformer parameters (24 parameters starting with `t_`) are documented in the CrossTransformer section above.*

Sources: [configs/config_vocals_htdemucs.yaml:45-123](), [configs/config_musdb18_htdemucs.yaml:41-118]()

## Model Instantiation

HTDemucs is instantiated through the model factory system when the configuration specifies the model type:

```yaml
model: htdemucs
```

The `get_model_from_config()` function reads this key and creates the HTDemucs instance with all parameters from the `htdemucs:` configuration section. The model can be loaded with pretrained weights using `load_start_checkpoint()` or initialized from scratch.

**Example configuration structure:**

```yaml
model: htdemucs

htdemucs:
  # Channel configuration
  channels: 48
  growth: 2
  bottom_channels: 512
  
  # STFT configuration
  nfft: 4096
  num_subbands: 1
  
  # Structure
  depth: 4
  
  # Transformer
  t_layers: 5
  t_heads: 8
  t_hidden_scale: 4.0
  
  # ... additional parameters
```

Sources: [configs/config_vocals_htdemucs.yaml:43-45]()

## Use Cases and Stem Configurations

HTDemucs supports flexible multi-stem separation through the `training.instruments` configuration parameter. Three common configurations are provided:

### 1. Vocal Separation (2 stems)

Separates vocals from instrumental accompaniment:

```yaml
training:
  instruments: ['vocals', 'other']
```

**Configuration:** [configs/config_vocals_htdemucs.yaml]()  
**Use case:** Karaoke creation, vocal remixing, vocal analysis

Sources: [configs/config_vocals_htdemucs.yaml:15]()

### 2. MUSDB18 Standard (4 stems)

Standard four-stem separation following the MUSDB18 benchmark:

```yaml
training:
  instruments: ['drums', 'bass', 'other', 'vocals']
```

**Configuration:** [configs/config_musdb18_htdemucs.yaml]()  
**Use case:** Professional remixing, music production, stem-level editing

Sources: [configs/config_musdb18_htdemucs.yaml:15]()

### 3. Extended Separation (6 stems)

Fine-grained separation with additional instrument categories:

```yaml
training:
  instruments: ['drums', 'bass', 'other', 'vocals', 'guitar', 'piano']
```

**Configuration:** [configs/config_htdemucs_6stems.yaml]()  
**Use case:** Detailed music analysis, instrument-specific processing

**Note:** The 6-stem configuration sets `bottom_channels: 0`, which disables the CrossTransformer to reduce memory usage. This makes the model purely convolutional.

Sources: [configs/config_htdemucs_6stems.yaml:15, 85]()

## Training Configuration

HTDemucs training is configured through the `training:` section of the YAML file. Key parameters control the optimization process and training behavior:

### Training Parameters

```yaml
training:
  batch_size: 8              # Samples per batch (adjust for GPU memory)
  gradient_accumulation_steps: 1  # Accumulate gradients over N steps
  grad_clip: 0               # Gradient clipping threshold (0 = disabled)
  segment: 11                # Audio segment length in seconds
  shift: 1                   # Random shift augmentation
  samplerate: 44100          # Audio sample rate
  channels: 2                # Stereo audio
  normalize: true            # Normalize audio during training
  num_epochs: 1000           # Maximum training epochs
  optimizer: adam            # Optimizer type
  lr: 9.0e-05               # Learning rate
  patience: 2                # Epochs before LR reduction
  reduce_factor: 0.95        # LR reduction factor
  q: 0.95                    # Quantile for loss clipping
  coarse_loss_clip: true     # Enable coarse loss clipping
  ema_momentum: 0.999        # EMA weight averaging momentum
  use_amp: true              # Automatic mixed precision
```

### Batch Size and Memory Considerations

The provided configurations are optimized for NVIDIA A6000 48GB GPUs:
- Vocal separation (2 stems): `batch_size: 10`
- MUSDB18 (4 stems): `batch_size: 8`  
- 6-stem separation: `batch_size: 8`

For GPUs with less memory, reduce `batch_size` and increase `gradient_accumulation_steps` proportionally to maintain effective batch size.

Sources: [configs/config_vocals_htdemucs.yaml:6-27](), [configs/config_musdb18_htdemucs.yaml:6-27](), [README.md:79-80]()

## Inference Configuration

HTDemucs inference uses chunk-based processing with overlapping windows to handle arbitrarily long audio files:

**Diagram: Inference Processing Pipeline**

```mermaid
flowchart LR
    Input["Long Audio File"] --> Chunk["Chunk Splitting<br/>chunk_size from audio.chunk_size"]
    Chunk --> Overlap["Overlapped Processing<br/>num_overlap: 2-4"]
    Overlap --> Batch["Batch Processing<br/>batch_size: 8"]
    Batch --> Model["HTDemucs Forward"]
    Model --> Combine["Overlap-Add<br/>Windowing for smooth transitions"]
    Combine --> Output["Separated Stems"]
```

### Inference Parameters

```yaml
inference:
  num_overlap: 2             # Number of overlapping segments (higher = smoother)
  batch_size: 8              # Inference batch size
```

The `num_overlap` parameter controls the number of overlapping windows used during inference:
- `num_overlap: 2` - Faster, may have audible boundaries
- `num_overlap: 4` - Slower, smoother transitions between chunks

The chunk size is determined by `audio.chunk_size`, which should match the training segment length times the sample rate:
```yaml
audio:
  chunk_size: 485100  # 44100 * 11 seconds
```

Sources: [configs/config_vocals_htdemucs.yaml:39-41](), [configs/config_musdb18_htdemucs.yaml:35-37]()

## Training Configuration

Both models use similar training configurations but with model-specific parameters:

| Parameter | HTDemucs | MDX23C |
|-----------|----------|--------|
| Batch Size | 8-10 | 6 |
| Learning Rate | 9.0e-05 | 9.0e-05 |
| Optimizer | Adam | Adam |
| Mixed Precision | Enabled | Enabled |
| EMA Momentum | 0.999 | 0.999 |

Both models support extensive data augmentations including loudness changes, mixup, and stem-specific augmentations like pitch shifting and parametric EQ.

Sources: [configs/config_vocals_htdemucs.yaml:6-27](), [configs/config_vocals_mdx23c.yaml:24-43]()

## Summary

HTDemucs and MDX23C represent two different approaches to music source separation:

1. **HTDemucs**: A hybrid architecture combining convolutions with transformer blocks, suitable for multi-stem separation with a highly configurable architecture.

2. **MDX23C**: A specialized architecture using TFC-TDF blocks and multi-subband processing, particularly effective for vocal separation.

Both models support mixed-precision training and inference, with extensible configurations for different separation tasks and dataset types.

---

# Page: Other Model Architectures

# Other Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)

</details>



This page documents additional model architectures implemented in the music source separation system that are not covered in dedicated pages. These include MDX23C (TFC TDF v3), SCNet variants, BandIt models, Apollo, and segmentation-based models. For Roformer-based models, Conformer models, BSMamba2, and HTDemucs, see their dedicated pages (8.1-8.4).

## Overview of Additional Architectures

The repository supports multiple specialized architectures, each with unique design principles:

| Model Family | Key | Primary Innovation | Configuration Files |
|--------------|-----|-------------------|---------------------|
| MDX23C | `mdx23c` | TFC TDF v3 architecture from KUIELab | `config_*_mdx23c.yaml` |
| SCNet | `scnet`, `scnet_tran`, `scnet_masked` | Sub-band coordinate network with variants | `config_*_scnet*.yaml` |
| BandIt | `bandit`, `bandit_v2` | Multi-band processing with attention | `config_*_bandit*.yaml` |
| Apollo | `apollo` | Latest hybrid architecture | `config_apollo.yaml` |
| Segmentation Models | `segm_models` | Vision encoders with segmentation decoders | `config_*_segm_models.yaml` |
| TorchSeg | `torchseg` | 800+ timm encoders with segmentation | `config_*_torchseg.yaml` |
| Swin UperNet | `swin_upernet` | Swin Transformer with UperNet decoder | `config_*_swin_upernet.yaml` |

Sources: [README.md:10-26]()

## MDX23C (TFC TDF v3 Architecture)

MDX23C is based on the KUIELab TFC TDF v3 architecture developed for the Sound Demixing Challenge 2023 (SDX23). The architecture combines Time-Frequency-Channel (TFC) processing with Time-Distributed Fully-connected (TDF) blocks.

### Architecture Overview

The MDX23C model processes audio through a multi-stage architecture:

```mermaid
flowchart TB
    A["Audio Input"] --> B["STFT Transform"]
    B --> C["Frequency Domain<br>batch, channels, freq, time"]
    C --> D["TFC Blocks<br>Conv + Normalization"]
    D --> E["TDF Blocks<br>Frequency-wise FC layers"]
    E --> F["Multi-scale Processing<br>Multiple TDF paths"]
    F --> G["Mask Estimation<br>Per-instrument"]
    G --> H["Complex Mask Application"]
    H --> I["Inverse STFT"]
    I --> J["Separated Audio"]
```

### Key Configuration Parameters

MDX23C models are configured with parameters controlling the TFC and TDF block structure:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `nfft` | FFT size for STFT | 4096, 8192 |
| `hop_size` | STFT hop length | 1024 |
| `dims` | Channel dimensions per stage | `[4, 32, 64, 128]` |
| `band_SR` | Sub-band split ratios | `[0.175, 0.392, 0.433]` |
| `conv_depths` | TFC block depths per stage | `[3, 2, 1]` |
| `num_dplayer` | Number of TDF blocks | 6 |

Sources: [README.md:11](), [docs/pretrained_models.md:9]()

## SCNet Architecture Family

SCNet (Sub-band Coordinate Network) implements sub-band processing with coordinate attention mechanisms. The repository includes three SCNet variants optimized for different trade-offs between quality and efficiency.

### SCNet Architecture Overview

```mermaid
flowchart TB
    A["Audio Input"] --> B["STFT<br>nfft=4096"]
    B --> C["Sub-band Splitting<br>band_SR, band_stride, band_kernel"]
    C --> D["Encoder Stages<br>Conv blocks with stride"]
    D --> E["Coordinate Attention<br>Spatial + Channel"]
    E --> F["TFC Blocks<br>Time-Frequency-Channel processing"]
    F --> G["Decoder Stages<br>Transposed Conv"]
    G --> H["Sub-band Recombination"]
    H --> I["Mask Generation"]
    I --> J["iSTFT"]
    J --> K["Output Stems"]
```

### SCNet Variants

**Standard SCNet (`scnet`)**

The base implementation with coordinate attention in the bottleneck:

| Component | Configuration |
|-----------|--------------|
| Input STFT | nfft=4096, hop_size=1024 |
| Band Split | SR=[0.175, 0.392, 0.433] |
| Encoder dims | [4, 32, 64, 128] |
| Conv depths | [3, 2, 1] per stage |
| TFC layers | 6 (num_dplayer) |
| Compression | 4x channel reduction |

**SCNet Tran (`scnet_tran`)**

Replaces coordinate attention with transformer blocks for global context:

- Adds transformer layers in the bottleneck
- Better at capturing long-range dependencies
- Slightly higher computational cost
- Improved separation quality on complex mixtures

**SCNet Masked (`scnet_masked`)**

Introduces masking mechanisms for improved source discrimination:

- Applies learned masks at multiple stages
- Better handling of overlapping sources
- Additional mask estimator heads
- Enhanced frequency selectivity

### Configuration Example

```yaml
model:
  dims: [4, 32, 64, 128]
  nfft: 4096
  hop_size: 1024
  win_size: 4096
  normalized: True
  band_SR: [0.175, 0.392, 0.433]
  band_stride: [1, 4, 16]
  band_kernel: [3, 4, 16]
  conv_depths: [3, 2, 1]
  compress: 4
  conv_kernel: 3
  num_dplayer: 6
  expand: 1
```

Sources: [README.md:19](), [README.md:25-26](), [configs/config_vocals_scnet.yaml:1-80](), [docs/pretrained_models.md:60-67]()

## BandIt Models

BandIt (Band-Split Transformer) implements multi-band processing with transformer-based attention mechanisms. Two versions are available: BandIt Plus and BandIt v2.

### BandIt Plus Architecture

BandIt Plus divides the frequency spectrum into multiple bands and processes each band with dedicated transformer modules:

```mermaid
flowchart TB
    A["Audio Input"] --> B["STFT"]
    B --> C["Multi-band Splitting<br>Low/Mid/High frequency bands"]
    C --> D["Per-band Normalization"]
    D --> E1["Band 1 Transformer"]
    D --> E2["Band 2 Transformer"]
    D --> E3["Band 3 Transformer"]
    E1 --> F["Cross-band Fusion<br>Attention mechanism"]
    E2 --> F
    E3 --> F
    F --> G["Band Recombination"]
    G --> H["Mask Estimation"]
    H --> I["iSTFT"]
    I --> J["Output Audio"]
```

### BandIt v2 Enhancements

BandIt v2 introduces several improvements over the original:

- **Enhanced band splitting**: More sophisticated frequency decomposition
- **Improved attention**: Better cross-band communication
- **Efficient processing**: Reduced computational requirements
- **Better generalization**: Improved performance on diverse audio content

Sources: [README.md:18](), [README.md:20](), [docs/pretrained_models.md:44]()

## Apollo Architecture

Apollo represents one of the latest architectures in the repository, designed for high-quality music source separation with emphasis on efficiency.

### Apollo Design Principles

```mermaid
flowchart LR
    A["Hybrid Architecture"] --> B["Time-domain Processing"]
    A --> C["Frequency-domain Processing"]
    B --> D["Feature Fusion"]
    C --> D
    D --> E["Multi-resolution Analysis"]
    E --> F["Adaptive Separation"]
```

Apollo is particularly effective for:
- Low-quality MP3 restoration
- Vocal separation with minimal artifacts
- Real-time processing scenarios
- Resource-constrained environments

### Configuration and Usage

Apollo models require specific configuration for optimal performance:

```yaml
model:
  # Apollo-specific parameters
  # Hybrid time-frequency processing
  # Adaptive layer configurations
```

Sources: [README.md:21](), [docs/pretrained_models.md:33]()

## Segmentation-based Models

Segmentation-based models adapt architectures from computer vision image segmentation to process audio spectrograms. These models treat audio separation as a visual segmentation problem in the time-frequency domain.

### Overview of Segmentation Approach

Segmentation-based models convert audio to spectrograms using Short-Time Fourier Transform (STFT), process these spectrograms using image segmentation architectures, and convert the separated spectrograms back to audio using inverse STFT. These models leverage pre-trained computer vision architectures to separate sources in the frequency domain.

```mermaid
flowchart LR
    A["Audio Input"] --> B["STFT"]
    B --> C["Spectrogram"]
    C --> D["Band Split Processing"]
    D --> E["Segmentation Model<br>(UNet, FPN, etc)"]
    E --> F["Recombine Bands"]
    F --> G["Inverse STFT"]
    G --> H["Separated Audio"]
```

Sources: [models/segm_models.py:190-255](), [models/torchseg_models.py:190-255]()

## Supported Architectures

The repository includes multiple segmentation architectures that can be selected through configuration:

| Architecture | Description | Configuration |
|--------------|-------------|---------------|
| UNet | Convolutional network with skip connections | `decoder_type: unet` |
| FPN | Feature Pyramid Network for multi-scale processing | `decoder_type: fpn` |
| UNet++ | Enhanced UNet with nested skip connections | `decoder_type: unet++` |
| MAnet | UNet with attention mechanisms | `decoder_type: manet` |
| LinkNet | Lightweight encoder-decoder architecture | `decoder_type: linknet` |
| PSPNet | Pyramid Scene Parsing Network | `decoder_type: pspnet` |
| PAN | Pyramid Attention Network | `decoder_type: pan` |
| DeepLabV3 | Atrous convolutions for larger context | `decoder_type: deeplabv3` |
| DeepLabV3+ | Enhanced DeepLabV3 with encoder-decoder structure | `decoder_type: deeplabv3plus` |
| UperNet | Universal Perception Network | Used in Swin implementation |

Sources: [models/segm_models.py:64-187](), [models/torchseg_models.py:64-187]()

## Implementation Details

### STFT Processing

All segmentation models use STFT to convert audio to the frequency domain and back:

```mermaid
classDiagram
    class "STFT" {
        +n_fft
        +hop_length
        +window
        +dim_f
        +__call__(x)
        +inverse(x)
    }
```

The STFT implementation handles complex spectrograms by treating real and imaginary components as separate channels.

Sources: [models/segm_models.py:6-50](), [models/upernet_swin_transformers.py:7-50]()

### Segm_Models_Net Architecture

The primary segmentation model implementation is `Segm_Models_Net`:

```mermaid
classDiagram
    class "Segm_Models_Net" {
        +config
        +num_target_instruments
        +num_subbands
        +first_conv
        +unet_model
        +final_conv
        +stft
        +forward(x)
        +cac2cws(x)
        +cws2cac(x)
    }
```

Key components:
1. **Subband Processing**: Divides the frequency dimension into subbands (`num_subbands`) for more efficient processing
2. **Encoder-Decoder Architecture**: Uses pre-trained encoders from computer vision with various decoder architectures
3. **Skip Connection**: Includes a direct connection from input to output to preserve details

Sources: [models/segm_models.py:190-255]()

### Processing Flow

The processing pipeline consists of these key steps:

```mermaid
sequenceDiagram
    participant I as "Input Audio"
    participant S as "STFT"
    participant B as "Band Splitting<br>(cac2cws)"
    participant F as "First Convolution"
    participant U as "Segmentation Model"
    participant C as "Final Convolution"
    participant R as "Band Recombining<br>(cws2cac)"
    participant IS as "Inverse STFT"
    participant O as "Output Audio"
    
    I->>S: Raw audio
    S->>B: Complex spectrogram
    B->>F: Subbands
    F->>U: Convolutional features
    Note over U: Process with encoder-decoder
    U->>C: Processed features
    C->>R: Separated subbands
    R->>IS: Recombined spectrogram
    IS->>O: Separated audio
```

Sources: [models/segm_models.py:230-255](), [models/torchseg_models.py:230-255]()

## Swin Transformer with UperNet

The repository also implements a specialized segmentation model using the Swin Transformer with UperNet:

```mermaid
flowchart TD
    A["Audio Input"] --> B["STFT"]
    B --> C["Band Split Processing"]
    C --> D["First Conv"]
    D --> E["Transpose Dimensions"]
    E --> F["Swin_UperNet_Model"]
    F --> G["Transpose Back"]
    G --> H["Feature Amplification<br>x * first_conv_out"]
    H --> I["Final Conv"]
    I --> J["Band Recombining"]
    J --> K["Inverse STFT"]
    K --> L["Separated Audio"]
```

This model leverages hierarchical transformers from the vision domain to capture both local and global dependencies in the spectrogram.

Sources: [models/upernet_swin_transformers.py:147-216]()

## Configuration Options

Segmentation-based models are configured through YAML files. Key parameters include:

```yaml
audio:
  chunk_size: 261632
  dim_f: 4096
  hop_length: 512
  n_fft: 8192
  
model:
  encoder_name: tu-maxvit_large_tf_512
  decoder_type: unet
  act: gelu
  num_channels: 128
  num_subbands: 8
  
training:
  batch_size: 8
  lr: 5.0e-05
  use_amp: true
```

Sources: [configs/config_vocals_segm_models.yaml:1-62]()

## Implementation Considerations

### Subband Processing Functions

The models implement special functions to handle subband processing:

1. `cac2cws`: Converts from channel-all-frequency to channel-wise-subband format
2. `cws2cac`: Converts back from channel-wise-subband to channel-all-frequency format

These functions enable more efficient processing of the frequency dimension by dividing it into smaller chunks.

Sources: [models/segm_models.py:216-228](), [models/upernet_swin_transformers.py:177-189]()

### Decoder Selection

The system dynamically selects the appropriate decoder architecture based on configuration:

```mermaid
flowchart TD
    A["get_decoder(config, c)"] --> B{"decoder_type?"}
    B -->|"unet"| C["smp.Unet"]
    B -->|"fpn"| D["smp.FPN"]
    B -->|"unet++"| E["smp.UnetPlusPlus"]
    B -->|"manet"| F["smp.MAnet"]
    B -->|"linknet"| G["smp.Linknet"]
    B -->|"pspnet"| H["smp.PSPNet"]
    B -->|"pan"| I["smp.PAN"]
    B -->|"deeplabv3"| J["smp.DeepLabV3"]
    B -->|"deeplabv3plus"| K["smp.DeepLabV3Plus"]
```

Sources: [models/segm_models.py:64-187]()

## Advantages and Limitations

### Advantages
- Leverages pre-trained computer vision models
- Effective at handling spatial relationships in spectrograms
- Multiple architecture options for different separation tasks
- Can capture both local and global patterns

### Limitations
- High computational requirements, especially for transformer-based models
- May not fully exploit temporal dependencies in audio
- Requires careful handling of phase information

## Comparison with Other Model Types

| Feature | Segmentation Models | Roformer Models | MDX23C/Demucs |
|---------|---------------------|-----------------|---------------|
| Core Approach | Treats spectrograms as images | Processes band-split audio with transformers | Custom audio architecture |
| Pre-training | ImageNet encoders | Language model pre-training | None (trained from scratch) |
| Memory Usage | High, especially for Swin | Medium-high | Medium |
| Processing | Primarily spatial | Balance of temporal-spatial | Specialized for audio |

Sources: [models/segm_models.py](), [models/upernet_swin_transformers.py]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)

</details>



## Purpose and Scope

This document catalogs the 50+ pretrained models available for use with the Music Source Separation Training system. It covers model categories, performance metrics, download links, and usage instructions. For information about the underlying model architectures, see [Model Architectures](#8). For training your own models, see [Core Training System](#4).

## Overview

The repository provides an extensive collection of pretrained models spanning multiple separation tasks, architectures, and performance levels. These models enable immediate use for music source separation without requiring training infrastructure. Models are organized by separation task:

- **Vocal separation**: 2-stem models separating vocals from instrumentals
- **Single-stem extraction**: Models targeting specific instruments or audio characteristics
- **Multi-stem separation**: 4-6 stem models for complete song decomposition
- **Specialized tasks**: Denoising, dereverb, crowd removal, and audio restoration

Models are contributed by the community and hosted on GitHub Releases, Hugging Face Hub, and other platforms. Performance metrics are measured on standardized datasets (MUSDB18HQ test set, Multisong Dataset, or task-specific benchmarks).

**Sources:** [docs/pretrained_models.md:1-100](), [README.md:95-99]()

## Model Storage and Distribution

```mermaid
graph TB
    subgraph "Model Sources"
        GHReleases["GitHub Releases<br/>ZFTurbo/Music-Source-Separation-Training<br/>50+ model versions"]
        HFHub["Hugging Face Hub<br/>Individual contributor spaces<br/>KimberleyJSN, Sucial, anvuew, etc."]
        FBFiles["Facebook AI Files<br/>dl.fbaipublicfiles.com<br/>Official Demucs models"]
        TRvlvr["TRvlvr Model Repo<br/>github.com/TRvlvr/model_repo<br/>Viperx models"]
    end
    
    subgraph "Model Components"
        ConfigYAML["Config YAML<br/>Model architecture params<br/>STFT settings, dimensions"]
        Checkpoint["Checkpoint File<br/>.ckpt / .th / .bin<br/>Trained weights"]
    end
    
    subgraph "Loading System"
        ParseArgs["parse_args_inference<br/>or parse_args_train"]
        LoadConfig["load_config<br/>OmegaConf parsing"]
        GetModel["get_model_from_config<br/>Model instantiation"]
        LoadCheckpoint["load_start_checkpoint<br/>Weight loading"]
    end
    
    subgraph "Usage Modes"
        Inference["inference.py<br/>Separate audio files"]
        Training["train.py<br/>Fine-tune or resume"]
        Validation["valid.py<br/>Evaluate metrics"]
    end
    
    GHReleases --> ConfigYAML
    GHReleases --> Checkpoint
    HFHub --> ConfigYAML
    HFHub --> Checkpoint
    FBFiles --> Checkpoint
    TRvlvr --> ConfigYAML
    TRvlvr --> Checkpoint
    
    ConfigYAML --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> GetModel
    
    Checkpoint --> LoadCheckpoint
    GetModel --> LoadCheckpoint
    
    LoadCheckpoint --> Inference
    LoadCheckpoint --> Training
    LoadCheckpoint --> Validation
```

**Diagram: Pretrained Model Distribution and Loading Pipeline**

Models consist of two components: a configuration YAML file defining architecture parameters and a checkpoint file containing trained weights. The system supports tolerant weight loading, allowing partial weight reuse even when architecture dimensions differ slightly.

**Sources:** [docs/pretrained_models.md:1-73](), [README.md:38-53](), [README.md:66-75]()

## Using Pretrained Models

### Inference with Pretrained Models

To use a pretrained model for audio separation:

```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path path/to/config.yaml \
    --start_check_point path/to/model.ckpt \
    --input_folder input/audio/ \
    --store_dir output/separated/
```

The `--model_type` must match the architecture specified in the config. The `--start_check_point` parameter loads the pretrained weights.

**Sources:** [README.md:61-75]()

### Fine-tuning from Pretrained Weights

Starting from pretrained weights significantly accelerates training:

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point pretrained_model.ckpt \
    --results_path results/ \
    --data_path datasets/my_dataset \
    --valid_path datasets/validation
```

The system supports tolerant loading, allowing weight reuse even when the model configuration differs slightly (e.g., different number of output stems). This is particularly useful for transfer learning across related tasks.

**Sources:** [README.md:32-56](), [README.md:79-80]()

### Weight Compatibility

The checkpoint loading system ([utils/model_utils.py]()) supports two modes:

- **Strict loading**: Requires exact match between checkpoint and model architecture (default for inference)
- **Tolerant loading**: Loads matching weights and initializes non-matching layers randomly (used for fine-tuning)

This flexibility enables:
- Transfer learning from multi-stem models to single-stem models
- Adapting models trained on one sample rate to another
- Reusing encoder/decoder weights while changing the number of output stems

**Sources:** [README.md:79-80]()

## Model Categories and Listings

### Vocal Separation Models

These 2-stem models separate vocals from instrumental accompaniment (labeled as "other"). They represent the most common use case for music source separation.

| Model Architecture | Contributor | SDR Vocals | Config | Weights |
|-------------------|-------------|------------|--------|---------|
| MDX23C | ZFTurbo | 10.17 | [config_vocals_mdx23c.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.0/config_vocals_mdx23c.yaml) | [model_vocals_mdx23c_sdr_10.17.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.0/model_vocals_mdx23c_sdr_10.17.ckpt) |
| HTDemucs4 (MVSep FT) | ZFTurbo | 8.78 | [config_vocals_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_vocals_htdemucs.yaml) | [model_vocals_htdemucs_sdr_8.78.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.0/model_vocals_htdemucs_sdr_8.78.ckpt) |
| Segm Models (VitLarge23) | ZFTurbo | 9.77 | [config_vocals_segm_models.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.0/config_vocals_segm_models.yaml) | [model_vocals_segm_models_sdr_9.77.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.0/model_vocals_segm_models_sdr_9.77.ckpt) |
| Swin Upernet | ZFTurbo | 7.57 | [config_vocals_swin_upernet.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.2/config_vocals_swin_upernet.yaml) | [model_swin_upernet_ep_56_sdr_10.6703.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.2/model_swin_upernet_ep_56_sdr_10.6703.ckpt) |
| BS Mamba2 | ZFTurbo | 8.82 | [config_bs_mamba2_vocals.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.19/config_bs_mamba2_vocals.yaml) | [bs_mamba2_vocals.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.19/bs_mamba2_vocals.ckpt) |
| BS Roformer | viperx | 10.87 | [model_bs_roformer_ep_317_sdr_12.9755.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/viperx/model_bs_roformer_ep_317_sdr_12.9755.yaml) | [model_bs_roformer_ep_317_sdr_12.9755.ckpt](https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/model_bs_roformer_ep_317_sdr_12.9755.ckpt) |
| MelBand Roformer | viperx | 9.67 | [model_mel_band_roformer_ep_3005_sdr_11.4360.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/viperx/model_mel_band_roformer_ep_3005_sdr_11.4360.yaml) | [model_mel_band_roformer_ep_3005_sdr_11.4360.ckpt](https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/model_mel_band_roformer_ep_3005_sdr_11.4360.ckpt) |
| MelBand Roformer | KimberleyJensen | 10.98 | [config_vocals_mel_band_roformer_kj.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/KimberleyJensen/config_vocals_mel_band_roformer_kj.yaml) | [MelBandRoformer.ckpt](https://huggingface.co/KimberleyJSN/melbandroformer/resolve/main/MelBandRoformer.ckpt) |

**Note:** All metrics measured on [Multisong Dataset](https://mvsep.com/en/quality_checker).

The KimberleyJensen MelBand Roformer achieves the highest vocal SDR (10.98) among published models in this repository. The viperx BS Roformer provides competitive performance (10.87) with potentially faster inference due to the Band-Split architecture.

**Sources:** [docs/pretrained_models.md:5-18]()

### Single-Stem Extraction Models

These models target specific instruments or audio characteristics. While they may output multiple stems, quality is optimized for the target stem.

#### Instrument Extraction

| Model | Target Stem | Contributor | SDR | Config | Weights |
|-------|-------------|-------------|-----|--------|---------|
| HTDemucs4 FT Drums | drums | Facebook AI | 11.13 | [config_musdb18_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_htdemucs.yaml) | [f7e0c4bc-ba3fe64a.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/f7e0c4bc-ba3fe64a.th) |
| HTDemucs4 FT Bass | bass | Facebook AI | 11.96 | [config_musdb18_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_htdemucs.yaml) | [d12395a8-e57c48e6.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/d12395a8-e57c48e6.th) |
| HTDemucs4 FT Other | other | Facebook AI | 5.85 | [config_musdb18_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_htdemucs.yaml) | [92cfc3b6-ef3bcb9c.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/92cfc3b6-ef3bcb9c.th) |
| HTDemucs4 FT Vocals | vocals | Facebook AI | 8.38 | [config_musdb18_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_htdemucs.yaml) | [04573f0d-f3cf25b2.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/04573f0d-f3cf25b2.th) |
| BS Roformer | other | viperx | 6.85 | [model_bs_roformer_ep_937_sdr_10.5309.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/viperx/model_bs_roformer_ep_937_sdr_10.5309.yaml) | [model_bs_roformer_ep_937_sdr_10.5309.ckpt](https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/model_bs_roformer_ep_937_sdr_10.5309.ckpt) |

**Note:** HTDemucs4 FT models output 4 stems, but quality is optimized only for the target stem.

#### Specialized Processing Models

| Model | Task | Contributor | SDR | Config | Weights |
|-------|------|-------------|-----|--------|---------|
| MelBand Roformer | Crowd removal | aufr33 + viperx | 5.99 | [model_mel_band_roformer_crowd.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.4/model_mel_band_roformer_crowd.yaml) | [mel_band_roformer_crowd_aufr33_viperx_sdr_8.7144.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.4/mel_band_roformer_crowd_aufr33_viperx_sdr_8.7144.ckpt) |
| MelBand Roformer | Dereverb | anvuew | --- | [dereverb_mel_band_roformer_anvuew.yaml](https://huggingface.co/anvuew/dereverb_mel_band_roformer/resolve/main/dereverb_mel_band_roformer_anvuew.yaml) | [dereverb_mel_band_roformer_anvuew_sdr_19.1729.ckpt](https://huggingface.co/anvuew/dereverb_mel_band_roformer/resolve/main/dereverb_mel_band_roformer_anvuew_sdr_19.1729.ckpt) |
| MelBand Roformer | Denoise | aufr33 | --- | [model_mel_band_roformer_denoise.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.7/model_mel_band_roformer_denoise.yaml) | [denoise_mel_band_roformer_aufr33_sdr_27.9959.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.7/denoise_mel_band_roformer_aufr33_sdr_27.9959.ckpt) |
| MelBand Roformer | Denoise Aggressive | aufr33 | --- | [model_mel_band_roformer_denoise.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.7/model_mel_band_roformer_denoise.yaml) | [denoise_mel_band_roformer_aufr33_aggr_sdr_27.9768.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.7/denoise_mel_band_roformer_aufr33_aggr_sdr_27.9768.ckpt) |
| Apollo | LQ MP3 restoration | JusperLee | --- | [config_apollo.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/configs/config_apollo.yaml) | [pytorch_model.bin](https://huggingface.co/JusperLee/Apollo/resolve/main/pytorch_model.bin) |
| MelBand Roformer | Aspiration removal | SUC-DriverOld | 9.85 | [config_aspiration_mel_band_roformer.yaml](https://huggingface.co/Sucial/Aspiration_Mel_Band_Roformer/blob/main/config_aspiration_mel_band_roformer.yaml) | [aspiration_mel_band_roformer_sdr_18.9845.ckpt](https://huggingface.co/Sucial/Aspiration_Mel_Band_Roformer/blob/main/aspiration_mel_band_roformer_sdr_18.9845.ckpt) |
| MDX23C | Phantom centre extraction | wesleyr36 | 72.23 (L1Freq) | [config_mdx23c_similarity.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.10/config_mdx23c_similarity.yaml) | [model_mdx23c_ep_271_l1_freq_72.2383.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.10/model_mdx23c_ep_271_l1_freq_72.2383.ckpt) |
| MelBand Roformer | Vocals dereverb/deecho | SUC-DriverOld | 10.01 | [config_dereverb-echo_mel_band_roformer.yaml](https://huggingface.co/Sucial/Dereverb-Echo_Mel_Band_Roformer/resolve/main/config_dereverb-echo_mel_band_roformer.yaml) | [dereverb-echo_mel_band_roformer_sdr_10.0169.ckpt](https://huggingface.co/Sucial/Dereverb-Echo_Mel_Band_Roformer/resolve/main/dereverb-echo_mel_band_roformer_sdr_10.0169.ckpt) |

These specialized models address specific audio processing challenges beyond standard instrument separation. The denoising models achieve very high SDR (27+) on noise removal tasks, while the dereverb models effectively remove room acoustics.

**Sources:** [docs/pretrained_models.md:20-38]()

### Multi-Stem Separation Models

These models perform complete decomposition of music into 4-6 instrumental stems, trained on diverse datasets including proprietary collections.

| Model | Stems | Contributor | Avg SDR | Multisong Per-Stem SDR | Config | Weights |
|-------|-------|-------------|---------|------------------------|--------|---------|
| BandIt Plus | speech / music / effects | ZFTurbo | 11.50 | speech: 15.64, music: 9.18, effects: 9.69 | [config_dnr_bandit_bsrnn_multi_mus64.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.3/config_dnr_bandit_bsrnn_multi_mus64.yaml) | [model_bandit_plus_dnr_sdr_11.47.chpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.3/model_bandit_plus_dnr_sdr_11.47.chpt) |
| HTDemucs4 | bass / drums / vocals / other | Facebook AI | 9.16 | bass: 11.76, drums: 10.88, vocals: 8.24, other: 5.74 | [config_musdb18_htdemucs.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_htdemucs.yaml) | [955717e8-8726e21a.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/955717e8-8726e21a.th) |
| HTDemucs4 (6 stems) | bass / drums / vocals / other / piano / guitar | Facebook AI | --- | bass: 11.22, drums: 10.22, vocals: 8.05, other: ---, piano: ---, guitar: --- | [config_htdemucs_6stems.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_htdemucs_6stems.yaml) | [5c90dfd2-34c22ccb.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/5c90dfd2-34c22ccb.th) |
| Demucs3 mmi | bass / drums / vocals / other | Facebook AI | 8.88 | bass: 11.17, drums: 10.70, vocals: 8.22, other: 5.42 | [config_musdb18_demucs3_mmi.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_musdb18_demucs3_mmi.yaml) | [75fc33f5-1941ce65.th](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/75fc33f5-1941ce65.th) |

#### Drum Separation Models

Specialized models for detailed drum kit decomposition:

| Model | Stems | Contributor | DrumSep Test SDR | Config | Weights |
|-------|-------|-------------|------------------|--------|---------|
| DrumSep HTDemucs | kick / snare / cymbals / toms | inagoy | kick: 10.52, snare: 6.05, toms: 4.68, hh-cymbals: 5.03 | [config_drumsep.yaml](https://raw.githubusercontent.com/ZFTurbo/Music-Source-Separation-Training/main/configs/config_drumsep.yaml) | [model_drumsep.th](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.5/model_drumsep.th) |
| DrumSep MDX23C | kick / snare / toms / hh / ride / crash | aufr33 + jarredou | kick: 14.54, snare: 9.79, toms: 10.63, hh: 3.19, cymbals: 6.08 | [aufr33-jarredou_DrumSep_model_mdx23c_ep_141_sdr_10.8059.yaml](https://github.com/jarredou/models/releases/download/aufr33-jarredou_MDX23C_DrumSep_model_v0.1/aufr33-jarredou_DrumSep_model_mdx23c_ep_141_sdr_10.8059.yaml) | [aufr33-jarredou_DrumSep_model_mdx23c_ep_141_sdr_10.8059.ckpt](https://github.com/jarredou/models/releases/download/aufr33-jarredou_MDX23C_DrumSep_model_v0.1/aufr33-jarredou_DrumSep_model_mdx23c_ep_141_sdr_10.8059.ckpt) |
| DrumSep MDX23C (5 stems) | kick / snare / toms / hh / cymbals | jarredou | kick: 16.66, snare: 11.53, toms: 12.33, hh: 4.04, cymbals: 6.36 | [config_mdx23c.yaml](https://github.com/jarredou/models/releases/download/DrumSep/config_mdx23c.yaml) | [drumsep_5stems_mdx23c_jarredou.ckpt](https://github.com/jarredou/models/releases/download/DrumSep/drumsep_5stems_mdx23c_jarredou.ckpt) |

The jarredou MDX23C model achieves the highest per-component SDR scores for drum separation, particularly excelling at kick drum (16.66) and snare (11.53) extraction.

**Sources:** [docs/pretrained_models.md:40-51]()

### MUSDB18HQ-Trained Multi-Stem Models

These models were trained exclusively on the MUSDB18HQ dataset (100 training songs), making them particularly useful for:
- Fine-tuning starting points (smaller training data = less overfitting risk)
- Standardized comparison baselines
- Limited computational budget scenarios

All models separate 4 stems: bass / drums / vocals / other

| Model Architecture | Contributor | MUSDB Test Avg | Multisong Avg | Config | Weights |
|-------------------|-------------|----------------|---------------|--------|---------|
| MDX23C | ZFTurbo | 7.15 | 7.02 | [config_musdb18_mdx23c.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.1/config_musdb18_mdx23c.yaml) | [model_mdx23c_ep_168_sdr_7.0207.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.1/model_mdx23c_ep_168_sdr_7.0207.ckpt) |
| SCNet Small | starrytong | 9.03 | 8.87 | [config_musdb18_scnet.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.6/config_musdb18_scnet.yaml) | [scnet_checkpoint_musdb18.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.6/scnet_checkpoint_musdb18.ckpt) |
| SCNet Tran Small | ZFTurbo | 8.92 | 8.97 | [config_musdb18_scnet_tran.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.14/config_musdb18_scnet_tran.yaml) | [model_scnet_tran_sdr_8.9272.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.14/model_scnet_tran_sdr_8.9272.ckpt) |
| SCNet Masked Small | ZFTurbo | 8.81 | 8.86 | [config_musdb18_scnet_small.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.16/config_musdb18_scnet_small.yaml) | [model_scnet_masked_ep_156_sdr_8.8149.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.16/model_scnet_masked_ep_156_sdr_8.8149.ckpt) |
| SCNet Large | ZFTurbo | 9.32 | 9.19 | [config_musdb18_scnet_large.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.8/config_musdb18_scnet_large.yaml) | [model_scnet_sdr_9.3244.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.8/model_scnet_sdr_9.3244.ckpt) |
| SCNet Large | starrytong | 9.70 | 9.28 | [config_musdb18_scnet_large_starrytong.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.9/config_musdb18_scnet_large_starrytong.yaml) | [SCNet-large_starrytong_fixed.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.9/SCNet-large_starrytong_fixed.ckpt) |
| SCNet XL | ZFTurbo | 9.80 | 9.72 | [config_musdb18_scnet_xl.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.13/config_musdb18_scnet_xl.yaml) | [model_scnet_ep_54_sdr_9.8051.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.13/model_scnet_ep_54_sdr_9.8051.ckpt) |
| SCNet XL IHF | ZFTurbo | 10.08 | 9.92 | [config_musdb18_scnet_xl_more_wide_v5.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.15/config_musdb18_scnet_xl_more_wide_v5.yaml) | [model_scnet_ep_36_sdr_10.0891.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.15/model_scnet_ep_36_sdr_10.0891.ckpt) |
| SCNet Masked XL IHF | ZFTurbo | 9.82 | 9.67 | [config_musdb18_scnet_xl_ihf.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.17/config_musdb18_scnet_xl_ihf.yaml) | [model_scnet_masked_ep_111_sdr_9.8286.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.17/model_scnet_masked_ep_111_sdr_9.8286.ckpt) |
| BS Roformer | ZFTurbo | 9.65 | 9.38 | [config_bs_roformer_384_8_2_485100.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.12/config_bs_roformer_384_8_2_485100.yaml) | [model_bs_roformer_ep_17_sdr_9.6568.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.12/model_bs_roformer_ep_17_sdr_9.6568.ckpt) |
| BS Conformer (Medium) | ZFTurbo | 9.18 | 8.84 | [config_musdb18_bs_conformer_infer.yaml](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.18/config_musdb18_bs_conformer_infer.yaml) | [fused_model_bs_conformer_sdr_9.18.ckpt](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.18/fused_model_bs_conformer_sdr_9.18.ckpt) |

```mermaid
graph LR
    subgraph "Performance Tiers"
        Tier1["Tier 1: SDR 10+<br/>SCNet XL IHF: 10.08"]
        Tier2["Tier 2: SDR 9.5-10<br/>SCNet XL: 9.80<br/>SCNet Masked XL IHF: 9.82<br/>SCNet Large starrytong: 9.70<br/>BS Roformer: 9.65"]
        Tier3["Tier 3: SDR 9-9.5<br/>SCNet Large: 9.32<br/>BS Conformer: 9.18<br/>SCNet Small: 9.03"]
        Tier4["Tier 4: SDR <9<br/>SCNet variants: 8.81-8.97<br/>MDX23C: 7.15"]
    end
    
    MUSDB18["MUSDB18HQ Dataset<br/>100 training songs<br/>50 test songs"]
    
    MUSDB18 --> Tier1
    MUSDB18 --> Tier2
    MUSDB18 --> Tier3
    MUSDB18 --> Tier4
    
    Tier1 --> FineTune["Fine-tuning Base<br/>Highest quality starting point"]
    Tier2 --> FineTune
    Tier3 --> Baseline["Comparison Baseline<br/>Standard reference"]
    Tier4 --> Quick["Quick Experiments<br/>Faster training"]
```

**Diagram: MUSDB18HQ-Trained Model Performance Hierarchy**

The SCNet architecture dominates the top performance tiers, with the XL IHF variant achieving 10.08 SDR on MUSDB test set. The "IHF" designation indicates an "Intermediate High Frequency" configuration with wider frequency band processing.

**Sources:** [docs/pretrained_models.md:52-70]()

### Experimental MelBand Roformer Models

The repository includes detailed ablation studies of MelBand Roformer architectures trained on MUSDB18HQ, varying multiple hyperparameters:

| Avg SDR | Chunk Size | Depth | Dim | MLP Factor | Skip Conn. | Hop | FFT | Dropout | Batch | Config | Weights |
|---------|------------|-------|-----|------------|------------|-----|-----|---------|-------|--------|---------|
| 5.12 | 88200 | 2 | 64 | 1 | No | 441 | 2048 | 0/0 | 32 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_53_sdr_5.1235_config_mel_64_2_1_88200_experimental.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_53_sdr_5.1235.ckpt) |
| 6.47 | 88200 | 4 | 128 | 1 | No | 441 | 2048 | 0.1/0.1 | 28 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_38_sdr_6.4698.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_38_sdr_6.4698.ckpt) |
| 6.70 | 88200 | 4 | 128 | 1 | No | 882 | 4096 | 0/0 | 20 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_166_sdr_6.7022_config_mel_128_4_1_88200_big_fft_4096.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_166_sdr_6.7022.ckpt) |
| 7.81 | 88200 | 6 | 256 | 1 | Yes | 441 | 2048 | 0.1/0.1 | 16 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_168_sdr_7.8127_config_mel_256_6_1_88200.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_168_sdr_7.8127.ckpt) |
| 6.49 | 176400 | 4 | 128 | 1 | Yes | 441 | 2048 | 0.1/0.1 | 8 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_15_sdr_6.4908.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_15_sdr_6.4908.ckpt) |
| 6.52 | 176400 | 4 | 128 | 2 | Yes | 441 | 2048 | 0.1/0.1 | 8 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_9_sdr_6.5254.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_9_sdr_6.5254.ckpt) |
| 7.04 | 352800 | 4 | 128 | 1 | No | 882 | 4096 | 0/0 | 5 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_48_sdr_7.0412_config_mel_128_4_1_352800_big_fft_4096.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_experimental_ep_48_sdr_7.0412.ckpt) |
| 8.22 | 352800 | 4 | 256 | 1 | No | 441 | 2048 | 0/0 | 5 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_1_sdr_8.2175.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_1_sdr_8.2175.ckpt) |
| 6.87 | 485100 | 4 | 128 | 1 | No | 441 | 2048 | 0.1/0.1 | 5 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_7_sdr_6.8652.yaml) | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_7_sdr_6.8652.ckpt) |
| 8.94 | 485100 | 8 | 384 | 4 | Yes | 882 | 4096 | 0/0 | 2 | [Link](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_5_sdr_8.9443_config_mel_384_8_4_485100_big_fft_4096_skip_connect.yaml) | [Weights Part 1](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_5_sdr_8.9443.zip.001) + [Part 2](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.11/model_mel_band_roformer_ep_5_sdr_8.9443.zip.002) |

**Key Findings:**
- **Depth**: Increasing from 2→4→6→8 layers consistently improves performance
- **Dimension**: Larger dims (256, 384) significantly outperform smaller (64, 128)
- **Chunk Size**: Longer chunks (352800, 485100) generally perform better but require more memory
- **Skip Connections**: Enable training of deeper models and typically improve results
- **FFT Size**: Larger FFT (4096 vs 2048) provides marginal improvement
- **MLP Expansion Factor**: Higher values (4) work well with larger models
- **Best Configuration**: 485100 chunk, depth 8, dim 384, MLP factor 4, skip connections, large FFT (8.94 SDR)

Note: The largest model (8.94 SDR) has checkpoint files split into two parts (>3GB total) due to size constraints.

**Sources:** [docs/mel_roformer_experiments.md:1-21]()

## Performance Metrics Explained

### Signal-to-Distortion Ratio (SDR)

**SDR** is the primary metric used throughout the model zoo, measuring separation quality in decibels (dB):

- **Higher is better**: Each 3dB increase represents roughly 2x better perceptual quality
- **Typical ranges**: 
  - 5-7 dB: Basic separation, artifacts present
  - 7-9 dB: Good separation, suitable for many applications
  - 9-11 dB: Excellent separation, professional quality
  - 11+ dB: State-of-the-art, near-perfect separation

SDR accounts for artifacts, interference from other sources, and overall fidelity. It is computed per-stem and often reported as an average across all stems.

### Other Metrics

**L1Freq**: L1 loss in frequency domain, used for similarity-based tasks (lower is better)

**Multisong vs MUSDB Test**: 
- **MUSDB test**: Standard 50-song benchmark from MUSDB18HQ dataset
- **Multisong Dataset**: Proprietary evaluation set from [mvsep.com](https://mvsep.com/en/quality_checker) with broader musical diversity

**DrumSep Test**: Specialized benchmark for drum separation models

**Sources:** [docs/pretrained_models.md:18](), [docs/pretrained_models.md:38]()

## Model Selection Guide

```mermaid
graph TB
    Start["Model Selection Decision Tree"]
    
    Start --> Task{Separation Task?}
    
    Task -->|Vocal Extraction| VocalPath{Quality vs Speed?}
    Task -->|Full Decomposition| MultiPath{Training Data?}
    Task -->|Drum Details| DrumPath["Use DrumSep Models<br/>jarredou MDX23C for best quality"]
    Task -->|Specialized| SpecPath{Task Type?}
    
    VocalPath -->|Best Quality| VocalBest["KimberleyJensen MelBand Roformer<br/>SDR: 10.98"]
    VocalPath -->|Balanced| VocalBal["viperx BS Roformer<br/>SDR: 10.87<br/>Faster inference"]
    VocalPath -->|Fastest| VocalFast["BS Mamba2<br/>SDR: 8.82<br/>Low memory"]
    
    MultiPath -->|Rich/Diverse| Multi4["HTDemucs4 Multi-Stem<br/>Avg SDR: 9.16<br/>4 or 6 stems"]
    MultiPath -->|MUSDB18HQ only| MultiMUSDB["SCNet XL IHF<br/>MUSDB: 10.08<br/>Best for fine-tuning"]
    
    SpecPath -->|Denoise| SpecDenoise["MelBand Roformer aufr33<br/>Normal or Aggressive<br/>SDR: 27.99"]
    SpecPath -->|Dereverb| SpecDereverb["MelBand Roformer anvuew<br/>General reverb removal<br/>SDR: 19.17"]
    SpecPath -->|Crowd Removal| SpecCrowd["MelBand Roformer<br/>aufr33 + viperx"]
    SpecPath -->|MP3 Restore| SpecMP3["Apollo<br/>JusperLee"]
    
    VocalBest --> Deploy["Download + Configure"]
    VocalBal --> Deploy
    VocalFast --> Deploy
    Multi4 --> Deploy
    MultiMUSDB --> Deploy
    DrumPath --> Deploy
    SpecDenoise --> Deploy
    SpecDereverb --> Deploy
    SpecCrowd --> Deploy
    SpecMP3 --> Deploy
```

**Diagram: Model Selection Decision Tree**

### Selection Criteria

**For Vocal Separation:**
- Best quality: KimberleyJensen MelBand Roformer (SDR 10.98)
- Production use: viperx BS Roformer (SDR 10.87, faster)
- Resource-constrained: BS Mamba2 (SDR 8.82, efficient)

**For Multi-Stem Separation:**
- General use: HTDemucs4 (diverse training data, robust)
- Fine-tuning base: SCNet XL IHF (clean MUSDB18HQ training, 10.08 SDR)
- Drum focus: DrumSep models for detailed kit separation

**For Specialized Tasks:**
- Each specialized model is purpose-built and recommended for its specific task
- Denoising models achieve exceptional quality (SDR 27+)
- Dereverb/restoration models handle various degradation types

**Sources:** [docs/pretrained_models.md:1-73]()

## Contributing Pretrained Models

The repository actively encourages community contributions of trained models. To share a model:

1. **Train and validate** your model following the training guidelines
2. **Measure metrics** on standard benchmarks (MUSDB18HQ test set or Multisong Dataset)
3. **Upload** config and checkpoint to a public hosting service:
   - GitHub Releases (for repository releases)
   - Hugging Face Hub (for individual models)
   - Other permanent hosting
4. **Submit details** in [GitHub Issue #1](https://github.com/ZFTurbo/Music-Source-Separation-Training/issues/1)

Include:
- Model architecture and configuration
- Training dataset(s) used
- Performance metrics with evaluation methodology
- Download links for config and weights
- Any special notes about usage or limitations

The community benefits from diverse models covering different architectures, training datasets, and target tasks. Models trained on limited data (like MUSDB18HQ-only) are particularly valuable as fine-tuning starting points.

**Sources:** [docs/pretrained_models.md:1-4](), [README.md:95-99]()

## Model File Formats

### Checkpoint Format by Architecture

Different model architectures use different checkpoint formats:

| Format | Architectures | Typical Source | Example |
|--------|---------------|----------------|---------|
| `.ckpt` | MDX23C, SCNet, Roformer variants, BandIt, Mamba2, Conformer | PyTorch Lightning checkpoints | `model_vocals_mdx23c_sdr_10.17.ckpt` |
| `.th` | HTDemucs, Demucs3 | PyTorch state dict | `955717e8-8726e21a.th` |
| `.bin` | Apollo | Raw PyTorch tensor file | `pytorch_model.bin` |
| `.chpt` | BandIt Plus | Custom checkpoint format | `model_bandit_plus_dnr_sdr_11.47.chpt` |

### Config File Structure

All models require a YAML configuration file. Example structure from MelBand Roformer:

```yaml
model:
  dim: 384                    # Embedding dimension
  depth: 6                    # Number of transformer blocks
  num_stems: 4                # Output stems
  num_bands: 60               # Mel-scale frequency bands
  dim_head: 64                # Attention head dimension
  heads: 8                    # Number of attention heads
  stft_n_fft: 2048           # STFT parameters
  stft_hop_length: 441
  stft_win_length: 2048

inference:
  batch_size: 4               # Inference batch size
  num_overlap: 2              # Chunk overlap factor
  normalize: false            # Input normalization
```

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97](), [configs/config_bs_mamba2_vocals.yaml:1-104]()

## Loading Pretrained Models in Code

### From Local Files

```python
from utils.model_utils import get_model_from_config, load_start_checkpoint

# Load model architecture from config
model = get_model_from_config(
    model_type='mel_band_roformer',
    config_path='path/to/config.yaml'
)

# Load pretrained weights
load_start_checkpoint(
    model=model,
    args=args,
    config=config,
    start_check_point='path/to/checkpoint.ckpt',
    strict=True  # Set False for tolerant loading
)
```

### Model Architecture Mapping

The `model_type` parameter determines which architecture class is instantiated:

| model_type | Python Module | Config Key |
|------------|---------------|------------|
| `mel_band_roformer` | `models.bs_roformer.bs_roformer.MelBandRoformer` | Model config |
| `bs_roformer` | `models.bs_roformer.bs_roformer.BSRoformer` | Model config |
| `bs_mamba2` | `models.bs_mamba2_code.bs_mamba2.BSMamba2Model` | Model config |
| `htdemucs` | `models.demucs4ht.demucs.Demucs` | Model config |
| `mdx23c` | `models.mdx23c_tfc_tdf_v3.mdx23c_tfc_tdf_v3.TFC_TDF_net` | Model config |
| `scnet` | `models.scnet.scnet.SCNet` | Model config |
| `bs_conformer` | `models.bs_conformer.bs_conformer.BSConformer` | Model config |

**Sources:** [README.md:6-26]()

## Notes and Best Practices

### Checkpoint Compatibility

- **Tolerant loading** is enabled by default for training, allowing weight reuse across slightly different architectures
- **Strict loading** is recommended for inference to ensure exact model reproduction
- Models can often be loaded with different `num_stems` configurations, useful for extracting single instruments from multi-stem models

### Memory Requirements

Approximate GPU memory requirements for inference (batch_size=1):

- **Small models** (MDX23C, SCNet Small, BS Mamba2): 4-8 GB
- **Medium models** (HTDemucs4, BS Roformer): 8-16 GB
- **Large models** (SCNet XL, large MelBand Roformer): 16-24 GB
- **Extra large models** (experimental MelBand Roformer 8x384): 24+ GB

Training requires 2-4x more memory than inference due to gradient storage.

### Model Updates

Some models have multiple versions with improvements over time. Check GitHub release notes for:
- Architecture optimizations
- Bug fixes in checkpoint loading
- Updated training strategies

The repository maintainers periodically update models as training techniques improve.

**Sources:** [README.md:79-80](), [docs/mel_roformer_experiments.md:1-21]()

---

# Page: Loss Functions and Metrics

# Loss Functions and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)
- [utils/metrics.py](utils/metrics.py)

</details>



## Purpose and Scope

This document covers the loss functions used during model training and the evaluation metrics used during validation and inference. Loss functions guide gradient-based optimization during training, while metrics provide human-interpretable quality measurements for model selection and comparison. 

For information about how losses are integrated into the training loop, see [Core Training System](#4). For details on validation pipeline execution and metric computation, see [Validation System](#5).

---

## System Overview

The system implements a **multi-loss composition** approach for training and a comprehensive **metric suite** for evaluation. Loss functions operate in both time and frequency domains, can be combined with configurable weights, and support robust variants for outlier handling. Metrics include standard signal processing measures (SDR, SI-SDR) and perceptual quality metrics (AuraSTFT, Log-WMSE, bleedless/fullness).

```mermaid
graph TB
    subgraph "Training: Loss Composition"
        ChoiceLoss["choice_loss()<br/>[utils/losses.py:191-295]"]
        Args["argparse.Namespace<br/>Loss selection & coefficients"]
        Config["ConfigDict<br/>Loss hyperparameters"]
        
        Args --> ChoiceLoss
        Config --> ChoiceLoss
        
        MaskedLoss["masked_loss()<br/>Quantile-masked MSE"]
        MSELoss["nn.MSELoss()<br/>Standard MSE"]
        L1Loss["F.l1_loss()<br/>Mean absolute error"]
        MultiSTFT["multistft_loss()<br/>Multi-res STFT"]
        LogWMSE["log_wmse_loss<br/>Perceptual weighted MSE"]
        SpecRMSE["spec_rmse_loss()<br/>STFT domain RMSE"]
        SpecMasked["spec_masked_loss()<br/>Robust spectral loss"]
        
        ChoiceLoss --> MaskedLoss
        ChoiceLoss --> MSELoss
        ChoiceLoss --> L1Loss
        ChoiceLoss --> MultiSTFT
        ChoiceLoss --> LogWMSE
        ChoiceLoss --> SpecRMSE
        ChoiceLoss --> SpecMasked
        
        CompositeLoss["Weighted Sum<br/>total = Σ(coef_i × loss_i)"]
        
        MaskedLoss --> CompositeLoss
        MSELoss --> CompositeLoss
        L1Loss --> CompositeLoss
        MultiSTFT --> CompositeLoss
        LogWMSE --> CompositeLoss
        SpecRMSE --> CompositeLoss
        SpecMasked --> CompositeLoss
    end
    
    subgraph "Evaluation: Metric Computation"
        GetMetrics["get_metrics()<br/>[utils/metrics.py:359-429]"]
        MetricList["List of metric names"]
        RefEstMix["reference, estimate, mixture<br/>numpy arrays"]
        
        MetricList --> GetMetrics
        RefEstMix --> GetMetrics
        
        SDR["sdr()<br/>Signal-to-Distortion Ratio"]
        KSDR["k_sdr()<br/>Normalized SDR"]
        SISDR["si_sdr()<br/>Scale-Invariant SDR"]
        L1Freq["L1Freq_metric()<br/>Spectral L1 distance"]
        LogWMSEMetric["LogWMSE_metric()<br/>Perceptual quality"]
        AuraSTFT["AuraSTFT_metric()<br/>STFT-based quality"]
        AuraMRSTFT["AuraMRSTFT_metric()<br/>Multi-res STFT quality"]
        BleedFull["bleed_full()<br/>Bleedless & Fullness"]
        
        GetMetrics --> SDR
        GetMetrics --> KSDR
        GetMetrics --> SISDR
        GetMetrics --> L1Freq
        GetMetrics --> LogWMSEMetric
        GetMetrics --> AuraSTFT
        GetMetrics --> AuraMRSTFT
        GetMetrics --> BleedFull
        
        MetricsDict["Dict of metric values<br/>{'sdr': 8.5, 'si_sdr': 9.2, ...}"]
        
        SDR --> MetricsDict
        KSDR --> MetricsDict
        SISDR --> MetricsDict
        L1Freq --> MetricsDict
        LogWMSEMetric --> MetricsDict
        AuraSTFT --> MetricsDict
        AuraMRSTFT --> MetricsDict
        BleedFull --> MetricsDict
    end
    
    TrainLoop["Training Loop<br/>[train.py]"]
    ValidLoop["Validation Loop<br/>[valid.py]"]
    
    TrainLoop --> CompositeLoss
    ValidLoop --> MetricsDict
```

**Sources:** [utils/losses.py:191-295](), [utils/metrics.py:359-429]()

---

## Loss Function Factory: `choice_loss`

The `choice_loss` function ([utils/losses.py:191-295]()) builds a composite loss callable from configuration. It returns a function `multi_loss(y_pred, y_true, x=None)` that sums all enabled loss terms weighted by their coefficients.

### Function Signature

```python
def choice_loss(
    args: argparse.Namespace,
    config: ConfigDict
) -> Callable[[Any, Any, Union[Any, None]], torch.Tensor]
```

### Configuration Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `args.loss` | List[str] | CLI/args | List of loss names to enable (e.g., `['mse_loss', 'multistft_loss']`) |
| `args.masked_loss_coef` | float | CLI/args | Weight coefficient for masked loss |
| `args.mse_loss_coef` | float | CLI/args | Weight coefficient for MSE loss |
| `args.l1_loss_coef` | float | CLI/args | Weight coefficient for L1 loss |
| `args.multistft_loss_coef` | float | CLI/args | Weight coefficient for multi-resolution STFT loss |
| `args.log_wmse_loss_coef` | float | CLI/args | Weight coefficient for log-WMSE loss |
| `args.spec_rmse_loss_coef` | float | CLI/args | Weight coefficient for spectral RMSE loss |
| `args.spec_masked_loss_coef` | float | CLI/args | Weight coefficient for spectral masked loss |
| `config.training.q` | float | Config | Quantile threshold for masked losses (default: 0.9) |
| `config.training.coarse_loss_clip` | bool | Config | Whether to average spatial dims before masking |

**Sources:** [utils/losses.py:191-295]()

---

## Time-Domain Loss Functions

### 1. Masked Loss (Robust MSE)

**Function:** `masked_loss(y_, y, q, coarse=True)` ([utils/losses.py:49-81]())

Computes a quantile-masked MSE that provides robustness to outliers by discarding the largest residuals. Only residuals below the `q`-quantile threshold are included in the loss calculation.

**Mathematical Formulation:**
```
loss_elementwise = (y_pred - y_true)²
quantile_threshold = quantile(loss_elementwise, q)
mask = loss_elementwise < quantile_threshold
loss = mean(loss_elementwise * mask)
```

**Parameters:**
- `y_` (torch.Tensor): Predicted tensor
- `y` (torch.Tensor): Ground truth tensor  
- `q` (float): Quantile threshold in (0, 1], typically 0.9
- `coarse` (bool): If True, average over last two dimensions before masking

**Use Case:** Provides robustness against outliers and artifacts in training data. Particularly useful when training data contains occasional corrupted chunks or alignment issues.

**Sources:** [utils/losses.py:49-81]()

### 2. MSE Loss

**Function:** `nn.MSELoss()` (PyTorch standard)

Standard mean squared error loss. Enabled when `'mse_loss'` is in `args.loss`.

**Mathematical Formulation:**
```
loss = mean((y_pred - y_true)²)
```

**Use Case:** Basic time-domain fidelity. Simple and stable for initial training phases.

**Sources:** [utils/losses.py:229-233]()

### 3. L1 Loss

**Function:** `F.l1_loss()` (PyTorch standard)

Mean absolute error loss. Enabled when `'l1_loss'` is in `args.loss`.

**Mathematical Formulation:**
```
loss = mean(|y_pred - y_true|)
```

**Use Case:** Less sensitive to outliers than MSE. Often combined with spectral losses for balanced time-frequency optimization.

**Sources:** [utils/losses.py:235-238]()

---

## Frequency-Domain Loss Functions

### 4. Multi-Resolution STFT Loss

**Function:** `multistft_loss(y_, y, loss_multistft)` ([utils/losses.py:12-46]())

Computes loss across multiple STFT resolutions using the `auraloss.freq.MultiResolutionSTFTLoss` library. Compares magnitude spectrograms at different time-frequency resolutions for comprehensive spectral matching.

**STFT Parameters (from config):**

```python
loss_options = dict(config.get('loss_multistft', {}))
# Typical values:
# fft_sizes = [1024, 2048, 4096]
# hop_sizes = [256, 512, 1024]
# win_lengths = [1024, 2048, 4096]
```

**Processing:**
1. Reshapes input tensors to (B, C*T, L) if needed
2. Computes STFT at multiple resolutions
3. Compares magnitude spectra with configurable weights
4. Returns combined spectral distance

**Use Case:** Ensures frequency-domain fidelity across multiple time-frequency trade-offs. Critical for music separation where both transient (high-time-resolution) and tonal (high-frequency-resolution) content matters.

**Sources:** [utils/losses.py:12-46](), [utils/losses.py:240-246]()

### 5. Log-WMSE Loss

**Function:** `LogWMSE` from `torch_log_wmse` library ([utils/losses.py:248-259]())

Perceptual weighted MSE operating in log-magnitude spectral space. Implements frequency-dependent weighting that aligns with human auditory perception.

**Parameters:**
- `audio_length`: Audio duration in seconds (computed from chunk_size / sample_rate)
- `sample_rate`: Typically 44100 Hz
- `return_as_loss`: True (returns loss value, not metric)
- `bypass_filter`: Configurable frequency filtering bypass

**Signature:**
```python
log_wmse(mixture, y_pred, y_true)
```

**Note:** This loss requires the mixture input `x` in addition to predictions and targets.

**Use Case:** Emphasizes perceptually important frequency regions. Useful for vocal separation where intelligibility in speech frequency bands is critical.

**Sources:** [utils/losses.py:248-259]()

### 6. Spectral RMSE Loss

**Function:** `spec_rmse_loss(estimate, sources, stft_config)` ([utils/losses.py:83-125]())

Computes RMSE in the complex STFT domain by representing complex values as real+imaginary pairs and applying L2 distance.

**STFT Configuration (from model config):**
```python
stft_config = {
    'n_fft': config.model.nfft,          # typically 4096
    'hop_length': config.model.hop_size,  # typically 1024
    'win_length': config.model.win_size,  # typically 4096
    'center': True,
    'normalized': config.model.normalized
}
```

**Processing:**
1. Compute STFT for predictions and targets
2. Convert complex values to (real, imag) representation
3. Compute MSE over spectral representation
4. Take square root (RMSE) and mean over dimensions

**Use Case:** Direct spectral-domain optimization. Particularly effective for models that operate internally in STFT domain (e.g., MDX23C, SCNet).

**Sources:** [utils/losses.py:83-125](), [utils/losses.py:261-271]()

### 7. Spectral Masked Loss

**Function:** `spec_masked_loss(estimate, sources, stft_config, q, coarse)` ([utils/losses.py:128-188]())

Quantile-masked MSE in the complex STFT domain. Combines the robustness of masked loss with frequency-domain optimization.

**Processing:**
1. Compute STFT for predictions and targets
2. Calculate elementwise MSE in spectral domain
3. Optionally average over spectral dimensions (if coarse=True)
4. Mask out highest-error elements using q-quantile threshold

**Use Case:** Robust spectral optimization. Useful when frequency content varies significantly across chunks or when harmonics/transients need different treatment.

**Sources:** [utils/losses.py:128-188](), [utils/losses.py:273-287]()

---

## Loss Function Usage in Training

```mermaid
graph LR
    subgraph "Configuration Phase"
        ConfigFile["config.yaml<br/>loss_multistft settings<br/>training.q, coarse_loss_clip"]
        ArgsParse["parse_args_train()<br/>--loss=['mse_loss','multistft_loss']<br/>--mse_loss_coef=1.0<br/>--multistft_loss_coef=0.5"]
    end
    
    subgraph "Loss Initialization"
        ChoiceLoss["loss_fn = choice_loss(args, config)"]
    end
    
    subgraph "Training Loop"
        Forward["model(mixture)<br/>→ predictions"]
        LossCompute["loss = loss_fn(predictions, sources, mixture)"]
        Backward["loss.backward()"]
        OptStep["optimizer.step()"]
    end
    
    ConfigFile --> ChoiceLoss
    ArgsParse --> ChoiceLoss
    ChoiceLoss --> Forward
    Forward --> LossCompute
    LossCompute --> Backward
    Backward --> OptStep
```

**Note:** Some models (BS-Roformer, Conformer, BSMamba2) compute loss internally in their `forward()` method. For these models, the external loss computation is bypassed.

**Sources:** [utils/losses.py:191-295](), Training scripts

---

## Evaluation Metrics System

The metrics system provides comprehensive quality assessment for separated audio. Unlike loss functions (which must be differentiable), metrics can use non-differentiable operations and external libraries for more accurate quality measurement.

### Metric Factory: `get_metrics`

**Function:** `get_metrics(metrics, reference, estimate, mix, device='cpu', k=10)` ([utils/metrics.py:359-429]())

Computes requested metrics on reference-estimate pairs and returns a dictionary of results.

**Parameters:**
- `metrics` (List[str]): List of metric names to compute
- `reference` (np.ndarray): Ground truth audio, shape (channels, length)
- `estimate` (np.ndarray): Predicted audio, shape (channels, length)
- `mix` (np.ndarray): Mixture audio, shape (channels, length)
- `device` (str): Computation device ('cpu' or 'cuda')
- `k` (float): Normalization parameter for k_sdr metric

**Returns:** Dictionary mapping metric names to float values

**Sources:** [utils/metrics.py:359-429]()

---

## Signal-to-Distortion Ratio Metrics

### 1. SDR (Signal-to-Distortion Ratio)

**Function:** `sdr(references, estimates)` ([utils/metrics.py:8-34]())

Standard SDR metric measuring the ratio of signal energy to distortion energy in decibels.

**Mathematical Formulation:**
```
num = Σ(reference²)
den = Σ((reference - estimate)²)
SDR = 10 × log₁₀(num / den)
```

**Input Shape:** (num_sources, num_channels, num_samples)  
**Output:** Array of SDR values (dB) for each source  
**Interpretation:** Higher is better. Typical good values: 7-10 dB

**Sources:** [utils/metrics.py:8-34]()

### 2. K-SDR (Normalized SDR)

**Function:** `k_sdr(sdr, K=10.0)` ([utils/metrics.py:37-40]())

Bounded normalization of SDR using logarithmic scaling to [0, 100] range.

**Mathematical Formulation:**
```
sdr_clipped = clip(sdr, -K+ε, K)
k_sdr = 100 × log(1 + sdr + K) / log(1 + 2K)
```

**Parameters:**
- `sdr` (float): Raw SDR value in dB
- `K` (float): Clipping bound, default 10.0

**Output:** Normalized score in [0, 100]  
**Use Case:** Provides bounded scores suitable for progress tracking and model comparison across different separation tasks.

**Sources:** [utils/metrics.py:37-40]()

### 3. SI-SDR (Scale-Invariant SDR)

**Function:** `si_sdr(reference, estimate)` ([utils/metrics.py:43-72]())

Scale-invariant variant that normalizes for relative scaling between estimate and reference before computing SDR.

**Mathematical Formulation:**
```
scale = Σ(estimate × reference) / Σ(reference²)
reference_scaled = reference × scale
SI-SDR = 10 × log₁₀(Σ(reference_scaled²) / Σ((reference_scaled - estimate)²))
```

**Input Shape:** (num_sources, num_channels, num_samples)  
**Output:** Single SI-SDR value (dB)  
**Advantage:** Invariant to scaling, making it more robust for comparing models with different output calibrations.

**Sources:** [utils/metrics.py:43-72]()

---

## Frequency-Domain Metrics

### 4. L1 Frequency Metric

**Function:** `L1Freq_metric(reference, estimate, fft_size=2048, hop_size=1024, device='cpu')` ([utils/metrics.py:75-125]())

Computes L1 distance between magnitude spectrograms and scales to [0, 100] range.

**Processing:**
1. Compute STFT for reference and estimate
2. Extract magnitude spectrograms
3. Calculate L1 loss: `loss = 10 × F.l1_loss(estimate_mag, reference_mag)`
4. Scale: `metric = 100 / (1 + loss)`

**Parameters:**
- `fft_size` (int): FFT size, default 2048
- `hop_size` (int): Hop size, default 1024

**Output:** Score in [0, 100], higher is better  
**Use Case:** Simple spectral similarity measure. Fast to compute, useful for quick quality checks.

**Sources:** [utils/metrics.py:75-125]()

### 5. Log-WMSE Metric

**Function:** `LogWMSE_metric(reference, estimate, mixture, device='cpu')` ([utils/metrics.py:128-174]())

Perceptual quality metric using weighted MSE in log-magnitude spectral space with frequency-dependent weighting.

**Implementation:** Uses `torch_log_wmse.LogWMSE` library with:
```python
LogWMSE(
    audio_length = reference.shape[-1] / 44100,
    sample_rate = 44100,
    return_as_loss = False,  # Return as metric (higher is better)
    bypass_filter = False
)
```

**Output:** Float value, higher is better  
**Use Case:** Correlates well with perceptual quality. Emphasizes frequency regions important for human hearing.

**Sources:** [utils/metrics.py:128-174]()

### 6. AuraSTFT Metric

**Function:** `AuraSTFT_metric(reference, estimate, device='cpu')` ([utils/metrics.py:177-221]())

STFT-based quality metric from the `auraloss` library using log-magnitude and spectral centroid loss.

**Implementation:** Uses `auraloss.freq.STFTLoss` with:
```python
STFTLoss(
    w_log_mag = 1.0,  # Weight for log magnitude
    w_lin_mag = 0.0,  # Weight for linear magnitude
    w_sc = 1.0,       # Weight for spectral centroid
    device = device
)
```

**Scaling:** `metric = 100 / (1 + 10 × stft_loss)`

**Output:** Score in [0, 100], higher is better  
**Use Case:** Captures both spectral magnitude and centroid information for comprehensive quality assessment.

**Sources:** [utils/metrics.py:177-221]()

### 7. AuraMRSTFT Metric

**Function:** `AuraMRSTFT_metric(reference, estimate, device='cpu')` ([utils/metrics.py:224-272]())

Multi-resolution STFT quality metric with mel-scale frequency representation and perceptual weighting.

**Implementation:** Uses `auraloss.freq.MultiResolutionSTFTLoss` with:
```python
MultiResolutionSTFTLoss(
    fft_sizes = [1024, 2048, 4096],
    hop_sizes = [256, 512, 1024],
    win_lengths = [1024, 2048, 4096],
    scale = "mel",
    n_bins = 128,
    sample_rate = 44100,
    perceptual_weighting = True,
    device = device
)
```

**Scaling:** `metric = 100 / (1 + 10 × mrstft_loss)`

**Output:** Score in [0, 100], higher is better  
**Use Case:** Most comprehensive spectral metric. Evaluates quality across multiple time-frequency resolutions with perceptual weighting.

**Sources:** [utils/metrics.py:224-272]()

---

## Separation Quality Metrics

### 8. Bleedless and Fullness

**Function:** `bleed_full(reference, estimate, sr=44100, n_fft=4096, hop_length=1024, n_mels=512, device='cpu')` ([utils/metrics.py:275-356]())

Computes two complementary metrics analyzing mel-spectrogram differences:

**Bleedless:** Measures how much the estimate avoids "bleeding" artifacts (unintended content from other sources).

**Fullness:** Measures how well the estimate retains the complete source content without missing components.

**Processing:**
1. Compute mel-spectrograms for reference and estimate
2. Convert to dB scale (amplitude to dB)
3. Calculate difference: `diff = estimate_db - reference_db`
4. Separate positive (bleeding) and negative (missing content) regions
5. Compute metrics:
   - `bleedless = 100 / (mean(positive_diff) + 1)`
   - `fullness = 100 / (-mean(negative_diff) + 1)`

**Output:** Tuple of (bleedless, fullness), each in [0, 100], higher is better

**Parameters:**
- `n_fft` (int): FFT size for mel-spectrogram, default 4096
- `n_mels` (int): Number of mel bins, default 512

**Use Case:** Diagnoses separation quality issues. Low bleedless indicates contamination from other sources. Low fullness indicates missing content or excessive attenuation.

**Sources:** [utils/metrics.py:275-356]()

---

## Metrics Computation Flow

```mermaid
graph TB
    subgraph "Validation Input"
        Track["Audio Track"]
        Model["Trained Model"]
    end
    
    subgraph "Separation"
        Demix["demix(config, model, mixture, device)<br/>[utils/model_utils.py]"]
        Mixture["mixture audio"]
        Estimates["separated stems"]
    end
    
    subgraph "Reference Loading"
        LoadRef["Load ground truth stems<br/>from validation dataset"]
        RefStems["reference stems"]
    end
    
    subgraph "Metric Computation"
        GetMetrics["get_metrics(metrics, ref, est, mix)"]
        
        TimeMetrics["Time-Domain Metrics"]
        FreqMetrics["Frequency-Domain Metrics"]
        QualityMetrics["Quality Metrics"]
        
        SDRCalc["sdr()"]
        KSDRCalc["k_sdr()"]
        SISDRCalc["si_sdr()"]
        
        L1FreqCalc["L1Freq_metric()"]
        LogWMSECalc["LogWMSE_metric()"]
        AuraSTFTCalc["AuraSTFT_metric()"]
        AuraMRSTFTCalc["AuraMRSTFT_metric()"]
        
        BleedFullCalc["bleed_full()"]
        
        GetMetrics --> TimeMetrics
        GetMetrics --> FreqMetrics
        GetMetrics --> QualityMetrics
        
        TimeMetrics --> SDRCalc
        TimeMetrics --> KSDRCalc
        TimeMetrics --> SISDRCalc
        
        FreqMetrics --> L1FreqCalc
        FreqMetrics --> LogWMSECalc
        FreqMetrics --> AuraSTFTCalc
        FreqMetrics --> AuraMRSTFTCalc
        
        QualityMetrics --> BleedFullCalc
    end
    
    subgraph "Results"
        MetricsDict["Metrics Dictionary<br/>{'sdr': 8.5, 'si_sdr': 9.2,<br/>'l1_freq': 87.3, ...}"]
        PerInstrument["Per-instrument metrics"]
        Average["Average across instruments"]
    end
    
    Track --> Mixture
    Mixture --> Demix
    Model --> Demix
    Demix --> Estimates
    
    Track --> LoadRef
    LoadRef --> RefStems
    
    RefStems --> GetMetrics
    Estimates --> GetMetrics
    Mixture --> GetMetrics
    
    SDRCalc --> MetricsDict
    KSDRCalc --> MetricsDict
    SISDRCalc --> MetricsDict
    L1FreqCalc --> MetricsDict
    LogWMSECalc --> MetricsDict
    AuraSTFTCalc --> MetricsDict
    AuraMRSTFTCalc --> MetricsDict
    BleedFullCalc --> MetricsDict
    
    MetricsDict --> PerInstrument
    PerInstrument --> Average
```

**Sources:** [utils/metrics.py:359-429](), [valid.py]()

---

## Metric Selection Guidelines

### Recommended Metric Combinations

| Use Case | Primary Metrics | Secondary Metrics |
|----------|----------------|-------------------|
| **General Evaluation** | SDR, SI-SDR | L1Freq, AuraSTFT |
| **Vocal Separation** | SDR, SI-SDR | Bleedless, Fullness |
| **Perceptual Quality** | AuraMRSTFT, LogWMSE | SI-SDR |
| **Model Comparison** | K-SDR, SI-SDR | AuraMRSTFT |
| **Fast Evaluation** | SDR, L1Freq | - |
| **Comprehensive Assessment** | All metrics | - |

### Metric Characteristics

| Metric | Speed | Perceptual Correlation | Use in Training | Notes |
|--------|-------|----------------------|-----------------|-------|
| SDR | Fast | Good | No | Standard baseline metric |
| K-SDR | Fast | Good | No | Normalized version of SDR |
| SI-SDR | Fast | Good | No | Scale-invariant, robust |
| L1Freq | Fast | Moderate | No | Simple spectral measure |
| LogWMSE | Medium | Excellent | Yes (as loss) | Perceptual weighting |
| AuraSTFT | Medium | Good | Yes (as loss) | Single-resolution STFT |
| AuraMRSTFT | Slow | Excellent | Yes (as loss) | Multi-resolution STFT |
| Bleedless | Slow | Good | No | Diagnoses contamination |
| Fullness | Slow | Good | No | Diagnoses missing content |

**Sources:** [utils/metrics.py:1-430]()

---

## Configuration Examples

### Example 1: Multi-Loss Training Configuration

```yaml
# In config YAML
training:
  q: 0.95                    # Quantile threshold for masked losses
  coarse_loss_clip: true     # Average before masking
  bypass_filter: false       # Enable frequency filtering in log_wmse

loss_multistft:
  fft_sizes: [1024, 2048, 4096]
  hop_sizes: [256, 512, 1024]
  win_lengths: [1024, 2048, 4096]
  w_log_mag: 1.0
  w_lin_mag: 0.0
  w_sc: 1.0
```

```bash
# Command line arguments
python train.py \
  --config_path configs/config_vocals_bs_roformer.yaml \
  --loss masked_loss multistft_loss l1_loss \
  --masked_loss_coef 1.0 \
  --multistft_loss_coef 0.5 \
  --l1_loss_coef 0.3
```

**Sources:** [utils/losses.py:191-295]()

### Example 2: Validation Metrics Configuration

```python
# In validation script
metrics_to_compute = [
    'sdr',
    'si_sdr', 
    'l1_freq',
    'aura_mrstft',
    'bleedless',
    'fullness'
]

# Compute metrics for each instrument
for instrument in instruments:
    metrics_dict = get_metrics(
        metrics=metrics_to_compute,
        reference=reference_audio,
        estimate=predicted_audio,
        mix=mixture_audio,
        device='cuda'
    )
    print(f"{instrument} - SDR: {metrics_dict['sdr']:.2f} dB")
```

**Sources:** [utils/metrics.py:359-429](), [valid.py]()

---

## Implementation Notes

### Loss Function Considerations

1. **Gradient Stability:** Masked losses provide more stable gradients by filtering outliers
2. **Multi-Scale Training:** Combining time-domain (L1/MSE) and frequency-domain (MultiSTFT) losses improves both temporal and spectral fidelity
3. **Coefficient Tuning:** Start with equal weights and adjust based on validation metrics
4. **Memory Usage:** Spectral losses require additional memory for STFT computation

### Metric Computation Considerations

1. **Audio Length Alignment:** `get_metrics` automatically aligns audio lengths to the minimum before computation ([utils/metrics.py:396-400]())
2. **Device Selection:** GPU acceleration significantly speeds up frequency-domain metrics
3. **Batch Processing:** For validation on large datasets, metrics are computed per-track and averaged
4. **Numerical Stability:** Small epsilon values (1e-8) are added to prevent division by zero

**Sources:** [utils/losses.py:1-296](), [utils/metrics.py:1-430]()

---

## Related Pages

- [Core Training System](#4) - Integration of loss functions in training loop
- [Validation System](#5) - Metric computation during validation
- [Configuration System](#11) - YAML configuration of losses and metrics
- [Model Architectures](#8) - Models with internal loss computation

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)

</details>



This page documents the model management utilities in the Music Source Separation Training system. These functions handle model instantiation, checkpoint loading/saving, device placement, weight compatibility, and the core inference function `demix()`. The model management layer provides the bridge between configuration files and runnable PyTorch models, ensuring weights can be loaded from various sources and deployed across different hardware configurations.

## Overview

Model management encompasses several key responsibilities:

1. **Model Instantiation**: Creating model instances from configuration files using the factory pattern
2. **Device Management**: Placing models on appropriate computation devices (CPU/GPU) with DataParallel support
3. **Checkpoint Operations**: Loading and saving model weights with tolerance for shape mismatches
4. **Inference Execution**: The `demix()` function that performs chunk-based audio separation
5. **LoRA Integration**: Loading and managing Low-Rank Adaptation weights for fine-tuning

```mermaid
flowchart TB
    Config["YAML Config File"] --> LoadConfig["load_config()"]
    LoadConfig --> GetModel["get_model_from_config()"]
    GetModel --> Model["PyTorch Model"]
    
    Checkpoint["Checkpoint File"] --> LoadStart["load_start_checkpoint()"]
    LoadStart --> LoadCompat["load_not_compatible_weights()"]
    LoadCompat --> Model
    
    Model --> InitDevice["initialize_model_and_device()"]
    InitDevice --> DeviceModel["Model on Device"]
    
    DeviceModel --> Demix["demix()"]
    Audio["Input Audio"] --> Demix
    Demix --> Separated["Separated Sources"]
    
    DeviceModel --> SaveWeights["save_weights()"]
    SaveWeights --> OutputCheckpoint["Output Checkpoint"]
```

Sources: [utils/model_utils.py:18-852](), [utils/settings.py:242-375]()

## Model Instantiation

Model instantiation uses a factory pattern to create model instances from YAML configuration files. The system supports 16+ model architectures through a unified interface.

### Factory Pattern Flow

```mermaid
flowchart LR
    ConfigFile["config.yaml"] --> LoadConfig["load_config()"]
    LoadConfig --> ConfigObj["ConfigDict or OmegaConf"]
    
    ConfigObj --> GetModel["get_model_from_config()"]
    ModelType["model_type parameter"] --> GetModel
    
    GetModel --> Import["Dynamic Import"]
    Import --> Instantiate["Model Instantiation"]
    Instantiate --> ModelInstance["nn.Module"]
    
    GetModel --> ReturnTuple["Return (model, config)"]
```

### load_config Function

The `load_config()` function loads configuration files and returns either an `OmegaConf` object (for HTDemucs) or a `ConfigDict` (for other models).

**Signature:**
```python
def load_config(model_type: str, config_path: str) -> Union[ConfigDict, OmegaConf]
```

**Behavior:**
- For `model_type == 'htdemucs'`: Uses `OmegaConf.load()`
- For other models: Parses YAML and wraps in `ConfigDict`
- Raises `FileNotFoundError` if config file doesn't exist
- Raises `ValueError` if config parsing fails

Sources: [utils/settings.py:242-271]()

### get_model_from_config Function

The `get_model_from_config()` function is the central factory that instantiates models based on configuration. It dynamically imports the appropriate model class and constructs it using parameters from the config.

**Signature:**
```python
def get_model_from_config(model_type: str, config_path: str) -> Tuple[nn.Module, Union[ConfigDict, OmegaConf]]
```

**Supported Model Types:**

| Model Type | Class | Module |
|------------|-------|--------|
| `mdx23c` | `TFC_TDF_net` | `models.mdx23c_tfc_tdf_v3` |
| `htdemucs` | `get_model` | `models.demucs4ht` |
| `segm_models` | `Segm_Models_Net` | `models.segm_models` |
| `torchseg` | `Torchseg_Net` | `models.torchseg_models` |
| `mel_band_roformer` | `MelBandRoformer` | `models.bs_roformer` |
| `mel_band_conformer` | `MelBandConformer` | `models.bs_roformer` |
| `bs_roformer` | `BSRoformer` | `models.bs_roformer` |
| `bs_conformer` | `BSConformer` | `models.bs_roformer` |
| `bs_mamba2` | `BSMamba2Model` | `models.bs_mamba2_code.bs_mamba2` |
| `swin_upernet` | `Swin_UperNet_Model` | `models.upernet_swin_transformers` |
| `bandit` | `MultiMaskMultiSourceBandSplitRNNSimple` | `models.bandit.core.model` |
| `bandit_v2` | `Bandit` | `models.bandit_v2.bandit` |
| `scnet` | `SCNet` | `models.scnet` |
| `scnet_unofficial` | `SCNet` | `models.scnet_unofficial` |
| `scnet_tran` | `SCNet_Tran` | `models.scnet.scnet_tran` |
| `apollo` | `BaseModel.apollo` | `models.look2hear.models` |

Sources: [utils/settings.py:274-375]()

## Device Management

Device management handles placement of models on appropriate hardware (CPU, single GPU, or multi-GPU with DataParallel).

### initialize_model_and_device Function

```mermaid
flowchart TD
    Model["nn.Module"] --> CheckCUDA{"CUDA Available?"}
    DeviceIDs["device_ids List"] --> CheckCUDA
    
    CheckCUDA -->|"No"| CPU["device = 'cpu'<br/>model.to(device)"]
    CheckCUDA -->|"Yes"| CheckMulti{"len(device_ids) > 1?"}
    
    CheckMulti -->|"No"| SingleGPU["device = cuda:device_ids[0]<br/>model.to(device)"]
    CheckMulti -->|"Yes"| MultiGPU["device = cuda:device_ids[0]<br/>DataParallel wrap<br/>model.to(device)"]
    
    CPU --> Return["Return (device, model)"]
    SingleGPU --> Return
    MultiGPU --> Return
```

**Signature:**
```python
def initialize_model_and_device(
    model: torch.nn.Module, 
    device_ids: List[int]
) -> Tuple[Union[torch.device, str], torch.nn.Module]
```

**Behavior:**
- If CUDA unavailable: Places model on CPU, prints warning
- If single GPU: Places model on specified device
- If multiple GPUs: Wraps model with `nn.DataParallel` for data-parallel execution
- Returns tuple of (device, model)

Sources: [utils/model_utils.py:171-203]()

## Checkpoint Loading

Checkpoint loading supports both strict and tolerant modes, handling weight compatibility issues when loading from different model versions or architectures.

### load_start_checkpoint Function

The primary entry point for loading checkpoints, with different behavior for training vs inference modes.

```mermaid
flowchart TD
    Args["args.start_check_point"] --> CheckType{"type_ parameter"}
    OldModel["old_model dict"] --> CheckType
    
    CheckType -->|"'train'"| CheckCompat{"args.load_only_<br/>compatible_weights?"}
    CheckCompat -->|"False"| Tolerant["load_not_compatible_weights()<br/>Best-effort matching"]
    CheckCompat -->|"True"| Strict1["torch.load()<br/>model.load_state_dict()"]
    
    CheckType -->|"'valid' or 'inference'"| LoadFile["torch.load(checkpoint)"]
    LoadFile --> CheckKeys{"Checkpoint<br/>structure?"}
    
    CheckKeys -->|"'state' key"| ExtractState["old_model = old_model['state']"]
    CheckKeys -->|"'state_dict' key"| ExtractSD["old_model = old_model['state_dict']"]
    CheckKeys -->|"'model_state_dict' key"| ExtractMSD["old_model = old_model['model_state_dict']"]
    CheckKeys -->|"Direct weights"| UseDirectly["Use old_model as-is"]
    
    ExtractState --> LoadStrict["model.load_state_dict(old_model)"]
    ExtractSD --> LoadStrict
    ExtractMSD --> LoadStrict
    UseDirectly --> LoadStrict
    
    Tolerant --> CheckLoRA{"LoRA checkpoint<br/>provided?"}
    Strict1 --> CheckLoRA
    LoadStrict --> CheckLoRA
    
    CheckLoRA -->|"Yes"| LoadLoRA["load_lora_weights()"]
    CheckLoRA -->|"No"| Done["Complete"]
    LoadLoRA --> Done
```

**Signature:**
```python
def load_start_checkpoint(
    args: argparse.Namespace,
    model: torch.nn.Module,
    old_model: dict,
    type_: str = 'train'
) -> None
```

**Parameters:**
- `args`: Contains `start_check_point`, `model_type`, `lora_checkpoint_loralib`, `load_only_compatible_weights`
- `model`: Target model to receive weights
- `old_model`: Pre-loaded checkpoint dictionary (for training mode)
- `type_`: Loading mode - `'train'` uses tolerant loading, others use strict loading

Sources: [utils/model_utils.py:551-608]()

### load_not_compatible_weights Function

Performs best-effort weight loading, handling shape mismatches through padding or cropping.

```mermaid
flowchart TD
    NewModel["model.state_dict()"] --> ExtractOld["Extract weights from<br/>checkpoint dict"]
    OldModel["old_model checkpoint"] --> ExtractOld
    
    ExtractOld --> Loop["For each parameter<br/>in new_model"]
    
    Loop --> CheckExist{"Parameter name<br/>in old_model?"}
    CheckExist -->|"No"| Skip["Skip (keep random init)"]
    CheckExist -->|"Yes"| CheckShape{"Shapes match?"}
    
    CheckShape -->|"Yes"| DirectCopy["new_model[el] = old_model[el]"]
    CheckShape -->|"No"| CheckNdim{"Same number<br/>of dimensions?"}
    
    CheckNdim -->|"No"| Skip
    CheckNdim -->|"Yes"| PadCrop["Create zero-padded buffer<br/>Copy old weights<br/>Extract new shape region"]
    
    DirectCopy --> Continue["Continue loop"]
    PadCrop --> Continue
    Skip --> Continue
    
    Continue --> MoreParams{"More<br/>parameters?"}
    MoreParams -->|"Yes"| Loop
    MoreParams -->|"No"| LoadState["model.load_state_dict(new_model)"]
```

**Signature:**
```python
def load_not_compatible_weights(
    model: torch.nn.Module, 
    old_model: dict, 
    verbose: bool = False
) -> None
```

**Weight Extraction Keys:**
The function checks for weights in the following order:
1. `old_model['state']` (HTDemucs checkpoints)
2. `old_model['state_dict']` (Apollo checkpoints)
3. `old_model['model_state_dict']` (Full training checkpoints)
4. Direct dictionary (standard state dicts)

**Shape Compatibility Logic:**
- Exact match: Direct copy
- Same ndim, different shape: Zero-pad to max dimensions, then crop to target shape
- Different ndim: Skip (incompatible)

Sources: [utils/model_utils.py:436-504]()

## Checkpoint Saving

Checkpoint saving preserves model state, optimizer/scheduler states, and training metadata for resumption or deployment.

### save_weights Function

Saves a complete training checkpoint including model weights, optimizer state, scheduler state, epoch number, and metrics.

```mermaid
flowchart TD
    Inputs["Model, Optimizer,<br/>Scheduler, Epoch,<br/>Metrics"] --> CheckLoRA{"LoRA Training?"}
    
    CheckLoRA -->|"peft"| SavePeft["model.save_pretrained()<br/>Separate LoRA adapter"]
    CheckLoRA -->|"loralib"| SaveLoraLib["lora.lora_state_dict()<br/>LoRA weights only"]
    CheckLoRA -->|"No"| CheckDDP{"DDP Mode?"}
    
    CheckDDP -->|"Yes"| SaveDDP["checkpoint['model_state_dict']<br/>= model.module.state_dict()"]
    CheckDDP -->|"No"| CheckDP{"DataParallel?"}
    
    CheckDP -->|"Yes"| SaveDP["checkpoint['model_state_dict']<br/>= model.module.state_dict()"]
    CheckDP -->|"No"| SaveStd["checkpoint['model_state_dict']<br/>= model.state_dict()"]
    
    SavePeft --> BuildDict["Build checkpoint dict"]
    SaveLoraLib --> BuildDict
    SaveDDP --> BuildDict
    SaveDP --> BuildDict
    SaveStd --> BuildDict
    
    BuildDict --> AddMeta["Add metadata:<br/>epoch, optimizer, scheduler,<br/>best_metric, all_metrics"]
    AddMeta --> CheckRank{"DDP Rank 0<br/>or Non-DDP?"}
    
    CheckRank -->|"Yes"| SaveFile["torch.save(checkpoint, path)"]
    CheckRank -->|"No"| Skip["Skip (only rank 0 saves)"]
```

**Signature:**
```python
def save_weights(
    store_path: str,
    model: nn.Module,
    device_ids: List[int],
    optimizer: torch.optim.Optimizer,
    epoch: int,
    all_time_all_metrics: dict,
    all_losses: dict,
    best_metric: float,
    args: argparse.Namespace,
    scheduler: Optional[torch.optim.lr_scheduler.ReduceLROnPlateau] = None
) -> None
```

**Checkpoint Structure:**
```python
{
    "epoch": int,
    "optimizer_name": str,
    "optimizer_state_dict": dict,
    "scheduler_state_dict": dict or None,
    "best_metric": float,
    "all_metrics": dict,
    "all_losses": dict,
    "model_state_dict": dict  # or saved separately for LoRA
}
```

Sources: [utils/model_utils.py:739-802]()

### save_last_weights Function

Convenience wrapper for saving the most recent checkpoint with a standardized filename.

**Signature:**
```python
def save_last_weights(
    args: argparse.Namespace,
    model: nn.Module,
    device_ids: List[int],
    optimizer: torch.optim.Optimizer,
    epoch: int,
    all_time_all_metrics: dict,
    all_losses: dict,
    best_metric: float,
    scheduler: Optional[torch.optim.lr_scheduler.ReduceLROnPlateau] = None,
) -> None
```

**Behavior:**
- Constructs filename: `{args.results_path}/last_{args.model_type}.ckpt`
- Delegates to `save_weights()` with this path
- Always represents the latest training state

Sources: [utils/model_utils.py:805-852]()

## The demix Function

The `demix()` function is the core inference routine that performs audio source separation using chunk-based processing with overlapping windows.

### Inference Pipeline Flow

```mermaid
flowchart TD
    Input["Input Audio Tensor<br/>(channels, time)"] --> CheckMode{"model_type?"}
    Config["config: ConfigDict"] --> CheckMode
    
    CheckMode -->|"'htdemucs'"| DemucsMode["mode = 'demucs'<br/>chunk_size from config.training"]
    CheckMode -->|"Other"| GenericMode["mode = 'generic'<br/>chunk_size from config.inference"]
    
    DemucsMode --> InitBuffers["Initialize result and counter tensors"]
    GenericMode --> AddPadding["Pad audio with border reflection"]
    AddPadding --> InitBuffers
    
    InitBuffers --> ChunkLoop["Chunk processing loop"]
    
    ChunkLoop --> ExtractChunk["Extract chunk_size samples<br/>with step = chunk_size // num_overlap"]
    ExtractChunk --> PadChunk["Pad chunk if needed"]
    PadChunk --> BatchCollect["Collect into batch"]
    
    BatchCollect --> CheckBatch{"Batch full or<br/>end of audio?"}
    CheckBatch -->|"No"| ChunkLoop
    CheckBatch -->|"Yes"| ModelForward["model(batch)<br/>with autocast(AMP)"]
    
    ModelForward --> ApplyWindow{"mode == 'generic'?"}
    ApplyWindow -->|"Yes"| WindowMul["Multiply by windowing_array<br/>for fade-in/fade-out"]
    ApplyWindow -->|"No"| Accumulate["Accumulate results"]
    WindowMul --> Accumulate
    
    Accumulate --> UpdateProgress["Update progress bar"]
    UpdateProgress --> MoreChunks{"More chunks?"}
    MoreChunks -->|"Yes"| ChunkLoop
    MoreChunks -->|"No"| Divide["result / counter<br/>Handle NaN values"]
    
    Divide --> RemovePadding{"mode == 'generic'<br/>and padded?"}
    RemovePadding -->|"Yes"| CropBorder["Remove border padding"]
    RemovePadding -->|"No"| BuildDict["Build instrument dict"]
    CropBorder --> BuildDict
    
    BuildDict --> Return["Return Dict[str, np.ndarray]"]
```

**Signature:**
```python
def demix(
    config: ConfigDict,
    model: torch.nn.Module,
    mix: torch.Tensor,
    device: torch.device,
    model_type: str,
    pbar: bool = False
) -> Union[Dict[str, np.ndarray], np.ndarray]
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `ConfigDict` | Configuration with `audio`, `training`, and `inference` sections |
| `model` | `nn.Module` | Trained separation model in eval mode |
| `mix` | `Tensor` | Input audio of shape `(channels, samples)` |
| `device` | `torch.device` | Computation device (CPU or CUDA) |
| `model_type` | `str` | Model type identifier (affects processing mode) |
| `pbar` | `bool` | Whether to display progress bar |

**Processing Modes:**

1. **Demucs Mode** (`model_type == 'htdemucs'`):
   - Uses `config.training.segment` for chunk size
   - Simpler accumulation without windowing
   - Returns single array if only one instrument

2. **Generic Mode** (all other models):
   - Uses `config.inference.chunk_size`
   - Applies reflection padding at audio boundaries
   - Uses windowing with fade-in/fade-out to reduce artifacts
   - Returns dictionary mapping instrument names to waveforms

**Windowing Strategy:**

```python
fade_size = chunk_size // 10
window = _getWindowingArray(chunk_size, fade_size)
# First chunk: no fade-in
if i - step == 0:
    window[:fade_size] = 1
# Last chunk: no fade-out
elif i >= mix.shape[1]:
    window[-fade_size:] = 1
```

**Batch Processing:**
- Collects chunks up to `config.inference.batch_size`
- Processes batches through model simultaneously
- Enables GPU utilization optimization

**Overlap-Add Reconstruction:**
- `num_overlap` controls chunk overlap (typically 2-4)
- Counter tensor tracks how many times each sample is predicted
- Final result: `result / counter` (weighted average)

Sources: [utils/model_utils.py:18-168](), [utils/model_utils.py:379-411]()

## LoRA Integration

The system supports Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning using both `loralib` and `peft` implementations.

### LoRA Loading Functions

```mermaid
flowchart TD
    Args["args.train_lora_*"] --> GetLora["get_lora()"]
    Model["Base Model"] --> GetLora
    
    GetLora --> CheckLibrary{"Which LoRA<br/>implementation?"}
    
    CheckLibrary -->|"loralib"| BindLora["bind_lora_to_model()"]
    BindLora --> ReplaceLinear["Replace nn.Linear with<br/>lora.Linear layers"]
    ReplaceLinear --> MarkTrainable["lora.mark_only_lora_as_trainable()"]
    MarkTrainable --> CheckLoraCP1{"lora_checkpoint<br/>provided?"}
    CheckLoraCP1 -->|"Yes"| LoadLoraLib["load_lora_weights()"]
    CheckLoraCP1 -->|"No"| Return["Return model"]
    LoadLoraLib --> Return
    
    CheckLibrary -->|"peft"| CheckPeftCP{"lora_checkpoint<br/>provided?"}
    CheckPeftCP -->|"Yes"| LoadPeft["PeftModel.from_pretrained()"]
    CheckPeftCP -->|"No"| CreatePeft["get_peft_model()"]
    
    LoadPeft --> MarkPeftTrain["Mark LoRA params trainable"]
    CreatePeft --> MarkPeftTrain
    MarkPeftTrain --> Return
```

**get_lora Function:**
```python
def get_lora(
    args: argparse.Namespace, 
    config: ConfigDict, 
    model: nn.Module
) -> nn.Module
```

Determines which LoRA implementation to use based on `args.train_lora_loralib` or `args.train_lora_peft`, applies it to the model, and loads checkpoints if provided.

Sources: [utils/model_utils.py:531-548]()

**bind_lora_to_model Function:**
```python
def bind_lora_to_model(
    config: Dict[str, Any], 
    model: nn.Module
) -> nn.Module
```

Replaces `nn.Linear` layers with `lora.Linear` layers using parameters from `config['lora']`. The function:
1. Iterates through all modules in the model
2. Identifies `nn.Linear` layers
3. Replaces them with `lora.Linear` equivalently
4. Preserves original weights
5. Prints count of replaced layers

**Configuration Example:**
```yaml
lora:
  r: 8  # Rank of LoRA decomposition
  lora_alpha: 16
  lora_dropout: 0.1
```

Sources: [utils/model_utils.py:610-667]()

**load_lora_weights Function:**
```python
def load_lora_weights(
    model: torch.nn.Module, 
    lora_path: str, 
    device: str = 'cpu'
) -> None
```

Loads LoRA adapter weights from a checkpoint file using `strict=False` to only update LoRA parameters.

Sources: [utils/model_utils.py:507-528]()

## Additional Utilities

### Model Information Logging

The `log_model_info()` function provides comprehensive model introspection for debugging and documentation.

**Signature:**
```python
def log_model_info(model: torch.nn.Module, results_path: str = None) -> None
```

**Information Collected:**
- Total parameter count and trainable parameter count
- Memory footprint (parameters + buffers in MB)
- Per-layer parameter counts for all leaf modules
- Model class name and module path
- Timestamp of logging

**Output Format:**
Saves to `{results_path}/model_info.json` with structure:
```json
{
  "timestamp": "2024-01-01T12:00:00",
  "model_class": "MelBandRoformer",
  "model_module": "models.bs_roformer",
  "parameters": {
    "total": 50000000,
    "trainable": 50000000,
    "total_millions": 50.0,
    "trainable_millions": 50.0
  },
  "memory": {
    "parameters_mb": 200.0,
    "buffers_mb": 10.0,
    "total_mb": 210.0
  },
  "layers": [...]
}
```

Sources: [utils/model_utils.py:670-737]()

### Test-Time Augmentation

The `apply_tta()` function improves separation quality by processing augmented versions of the input and averaging results.

**Signature:**
```python
def apply_tta(
    config: ConfigDict,
    model: torch.nn.Module,
    mix: torch.Tensor,
    waveforms_orig: Union[dict[str, np.ndarray], np.ndarray],
    device: torch.device,
    model_type: str
) -> Union[dict[str, np.ndarray], np.ndarray]
```

**Augmentations Applied:**
1. **Channel Reversal**: Process `mix[::-1]`, reverse output channels
2. **Polarity Inversion**: Process `-1.0 * mix`, negate output

**Combination:**
```python
final_output = (original + channel_reversed + polarity_inverted) / 3
```

This typically improves SDR by 0.1-0.3 dB at the cost of 3x inference time.

Sources: [utils/model_utils.py:332-376]()

### Batch Normalization

The `normalize_batch()` function applies mean-variance normalization consistently across paired tensors.

**Signature:**
```python
def normalize_batch(
    x: torch.Tensor, 
    y: torch.Tensor
) -> Tuple[torch.Tensor, torch.Tensor]
```

**Behavior:**
- Computes mean and std from `x`
- Applies `(tensor - mean) / std` to both `x` and `y`
- Returns normalized tensors
- Used when models require standardized inputs

Sources: [utils/model_utils.py:308-329]()

## Common Usage Patterns

### Preparing a Dataset for Training

1. Start with raw audio files
2. Use `moises_to_musdb.py` to convert to MUSDB18 format
3. Optionally use `trim.py` to create shorter versions for testing

### Testing a Trained Model

1. Train model using the main training pipeline
2. Use `valid_to_inference.py` to prepare validation mixtures for inference
3. Run inference on the prepared files
4. Alternatively, use `stream.py` for real-time testing with microphone input

### Demo Applications

The `stream.py` script can be used to create demo applications that showcase model capabilities:

- Live vocal isolation from music
- Real-time instrument separation for educational purposes
- Interactive audio manipulation tools

## Summary

The utility scripts extend the core functionality of the Music Source Separation Training system with tools for dataset preparation, format conversion, and real-time processing. They provide researchers and practitioners with additional capabilities for working with audio data and models, facilitating both the development and deployment phases of music source separation projects.

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils/model_utils.py](utils/model_utils.py)
- [valid.py](valid.py)

</details>



This document covers the checkpoint loading and saving infrastructure in the Music Source Separation Training system. Checkpoints store model weights, optimizer states, training metadata, and learning rate scheduler configurations to enable training resumption, model evaluation, and deployment.

For information about optimizer configuration and state management, see [Optimizer Configuration](#10.2). For information about LoRA fine-tuning and adapter weights, see [LoRA Fine-tuning](#13.1). For general model utilities including inference and device placement, see [Model Management](#10).

---

## Checkpoint Structure

Checkpoints in this system are PyTorch state dictionaries saved as `.ckpt` files. The checkpoint format differs slightly between standard training and LoRA training modes.

### Standard Checkpoint Format

A full training checkpoint contains the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `model_state_dict` | `dict` | Model weights (parameters and buffers) |
| `optimizer_state_dict` | `dict` | Optimizer internal state (momentum buffers, etc.) |
| `scheduler_state_dict` | `dict` or `None` | Learning rate scheduler state |
| `epoch` | `int` | Last completed epoch number |
| `best_metric` | `float` | Best validation metric achieved so far |
| `all_metrics` | `dict` | Historical metrics from all validation runs |
| `all_losses` | `dict` | Historical training losses per epoch |
| `optimizer_name` | `str` | Name of optimizer class used |

**Sources:** [utils/model_utils.py:776-784](), [train.py:314-390]()

### LoRA Checkpoint Format

When training with LoRA (Low-Rank Adaptation), checkpoints behave differently:

- **loralib mode** (`train_lora_loralib=True`): Only LoRA adapter weights are saved using `lora.lora_state_dict()`, which extracts only the trainable low-rank matrices
- **peft mode** (`train_lora_peft=True`): Adapter weights are saved to a separate directory using `model.save_pretrained()`

**Sources:** [utils/model_utils.py:787-791](), [utils/model_utils.py:531-548]()

---

## Loading Checkpoints

The system provides flexible checkpoint loading strategies to handle various scenarios including incompatible weights, different model architectures, and LoRA adapters.

### Primary Loading Function

```mermaid
graph TB
    Start["load_start_checkpoint()"]
    CheckType{"type_ parameter"}
    
    CheckType -->|"'train'"| TrainMode["Training Mode Loading"]
    CheckType -->|"other"| InferMode["Inference/Validation Mode"]
    
    TrainMode --> CheckCompat{"args.load_only_compatible_weights"}
    CheckCompat -->|False| Tolerant["load_not_compatible_weights()<br/>Tolerant loading with shape handling"]
    CheckCompat -->|True| Strict1["torch.load()<br/>Strict loading"]
    
    InferMode --> CheckModel{"Model Type"}
    CheckModel -->|"htdemucs/apollo"| Special["Extract from 'state' or 'state_dict' key"]
    CheckModel -->|"other"| Normal["Extract from checkpoint dict"]
    
    Special --> LoadDict["model.load_state_dict()"]
    Normal --> LoadDict
    Tolerant --> CheckLora
    Strict1 --> CheckLora
    LoadDict --> CheckLora
    
    CheckLora{"args.lora_checkpoint_loralib"}
    CheckLora -->|"set"| LoadLora["load_lora_weights()<br/>Apply LoRA adapters"]
    CheckLora -->|"not set"| End["Complete"]
    LoadLora --> End

    style Start fill:#f9f9f9
    style Tolerant fill:#e1f5e1
    style LoadLora fill:#fff4e1
```

**Diagram: Checkpoint Loading Decision Flow**

The `load_start_checkpoint()` function handles two distinct loading scenarios based on the `type_` parameter:

1. **Training Mode** (`type_='train'`): Uses tolerant loading by default to handle pre-trained weights from different architectures or configurations
2. **Inference/Validation Mode** (`type_='valid'` or other): Uses strict loading and handles special checkpoint formats from HTDemucs and Apollo models

**Sources:** [utils/model_utils.py:551-608](), [train.py:314-316](), [valid.py:844-846]()

### Tolerant Weight Loading

```mermaid
graph TB
    Start["load_not_compatible_weights()"]
    ExtractDict["Extract state dict from checkpoint<br/>'state', 'state_dict', or 'model_state_dict'"]
    Start --> ExtractDict
    
    ExtractDict --> Loop["Iterate over target model parameters"]
    Loop --> CheckExists{"Parameter exists<br/>in checkpoint?"}
    
    CheckExists -->|No| Skip["Print 'Match not found'<br/>Keep random initialization"]
    CheckExists -->|Yes| CheckShape{"Shapes match<br/>exactly?"}
    
    CheckShape -->|Yes| Copy["Direct copy<br/>new_model[el] = old_model[el]"]
    CheckShape -->|No| CheckDim{"Same number<br/>of dimensions?"}
    
    CheckDim -->|No| Skip2["Print 'Different dimension'<br/>Skip parameter"]
    CheckDim -->|Yes| PadCrop["Zero-pad or crop to fit<br/>Create max_shape array<br/>Copy overlapping region"]
    
    Copy --> Next["Next parameter"]
    Skip --> Next
    Skip2 --> Next
    PadCrop --> Next
    Next --> MoreParams{"More<br/>parameters?"}
    MoreParams -->|Yes| Loop
    MoreParams -->|No| LoadState["model.load_state_dict(new_model)"]

    style Start fill:#f9f9f9
    style PadCrop fill:#e1f5e1
    style Copy fill:#e1ffe1
```

**Diagram: Tolerant Loading Algorithm**

The `load_not_compatible_weights()` function implements a best-effort weight loading strategy:

1. **Exact Match**: If parameter name exists and shapes match → direct copy
2. **Shape Mismatch (same ndim)**: Create a zero-initialized tensor of maximum dimensions, copy the checkpoint weights into the overlapping region, then extract the target shape
3. **Missing or Incompatible**: Skip and keep the target model's initialization

This enables transfer learning from models with different configurations (e.g., different number of frequency bands, different stem counts, or modified layer dimensions).

**Sources:** [utils/model_utils.py:436-504]()

### Checkpoint Format Compatibility

The system handles multiple checkpoint formats from different sources:

```mermaid
graph LR
    Checkpoint["Checkpoint Dictionary"]
    
    Checkpoint --> Check1{"Has 'state' key?"}
    Check1 -->|Yes| HTDemucs["HTDemucs format<br/>weights = checkpoint['state']"]
    Check1 -->|No| Check2
    
    Check2{"Has 'state_dict' key?"}
    Check2 -->|Yes| Apollo["Apollo format<br/>weights = checkpoint['state_dict']"]
    Check2 -->|No| Check3
    
    Check3{"Has 'model_state_dict' key?"}
    Check3 -->|Yes| Training["Training checkpoint format<br/>weights = checkpoint['model_state_dict']"]
    Check3 -->|No| Direct["Direct state dict<br/>weights = checkpoint"]
    
    HTDemucs --> Use["Use extracted weights"]
    Apollo --> Use
    Training --> Use
    Direct --> Use

    style HTDemucs fill:#e1f5e1
    style Apollo fill:#fff4e1
    style Training fill:#e1ffe1
```

**Diagram: Checkpoint Format Detection and Extraction**

The system automatically detects and handles:
- **HTDemucs checkpoints**: Weights stored under `'state'` key
- **Apollo checkpoints**: Weights stored under `'state_dict'` key  
- **Training checkpoints**: Weights stored under `'model_state_dict'` key
- **Direct state dicts**: The dictionary itself is the state dict

**Sources:** [utils/model_utils.py:458-601]()

---

## LoRA Checkpoint Management

LoRA (Low-Rank Adaptation) training requires special checkpoint handling to manage adapter weights separately from base model weights.

### LoRA Loading

```mermaid
graph TB
    Start["get_lora()"]
    
    CheckLoraLib{"args.train_lora_loralib"}
    Start --> CheckLoraLib
    CheckLoraLib -->|True| BindLora["bind_lora_to_model()<br/>Replace nn.Linear with lora.Linear"]
    BindLora --> MarkTrain["lora.mark_only_lora_as_trainable()<br/>Freeze base model parameters"]
    
    CheckLoraLib -->|False| CheckPeft{"args.train_lora_peft"}
    MarkTrain --> CheckPeft
    
    CheckPeft -->|True| HasCheckpoint{"args.lora_checkpoint_peft"}
    HasCheckpoint -->|Yes| LoadPeft["PeftModel.from_pretrained()<br/>Load existing adapters"]
    LoadPeft --> UnfreezeLora["Set requires_grad=True<br/>for 'lora' parameters"]
    
    HasCheckpoint -->|No| CreatePeft["LoraConfig from config['lora']<br/>get_peft_model()"]
    
    CheckPeft -->|False| Return["Return model"]
    UnfreezeLora --> Return
    CreatePeft --> Return

    style BindLora fill:#e1f5e1
    style LoadPeft fill:#fff4e1
```

**Diagram: LoRA Initialization and Loading**

The system supports two LoRA implementations:

1. **loralib**: Replaces all `nn.Linear` layers with `lora.Linear` layers that add trainable low-rank matrices (`A` and `B`). Uses `lora.mark_only_lora_as_trainable()` to freeze base weights.

2. **peft** (Hugging Face): Uses the PEFT library's `LoraConfig` and `PeftModel` for adapter management. Supports loading pre-trained adapters via `PeftModel.from_pretrained()`.

**Sources:** [utils/model_utils.py:531-548](), [utils/model_utils.py:610-667](), [train.py:317]()

### LoRA Weight Extraction

When training with loralib, the `save_weights()` function uses `lora.lora_state_dict(model)` instead of `model.state_dict()`. This extracts only the trainable LoRA parameters (typically the `lora_A` and `lora_B` matrices), resulting in much smaller checkpoint files.

For peft-based training, adapters are saved separately using `model.save_pretrained(store_path + '_lora_')`, which creates a directory containing adapter configuration and weights.

**Sources:** [utils/model_utils.py:787-791]()

---

## Saving Checkpoints

The system provides multiple checkpoint saving strategies to support different training scenarios and recovery needs.

### Save Functions Overview

```mermaid
graph TB
    Training["Training Loop<br/>train.py"]
    
    Training --> BestMetric{"New best metric?"}
    BestMetric -->|Yes| SaveBest["save_weights()<br/>Best model checkpoint"]
    BestMetric -->|No| CheckEvery
    
    SaveBest --> CheckEvery{"save_weights_every_epoch?"}
    CheckEvery -->|Yes| SaveEvery["save_weights()<br/>Epoch checkpoint"]
    CheckEvery -->|No| SaveLast
    
    SaveEvery --> SaveLast["save_last_weights()<br/>Last checkpoint for resumption"]
    
    SaveBest --> Filename1["Filename: model_type_ep_epoch_metric_value.ckpt"]
    SaveEvery --> Filename2["Filename: model_type_ep_epoch_metrics.ckpt"]
    SaveLast --> Filename3["Filename: last_model_type.ckpt"]
    
    SaveBest --> DDP1{"DDP mode?"}
    SaveLast --> DDP2{"DDP mode?"}
    
    DDP1 -->|Yes| Rank1["Only rank 0 saves"]
    DDP1 -->|No| Save1["Save on main process"]
    DDP2 -->|Yes| Rank2["Only rank 0 saves"]
    DDP2 -->|No| Save2["Save on main process"]

    style SaveBest fill:#e1f5e1
    style SaveLast fill:#fff4e1
    style SaveEvery fill:#e1ffe1
```

**Diagram: Checkpoint Saving Strategy**

The system saves three types of checkpoints:

1. **Best Model Checkpoints**: Saved when validation metrics improve, named with the metric value
2. **Last Checkpoint**: Always saved after each epoch to enable training resumption
3. **Every-Epoch Checkpoints**: Optional periodic saves controlled by `save_weights_every_epoch`

**Sources:** [train.py:208-269](), [train.py:441](), [utils/model_utils.py:739-852]()

### Best Model Checkpoint Naming

The system supports two naming conventions for best model checkpoints:

```python
# Standard naming (default)
# Format: model_{model_type}_ep_{epoch}_{metric_name}_{metric_value:.4f}.ckpt
# Example: model_bs_roformer_ep_42_sdr_8.7543.ckpt

# Per-instrument naming (when each_metrics_in_name=True)
# Format: model_{model_type}_ep_{epoch}_{instr1}_{metric}_{mean}_{std}__{instr2}_{metric}_{mean}_{std}...ckpt
# Example: model_bs_roformer_ep_42_vocals_sdr_9.2341_std_0.4521__bass_sdr_7.8234_std_0.3912.ckpt
```

The per-instrument naming is useful for multi-stem separation to track individual stem performance.

**Sources:** [train.py:210-226]()

### DataParallel and DDP Handling

```mermaid
graph TB
    Save["save_weights()"]
    
    CheckDDP{"dist.is_initialized()"}
    Save --> CheckDDP
    
    CheckDDP -->|Yes| DDPMode["DDP Mode"]
    CheckDDP -->|No| DPMode["DataParallel Mode"]
    
    DDPMode --> Extract1["model.module.state_dict()<br/>Extract from DDP wrapper"]
    DPMode --> CheckLen{"len(device_ids) > 1"}
    
    CheckLen -->|Yes| Extract2["model.module.state_dict()<br/>Extract from DataParallel wrapper"]
    CheckLen -->|No| Extract3["model.state_dict()<br/>Direct access"]
    
    Extract1 --> RankCheck{"dist.get_rank() == 0"}
    Extract2 --> SaveAll["Save checkpoint<br/>torch.save()"]
    Extract3 --> SaveAll
    
    RankCheck -->|Yes| SaveAll
    RankCheck -->|No| Skip["Skip saving<br/>Only rank 0 saves in DDP"]

    style DDPMode fill:#e1f5e1
    style DPMode fill:#fff4e1
```

**Diagram: Model State Extraction for Saving**

When saving checkpoints, the system handles model wrappers:

- **DDP (Distributed Data Parallel)**: Always accesses `model.module.state_dict()` and only rank 0 performs the save
- **DataParallel**: Uses `model.module.state_dict()` when multiple GPUs are used, otherwise `model.state_dict()`
- **No Wrapper**: Direct access via `model.state_dict()`

This ensures that only the underlying model weights are saved, not the wrapper's communication buffers.

**Sources:** [utils/model_utils.py:792-802]()

---

## Training State Resumption

The system supports full training state recovery by loading all components from a checkpoint.

### Resumption Workflow

```mermaid
graph TB
    Start["Training Start"]
    CheckCP{"args.start_check_point<br/>provided?"}
    
    Start --> CheckCP
    CheckCP -->|No| InitRandom["Random initialization<br/>start_epoch = 0<br/>best_metric = -inf"]
    CheckCP -->|Yes| LoadCP["torch.load(checkpoint)"]
    
    LoadCP --> LoadModel["load_start_checkpoint()<br/>Load model weights"]
    LoadModel --> LoadOpt{"args.load_optimizer"}
    LoadOpt -->|Yes| RestoreOpt["optimizer.load_state_dict()"]
    LoadOpt -->|No| InitOpt["Fresh optimizer state"]
    
    RestoreOpt --> LoadSched{"args.load_scheduler"}
    InitOpt --> LoadSched
    LoadSched -->|Yes| RestoreSched["scheduler.load_state_dict()"]
    LoadSched -->|No| InitSched["Fresh scheduler state"]
    
    RestoreSched --> LoadEpoch{"args.load_epoch"}
    InitSched --> LoadEpoch
    LoadEpoch -->|Yes| RestoreEpoch["start_epoch = checkpoint['epoch'] + 1"]
    LoadEpoch -->|No| ResetEpoch["start_epoch = 0"]
    
    RestoreEpoch --> LoadMetric{"args.load_best_metric"}
    ResetEpoch --> LoadMetric
    LoadMetric -->|Yes| RestoreMetric["best_metric = checkpoint['best_metric']"]
    LoadMetric -->|No| ResetMetric["best_metric = -inf"]
    
    RestoreMetric --> LoadAllMetrics{"args.load_all_metrics"}
    ResetMetric --> LoadAllMetrics
    LoadAllMetrics -->|Yes| RestoreAllMetrics["all_time_all_metrics = checkpoint['all_metrics']"]
    LoadAllMetrics -->|No| InitMetrics["all_time_all_metrics = {}"]
    
    RestoreAllMetrics --> LoadLosses{"args.load_all_losses"}
    InitMetrics --> LoadLosses
    LoadLosses -->|Yes| RestoreLosses["all_losses = checkpoint['all_losses']"]
    LoadLosses -->|No| InitLosses["all_losses = {}"]
    
    InitRandom --> BeginTrain["Begin Training Loop"]
    RestoreLosses --> BeginTrain
    InitLosses --> BeginTrain

    style LoadModel fill:#e1f5e1
    style RestoreOpt fill:#fff4e1
    style RestoreSched fill:#e1ffe1
```

**Diagram: Training Resumption Flow**

The system provides fine-grained control over which checkpoint components to restore via command-line arguments:

- `load_optimizer`: Restore optimizer internal state (momentum buffers, adaptive learning rates)
- `load_scheduler`: Restore learning rate scheduler state (learning rate history, patience counters)
- `load_epoch`: Resume from the checkpoint's epoch number
- `load_best_metric`: Carry forward the best validation metric
- `load_all_metrics`: Restore historical validation metrics for all epochs
- `load_all_losses`: Restore historical training losses for all epochs

This flexibility allows scenarios like:
- Fine-tuning with a fresh optimizer (load model only)
- Resuming training exactly where it stopped (load everything)
- Restarting learning rate schedule from scratch (load model and optimizer but not scheduler)

**Sources:** [train.py:365-390]()

---

## Best Practices

### Checkpoint Loading

1. **Use tolerant loading for transfer learning**: When starting from a pre-trained model with different configuration (e.g., different number of bands or stems), set `load_only_compatible_weights=False` (default in training mode) to allow shape mismatches.

2. **Validate checkpoint compatibility**: Before long training runs, test checkpoint loading with `pre_valid=True` to ensure weights load correctly and produce reasonable validation metrics.

3. **Handle model-specific formats**: The system automatically handles HTDemucs and Apollo checkpoint formats, but verify the checkpoint source matches your model architecture.

### Checkpoint Saving

1. **Monitor disk usage**: Best model checkpoints accumulate over training. Consider setting `save_weights_every_epoch=False` for long training runs to save only best models and the last checkpoint.

2. **DDP training**: Only rank 0 saves checkpoints to avoid file corruption from concurrent writes. The system handles this automatically via `dist.get_rank() == 0` checks.

3. **LoRA training**: Adapter checkpoints are much smaller than full model checkpoints. Use `train_lora_peft=True` for organized adapter management with Hugging Face PEFT.

### Training Resumption

1. **Always save last checkpoint**: The `save_last_weights()` function is called every epoch to enable training recovery from crashes or interruptions.

2. **Selective state restoration**: For experiments comparing different optimizers or schedulers, load only model weights by setting `load_optimizer=False` and `load_scheduler=False`.

3. **Metric tracking**: Enable `load_all_metrics=True` when resuming training to maintain continuous metric history for analysis and plotting.

**Sources:** [train.py:365-390](), [train.py:441](), [utils/model_utils.py:739-852]()

---

# Page: Optimizer Configuration

# Optimizer Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)

</details>



This page documents the optimizer and learning rate scheduler configuration system within the Music Source Separation Training repository. It covers the 7+ supported optimizer types, their configuration parameters, parameter group management for specialized optimizers, and the learning rate scheduling strategies available for training.

For information about checkpoint saving/loading (including optimizer state persistence), see [Checkpoint Management](#10.1). For the broader model management system including device placement and inference, see [Model Management](#10).

---

## Overview

The optimizer configuration system provides a unified interface for instantiating various optimization algorithms through the `get_optimizer` function in [utils/model_utils.py:206-305](). The system supports both standard PyTorch optimizers and specialized third-party optimizers, with automatic parameter group splitting for advanced optimizers like Muon and AdaGO.

Learning rate scheduling is handled separately through `get_scheduler` [utils/settings.py:378-401](), which supports plateau-based and linear warmup strategies.

**Sources:** [utils/model_utils.py:206-305](), [utils/settings.py:378-401]()

---

## Supported Optimizers

The system supports seven optimizer types, selected via the `config.training.optimizer` parameter:

| Optimizer Name | Implementation | Key Features | Typical Use Case |
|----------------|---------------|--------------|------------------|
| `adam` | `torch.optim.Adam` | Standard Adam optimizer | General-purpose training |
| `adamw` | `torch.optim.AdamW` | Adam with decoupled weight decay | Improved generalization vs Adam |
| `radam` | `torch.optim.RAdam` | Rectified Adam with variance warmup | More stable early training |
| `rmsprop` | `torch.optim.RMSprop` | RMSProp adaptive learning rate | Alternative to Adam family |
| `prodigy` | `prodigyopt.Prodigy` | Adaptive learning rate without tuning | Recommended lr=1.0 for all networks |
| `adamw8bit` | `bitsandbytes.optim.AdamW8bit` | 8-bit quantized AdamW | Memory-efficient training |
| `muon` | Custom `Muon` class | Separate parameter groups for 2D+ and <2D tensors | Advanced optimization strategy |
| `adago` | Custom `AdaGO` class | Similar to Muon with different update rules | Experimental optimization |

**Sources:** [utils/model_utils.py:206-305]()

---

## Optimizer Selection Flow

The following diagram illustrates how optimizer instantiation works from configuration to optimizer object:

```mermaid
flowchart TB
    Start["get_optimizer(config, model)"] --> CheckConfig{"'optimizer' key<br/>in config?"}
    
    CheckConfig -->|"Yes"| ExtractParams["Extract optim_params<br/>from config['optimizer']<br/>[228-233]"]
    CheckConfig -->|"No"| EmptyParams["optim_params = {}"]
    
    ExtractParams --> GetName["name_optimizer =<br/>config.training.optimizer<br/>[235-236]"]
    EmptyParams --> GetName
    
    GetName --> SwitchOpt{"optimizer<br/>type"}
    
    SwitchOpt -->|"'adam'"| CreateAdam["Adam(model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[238-239]"]
    
    SwitchOpt -->|"'adamw'"| CreateAdamW["AdamW(model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[240-241]"]
    
    SwitchOpt -->|"'radam'"| CreateRAdam["RAdam(model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[242-243]"]
    
    SwitchOpt -->|"'rmsprop'"| CreateRMSProp["RMSprop(model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[244-245]"]
    
    SwitchOpt -->|"'prodigy'"| ImportProdigy["from prodigyopt import Prodigy<br/>[247]"]
    ImportProdigy --> CreateProdigy["Prodigy(model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[250]"]
    
    SwitchOpt -->|"'adamw8bit'"| ImportBNB["import bitsandbytes as bnb<br/>[252]"]
    ImportBNB --> CreateAdamW8bit["bnb.optim.AdamW8bit(<br/>model.parameters(),<br/>lr=config.training.lr,<br/>**optim_params)<br/>[253]"]
    
    SwitchOpt -->|"'muon'"| MuonFlow["Muon Parameter<br/>Group Splitting"]
    SwitchOpt -->|"'adago'"| AdaGOFlow["AdaGO Parameter<br/>Group Splitting"]
    
    CreateAdam --> ReturnOpt["Return optimizer"]
    CreateAdamW --> ReturnOpt
    CreateRAdam --> ReturnOpt
    CreateRMSProp --> ReturnOpt
    CreateProdigy --> ReturnOpt
    CreateAdamW8bit --> ReturnOpt
    MuonFlow --> ReturnOpt
    AdaGOFlow --> ReturnOpt
```

**Sources:** [utils/model_utils.py:206-305]()

---

## Parameter Group Management for Muon and AdaGO

The Muon and AdaGO optimizers use a specialized parameter grouping strategy that separates model parameters based on their dimensionality. This allows different optimization strategies for weight matrices versus biases and embeddings.

### Parameter Splitting Logic

```mermaid
flowchart TB
    Start["Muon/AdaGO<br/>Optimizer Setup"] --> SplitParams["Split model.parameters()<br/>by dimensionality<br/>[258-259, 284-285]"]
    
    SplitParams --> MuonParams["muon_params = [p for p in model.parameters()<br/>if p.ndim >= 2]"]
    SplitParams --> AdamParams["adam_params = [p for p in model.parameters()<br/>if p.ndim < 2]"]
    
    MuonParams --> ValidateConfig{"Config has<br/>'optimizer.muon_group'<br/>and 'optimizer.adam_group'?"}
    AdamParams --> ValidateConfig
    
    ValidateConfig -->|"No"| RaiseError["raise ValueError<br/>'Config must have muon_group<br/>and adam_group'<br/>[261-263, 287-288]"]
    
    ValidateConfig -->|"Yes"| ExtractConfigs["muon_group_config =<br/>dict(config.optimizer.muon_group)<br/>adam_group_config =<br/>dict(config.optimizer.adam_group)<br/>[265-266, 290-291]"]
    
    ExtractConfigs --> SetDefaults["Set default weight_decouple=True<br/>for both groups<br/>[268-269, 293-294]"]
    
    SetDefaults --> CreateGroups["param_groups = [<br/>  {params: muon_params,<br/>   use_muon: True,<br/>   **muon_group_config},<br/>  {params: adam_params,<br/>   use_muon: False,<br/>   **adam_group_config}<br/>]<br/>[275-278, 300-303]"]
    
    CreateGroups --> Instantiate["Muon(param_groups)<br/>or<br/>AdaGO(param_groups)<br/>[279, 304]"]
    
    Instantiate --> Return["Return optimizer"]
```

### Parameter Group Configuration Example

For Muon or AdaGO optimizers, the configuration must include separate settings for each parameter group:

```yaml
training:
  optimizer: muon  # or adago
  
optimizer:
  muon_group:
    lr: 0.02
    momentum: 0.95
    weight_decouple: true
  adam_group:
    lr: 0.001
    betas: [0.9, 0.999]
    weight_decouple: true
```

The `use_muon` flag in each parameter group determines which optimization algorithm is applied:
- **`use_muon=True`**: Uses Muon/AdaGO update rules (for 2D+ parameters like weight matrices)
- **`use_muon=False`**: Uses AdamW-like update rules (for 1D parameters like biases)

**Sources:** [utils/model_utils.py:254-305]()

---

## Configuration Parameters

### Standard Optimizer Configuration

For non-Muon/AdaGO optimizers, parameters are passed via the `config.optimizer` section:

```yaml
training:
  optimizer: adamw
  lr: 0.001
  
optimizer:
  betas: [0.9, 0.999]
  eps: 1.0e-8
  weight_decay: 0.01
```

These parameters are extracted at [utils/model_utils.py:230-233]() and unpacked as `**optim_params` when instantiating the optimizer.

### Prodigy Optimizer Specifics

The Prodigy optimizer is designed to be learning-rate free. The recommended configuration is:

```yaml
training:
  optimizer: prodigy
  lr: 1.0  # Recommended default for all networks
  
optimizer:
  weight_decay: 0  # Can be adjusted based on problem
```

**Sources:** [utils/model_utils.py:246-250]()

### 8-bit AdamW Configuration

The `adamw8bit` optimizer provides memory-efficient training through quantization:

```yaml
training:
  optimizer: adamw8bit
  lr: 0.001
  
optimizer:
  betas: [0.9, 0.999]
  weight_decay: 0.01
```

This requires the `bitsandbytes` library to be installed.

**Sources:** [utils/model_utils.py:251-253]()

---

## Learning Rate Schedulers

The system supports two learning rate scheduler types, configured via `config.training.scheduler`:

### ReduceLROnPlateau (Default)

The default scheduler that reduces learning rate when validation metrics plateau:

```mermaid
flowchart TB
    Start["get_scheduler(config, optimizer)"] --> GetName["scheduler_name =<br/>config.training.get('scheduler',<br/>'ReduceLROnPlateau')<br/>[379]"]
    
    GetName --> Switch{"scheduler_name"}
    
    Switch -->|"'linear_scheduler'"| ImportTransformers["from transformers import<br/>get_linear_schedule_with_warmup<br/>[381]"]
    
    ImportTransformers --> CalcSteps["num_training_steps =<br/>num_epochs * num_steps<br/>num_warmup_steps =<br/>config.training.num_warmup_steps<br/>[382-383]"]
    
    CalcSteps --> CreateLinear["scheduler =<br/>get_linear_schedule_with_warmup(<br/>  optimizer,<br/>  num_warmup_steps,<br/>  num_training_steps)<br/>[384-388]"]
    
    Switch -->|"'ReduceLROnPlateau'"| CreatePlateau["from torch.optim.lr_scheduler<br/>import ReduceLROnPlateau<br/>scheduler = ReduceLROnPlateau(<br/>  optimizer, 'max',<br/>  patience=config.training.patience,<br/>  factor=config.training.reduce_factor)<br/>[389-392]"]
    
    Switch -->|"Other"| RaiseError["raise ValueError<br/>'Unknown scheduler'<br/>[394-399]"]
    
    CreateLinear --> SetName["scheduler.name = scheduler_name<br/>[400]"]
    CreatePlateau --> SetName
    
    SetName --> Return["Return scheduler"]
```

**Configuration:**

```yaml
training:
  scheduler: ReduceLROnPlateau  # Default, can be omitted
  patience: 2                    # Epochs to wait before reducing LR
  reduce_factor: 0.95           # Multiply LR by this factor
```

The scheduler is called with the validation metric after each epoch. It operates in `'max'` mode, meaning it reduces LR when the metric stops improving (for metrics like SDR where higher is better).

**Sources:** [utils/settings.py:389-392]()

### Linear Schedule with Warmup

Provides linear learning rate warmup followed by linear decay:

```yaml
training:
  scheduler: linear_scheduler
  num_epochs: 1000
  num_steps: 1000        # Steps per epoch
  num_warmup_steps: 5000 # Initial warmup period
```

The learning rate follows this schedule:
1. **Warmup phase** (0 to `num_warmup_steps`): Linear increase from 0 to `lr`
2. **Decay phase** (`num_warmup_steps` to `num_training_steps`): Linear decrease from `lr` to 0

Total training steps = `num_epochs * num_steps`

**Sources:** [utils/settings.py:380-388]()

---

## Optimizer State Management

### Saving Optimizer State

When checkpoints are saved via `save_weights` or `save_last_weights`, the optimizer state is included in the checkpoint dictionary:

```python
checkpoint = {
    "epoch": epoch,
    "optimizer_name": optimizer.__class__.__name__,
    "optimizer_state_dict": optimizer.state_dict(),
    "scheduler_state_dict": scheduler.state_dict() if scheduler else None,
    "best_metric": best_metric,
    # ... other metadata
}
```

This occurs at [utils/model_utils.py:776-784]().

### Loading Optimizer State

Optimizer state can be restored from a checkpoint during training startup. This is controlled by the `--load_optimizer` flag in the argument parser [utils/settings.py:39-42]():

```bash
python train.py \
  --start_check_point results/last_model.ckpt \
  --load_optimizer \
  --load_scheduler
```

The loading logic checks for the presence of `optimizer_state_dict` in the checkpoint and restores it if the flag is set. This allows training to resume with the same optimization state, preserving momentum and adaptive learning rate information.

**Sources:** [utils/model_utils.py:776-784](), [utils/settings.py:39-42]()

---

## Integration with Training Loop

The optimizer and scheduler are integrated into the training loop as follows:

1. **Optimizer Creation**: Called once during training initialization via `get_optimizer(config, model)`
2. **Forward Pass**: Model processes batch to compute predictions
3. **Loss Calculation**: Loss is computed from predictions and targets
4. **Backward Pass**: `loss.backward()` computes gradients
5. **Gradient Clipping**: Optional gradient norm clipping
6. **Optimizer Step**: `optimizer.step()` updates model parameters
7. **Scheduler Step**: After validation, scheduler is updated based on metrics

For ReduceLROnPlateau:
```python
scheduler.step(validation_metric)
```

For linear_scheduler:
```python
scheduler.step()  # Called after each training batch
```

The scheduler type determines when `.step()` is called:
- **ReduceLROnPlateau**: Once per epoch after validation
- **linear_scheduler**: Once per training batch

**Sources:** [utils/settings.py:378-401](), [utils/model_utils.py:206-305]()

---

## Distributed Training Considerations

The optimizer configuration system is compatible with distributed training modes:

- **DDP (Distributed Data Parallel)**: Each process has its own optimizer instance with identical configuration. Gradient synchronization happens automatically before `optimizer.step()`.
- **Accelerate**: The Accelerate library handles optimizer wrapping and gradient synchronization transparently.

Optimizer state saving and loading in distributed contexts only occurs on rank 0 to avoid file conflicts [utils/model_utils.py:801-802]().

**Sources:** [utils/model_utils.py:228-229](), [utils/model_utils.py:801-802](), [train_ddp.py]()

---

## Command-Line Flags

The following command-line arguments control optimizer and scheduler state persistence:

| Flag | Purpose | Default |
|------|---------|---------|
| `--load_optimizer` | Restore optimizer state from checkpoint | False |
| `--load_scheduler` | Restore scheduler state from checkpoint | False |
| `--load_epoch` | Restore epoch counter from checkpoint | False |

These flags are defined in [utils/settings.py:39-43]() and allow fine-grained control over which checkpoint components are restored during training resumption.

**Sources:** [utils/settings.py:39-43]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)

</details>



The configuration system provides a unified framework for controlling all aspects of the Music Source Separation Training codebase through YAML files and command-line arguments. It handles model selection, training hyperparameters, data pipeline settings, augmentation policies, and inference options across single-GPU, distributed, and Accelerate-based training modes.

For detailed information about specific configuration sections and their parameters, see [Configuration File Structure](#11.1). For model-specific configuration details, see [Model-Specific Configurations](#11.2).

## Configuration Architecture

The configuration system operates on a multi-layer architecture that merges settings from multiple sources and distributes them to different system components.

```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        YAML["YAML Files<br/>configs/*.yaml"]
        CLI["Command-Line Arguments<br/>sys.argv"]
        Defaults["In-Code Defaults<br/>parser.add_argument defaults"]
    end
    
    subgraph Parsers["Argument Parsers"]
        ParseTrain["parse_args_train()<br/>utils/settings.py:18-120"]
        ParseValid["parse_args_valid()<br/>utils/settings.py:123-174"]
        ParseInfer["parse_args_inference()<br/>utils/settings.py:177-229"]
    end
    
    subgraph ConfigLoader["Configuration Loader"]
        LoadConfig["load_config()<br/>utils/settings.py:242-271"]
        OmegaConf["OmegaConf<br/>For HTDemucs"]
        ConfigDict["ConfigDict<br/>For other models"]
    end
    
    subgraph ModelFactory["Model Factory"]
        GetModel["get_model_from_config()<br/>utils/settings.py:274-375"]
        ModelInst["Model Instantiation<br/>16+ architectures"]
    end
    
    subgraph SystemComponents["System Components"]
        DataPipe["Data Pipeline<br/>MSSDataset + DataLoader"]
        Optimizer["Optimizer & Scheduler<br/>get_optimizer, get_scheduler"]
        Loss["Loss Functions<br/>choice_loss"]
        Metrics["Metrics<br/>get_metrics"]
        WandB["Experiment Tracking<br/>wandb_init"]
    end
    
    YAML --> ParseTrain
    YAML --> ParseValid
    YAML --> ParseInfer
    CLI --> ParseTrain
    CLI --> ParseValid
    CLI --> ParseInfer
    Defaults --> ParseTrain
    Defaults --> ParseValid
    Defaults --> ParseInfer
    
    ParseTrain --> LoadConfig
    ParseValid --> LoadConfig
    ParseInfer --> LoadConfig
    
    LoadConfig --> OmegaConf
    LoadConfig --> ConfigDict
    OmegaConf --> GetModel
    ConfigDict --> GetModel
    
    GetModel --> ModelInst
    
    ParseTrain --> DataPipe
    ParseTrain --> Optimizer
    ParseTrain --> Loss
    ParseTrain --> Metrics
    ParseTrain --> WandB
    ParseInfer --> DataPipe
    ParseValid --> Metrics
```

**Sources:** [utils/settings.py:18-229](), [utils/settings.py:242-375]()

## Configuration Flow and Priority

The system merges configuration from three sources with decreasing priority: command-line arguments override YAML config values, which override in-code defaults.

```mermaid
graph LR
    subgraph Priority["Configuration Priority (Highest to Lowest)"]
        CLI["1. CLI Arguments<br/>--model_type mel_band_roformer<br/>--batch_size 8"]
        YAML["2. YAML Config<br/>training.batch_size: 4<br/>model.dim: 384"]
        Default["3. Code Defaults<br/>parser default values"]
    end
    
    CLI --> Merge["Merge Process<br/>args_dict.update()"]
    YAML --> Merge
    Default --> Merge
    
    Merge --> Final["argparse.Namespace<br/>Final configuration"]
    
    Final --> TrainScript["train.py"]
    Final --> ValidScript["valid.py"]
    Final --> InferScript["inference.py"]
    Final --> DDPScript["train_ddp.py"]
    Final --> AccelScript["train_accelerate.py"]
```

**Sources:** [utils/settings.py:105-111](), [utils/settings.py:166-172](), [utils/settings.py:220-226]()

## Training Configuration Parser

The `parse_args_train()` function constructs the argument parser for all training-related configuration. It accepts either command-line arguments or a dictionary override.

### Key Training Arguments

| Argument Group | Key Parameters | Purpose |
|---|---|---|
| **Model Selection** | `--model_type`, `--config_path` | Specify architecture and config file |
| **Checkpoint Management** | `--start_check_point`, `--load_optimizer`, `--load_scheduler`, `--load_epoch` | Control checkpoint loading behavior |
| **Data Paths** | `--data_path`, `--valid_path`, `--dataset_type` | Dataset locations and organization type (1-7) |
| **Resources** | `--device_ids`, `--num_workers`, `--pin_memory` | GPU selection and data loading config |
| **Loss Configuration** | `--loss`, `--masked_loss_coef`, `--l1_loss_coef`, `--multistft_loss_coef` | Loss functions and their weights |
| **Metrics** | `--metrics`, `--metric_for_scheduler` | Evaluation metrics and scheduler metric |
| **Experiment Tracking** | `--wandb_key`, `--wandb_offline` | Weights & Biases integration |
| **LoRA Training** | `--train_lora_peft`, `--train_lora_loralib`, `--lora_checkpoint_peft` | LoRA fine-tuning options |

**Function Signature:**
```python
def parse_args_train(dict_args: Union[argparse.Namespace, Dict, None]) -> argparse.Namespace
```

**Special Behavior:**

1. **Automatic Loss Selection:** For Roformer and Conformer models, the parser automatically sets internal loss functions unless `--use_standard_loss` is specified [utils/settings.py:116-119]().

2. **Metric Validation:** Ensures `metric_for_scheduler` is included in the metrics list [utils/settings.py:113-114]().

3. **Dictionary Override:** When `dict_args` is provided, it creates an empty parser namespace and updates it with the dictionary, allowing programmatic configuration [utils/settings.py:105-111]().

**Sources:** [utils/settings.py:18-120](), [README.md:55]()

## Validation Configuration Parser

The `parse_args_valid()` function handles validation-specific configuration, focusing on model selection, data paths, output options, and metrics.

### Key Validation Arguments

| Parameter | Default | Description |
|---|---|---|
| `--model_type` | `'mdx23c'` | Model architecture identifier |
| `--config_path` | Required | Path to YAML config file |
| `--start_check_point` | `''` | Model checkpoint path |
| `--valid_path` | Required | Validation dataset path(s) |
| `--store_dir` | `''` | Directory to save separated audio |
| `--draw_spectro` | `0` | Seconds of spectrogram to generate (0 disables) |
| `--device_ids` | `[0]` | GPU device list |
| `--extension` | `'wav'` | Audio file extension for validation |
| `--use_tta` | `False` | Enable test-time augmentation |
| `--metrics` | `['sdr']` | List of evaluation metrics |

The validation parser supports the same LoRA checkpoint parameters as training for evaluating LoRA-tuned models.

**Sources:** [utils/settings.py:123-174]()

## Inference Configuration Parser

The `parse_args_inference()` function provides configuration for production inference tasks, including input/output handling and format options.

### Key Inference Arguments

| Parameter | Default | Description |
|---|---|---|
| `--input_folder` | Required | Directory containing mixtures to process |
| `--store_dir` | `''` | Output directory for separated stems |
| `--extract_instrumental` | `False` | Compute instrumental as mixture - vocals |
| `--flac_file` | `False` | Output FLAC instead of WAV |
| `--pcm_type` | `'FLOAT'` | PCM encoding: `PCM_16`, `PCM_24`, or `FLOAT` |
| `--filename_template` | `'{file_name}/{instr}'` | Output path template with placeholders |
| `--force_cpu` | `False` | Force CPU inference even with GPU available |
| `--disable_detailed_pbar` | `False` | Disable detailed progress bars |

**PCM Type Validation:** The parser validates PCM subtypes against available codecs using `soundfile` and falls back to defaults if necessary [utils/settings.py:232-239]().

**Template Variables:** The `filename_template` supports placeholders: `{file_name}`, `{instr}`, `{dir_name}`, `{model_type}`, `{start_time}` for flexible output organization.

**Sources:** [utils/settings.py:177-229](), [README.md:74]()

## Configuration Loading

The `load_config()` function reads YAML configuration files and returns either an `OmegaConf` object (for HTDemucs) or a `ConfigDict` (for all other models).

```mermaid
graph TB
    ConfigPath["config_path<br/>File path to YAML"]
    ModelType["model_type<br/>Architecture identifier"]
    
    ConfigPath --> LoadFunc["load_config()<br/>utils/settings.py:242-271"]
    ModelType --> LoadFunc
    
    LoadFunc --> TypeCheck{"model_type == 'htdemucs'?"}
    
    TypeCheck -->|Yes| OmegaLoad["OmegaConf.load()<br/>Returns OmegaConf"]
    TypeCheck -->|No| YAMLLoad["yaml.load()<br/>Returns ConfigDict"]
    
    OmegaLoad --> ConfigObj["config<br/>Configuration object"]
    YAMLLoad --> ConfigObj
    
    ConfigObj --> GetModel["get_model_from_config()<br/>Model instantiation"]
```

**Error Handling:** The function raises `FileNotFoundError` if the config path is invalid and `ValueError` for parsing errors [utils/settings.py:268-271]().

**Sources:** [utils/settings.py:242-271]()

## Model Factory Integration

The `get_model_from_config()` function bridges configuration to model instantiation, supporting 16+ architectures through a unified interface.

### Model Type Resolution

The function first loads the configuration, then checks if `config.training.model_type` overrides the provided `model_type` parameter [utils/settings.py:298-299](). This allows configurations to specify their own model type.

### Model Instantiation by Type

| Model Type | Module Path | Class/Function | Config Format |
|---|---|---|---|
| `mdx23c` | `models.mdx23c_tfc_tdf_v3` | `TFC_TDF_net` | ConfigDict |
| `htdemucs` | `models.demucs4ht` | `get_model` | OmegaConf |
| `mel_band_roformer` | `models.bs_roformer` | `MelBandRoformer` | `**dict(config.model)` |
| `bs_roformer` | `models.bs_roformer` | `BSRoformer` | `**dict(config.model)` |
| `bs_conformer` | `models.bs_roformer` | `BSConformer` | `**dict(config.model)` |
| `mel_band_conformer` | `models.bs_roformer` | `MelBandConformer` | `**dict(config.model)` |
| `bs_mamba2` | `models.bs_mamba2_code.bs_mamba2` | `BSMamba2Model` | `**dict(config.model)` |
| `scnet` | `models.scnet` | `SCNet` | `**dict(config.model)` |
| `bandit` | `models.bandit.core.model` | `MultiMaskMultiSourceBandSplitRNNSimple` | `**config.model` |
| `apollo` | `models.look2hear.models` | `BaseModel.apollo` | `**config.model` |

The function returns a tuple of `(model, config)` for subsequent use in training/inference pipelines [utils/settings.py:375]().

**Sources:** [utils/settings.py:274-375](), [README.md:10-26]()

## Configuration Sections

YAML configuration files are organized into five primary sections that control different system aspects:

```mermaid
graph TB
    YAMLFile["YAML Config File<br/>configs/*.yaml"]
    
    YAMLFile --> Audio["audio:<br/>chunk_size, sample_rate<br/>n_fft, hop_length<br/>num_channels, min_mean_abs"]
    YAMLFile --> Model["model:<br/>Architecture-specific params<br/>dim, depth, heads, etc."]
    YAMLFile --> Training["training:<br/>batch_size, lr, optimizer<br/>num_epochs, patience<br/>instruments, grad_clip"]
    YAMLFile --> Augment["augmentations:<br/>enable, loudness, mixup<br/>channel operations<br/>instrument-specific"]
    YAMLFile --> Inference["inference:<br/>batch_size, num_overlap<br/>dim_t, normalize"]
    
    Audio --> DataPipe["Data Pipeline<br/>MSSDataset"]
    Model --> ModelInst["Model Instance"]
    Training --> TrainLoop["Training Loop"]
    Training --> OptSched["Optimizer & Scheduler"]
    Augment --> AugPipe["Augmentation Pipeline"]
    Inference --> InferPipe["Inference Pipeline"]
```

**Sources:** [configs/config_vocals_scnet.yaml:1-80](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Audio Section

Controls STFT parameters, chunk sizing, and audio processing:

- `chunk_size`: Training chunk length in samples (e.g., 352800 = 8 seconds at 44.1kHz)
- `sample_rate`: Target sample rate for all audio (typically 44100)
- `n_fft`, `hop_length`, `win_length`: STFT window parameters
- `num_channels`: Stereo (2) or mono (1) processing
- `min_mean_abs`: Minimum loudness threshold for chunk filtering

### Model Section

Architecture-specific hyperparameters vary by model type. Common parameters include:

- `dim`: Model dimension/width
- `depth`: Number of transformer/processing layers
- `num_stems`: Number of output stems to separate
- `stereo`: Enable stereo processing
- Model-specific: `heads`, `attn_dropout`, `ff_dropout`, `flash_attn`, etc.

For detailed model-specific configurations, see [Model-Specific Configurations](#11.2).

### Training Section

Controls the training loop, optimization, and experiment management:

| Parameter | Type | Description |
|---|---|---|
| `batch_size` | int | Batch size per GPU |
| `gradient_accumulation_steps` | int | Steps to accumulate before optimizer update |
| `lr` | float | Learning rate (e.g., 1.0e-05) |
| `optimizer` | str | Optimizer type: `adam`, `adamw`, `radam`, `prodigy`, etc. |
| `num_epochs` | int | Maximum training epochs (typically 1000) |
| `patience` | int | Epochs without improvement before LR reduction |
| `reduce_factor` | float | LR reduction factor (e.g., 0.95) |
| `instruments` | list[str] | List of target instruments |
| `ema_momentum` | float | EMA weight averaging momentum (0.999) |
| `use_amp` | bool | Enable automatic mixed precision |
| `other_fix` | bool | Verify "other" stem is instrumental |

**Sources:** [configs/config_vocals_scnet.yaml:42-61](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:45-73]()

### Augmentations Section

Configures data augmentation policies with hierarchical structure:

```yaml
augmentations:
  enable: true
  loudness: true
  loudness_min: 0.5
  loudness_max: 1.5
  mixup: true
  mixup_probs: !!python/tuple [0.2, 0.02]
  mixup_loudness_min: 0.5
  mixup_loudness_max: 1.5
  all:
    channel_shuffle: 0.5
    random_inverse: 0.1
    random_polarity: 0.5
```

The `all` subsection applies to all instruments with specified probabilities. For instrument-specific augmentations, see [Data Augmentation](#7.2).

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:76-92]()

### Inference Section

Controls inference behavior for chunk-based processing:

- `batch_size`: Number of chunks to process simultaneously
- `dim_t`: Time dimension for chunk processing (typically 256)
- `num_overlap`: Number of overlapping chunks (2-4) for smoother reconstruction
- `normalize`: Enable/disable audio normalization before inference

**Sources:** [configs/config_vocals_scnet.yaml:75-79](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:94-97]()

## Environment Initialization

The configuration system includes environment setup functions that ensure reproducibility and proper runtime configuration.

### Single-GPU Environment

The `initialize_environment()` function sets up the environment for single-GPU training:

```mermaid
graph LR
    InitEnv["initialize_environment()<br/>utils/settings.py:475-497"]
    
    InitEnv --> Seed["manual_seed()<br/>Set random seeds<br/>Python, NumPy, PyTorch"]
    InitEnv --> CUDNN["CUDNN Config<br/>deterministic=False<br/>benchmark=True"]
    InitEnv --> MP["Multiprocessing<br/>set_start_method('spawn')"]
    InitEnv --> Dir["Create Directory<br/>os.makedirs(results_path)"]
```

**Sources:** [utils/settings.py:475-497]()

### Distributed Environment

The `initialize_environment_ddp()` function configures multi-GPU distributed training:

1. **Seed Randomization:** Adds time component to seed to ensure different processes have unique seeds [utils/settings.py:518]()
2. **DDP Setup:** Calls `setup_ddp()` to initialize process group [utils/settings.py:519]()
3. **Multiprocessing:** Forces spawn method with `force=True` to prevent context errors [utils/settings.py:523]()

The `setup_ddp()` function configures the distributed process group:

- Sets `MASTER_ADDR='localhost'` and `MASTER_PORT` from seed [utils/settings.py:612-613]()
- Attempts NCCL backend first (GPU-optimized), falls back to Gloo [utils/settings.py:616-620]()
- Sets CUDA device to match process rank [utils/settings.py:622]()

**Sources:** [utils/settings.py:500-529](), [utils/settings.py:595-623]()

## Scheduler Configuration

The `get_scheduler()` function instantiates learning rate schedulers based on configuration:

```mermaid
graph TB
    GetSched["get_scheduler()<br/>utils/settings.py:378-401"]
    
    GetSched --> Check{"config.training.scheduler<br/>value?"}
    
    Check -->|"'linear_scheduler'"| Linear["Linear with Warmup<br/>transformers.get_linear_schedule_with_warmup<br/>num_warmup_steps, num_training_steps"]
    Check -->|"'ReduceLROnPlateau'"| Plateau["ReduceLROnPlateau<br/>torch.optim.lr_scheduler<br/>patience, factor"]
    Check -->|Other| Error["ValueError<br/>Unknown scheduler"]
    
    Linear --> Return["Return scheduler<br/>with .name attribute"]
    Plateau --> Return
```

**Default Behavior:** If not specified in config, defaults to `ReduceLROnPlateau` [utils/settings.py:379]().

**Sources:** [utils/settings.py:378-401]()

## Weights & Biases Integration

The configuration system integrates experiment tracking through the `wandb_init()` function.

### Initialization Modes

| Mode | Trigger | Behavior |
|---|---|---|
| **Online** | Valid `wandb_key` provided | Authenticates and syncs to cloud |
| **Offline** | `--wandb_offline` flag | Logs locally without network |
| **Disabled** | Empty or missing `wandb_key` | No logging performed |

### Run Naming

The `gen_wandb_name()` function generates descriptive run names:

```python
"{model_type}_[{instrument1}-{instrument2}-...]_{YYYY-MM-DD}"
```

Example: `mel_band_roformer_[vocals-bass-drums-other]_2024-01-15`

**Logged Configuration:** The system logs the entire config dict, parsed args, device IDs, and effective batch size for full experiment reproducibility [utils/settings.py:576](), [utils/settings.py:585]().

**Sources:** [utils/settings.py:531-550](), [utils/settings.py:553-586]()

## Configuration Examples

### Training Configuration Example

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model.ckpt \
    --results_path results/ \
    --data_path datasets/dataset1 datasets/dataset2 \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0 \
    --loss l1_loss multistft_loss \
    --l1_loss_coef 1.0 \
    --multistft_loss_coef 0.001
```

This command:
- Loads model architecture from YAML config
- Initializes weights from checkpoint
- Trains on multiple datasets
- Validates on MUSDB18HQ test set
- Uses multi-loss composition

**Sources:** [README.md:43-53]()

### Distributed Training Configuration

```bash
python train_ddp.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --results_path results/ \
    --data_path datasets/train \
    --device_ids 0 1 2 3
```

The DDP script automatically detects GPU count via `torch.cuda.device_count()` and spawns one process per GPU [train_ddp.py:31]().

**Sources:** [train_ddp.py:14-40](), [README.md:90]()

### Inference Configuration Example

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/ \
    --use_tta \
    --flac_file \
    --pcm_type PCM_24
```

This produces high-quality FLAC output with test-time augmentation enabled.

**Sources:** [README.md:65-72]()

---

# Page: Configuration File Structure

# Configuration File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_htdemucs_6stems.yaml](configs/config_htdemucs_6stems.yaml)
- [configs/config_musdb18_htdemucs.yaml](configs/config_musdb18_htdemucs.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_htdemucs.yaml](configs/config_vocals_htdemucs.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [models/bs_roformer/bs_conformer.py](models/bs_roformer/bs_conformer.py)
- [models/bs_roformer/bs_roformer.py](models/bs_roformer/bs_roformer.py)
- [models/bs_roformer/mel_band_conformer.py](models/bs_roformer/mel_band_conformer.py)
- [models/bs_roformer/mel_band_roformer.py](models/bs_roformer/mel_band_roformer.py)

</details>



This document provides a detailed breakdown of the YAML configuration file structure used throughout the Music Source Separation Training system. Configuration files control all aspects of model architecture, training behavior, data processing, augmentations, and inference settings.

For information about how configurations are loaded and parsed, see [Configuration System](#11). For model-specific configuration parameters and examples, see [Model-Specific Configurations](#11.2).

## Configuration File Overview

All configuration files are stored in the `configs/` directory with the naming pattern `config_*.yaml`. These YAML files use a hierarchical structure with five primary sections that control different aspects of the training and inference pipeline.

The configuration system supports:
- **Multiple configuration sources**: YAML files, command-line arguments, and default values
- **Model-agnostic sections**: `audio`, `training`, `augmentations`, `inference`
- **Model-specific sections**: Named after the model type (e.g., `htdemucs`, `model` for Roformer variants)
- **Type-safe parsing**: Parameters are validated and converted to appropriate types during loading

**Configuration Structure Overview**

```mermaid
graph TB
    ConfigFile["YAML Configuration File<br/>configs/config_*.yaml"]
    
    ConfigFile --> AudioSec["audio:<br/>STFT parameters, chunk size<br/>sample rate, channels"]
    ConfigFile --> TrainSec["training:<br/>Batch size, optimizer, learning rate<br/>epochs, instruments, loss settings"]
    ConfigFile --> AugmentSec["augmentations:<br/>Enable/disable, loudness<br/>mixup, channel operations"]
    ConfigFile --> InferSec["inference:<br/>Batch size, overlap<br/>normalization, dim_t"]
    ConfigFile --> ModelSec["model:<br/>Architecture selection<br/>model_type parameter"]
    ConfigFile --> ModelSpecific["Model-Specific Section:<br/>htdemucs, model (Roformer)<br/>Architecture parameters"]
    
    AudioSec --> AudioUtils["audio_utils.py<br/>read_audio_transposed<br/>normalize_audio"]
    TrainSec --> TrainPy["train.py<br/>train_ddp.py<br/>train_accelerate.py"]
    AugmentSec --> DatasetPy["dataset.py<br/>MSSDataset<br/>__getitem__"]
    InferSec --> InferencePy["inference.py<br/>demix function"]
    ModelSec --> ModelUtils["model_utils.py<br/>get_model_from_config"]
    ModelSpecific --> ModelImpl["models/*/model_file.py<br/>Architecture __init__"]
    
    style ConfigFile fill:#f9f9f9,stroke:#333,stroke-width:3px
    style AudioSec fill:#e1f5ff,stroke:#333,stroke-width:2px
    style TrainSec fill:#ffe1e1,stroke:#333,stroke-width:2px
    style AugmentSec fill:#fff4e1,stroke:#333,stroke-width:2px
    style InferSec fill:#e1ffe1,stroke:#333,stroke-width:2px
    style ModelSec fill:#f0e1ff,stroke:#333,stroke-width:2px
    style ModelSpecific fill:#f0e1ff,stroke:#333,stroke-width:2px
```

Sources: [configs/config_vocals_htdemucs.yaml:1-124](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

## Top-Level Configuration Sections

Every configuration file contains up to six top-level sections. The presence and content of each section depends on the training scenario and model architecture being used.

| Section | Required | Purpose | Primary Consumers |
|---------|----------|---------|-------------------|
| `audio` | Yes | STFT parameters, audio processing settings | `audio_utils.py`, `dataset.py` |
| `training` | Yes | Training loop control, optimizer, learning rate | `train.py`, `train_ddp.py`, `train_accelerate.py` |
| `augmentations` | No | Data augmentation configuration | `dataset.py` (MSSDataset) |
| `inference` | Yes | Inference-time processing settings | `inference.py`, `valid.py` |
| `model` | Varies | Model type selection or architecture parameters | `model_utils.py` |
| Model-specific | Varies | Architecture-specific parameters | Model implementation files |

**Configuration Section Dependencies**

```mermaid
graph LR
    subgraph "Configuration Sections"
        Audio["audio"]
        Training["training"]
        Augment["augmentations"]
        Inference["inference"]
        ModelType["model<br/>(string or dict)"]
        ModelSpec["Model-Specific Section<br/>(htdemucs, scnet, etc.)"]
    end
    
    subgraph "Code Consumers"
        ParseTrain["parse_args_train<br/>utils/settings.py"]
        ParseInfer["parse_args_inference<br/>utils/settings.py"]
        GetModel["get_model_from_config<br/>utils/model_utils.py"]
        PrepData["prepare_data<br/>utils/dataset.py"]
        Demix["demix<br/>inference.py"]
    end
    
    Audio --> ParseTrain
    Audio --> ParseInfer
    Training --> ParseTrain
    Augment --> ParseTrain
    Inference --> ParseInfer
    ModelType --> GetModel
    ModelSpec --> GetModel
    
    ParseTrain --> PrepData
    ParseInfer --> Demix
    GetModel --> Demix
    
    Training -.->|instruments| Augment
    Audio -.->|chunk_size,<br/>sample_rate| Training
```

Sources: [utils/settings.py:20-129]()

## Audio Section

The `audio` section defines parameters for audio file reading, STFT computation, and chunk-based processing. These parameters must align with the model's expected input format.

### Common Audio Parameters

```yaml
audio:
  chunk_size: 485100        # Total samples per training chunk (samplerate × segment)
  num_channels: 2           # 1 for mono, 2 for stereo
  sample_rate: 44100        # Sample rate in Hz
  min_mean_abs: 0.001       # Minimum loudness threshold for valid chunks
  hop_length: 1024          # STFT hop length in samples
  n_fft: 2048              # FFT window size (model-dependent)
  dim_f: 1024              # Frequency dimension (for some models)
  dim_t: 256               # Time dimension (for some models)
```

| Parameter | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `chunk_size` | int | Training segment length in samples | `MSSDataset`, chunk loading logic |
| `num_channels` / `channels` | int | Mono (1) or stereo (2) | Audio loading, model architecture |
| `sample_rate` / `samplerate` | int | Audio sample rate | Resampling, model configuration |
| `min_mean_abs` | float | Silence detection threshold | `MSSDataset.__getitem__` validation |
| `hop_length` | int | STFT hop size | Model STFT computation |
| `n_fft` | int | FFT size | Model STFT computation |
| `dim_f` | int | Frequency bins | Legacy parameter for some models |
| `dim_t` | int | Time frames | Inference chunk processing |

**Audio Parameter Flow**

```mermaid
graph TB
    ConfigAudio["audio section<br/>in YAML"]
    
    ConfigAudio --> ChunkSize["chunk_size"]
    ConfigAudio --> SampleRate["sample_rate"]
    ConfigAudio --> Channels["num_channels"]
    ConfigAudio --> MinAbs["min_mean_abs"]
    ConfigAudio --> STFT["STFT params:<br/>n_fft, hop_length"]
    
    ChunkSize --> Dataset["MSSDataset<br/>Random chunk extraction"]
    SampleRate --> Resample["librosa.resample<br/>audio_utils.py"]
    Channels --> AudioLoad["read_audio_transposed<br/>Mono->stereo conversion"]
    MinAbs --> Validation["Loudness filtering<br/>__getitem__ rejection"]
    STFT --> ModelSTFT["Model STFT:<br/>torch.stft calls"]
    
    Dataset --> Training["Training Loop"]
    Resample --> Training
    AudioLoad --> Training
    Validation --> Training
    ModelSTFT --> Forward["Model.forward()"]
```

Sources: [configs/config_vocals_htdemucs.yaml:1-4](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-9]()

### STFT Parameter Alignment

The STFT parameters in the `audio` section must match those hardcoded in the model architecture. Mismatches will cause shape errors during training or inference.

**HTDemucs Example:**
- `n_fft`: Typically 4096
- `hop_length`: 1024
- Configured in model section: `nfft: 4096`

**Roformer/Conformer Example:**
- `n_fft`: 2048
- `hop_length`: 441 or 512
- Configured in model section: `stft_n_fft: 2048`, `stft_hop_length: 441`

Sources: [models/bs_roformer/bs_roformer.py:415-420](), [models/bs_roformer/mel_band_roformer.py:412-417]()

## Training Section

The `training` section controls the training loop behavior, optimization strategy, and instrument configuration. This section has the most parameters and directly affects training dynamics.

### Core Training Parameters

```yaml
training:
  batch_size: 10                      # Samples per batch per GPU
  gradient_accumulation_steps: 1      # Accumulate gradients over N steps
  grad_clip: 0                        # Gradient clipping (0 = disabled)
  num_epochs: 1000                    # Maximum epochs
  num_steps: 1000                     # Steps per epoch
  segment: 11                         # Audio segment length in seconds
  shift: 1                            # Random shift range for chunk extraction
  samplerate: 44100                   # Must match audio.sample_rate
  channels: 2                         # Must match audio.num_channels
  normalize: true                     # Enable audio normalization
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `batch_size` | int | Required | Samples per GPU; adjust for memory |
| `gradient_accumulation_steps` | int | 1 | Effective batch size = batch_size × this |
| `grad_clip` | float | 0 | Max gradient norm (0 = no clipping) |
| `num_epochs` | int | 1000 | Training duration |
| `num_steps` | int | 1000 | Iterations per epoch |
| `segment` | int/float | Required | Training segment duration in seconds |
| `shift` | int | 1 | Random temporal offset range |
| `normalize` | bool | true | Apply normalization to audio chunks |

Sources: [configs/config_vocals_htdemucs.yaml:6-27](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:45-73]()

### Instrument Configuration

```yaml
training:
  instruments: ['vocals', 'other']    # List of stems to separate
  target_instrument: null             # Single-stem mode (null = all stems)
```

The `instruments` list defines the output stems. The order matters for multi-stem models:
- **2-stem**: `['vocals', 'other']` for vocal isolation
- **4-stem**: `['drums', 'bass', 'other', 'vocals']` for full separation
- **6-stem**: `['drums', 'bass', 'other', 'vocals', 'guitar', 'piano']` for detailed separation

`target_instrument` enables single-stem training mode where only one instrument is extracted and the rest is summed into "other".

Sources: [configs/config_vocals_htdemucs.yaml:15-16](), [configs/config_musdb18_htdemucs.yaml:15-16]()

### Optimizer and Learning Rate

```yaml
training:
  optimizer: adam                     # Optimizer type
  lr: 9.0e-05                        # Initial learning rate
  patience: 2                         # Epochs to wait before LR reduction
  reduce_factor: 0.95                 # LR decay factor
  q: 0.95                            # Quantile for coarse loss clipping
  coarse_loss_clip: true             # Enable loss clipping
```

| Parameter | Type | Supported Values | Purpose |
|-----------|------|------------------|---------|
| `optimizer` | str | `adam`, `adamw`, `radam`, `prodigy`, `adamw8bit`, `muon`, `adago` | Optimizer algorithm |
| `lr` | float | 1e-6 to 1e-3 | Initial learning rate |
| `patience` | int | 1-10 | Epochs without improvement before LR reduction |
| `reduce_factor` | float | 0.5-0.99 | Multiplier for LR reduction |
| `q` | float | 0.9-0.99 | Quantile threshold for coarse loss clipping |
| `coarse_loss_clip` | bool | true/false | Enable robust loss clipping |

The learning rate scheduler uses `ReduceLROnPlateau` strategy:
1. Monitor validation SDR
2. Wait `patience` epochs without improvement
3. Reduce LR by multiplying with `reduce_factor`

Sources: [configs/config_vocals_htdemucs.yaml:19-23](), [utils/settings.py:70-80]()

### Training Quality Settings

```yaml
training:
  ema_momentum: 0.999                 # Exponential moving average coefficient
  other_fix: true                     # Validate "other" instrument quality
  use_amp: true                       # Enable automatic mixed precision
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `ema_momentum` | float | EMA smoothing (0.999 = slow update, 0.9 = fast update) |
| `other_fix` | bool | Verify "other" stem is actually instrumental in multi-song datasets |
| `use_amp` | bool | Enable float16 training for memory efficiency |

**EMA (Exponential Moving Average)** maintains a smoothed copy of model weights:
```
ema_weights = ema_momentum × ema_weights + (1 - ema_momentum) × current_weights
```

The EMA weights are used for validation and final model saving, providing more stable predictions.

Sources: [configs/config_vocals_htdemucs.yaml:25-27]()

## Augmentations Section

The `augmentations` section controls data augmentation during training. These techniques improve model generalization by creating synthetic variations of the training data.

### Augmentation Control

```yaml
augmentations:
  enable: true                        # Master switch for all augmentations
  loudness: true                      # Random loudness scaling per stem
  loudness_min: 0.5                   # Minimum loudness multiplier
  loudness_max: 1.5                   # Maximum loudness multiplier
```

When `enable: false`, all augmentations are bypassed regardless of individual settings.

Sources: [configs/config_vocals_htdemucs.yaml:29-33]()

### Loudness Augmentation

Randomly scales the amplitude of each stem independently to simulate varying recording levels and mixing dynamics.

```yaml
augmentations:
  loudness: true
  loudness_min: 0.5                   # Quieter by up to 50%
  loudness_max: 1.5                   # Louder by up to 50%
```

Each stem in a training batch receives a random multiplier `m ~ Uniform(loudness_min, loudness_max)`.

Sources: [configs/config_vocals_htdemucs.yaml:31-33]()

### Mixup Augmentation

Blends multiple stems of the same type to create composite training examples. Only works with dataset types 1, 2, and 3.

```yaml
augmentations:
  mixup: true                         # Enable stem mixing
  mixup_probs: [0.2, 0.02]           # [1st additional stem prob, 2nd additional stem prob]
  mixup_loudness_min: 0.5            # Loudness range for mixed stems
  mixup_loudness_max: 1.5
```

**Mixup Process:**
1. Load primary stem
2. With probability `mixup_probs[0]` (e.g., 0.2), load and mix a second stem of the same type
3. With probability `mixup_probs[1]` (e.g., 0.02), load and mix a third stem
4. Each mixed stem receives random loudness in `[mixup_loudness_min, mixup_loudness_max]`

This creates training examples with overlapping voices, instruments, or drum patterns.

Sources: [configs/config_vocals_htdemucs.yaml:34-37](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:81-87]()

### Channel Operations

Global augmentations applied to all stems uniformly.

```yaml
augmentations:
  all:
    channel_shuffle: 0.5              # Swap left/right channels
    random_inverse: 0.1               # Reverse audio in time
    random_polarity: 0.5              # Multiply waveform by -1
```

| Parameter | Probability Range | Effect |
|-----------|-------------------|--------|
| `channel_shuffle` | 0-1 | Swaps stereo channels (tests stereo independence) |
| `random_inverse` | 0-1 | Time-reverses the audio (tests temporal invariance) |
| `random_polarity` | 0-1 | Inverts polarity (tests phase invariance) |

These augmentations test model robustness to different audio transformations.

Sources: [configs/config_htdemucs_6stems.yaml:38-41]()

### Instrument-Specific Augmentations

Additional augmentations can be configured per instrument type using external libraries (`audiomentations`, `pedalboard`). These are defined in code rather than config files and include:
- **Vocals**: Pitch shift, EQ, distortion, reverb
- **Other instruments**: Noise injection, time stretch, compression

See [Data Augmentation](#7.2) for detailed documentation.

Sources: [docs/augmentations.md]()

## Inference Section

The `inference` section controls behavior during model inference and validation. These parameters affect memory usage, processing speed, and output quality.

### Inference Parameters

```yaml
inference:
  batch_size: 8                       # Chunks processed simultaneously
  num_overlap: 4                      # Overlapping chunks for smooth reconstruction
  dim_t: 256                          # Time dimension per chunk (some models)
  normalize: false                    # Apply normalization (model-dependent)
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `batch_size` | int | 4-8 | Chunks processed in parallel (GPU memory trade-off) |
| `num_overlap` | int | 2-4 | Number of overlapping predictions to average |
| `dim_t` | int | 256-512 | Time frames per processing chunk |
| `normalize` | bool | false | Apply input normalization |

Sources: [configs/config_vocals_htdemucs.yaml:39-41](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:94-97]()

### Overlap-Add Processing

The `num_overlap` parameter controls the overlap-add reconstruction strategy:

```mermaid
graph LR
    Audio["Input Audio<br/>Long waveform"]
    
    Audio --> Split["Split into chunks<br/>with overlap"]
    Split --> Chunk1["Chunk 1"]
    Split --> Chunk2["Chunk 2<br/>(overlaps Chunk 1)"]
    Split --> Chunk3["Chunk 3<br/>(overlaps Chunk 2)"]
    
    Chunk1 --> Process["Process each chunk<br/>through model"]
    Chunk2 --> Process
    Chunk3 --> Process
    
    Process --> Blend["Overlap-add blending<br/>with windowing"]
    Blend --> Output["Reconstructed output<br/>Smooth transitions"]
    
    style Split fill:#e1f5ff
    style Process fill:#ffe1e1
    style Blend fill:#e1ffe1
```

Higher `num_overlap` values:
- **Pros**: Smoother reconstruction, fewer boundary artifacts
- **Cons**: Slower processing (more redundant computation)

Typical values:
- `num_overlap: 2` - Fast inference, acceptable quality
- `num_overlap: 4` - Slower but smoother output (recommended for final production)

Sources: [inference.py]() (demix function)

## Model Selection and Architecture Sections

### Model Type Selection

The `model` field (string) specifies which architecture to use:

```yaml
model: htdemucs                       # Architecture identifier
```

Supported values:
- `htdemucs` - HTDemucs4 hybrid architecture
- `mdx23c` - MDX23C TFC TDF v3
- `bs_roformer` - Band-Split RoFormer
- `mel_band_roformer` - Mel-Band RoFormer
- `bs_conformer` - Band-Split Conformer
- `mel_band_conformer` - Mel-Band Conformer
- `bs_mamba2` - BSMamba2 with Mamba2 blocks
- `scnet` - SCNet (Sub-band Coordinate Network)
- `bandit` - BandIt Plus architecture
- `bandit_v2` - BandIt v2
- `apollo` - Apollo architecture
- `segm_models` - Segmentation Models with various encoders
- `torchseg` - TorchSeg with timm encoders
- `swin_upernet` - Swin Upernet

Sources: [README.md:9-26]()

### Model-Specific Configuration Sections

After the model type is specified, a section with the model name contains architecture-specific parameters.

**HTDemucs Configuration Structure**

```mermaid
graph TB
    HTDemucs["htdemucs section"]
    
    HTDemucs --> Channels["Channels:<br/>channels, channels_time, growth"]
    HTDemucs --> STFT["STFT:<br/>num_subbands, nfft<br/>wiener_iters, cac"]
    HTDemucs --> Structure["Structure:<br/>depth, rewrite"]
    HTDemucs --> Freq["Frequency Branch:<br/>multi_freqs, freq_emb"]
    HTDemucs --> Conv["Convolutions:<br/>kernel_size, stride<br/>context"]
    HTDemucs --> Norm["Normalization:<br/>norm_starts, norm_groups"]
    HTDemucs --> DConv["DConv:<br/>dconv_mode, dconv_depth"]
    HTDemucs --> Trans["CrossTransformer:<br/>t_layers, t_heads<br/>t_dropout, t_emb"]
    
    Channels --> Init["HTDemucs.__init__<br/>models/demucs/htdemucs.py"]
    STFT --> Init
    Structure --> Init
    Freq --> Init
    Conv --> Init
    Norm --> Init
    DConv --> Init
    Trans --> Init
```

Sources: [configs/config_vocals_htdemucs.yaml:43-123]()

**Roformer/Conformer Configuration Structure**

For Roformer and Conformer models, the `model` field is a dictionary:

```yaml
model:
  dim: 384                            # Feature dimension
  depth: 6                            # Number of transformer blocks
  stereo: true                        # Stereo or mono
  num_stems: 4                        # Number of output stems
  time_transformer_depth: 1           # Time-axis transformer depth
  freq_transformer_depth: 1           # Frequency-axis transformer depth
  linear_transformer_depth: 0         # Optional linear attention depth
  num_bands: 60                       # Mel-scale bands (Mel-Band models)
  dim_head: 64                        # Attention head dimension
  heads: 8                            # Number of attention heads
  attn_dropout: 0                     # Attention dropout
  ff_dropout: 0                       # Feedforward dropout
  flash_attn: true                    # Enable Flash Attention
  stft_n_fft: 2048                    # STFT parameters
  stft_hop_length: 441
  stft_win_length: 2048
  stft_normalized: false
  mask_estimator_depth: 2             # MLP depth for mask estimation
  multi_stft_resolution_loss_weight: 1.0
  multi_stft_resolutions_window_sizes: [4096, 2048, 1024, 512, 256]
  mlp_expansion_factor: 4
  use_torch_checkpoint: false         # Enable gradient checkpointing
  skip_connection: false              # Enable skip connections
```

Sources: [configs/config_musdb18_mel_band_roformer_all_stems.yaml:11-43](), [models/bs_roformer/mel_band_roformer.py:339-376]()

**SCNet Configuration Structure**

```yaml
model:
  sources: ['vocals', 'other']        # Output stems
  audio_channels: 2                   # Stereo/mono
  dims: [4, 32, 64, 128]             # Channel dimensions per encoder stage
  nfft: 4096                         # STFT size
  hop_size: 1024
  win_size: 4096
  normalized: true
  band_SR: [0.175, 0.392, 0.433]     # Sub-band split ratios
  band_stride: [1, 4, 16]            # Stride per band
  band_kernel: [3, 4, 16]            # Kernel size per band
  conv_depths: [3, 2, 1]             # Convolution depths
  compress: 4                         # Compression factor
  conv_kernel: 3                      # Base convolution kernel
  num_dplayer: 6                      # Dense prediction layers
  expand: 1                           # Expansion factor
```

Sources: [configs/config_vocals_scnet.yaml:8-40]()

## Configuration Hierarchy and Precedence

Configuration values can come from three sources with the following precedence (highest to lowest):

```mermaid
graph TB
    CLI["1. Command-Line Arguments<br/>--config_path, --lr, --batch_size, etc."]
    YAML["2. YAML Configuration File<br/>configs/config_*.yaml"]
    Defaults["3. Default Values<br/>Hardcoded in utils/settings.py"]
    
    CLI --> Merge["Configuration Merging<br/>parse_args_train()<br/>parse_args_inference()"]
    YAML --> Merge
    Defaults --> Merge
    
    Merge --> FinalConfig["Final Configuration<br/>OmegaConf or ConfigDict"]
    
    FinalConfig --> Training["train.py / train_ddp.py"]
    FinalConfig --> Inference["inference.py / valid.py"]
    FinalConfig --> ModelInit["get_model_from_config()"]
    
    style CLI fill:#ffe1e1,stroke:#333,stroke-width:2px
    style YAML fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Defaults fill:#fff4e1,stroke:#333,stroke-width:2px
```

Sources: [utils/settings.py:20-129]()

### Example: Overriding Configuration

Given a config file:
```yaml
training:
  batch_size: 8
  lr: 1.0e-04
```

You can override on the command line:
```bash
python train.py \
    --config_path configs/my_config.yaml \
    --batch_size 16 \
    --lr 5.0e-05
```

Final values: `batch_size=16`, `lr=5.0e-05` (CLI overrides file)

## Configuration Validation

The system validates configuration consistency during loading:

1. **Type checking**: Parameters are converted to expected types (int, float, bool, list)
2. **Required parameters**: Missing required fields raise errors
3. **STFT alignment**: Audio section STFT parameters must match model section
4. **Instrument consistency**: `training.instruments` must match dataset availability
5. **Memory feasibility**: Batch size and model size checked against available GPU memory

Validation occurs in:
- [utils/settings.py]() - Argument parsing and validation
- [utils/model_utils.py]() - Model instantiation validation
- [utils/dataset.py]() - Dataset configuration validation

**Configuration Validation Flow**

```mermaid
graph TB
    Load["Load Configuration<br/>load_config()"]
    
    Load --> TypeCheck["Type Validation<br/>Convert strings to<br/>int/float/bool"]
    TypeCheck --> Required["Required Parameter Check<br/>batch_size, lr, instruments, etc."]
    Required --> STFT["STFT Consistency<br/>audio.n_fft == model.stft_n_fft"]
    STFT --> Instruments["Instrument Validation<br/>Check dataset availability"]
    Instruments --> Memory["Memory Check<br/>batch_size × model_size < GPU memory"]
    
    Memory --> Valid{"Valid?"}
    Valid -->|Yes| Return["Return validated config"]
    Valid -->|No| Error["Raise ValueError<br/>with detailed message"]
    
    style TypeCheck fill:#e1f5ff
    style Required fill:#ffe1e1
    style STFT fill:#fff4e1
    style Error fill:#ffcccc
```

Sources: [utils/settings.py](), [utils/model_utils.py]()

## Configuration File Examples by Use Case

### Example 1: Vocal Separation (2-stem)

```yaml
audio:
  chunk_size: 485100
  sample_rate: 44100
  num_channels: 2

training:
  batch_size: 10
  instruments: ['vocals', 'other']
  lr: 9.0e-05
  num_epochs: 1000

augmentations:
  enable: true
  loudness: true
  mixup: true
  mixup_probs: [0.2, 0.02]

inference:
  num_overlap: 2
  batch_size: 8

model: htdemucs
```

Sources: [configs/config_vocals_htdemucs.yaml:1-43]()

### Example 2: Full Separation (4-stem)

```yaml
audio:
  chunk_size: 352800
  sample_rate: 44100
  num_channels: 2

training:
  batch_size: 1
  instruments: ['drums', 'bass', 'other', 'vocals']
  lr: 1.0e-05
  num_epochs: 1000

augmentations:
  enable: true
  loudness: true
  mixup: true
  all:
    channel_shuffle: 0.5
    random_polarity: 0.5

inference:
  num_overlap: 2
  batch_size: 4

model:
  dim: 384
  depth: 6
  num_stems: 4
```

Sources: [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Example 3: High-Quality Inference Settings

```yaml
inference:
  num_overlap: 4              # Maximum overlap for smooth reconstruction
  batch_size: 4               # Conservative batch size
  dim_t: 512                  # Larger chunks for better context
  normalize: true             # Enable normalization
```

Use higher `num_overlap` and larger `dim_t` for production inference where quality is prioritized over speed.

## Summary of Configuration Sections

| Section | Key Parameters | Primary Purpose | Code Consumer |
|---------|---------------|-----------------|---------------|
| `audio` | `chunk_size`, `sample_rate`, `n_fft`, `hop_length` | Audio processing and STFT | `audio_utils.py`, `dataset.py` |
| `training` | `batch_size`, `optimizer`, `lr`, `instruments`, `num_epochs` | Training loop control | `train.py`, `train_ddp.py` |
| `augmentations` | `enable`, `loudness`, `mixup`, channel operations | Data augmentation | `dataset.py` (MSSDataset) |
| `inference` | `batch_size`, `num_overlap`, `dim_t` | Inference processing | `inference.py`, `valid.py` |
| `model` | Architecture selection string or parameter dictionary | Model instantiation | `model_utils.py` |
| Model-specific | Architecture-dependent parameters | Model construction | Model implementation files |

Sources: [configs/config_vocals_htdemucs.yaml:1-124](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

---

# Page: Model-Specific Configurations

# Model-Specific Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_htdemucs_6stems.yaml](configs/config_htdemucs_6stems.yaml)
- [configs/config_musdb18_htdemucs.yaml](configs/config_musdb18_htdemucs.yaml)
- [configs/config_vocals_htdemucs.yaml](configs/config_vocals_htdemucs.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)
- [models/bs_roformer/bs_conformer.py](models/bs_roformer/bs_conformer.py)
- [models/bs_roformer/bs_roformer.py](models/bs_roformer/bs_roformer.py)
- [models/bs_roformer/mel_band_conformer.py](models/bs_roformer/mel_band_conformer.py)
- [models/bs_roformer/mel_band_roformer.py](models/bs_roformer/mel_band_roformer.py)

</details>



This page documents the configuration parameters specific to each model architecture in the system. Each model type has its own configuration section with parameters that control architecture details, processing strategies, and training behavior.

For general configuration structure and common parameters (audio, training, augmentations, inference sections), see [Configuration File Structure](#11.1). For information about the model architectures themselves, see [Model Architectures](#8) and the specific architecture pages ([BS-Roformer](#8.1), [Conformer](#8.2), [BSMamba2](#8.3), [HTDemucs](#8.4), [Other Models](#8.5)).

## Configuration-to-Model Mapping

The system uses a factory pattern to instantiate models based on configuration files. The `model` field in the YAML config determines which architecture is loaded, and a corresponding model-specific section provides architecture parameters.

```mermaid
graph TB
    Config["YAML Configuration File"]
    ModelField["model: field<br/>(e.g., 'htdemucs', 'bs_roformer')"]
    ModelSection["Model-specific section<br/>(e.g., htdemucs:, model:)"]
    
    Factory["get_model_from_config()<br/>utils/model_utils.py"]
    
    HTDemucs["HTDemucs<br/>models/demucs4ht.py"]
    BSRoformer["BSRoformer<br/>models/bs_roformer/bs_roformer.py"]
    MelRoformer["MelBandRoformer<br/>models/bs_roformer/mel_band_roformer.py"]
    BSConformer["BSConformer<br/>models/bs_roformer/bs_conformer.py"]
    MelConformer["MelBandConformer<br/>models/bs_roformer/mel_band_conformer.py"]
    BSMamba["BSMamba2Model<br/>models/bs_mamba2_code/bs_mamba2.py"]
    
    Config --> ModelField
    Config --> ModelSection
    
    ModelField --> Factory
    ModelSection --> Factory
    
    Factory -->|"model == 'htdemucs'"| HTDemucs
    Factory -->|"model == 'bs_roformer'"| BSRoformer
    Factory -->|"model == 'mel_band_roformer'"| MelRoformer
    Factory -->|"model == 'bs_conformer'"| BSConformer
    Factory -->|"model == 'mel_band_conformer'"| MelConformer
    Factory -->|"model == 'bs_mamba2'"| BSMamba
    
    ModelSection -.->|"htdemucs: params"| HTDemucs
    ModelSection -.->|"Constructor args"| BSRoformer
    ModelSection -.->|"Constructor args"| MelRoformer
    ModelSection -.->|"Constructor args"| BSConformer
    ModelSection -.->|"Constructor args"| MelConformer
    ModelSection -.->|"model: params"| BSMamba
```

**Sources:** [utils/model_utils.py](), [models/demucs4ht.py](), [models/bs_roformer/bs_roformer.py](), [models/bs_roformer/mel_band_roformer.py](), [models/bs_mamba2_code/bs_mamba2.py]()

## HTDemucs Configuration

HTDemucs uses a dedicated `htdemucs:` section in the configuration file. This hybrid transformer-based architecture has extensive configuration options covering channel dimensions, STFT parameters, transformer settings, and positional embeddings.

### Core Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `channels` | int | 48 | Base number of channels for encoder/decoder |
| `channels_time` | int | None | Time-domain branch channels (if different) |
| `growth` | float | 2 | Channel growth factor per encoder layer |
| `depth` | int | 4 | Number of encoder/decoder layers |
| `rewrite` | bool | true | Use rewrite mode for convolutions |
| `bottom_channels` | int | 512 | Channels at bottleneck before transformer |

**Sources:** [configs/config_vocals_htdemucs.yaml:45-59](), [configs/config_musdb18_htdemucs.yaml:41-59]()

### STFT and Frequency Branch

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nfft` | int | 4096 | FFT size for frequency branch |
| `num_subbands` | int | 1 | Number of frequency subbands |
| `wiener_iters` | int | 0 | Wiener filtering iterations |
| `wiener_residual` | bool | false | Apply Wiener to residual |
| `cac` | bool | true | Channel-aware compression |
| `multi_freqs` | list | [] | Multi-frequency branch depths |
| `multi_freqs_depth` | int | 3 | Depth for multi-frequency processing |
| `freq_emb` | float | 0.2 | Frequency embedding scale |
| `emb_scale` | float | 10 | Embedding scale factor |
| `emb_smooth` | bool | true | Smooth frequency embeddings |

**Sources:** [configs/config_vocals_htdemucs.yaml:50-65]()

### Convolutional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `kernel_size` | int | 8 | Convolution kernel size |
| `stride` | int | 4 | Convolution stride |
| `time_stride` | int | 2 | Time-domain branch stride |
| `context` | int | 1 | Decoder context size |
| `context_enc` | int | 0 | Encoder context size |
| `norm_starts` | int | 4 | Layer to start normalization |
| `norm_groups` | int | 4 | Number of normalization groups |

**Sources:** [configs/config_vocals_htdemucs.yaml:67-74]()

### DConv Residual Branch

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dconv_mode` | int | 3 | Dilated convolution mode |
| `dconv_depth` | int | 2 | Depth of DConv residual |
| `dconv_comp` | int | 8 | Compression factor for DConv |
| `dconv_init` | float | 1e-3 | DConv initialization scale |

**Sources:** [configs/config_vocals_htdemucs.yaml:76-79]()

### CrossTransformer Configuration

The CrossTransformer is the core attention mechanism in HTDemucs, with extensive configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t_layers` | int | 5 | Number of transformer layers |
| `t_hidden_scale` | float | 4.0 | Hidden dimension scale factor |
| `t_heads` | int | 8 | Number of attention heads |
| `t_dropout` | float | 0.0 | Transformer dropout rate |
| `t_layer_scale` | bool | True | Use layer scale |
| `t_gelu` | bool | True | Use GELU activation |

**Positional Embedding Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t_emb` | str | 'sin' | Embedding type (sin, cape, scaled) |
| `t_max_positions` | int | 10000 | Max positions for scaled embedding |
| `t_max_period` | float | 10000.0 | Max period for sinusoidal embedding |
| `t_weight_pos_embed` | float | 1.0 | Position embedding weight |
| `t_cape_mean_normalize` | bool | True | CAPE mean normalization |
| `t_cape_augment` | bool | True | CAPE augmentation |
| `t_cape_glob_loc_scale` | list | [5000.0, 1.0, 1.4] | CAPE global/local/scale params |
| `t_sin_random_shift` | int | 0 | Random shift for sin embeddings |

**Normalization Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t_norm_in` | bool | True | Normalize before transformer |
| `t_norm_in_group` | bool | False | Use group norm before transformer |
| `t_group_norm` | bool | False | Group norm inside encoder |
| `t_norm_first` | bool | True | Normalize before attention |
| `t_norm_out` | bool | True | Normalize transformer output |

**Sparsity and Attention Patterns:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t_sparse_self_attn` | bool | False | Sparse self-attention |
| `t_sparse_cross_attn` | bool | False | Sparse cross-attention |
| `t_mask_type` | str | 'diag' | Attention mask type |
| `t_sparse_attn_window` | int | 400 | Sparse attention window size |
| `t_global_window` | int | 100 | Global attention window |
| `t_sparsity` | float | 0.95 | Sparsity ratio |
| `t_auto_sparsity` | bool | False | Automatic sparsity adjustment |

**Sources:** [configs/config_vocals_htdemucs.yaml:81-118](), [configs/config_musdb18_htdemucs.yaml:81-118]()

### HTDemucs Configuration Flow

```mermaid
graph LR
    YAML["htdemucs: section<br/>in YAML config"]
    
    Channels["Channel Config<br/>channels, growth, depth"]
    STFT["STFT Config<br/>nfft, subbands, cac"]
    Conv["Conv Config<br/>kernel_size, stride"]
    DConv["DConv Config<br/>dconv_mode, depth"]
    Trans["Transformer Config<br/>t_layers, t_heads, etc."]
    
    HTDemucsInit["HTDemucs.__init__()<br/>models/demucs4ht.py"]
    
    Encoder["Encoder Layers"]
    Decoder["Decoder Layers"]
    CrossTrans["CrossTransformer"]
    
    YAML --> Channels
    YAML --> STFT
    YAML --> Conv
    YAML --> DConv
    YAML --> Trans
    
    Channels --> HTDemucsInit
    STFT --> HTDemucsInit
    Conv --> HTDemucsInit
    DConv --> HTDemucsInit
    Trans --> HTDemucsInit
    
    HTDemucsInit --> Encoder
    HTDemucsInit --> Decoder
    HTDemucsInit --> CrossTrans
```

**Sources:** [models/demucs4ht.py](), [configs/config_vocals_htdemucs.yaml:45-123]()

### Example HTDemucs Configurations

**4-Stem Configuration (MUSDB18):**
```yaml
model: htdemucs

htdemucs:
  channels: 48
  growth: 2
  depth: 4
  nfft: 4096
  bottom_channels: 512
  t_layers: 5
  t_heads: 8
```

**6-Stem Configuration:**
```yaml
model: htdemucs

htdemucs:
  channels: 48
  growth: 2
  depth: 4
  nfft: 4096
  bottom_channels: 0  # No bottleneck for 6 stems
  t_layers: 5
  t_heads: 8
```

**Sources:** [configs/config_musdb18_htdemucs.yaml](), [configs/config_htdemucs_6stems.yaml]()

## Band-Split Roformer Configuration

The Band-Split Roformer family (BS-Roformer, Mel-Band Roformer, BS-Conformer, Mel-Band Conformer) shares a common configuration structure. These models use band-splitting strategies with transformer or conformer processing.

### Common Architecture Parameters

These parameters appear in all Band-Split models and are passed directly to the model constructor:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 128-384 | Feature dimension after band splitting |
| `depth` | int | 4-8 | Number of hierarchical blocks |
| `stereo` | bool | true/false | Process stereo (2) or mono (1) channels |
| `num_stems` | int | 1-4 | Number of output stems |
| `dim_head` | int | 64 | Dimension per attention head |
| `heads` | int | 8 | Number of attention heads |
| `attn_dropout` | float | 0.0-0.1 | Attention dropout rate |
| `ff_dropout` | float | 0.0-0.1 | Feedforward dropout rate |
| `flash_attn` | bool | true | Use flash attention |

**Sources:** [models/bs_roformer/bs_roformer.py:342-396](), [models/bs_roformer/mel_band_roformer.py:340-393]()

### Transformer Depth Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `time_transformer_depth` | int | 2 | Depth of time-axis transformer |
| `freq_transformer_depth` | int | 2 | Depth of frequency-axis transformer |
| `linear_transformer_depth` | int | 0 | Depth of optional linear attention |

For conformer models, these become:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `time_conformer_depth` | int | 2 | Depth of time-axis conformer |
| `freq_conformer_depth` | int | 2 | Depth of frequency-axis conformer |
| `linear_conformer_depth` | int | 0 | Depth of optional linear blocks |

**Sources:** [models/bs_roformer/bs_roformer.py:350-352](), [models/bs_roformer/bs_conformer.py:433-435]()

### Band-Splitting Strategy

**BS-Roformer (Fixed Bands):**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `freqs_per_bands` | tuple | DEFAULT_FREQS_PER_BANDS | Fixed frequency bins per band |

The default band configuration divides 1025 frequency bins into 60 bands:
- 24 bands of 2 bins each (low frequencies)
- 12 bands of 4 bins each
- 8 bands of 12 bins each
- 8 bands of 24 bins each
- 8 bands of 48 bins each
- 2 bands of 128/129 bins each (high frequencies)

**Mel-Band Roformer (Mel-Scale Bands):**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_bands` | int | 60 | Number of mel-scale bands |
| `sample_rate` | int | 44100 | Sample rate for mel filter bank |

Mel-band models use `librosa.filters.mel` to create perceptually-motivated frequency bands.

**Sources:** [models/bs_roformer/bs_roformer.py:328-337](), [models/bs_roformer/mel_band_roformer.py:350](), [models/bs_roformer/bs_roformer.py:424-428](), [models/bs_roformer/mel_band_roformer.py:424-440]()

### STFT Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stft_n_fft` | int | 2048 | FFT size |
| `stft_hop_length` | int | 512 | Hop length |
| `stft_win_length` | int | 2048 | Window length |
| `stft_normalized` | bool | false | Normalize STFT |
| `stft_window_fn` | callable | None | Window function (defaults to Hann) |
| `zero_dc` | bool | true | Zero out DC component |

**Sources:** [models/bs_roformer/bs_roformer.py:361-366](), [models/bs_roformer/mel_band_roformer.py:358-363]()

### Mask Estimator Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mask_estimator_depth` | int | 1-2 | MLP depth for mask estimation |
| `mlp_expansion_factor` | int | 4 | MLP hidden dimension expansion |

**Sources:** [models/bs_roformer/bs_roformer.py:368](), [models/bs_roformer/mel_band_roformer.py:365]()

### Multi-Resolution STFT Loss

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multi_stft_resolution_loss_weight` | float | 1.0 | Weight for multi-res loss |
| `multi_stft_resolutions_window_sizes` | tuple | (4096, 2048, 1024, 512, 256) | Window sizes for multi-res STFT |
| `multi_stft_hop_size` | int | 147 | Hop size for multi-res STFT |
| `multi_stft_normalized` | bool | false | Normalize multi-res STFT |
| `multi_stft_window_fn` | callable | torch.hann_window | Window function |

**Sources:** [models/bs_roformer/bs_roformer.py:369-373](), [models/bs_roformer/mel_band_roformer.py:366-370]()

### Conformer-Specific Parameters

For BS-Conformer and Mel-Band Conformer models, additional parameters control the convolutional modules:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ff_mult` | int | 4 | Feedforward expansion factor |
| `conv_expansion_factor` | int | 2 | Conv module expansion factor |
| `conv_kernel_size` | int | 31 | Conv module kernel size (must be odd) |

**Sources:** [models/bs_roformer/bs_conformer.py:459-461](), [models/bs_roformer/mel_band_conformer.py:452-454]()

### Advanced Features

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_torch_checkpoint` | bool | false | Use gradient checkpointing to save memory |
| `skip_connection` | bool | false | Add skip connections across depth layers |
| `match_input_audio_length` | bool | false | Pad output to match input length (Mel-band only) |

**Sources:** [models/bs_roformer/bs_roformer.py:375-376](), [models/bs_roformer/mel_band_roformer.py:373-374]()

### Band-Split Model Configuration Flow

```mermaid
graph TB
    Config["Model Config in YAML<br/>(inline with training:)"]
    
    Architecture["Architecture Params<br/>dim, depth, heads"]
    BandSplit["Band Split Strategy<br/>freqs_per_bands or num_bands"]
    Transformer["Transformer Params<br/>time/freq depth, dropout"]
    STFT["STFT Params<br/>n_fft, hop_length"]
    Loss["Loss Params<br/>multi_stft configs"]
    
    BSRoformer["BSRoformer<br/>bs_roformer.py:340"]
    MelRoformer["MelBandRoformer<br/>mel_band_roformer.py:337"]
    BSConformer["BSConformer<br/>bs_conformer.py:424"]
    MelConformer["MelBandConformer<br/>mel_band_conformer.py:415"]
    
    BandSplitModule["BandSplit Module<br/>Splits frequency into bands"]
    TransformerLayers["Transformer/Conformer Layers<br/>Process time/freq axes"]
    MaskEstimators["Mask Estimators<br/>Per-stem MLPs"]
    
    Config --> Architecture
    Config --> BandSplit
    Config --> Transformer
    Config --> STFT
    Config --> Loss
    
    Architecture --> BSRoformer
    BandSplit --> BSRoformer
    Transformer --> BSRoformer
    STFT --> BSRoformer
    Loss --> BSRoformer
    
    Architecture --> MelRoformer
    BandSplit --> MelRoformer
    Transformer --> MelRoformer
    STFT --> MelRoformer
    Loss --> MelRoformer
    
    Architecture --> BSConformer
    BandSplit --> BSConformer
    Transformer --> BSConformer
    STFT --> BSConformer
    Loss --> BSConformer
    
    Architecture --> MelConformer
    BandSplit --> MelConformer
    Transformer --> MelConformer
    STFT --> MelConformer
    Loss --> MelConformer
    
    BSRoformer --> BandSplitModule
    BSRoformer --> TransformerLayers
    BSRoformer --> MaskEstimators
```

**Sources:** [models/bs_roformer/bs_roformer.py](), [models/bs_roformer/mel_band_roformer.py](), [models/bs_roformer/bs_conformer.py](), [models/bs_roformer/mel_band_conformer.py]()

### Example Band-Split Configurations

**Mel-Band Roformer (High Performance):**
```yaml
model: mel_band_roformer

# Model params inline or in separate section
dim: 384
depth: 8
stereo: true
num_stems: 1
time_transformer_depth: 2
freq_transformer_depth: 2
num_bands: 60
dim_head: 64
heads: 8
attn_dropout: 0.1
ff_dropout: 0.1
flash_attn: true
mask_estimator_depth: 1
mlp_expansion_factor: 4
skip_connection: true
```

**BS-Roformer (Medium Size):**
```yaml
model: bs_roformer

dim: 256
depth: 6
stereo: true
num_stems: 1
time_transformer_depth: 2
freq_transformer_depth: 2
dim_head: 64
heads: 8
```

**BS-Conformer (Medium Size):**
```yaml
model: bs_conformer

dim: 128
depth: 4
stereo: true
num_stems: 1
time_conformer_depth: 2
freq_conformer_depth: 2
ff_mult: 4
conv_expansion_factor: 2
conv_kernel_size: 31
```

**Sources:** [docs/mel_roformer_experiments.md](), [docs/pretrained_models.md]()

## BSMamba2 Configuration

BSMamba2 uses state-space models (Mamba/Mamba2) instead of transformers for sequence processing. Configuration is provided in a `model:` section.

### Core Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 256 | Feature dimension |
| `depth` | int | 6 | Number of hierarchical blocks |
| `stereo` | bool | true | Process stereo channels |
| `num_stems` | int | 1 | Number of output stems |
| `time_module_depth` | int | 1 | Depth of time-axis module |
| `freq_module_depth` | int | 1 | Depth of frequency-axis module |

**Sources:** [configs/config_bs_mamba2_vocals.yaml:11-16](), [models/bs_mamba2_code/bs_mamba2.py:402-410]()

### Module Type Selection

The key configuration parameter that differentiates BSMamba2 from other models:

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `module_type` | str | 'transformer', 'mamba', 'mamba2', 'mamba2-roformer' | Processing module type |
| `mamba_gmlp` | bool | false | Add Gated MLP to Mamba blocks |

**Module Types:**
- **`transformer`**: Standard transformer with rotary embeddings (similar to BS-Roformer)
- **`mamba`**: Original Mamba (SSM) blocks, bidirectional
- **`mamba2`**: Mamba2 blocks (improved SSM), bidirectional
- **`mamba2-roformer`**: Hybrid with Mamba2 for time axis, Transformer for frequency axis

**Sources:** [configs/config_bs_mamba2_vocals.yaml:18](), [models/bs_mamba2_code/bs_mamba2.py:427-569]()

### Attention Parameters (for Transformer Mode)

When `module_type='transformer'` or `module_type='mamba2-roformer'`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim_head` | int | 48 | Dimension per attention head |
| `heads` | int | 8 | Number of attention heads |
| `attn_dropout` | float | 0.1 | Attention dropout |
| `ff_dropout` | float | 0.1 | Feedforward dropout |
| `flash_attn` | bool | true | Use flash attention |

**Sources:** [configs/config_bs_mamba2_vocals.yaml:19-23](), [models/bs_mamba2_code/bs_mamba2.py:454-463]()

### STFT Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stft_n_fft` | int | 2048 | FFT size |
| `stft_hop_length` | int | 441 | Hop length |
| `stft_win_length` | int | 2048 | Window length |
| `stft_normalized` | bool | false | Normalize STFT |

**Sources:** [configs/config_bs_mamba2_vocals.yaml:26-29](), [models/bs_mamba2_code/bs_mamba2.py:418-421]()

### Multi-Resolution Loss Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multi_stft_resolution_loss_weight` | float | 1.0 | Weight for multi-resolution loss |
| `multi_stft_resolutions_window_sizes` | tuple | (4096, 2048, 1024, 512, 256) | Window sizes |
| `multi_stft_hop_size` | int | 147 | Hop size for multi-res STFT |
| `multi_stft_normalized` | bool | false | Normalize multi-res STFT |

**Sources:** [configs/config_bs_mamba2_vocals.yaml:30-38](), [models/bs_mamba2_code/bs_mamba2.py:423-448]()

### BSMamba2 Configuration Flow

```mermaid
graph TB
    YAMLModel["model: section in YAML"]
    
    ModuleType["module_type<br/>'transformer'|'mamba'|'mamba2'|'mamba2-roformer'"]
    ArchParams["Architecture Params<br/>dim, depth, stereo, num_stems"]
    STFTParams["STFT Params<br/>stft_n_fft, stft_hop_length"]
    LossParams["Loss Params<br/>multi_stft_* configs"]
    
    BSMamba2Init["BSMamba2Model.__init__()<br/>bs_mamba2.py:402"]
    
    TransformerBranch["Create Transformer Layers<br/>Time + Freq Transformers"]
    MambaBranch["Create Mamba Layers<br/>Bidirectional MambaBlocks"]
    Mamba2Branch["Create Mamba2 Layers<br/>Bidirectional Mamba2Blocks"]
    HybridBranch["Create Hybrid Layers<br/>Mamba2 (time) + Transformer (freq)"]
    
    BandSplitMod["BandSplit Module<br/>Fixed frequency bands"]
    MaskEst["Mask Estimators<br/>Per-stem MLPs"]
    
    YAMLModel --> ModuleType
    YAMLModel --> ArchParams
    YAMLModel --> STFTParams
    YAMLModel --> LossParams
    
    ModuleType --> BSMamba2Init
    ArchParams --> BSMamba2Init
    STFTParams --> BSMamba2Init
    LossParams --> BSMamba2Init
    
    BSMamba2Init -->|"module_type=='transformer'"| TransformerBranch
    BSMamba2Init -->|"module_type=='mamba'"| MambaBranch
    BSMamba2Init -->|"module_type=='mamba2'"| Mamba2Branch
    BSMamba2Init -->|"module_type=='mamba2-roformer'"| HybridBranch
    
    TransformerBranch --> BandSplitMod
    MambaBranch --> BandSplitMod
    Mamba2Branch --> BandSplitMod
    HybridBranch --> BandSplitMod
    
    BandSplitMod --> MaskEst
```

**Sources:** [models/bs_mamba2_code/bs_mamba2.py:400-590](), [configs/config_bs_mamba2_vocals.yaml]()

### Example BSMamba2 Configuration

```yaml
model: bs_mamba2

model:
  dim: 256
  depth: 6
  stereo: true
  time_module_depth: 1
  freq_module_depth: 1
  mask_estimator_depth: 2
  module_type: mamba2  # or 'transformer', 'mamba', 'mamba2-roformer'
  dim_head: 48
  heads: 8
  ff_dropout: 0.1
  attn_dropout: 0.1
  flash_attn: true
  mamba_gmlp: false
  num_stems: 1
  stft_n_fft: 2048
  stft_hop_length: 441
  stft_win_length: 2048
  stft_normalized: false
  multi_stft_resolution_loss_weight: 1.0
  multi_stft_resolutions_window_sizes: [4096, 2048, 1024, 512, 256]
  multi_stft_hop_size: 147
  multi_stft_normalized: false
```

**Sources:** [configs/config_bs_mamba2_vocals.yaml:11-38]()

## Other Model Configurations

### MDX23C Configuration

MDX23C uses a TFC-TDF architecture and typically requires no additional configuration beyond the standard sections.

**Sources:** [docs/pretrained_models.md:9-11]()

### SCNet Variants

SCNet models (SCNet, SCNet-Tran, SCNet-Masked) share similar configurations. The main distinction is in the `model` field selection.

**Sources:** [docs/pretrained_models.md:60-67]()

### BandIt Configuration

BandIt and BandIt Plus models use band-based processing similar to BS-Roformer but with different internal architecture.

**Sources:** [docs/pretrained_models.md:44]()

### Segmentation Models Configuration

Models based on segmentation architectures (SegmModels, TorchSeg, Swin Upernet) typically use encoder-decoder configurations.

**Sources:** [docs/pretrained_models.md:11-12]()

## Configuration Parameter Resolution

The system resolves model-specific parameters through a hierarchical process:

```mermaid
graph TB
    YAMLFile["YAML Configuration File"]
    
    LoadConfig["load_config()<br/>utils/settings.py"]
    
    GlobalSections["Global Sections<br/>audio, training, augmentations, inference"]
    ModelField["model: field"]
    ModelSection["Model-specific section<br/>(htdemucs:, model:, inline params)"]
    
    GetModel["get_model_from_config()<br/>utils/model_utils.py"]
    
    ConfigDict["Merged Config Dict"]
    
    ModelConstructor["Model Constructor<br/>__init__(**kwargs)"]
    
    ModelInstance["Instantiated Model"]
    
    YAMLFile --> LoadConfig
    
    LoadConfig --> GlobalSections
    LoadConfig --> ModelField
    LoadConfig --> ModelSection
    
    GlobalSections --> ConfigDict
    ModelField --> ConfigDict
    ModelSection --> ConfigDict
    
    ConfigDict --> GetModel
    
    GetModel --> ModelConstructor
    ModelConstructor --> ModelInstance
```

**Sources:** [utils/settings.py](), [utils/model_utils.py]()

## Configuration Best Practices

### Memory Management

For limited GPU memory, adjust these parameters:

1. **Reduce batch size** in `training.batch_size`
2. **Enable gradient checkpointing**: `use_torch_checkpoint: true` (Band-Split models)
3. **Reduce model dimension**: Lower `dim` parameter
4. **Reduce depth**: Lower `depth` parameter
5. **Disable skip connections**: `skip_connection: false`

### Quality vs Speed Tradeoffs

For faster training/inference:

1. **Reduce transformer depth**: Lower `time_transformer_depth` and `freq_transformer_depth`
2. **Fewer bands**: Lower `num_bands` (Mel-Band models)
3. **Smaller FFT**: Lower `stft_n_fft`
4. **Disable multi-resolution loss**: Set `multi_stft_resolution_loss_weight: 0.0`

For higher quality:

1. **Increase model dimension**: Higher `dim` (e.g., 384 or 512)
2. **Increase depth**: Higher `depth` (e.g., 8-12)
3. **Enable skip connections**: `skip_connection: true`
4. **Larger FFT**: Higher `stft_n_fft` (e.g., 4096)
5. **More MLP depth**: Higher `mask_estimator_depth`

### Experiment Tracking

The table below shows actual experimental results for Mel-Band Roformer with different configurations:

| SDR Score | Chunk Size | Depth | Dim | MLP Factor | Skip Connect | Hop Size | FFT Size | Dropout | Batch Size |
|-----------|-----------|-------|-----|------------|--------------|----------|----------|---------|------------|
| 5.12 | 88200 | 2 | 64 | 1 | No | 441 | 2048 | 0/0 | 32 |
| 6.47 | 88200 | 4 | 128 | 1 | No | 441 | 2048 | 0.1/0.1 | 28 |
| 6.70 | 88200 | 4 | 128 | 1 | No | 882 | 4096 | 0/0 | 20 |
| 7.81 | 88200 | 6 | 256 | 1 | Yes | 441 | 2048 | 0.1/0.1 | 16 |
| 8.22 | 352800 | 4 | 256 | 1 | No | 441 | 2048 | 0/0 | 5 |
| 8.94 | 485100 | 8 | 384 | 4 | Yes | 882 | 4096 | 0/0 | 2 |

**Key observations:**
- Larger `dim` and `depth` improve quality significantly
- Skip connections provide consistent improvements
- Larger chunk sizes enable better context but require more memory
- Larger FFT (4096) provides modest improvements

**Sources:** [docs/mel_roformer_experiments.md:6-20]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_accelerate.py](train_accelerate.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



## Purpose and Scope

This document describes the distributed training capabilities in the Music Source Separation Training system, enabling efficient multi-GPU training to accelerate model convergence. The system provides two distinct approaches for distributed training:

1. **PyTorch DDP (Distributed Data Parallel)** - Native PyTorch distributed training using `torch.distributed` and `torch.multiprocessing.spawn`
2. **Hugging Face Accelerate** - Higher-level abstraction for distributed training with automatic mixed precision

For specific implementation details of each approach, see:
- DDP implementation details: [DDP Training](#12.1)
- Accelerate implementation details: [Accelerate Training](#12.2)
- Single-GPU training: [Core Training System](#4)
- Multi-GPU validation strategies: [Validation System](#5)

**Sources:** [train.py:1-480](), [train_ddp.py:1-41](), [train_accelerate.py:1-381]()

---

## Distributed Training Modes Comparison

The system supports two distributed training modes with different trade-offs:

| Feature | PyTorch DDP (`train_ddp.py`) | Hugging Face Accelerate (`train_accelerate.py`) |
|---------|------------------------------|--------------------------------------------------|
| **Entry Point** | `train_ddp.py` | `train_accelerate.py` |
| **Backend** | Native PyTorch `torch.distributed` | `accelerate` library wrapper |
| **Process Management** | `torch.multiprocessing.spawn()` | Managed by `Accelerator` |
| **Gradient Sync** | Manual `dist.all_reduce()` | Automatic via `accelerator.backward()` |
| **Device Placement** | Manual `model.to(device)` + `DistributedDataParallel` | Automatic via `accelerator.prepare()` |
| **Mixed Precision** | Manual `torch.cuda.amp.autocast()` | Automatic via Accelerator config |
| **Checkpointing** | Rank 0 manual checks | `accelerator.save()` with rank handling |
| **Complexity** | Lower-level, more control | Higher-level, simpler API |
| **Use Case** | Maximum performance, full control | Rapid prototyping, ease of use |

**Sources:** [train_ddp.py:1-41](), [train_accelerate.py:1-381]()

---

## System Architecture for Distributed Training

```mermaid
graph TB
    subgraph "Entry Points"
        TrainDDP["train_ddp.py<br/>DDP Entry Point"]
        TrainAccel["train_accelerate.py<br/>Accelerate Entry Point"]
        TrainSingle["train.py<br/>Unified Training Logic"]
    end
    
    subgraph "Process Spawning"
        MPSpawn["torch.multiprocessing.spawn()<br/>Creates N processes"]
        AccelInit["Accelerator()<br/>Auto-detects GPUs"]
    end
    
    subgraph "Initialization"
        InitDDP["initialize_environment_ddp()<br/>rank, world_size, seed"]
        SetupDDP["setup_ddp()<br/>NCCL/Gloo backend"]
        InitEnv["initialize_environment()<br/>Single GPU setup"]
    end
    
    subgraph "Training Core"
        TrainModel["train_model()<br/>args, rank, world_size"]
        TrainEpoch["train_one_epoch()<br/>DDP-aware training loop"]
        ForwardStep["forward_step()<br/>Model forward + loss"]
    end
    
    subgraph "Synchronization Points"
        LossReduce["dist.all_reduce()<br/>Loss aggregation"]
        EMAUpdate["Update EMA weights<br/>Only on model.module"]
        GradClip["Gradient clipping<br/>Before optimizer step"]
    end
    
    subgraph "Validation"
        ValidMultiGPU["valid_multi_gpu()<br/>DDP or multiprocessing"]
        BlockBounds["block_bounds()<br/>Split dataset by rank"]
        AllGather["dist.all_gather()<br/>Collect metrics"]
    end
    
    subgraph "Output Management"
        CheckRank0{"dist.get_rank() == 0?"}
        SaveWeights["save_weights()<br/>Only rank 0"]
        WandBLog["wandb.log()<br/>Only rank 0"]
    end
    
    TrainDDP --> MPSpawn
    MPSpawn --> TrainModel
    TrainModel --> InitDDP
    InitDDP --> SetupDDP
    
    TrainAccel --> AccelInit
    AccelInit --> TrainModel
    TrainModel --> InitEnv
    
    TrainSingle --> TrainModel
    
    TrainModel --> TrainEpoch
    TrainEpoch --> ForwardStep
    ForwardStep --> LossReduce
    TrainEpoch --> GradClip
    TrainEpoch --> EMAUpdate
    
    TrainModel --> ValidMultiGPU
    ValidMultiGPU --> BlockBounds
    ValidMultiGPU --> AllGather
    
    TrainEpoch --> CheckRank0
    CheckRank0 -->|Yes| SaveWeights
    CheckRank0 -->|Yes| WandBLog
    
    style TrainModel fill:#f9f9f9
    style InitDDP fill:#f9f9f9
    style LossReduce fill:#f9f9f9
    style ValidMultiGPU fill:#f9f9f9
```

**Distributed Training System Architecture**

This diagram shows how the three entry points (`train_ddp.py`, `train_accelerate.py`, `train.py`) converge on the unified `train_model()` function, which adapts its behavior based on whether DDP is active. The system uses rank-based conditional execution for operations that should only occur once (saving, logging).

**Sources:** [train_ddp.py:14-28](), [train.py:272-476](), [train_accelerate.py:91-377]()

---

## DDP Mode Detection and Initialization

The system uses a unified training function that detects and adapts to DDP mode through the `rank` and `world_size` parameters:

```mermaid
graph TB
    TrainModel["train_model(args, rank=None, world_size=None)"]
    CheckDDP{"world_size is not None?"}
    DDPInit["DDP Mode:<br/>initialize_environment_ddp(rank, world_size, seed)"]
    SingleInit["Single GPU Mode:<br/>initialize_environment(seed)"]
    
    SetupDist["setup_ddp(rank, world_size, seed)<br/>- Set MASTER_ADDR, MASTER_PORT<br/>- Init NCCL/Gloo backend<br/>- torch.cuda.set_device(rank)"]
    
    ModelWrap["Wrap model in DistributedDataParallel:<br/>torch.nn.parallel.DistributedDataParallel(model,<br/>device_ids=[rank],<br/>find_unused_parameters=True)"]
    
    DataParallel["DataParallel or single device<br/>based on device_ids"]
    
    TrainModel --> CheckDDP
    CheckDDP -->|Yes| DDPInit
    CheckDDP -->|No| SingleInit
    
    DDPInit --> SetupDist
    SetupDist --> ModelWrap
    SingleInit --> DataParallel
```

**DDP Mode Detection Flow**

The code path determines DDP mode by checking if `world_size` parameter is provided:

```python
# train.py lines 294-298
ddp = True if world_size else False
if ddp:
    initialize_environment_ddp(rank, world_size, args.seed, args.results_path)
else:
    initialize_environment(args.seed, args.results_path)
```

**Sources:** [train.py:272-340](), [utils/settings.py:500-529](), [utils/settings.py:595-623]()

---

## Process Spawning and Backend Selection

### DDP Process Spawning

The `train_ddp.py` script spawns one process per GPU using PyTorch's multiprocessing:

```mermaid
graph LR
    Main["Main Process<br/>train_ddp.py::train_model_ddp()"]
    GetCount["torch.cuda.device_count()<br/>Detects N GPUs"]
    Spawn["mp.spawn(train_model_single,<br/>args=(world_size, args),<br/>nprocs=world_size)"]
    
    subgraph "Spawned Processes"
        P0["Process 0<br/>Rank 0<br/>GPU 0"]
        P1["Process 1<br/>Rank 1<br/>GPU 1"]
        PN["Process N-1<br/>Rank N-1<br/>GPU N-1"]
    end
    
    Cleanup["cleanup_ddp()<br/>dist.destroy_process_group()"]
    
    Main --> GetCount
    GetCount --> Spawn
    Spawn --> P0
    Spawn --> P1
    Spawn --> PN
    
    P0 --> Cleanup
    P1 --> Cleanup
    PN --> Cleanup
```

**Process Spawning Architecture**

Each spawned process runs `train_model_single()`, which calls the main `train_model()` function with its assigned rank.

### Backend Selection

The `setup_ddp()` function attempts to initialize the NCCL backend (optimized for GPUs) and falls back to Gloo if unavailable:

| Backend | Use Case | Initialization |
|---------|----------|----------------|
| **NCCL** | NVIDIA GPUs, optimal performance | `dist.init_process_group("nccl", rank=rank, world_size=world_size)` |
| **Gloo** | CPU or fallback for GPU | `dist.init_process_group("gloo", rank=rank, world_size=world_size)` |

**Sources:** [train_ddp.py:30-36](), [utils/settings.py:595-623]()

---

## Batch Size and Effective Batch Size Calculation

In DDP mode, the effective batch size differs from single-GPU training:

```mermaid
graph TB
    ConfigBS["config.training.batch_size<br/>(per-GPU batch size)"]
    
    subgraph "Single GPU Mode"
        S1["batch_size = config.batch_size × len(device_ids)"]
        S2["effective_batch_size = batch_size × grad_accum_steps"]
    end
    
    subgraph "DDP Mode"
        D1["batch_size = config.batch_size<br/>(per-GPU, not multiplied)"]
        D2["effective_batch_size = batch_size × grad_accum_steps × world_size"]
    end
    
    ConfigBS --> S1
    ConfigBS --> D1
```

**Batch Size Calculation**

The code adjusts batch size based on mode:

```python
# train.py lines 304-307
if ddp:
    batch_size = config.training.batch_size
else:
    batch_size = config.training.batch_size * len(device_ids)
```

And reports the effective batch size:

```python
# train.py lines 404-412
if world_size:
    batch_size = config.training.batch_size
    ef_batch_size = batch_size * gradient_accumulation_steps * world_size
    num_gpu = world_size
else:
    device_ids = args.device_ids
    batch_size = config.training.batch_size * len(device_ids)
    ef_batch_size = batch_size * gradient_accumulation_steps
    num_gpu = len(device_ids)
```

**Sources:** [train.py:304-412]()

---

## Training Loop Modifications for DDP

### Conditional Printing and Logging

All print statements and WandB logging are guarded to execute only on rank 0:

```python
# train.py lines 72, 199, 309
should_print = not dist.is_initialized() or dist.get_rank() == 0

if should_print:
    print(f'Train epoch: {epoch} Learning rate: {optimizer.param_groups[0]["lr"]}')
    wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1)})
```

### Progress Bar Handling

The tqdm progress bar is only created on rank 0 to avoid duplicate output:

```python
# train.py lines 93-97
if ddp:
    pbar = tqdm(train_loader, dynamic_ncols=True) if dist.get_rank() == 0 else train_loader
else:
    pbar = tqdm(train_loader)
```

### DataLoader Sampler Epoch Setting

In DDP mode, the `DistributedSampler` requires epoch updates for proper shuffling:

```python
# train.py lines 431-432
if ddp:
    train_loader.sampler.set_epoch(epoch)
```

**Sources:** [train.py:72-97](), [train.py:431-432]()

---

## Gradient Synchronization and Loss Reduction

### Loss Aggregation Across Ranks

In DDP mode, the training loss is averaged across all ranks using `dist.all_reduce()`:

```mermaid
graph TB
    subgraph "Each GPU"
        Loss0["GPU 0: loss = 0.234"]
        Loss1["GPU 1: loss = 0.241"]
        Loss2["GPU 2: loss = 0.238"]
    end
    
    AllReduce["dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)<br/>Sums losses across all GPUs"]
    
    Divide["loss_copy /= dist.get_world_size()<br/>Divides by number of GPUs"]
    
    Result["Average loss = 0.238"]
    
    Loss0 --> AllReduce
    Loss1 --> AllReduce
    Loss2 --> AllReduce
    
    AllReduce --> Divide
    Divide --> Result
```

**Loss Reduction Flow**

The loss synchronization code:

```python
# train.py lines 144-156
if ddp:
    with torch.no_grad():
        loss_copy = loss.detach().clone()
        dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)
        loss_copy /= dist.get_world_size()
    if dist.get_rank() == 0:
        li = loss_copy.item() * gradient_accumulation_steps
        all_losses[f'epoch_{epoch}'].append(li)
        loss_val += li
        total += 1
        pbar.set_postfix({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1)})
        wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1), 'i': i})
```

### Automatic Gradient Synchronization

PyTorch's `DistributedDataParallel` wrapper automatically synchronizes gradients during `backward()`. The wrapper is created as:

```python
# train.py lines 332-336
if ddp:
    device = torch.device(f'cuda:{rank}')
    model.to(device)
    model = torch.nn.parallel.DistributedDataParallel(
        model, device_ids=[rank], find_unused_parameters=True)
```

The `find_unused_parameters=True` flag allows models with conditional execution paths.

**Sources:** [train.py:144-164](), [train.py:332-336]()

---

## EMA Weight Updates in DDP Mode

When using Exponential Moving Average (EMA), the system updates the EMA model using the underlying module:

```mermaid
graph TB
    CheckEMA{"ema_model is not None?"}
    CheckDDP{"DDP mode?"}
    UpdateModule["ema_model.update_parameters(model.module)<br/>Use unwrapped model"]
    UpdateDirect["ema_model.update_parameters(model)<br/>Use model directly"]
    
    CheckEMA -->|Yes| CheckDDP
    CheckDDP -->|Yes| UpdateModule
    CheckDDP -->|No| UpdateDirect
```

**EMA Update Logic**

The code distinguishes between wrapped and unwrapped models:

```python
# train.py lines 135-139
if ema_model is not None:
    if ddp:
        ema_model.update_parameters(model.module)
    else:
        ema_model.update_parameters(model)
```

**Sources:** [train.py:135-139](), [train.py:342-347]()

---

## Validation in Distributed Mode

The validation system supports three execution modes depending on the context:

### Validation Mode Selection

```mermaid
graph TB
    ValidEntry["valid_multi_gpu(model, args, config, device_ids)"]
    CheckInit{"dist.is_initialized()?"}
    
    DDPMode["DDP Mode<br/>Use dist.all_gather()"]
    CheckDevices{"len(device_ids) > 1?"}
    
    MPMode["Multiprocessing Mode<br/>Queue-based workers"]
    SingleMode["Single Device Mode<br/>Sequential processing"]
    
    ValidEntry --> CheckInit
    CheckInit -->|Yes| DDPMode
    CheckInit -->|No| CheckDevices
    CheckDevices -->|Yes| MPMode
    CheckDevices -->|No| SingleMode
```

**Validation Mode Selection Logic**

### DDP Validation: Block-Based Dataset Splitting

In DDP mode, the validation dataset is split into contiguous blocks using the `block_bounds()` function:

```python
# valid.py lines 654-691
def block_bounds(num_tracks: int, world_size: int, rank: int) -> Tuple[int, int]:
    """Split dataset into equal contiguous blocks."""
    if num_tracks % world_size != 0:
        raise ValueError(f"n ({num_tracks}) must be divisible by world_size ({world_size})")
    
    chunk = num_tracks // world_size
    start = rank * chunk
    end = start + chunk
    return start, end
```

The DDP validation flow:

1. **Pad dataset** to be divisible by `world_size`
2. **Split using block_bounds** to get `[start, end)` for each rank
3. **Process local subset** on each GPU
4. **Gather results** using `dist.all_gather()`
5. **Aggregate metrics** on rank 0

```python
# valid.py lines 748-799
if ddp_mode:
    rank = dist.get_rank()
    world_size = dist.get_world_size()
    
    # Pad if needed
    pad_needed = (-num_tracks) % world_size
    if pad_needed and num_tracks > 0:
        all_mixtures_path += all_mixtures_path[:pad_needed]
    
    # Split dataset
    start, end = block_bounds(len(all_mixtures_path), world_size, rank)
    per_rank_data = all_mixtures_path[start:end]
    
    # Process local data
    single_metrics = process_audio_files(per_rank_data, model, args, config, device)
    
    # Gather across ranks
    gathered_list = [torch.zeros_like(local_tensor) for _ in range(world_size)]
    dist.all_gather(gathered_list, local_tensor)
```

### Multiprocessing Validation: Queue-Based Distribution

For non-DDP multi-GPU scenarios, validation uses a queue-based approach:

```python
# valid.py lines 590-651
def run_parallel_validation(verbose, all_mixtures_path, config, model, device_ids, args, return_dict):
    queue = torch.multiprocessing.Queue()
    processes = []
    
    # Spawn worker per GPU
    for i, device in enumerate(device_ids):
        p = torch.multiprocessing.Process(
            target=validate_in_subprocess,
            args=(i, queue, all_mixtures_path, model, args, config, device, return_dict)
        )
        p.start()
        processes.append(p)
    
    # Feed queue
    for i, path in enumerate(all_mixtures_path):
        queue.put((i, path))
    
    # Signal completion
    for _ in range(len(device_ids)):
        queue.put((None, None))
    
    # Wait for workers
    for p in processes:
        p.join()
```

**Sources:** [valid.py:654-831](), [valid.py:522-651]()

---

## Checkpoint and Logging Management

### Rank 0 Exclusive Operations

Only rank 0 performs file I/O operations to avoid race conditions and duplicate writes:

| Operation | Conditional Check | Code Location |
|-----------|-------------------|---------------|
| **Checkpoint Saving** | `should_print` | [train.py:227-240]() |
| **WandB Initialization** | `not dist.is_initialized() or dist.get_rank() == 0` | [train.py:309-310]() |
| **WandB Logging** | Inside `should_print` block | [train.py:156, 168]() |
| **Metric Printing** | `should_print` | [train.py:166-168]() |
| **Last Weights Saving** | `should_print` | [train.py:440-441]() |

### Checkpoint Saving Flow

```mermaid
graph TB
    ComputeMetrics["compute_epoch_metrics()"]
    CheckBest{"metric_avg > best_metric?"}
    CheckRank{"should_print?<br/>(rank 0 or non-DDP)"}
    
    SaveBest["save_weights()<br/>Best checkpoint with metrics"]
    SkipSave["Skip checkpoint save<br/>(non-rank-0 process)"]
    
    ComputeMetrics --> CheckBest
    CheckBest -->|Yes| CheckRank
    CheckRank -->|Yes| SaveBest
    CheckRank -->|No| SkipSave
```

**Checkpoint Saving Decision Flow**

The `should_print` variable is used consistently throughout:

```python
# train.py lines 72, 199, 401
should_print = not dist.is_initialized() or dist.get_rank() == 0

# train.py lines 227-240
if should_print:
    print(f'Store weights: {store_path}')
    save_weights(
        store_path=store_path,
        model=model,
        device_ids=device_ids,
        optimizer=optimizer,
        epoch=epoch,
        all_time_all_metrics=all_time_all_metrics,
        all_losses=all_losses,
        best_metric=best_metric,
        args=args,
        scheduler=scheduler
    )
```

**Sources:** [train.py:196-269](), [train.py:440-441]()

---

## Communication Patterns Summary

The system uses several PyTorch distributed communication primitives:

| Operation | Purpose | Code Pattern | Location |
|-----------|---------|--------------|----------|
| **all_reduce** | Aggregate training loss | `dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)` | [train.py:147]() |
| **all_gather** | Collect validation metrics | `dist.all_gather(gathered_list, local_tensor)` | [valid.py:796]() |
| **broadcast** | (Not used explicitly) | N/A | N/A |
| **barrier** | (Implicit in DistributedDataParallel) | N/A | N/A |

**Sources:** [train.py:144-148](), [valid.py:795-796]()

---

## Environment Variables and Configuration

### DDP Environment Setup

The `setup_ddp()` function sets critical environment variables:

```python
# utils/settings.py lines 611-614
os.environ['MASTER_ADDR'] = 'localhost'
os.environ['MASTER_PORT'] = str(seed)  # Uses seed as port
os.environ["USE_LIBUV"] = "0"
```

| Variable | Value | Purpose |
|----------|-------|---------|
| `MASTER_ADDR` | `'localhost'` | Address of rank 0 process (single-node training) |
| `MASTER_PORT` | `str(seed)` | Port for inter-process communication |
| `USE_LIBUV` | `"0"` | Disables libuv backend to avoid issues |

### Device Assignment

Each process is assigned to a specific CUDA device:

```python
# utils/settings.py line 622
torch.cuda.set_device(rank)

# train.py lines 332-333
device = torch.device(f'cuda:{rank}')
model.to(device)
```

**Sources:** [utils/settings.py:595-623](), [train.py:332-336]()

---

## Complete DDP Training Flow

```mermaid
graph TB
    Start["Start: train_ddp.py"]
    GetGPUs["world_size = torch.cuda.device_count()"]
    Spawn["mp.spawn(train_model_single,<br/>args=(world_size, args),<br/>nprocs=world_size)"]
    
    subgraph "Per-Process Execution"
        InitDDP["initialize_environment_ddp(rank, world_size, seed)"]
        SetupDist["setup_ddp(rank, world_size, seed)<br/>- NCCL/Gloo init<br/>- Set CUDA device"]
        LoadModel["get_model_from_config()"]
        WrapDDP["DistributedDataParallel(model,<br/>device_ids=[rank])"]
        PrepData["prepare_data()<br/>DistributedSampler"]
        
        subgraph "Training Loop"
            SetEpoch["sampler.set_epoch(epoch)"]
            TrainEpoch["train_one_epoch()"]
            ForwardBack["Forward + Backward<br/>(auto gradient sync)"]
            ReduceLoss["dist.all_reduce(loss)<br/>Aggregate loss"]
            ValidateEpoch["valid_multi_gpu()<br/>Block-based split"]
            GatherMetrics["dist.all_gather(metrics)"]
        end
        
        CheckRank0{"rank == 0?"}
        SaveCkpt["save_weights()<br/>save_last_weights()"]
        WandBLog["wandb.log()"]
    end
    
    Cleanup["cleanup_ddp()<br/>dist.destroy_process_group()"]
    
    Start --> GetGPUs
    GetGPUs --> Spawn
    Spawn --> InitDDP
    InitDDP --> SetupDist
    SetupDist --> LoadModel
    LoadModel --> WrapDDP
    WrapDDP --> PrepData
    
    PrepData --> SetEpoch
    SetEpoch --> TrainEpoch
    TrainEpoch --> ForwardBack
    ForwardBack --> ReduceLoss
    ReduceLoss --> ValidateEpoch
    ValidateEpoch --> GatherMetrics
    
    GatherMetrics --> CheckRank0
    CheckRank0 -->|Yes| SaveCkpt
    CheckRank0 -->|Yes| WandBLog
    CheckRank0 -->|No| SetEpoch
    SaveCkpt --> SetEpoch
    WandBLog --> SetEpoch
    
    TrainEpoch -->|After all epochs| Cleanup
```

**Complete DDP Training Flow**

This diagram shows the end-to-end execution flow for DDP training, from process spawning through training loops to cleanup.

**Sources:** [train_ddp.py:30-36](), [train.py:272-476](), [utils/settings.py:500-636]()

---

## Error Handling and Cleanup

The DDP training script includes proper error handling to ensure cleanup:

```python
# train_ddp.py lines 30-36
def train_model_ddp(args=None):
    world_size = torch.cuda.device_count()
    try:
        mp.spawn(train_model_single, args=(world_size, args), nprocs=world_size, join=True)
    except Exception as e:
        cleanup_ddp()
        raise e
```

The `cleanup_ddp()` function ensures the process group is properly destroyed:

```python
# utils/settings.py lines 625-635
def cleanup_ddp() -> None:
    """Finalize and clean up a DDP process group."""
    dist.destroy_process_group()
```

**Sources:** [train_ddp.py:30-36](), [utils/settings.py:625-636]()

---

## Key Differences: DDP vs Single-GPU Training

| Aspect | Single GPU Mode | DDP Mode |
|--------|----------------|----------|
| **Model Wrapping** | `DataParallel` or unwrapped | `DistributedDataParallel` |
| **Batch Size** | `config.batch_size × len(device_ids)` | `config.batch_size` per GPU |
| **Data Sampler** | `RandomSampler` | `DistributedSampler` |
| **Loss Aggregation** | Local only | `dist.all_reduce()` across ranks |
| **Validation** | Multiprocessing or single device | Block-based with `all_gather()` |
| **Checkpointing** | Always saved | Only rank 0 saves |
| **Logging** | Always logged | Only rank 0 logs |
| **Progress Bar** | Always shown | Only rank 0 shows |
| **Epoch Sampling** | N/A | `sampler.set_epoch(epoch)` required |

**Sources:** [train.py:42-476]()

---

# Page: DDP Training

# DDP Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



This page documents the PyTorch Distributed Data Parallel (DDP) training implementation for multi-GPU model training. DDP enables efficient data-parallel training by distributing batches across multiple GPUs while synchronizing gradients and model parameters. For single GPU training, see [Core Training System](#4). For Hugging Face Accelerate-based distributed training, see [Accelerate Training](#12.2).

**Sources:** [train_ddp.py:1-41](), [train.py:1-480]()

---

## System Architecture

The DDP training system wraps the core training pipeline ([train.py]()) with multi-process coordination. Each GPU runs an independent process (rank) that trains on a subset of the data, with gradients synchronized after each backward pass.

```mermaid
graph TB
    Entry["train_ddp.py<br/>main entry point"]
    
    GetGPUs["torch.cuda.device_count()<br/>Determine world_size"]
    
    Spawn["torch.multiprocessing.spawn<br/>Create world_size processes"]
    
    Entry --> GetGPUs
    GetGPUs --> Spawn
    
    subgraph "Per-Process Execution"
        direction TB
        Wrapper["train_model_single(rank, world_size, args)<br/>Process wrapper function"]
        InitDDP["initialize_environment_ddp(rank, world_size, seed)<br/>Setup DDP environment"]
        SetupGroup["setup_ddp(rank, world_size, seed)<br/>Initialize process group"]
        TrainCore["train_model(args, rank, world_size)<br/>Core training logic"]
        
        Wrapper --> InitDDP
        InitDDP --> SetupGroup
        SetupGroup --> TrainCore
    end
    
    Spawn -->|"rank=0"| Wrapper
    Spawn -->|"rank=1"| Wrapper
    Spawn -->|"rank=N-1"| Wrapper
    
    Cleanup["cleanup_ddp()<br/>Destroy process group<br/>Exception handling"]
    
    TrainCore --> Cleanup
    
    subgraph "Backend Selection"
        TryNCCL["Try: dist.init_process_group('nccl')<br/>Preferred for NVIDIA GPUs"]
        FallbackGloo["Fallback: dist.init_process_group('gloo')<br/>CPU/cross-platform"]
        
        TryNCCL -->|"NCCL unavailable"| FallbackGloo
    end
    
    SetupGroup --> TryNCCL
```

**Diagram: DDP Process Architecture**

The system spawns one process per GPU, each executing the same training code but on different data partitions. Process coordination happens through PyTorch's distributed primitives.

**Sources:** [train_ddp.py:14-40](), [utils/settings.py:500-623]()

---

## Entry Point and Process Spawning

### Main Entry Function

The `train_model_ddp()` function serves as the DDP training entry point:

```python
# train_ddp.py:30-36
def train_model_ddp(args=None):
    world_size = torch.cuda.device_count()
    try:
        mp.spawn(train_model_single, args=(world_size, args), nprocs=world_size, join=True)
    except Exception as e:
        cleanup_ddp()
        raise e
```

**Process:**
1. Determines `world_size` (number of GPUs) using `torch.cuda.device_count()`
2. Uses `torch.multiprocessing.spawn` to launch `world_size` processes
3. Each process executes `train_model_single` with a unique `rank` (0 to `world_size-1`)
4. Waits for all processes to complete (`join=True`)
5. Cleans up the process group on exception

**Sources:** [train_ddp.py:30-40]()

### Per-Process Wrapper

Each spawned process runs `train_model_single`:

```python
# train_ddp.py:14-27
def train_model_single(rank: int, world_size: int, args=None):
    train_model(args, rank, world_size)
```

This thin wrapper delegates to the shared `train_model()` function in [train.py](), passing rank and world_size to enable DDP-specific behavior.

**Sources:** [train_ddp.py:14-27]()

---

## DDP Initialization

### Environment Setup Flow

```mermaid
graph TB
    Start["train_model(args, rank, world_size)"]
    
    CheckDDP{"world_size<br/>provided?"}
    Start --> CheckDDP
    
    CheckDDP -->|"Yes (DDP mode)"| InitDDP["initialize_environment_ddp<br/>(rank, world_size, seed, results_path)"]
    CheckDDP -->|"No (Single GPU)"| InitSingle["initialize_environment<br/>(seed, results_path)"]
    
    InitDDP --> GenSeed["seed = (seed + time()) % 55535 + 10000<br/>Time-based seed variation"]
    GenSeed --> SetupGroup["setup_ddp(rank, world_size, seed)"]
    
    SetupGroup --> SetEnv["Set environment variables:<br/>MASTER_ADDR='localhost'<br/>MASTER_PORT=str(seed)<br/>USE_LIBUV='0'"]
    
    SetEnv --> TryNCCL["dist.init_process_group('nccl',<br/>rank=rank, world_size=world_size)"]
    
    TryNCCL -->|"Success"| SetDevice["torch.cuda.set_device(rank)"]
    TryNCCL -->|"Exception"| TryGloo["dist.init_process_group('gloo',<br/>rank=rank, world_size=world_size)"]
    
    TryGloo --> PrintWarning["rank 0: Print NCCL unavailable warning"]
    PrintWarning --> SetDevice
    
    SetDevice --> ManualSeed["manual_seed(seed)<br/>Set random seeds"]
    ManualSeed --> SetMultiproc["torch.multiprocessing.set_start_method('spawn')"]
    SetMultiproc --> MakeDir["os.makedirs(results_path)"]
    
    MakeDir --> Continue["Continue to model setup"]
    
    InitSingle --> Continue
```

**Diagram: DDP Initialization Sequence**

**Sources:** [utils/settings.py:500-529](), [utils/settings.py:595-623](), [train.py:294-298]()

### Backend Selection

The system attempts to use **NCCL** (NVIDIA Collective Communications Library) as the preferred backend for GPU communication, with **Gloo** as a fallback:

| Backend | Use Case | Features | Fallback Condition |
|---------|----------|----------|-------------------|
| **NCCL** | NVIDIA GPUs | Optimized for GPU-to-GPU communication, highest performance | Not available on system |
| **Gloo** | CPU, cross-platform | Supports both CPU and GPU, lower performance | NCCL initialization fails |

**Implementation:**
```python
# utils/settings.py:615-620
try:
    dist.init_process_group("nccl", rank=rank, world_size=world_size)
except:
    dist.init_process_group("gloo", rank=rank, world_size=world_size)
    if dist.get_rank() == 0:
        print(f'NCCL are not available. Using "gloo" backend.')
```

**Sources:** [utils/settings.py:595-623]()

### Environment Variables

DDP requires specific environment variables for inter-process communication:

| Variable | Value | Purpose |
|----------|-------|---------|
| `MASTER_ADDR` | `'localhost'` | Hostname of rank 0 process |
| `MASTER_PORT` | `str(seed)` | Port for process communication (seed-derived) |
| `USE_LIBUV` | `'0'` | Disable libuv to prevent compatibility issues |

**Sources:** [utils/settings.py:612-614]()

---

## Model Wrapping and Device Placement

### DDP Model Wrapper

In DDP mode, the model is wrapped with `DistributedDataParallel`:

```mermaid
graph LR
    subgraph "Single GPU Mode"
        ModelSingle["model<br/>(nn.Module)"]
        DeviceSingle["device = 'cuda:0'"]
        InitSingle["initialize_model_and_device<br/>(model, device_ids)"]
        
        ModelSingle --> InitSingle
        InitSingle --> WrapSingle["Optional: nn.DataParallel<br/>(multi-GPU same-process)"]
    end
    
    subgraph "DDP Mode"
        ModelDDP["model<br/>(nn.Module)"]
        DeviceDDP["device = torch.device(f'cuda:{rank}')<br/>Per-process device"]
        ToDev["model.to(device)"]
        WrapDDP["nn.parallel.DistributedDataParallel<br/>(model, device_ids=[rank],<br/>find_unused_parameters=True)"]
        
        ModelDDP --> ToDev
        DeviceDDP --> ToDev
        ToDev --> WrapDDP
    end
```

**Diagram: Model Device Placement**

**Implementation:**
```python
# train.py:332-340
if ddp:
    device = torch.device(f'cuda:{rank}')
    model.to(device)
    model = torch.nn.parallel.DistributedDataParallel(
        model, device_ids=[rank], find_unused_parameters=True
    )
    model_module = model.module
else:
    device, model = initialize_model_and_device(model, args.device_ids)
    model_module = model.module if hasattr(model, 'module') else model
```

**Key Points:**
- Each rank uses a dedicated GPU: `device = torch.device(f'cuda:{rank}')`
- `find_unused_parameters=True` allows models with conditional execution paths
- Access the underlying model via `model.module` for operations like EMA updates

**Sources:** [train.py:332-341]()

---

## Data Loading and Partitioning

### Distributed Sampler

In DDP mode, the dataset must be partitioned across ranks to avoid redundant computation:

```python
# From dataset.py (inferred from train_loader.sampler.set_epoch usage)
# train.py:431-432
if ddp:
    train_loader.sampler.set_epoch(epoch)
```

The `DistributedSampler` automatically:
1. Divides the dataset into `world_size` non-overlapping subsets
2. Assigns each rank a unique subset
3. Shuffles data differently each epoch (when `set_epoch()` is called)

### Batch Size Calculation

Effective batch size differs between single GPU and DDP modes:

| Mode | Batch Size Calculation | Example (config=32, 4 GPUs) |
|------|------------------------|------------------------------|
| **Single GPU** | `batch_size = config.batch_size * len(device_ids)` | 32 × 4 = 128 |
| **DDP** | `batch_size = config.batch_size` (per rank) | 32 (128 total across 4 ranks) |

```python
# train.py:304-307
if ddp:
    batch_size = config.training.batch_size
else:
    batch_size = config.training.batch_size * len(device_ids)
```

**Effective batch size** (for gradient accumulation calculation):
```python
# train.py:404-412
if world_size:
    ef_batch_size = batch_size * gradient_accumulation_steps * world_size
else:
    ef_batch_size = batch_size * gradient_accumulation_steps
```

**Sources:** [train.py:304-307](), [train.py:404-412](), [train.py:431-432]()

---

## Training Loop Synchronization

### Gradient Synchronization

DDP automatically synchronizes gradients during the backward pass. The `DistributedDataParallel` wrapper inserts `all_reduce` hooks to average gradients across all ranks before the optimizer step.

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant R1 as Rank 1
    participant RN as Rank N-1
    
    Note over R0,RN: Forward pass (independent)
    R0->>R0: loss = forward_step(x, y)
    R1->>R1: loss = forward_step(x, y)
    RN->>RN: loss = forward_step(x, y)
    
    Note over R0,RN: Backward pass (automatic gradient sync)
    R0->>R0: scaler.scale(loss).backward()
    R1->>R1: scaler.scale(loss).backward()
    RN->>RN: scaler.scale(loss).backward()
    
    Note over R0,RN: DDP hooks trigger all_reduce on gradients
    R0-->>R1: Gradient communication
    R1-->>RN: Gradient communication
    RN-->>R0: Gradient communication
    
    Note over R0,RN: Optimizer step (synchronized gradients)
    R0->>R0: optimizer.step()
    R1->>R1: optimizer.step()
    RN->>RN: optimizer.step()
```

**Diagram: Gradient Synchronization Flow**

**Sources:** [train.py:123](), [train.py:132-133]()

### Loss Synchronization

For logging purposes, loss values are synchronized across ranks using `all_reduce`:

```python
# train.py:144-156
if ddp:
    with torch.no_grad():
        loss_copy = loss.detach().clone()
        dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)
        loss_copy /= dist.get_world_size()
    if dist.get_rank() == 0:
        li = loss_copy.item() * gradient_accumulation_steps
        all_losses[f'epoch_{epoch}'].append(li)
        loss_val += li
        total += 1
        pbar.set_postfix({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1)})
        wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1), 'i': i})
```

**Process:**
1. Clone the loss tensor to avoid modifying gradients
2. Sum loss values from all ranks (`dist.all_reduce` with `ReduceOp.SUM`)
3. Divide by `world_size` to get the average
4. Only rank 0 logs the synchronized loss

**Sources:** [train.py:144-156]()

### EMA Model Updates

EMA (Exponential Moving Average) model updates in DDP mode must reference the unwrapped module:

```python
# train.py:135-139
if ema_model is not None:
    if ddp:
        ema_model.update_parameters(model.module)
    else:
        ema_model.update_parameters(model)
```

**Sources:** [train.py:135-139]()

---

## Rank-Specific Operations

### Conditional Execution Pattern

Many operations should only execute on rank 0 to avoid redundant I/O or conflicts:

```python
# train.py:71-72, 199
ddp = True if world_size else False
should_print = not dist.is_initialized() or dist.get_rank() == 0
```

### Operations Restricted to Rank 0

| Operation | Code Location | Reason |
|-----------|---------------|--------|
| **Print statements** | [train.py:76-77]() | Avoid duplicate console output |
| **wandb initialization** | [train.py:309-310]() | Single experiment tracking instance |
| **Progress bar** | [train.py:94-97]() | Single tqdm instance |
| **Checkpoint saving** | [train.py:227-240]() | Avoid concurrent file writes |
| **Logging to files** | [train.py:441]() | Single results file |
| **Validation metrics logging** | [train.py:264-268]() | Centralized metric reporting |

**Implementation Pattern:**
```python
# train.py:309-310
if not dist.is_initialized() or dist.get_rank() == 0:
    wandb_init(args, config, batch_size)

# train.py:94-97
if ddp:
    pbar = tqdm(train_loader, dynamic_ncols=True) if dist.get_rank() == 0 else train_loader
else:
    pbar = tqdm(train_loader)

# train.py:227-240
if should_print:
    print(f'Store weights: {store_path}')
    save_weights(...)
```

**Sources:** [train.py:71-72](), [train.py:76-77](), [train.py:94-97](), [train.py:227-240](), [train.py:264-268](), [train.py:309-310]()

---

## Validation in DDP Mode

### Data Partitioning

Validation in DDP mode uses `block_bounds()` to partition the validation dataset:

```python
# valid.py:654-691
def block_bounds(num_tracks: int, world_size: int, rank: int) -> Tuple[int, int]:
    """Split dataset into equal contiguous blocks."""
    if num_tracks % world_size != 0:
        raise ValueError(f"n ({num_tracks}) must be divisible by world_size ({world_size})")
    
    chunk = num_tracks // world_size
    start = rank * chunk
    end = start + chunk
    return start, end
```

**Validation Flow:**

```mermaid
graph TB
    Start["valid_multi_gpu() called"]
    
    CheckDDP{"dist.is_initialized()?"}
    Start --> CheckDDP
    
    CheckDDP -->|"Yes (DDP)"| GetRank["rank = dist.get_rank()<br/>world_size = dist.get_world_size()"]
    CheckDDP -->|"No"| MultiProc["Run multiprocessing validation<br/>or single device"]
    
    GetRank --> PadData["Pad mixture paths<br/>to be divisible by world_size"]
    PadData --> Partition["start, end = block_bounds<br/>(num_tracks, world_size, rank)"]
    Partition --> Slice["per_rank_data = all_mixtures_path[start:end]"]
    
    Slice --> Process["process_audio_files<br/>(per_rank_data, model, ...)"]
    Process --> LocalMetrics["Collect local_metrics<br/>(dict per instrument/metric)"]
    
    LocalMetrics --> AllGather["For each instrument/metric:<br/>dist.all_gather(gathered_list, local_tensor)"]
    
    AllGather --> ConcatResults["Concatenate gathered tensors<br/>Remove padding"]
    
    ConcatResults --> Rank0Check{"rank == 0?"}
    Rank0Check -->|"Yes"| ComputeAvg["compute_metric_avg()<br/>Log and return results"]
    Rank0Check -->|"No"| ReturnNone["return None, None"]
    
    ComputeAvg --> End["End"]
    ReturnNone --> End
    MultiProc --> End
```

**Diagram: DDP Validation Flow**

**Sources:** [valid.py:695-813](), [valid.py:654-691]()

### Metric Gathering

Each rank processes its partition independently, then metrics are gathered using `dist.all_gather`:

```python
# valid.py:779-799
for metric in args.metrics:
    for instr in config.training.instruments:
        all_metrics[metric][instr] = []
        per_instr = local_metrics[metric][instr]
        
        # Convert to tensor
        if len(local_data) == 0:
            local_tensor = torch.zeros(target_len, dtype=torch.float32, device=device)
        else:
            if len(local_data) < target_len:
                local_data = local_data + [0.0] * (target_len - len(local_data))
            local_tensor = torch.tensor(local_data, dtype=torch.float32, device=device)
        
        # Gather from all ranks
        gathered_list = [torch.zeros_like(local_tensor) for _ in range(world_size)]
        dist.all_gather(gathered_list, local_tensor)
        
        # Concatenate and trim padding
        cat_vals = torch.cat(gathered_list).tolist()[:num_tracks]
        all_metrics[metric][instr] = cat_vals
```

Only rank 0 computes and logs the final averaged metrics.

**Sources:** [valid.py:779-799](), [valid.py:801-813]()

---

## Synchronization Points Summary

### Critical Synchronization Operations

```mermaid
graph TD
    subgraph "Training Loop"
        Forward["Forward Pass<br/>(Independent)"]
        Backward["Backward Pass<br/>(Automatic gradient sync via DDP hooks)"]
        OptStep["Optimizer Step<br/>(Independent, synchronized gradients)"]
        LossSync["Loss all_reduce<br/>(Manual, for logging)"]
        EpochEnd["Epoch End<br/>(Sampler set_epoch)"]
    end
    
    subgraph "Validation"
        ValPartition["Data Partitioning<br/>(block_bounds)"]
        ValProcess["Independent Processing<br/>(per rank)"]
        ValGather["Metric all_gather<br/>(Collective communication)"]
    end
    
    subgraph "Checkpointing"
        SaveRank0["Rank 0 Only<br/>(save_weights)"]
    end
    
    Forward --> Backward
    Backward --> OptStep
    OptStep --> LossSync
    LossSync --> Forward
    Forward --> EpochEnd
    EpochEnd --> ValPartition
    ValPartition --> ValProcess
    ValProcess --> ValGather
    ValGather --> SaveRank0
```

**Diagram: Synchronization Points in DDP Training**

| Synchronization Type | Operation | Automatic/Manual | Purpose |
|---------------------|-----------|------------------|---------|
| **Gradient Sync** | DDP hooks call `all_reduce` | Automatic | Average gradients before optimizer step |
| **Loss Logging** | `dist.all_reduce(loss_copy, op=ReduceOp.SUM)` | Manual | Compute average loss for logging |
| **Data Epoch** | `train_loader.sampler.set_epoch(epoch)` | Manual | Shuffle data differently each epoch |
| **Metric Gathering** | `dist.all_gather(gathered_list, local_tensor)` | Manual | Collect validation metrics from all ranks |

**Sources:** [train.py:123](), [train.py:144-156](), [train.py:431-432](), [valid.py:795-796]()

---

## Cleanup and Error Handling

### Process Group Cleanup

The `cleanup_ddp()` function destroys the process group:

```python
# utils/settings.py:625-635
def cleanup_ddp() -> None:
    """Finalize and clean up a DDP process group."""
    dist.destroy_process_group()
```

Called in the exception handler:
```python
# train_ddp.py:32-36
try:
    mp.spawn(train_model_single, args=(world_size, args), nprocs=world_size, join=True)
except Exception as e:
    cleanup_ddp()
    raise e
```

**Sources:** [utils/settings.py:625-635](), [train_ddp.py:32-36]()

---

## Usage Guide

### Command Line Execution

To run DDP training:

```bash
python train_ddp.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer.yaml \
    --data_path /path/to/train/data \
    --valid_path /path/to/valid/data \
    --results_path /path/to/results
```

The script automatically:
1. Detects all available GPUs using `torch.cuda.device_count()`
2. Spawns one process per GPU
3. Distributes training across all processes

### Configuration Differences

No configuration changes are needed between single GPU and DDP training. The same config files work for both modes.

**Batch Size Consideration:**
- Config `batch_size` is **per-rank** in DDP mode
- Total effective batch size = `batch_size × gradient_accumulation_steps × world_size`

Example:
- Config: `batch_size: 8`, `gradient_accumulation_steps: 4`
- 4 GPUs (world_size = 4)
- Effective batch size = 8 × 4 × 4 = 128

**Sources:** [train_ddp.py:30-40](), [train.py:404-412]()

### System Requirements

| Component | Requirement |
|-----------|-------------|
| **GPUs** | 2+ NVIDIA GPUs (same model recommended) |
| **NCCL** | Installed with PyTorch for optimal performance |
| **Memory** | Each GPU needs sufficient VRAM for `batch_size` |
| **Network** | Single-node only (multi-node not supported) |

**Sources:** [train_ddp.py:31](), [utils/settings.py:615-620]()

---

## Implementation Reference Table

| Component | File | Function/Class | Lines |
|-----------|------|----------------|-------|
| **Entry Point** | train_ddp.py | `train_model_ddp()` | 30-36 |
| **Process Wrapper** | train_ddp.py | `train_model_single()` | 14-27 |
| **Core Training** | train.py | `train_model()` | 272-476 |
| **DDP Setup** | utils/settings.py | `setup_ddp()` | 595-623 |
| **Environment Init** | utils/settings.py | `initialize_environment_ddp()` | 500-529 |
| **Cleanup** | utils/settings.py | `cleanup_ddp()` | 625-635 |
| **Loss Sync** | train.py | `train_one_epoch()` (loss sync block) | 144-156 |
| **Model Wrapping** | train.py | `train_model()` (DDP wrapping) | 332-340 |
| **Validation Partition** | valid.py | `block_bounds()` | 654-691 |
| **Validation DDP** | valid.py | `valid_multi_gpu()` (DDP branch) | 746-813 |

**Sources:** All files listed in table

---

# Page: Accelerate Training

# Accelerate Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_accelerate.py](train_accelerate.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)

</details>



This document covers the Hugging Face Accelerate-based training implementation (`train_accelerate.py`), which provides an alternative distributed training approach with automatic mixed precision and simplified multi-GPU coordination. For PyTorch DDP-based distributed training, see [DDP Training](#12.1). For single-GPU training, see [Core Training System](#4).

## Purpose and Scope

The Accelerate training system uses the Hugging Face Accelerate library to abstract away the complexity of distributed training. It handles device placement, gradient synchronization, mixed precision, and multi-process coordination automatically, requiring minimal code changes compared to single-GPU training. This approach is particularly suitable for users who want to leverage multiple GPUs without managing the low-level details of distributed computing.

Sources: [train_accelerate.py:1-381]()

## System Architecture

The following diagram illustrates the core components of the Accelerate training system and their relationships:

```mermaid
graph TB
    subgraph "Entry Point"
        TrainModel["train_model(args)<br/>Line 91"]
    end
    
    subgraph "Accelerate Core"
        Accelerator["Accelerator()<br/>Line 92<br/>Device management<br/>Distributed coordination"]
        Device["accelerator.device<br/>Line 93"]
        NumProc["accelerator.num_processes<br/>Multi-GPU count"]
        MainProc["accelerator.is_main_process<br/>Rank 0 check"]
    end
    
    subgraph "Model & Data Preparation"
        GetModel["get_model_from_config()<br/>Line 122"]
        LoadCheckpoint["load_not_compatible_weights()<br/>Line 173"]
        MSSDataset["MSSDataset<br/>Line 142-149"]
        ValidDataset["MSSValidationDataset<br/>Line 73-88"]
        TrainLoader["DataLoader train_loader<br/>Line 151-157"]
        ValidLoader["DataLoader valid_loader<br/>Line 162-166"]
    end
    
    subgraph "Optimizer & Scheduler"
        OptSelect["Optimizer Selection<br/>Line 184-205<br/>adam, adamw, radam, prodigy<br/>adamw8bit, sgd, rmsprop"]
        Scheduler["ReduceLROnPlateau<br/>Line 216-222<br/>patience + reduce_factor"]
    end
    
    subgraph "Prepare for Distribution"
        AccelPrepare["accelerator.prepare()<br/>Line 234<br/>Wraps model, optimizer<br/>loader, scheduler"]
    end
    
    subgraph "Advanced Features"
        EMA["EMA Model<br/>AveragedModel<br/>Line 237-240<br/>Optional momentum-based<br/>weight averaging"]
        WandB["wandb.init()<br/>Line 133-137<br/>Experiment tracking"]
        MultiSTFT["MultiResolutionSTFTLoss<br/>Line 230-232<br/>Optional auraloss"]
    end
    
    subgraph "Training Loop"
        EpochLoop["Epoch Loop<br/>Line 269-377"]
        BatchLoop["Batch Iteration<br/>Line 276-322"]
        Forward["Model Forward<br/>Line 280-304<br/>Loss computation"]
        Backward["accelerator.backward()<br/>Line 306"]
        GradClip["accelerator.clip_grad_norm_()<br/>Line 308"]
        OptStep["optimizer.step()<br/>Line 310"]
        EMAUpdate["ema_model.update_parameters()<br/>Line 313-314"]
    end
    
    subgraph "Validation"
        ValidFunc["valid(model, valid_loader)<br/>Line 36-70"]
        Demix["demix(config, model, mix)<br/>Line 52"]
        SDRCalc["sdr() metric<br/>Line 63"]
        Gather["accelerator.gather(sdr_list)<br/>Line 245, 340"]
        WaitSync["accelerator.wait_for_everyone()<br/>Line 246, 341, 376"]
    end
    
    subgraph "Checkpointing"
        SaveLast["accelerator.save()<br/>last_*.ckpt<br/>Line 332-335"]
        SaveBest["accelerator.save()<br/>model_*_ep_*_sdr_*.ckpt<br/>Line 363-370"]
        UnwrapModel["accelerator.unwrap_model()<br/>Line 334, 369"]
    end
    
    TrainModel --> Accelerator
    Accelerator --> Device
    Accelerator --> NumProc
    Accelerator --> MainProc
    
    TrainModel --> GetModel
    TrainModel --> MSSDataset
    TrainModel --> ValidDataset
    GetModel --> LoadCheckpoint
    
    MSSDataset --> TrainLoader
    ValidDataset --> ValidLoader
    
    GetModel --> OptSelect
    OptSelect --> Scheduler
    
    GetModel --> AccelPrepare
    TrainLoader --> AccelPrepare
    OptSelect --> AccelPrepare
    Scheduler --> AccelPrepare
    
    AccelPrepare --> EMA
    AccelPrepare --> MultiSTFT
    MainProc --> WandB
    
    AccelPrepare --> EpochLoop
    EpochLoop --> BatchLoop
    BatchLoop --> Forward
    Forward --> Backward
    Backward --> GradClip
    GradClip --> OptStep
    OptStep --> EMAUpdate
    
    EpochLoop --> ValidFunc
    ValidFunc --> Demix
    Demix --> SDRCalc
    SDRCalc --> Gather
    Gather --> WaitSync
    
    WaitSync --> SaveLast
    WaitSync --> SaveBest
    SaveLast --> UnwrapModel
    SaveBest --> UnwrapModel
    
    SaveBest --> Scheduler
```

**Key Components:**
- **Accelerator**: Central coordinator for distributed training, device management, and mixed precision
- **accelerator.prepare()**: Wraps PyTorch objects for distributed execution
- **accelerator.gather()**: Collects tensors from all processes for validation aggregation
- **accelerator.unwrap_model()**: Extracts the underlying model for checkpointing

Sources: [train_accelerate.py:91-377]()

## Accelerator Initialization

The Accelerator object is initialized at the beginning of the training function and provides the primary interface for distributed operations:

```mermaid
graph LR
    Init["Accelerator()<br/>Line 92"] --> Device["accelerator.device<br/>Automatic device<br/>selection"]
    Init --> Process["accelerator.num_processes<br/>GPU count"]
    Init --> MainCheck["accelerator.is_main_process<br/>Rank 0 flag"]
    Init --> Prepare["accelerator.prepare()<br/>Wrap objects"]
    Init --> Gather["accelerator.gather()<br/>Collect tensors"]
    Init --> Wait["accelerator.wait_for_everyone()<br/>Barrier sync"]
    Init --> Backward["accelerator.backward()<br/>Distributed gradients"]
    Init --> Clip["accelerator.clip_grad_norm_()<br/>Gradient clipping"]
    Init --> Save["accelerator.save()<br/>Checkpoint saving"]
    Init --> Unwrap["accelerator.unwrap_model()<br/>Extract model"]
```

The accelerator automatically handles:
- **Device Selection**: Assigns appropriate device (CUDA/CPU/MPS) to each process [train_accelerate.py:93]()
- **Process Counting**: Determines number of available GPUs via `accelerator.num_processes` [train_accelerate.py:140]()
- **Rank Management**: Identifies main process via `accelerator.is_main_process` [train_accelerate.py:133]()

Sources: [train_accelerate.py:92-93]()

## Configuration and Setup

### Argument Parsing

The training function uses standard argument parsing with distributed-aware defaults:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_type` | str | 'mdx23c' | Model architecture identifier |
| `config_path` | str | Required | Path to YAML configuration file |
| `start_check_point` | str | '' | Initial checkpoint for resuming |
| `results_path` | str | Required | Directory for weights and metadata |
| `data_path` | list[str] | Required | Training dataset path(s) |
| `dataset_type` | int | 1 | Dataset organization format (1-7) |
| `valid_path` | list[str] | Required | Validation dataset path(s) |
| `num_workers` | int | 0 | DataLoader worker count |
| `pin_memory` | bool | False | DataLoader memory pinning |
| `seed` | int | 0 | Random seed base |
| `wandb_key` | str | '' | Weights & Biases API key |
| `pre_valid` | bool | False | Run validation before training |

Sources: [train_accelerate.py:95-115]()

### Environment Initialization

The system initializes the training environment with distributed-aware seeding and configuration:

```python
# Seed includes timestamp for process diversity
manual_seed(args.seed + int(time.time()))

# Disable deterministic mode for performance
torch.backends.cudnn.deterministic = False

# Set multiprocessing start method
torch.multiprocessing.set_start_method('spawn')
```

The `num_steps` configuration is adjusted for distributed training by multiplying by the process count [train_accelerate.py:140]().

Sources: [train_accelerate.py:117-140]()

## Model and Data Preparation

### Model Loading

The model is instantiated using the standard factory pattern, with optional checkpoint loading:

```mermaid
graph TD
    Config["get_model_from_config()<br/>Line 122"] --> Model["PyTorch Module"]
    Checkpoint{"start_check_point<br/>provided?<br/>Line 170"}
    Model --> Checkpoint
    Checkpoint -->|Yes| LoadWeights["load_not_compatible_weights()<br/>Line 173<br/>Tolerant loading"]
    Checkpoint -->|No| InitWeights["Random initialization"]
    LoadWeights --> Prepare["accelerator.prepare()<br/>Line 234"]
    InitWeights --> Prepare
```

The checkpoint loading uses `load_not_compatible_weights()` which allows loading weights even when the checkpoint doesn't perfectly match the model architecture [train_accelerate.py:173]().

Sources: [train_accelerate.py:122-177]()

### Dataset and DataLoader Setup

The training and validation datasets are prepared with distributed-aware configurations:

**Training Dataset:**
- Uses `MSSDataset` with metadata caching
- Batch size from configuration
- Shuffle enabled
- Configurable workers and memory pinning

**Validation Dataset:**
- Custom `MSSValidationDataset` class [train_accelerate.py:73-88]()
- Scans for `mixture.wav` files in validation directories
- Returns file paths for on-demand loading
- Batch size of 1 for full-track processing

Both loaders are wrapped via `accelerator.prepare()` for distributed execution [train_accelerate.py:168](), [train_accelerate.py:234]().

Sources: [train_accelerate.py:142-168]()

## Optimizer and Scheduler Configuration

### Optimizer Selection

The system supports seven optimizer types with configuration-based parameter injection:

```mermaid
graph TB
    OptConfig["config.training.optimizer<br/>Line 184"] --> Select{Optimizer Type}
    
    Select -->|adam| Adam["Adam<br/>Line 185"]
    Select -->|adamw| AdamW["AdamW<br/>Line 187"]
    Select -->|radam| RAdam["RAdam<br/>Line 189"]
    Select -->|rmsprop| RMSprop["RMSprop<br/>Line 191"]
    Select -->|prodigy| Prodigy["Prodigy<br/>from prodigyopt<br/>Line 193-196"]
    Select -->|adamw8bit| AdamW8bit["AdamW8bit<br/>from bitsandbytes<br/>Line 198-199"]
    Select -->|sgd| SGD["SGD<br/>Line 201-202"]
    
    OptParams["config.optimizer<br/>dict parameters<br/>Line 179-182"] --> Adam
    OptParams --> AdamW
    OptParams --> RAdam
    OptParams --> RMSprop
    OptParams --> Prodigy
    OptParams --> AdamW8bit
    OptParams --> SGD
```

Optimizer parameters are extracted from `config.optimizer` if present, allowing fine-grained control over learning rate schedules, weight decay, betas, and other hyperparameters [train_accelerate.py:179-182]().

Sources: [train_accelerate.py:179-205]()

### Learning Rate Scheduler

The system uses `ReduceLROnPlateau` scheduler which reduces learning rate when validation SDR plateaus:

| Parameter | Source | Description |
|-----------|--------|-------------|
| Mode | `'max'` | Maximize validation metric |
| Patience | `config.training.patience` | Epochs without improvement before reduction |
| Factor | `config.training.reduce_factor` | LR multiplication factor |

The scheduler is stepped after each validation phase based on average SDR [train_accelerate.py:373]().

Sources: [train_accelerate.py:216-222](), [train_accelerate.py:373]()

## Distributed Preparation Phase

The `accelerator.prepare()` method wraps PyTorch objects for distributed execution:

```mermaid
graph LR
    subgraph "Input Objects"
        Model["model"]
        Optimizer["optimizer"]
        TrainLoader["train_loader"]
        Scheduler["scheduler"]
    end
    
    subgraph "Prepare Process"
        Prepare["accelerator.prepare()<br/>Line 234<br/>Wraps for distribution"]
    end
    
    subgraph "Output Objects"
        WModel["Wrapped model<br/>DistributedDataParallel"]
        WOptimizer["Wrapped optimizer<br/>Gradient sync"]
        WLoader["Wrapped loader<br/>Distributed sampler"]
        WSched["Wrapped scheduler<br/>Sync across processes"]
    end
    
    Model --> Prepare
    Optimizer --> Prepare
    TrainLoader --> Prepare
    Scheduler --> Prepare
    
    Prepare --> WModel
    Prepare --> WOptimizer
    Prepare --> WLoader
    Prepare --> WSched
```

After preparation:
- Model is wrapped with appropriate distributed wrapper (DDP, FSDP, etc.)
- DataLoader uses distributed sampler to partition data
- Optimizer synchronizes gradients across processes
- Scheduler state is coordinated

The validation loader is separately prepared [train_accelerate.py:168]() to enable distributed validation.

Sources: [train_accelerate.py:234]()

## EMA Weight Averaging

Exponential Moving Average (EMA) provides smoothed model weights that often generalize better:

```mermaid
graph TB
    Check{"config.training.ema_momentum<br/>> 0?<br/>Line 237"}
    Check -->|Yes| Create["AveragedModel(model)<br/>Line 239<br/>get_ema_multi_avg_fn()"]
    Check -->|No| NoEMA["ema_model = None"]
    
    Create --> Device["ema_model.to(device)<br/>Line 240"]
    
    Device --> UpdateLoop["Training loop"]
    
    UpdateLoop --> Update["ema_model.update_parameters()<br/>accelerator.unwrap_model()<br/>Line 313-314<br/>After each optimizer step"]
    
    Update --> Valid["Use ema_model for validation<br/>Line 243, 338"]
    
    Valid --> Save["Save ema_model.module.state_dict()<br/>Line 332, 367"]
```

**Key Points:**
- EMA is optional, controlled by `config.training.ema_momentum`
- Uses PyTorch's `AveragedModel` with custom multi-parameter averaging function
- Updated after every optimizer step during training
- Used for both validation and checkpointing when enabled
- Requires unwrapping the accelerator-wrapped model before updating

Sources: [train_accelerate.py:236-240](), [train_accelerate.py:313-314](), [train_accelerate.py:331-332](), [train_accelerate.py:366-367]()

## Training Loop Execution

The main training loop follows a standard structure with distributed coordination:

```mermaid
graph TB
    Start["Start Training<br/>Line 269"] --> EpochLoop["for epoch in range(num_epochs)<br/>Line 269"]
    
    EpochLoop --> SetMode["model.train().to(device)<br/>Line 270"]
    
    SetMode --> BatchLoop["for batch, mixes in train_loader<br/>Line 276"]
    
    BatchLoop --> Forward{Model Type?}
    
    Forward -->|Roformer/Conformer<br/>Mamba| InternalLoss["loss = model(x, y)<br/>Line 282<br/>Loss computed in forward"]
    Forward -->|Other models| ExternalLoss["y_ = model(x)<br/>Line 284<br/>Compute loss externally"]
    
    ExternalLoss --> LossType{Loss Function?}
    LossType -->|MultiSTFT| MultiSTFT["loss_multistft(y1_, y1)<br/>Line 288"]
    LossType -->|MSE| MSE["nn.MSELoss()(y_, y)<br/>Line 295"]
    LossType -->|L1| L1["F.l1_loss(y_, y)<br/>Line 297"]
    LossType -->|Masked| Masked["masked_loss(y_, y)<br/>Line 299-304"]
    
    MultiSTFT --> OptionalExtra["Optional MSE/L1<br/>Line 290-293"]
    OptionalExtra --> Backward
    MSE --> Backward
    L1 --> Backward
    Masked --> Backward
    InternalLoss --> Backward
    
    Backward["accelerator.backward(loss)<br/>Line 306"] --> GradClip{"grad_clip > 0?<br/>Line 307"}
    
    GradClip -->|Yes| Clip["accelerator.clip_grad_norm_()<br/>Line 308"]
    GradClip -->|No| OptStep
    Clip --> OptStep["optimizer.step()<br/>optimizer.zero_grad()<br/>Line 310-311"]
    
    OptStep --> EMACheck{"ema_model<br/>exists?<br/>Line 313"}
    
    EMACheck -->|Yes| EMAUp["ema_model.update_parameters()<br/>Line 314"]
    EMACheck -->|No| Log
    EMAUp --> Log["Log to wandb<br/>Line 320"]
    
    Log --> MoreBatch{More<br/>Batches?}
    MoreBatch -->|Yes| BatchLoop
    MoreBatch -->|No| Valid["Run Validation<br/>Line 338-342"]
    
    Valid --> SaveLast["Save last checkpoint<br/>accelerator.wait_for_everyone()<br/>Line 329-335"]
    
    SaveLast --> CheckBest{"sdr_avg ><br/>best_sdr?<br/>Line 363"}
    
    CheckBest -->|Yes| SaveBest["Save best checkpoint<br/>Line 364-371"]
    CheckBest -->|No| SchedStep
    SaveBest --> SchedStep["scheduler.step(sdr_avg)<br/>Line 373"]
    
    SchedStep --> MoreEpoch{More<br/>Epochs?}
    MoreEpoch -->|Yes| EpochLoop
    MoreEpoch -->|No| End["Training Complete"]
```

**Key Distributed Operations:**
- `accelerator.backward(loss)`: Handles gradient synchronization automatically [train_accelerate.py:306]()
- `accelerator.clip_grad_norm_()`: Clips gradients across all processes [train_accelerate.py:308]()
- `accelerator.is_main_process`: Guards logging and saving operations [train_accelerate.py:319]()
- `accelerator.wait_for_everyone()`: Synchronization barrier before checkpointing [train_accelerate.py:329]()

Sources: [train_accelerate.py:269-377]()

## Loss Function Configuration

The system supports multiple loss configurations based on command-line flags and model architecture:

**Multi-Resolution STFT Loss:**
- Enabled via `--use_multistft_loss` flag
- Uses `auraloss.freq.MultiResolutionSTFTLoss`
- Configuration from `config.loss_multistft` if present
- Can be combined with MSE and L1 losses
- Requires reshaping predictions to flatten channels and instruments [train_accelerate.py:286-293]()

**Standard Loss Functions:**
- MSE Loss: `nn.MSELoss()` [train_accelerate.py:295]()
- L1 Loss: `F.l1_loss()` [train_accelerate.py:297]()
- Masked Loss: `masked_loss()` with quantile-based masking [train_accelerate.py:299-304]()

**Internal Loss Models:**
- Roformer variants, Conformer, and BSMamba2 compute loss internally
- Loss returned directly from `model(x, y)` call [train_accelerate.py:282]()

Sources: [train_accelerate.py:224-304]()

## Validation System

The validation system performs distributed evaluation with result aggregation:

```mermaid
graph TB
    Start["valid(model, valid_loader)<br/>Line 36"] --> SelectModel["Use ema_model if available<br/>Line 243, 338"]
    
    SelectModel --> GetInstr["instruments = prefer_target_instrument()<br/>Line 37"]
    
    GetInstr --> InitSDR["all_sdr = dict()<br/>Per-instrument lists<br/>Line 39-41"]
    
    InitSDR --> FileLoop["for path_list in valid_loader<br/>Line 48"]
    
    FileLoop --> LoadMix["mix, sr = sf.read(path)<br/>Line 50"]
    
    LoadMix --> Demix["res = demix(config, model, mix.T)<br/>Line 52"]
    
    Demix --> InstrLoop["for instr in instruments<br/>Line 53"]
    
    InstrLoop --> LoadGT["Load ground truth stem<br/>Line 55-59"]
    
    LoadGT --> CalcSDR["sdr_val = sdr(references, estimates)<br/>Line 63"]
    
    CalcSDR --> ToDevice["single_val = torch.tensor(sdr_val).to(device)<br/>Line 64"]
    
    ToDevice --> Append["all_sdr[instr].append(single_val)<br/>Line 65"]
    
    Append --> MoreFiles{More Files?}
    MoreFiles -->|Yes| FileLoop
    MoreFiles -->|No| Return["return all_sdr<br/>Line 70"]
    
    Return --> Gather["sdr_list = accelerator.gather(sdr_list)<br/>Line 245, 340<br/>Collect from all processes"]
    
    Gather --> WaitSync["accelerator.wait_for_everyone()<br/>Line 246, 341"]
    
    WaitSync --> Aggregate["torch.cat(sdr_list[instr])<br/>Line 255, 349<br/>Concatenate tensors"]
    
    Aggregate --> Mean["sdr_val = sdr_data[:valid_length].mean()<br/>Line 259, 351<br/>Slice to dataset length"]
```

**Validation Flow:**
1. Each process evaluates a subset of validation files
2. SDR values are stored as tensors on device
3. `accelerator.gather()` collects tensors from all processes
4. Results are concatenated and averaged on main process
5. Dataset length slicing handles duplicate entries from uneven distribution

**"Other" Instrument Handling:**
The validation system has special logic for the "other" instrument. If `config.training.other_fix` is False, it loads the "other" stem directly. Otherwise, it loads vocals and computes other as `mixture - vocals` [train_accelerate.py:54-59]().

Sources: [train_accelerate.py:36-70](), [train_accelerate.py:245-265](), [train_accelerate.py:338-361]()

## Checkpoint Management

The system saves two types of checkpoints with distributed coordination:

### Last Checkpoint

Saved after every epoch, overwriting the previous last checkpoint:

```mermaid
graph LR
    Barrier["accelerator.wait_for_everyone()<br/>Line 329"] --> MainCheck{"accelerator.is_main_process?<br/>Line 330"}
    
    MainCheck -->|Yes| SelectModel{"ema_model<br/>exists?"}
    MainCheck -->|No| Wait["Wait for main process"]
    
    SelectModel -->|Yes| SaveEMA["accelerator.save(<br/>ema_model.module.state_dict(),<br/>last_*.ckpt)<br/>Line 332"]
    SelectModel -->|No| SaveModel["accelerator.save(<br/>accelerator.unwrap_model().state_dict(),<br/>last_*.ckpt)<br/>Line 334-335"]
```

Filename format: `last_{model_type}.ckpt`

Sources: [train_accelerate.py:328-335]()

### Best Checkpoint

Saved only when validation SDR improves:

```mermaid
graph TB
    Compare{"sdr_avg > best_sdr?<br/>Line 363"} -->|Yes| MainCheck{"accelerator.is_main_process?<br/>Line 362"}
    Compare -->|No| SkipSave["Update scheduler only"]
    
    MainCheck -->|Yes| SelectModel{"ema_model exists?"}
    MainCheck -->|No| Wait["Wait for main process"]
    
    SelectModel -->|Yes| SaveEMA["accelerator.save(<br/>ema_model.module.state_dict(),<br/>model_*_ep_*_sdr_*.ckpt)<br/>Line 367"]
    SelectModel -->|No| SaveModel["accelerator.save(<br/>accelerator.unwrap_model().state_dict(),<br/>model_*_ep_*_sdr_*.ckpt)<br/>Line 369-370"]
    
    SaveEMA --> Update["best_sdr = sdr_avg<br/>Line 371"]
    SaveModel --> Update
```

Filename format: `model_{model_type}_ep_{epoch}_sdr_{sdr_avg:.4f}.ckpt`

**Key Points:**
- Only main process saves checkpoints
- `accelerator.unwrap_model()` extracts the underlying model from distributed wrapper
- EMA module requires accessing `ema_model.module.state_dict()` to get raw weights
- Barrier synchronization ensures all processes complete validation before saving

Sources: [train_accelerate.py:362-371]()

## Experiment Tracking with Weights & Biases

WandB integration is initialized on the main process only:

**Initialization Modes:**
1. **Online**: When valid `wandb_key` is provided [train_accelerate.py:134-135]()
2. **Disabled**: When no key or empty key [train_accelerate.py:137]()

**Logged Metrics:**

| Metric | Timing | Source |
|--------|--------|--------|
| `loss` | Per batch | Instantaneous loss × 100 [train_accelerate.py:320]() |
| `avg_loss` | Per batch | Running average loss × 100 [train_accelerate.py:320]() |
| `train_loss` | Per epoch | Average training loss [train_accelerate.py:325]() |
| `{instr}_sdr` | Per epoch | Per-instrument SDR [train_accelerate.py:354]() |
| `sdr_avg` | Per epoch | Average SDR across instruments [train_accelerate.py:360]() |
| `best_sdr` | Per epoch | Best SDR achieved so far [train_accelerate.py:360]() |

All logging is guarded by `accelerator.is_main_process` to prevent duplicate entries [train_accelerate.py:319](), [train_accelerate.py:323]().

Sources: [train_accelerate.py:133-137](), [train_accelerate.py:320](), [train_accelerate.py:325](), [train_accelerate.py:354](), [train_accelerate.py:360]()

## Key Differences from Standard Training

The Accelerate-based training differs from standard single-GPU training in several ways:

**Advantages:**
- **Simplified Multi-GPU**: No manual DDP setup or `torch.multiprocessing.spawn()` required
- **Automatic Device Management**: `accelerator.device` handles device placement
- **Unified API**: Same code works for single-GPU, multi-GPU, and mixed precision
- **Mixed Precision**: Automatic FP16/BF16 support via Accelerate configuration
- **Gradient Accumulation**: Built-in support through Accelerate config

**Code Adaptations Required:**
- Replace `model.to(device)` with `accelerator.device`
- Replace `loss.backward()` with `accelerator.backward(loss)`
- Replace `torch.nn.utils.clip_grad_norm_()` with `accelerator.clip_grad_norm_()`
- Wrap objects with `accelerator.prepare()`
- Use `accelerator.unwrap_model()` for checkpointing
- Use `accelerator.gather()` for distributed result collection
- Use `accelerator.wait_for_everyone()` for synchronization barriers
- Guard rank-specific operations with `accelerator.is_main_process`

**Configuration Adjustments:**
- `num_steps` is multiplied by process count [train_accelerate.py:140]()
- Validation results require length slicing to handle duplicates [train_accelerate.py:259](), [train_accelerate.py:351]()

Sources: [train_accelerate.py:1-381]()

## Usage Example

To train using Accelerate:

```bash
# Single GPU (Accelerate will detect automatically)
python train_accelerate.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --data_path /path/to/train \
    --valid_path /path/to/valid \
    --results_path results/bs_roformer

# Multi-GPU (Accelerate configuration required)
accelerate config  # Configure multi-GPU settings
accelerate launch train_accelerate.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --data_path /path/to/train \
    --valid_path /path/to/valid \
    --results_path results/bs_roformer
```

The `accelerate config` command creates a configuration file specifying the distributed training setup (DDP, FSDP, DeepSpeed, etc.) and mixed precision settings. The `accelerate launch` command automatically handles process spawning and coordination.

Sources: [train_accelerate.py:379-380]()

---

# Page: Advanced Training Features

# Advanced Training Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



This page documents advanced training capabilities that enhance model training beyond the basic training loop. These features improve training stability, reduce memory usage, enable parameter-efficient fine-tuning, and boost inference quality.

For LoRA-based parameter-efficient fine-tuning, see [LoRA Fine-tuning](#13.1). For test-time augmentation strategies during inference, see [Test-Time Augmentation](#13.2). For core training mechanics, see [Core Training System](#4). For distributed training strategies, see [Distributed Training](#12).

---

## Training Enhancement Overview

The system provides multiple advanced training features that can be combined:

| Feature | Purpose | Configuration Key | Default |
|---------|---------|-------------------|---------|
| EMA Weight Averaging | Stabilize training, improve generalization | `training.ema_momentum` | 0 (disabled) |
| Gradient Accumulation | Simulate larger batch sizes | `training.gradient_accumulation_steps` | 1 (disabled) |
| Mixed Precision (AMP) | Reduce memory, accelerate training | `training.use_amp` | True |
| Gradient Clipping | Prevent gradient explosion | `training.grad_clip` | 0 (disabled) |
| Batch Normalization | Normalize inputs during training | `training.normalize` | False |
| Safe Mode | Continue training despite errors | `--safe_mode` flag | False |
| Layer Freezing | Freeze specific parameters | `--freeze_layers` arg | None |

**Sources:** [train.py:42-169](), [utils/settings.py:18-120]()

---

## Advanced Training Flow

The following diagram shows how advanced features integrate into the training loop:

```mermaid
graph TB
    Start["train_one_epoch<br/>(train.py:42)"]
    
    Start --> LoadBatch["Load batch from<br/>train_loader"]
    LoadBatch --> CheckNorm{"`training.normalize?`"}
    
    CheckNorm -->|Yes| NormBatch["normalize_batch()<br/>(model_utils.py:308)"]
    CheckNorm -->|No| CheckSafe
    NormBatch --> CheckSafe{"`args.safe_mode?`"}
    
    CheckSafe -->|Yes| TrySafe["try-except wrapper"]
    CheckSafe -->|No| AMPContext
    TrySafe --> AMPContext["torch.cuda.amp.autocast<br/>(use_amp flag)"]
    
    AMPContext --> Forward["forward_step()<br/>(train.py:30)"]
    Forward --> ScaleLoss["loss /= gradient_accumulation_steps"]
    ScaleLoss --> Backward["scaler.scale(loss).backward()"]
    
    Backward --> CheckAccum{"`(i+1) %<br/>gradient_accumulation_steps<br/>== 0?`"}
    
    CheckAccum -->|Yes| Unscale["scaler.unscale_(optimizer)"]
    CheckAccum -->|No| NextBatch
    
    Unscale --> CheckClip{"`training.grad_clip?`"}
    CheckClip -->|Yes| ClipGrad["nn.utils.clip_grad_norm_<br/>(train.py:130)"]
    CheckClip -->|No| OptStep
    ClipGrad --> OptStep["scaler.step(optimizer)<br/>scaler.update()"]
    
    OptStep --> CheckEMA{"`ema_model<br/>exists?`"}
    CheckEMA -->|Yes| UpdateEMA["ema_model.update_parameters<br/>(train.py:135-139)"]
    CheckEMA -->|No| CheckSched
    UpdateEMA --> CheckSched
    
    CheckSched{"`scheduler.name ==<br/>'linear_scheduler'?`"}
    CheckSched -->|Yes| SchedStep["scheduler.step()"]
    CheckSched -->|No| ZeroGrad
    SchedStep --> ZeroGrad["optimizer.zero_grad()"]
    
    ZeroGrad --> NextBatch
    NextBatch --> MoreBatches{More batches?}
    MoreBatches -->|Yes| LoadBatch
    MoreBatches -->|No| End["End epoch"]
    
    style Start fill:#f9f9f9
    style AMPContext fill:#f9f9f9
    style UpdateEMA fill:#f9f9f9
    style ClipGrad fill:#f9f9f9
```

**Sources:** [train.py:42-169](), [train.py:30-38](), [utils/model_utils.py:308-329]()

---

## Exponential Moving Average (EMA)

EMA maintains a time-averaged version of model weights that often generalizes better than the final trained weights. The averaged model is updated after each optimizer step using exponential decay.

### Configuration

```yaml
training:
  ema_momentum: 0.999  # Common values: 0.999, 0.9999, 0 (disabled)
```

### Implementation

The system uses `torch.optim.swa_utils.AveragedModel` with exponential moving average:

```mermaid
graph LR
    Init["Initialize<br/>AveragedModel<br/>(train.py:343-347)"]
    Update["Update after<br/>optimizer step<br/>(train.py:135-139)"]
    Valid["Use for validation<br/>(train.py:438)"]
    
    Init --> Update
    Update -->|"Every step"| Update
    Update --> Valid
    
    UpdateDetails["ema_model.update_parameters<br/>θ_ema = momentum × θ_ema<br/>+ (1 - momentum) × θ_model"]
    
    Update -.->|Details| UpdateDetails
```

**Key Code Locations:**

- Initialization: [train.py:342-347]()
- Update logic: [train.py:135-139]()
- Validation usage: [train.py:438](), [train.py:350]()

The EMA model is automatically used for validation instead of the base model when enabled. In DDP mode, the update operates on `model.module` rather than the wrapped model.

**Sources:** [train.py:342-347](), [train.py:135-139]()

---

## Gradient Accumulation

Gradient accumulation simulates larger batch sizes by accumulating gradients over multiple mini-batches before performing an optimizer step. This allows training with effective batch sizes larger than GPU memory permits.

### Configuration

```yaml
training:
  batch_size: 8  # Per-GPU batch size
  gradient_accumulation_steps: 4  # Effective batch = 8 × 4 = 32
```

### Effective Batch Size Calculation

| Mode | Formula |
|------|---------|
| Single GPU | `batch_size × gradient_accumulation_steps` |
| Multi-GPU (DDP) | `batch_size × gradient_accumulation_steps × world_size` |
| DataParallel | `(batch_size × num_gpus) × gradient_accumulation_steps` |

**Implementation Details:**

```mermaid
graph TB
    BatchLoop["Batch iteration i"]
    Forward["Forward pass"]
    Scale["loss /= gradient_accumulation_steps<br/>(train.py:122)"]
    Backward["scaler.scale(loss).backward()<br/>(train.py:123)"]
    
    CheckStep{"`(i+1) %<br/>gradient_accumulation_steps<br/>== 0<br/>OR<br/>last batch?`"}
    
    OptUpdate["Unscale + clip + step<br/>(train.py:127-133)"]
    ZeroGrad["optimizer.zero_grad()<br/>(train.py:143)"]
    
    NextIter["Next batch"]
    
    BatchLoop --> Forward
    Forward --> Scale
    Scale --> Backward
    Backward --> CheckStep
    CheckStep -->|Yes| OptUpdate
    CheckStep -->|No| NextIter
    OptUpdate --> ZeroGrad
    ZeroGrad --> NextIter
```

Gradients accumulate in `.grad` attributes over multiple backward passes. The loss is divided by `gradient_accumulation_steps` so that accumulated gradients have the correct magnitude equivalent to a single large batch.

**Sources:** [train.py:122-143](), [train.py:359]()

---

## Mixed Precision Training (AMP)

Automatic Mixed Precision uses FP16 for faster computation and reduced memory usage while maintaining FP32 for numerical stability where needed.

### Configuration

```yaml
training:
  use_amp: true  # Enable AMP (default: true)
```

### Implementation

The system uses PyTorch's native AMP with `GradScaler`:

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `autocast` context | Enable FP16 ops in forward/backward | [train.py:114](), [train.py:120]() |
| `GradScaler` | Scale gradients to prevent underflow | [train.py:393]() |
| `scaler.scale()` | Scale loss before backward | [train.py:123]() |
| `scaler.unscale_()` | Unscale before gradient clipping | [train.py:127]() |
| `scaler.step()` | Perform optimizer step | [train.py:132]() |
| `scaler.update()` | Update scaler state | [train.py:133]() |

**AMP Workflow:**

```mermaid
sequenceDiagram
    participant Model
    participant Scaler as GradScaler
    participant Optimizer
    
    Note over Model: torch.cuda.amp.autocast(enabled=use_amp)
    Model->>Model: Forward pass (FP16 ops)
    Model->>Model: Compute loss
    
    Model->>Scaler: scaler.scale(loss)
    Scaler->>Scaler: loss *= scale_factor
    Scaler->>Model: .backward()
    
    Note over Model: Gradients in FP16/FP32
    
    Scaler->>Optimizer: scaler.unscale_(optimizer)
    Note over Optimizer: Gradients now in FP32
    
    Optimizer->>Optimizer: Gradient clipping (if enabled)
    
    Scaler->>Optimizer: scaler.step(optimizer)
    Note over Optimizer: Check for infs/nans<br/>Skip step if found
    
    Scaler->>Scaler: scaler.update()
    Note over Scaler: Update scale_factor
```

AMP is also used during inference/validation when configured: [utils/model_utils.py:85-87]()

**Sources:** [train.py:302](), [train.py:114-133](), [train.py:393]()

---

## Gradient Clipping

Gradient clipping prevents gradient explosion by limiting the norm of gradients before optimizer steps.

### Configuration

```yaml
training:
  grad_clip: 5.0  # Maximum gradient norm (0 = disabled)
```

### Implementation

```python
# train.py:129-130
if config.training.grad_clip:
    nn.utils.clip_grad_norm_(model.parameters(), config.training.grad_clip)
```

Clipping occurs after gradient unscaling (in AMP) but before the optimizer step. The L2 norm of all gradients is computed; if it exceeds `grad_clip`, all gradients are scaled down proportionally.

**Typical Values:**

| Task | Recommended Value |
|------|-------------------|
| Stable training | 0 (disabled) |
| RNNs / Transformers | 1.0 - 5.0 |
| Aggressive clipping | 0.5 - 1.0 |

**Sources:** [train.py:129-130]()

---

## Batch Normalization

Batch normalization normalizes input mixtures and target stems using mean and standard deviation, which can improve training stability.

### Configuration

```yaml
training:
  normalize: false  # Enable batch normalization
```

### Implementation

```python
# train.py:110-111
if normalize:
    x, y = normalize_batch(x, y)
```

The `normalize_batch` function ([utils/model_utils.py:308-329]()) computes statistics from the input mixture `x` and applies them to both input and target:

```python
mean = x.mean()
std = x.std()
if std != 0:
    x = (x - mean) / std
    y = (y - mean) / std
```

This ensures consistent scaling between mixture and target stems during training. The normalization is temporary (not persisted for inference).

**Sources:** [train.py:83](), [train.py:110-111](), [utils/model_utils.py:308-329]()

---

## Safe Mode Training

Safe mode wraps the forward pass in a try-except block to continue training even if individual batches cause errors (e.g., NaN losses, OOM).

### Usage

```bash
python train.py --config_path CONFIG --safe_mode
```

### Implementation

```python
# train.py:112-118
if safe_mode:
    try:
        with torch.cuda.amp.autocast(enabled=use_amp):
            loss = forward_step(...)
    except Exception as e:
        print(f'Error: {e}')
        continue
```

When an error occurs:
- The batch is skipped
- Training continues with the next batch
- No gradient update or optimizer step occurs
- The error is logged to stdout

This is useful for:
- Training on potentially corrupted datasets
- Debugging training instability
- Recovering from transient GPU errors

**Sources:** [train.py:112-118](), [train.py:399](), [utils/settings.py:50-51]()

---

## Layer Freezing

Layer freezing allows training only a subset of model parameters by setting `requires_grad=False` on specified layers.

### Usage

```bash
python train.py --config_path CONFIG --freeze_layers layer1 encoder.layer2
```

The `--freeze_layers` argument accepts multiple prefix strings. Any parameter whose name starts with one of these prefixes will be frozen.

### Implementation

```python
# train.py:319-330
if args.freeze_layers is not None:
    freeze_layers = []
    train_layers = []
    for name, param in model.named_parameters():
        if any(name.startswith(prefix) for prefix in args.freeze_layers):
            freeze_layers.append(name)
            print('Freezing layer:', name)
            param.requires_grad = False
        else:
            train_layers.append(name)
    print('Trainable layers: {}'.format(len(train_layers)))
    print('Frozen layers: {}'.format(len(freeze_layers)))
```

**Example Freezing Strategies:**

| Strategy | Freeze Prefixes | Use Case |
|----------|----------------|----------|
| Fine-tune head only | `encoder`, `transformer` | Transfer learning |
| Freeze encoder | `encoder` | Fast adaptation |
| Freeze early layers | `layer.0`, `layer.1` | Feature extraction |

The number of trainable and frozen parameters is logged at training start.

**Sources:** [train.py:319-330](), [utils/settings.py:101-103]()

---

## Configuration Example

Complete configuration example combining all advanced features:

```yaml
audio:
  chunk_size: 485100
  sample_rate: 44100

training:
  # Basic training
  batch_size: 4
  lr: 0.0001
  num_epochs: 1000
  optimizer: adamw
  
  # Advanced features
  use_amp: true
  grad_clip: 5.0
  normalize: false
  gradient_accumulation_steps: 4
  ema_momentum: 0.999
  
  # Scheduler
  scheduler: ReduceLROnPlateau
  patience: 20
  reduce_factor: 0.95

# Optional: LoRA configuration (see page 13.1)
lora:
  r: 8
  lora_alpha: 16
```

**Sources:** [train.py:272-476](), [utils/settings.py:18-120]()

---

## Feature Interaction Matrix

| Feature | Compatible With | Considerations |
|---------|----------------|----------------|
| EMA | All | Works seamlessly with all features |
| Gradient Accumulation | All | Adjust effective batch size accordingly |
| AMP | All | May cause numerical instability with very small losses |
| Gradient Clipping | AMP | Must unscale gradients before clipping |
| Batch Normalization | All | Training-only normalization, not applied at inference |
| Safe Mode | All | May hide underlying issues; use for debugging |
| Layer Freezing | LoRA | Can freeze base model, train only adapters |
| LoRA | All | Parameter-efficient; see page [#13.1]() |
| TTA | N/A | Inference-only; see page [#13.2]() |

**Sources:** [train.py:1-480]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)

</details>



## Purpose and Scope

This page documents the Low-Rank Adaptation (LoRA) fine-tuning capabilities in the Music Source Separation Training system. LoRA enables parameter-efficient fine-tuning by training only a small number of additional low-rank matrices while keeping the original model weights frozen. This approach significantly reduces memory requirements and training time compared to full model fine-tuning.

For general training procedures, see [Core Training System](#4). For checkpoint management details, see [Checkpoint Management](#10.1). For distributed training with LoRA, see [DDP Training](#12.1) and [Accelerate Training](#12.2).

---

## Overview

The system provides two distinct LoRA implementations, allowing users to choose based on their requirements and existing tooling:

1. **loralib**: A manual LoRA binding approach that replaces `nn.Linear` layers with `lora.Linear` layers from the `loralib` library
2. **peft**: Integration with Hugging Face's Parameter-Efficient Fine-Tuning (PEFT) library using `PeftModel`

Both implementations support the full training, validation, and inference pipeline with minimal modifications to the existing codebase.

**Sources:** [utils/model_utils.py:531-548](), [utils/settings.py:83-86]()

---

## LoRA Implementation Comparison

### Implementation Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        TrainArgs["--train_lora_peft or<br/>--train_lora_loralib<br/>Command-line flags"]
    end
    
    subgraph "get_lora Function"
        GetLora["get_lora(args, config, model)<br/>utils/model_utils.py:531"]
        CheckLoralib{"args.train_lora_loralib?"}
        CheckPeft{"args.train_lora_peft?"}
    end
    
    subgraph "loralib Implementation"
        BindLora["bind_lora_to_model(config, model)<br/>utils/model_utils.py:610"]
        ReplaceLinear["Replace nn.Linear with<br/>lora.Linear layers"]
        MarkTrainable["lora.mark_only_lora_as_trainable(model)<br/>Freeze base weights"]
    end
    
    subgraph "peft Implementation"
        HasCheckpoint{"args.lora_checkpoint_peft?"}
        LoadPeft["PeftModel.from_pretrained(model, path)<br/>Load existing adapter"]
        CreatePeft["LoraConfig + get_peft_model(model, config)<br/>Create new adapter"]
        MarkLora["Mark lora parameters<br/>requires_grad=True"]
    end
    
    subgraph "Result"
        LoraModel["Model with LoRA adapters<br/>Only adapters trainable"]
    end
    
    TrainArgs --> GetLora
    GetLora --> CheckLoralib
    GetLora --> CheckPeft
    
    CheckLoralib -->|"Yes"| BindLora
    BindLora --> ReplaceLinear
    ReplaceLinear --> MarkTrainable
    MarkTrainable --> LoraModel
    
    CheckPeft -->|"Yes"| HasCheckpoint
    HasCheckpoint -->|"Yes"| LoadPeft
    HasCheckpoint -->|"No"| CreatePeft
    LoadPeft --> MarkLora
    CreatePeft --> MarkLora
    MarkLora --> LoraModel
```

**Diagram: LoRA Implementation Selection and Initialization Flow**

**Sources:** [utils/model_utils.py:531-548](), [utils/model_utils.py:610-667]()

### Key Differences

| Aspect | loralib | peft |
|--------|---------|------|
| **Layer Replacement** | Manual replacement of all `nn.Linear` layers | Automatic wrapper via `get_peft_model()` |
| **Configuration Source** | `config['lora']` dictionary | `LoraConfig` object from `config['lora']` |
| **Checkpoint Format** | Standard PyTorch state dict with LoRA parameters | PEFT-specific adapter directory structure |
| **Trainability Marking** | `lora.mark_only_lora_as_trainable()` | Manual `requires_grad=True` for lora parameters |
| **State Dict Function** | `lora.lora_state_dict(model)` for saving | `model.save_pretrained(path)` for saving |
| **Loading Mechanism** | `load_lora_weights()` with `strict=False` | `PeftModel.from_pretrained()` |

**Sources:** [utils/model_utils.py:531-548](), [utils/model_utils.py:787-790]()

---

## Configuration

### Command-Line Arguments

LoRA training is enabled through command-line flags available in training, validation, and inference modes:

```bash
# Training with loralib
python train.py --config_path configs/model.yaml \
    --train_lora_loralib \
    --lora_checkpoint_loralib path/to/lora_weights.ckpt

# Training with peft
python train.py --config_path configs/model.yaml \
    --train_lora_peft \
    --lora_checkpoint_peft path/to/lora_adapter/

# Inference with loralib
python inference.py --config_path configs/model.yaml \
    --start_check_point model.ckpt \
    --lora_checkpoint_loralib lora_weights.ckpt
```

**Argument Definitions:**

- `--train_lora_loralib`: Enable LoRA training using loralib implementation
- `--train_lora_peft`: Enable LoRA training using PEFT implementation  
- `--lora_checkpoint_loralib`: Path to loralib LoRA checkpoint file (`.ckpt`)
- `--lora_checkpoint_peft`: Path to PEFT LoRA adapter directory

**Sources:** [utils/settings.py:83-86](), [utils/settings.py:162-163](), [utils/settings.py:216-219]()

### LoRA Configuration Parameters

LoRA parameters are specified in the YAML configuration file under the `lora` section. The exact parameters depend on the implementation:

#### loralib Configuration

For loralib, the configuration is passed directly to `lora.Linear()`:

```yaml
lora:
  r: 8                    # Rank of LoRA matrices
  lora_alpha: 16          # Scaling factor
  lora_dropout: 0.1       # Dropout probability
  # Other loralib-specific parameters
```

#### peft Configuration  

For peft, the configuration is passed to `LoraConfig()`:

```yaml
lora:
  r: 8                    # Rank of LoRA matrices
  lora_alpha: 16          # Alpha parameter for scaling
  lora_dropout: 0.1       # Dropout probability
  target_modules: ["q", "v"]  # Modules to apply LoRA to
  # Other peft LoraConfig parameters
```

**Sources:** [utils/model_utils.py:543-546](), [utils/model_utils.py:653]()

---

## Training Workflow

### LoRA Integration in Training Pipeline

```mermaid
flowchart TD
    Start["Training Start<br/>train.py or train_ddp.py"] --> ParseArgs["parse_args_train(dict_args)<br/>utils/settings.py:18"]
    ParseArgs --> GetModel["get_model_from_config(model_type, config_path)<br/>utils/settings.py:274"]
    
    GetModel --> LoadCheckpoint{"start_check_point<br/>provided?"}
    LoadCheckpoint -->|"Yes"| LoadWeights["load_start_checkpoint(args, model, old_model)<br/>utils/model_utils.py:551"]
    LoadCheckpoint -->|"No"| CheckLora
    
    LoadWeights --> CheckLora{"train_lora_peft or<br/>train_lora_loralib?"}
    
    CheckLora -->|"Yes"| GetLora["get_lora(args, config, model)<br/>utils/model_utils.py:531"]
    CheckLora -->|"No"| PrepareData["prepare_data()<br/>Continue standard training"]
    
    GetLora --> ApplyLora["Apply LoRA implementation<br/>(loralib or peft)"]
    ApplyLora --> FreezeBase["Freeze base model weights<br/>Mark only LoRA as trainable"]
    
    FreezeBase --> PrepareData
    PrepareData --> TrainLoop["Training Loop<br/>Only LoRA params updated"]
    
    TrainLoop --> SaveCheck["save_weights() or save_last_weights()<br/>utils/model_utils.py:739, 805"]
    
    SaveCheck --> CheckLoralibSave{"train_lora_loralib?"}
    SaveCheck --> CheckPeftSave{"train_lora_peft?"}
    
    CheckLoralibSave -->|"Yes"| SaveLoralib["checkpoint['model_state_dict'] =<br/>lora.lora_state_dict(model)"]
    CheckPeftSave -->|"Yes"| SavePeft["model.save_pretrained(store_path + '_lora_')"]
    CheckLoralibSave -->|"No"| SaveStandard["Save full model state_dict"]
    CheckPeftSave -->|"No"| SaveStandard
```

**Diagram: LoRA Training Workflow Integration**

**Sources:** [utils/model_utils.py:531-548](), [utils/model_utils.py:551-608](), [utils/model_utils.py:739-803]()

### loralib Layer Replacement

The `bind_lora_to_model()` function performs the following steps:

1. **Layer Discovery**: Iterates through all modules using `model.named_modules()`
2. **Linear Layer Detection**: Identifies `isinstance(module, nn.Linear)` layers
3. **Layer Replacement**: Replaces each `nn.Linear` with `lora.Linear` while preserving:
   - `in_features` and `out_features` dimensions
   - Bias configuration
   - Layer hierarchy and naming
4. **Trainability Configuration**: Calls `lora.mark_only_lora_as_trainable(model)` to freeze base weights

```python
# Example replacement logic (simplified)
# From utils/model_utils.py:646-655
setattr(
    parent_module,
    layer_name,
    lora.Linear(
        in_features=module.in_features,
        out_features=module.out_features,
        bias=module.bias is not None,
        **config['lora']  # r, lora_alpha, lora_dropout, etc.
    )
)
```

**Sources:** [utils/model_utils.py:610-667]()

### Parameter Efficiency

When LoRA is enabled, only the low-rank adaptation matrices are trainable. The system reports this via `log_model_info()`:

- **Total parameters**: All model parameters (base + LoRA)
- **Trainable parameters**: Only LoRA adapter parameters
- **Non-trainable parameters**: Frozen base model weights

This typically reduces trainable parameters by 90-99% compared to full fine-tuning.

**Sources:** [utils/model_utils.py:670-737]()

---

## Checkpoint Management

### Loading LoRA Checkpoints

```mermaid
graph TB
    subgraph "Checkpoint Loading Entry"
        LoadStart["load_start_checkpoint(args, model, old_model, type_)<br/>utils/model_utils.py:551"]
    end
    
    subgraph "Base Model Loading"
        LoadType{"type_ == 'train'?"}
        TolerantLoad["load_not_compatible_weights(model, old_model)<br/>Tolerant weight loading"]
        StrictLoad["model.load_state_dict(old_model)<br/>Strict loading"]
    end
    
    subgraph "LoRA Weight Loading"
        CheckLoraPath{"args.lora_checkpoint_loralib?"}
        LoadLoraFunc["load_lora_weights(model, path)<br/>utils/model_utils.py:507"]
        LoadStateDict["model.load_state_dict(lora_state_dict, strict=False)<br/>Non-strict loading"]
    end
    
    subgraph "Result"
        FinalModel["Model with base weights<br/>+ LoRA adapters loaded"]
    end
    
    LoadStart --> LoadType
    LoadType -->|"Yes"| TolerantLoad
    LoadType -->|"No"| StrictLoad
    
    TolerantLoad --> CheckLoraPath
    StrictLoad --> CheckLoraPath
    
    CheckLoraPath -->|"Yes"| LoadLoraFunc
    CheckLoraPath -->|"No"| FinalModel
    
    LoadLoraFunc --> LoadStateDict
    LoadStateDict --> FinalModel
```

**Diagram: LoRA Checkpoint Loading Flow**

**Sources:** [utils/model_utils.py:551-608](), [utils/model_utils.py:507-528]()

### Saving LoRA Checkpoints

The `save_weights()` and `save_last_weights()` functions handle LoRA checkpoint saving with implementation-specific logic:

#### loralib Saving

```python
# From utils/model_utils.py:789-790
elif args.train_lora_loralib:
    checkpoint["model_state_dict"] = lora.lora_state_dict(model)
```

The `lora.lora_state_dict()` function extracts only the LoRA adapter parameters (A and B matrices), significantly reducing checkpoint size.

#### peft Saving

```python
# From utils/model_utils.py:787-788
if args.train_lora_peft:
    model.save_pretrained(store_path + '_lora_')
```

The `save_pretrained()` method creates a directory structure with:
- `adapter_config.json`: LoRA configuration
- `adapter_model.bin`: LoRA adapter weights

**Sources:** [utils/model_utils.py:739-803](), [utils/model_utils.py:805-852]()

### Checkpoint Structure Comparison

| Component | loralib | peft |
|-----------|---------|------|
| **Format** | Single `.ckpt` file | Directory with multiple files |
| **Model Weights** | `lora.lora_state_dict(model)` | `adapter_model.bin` |
| **Configuration** | Embedded in checkpoint dict | Separate `adapter_config.json` |
| **Optimizer State** | Standard `optimizer.state_dict()` | Standard `optimizer.state_dict()` |
| **Scheduler State** | Standard `scheduler.state_dict()` | Standard `scheduler.state_dict()` |
| **Metadata** | epoch, best_metric, all_metrics, all_losses | epoch, best_metric, all_metrics, all_losses |

**Sources:** [utils/model_utils.py:775-803]()

---

## Inference and Validation

### LoRA in Inference Pipeline

Both validation and inference scripts support LoRA through the same checkpoint loading mechanism:

```mermaid
graph LR
    subgraph "Inference/Validation Entry"
        InferArgs["parse_args_inference() or<br/>parse_args_valid()<br/>utils/settings.py:177, 123"]
    end
    
    subgraph "Model Loading"
        GetModel["get_model_from_config(model_type, config)<br/>Load base model"]
        LoadBase["load_start_checkpoint(args, model, old_model, 'valid')<br/>Load base weights"]
        CheckLora{"lora_checkpoint_loralib<br/>or lora_checkpoint_peft?"}
    end
    
    subgraph "LoRA Loading"
        LoadLoraInfer["For loralib:<br/>load_lora_weights(model, path)<br/><br/>For peft:<br/>PeftModel.from_pretrained()"]
    end
    
    subgraph "Processing"
        Demix["demix(config, model, mix, device, model_type)<br/>utils/model_utils.py:18<br/>Chunk-based inference"]
    end
    
    InferArgs --> GetModel
    GetModel --> LoadBase
    LoadBase --> CheckLora
    CheckLora -->|"Yes"| LoadLoraInfer
    CheckLora -->|"No"| Demix
    LoadLoraInfer --> Demix
```

**Diagram: LoRA Integration in Inference/Validation**

**Sources:** [utils/settings.py:123-174](), [utils/settings.py:177-229](), [utils/model_utils.py:551-608]()

### Using LoRA Models for Inference

```bash
# Inference with loralib LoRA checkpoint
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config.yaml \
    --start_check_point pretrained_base_model.ckpt \
    --lora_checkpoint_loralib fine_tuned_lora.ckpt \
    --input_folder input_audio/ \
    --store_dir output/

# Validation with peft LoRA adapter
python valid.py \
    --model_type bs_roformer \
    --config_path configs/config.yaml \
    --start_check_point pretrained_base_model.ckpt \
    --lora_checkpoint_peft lora_adapter_directory/ \
    --valid_path validation_data/
```

The inference process using `demix()` is identical for LoRA and non-LoRA models once weights are loaded.

**Sources:** [utils/model_utils.py:18-168](), [utils/model_utils.py:604-607]()

---

## Implementation Details

### Layer Replacement Statistics

The `bind_lora_to_model()` function tracks and reports the number of layers replaced:

```python
# From utils/model_utils.py:630-665
replaced_layers = 0  # Counter for replaced layers

for name, module in model.named_modules():
    if isinstance(module, nn.Linear):
        # Replace with lora.Linear
        replaced_layers += 1

if replaced_layers == 0:
    print("Warning: No layers were replaced. Check the model structure.")
else:
    print(f"Number of layers replaced with LoRA: {replaced_layers}")
```

This diagnostic output helps verify that LoRA is correctly applied to the model architecture.

**Sources:** [utils/model_utils.py:610-667]()

### Non-Strict Loading Strategy

The `load_lora_weights()` function uses `strict=False` when loading LoRA parameters:

```python
# From utils/model_utils.py:527-528
lora_state_dict = torch.load(lora_path, map_location=device)
model.load_state_dict(lora_state_dict, strict=False)
```

This allows loading only the LoRA adapter parameters without requiring a perfect match with the full model state dict. Missing keys (base model parameters) and extra keys (removed layers) are ignored.

**Sources:** [utils/model_utils.py:507-528]()

### Distributed Training Compatibility

LoRA fine-tuning is fully compatible with distributed training modes:

- **DDP Training**: Works with `train_ddp.py` - each process has its own LoRA adapters
- **Accelerate Training**: Works with `train_accelerate.py` - Accelerate handles adapter distribution
- **Multi-GPU DataParallel**: Works with standard `train.py` using multiple `device_ids`

The checkpoint saving logic in `save_weights()` handles DDP by checking `dist.is_initialized()` and saving only on rank 0.

**Sources:** [utils/model_utils.py:792-798](), [utils/model_utils.py:800-802](), [train_ddp.py:1-41]()

---

## Best Practices

### Choosing Between loralib and peft

**Use loralib when:**
- You need maximum control over which layers receive LoRA adapters
- You're working with custom model architectures not well-supported by PEFT
- You prefer simpler checkpoint management (single `.ckpt` file)

**Use peft when:**
- You want standard PEFT library compatibility for sharing models
- You need advanced LoRA variants (LoRA+, AdaLoRA, QLoRA, etc.)
- You're already using other PEFT-based tools in your workflow

**Sources:** [utils/model_utils.py:531-548]()

### LoRA Rank Selection

The rank `r` parameter in the LoRA configuration controls the capacity of the adapters:

- **Low rank (r=4-8)**: Minimal parameters, faster training, suitable for small adaptations
- **Medium rank (r=16-32)**: Balanced capacity, good for moderate fine-tuning tasks
- **High rank (r=64-128)**: Higher capacity, approaching full fine-tuning behavior

Typical configurations use `r=8` or `r=16` with `lora_alpha=16` or `lora_alpha=32`.

### Freezing Specific Layers

While LoRA freezes all non-adapter parameters by default, you can combine LoRA with the `--freeze_layers` argument to additionally freeze specific adapter layers if needed:

```bash
python train.py \
    --train_lora_loralib \
    --freeze_layers encoder.layer1 decoder.layer2
```

**Sources:** [utils/settings.py:101-103]()

---

# Page: Test-Time Augmentation

# Test-Time Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/metrics.py](utils/metrics.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



## Purpose and Scope

Test-Time Augmentation (TTA) is an inference-time technique that improves source separation quality by processing multiple augmented versions of the input mixture and averaging their predictions. This document covers the TTA implementation in the inference pipeline, the specific augmentations applied, and their mathematical basis.

For information about the broader inference system and chunk-based processing, see [Inference System](#6). For training-time augmentations applied during model learning, see [Data Augmentation](#7.2).

Sources: [inference.py:119-127](), [utils/model_utils.py:332-376]()

---

## Overview

Test-Time Augmentation in this system applies two symmetric transformations to the input mixture:

1. **Channel Reversal**: Swapping left and right audio channels
2. **Polarity Inversion**: Negating the audio signal

Each augmented version is processed through the separation model, the outputs are transformed back to the original domain, and all predictions are averaged. This ensemble approach reduces artifacts and improves separation consistency without requiring model retraining.

Sources: [utils/model_utils.py:360-370]()

---

## TTA Workflow

```mermaid
graph TB
    Input["Input Mixture<br/>(channels, time)"]
    Original["Original Prediction<br/>demix(mix)"]
    
    Aug1["Channel Reversal<br/>mix[::-1]"]
    Pred1["Process Augmentation 1<br/>demix(aug1)"]
    Rev1["Reverse Output<br/>output[::-1]"]
    
    Aug2["Polarity Inversion<br/>-1.0 * mix"]
    Pred2["Process Augmentation 2<br/>demix(aug2)"]
    Inv2["Invert Output<br/>-1.0 * output"]
    
    Avg["Average Results<br/>(orig + rev1 + inv2) / 3"]
    Final["Final Prediction<br/>Per-instrument waveforms"]
    
    Input --> Original
    Input --> Aug1
    Input --> Aug2
    
    Aug1 --> Pred1
    Pred1 --> Rev1
    
    Aug2 --> Pred2
    Pred2 --> Inv2
    
    Original --> Avg
    Rev1 --> Avg
    Inv2 --> Avg
    
    Avg --> Final
    
    style Input fill:#f9f9f9
    style Final fill:#f9f9f9
    style Avg fill:#e8e8e8
```

**Diagram: Test-Time Augmentation Pipeline**

The workflow processes the input mixture three times total (original + 2 augmentations) and averages the results. Each augmentation is reversed after prediction to align all outputs in the same coordinate space.

Sources: [utils/model_utils.py:332-376]()

---

## Implementation Details

### Core TTA Function

The `apply_tta` function in `utils/model_utils.py` implements the complete TTA pipeline:

```python
def apply_tta(
    config,
    model: torch.nn.Module,
    mix: torch.Tensor,
    waveforms_orig: Union[dict[str, np.ndarray], np.ndarray],
    device: torch.device,
    model_type: str
) -> Union[dict[str, np.ndarray], np.ndarray]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | ConfigDict | Configuration with model and inference parameters |
| `model` | torch.nn.Module | Trained separation model |
| `mix` | torch.Tensor | Input mixture tensor (channels, time) |
| `waveforms_orig` | dict or ndarray | Original predictions before TTA |
| `device` | torch.device | Computation device (CPU/CUDA) |
| `model_type` | str | Model identifier for demixing |

**Returns**: Enhanced predictions with TTA applied (same structure as `waveforms_orig`)

Sources: [utils/model_utils.py:332-358]()

---

## Augmentation Transformations

### Channel Reversal

**Transformation**: `mix[::-1].copy()`

For stereo audio with shape `(2, time)`, this swaps the left and right channels:
- `mix[0, :]` → `mix[1, :]`
- `mix[1, :]` → `mix[0, :]`

**Inverse Transformation**: After processing, the output channels are reversed back using `waveforms[el][::-1].copy()`.

**Rationale**: Many models are sensitive to spatial positioning in stereo audio. Processing the reversed channels and averaging reduces spatial bias and improves separation of instruments with strong stereo positioning.

Sources: [utils/model_utils.py:361](), [utils/model_utils.py:368]()

### Polarity Inversion

**Transformation**: `-1.0 * mix.copy()`

Negates all audio samples, effectively flipping the waveform vertically.

**Inverse Transformation**: After processing, the output is negated back using subtraction: `waveforms_orig[el] -= waveforms[el]`.

Note that subtracting the negated prediction is equivalent to adding it: if we negate the input to get `-x` and the model produces `f(-x)`, then negating that gives `-f(-x)`, so:
```
original - predicted = waveforms_orig - f(-x) = waveforms_orig + (-1) * f(-x)
```

**Rationale**: Models may learn asymmetric behaviors with respect to signal polarity. Averaging predictions from both polarities reduces this asymmetry and improves robustness.

Sources: [utils/model_utils.py:361](), [utils/model_utils.py:370]()

---

## Averaging Strategy

```mermaid
graph LR
    subgraph "Per-Instrument Accumulation"
        O1["Original:<br/>waveforms_orig[instr]"]
        A1["+ Channel Rev:<br/>waveforms[instr][::-1]"]
        A2["- Polarity Inv:<br/>waveforms[instr]"]
        Sum["Sum of 3 predictions"]
    end
    
    subgraph "Normalization"
        Div["Divide by 3"]
        Final["Final prediction"]
    end
    
    O1 --> Sum
    A1 --> Sum
    A2 --> Sum
    Sum --> Div
    Div --> Final
```

**Diagram: TTA Averaging Process**

The averaging is performed per instrument across all augmentations:

```python
# Initial prediction
waveforms_orig = demix(config, model, mix, device, model_type)

# Add channel-reversed prediction (reversed back)
waveforms_orig[el] += waveforms[el][::-1].copy()

# Subtract polarity-inverted prediction (equivalent to adding negation)
waveforms_orig[el] -= waveforms[el]

# Normalize by total number of predictions (3)
waveforms_orig[el] /= 3
```

This produces an ensemble average that combines evidence from all three processing paths.

Sources: [utils/model_utils.py:364-374]()

---

## Integration with Inference Pipeline

### Inference Script Integration

TTA is integrated into the main inference loop in `inference.py`:

```python
# Perform source separation
waveforms_orig = demix(
    config,
    model,
    mix,
    device,
    model_type=args.model_type,
    pbar=detailed_pbar
)

# Apply test-time augmentation if enabled
if args.use_tta:
    waveforms_orig = apply_tta(
        config,
        model,
        mix,
        waveforms_orig,
        device,
        args.model_type
    )
```

TTA is applied **after** the initial `demix` call and **before** any post-processing like normalization or instrumental calculation.

Sources: [inference.py:109-127]()

---

## Execution Flow

```mermaid
flowchart TD
    Start["run_folder starts<br/>inference.py:29"]
    LoadAudio["Load audio file<br/>librosa.load"]
    Normalize{"Normalize<br/>enabled?"}
    
    Demix["demix function<br/>model_utils.py:18"]
    
    CheckTTA{"args.use_tta<br/>enabled?"}
    ApplyTTA["apply_tta function<br/>model_utils.py:332"]
    
    Extract{"Extract<br/>instrumental?"}
    
    Denorm{"Denormalize?"}
    Save["Save output files<br/>soundfile.write"]
    
    Start --> LoadAudio
    LoadAudio --> Normalize
    Normalize --> Demix
    Demix --> CheckTTA
    
    CheckTTA -->|Yes| ApplyTTA
    CheckTTA -->|No| Extract
    ApplyTTA --> Extract
    
    Extract --> Denorm
    Denorm --> Save
    
    style Demix fill:#f0f0f0
    style ApplyTTA fill:#f0f0f0
    style CheckTTA fill:#e8e8e8
```

**Diagram: TTA Integration in Inference Pipeline**

Sources: [inference.py:79-176]()

---

## Mathematical Formulation

Let `f(x)` denote the separation model applied to input mixture `x`, and let `R` and `N` denote the channel reversal and polarity negation operators.

### Standard Prediction

```
y = f(x)
```

### TTA Ensemble

```
y_tta = (f(x) + R(f(R(x))) + (-1) * f(N(x))) / 3
```

where:
- `f(x)` is the original prediction
- `R(f(R(x)))` is the channel-reversed prediction, reversed back
- `(-1) * f(N(x))` is the polarity-inverted prediction, inverted back

### Properties

1. **Equivariance**: Both transformations are equivariant with respect to the separation task:
   - `R(f(R(x))) ≈ f(x)` if the model is channel-symmetric
   - `N(f(N(x))) ≈ f(x)` if the model is polarity-symmetric

2. **Variance Reduction**: Averaging reduces prediction variance by factor of `1/sqrt(3)` assuming independent predictions

3. **Artifact Reduction**: Systematic artifacts in any single prediction are diluted by the averaging process

Sources: [utils/model_utils.py:360-374]()

---

## Usage

### Enabling TTA

TTA is controlled by the `--use_tta` command-line argument:

```bash
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point checkpoints/model.ckpt \
    --input_folder input/ \
    --store_dir output/ \
    --use_tta
```

### Configuration Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use_tta` | flag | False | Enable test-time augmentation |
| `--model_type` | str | required | Model architecture (affects demix behavior) |
| `--device_ids` | list | [0] | GPU devices for inference |

No additional configuration parameters are needed - TTA uses the same model and inference settings as the base prediction.

Sources: [utils/settings.py]() (argument parsing), [inference.py:119-127]()

---

## Performance Considerations

### Computational Cost

TTA multiplies inference time by approximately **3x**:
- 1 forward pass for original input
- 1 forward pass for channel-reversed input  
- 1 forward pass for polarity-inverted input

The `demix` function is called three times, each with full chunk-based processing and overlap-add reconstruction.

### Memory Requirements

Memory usage is **not** significantly increased because:
- Augmentations are processed sequentially, not in parallel
- Only the accumulated predictions are kept in memory
- Each `demix` call follows the same batching strategy as single-pass inference

### Quality Improvement

Expected improvements with TTA:

| Metric | Typical Gain | Notes |
|--------|-------------|-------|
| SDR | +0.2 to +0.5 dB | More significant for poorly separated sources |
| Artifact reduction | Moderate to High | Reduces clicks, phase issues, and boundary artifacts |
| Consistency | High | More stable predictions across similar inputs |

Quality gains are most noticeable for:
- Models with spatial/stereo sensitivity
- Sources with strong left-right imbalance
- Complex mixtures with many overlapping instruments

Sources: [inference.py:109-127](), [utils/model_utils.py:332-376]()

---

## Relationship to Other Components

```mermaid
graph TB
    subgraph "Inference System"
        RunFolder["run_folder<br/>inference.py:29"]
        Demix["demix function<br/>model_utils.py:18"]
        ApplyTTA["apply_tta function<br/>model_utils.py:332"]
    end
    
    subgraph "Model Loading"
        GetModel["get_model_from_config"]
        LoadCkpt["load_start_checkpoint"]
    end
    
    subgraph "Audio Processing"
        Normalize["normalize_audio"]
        Denormalize["denormalize_audio"]
    end
    
    subgraph "Output"
        SaveFiles["soundfile.write"]
        ExtractInstr["Extract instrumental"]
    end
    
    GetModel --> RunFolder
    LoadCkpt --> RunFolder
    
    RunFolder --> Normalize
    Normalize --> Demix
    Demix --> ApplyTTA
    ApplyTTA --> ExtractInstr
    ExtractInstr --> Denormalize
    Denormalize --> SaveFiles
    
    style ApplyTTA fill:#e8e8e8
    style Demix fill:#f0f0f0
```

**Diagram: TTA Position in Inference Architecture**

TTA sits between the core separation (`demix`) and post-processing steps, operating on separated waveforms before instrumental extraction or denormalization.

Sources: [inference.py:29-179](), [utils/model_utils.py:18-168](), [utils/model_utils.py:332-376]()

---

## Implementation Code Reference

### Key Functions

| Function | Location | Description |
|----------|----------|-------------|
| `apply_tta` | [utils/model_utils.py:332-376]() | Core TTA implementation |
| `demix` | [utils/model_utils.py:18-168]() | Chunk-based separation engine called 3x during TTA |
| `run_folder` | [inference.py:29-178]() | Main inference loop integrating TTA |

### Key Variables

| Variable | Location | Description |
|----------|----------|-------------|
| `args.use_tta` | [inference.py:119]() | Flag controlling TTA activation |
| `track_proc_list` | [utils/model_utils.py:361]() | List of augmented mixtures `[R(x), N(x)]` |
| `waveforms_orig` | [utils/model_utils.py:336]() | Accumulated predictions across augmentations |

Sources: [inference.py:119-127](), [utils/model_utils.py:332-376]()

---

## Best Practices

1. **When to Use TTA**:
   - Final production inference where quality is more important than speed
   - Evaluation datasets where consistent metrics are needed
   - Difficult separation tasks with high artifact rates

2. **When to Skip TTA**:
   - Real-time or interactive applications
   - Large-scale batch processing with time constraints
   - Initial experimentation or prototyping

3. **Complementary Techniques**:
   - Combine with model ensembling ([ensemble.py]()) for further quality gains
   - Use with higher `num_overlap` values in demix for smoother boundaries
   - Apply to already high-quality models for marginal but consistent improvements

Sources: [inference.py:119-127](), [utils/model_utils.py:332-376]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/gui.md](docs/gui.md)
- [gui/tutorial_screenshot.jpg](gui/tutorial_screenshot.jpg)
- [gui/wx_msst_screen.png](gui/wx_msst_screen.png)

</details>



This page documents the user interfaces available in the Music Source Separation Training repository. The system provides both a command-line interface and a graphical user interface for training models and performing inference. This page covers how to use each interface and when to choose one over the other.

For information about specific model architectures, see [Model Architectures](#4), and for details about training pipelines, see [Training Pipeline](#3.1).

## Interface Overview

The Music Source Separation Training repository provides two methods for user interaction:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    User --> GUI["Graphical User Interface<br>gui-wx.py"]
    
    CLI --> Train["train.py"]
    CLI --> Inference["inference.py"]
    
    GUI --> Train
    GUI --> Inference
    
    Train --> Models["Models<br>(mdx23c, htdemucs, etc.)"]
    Inference --> Models
    
    Train --> TrainConfig["Training Configuration<br>(configs/*.yaml)"]
    Inference --> InferConfig["Inference Configuration<br>(configs/*.yaml)"]
```

Sources: [README.md:105-107](), [docs/gui.md](), [gui-wx.py]()

## Command Line Interface

The command line interface provides direct access to the training and inference capabilities through the `train.py` and `inference.py` scripts.

### Training Command Line Interface

The training interface allows for configuring and executing model training via the command line.

```mermaid
flowchart LR
    CLI["Command Line"] --> Train["train.py"]
    Train --> ModelType["--model_type<br>mdx23c, htdemucs, etc."]
    Train --> ConfigPath["--config_path<br>Path to YAML config"]
    Train --> StartCheckpoint["--start_check_point<br>Optional pre-trained weights"]
    Train --> ResultsPath["--results_path<br>Where to save results"]
    Train --> DataPath["--data_path<br>Training dataset location"]
    Train --> ValidPath["--valid_path<br>Validation dataset location"]
    Train --> NumWorkers["--num_workers<br>Dataloader workers"]
    Train --> DeviceIDs["--device_ids<br>GPU IDs to use"]
```

Example training command:

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model.ckpt \
    --results_path results/ \
    --data_path 'datasets/dataset1' 'datasets/dataset2' \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0
```

Sources: [README.md:31-52]()

### Inference Command Line Interface

The inference interface allows for applying trained models to separate audio sources.

```mermaid
flowchart LR
    CLI["Command Line"] --> Inference["inference.py"]
    Inference --> ModelType["--model_type<br>mdx23c, htdemucs, etc."]
    Inference --> ConfigPath["--config_path<br>Path to YAML config"]
    Inference --> StartCheckpoint["--start_check_point<br>Model weights"]
    Inference --> InputFolder["--input_folder<br>Audio files to process"]
    Inference --> StoreDir["--store_dir<br>Where to save outputs"]
    Inference --> ExtractInst["--extract_instrumental<br>Optional flag"]
```

Example inference command:

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/
```

Sources: [README.md:60-71]()

## Graphical User Interface

The GUI provides a user-friendly way to access the system's functionality without using the command line. It was developed by Bas Curtiz using wxPython.

### GUI Installation and Setup

Before using the GUI, ensure you have:
1. Python 3.11+ installed
2. Microsoft Visual C++ 2015-2022 (x64)
3. Microsoft C++ Build Tools
4. PyTorch installed
5. Required dependencies (`pip install -r requirements.txt`)

Launch the GUI by running:
```bash
python gui-wx.py
```

Alternatively, on Windows, you can use the provided EXE file placed in the root folder.

Sources: [docs/gui.md:7-26]()

### GUI Structure and Components

The GUI is organized into collapsible panels for training and inference configuration.

```mermaid
flowchart TD
    MainWindow["GUI Main Window<br>MainFrame"] --> Header["Header<br>Logo and Links"]
    MainWindow --> DownloadBtn["Download Models Button"]
    MainWindow --> TrainingPanel["Training Configuration Panel<br>CollapsiblePanel"]
    MainWindow --> InferencePanel["Inference Configuration Panel<br>CollapsiblePanel"]
    
    TrainingPanel --> ModelType["Model Type Selection"]
    TrainingPanel --> ConfigFile["Config File Browser"]
    TrainingPanel --> Checkpoint["Checkpoint Browser"]
    TrainingPanel --> ResultsPath["Results Path Browser"]
    TrainingPanel --> DataPaths["Data Paths Browser"]
    TrainingPanel --> ValidPaths["Validation Paths Browser"]
    TrainingPanel --> Workers["Number of Workers"]
    TrainingPanel --> DeviceIDs["Device IDs"]
    TrainingPanel --> RunBtn["Run Training Button"]
    
    InferencePanel --> InferModelType["Model Type Selection"]
    InferencePanel --> PresetDropdown["Preset Selection Dropdown"]
    InferencePanel --> SavePresetBtn["Save Preset Button"]
    InferencePanel --> InferConfigFile["Config File Browser"]
    InferencePanel --> InferCheckpoint["Checkpoint Browser"]
    InferencePanel --> InputFolder["Input Folder Browser"]
    InferencePanel --> OutputFolder["Output Folder Browser"]
    InferencePanel --> ExtractInstr["Extract Instrumental Checkbox"]
    InferencePanel --> RunInferBtn["Run Inference Button"]
    
    DownloadBtn --> DownloadFrame["Download Models Frame<br>WebView"]
```

Sources: [gui-wx.py:115-185](), [gui-wx.py:211-261](), [gui-wx.py:262-347](), [gui-wx.py:575-630]()

### GUI Training Workflow

The training panel in the GUI provides a user-friendly interface to configure and run model training:

1. Select a model type from the dropdown
2. Browse for a configuration file (YAML)
3. Optionally browse for a starting checkpoint
4. Specify the results path where outputs will be saved
5. Specify data paths and validation paths
6. Set the number of workers and device IDs
7. Click "Run Training" to start the process

When training is started, a new output window appears showing the real-time output from the training process.

Sources: [gui-wx.py:211-261](), [gui-wx.py:403-450]()

### GUI Inference Workflow

The inference panel allows for applying trained models to audio files:

1. Select a model type or choose a saved preset
2. Browse for configuration file and checkpoint
3. Specify input folder containing audio files
4. Specify output folder for separated stems
5. Optionally check "Extract Instrumental"
6. Click "Run Inference" to start the process

An output window shows real-time progress and allows opening the output folder when complete.

Sources: [gui-wx.py:262-347](), [gui-wx.py:452-494]()

### Model Management in GUI

The GUI includes a "Download Models" feature that facilitates finding and downloading pre-trained models:

```mermaid
flowchart TD
    DownloadBtn["Download Models Button"] --> DownloadFrame["Download Models Window"]
    DownloadFrame --> WebView["WebView Component<br>Shows Model List"]
    WebView --> ModelConfig["Config Files<br>.yaml"]
    WebView --> ModelWeights["Model Weights<br>.ckpt, .bin, .th"]
    ModelConfig --> SaveConfig["Save Config File"]
    ModelWeights --> SaveWeights["Save Weights File"]
    SaveConfig --> PresetCreation["Create Model Preset"]
    SaveWeights --> PresetCreation
    PresetCreation --> PresetDropdown["Add to Presets Dropdown"]
```

The Download Models window displays a web page with available pre-trained models. Users can right-click to save configuration files and model weights, then create presets for easy reuse in the inference panel.

Sources: [gui-wx.py:168-169](), [gui-wx.py:543-630](), [gui-wx.py:276-305]()

### GUI Settings Persistence

The GUI automatically saves settings between sessions, including:
- Model types and paths
- Configuration paths
- Data and validation paths
- Saved model presets

This allows for convenient reuse of configurations without needing to rebrowse for files each time.

Sources: [gui-wx.py:496-516](), [gui-wx.py:517-542]()

## Interface Data Flow

The following diagram illustrates how data flows through the interfaces to the core system components:

```mermaid
flowchart TD
    subgraph "User Input"
        CLI["Command Line Arguments"]
        GUIInput["GUI Input Fields"]
    end

    subgraph "Interface Layer"
        TrainScript["train.py"]
        InferScript["inference.py"]
        GUIHandler["gui-wx.py Handlers"]
    end

    subgraph "Configuration Processing"
        ConfigLoader["Configuration Loading<br>YAML Parsing"]
        ModelInstantiation["Model Instantiation"]
    end

    subgraph "Core Operations"
        Training["Training Loop"]
        Validation["Validation"]
        InferenceProc["Inference Processing"]
    end

    subgraph "Output"
        TrainResults["Training Results<br>Models & Metrics"]
        SeparatedAudio["Separated Audio Files"]
        GUIOutput["GUI Output Window"]
    end

    CLI -->|Training Args| TrainScript
    CLI -->|Inference Args| InferScript
    GUIInput -->|Training Config| GUIHandler
    GUIInput -->|Inference Config| GUIHandler
    
    GUIHandler -->|Execute with Args| TrainScript
    GUIHandler -->|Execute with Args| InferScript
    
    TrainScript --> ConfigLoader
    InferScript --> ConfigLoader
    
    ConfigLoader --> ModelInstantiation
    ModelInstantiation --> Training
    ModelInstantiation --> InferenceProc
    
    Training --> Validation
    Training --> TrainResults
    Validation --> TrainResults
    InferenceProc --> SeparatedAudio
    
    TrainResults -->|Console Output| CLI
    SeparatedAudio -->|Files| CLI
    TrainResults -->|Captured Output| GUIOutput
    SeparatedAudio -->|File Paths| GUIOutput
```

Sources: [gui-wx.py:14-39](), [gui-wx.py:403-450](), [gui-wx.py:452-494](), [README.md:78-89]()

## Choosing an Interface

The following table compares the two interfaces to help users choose the most suitable one for their needs:

| Feature | Command Line Interface | Graphical User Interface |
|---------|------------------------|--------------------------|
| Learning curve | Steeper - requires command knowledge | Gentler - visual and intuitive |
| Flexibility | Full access to all parameters | Access to most common parameters |
| Automation | Easy to script and automate | Manual operation required |
| Visualization | Terminal output only | Integrated output display |
| Model management | Manual download and organization | Built-in model download interface |
| Preset handling | Requires manual script modification | Built-in preset saving and loading |
| Resource usage | Lower overhead | Slightly higher due to GUI elements |
| Ideal for | Experienced users, batch processing, remote servers | New users, local experimentation |

Sources: [README.md:78-107](), [docs/gui.md:1-30](), [gui-wx.py]()

## Advanced Interface Usage

### Scripting with the CLI

For batch processing or complex workflows, you can create shell scripts or Python scripts that call the CLI with different parameters. For example:

```bash
# Process a batch of files with different models
for MODEL in mdx23c htdemucs bs_roformer; do
  python inference.py \
    --model_type $MODEL \
    --config_path configs/config_${MODEL}_vocals.yaml \
    --start_check_point pretrained/${MODEL}_vocals.ckpt \
    --input_folder batch_input/ \
    --store_dir results_${MODEL}/
done
```

### Creating Custom GUI Presets

To streamline your workflow, create presets for commonly used model configurations:

1. Set up the inference panel with your preferred model type, config, and checkpoint
2. Click the "+" button next to the preset dropdown
3. Enter a descriptive name for the preset
4. The preset will be saved and available in the dropdown for future use

Sources: [gui-wx.py:546-574](), [gui-wx.py:561-574]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [inference.py](inference.py)
- [train.py](train.py)
- [utils/metrics.py](utils/metrics.py)
- [valid.py](valid.py)

</details>



This page documents the command-line usage of the three main executable scripts in the Music Source Separation Training system: `train.py`, `inference.py`, and `valid.py`. These scripts provide direct control over training, inference, and validation operations through command-line arguments.

For information about the graphical user interface alternative, see [Graphical User Interface](#14.2). For detailed information about the training process itself, see [Core Training System](#4). For inference pipeline details, see [Inference System](#6). For validation mechanics, see [Validation System](#5).

**Sources:** [train.py:1-480](), [inference.py:1-230](), [valid.py:1-868](), [README.md:32-94]()

## CLI Scripts Overview

The system provides three primary command-line entry points, each serving a distinct operational mode:

```mermaid
graph LR
    User["User / Shell Script"]
    
    Train["train.py<br/>Training mode"]
    Infer["inference.py<br/>Inference mode"]
    Valid["valid.py<br/>Validation mode"]
    
    TrainFunc["train_model()<br/>Main training loop"]
    InferFunc["proc_folder()<br/>Batch processing"]
    ValidFunc["check_validation()<br/>Metric computation"]
    
    ParseTrain["parse_args_train()"]
    ParseInfer["parse_args_inference()"]
    ParseValid["parse_args_valid()"]
    
    User --> Train
    User --> Infer
    User --> Valid
    
    Train --> ParseTrain
    Infer --> ParseInfer
    Valid --> ParseValid
    
    ParseTrain --> TrainFunc
    ParseInfer --> InferFunc
    ParseValid --> ValidFunc
    
    TrainFunc --> Results["Model checkpoints<br/>Training logs"]
    InferFunc --> Output["Separated stems<br/>Audio files"]
    ValidFunc --> Metrics["Evaluation metrics<br/>SDR, SI-SDR, etc."]
```

**Diagram: CLI Script Architecture and Flow**

Each script follows a similar pattern:
1. Parse command-line arguments using dedicated parsing functions
2. Initialize environment and load model configuration
3. Execute the primary operation (training/inference/validation)
4. Generate outputs (checkpoints/audio files/metrics)

**Sources:** [train.py:478-479](), [inference.py:228-229](), [valid.py:866-867](), [utils/settings.py:19-20]()

## Training via train.py

The `train.py` script orchestrates model training with support for single-GPU and multi-GPU configurations. When invoked as `__main__`, it calls `train_model(None)` which internally invokes `parse_args_train(None)` to read arguments from `sys.argv`.

### Basic Training Syntax

```bash
python train.py \
    --model_type <MODEL_TYPE> \
    --config_path <CONFIG_YAML> \
    --results_path <OUTPUT_DIR> \
    [--start_check_point <CHECKPOINT_PATH>] \
    [--data_path <DATA_DIR> [...]] \
    [--valid_path <VALID_DIR>] \
    [--device_ids <GPU_ID> [...]]
```

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--model_type` | Model architecture key | `mel_band_roformer`, `htdemucs`, `mdx23c` |
| `--config_path` | Path to YAML configuration file | `configs/config_mel_band_roformer_vocals.yaml` |
| `--results_path` | Directory to save checkpoints and logs | `results/` |

### Optional Arguments

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--start_check_point` | Pretrained checkpoint to resume from | `None` | `results/model_ep_50.ckpt` |
| `--data_path` | Training dataset paths (supports multiple) | Required | `datasets/musdb18hq` |
| `--valid_path` | Validation dataset path | Required | `datasets/musdb18hq/test` |
| `--device_ids` | GPU device IDs to use | `[0]` | `0 1 2 3` |
| `--num_workers` | DataLoader worker processes | `4` | `8` |
| `--seed` | Random seed for reproducibility | `0` | `42` |
| `--pre_valid` | Run validation before training | `False` | `--pre_valid` |
| `--metrics` | Evaluation metrics to compute | `['sdr']` | `sdr si_sdr l1_freq` |

### Training Execution Flow

```mermaid
graph TD
    Start["python train.py ..."]
    Main["__main__ block"]
    TrainModel["train_model(None)"]
    ParseArgs["parse_args_train(None)<br/>Read sys.argv"]
    InitEnv["initialize_environment()<br/>Set seed, CUDNN"]
    
    GetModel["get_model_from_config()<br/>Load model + config"]
    LoadCkpt["load_start_checkpoint()<br/>Optional resume"]
    PrepData["prepare_data()<br/>Create DataLoader"]
    
    SetupOpt["get_optimizer()<br/>get_scheduler()"]
    WandbInit["wandb_init()<br/>Experiment tracking"]
    
    EpochLoop["Epoch Loop<br/>num_epochs iterations"]
    TrainEpoch["train_one_epoch()<br/>Forward + backward"]
    Valid["valid() or valid_multi_gpu()<br/>Compute metrics"]
    SaveCkpt["save_weights()<br/>if best metric improved"]
    
    End["Training complete"]
    
    Start --> Main
    Main --> TrainModel
    TrainModel --> ParseArgs
    ParseArgs --> InitEnv
    InitEnv --> GetModel
    GetModel --> LoadCkpt
    LoadCkpt --> PrepData
    PrepData --> SetupOpt
    SetupOpt --> WandbInit
    WandbInit --> EpochLoop
    
    EpochLoop --> TrainEpoch
    TrainEpoch --> Valid
    Valid --> SaveCkpt
    SaveCkpt --> EpochLoop
    
    EpochLoop --> End
```

**Diagram: train.py Execution Pipeline**

**Sources:** [train.py:272-479](), [train.py:293](), [train.py:296-298](), [train.py:299](), [train.py:312](), [train.py:362-363]()

### Complete Training Examples

**Single GPU Training:**
```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/pretrained_model.ckpt \
    --results_path results/vocals_experiment/ \
    --data_path datasets/musdb18hq datasets/dsd100 \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0
```

**Multi-GPU Training with Specific Devices:**
```bash
python train.py \
    --model_type htdemucs \
    --config_path configs/config_htdemucs.yaml \
    --results_path results/htdemucs_4stems/ \
    --data_path datasets/combined \
    --valid_path datasets/musdb18hq/test \
    --device_ids 0 1 2 3 \
    --num_workers 8
```

**Resume Training with Metrics Configuration:**
```bash
python train.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point results/model_ep_20_sdr_8.5.ckpt \
    --results_path results/resume_training/ \
    --data_path datasets/musdb18hq \
    --valid_path datasets/musdb18hq/test \
    --metrics sdr si_sdr l1_freq \
    --metric_for_scheduler sdr \
    --device_ids 0
```

**Sources:** [README.md:43-53](), [train.py:293](), [train.py:314-316]()

## Inference via inference.py

The `inference.py` script performs source separation on a folder of audio files. It processes all audio files recursively, applies the trained model, and saves separated stems.

### Basic Inference Syntax

```bash
python inference.py \
    --model_type <MODEL_TYPE> \
    --config_path <CONFIG_YAML> \
    --start_check_point <CHECKPOINT_PATH> \
    --input_folder <INPUT_DIR> \
    --store_dir <OUTPUT_DIR>
```

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--model_type` | Model architecture key | `mdx23c`, `mel_band_roformer` |
| `--config_path` | Path to model configuration YAML | `configs/config_mdx23c_musdb18.yaml` |
| `--start_check_point` | Trained model checkpoint | `results/best_model.ckpt` |
| `--input_folder` | Directory containing audio files | `input/songs/` |
| `--store_dir` | Directory to save separated stems | `output/separated/` |

### Optional Arguments

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--device_ids` | GPU device IDs (supports multi-GPU) | `[0]` | `0 1` |
| `--force_cpu` | Force CPU inference | `False` | `--force_cpu` |
| `--use_tta` | Enable test-time augmentation | `False` | `--use_tta` |
| `--extract_instrumental` | Generate instrumental track | `False` | `--extract_instrumental` |
| `--disable_detailed_pbar` | Disable detailed progress bar | `False` | `--disable_detailed_pbar` |
| `--pcm_type` | Output PCM format | `PCM_16` | `FLOAT`, `PCM_24` |
| `--filename_template` | Output filename pattern | `{file_name}/{instr}` | `{model}/{file_name}_{instr}` |
| `--draw_spectro` | Generate spectrogram images | `0` | `2048` |

### Inference Processing Flow

```mermaid
graph TD
    Start["python inference.py ..."]
    ProcFolder["proc_folder(None)"]
    ParseArgs["parse_args_inference(None)"]
    
    LoadModel["get_model_from_config()<br/>load_start_checkpoint()"]
    DeviceSetup["Device selection<br/>CUDA / MPS / CPU"]
    ToDevice["model.to(device)"]
    
    ScanFiles["Scan input_folder<br/>Recursive file discovery"]
    FileLoop["For each audio file"]
    
    LoadAudio["librosa.load()<br/>Read mixture"]
    Normalize["normalize_audio()<br/>Optional"]
    
    Demix["demix()<br/>Chunk-based separation"]
    TTA["apply_tta()<br/>If use_tta=True"]
    Instrumental["Calculate instrumental<br/>If extract_instrumental"]
    
    FormatDecision{"Peak <= 1.0 and<br/>pcm_type != 'FLOAT'?"}
    SaveFLAC["Save as FLAC PCM_16"]
    SaveWAV["Save as WAV FLOAT"]
    
    DrawSpec["draw_spectrogram()<br/>If draw_spectro > 0"]
    
    Done["All files processed"]
    
    Start --> ProcFolder
    ProcFolder --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> DeviceSetup
    DeviceSetup --> ToDevice
    ToDevice --> ScanFiles
    ScanFiles --> FileLoop
    
    FileLoop --> LoadAudio
    LoadAudio --> Normalize
    Normalize --> Demix
    Demix --> TTA
    TTA --> Instrumental
    Instrumental --> FormatDecision
    
    FormatDecision -->|Yes| SaveFLAC
    FormatDecision -->|No| SaveWAV
    
    SaveFLAC --> DrawSpec
    SaveWAV --> DrawSpec
    DrawSpec --> FileLoop
    
    FileLoop --> Done
```

**Diagram: inference.py Processing Pipeline**

**Sources:** [inference.py:192-230](), [inference.py:29-179](), [inference.py:86-100](), [inference.py:104-107](), [inference.py:109-116](), [inference.py:119-127](), [inference.py:144-150]()

### Output Filename Template System

The `--filename_template` argument supports variable substitution to organize output files:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `{instr}` | Instrument name | `vocals`, `drums` |
| `{file_name}` | Input filename without extension | `song_01` |
| `{dir_name}` | Input subdirectory path | `album/disc1` |
| `{model_type}` | Model architecture | `mel_band_roformer` |
| `{model}` | Checkpoint filename stem | `best_model` |
| `{start_time}` | Unix timestamp | `1234567890` |

**Template Examples:**
- `{file_name}/{instr}` → `song_01/vocals.flac`, `song_01/drums.flac`
- `{model_type}/{dir_name}/{file_name}_{instr}` → `mel_band_roformer/album/disc1/song_01_vocals.flac`
- `separated/{instr}/{file_name}` → `separated/vocals/song_01.flac`

**Sources:** [inference.py:180-190](), [inference.py:153-163]()

### Complete Inference Examples

**Basic Vocal Separation:**
```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point models/vocals_model.ckpt \
    --input_folder music/to_process/ \
    --store_dir output/vocals_separated/
```

**Multi-Stem with TTA and Instrumental:**
```bash
python inference.py \
    --model_type htdemucs \
    --config_path configs/config_htdemucs_4stems.yaml \
    --start_check_point models/htdemucs_best.ckpt \
    --input_folder input/albums/ \
    --store_dir output/full_separation/ \
    --use_tta \
    --extract_instrumental \
    --pcm_type FLOAT
```

**Multi-GPU Batch Processing with Spectrograms:**
```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point checkpoints/mdx23c_ep_100.ckpt \
    --input_folder large_dataset/songs/ \
    --store_dir output/mdx_separation/ \
    --device_ids 0 1 2 3 \
    --draw_spectro 2048 \
    --filename_template "{dir_name}/{file_name}/{instr}"
```

**CPU Inference (No CUDA):**
```bash
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point models/roformer.ckpt \
    --input_folder input/test_songs/ \
    --store_dir output/cpu_test/ \
    --force_cpu
```

**Sources:** [README.md:65-72](), [inference.py:194-202](), [inference.py:217-220]()

## Validation via valid.py

The `valid.py` script evaluates trained models on a validation dataset and computes separation quality metrics. It supports single-device, multi-GPU multiprocessing, and DDP validation modes.

### Basic Validation Syntax

```bash
python valid.py \
    --model_type <MODEL_TYPE> \
    --config_path <CONFIG_YAML> \
    --start_check_point <CHECKPOINT_PATH> \
    --valid_path <VALIDATION_DIR> \
    [--metrics <METRIC> [...]]
```

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--model_type` | Model architecture key | `mel_band_roformer` |
| `--config_path` | Path to model configuration YAML | `configs/config_mel_band_roformer_vocals.yaml` |
| `--start_check_point` | Checkpoint to evaluate | `results/model_ep_50.ckpt` |
| `--valid_path` | Validation dataset directory | `datasets/musdb18hq/test` |

### Optional Arguments

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--metrics` | List of metrics to compute | `['sdr']` | `sdr si_sdr l1_freq aura_stft` |
| `--device_ids` | GPU device IDs for parallel validation | `[0]` | `0 1 2 3` |
| `--store_dir` | Directory to save separated files | `''` (no saving) | `valid_output/` |
| `--use_tta` | Enable test-time augmentation | `False` | `--use_tta` |
| `--extension` | Audio file extension to read | `wav` | `flac`, `mp3` |
| `--draw_spectro` | Generate comparison spectrograms | `0` | `2048` |

### Supported Metrics

| Metric Key | Description | Range | Higher is Better |
|------------|-------------|-------|------------------|
| `sdr` | Signal-to-Distortion Ratio | dB scale | ✓ |
| `k_sdr` | Normalized SDR (bounded) | 0-100 | ✓ |
| `si_sdr` | Scale-Invariant SDR | dB scale | ✓ |
| `l1_freq` | L1 frequency loss | 0-100 | ✓ |
| `log_wmse` | Log Weighted MSE | Varies | ✓ |
| `aura_stft` | AuraLoss STFT metric | 0-100 | ✓ |
| `aura_mrstft` | Multi-Resolution STFT | 0-100 | ✓ |
| `bleedless` | Bleed contamination score | 0-100 | ✓ |
| `fullness` | Completeness score | 0-100 | ✓ |

**Sources:** [utils/metrics.py:8-429](), [valid.py:346-354]()

### Validation Execution Modes

```mermaid
graph TD
    Start["python valid.py ..."]
    CheckValidation["check_validation(None)"]
    ParseArgs["parse_args_valid(None)"]
    LoadModel["get_model_from_config()<br/>load_start_checkpoint()"]
    
    CheckGPU{"Multiple GPUs<br/>available?"}
    
    SinglePath["valid()<br/>Single device"]
    MultiPath["valid_multi_gpu()"]
    
    CheckDDP{"DDP initialized?<br/>dist.is_initialized()"}
    
    DDPMode["DDP Mode<br/>Rank-based data splitting"]
    MPMode["Multiprocessing Mode<br/>Queue-based workers"]
    
    BlockBounds["block_bounds()<br/>Partition dataset by rank"]
    ProcessFiles["process_audio_files()<br/>Per-rank processing"]
    AllGather["dist.all_gather()<br/>Gather metrics from all ranks"]
    
    Subprocess["validate_in_subprocess()<br/>Per-GPU workers"]
    QueuePut["Queue processing<br/>Work distribution"]
    
    ComputeAvg["compute_metric_avg()<br/>Aggregate results"]
    WriteResults["write_results_in_file()<br/>Save to results.txt"]
    
    Start --> CheckValidation
    CheckValidation --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> CheckGPU
    
    CheckGPU -->|No| SinglePath
    CheckGPU -->|Yes| MultiPath
    
    MultiPath --> CheckDDP
    
    CheckDDP -->|Yes| DDPMode
    CheckDDP -->|No| MPMode
    
    DDPMode --> BlockBounds
    BlockBounds --> ProcessFiles
    ProcessFiles --> AllGather
    AllGather --> ComputeAvg
    
    MPMode --> Subprocess
    Subprocess --> QueuePut
    QueuePut --> ComputeAvg
    
    SinglePath --> ProcessFiles
    ProcessFiles --> ComputeAvg
    
    ComputeAvg --> WriteResults
```

**Diagram: valid.py Execution Modes and Multi-GPU Strategy**

**Sources:** [valid.py:834-867](), [valid.py:472-520](), [valid.py:695-832](), [valid.py:654-692](), [valid.py:522-588]()

### Complete Validation Examples

**Basic Single-GPU Validation:**
```bash
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --valid_path datasets/musdb18hq/test \
    --device_ids 0
```

**Multi-GPU Validation with Multiple Metrics:**
```bash
python valid.py \
    --model_type htdemucs \
    --config_path configs/config_htdemucs.yaml \
    --start_check_point models/htdemucs_ep_80.ckpt \
    --valid_path datasets/musdb18hq/test \
    --metrics sdr si_sdr l1_freq aura_stft bleedless fullness \
    --device_ids 0 1 2 3
```

**Validation with Output Saving and Visualization:**
```bash
python valid.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point checkpoints/roformer_final.ckpt \
    --valid_path datasets/dsd100/test \
    --store_dir validation_outputs/ \
    --draw_spectro 2048 \
    --use_tta \
    --metrics sdr si_sdr aura_mrstft \
    --device_ids 0 1
```

**Validation on FLAC Dataset:**
```bash
python valid.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c.yaml \
    --start_check_point models/mdx23c.ckpt \
    --valid_path datasets/custom_flac/test \
    --extension flac \
    --metrics sdr k_sdr log_wmse \
    --device_ids 0
```

**Sources:** [valid.py:834-867](), [valid.py:853-863]()

## Common Argument Patterns

Several argument patterns are shared across all three scripts, providing consistent behavior.

### Device Management

**Single GPU:**
```bash
--device_ids 0
```

**Multiple GPUs (DataParallel for inference):**
```bash
--device_ids 0 1 2 3
```

**Force CPU (inference only):**
```bash
--force_cpu
```

The system automatically detects CUDA availability and falls back to CPU if unavailable. For MacOS with Metal acceleration, it detects and uses MPS backend when available.

**Sources:** [inference.py:194-201](), [train.py:303-307](), [valid.py:853-858]()

### Checkpoint Management

**Starting from Pretrained Model:**
```bash
--start_check_point path/to/pretrained.ckpt
```

**Resume Training with Full State:**
```bash
--start_check_point results/last_checkpoint.ckpt \
--load_optimizer \
--load_scheduler \
--load_epoch \
--load_best_metric
```

The checkpoint loading system supports:
- Weight-only loading (default)
- Optimizer state restoration (`--load_optimizer`)
- Scheduler state restoration (`--load_scheduler`)
- Epoch counter continuation (`--load_epoch`)
- Best metric tracking (`--load_best_metric`)
- Tolerant loading for partial weight matches

**Sources:** [train.py:314-390](), [inference.py:211-213](), [valid.py:844-846]()

### Configuration Resolution

All scripts follow this configuration priority:
1. Command-line arguments (highest priority)
2. YAML config file values
3. Default values in code (lowest priority)

```bash
# Config file specifies batch_size: 8
# Can be overridden via command line if argument exists
python train.py \
    --config_path configs/config.yaml \
    --batch_size 16  # Overrides config file
```

**Sources:** [utils/settings.py:19-20](), [train.py:293]()

### Path Arguments

**Single Path:**
```bash
--data_path datasets/musdb18hq
```

**Multiple Paths (training data):**
```bash
--data_path datasets/musdb18hq datasets/dsd100 datasets/custom
```

**Recursive Processing (inference):**
```bash
--input_folder music/albums/
# Processes all .wav, .flac, .mp3 files recursively
```

**Sources:** [README.md:49](), [inference.py:56-60]()

## Complete Workflow Examples

### End-to-End Training and Evaluation

```bash
# 1. Train model from scratch
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --results_path experiments/vocals_v1/ \
    --data_path datasets/musdb18hq datasets/dsd100 \
    --valid_path datasets/musdb18hq/test \
    --device_ids 0 1 \
    --metrics sdr si_sdr l1_freq \
    --metric_for_scheduler sdr

# 2. Validate best checkpoint
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point experiments/vocals_v1/model_mel_band_roformer_ep_75_sdr_9.12.ckpt \
    --valid_path datasets/musdb18hq/test \
    --metrics sdr si_sdr l1_freq aura_stft bleedless fullness \
    --device_ids 0 1 2 3 \
    --store_dir validation_results/

# 3. Run inference on new songs
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point experiments/vocals_v1/model_mel_band_roformer_ep_75_sdr_9.12.ckpt \
    --input_folder new_music/ \
    --store_dir separated_output/ \
    --use_tta \
    --extract_instrumental
```

### Fine-tuning Workflow

```bash
# 1. Start from pretrained checkpoint
python train.py \
    --model_type htdemucs \
    --config_path configs/config_htdemucs_finetune.yaml \
    --start_check_point pretrained/htdemucs_base.ckpt \
    --results_path experiments/htdemucs_finetuned/ \
    --data_path datasets/custom_genre \
    --valid_path datasets/custom_genre/test \
    --device_ids 0 \
    --metrics sdr si_sdr

# 2. Validate on multiple test sets
for dataset in test_set_1 test_set_2 test_set_3; do
    python valid.py \
        --model_type htdemucs \
        --config_path configs/config_htdemucs_finetune.yaml \
        --start_check_point experiments/htdemucs_finetuned/model_best.ckpt \
        --valid_path datasets/$dataset \
        --metrics sdr si_sdr l1_freq \
        --store_dir validation/$dataset/ \
        --device_ids 0
done
```

### Production Deployment Workflow

```bash
# 1. Validate model thoroughly
python valid.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer_production.yaml \
    --start_check_point models/production_candidate.ckpt \
    --valid_path datasets/production_testset/ \
    --metrics sdr si_sdr l1_freq log_wmse aura_stft aura_mrstft bleedless fullness \
    --use_tta \
    --device_ids 0 1

# 2. Process large batch for quality check
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer_production.yaml \
    --start_check_point models/production_candidate.ckpt \
    --input_folder quality_check_samples/ \
    --store_dir qc_outputs/ \
    --use_tta \
    --device_ids 0 1 2 3 \
    --filename_template "{model_type}/qc/{file_name}/{instr}" \
    --draw_spectro 2048

# 3. Deploy for production use
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer_production.yaml \
    --start_check_point models/production_candidate.ckpt \
    --input_folder /production/input_queue/ \
    --store_dir /production/output/ \
    --device_ids 0 1 2 3 \
    --pcm_type FLOAT \
    --filename_template "{dir_name}/{file_name}_{instr}"
```

**Sources:** [README.md:32-94](), [train.py:478-479](), [inference.py:228-229](), [valid.py:866-867]()

## Argument Reference Summary

### Common to All Scripts

| Argument | train.py | inference.py | valid.py | Description |
|----------|----------|--------------|----------|-------------|
| `--model_type` | ✓ | ✓ | ✓ | Model architecture identifier |
| `--config_path` | ✓ | ✓ | ✓ | Path to YAML configuration |
| `--start_check_point` | ✓ | ✓ | ✓ | Model checkpoint path |
| `--device_ids` | ✓ | ✓ | ✓ | GPU device IDs |

### Training-Specific

| Argument | Description | Type |
|----------|-------------|------|
| `--results_path` | Output directory for checkpoints | Required |
| `--data_path` | Training dataset paths | Required |
| `--valid_path` | Validation dataset path | Required |
| `--num_workers` | DataLoader workers | Optional |
| `--seed` | Random seed | Optional |
| `--metrics` | Evaluation metrics | Optional |
| `--metric_for_scheduler` | Metric for LR scheduling | Optional |
| `--pre_valid` | Validate before training | Flag |

### Inference-Specific

| Argument | Description | Type |
|----------|-------------|------|
| `--input_folder` | Input audio directory | Required |
| `--store_dir` | Output directory | Required |
| `--force_cpu` | Force CPU execution | Flag |
| `--extract_instrumental` | Generate instrumental | Flag |
| `--pcm_type` | Output PCM format | Optional |
| `--filename_template` | Output path template | Optional |
| `--draw_spectro` | Spectrogram FFT size | Optional |
| `--disable_detailed_pbar` | Disable detailed progress | Flag |

### Validation-Specific

| Argument | Description | Type |
|----------|-------------|------|
| `--valid_path` | Validation dataset path | Required |
| `--metrics` | Metrics to compute | Optional |
| `--store_dir` | Save separated files | Optional |
| `--extension` | Audio file extension | Optional |
| `--draw_spectro` | Comparison spectrograms | Optional |

**Sources:** [train.py:1-480](), [inference.py:1-230](), [valid.py:1-868](), [utils/settings.py:19-20]()

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/gui.md](docs/gui.md)
- [gui/tutorial_screenshot.jpg](gui/tutorial_screenshot.jpg)
- [gui/wx_msst_screen.png](gui/wx_msst_screen.png)

</details>



This page provides a detailed guide to the graphical user interface (GUI) for the Music Source Separation Training system. The GUI offers an intuitive alternative to the command-line interface ([Command Line Interface](#5.2)) for both training models and performing inference.

## Overview

The Music Source Separation Training GUI was developed by Bas Curtiz and is based on wxPython. It provides a user-friendly way to:

- Configure and run model training
- Perform audio source separation inference
- Download pre-trained models
- Save and load model configurations as presets

The GUI serves as a front-end to the underlying command-line tools (`train.py` and `inference.py`), making the functionality more accessible to users without command-line experience.

## GUI Architecture

### Main Components

The GUI consists of several key components that work together:

```mermaid
graph TD
    A["MainFrame"] --> B["Training Panel"]
    A --> C["Inference Panel"]
    A --> D["Download Models"]
    
    B --> E["train.py subprocess"]
    C --> F["inference.py subprocess"]
    
    E --> G["Output Window"]
    F --> G
    
    H["settings.json"] <--> A
```

Sources: [gui-wx.py:115-636]()

### Command Execution Flow

When a user initiates training or inference, the GUI creates a subprocess to run the appropriate command-line tool and captures its output:

```mermaid
sequenceDiagram
    participant User
    participant GUI as "MainFrame"
    participant CMD as "Command Line Tool"
    participant Output as "Output Window"
    
    User->>GUI: Configure parameters
    User->>GUI: Click "Run" button
    GUI->>CMD: run_subprocess(cmd, output_queue)
    GUI->>Output: create_output_window()
    
    loop Every 100ms
        CMD->>Output: Push output line to queue
        Output->>User: Display output
    end
    
    CMD->>Output: Process completed
    User->>Output: Click "Open Output Folder"
    Output->>User: Open folder in file explorer
```

Sources: [gui-wx.py:14-39](), [gui-wx.py:376-401](), [gui-wx.py:403-450](), [gui-wx.py:452-494]()

## Installation and Setup

To use the GUI:

1. Ensure you have Python 3.11 or later installed
2. Install wxPython (`pip install wxPython`)
3. Install all required dependencies from `requirements.txt`
4. Run the GUI with `python gui-wx.py`

For Windows users, there's also an EXE version available that can be downloaded and placed in the root folder of the repository.

Sources: [docs/gui.md:1-31]()

## Main Interface

The main window of the GUI is organized as follows:

```mermaid
graph TD
    A["Main Window"] --> B["Header (Logo, Title)"]
    A --> C["GitHub Repository Link"]
    A --> D["Download Models Button"]
    A --> E["Training Configuration Panel (Collapsible)"]
    A --> F["Inference Configuration Panel (Collapsible)"]
```

Sources: [gui-wx.py:115-184]()

## Training Configuration

The Training Configuration panel allows you to set up and run model training:

```mermaid
graph TD
    A["Training Panel"] --> B["Model Type Selection"]
    A --> C["Config File Selection"]
    A --> D["Checkpoint Selection (optional)"]
    A --> E["Results Path Selection"]
    A --> F["Data Paths Input"]
    A --> G["Validation Paths Input"]
    A --> H["Number of Workers"]
    A --> I["Device IDs"]
    A --> J["Run Training Button"]
    
    J --> K["Output Window"]
    K --> L["Output Text"]
    K --> M["Open Results Folder Button"]
    
    subgraph "Model Types"
        B1["apollo"]
        B2["bandit/bandit_v2"]
        B3["bs_roformer"]
        B4["htdemucs"]
        B5["mdx23c"]
        B6["mel_band_roformer"]
        B7["scnet/scnet_unofficial"]
        B8["segm_models"]
        B9["swin_upernet"]
        B10["torchseg"]
    end
    
    B --- B1 & B2 & B3 & B4 & B5 & B6 & B7 & B8 & B9 & B10
```

When the "Run Training" button is clicked, the GUI constructs a command to run `train.py` with the specified parameters and executes it as a subprocess.

Sources: [gui-wx.py:211-260](), [gui-wx.py:403-450]()

## Inference Configuration

The Inference Configuration panel allows you to set up and perform audio source separation:

```mermaid
graph TD
    A["Inference Panel"] --> B["Model Type Selection"]
    A --> C["Preset Dropdown"]
    A --> D["+ Button (Save Preset)"]
    A --> E["Config File Selection"]
    A --> F["Checkpoint Selection"]
    A --> G["Input Folder Selection"]
    A --> H["Output Folder Selection"]
    A --> I["Extract Instrumental Checkbox"]
    A --> J["Run Inference Button"]
    
    J --> K["Output Window"]
    K --> L["Output Text"]
    K --> M["Open Output Folder Button"]
```

When the "Run Inference" button is clicked, the GUI constructs a command to run `inference.py` with the specified parameters and executes it as a subprocess.

Sources: [gui-wx.py:262-346](), [gui-wx.py:452-494]()

## Model Presets

The GUI allows you to save and load model configurations as presets:

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant Settings as "settings.json"
    
    User->>GUI: Configure model (Type, Config, Checkpoint)
    User->>GUI: Click "+" button
    GUI->>User: Prompt for preset name
    User->>GUI: Enter preset name
    GUI->>Settings: Save preset configuration
    
    User->>GUI: Later: Select preset from dropdown
    GUI->>Settings: Look up preset configuration
    GUI->>User: Update UI with preset parameters
```

Each preset stores:
- Model type
- Config file path
- Checkpoint file path

Presets are saved in the `settings.json` file along with other GUI settings.

Sources: [gui-wx.py:546-573](), [gui-wx.py:496-516]()

## Downloading Pre-trained Models

The "Download Models" button opens a web view displaying available pre-trained models:

```mermaid
graph TD
    A["Download Models Button"] --> B["DownloadModelsFrame"]
    B --> C["WebView Component"]
    C --> D["Models Listing Page"]
    D --> E["Model Config Files"]
    D --> F["Model Checkpoint Files"]
```

The web view loads a page containing links to model configurations and checkpoints. Right-clicking on these links allows you to save the files to your computer for use with the GUI.

Sources: [gui-wx.py:575-629](), [docs/gui.md:20-24]()

## Implementation Details

### Key Classes

The GUI is built using several key classes:

| Class | Purpose |
|-------|---------|
| `MainFrame` | Main window containing the UI |
| `CollapsiblePanel` | Expandable/collapsible panels for Training and Inference sections |
| `DownloadModelsFrame` | Window for model downloads |
| `DarkThemedTextCtrl` | Custom text control for the output window |
| `CustomToolTip` | Tooltip for help buttons |

Sources: [gui-wx.py:47-114](), [gui-wx.py:115-635](), [gui-wx.py:575-629]()

### Settings Management

The GUI saves all settings to a `settings.json` file, including:
- Selected model types
- File paths
- Worker counts and device IDs
- Saved model presets

These settings are loaded when the GUI starts, allowing users to continue where they left off.

Sources: [gui-wx.py:496-541]()

### Command Construction

When executing a training or inference operation, the GUI constructs a command line:

For training:
```python
cmd = [
    sys.executable, "train.py",
    "--model_type", model_type,
    "--config_path", config_path,
    "--results_path", results_path,
    "--data_path", *data_paths.split(';'),
    "--valid_path", *valid_paths.split(';'),
    "--num_workers", num_workers,
    "--device_ids", device_ids
]

if start_checkpoint:
    cmd += ["--start_check_point", start_checkpoint]
```

For inference:
```python
cmd = [
    sys.executable, "inference.py",
    "--model_type", model_type,
    "--config_path", config_path,
    "--input_folder", input_folder,
    "--store_dir", store_dir
]

if start_checkpoint:
    cmd += ["--start_check_point", start_checkpoint]

if extract_instrumental:
    cmd += ["--extract_instrumental"]
```

Sources: [gui-wx.py:429-441](), [gui-wx.py:473-485]()

## Usage Tips

- **Multiple Data Paths**: For training, you can specify multiple data paths by separating them with semicolons
- **Multiple GPUs**: For training on multiple GPUs, enter comma-separated device IDs (e.g., "0,1,2")
- **Extract Instrumental**: The checkbox in the inference panel adds the `--extract_instrumental` flag, which creates an instrumental track by subtracting vocals from the original
- **Preset Management**: The "+" button next to the preset dropdown saves the current configuration for quick access later

Sources: [gui-wx.py:429-441](), [gui-wx.py:473-485](), [gui-wx.py:546-573]()

## Troubleshooting

- If the GUI doesn't start, ensure wxPython is properly installed
- If training or inference fails, check the output window for error messages
- Ensure the selected model type matches the configuration file being used
- Make sure all file paths exist and are accessible
- For model downloading issues, manually download the files from the GitHub repository

Sources: [docs/gui.md:20-31]()