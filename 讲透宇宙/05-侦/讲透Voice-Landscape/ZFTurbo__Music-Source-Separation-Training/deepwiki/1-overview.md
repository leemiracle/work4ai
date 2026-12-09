<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 1 Overview · fetched 2026-12-09 -->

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

