<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/usage/getting_started.md](docs/source/usage/getting_started.md)
- [docs/source/usage/prerequisites.md](docs/source/usage/prerequisites.md)
- [docs/source/usage/presentation.md](docs/source/usage/presentation.md)
- [docs/source/usage/release.md](docs/source/usage/release.md)
- [recipes/dns_interspeech_2020/fast_fullsubnet/__init__.py](recipes/dns_interspeech_2020/fast_fullsubnet/__init__.py)
- [recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml](recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml)
- [recipes/dns_interspeech_2020/fast_fullsubnet/model.py](recipes/dns_interspeech_2020/fast_fullsubnet/model.py)
- [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml](recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml)
- [recipes/dns_interspeech_2020/fast_fullsubnet/trainer.py](recipes/dns_interspeech_2020/fast_fullsubnet/trainer.py)

</details>



This document provides a high-level introduction to the FullSubNet speech enhancement system, its core architecture, and the major components within the codebase. FullSubNet is a deep learning-based system for real-time single-channel speech enhancement that combines full-band and sub-band spectral processing.

For detailed information about setting up and running the system, see [Getting Started](#2). For in-depth model architecture details, see [Model Architectures](#3). For training and inference procedures, see [Training System](#4) and [Inference System](#5).

## Purpose and Scope

FullSubNet addresses the problem of removing noise from speech signals in real-time applications. The system processes noisy audio spectrograms using neural networks to predict enhancement masks that, when applied, recover clean speech. The codebase provides:

- Multiple model architectures with different speed/accuracy tradeoffs
- Complete training infrastructure with distributed GPU support
- Inference pipeline for audio enhancement
- Evaluation metrics and tools

The target use case is single-channel speech enhancement on 16 KHz audio (with high sample rate support in improved variants).

**Sources:** [README.md:1-53](), [docs/source/index.rst:1-32]()

## Repository Structure

The codebase is organized into three primary layers: a core library (`audio_zen`), recipe-specific implementations, and utility tools.

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>Documentation entry point"]
        LICENSE["LICENSE<br/>MIT License"]
    end
    
    subgraph "audio_zen/ - Core Library"
        acoustics["acoustics/<br/>STFT, masking, normalization"]
        models["model/<br/>BaseModel, modules"]
        trainer["trainer/<br/>BaseTrainer infrastructure"]
        inferencer["inferencer/<br/>BaseInferencer"]
        dataset["dataset/<br/>BaseDataset"]
        metrics_mod["metric/<br/>PESQ, STOI, SI-SDR"]
    end
    
    subgraph "recipes/dns_interspeech_2020/ - DNS Recipe"
        train_py["train.py<br/>Training entry point"]
        inference_py["inference.py<br/>Inference entry point"]
        
        subgraph "fullsubnet/"
            fsn_model["model.py<br/>FullSubNet architecture"]
            fsn_trainer["trainer.py<br/>Recipe trainer"]
            fsn_train_toml["train.toml<br/>Training config"]
            fsn_infer_toml["inference.toml<br/>Inference config"]
        end
        
        subgraph "fast_fullsubnet/"
            fast_model["model.py<br/>Fast variant"]
            fast_trainer["trainer.py"]
            fast_configs["train.toml<br/>inference.toml"]
        end
        
        subgraph "improved_fullsubnet/"
            improved_model["model.py<br/>Improved variant"]
            improved_configs["Configuration files"]
        end
        
        subgraph "fullband_baseline/"
            baseline_model["model.py<br/>Baseline model"]
            baseline_configs["Configuration files"]
        end
        
        dataset_train["dataset_train.py<br/>Training dataset"]
        dataset_valid["dataset_validation.py<br/>Validation dataset"]
        dataset_infer["dataset_inference.py<br/>Inference dataset"]
        inferencer_impl["inferencer.py<br/>Recipe inferencer"]
    end
    
    subgraph "tools/ - Utilities"
        calc_metrics["calculate_metrics.py<br/>Batch metric computation"]
        preprocess["preprocessing_dataset.py<br/>Dataset curation"]
    end
    
    subgraph "docs/ - Documentation"
        sphinx["source/<br/>Sphinx documentation"]
    end
    
    README --> docs
    
    train_py --> fsn_model
    train_py --> fsn_trainer
    train_py --> dataset_train
    
    inference_py --> fsn_model
    inference_py --> inferencer_impl
    inference_py --> dataset_infer
    
    fsn_model --> models
    fsn_trainer --> trainer
    inferencer_impl --> inferencer
    
    acoustics --> fsn_model
    acoustics --> fsn_trainer
    metrics_mod --> fsn_trainer
    
    fast_model --> models
    improved_model --> models
    baseline_model --> models
```

**Key directories:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `audio_zen/` | Core library with reusable components | `model/`, `trainer/`, `acoustics/`, `metric/` |
| `recipes/dns_interspeech_2020/` | Complete training/inference implementation for DNS dataset | `train.py`, `inference.py`, model variants |
| `recipes/dns_interspeech_2020/{variant}/` | Model-specific implementations | `model.py`, `trainer.py`, `train.toml`, `inference.toml` |
| `tools/` | Standalone utility scripts | `calculate_metrics.py`, `preprocessing_dataset.py` |
| `docs/` | Sphinx-based documentation | `source/usage/`, `source/reference/` |

**Sources:** [README.md:1-53](), [docs/source/usage/getting_started.md:1-116](), [docs/source/usage/prerequisites.md:1-59]()

## Core Innovation: Full-Band and Sub-Band Fusion

FullSubNet's key innovation is the sequential combination of two complementary processing stages:

1. **Full-band Model**: Processes the entire frequency spectrum to capture global spectral context and long-distance cross-band dependencies
2. **Sub-band Model**: Processes individual frequency bins with local neighboring context to model signal stationarity and local spectral patterns

This dual-path architecture combines the strengths of both approaches while mitigating their individual weaknesses.

```mermaid
graph LR
    subgraph "Input"
        noisy["Noisy Magnitude<br/>Spectrogram<br/>[B, 1, F, T]"]
    end
    
    subgraph "Full-band Stage"
        fb_norm["Normalization<br/>offline_laplace_norm"]
        fb_lstm["SequenceModel<br/>LSTM/GRU<br/>hidden_size: 512"]
        fb_output["Full-band Output<br/>[B, 1, F, T]"]
    end
    
    subgraph "Sub-band Stage"
        unfold["freq_unfold<br/>Create overlapping<br/>frequency groups"]
        sb_norm["Normalization"]
        sb_lstm["SequenceModel<br/>LSTM/GRU<br/>hidden_size: 384"]
        sb_output["Sub-band Output<br/>[B, 2, F, T]"]
    end
    
    subgraph "Output"
        mask["Complex Ratio Mask<br/>cRM = [real, imag]"]
    end
    
    noisy --> fb_norm
    fb_norm --> fb_lstm
    fb_lstm --> fb_output
    
    noisy --> unfold
    fb_output --> unfold
    unfold --> sb_norm
    sb_norm --> sb_lstm
    sb_lstm --> sb_output
    
    sb_output --> mask
```

The full-band model (`fullband_model` in code) uses a recurrent neural network to process all frequency bins simultaneously, while the sub-band model (`subband_model`) processes frequency-unfolded features where each frequency bin is treated independently with its neighbors. For more details on this architecture, see [FullSubNet Architecture](#3.1).

**Sources:** [docs/source/index.rst:1-32](), [README.md:1-53]()

## Model Variants

The codebase includes four model variants optimized for different use cases:

| Variant | Primary Goal | Key Features | Implementation |
|---------|-------------|--------------|----------------|
| **FullSubNet** | Research baseline, accuracy | Original dual-path architecture, 15 neighbor frequencies, drop_band training | [recipes/dns_interspeech_2020/fullsubnet/model.py]() |
| **Fast FullSubNet** | Low-latency inference | Mel-scale preprocessing, encoder-bottleneck-decoder, temporal downsampling (2×) | [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:1-226]() |
| **Improved FullSubNet** | Production deployment | High sample rate support (48 KHz, 24 KHz), reduced compute | [recipes/dns_interspeech_2020/improved_fullsubnet/model.py]() |
| **Fullband Baseline** | Comparison reference | Single LSTM, no sub-band processing, simpler architecture | [recipes/dns_interspeech_2020/fullband_baseline/model.py]() |

Each variant inherits from `BaseModel` ([audio_zen/model/base_model.py]()) and shares common utilities for frequency unfolding, normalization, and weight initialization. See [Model Variants](#1.2) for detailed comparisons.

**Sources:** [README.md:22-32](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:1-226]()

## System Workflow

The FullSubNet system supports three primary workflows: training, inference, and evaluation.

```mermaid
graph TB
    subgraph "Training Workflow"
        train_config["train.toml<br/>Configuration file"]
        train_py["train.py<br/>Entry point"]
        trainer_class["Trainer class<br/>extends BaseTrainer"]
        model_train["Model instance"]
        dataset_train["Training Dataset<br/>Dynamic mixing"]
        checkpoints["Checkpoints<br/>best_model.tar<br/>latest_model.tar"]
        tensorboard["TensorBoard logs<br/>Loss, metrics, audio"]
        
        train_config --> train_py
        train_py --> trainer_class
        trainer_class --> model_train
        trainer_class --> dataset_train
        trainer_class --> checkpoints
        trainer_class --> tensorboard
    end
    
    subgraph "Inference Workflow"
        infer_config["inference.toml<br/>Configuration file"]
        infer_py["inference.py<br/>Entry point"]
        inferencer_class["BaseInferencer<br/>Model loading"]
        model_infer["Model instance<br/>from checkpoint"]
        dataset_infer["Inference Dataset<br/>Noisy audio files"]
        enhanced["Enhanced audio<br/>Output directory"]
        
        infer_config --> infer_py
        checkpoints --> model_infer
        infer_py --> inferencer_class
        inferencer_class --> model_infer
        inferencer_class --> dataset_infer
        inferencer_class --> enhanced
    end
    
    subgraph "Evaluation Workflow"
        calc_metrics_py["calculate_metrics.py<br/>Metrics computation"]
        reference["Reference audio<br/>Clean speech"]
        enhanced_eval["Enhanced audio"]
        metrics_out["Metrics results<br/>PESQ, STOI, SI-SDR"]
        
        enhanced --> enhanced_eval
        reference --> calc_metrics_py
        enhanced_eval --> calc_metrics_py
        calc_metrics_py --> metrics_out
    end
    
    style train_config fill:#f9f9f9
    style infer_config fill:#f9f9f9
    style checkpoints fill:#f9f9f9
```

### Training Workflow

1. **Configuration**: Define experiment parameters in `train.toml` including model architecture, dataset paths, training hyperparameters
2. **Execution**: Launch training with `torchrun` for distributed multi-GPU training
3. **Processing**: Dynamic audio mixing, STFT transformation, model forward pass, loss computation, backpropagation
4. **Monitoring**: TensorBoard logs track loss curves, validation metrics, audio samples, spectrograms
5. **Checkpointing**: Periodic model saves with best model selection based on validation metrics

See [Training System](#4) for complete details.

### Inference Workflow

1. **Configuration**: Specify checkpoint path, noisy audio directory, acoustic parameters in `inference.toml`
2. **Model Loading**: Load pre-trained weights from checkpoint, strip DDP prefixes if present
3. **Audio Processing**: Load noisy audio, apply STFT, run model inference, apply predicted mask, reconstruct via ISTFT
4. **Output**: Save enhanced audio to specified directory

See [Inference System](#5) for complete details.

### Evaluation Workflow

1. **Metric Computation**: Compare enhanced audio against reference clean speech using objective metrics
2. **Parallel Processing**: Use joblib to compute metrics across multiple files simultaneously (default 40 workers)
3. **Results Export**: Generate per-file and average metrics, export to Excel format

See [Evaluation and Metrics](#7) for complete details.

**Sources:** [docs/source/usage/getting_started.md:18-116](), [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml:1-95](), [recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml:1-39]()

## Configuration-Driven Architecture

FullSubNet uses TOML configuration files to control all aspects of training and inference, enabling a plugin-based architecture where components can be swapped without code modification.

```mermaid
graph TB
    subgraph "TOML Configuration File"
        meta["[meta]<br/>save_dir<br/>seed<br/>use_amp<br/>preloaded_model_path"]
        acoustics["[acoustics]<br/>n_fft: 512<br/>hop_length: 256<br/>win_length: 512<br/>sr: 16000"]
        model_config["[model]<br/>path: 'module.Model'<br/>args: {architecture params}"]
        dataset_config["[train_dataset]<br/>path: 'module.Dataset'<br/>args: {dataset params}<br/>dataloader: {batch config}"]
        optimizer_config["[optimizer]<br/>lr: 0.001<br/>beta1: 0.9<br/>beta2: 0.999"]
        trainer_config["[trainer]<br/>path: 'module.Trainer'<br/>train: {epochs, clip_grad}<br/>validation: {interval}<br/>visualization: {metrics}"]
        loss_config["[loss_function]<br/>name: 'mse_loss'<br/>args: {}"]
    end
    
    subgraph "Runtime Instantiation"
        init_module["initialize_module()<br/>Dynamic import & instantiation"]
        
        model_instance["Model Instance<br/>e.g., FullSubNet()"]
        dataset_instance["Dataset Instance<br/>e.g., Dataset()"]
        trainer_instance["Trainer Instance<br/>e.g., Trainer()"]
        optimizer_instance["Optimizer Instance<br/>torch.optim.Adam"]
        loss_instance["Loss Function<br/>torch.nn.MSELoss"]
    end
    
    model_config --> init_module
    dataset_config --> init_module
    trainer_config --> init_module
    
    init_module --> model_instance
    init_module --> dataset_instance
    init_module --> trainer_instance
    
    optimizer_config --> optimizer_instance
    loss_config --> loss_instance
    
    acoustics -.->|"Shared by all"| model_instance
    acoustics -.->|"Shared by all"| dataset_instance
    acoustics -.->|"Shared by all"| trainer_instance
    
    meta -.->|"Controls"| trainer_instance
```

The `initialize_module` function ([audio_zen/utils.py]()) uses the `path` field to dynamically import Python modules and instantiate classes with the provided `args`. This allows users to:

- Swap model architectures by changing `[model].path`
- Use custom datasets by changing `[train_dataset].path`
- Implement custom training logic by changing `[trainer].path`
- Add custom loss functions, normalization methods, and metrics

For details on extending the system, see [Plugin Architecture](#8.1) and related sections in [Advanced Topics](#8).

**Sources:** [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml:1-95](), [recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml:1-39]()

## Key Components and Code Entities

The following table maps high-level system concepts to their concrete implementations in the codebase:

| System Concept | Primary Code Entity | Location | Purpose |
|----------------|---------------------|----------|---------|
| Model base class | `BaseModel` | [audio_zen/model/base_model.py]() | Utilities, normalization, freq_unfold |
| Training infrastructure | `BaseTrainer` | [audio_zen/trainer/base_trainer.py]() | Distributed training, checkpointing, logging |
| Inference infrastructure | `BaseInferencer` | [audio_zen/inferencer/base_inferencer.py]() | Model loading, batch inference |
| STFT operations | `torch_stft`, `torch_istft` | [audio_zen/acoustics/feature.py]() | Time-frequency transforms |
| Mask construction | `build_complex_ideal_ratio_mask` | [audio_zen/acoustics/mask.py]() | Complex ratio mask (cIRM) targets |
| Normalization | `offline_laplace_norm`, `cumulative_laplace_norm` | [audio_zen/acoustics/feature.py]() | Spectrogram normalization |
| Metrics | `SI_SDR`, `STOI`, `PESQ` | [audio_zen/metric/]() | Objective quality evaluation |
| Dynamic loading | `initialize_module` | [audio_zen/utils.py]() | TOML-based instantiation |
| Sequence models | `SequenceModel` | [audio_zen/model/module/sequence_model.py]() | LSTM/GRU wrapper |
| Frequency unfolding | `BaseModel.freq_unfold` | [audio_zen/model/base_model.py]() | Create sub-band inputs |

**Sources:** [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:1-226](), [recipes/dns_interspeech_2020/fast_fullsubnet/trainer.py:1-177]()

## Pre-trained Models and Performance

Pre-trained model checkpoints are available from the [GitHub Releases page](https://github.com/haoxiangsnr/FullSubNet/releases). The original FullSubNet model (epoch 58) achieves the following performance on the DNS-INTERSPEECH-2020 test set:

| Test Condition | WB-PESQ | NB-PESQ | SI-SDR | STOI |
|----------------|---------|---------|--------|------|
| With Reverb | 2.987 | 3.496 | 15.756 | 0.926 |
| No Reverb | 2.889 | 3.385 | 17.635 | 0.964 |

A variant using cumulative normalization (for real-time/streaming applications) is also available:

| Test Condition | WB-PESQ | NB-PESQ | SI-SDR | STOI |
|----------------|---------|---------|--------|------|
| With Reverb (Cumulative) | 2.978 | 3.503 | 15.820 | 0.928 |
| No Reverb (Cumulative) | 2.863 | 3.376 | 17.913 | 0.964 |

For information on using pre-trained models, see [Working with Pre-trained Models](#5.4). For performance details across different variants, see [Model Variants](#1.2).

**Sources:** [docs/source/usage/release.md:1-33]()

## Next Steps

To begin using FullSubNet:

1. **Setup**: Install prerequisites and create conda environment - see [Prerequisites and Installation](#2.1)
2. **Data**: Download and prepare DNS-INTERSPEECH-2020 dataset - see [Dataset Preparation](#2.2)
3. **Training**: Run your first training experiment - see [Quick Start: Training](#2.3)
4. **Inference**: Enhance noisy audio with a trained model - see [Quick Start: Inference](#2.4)

For deeper understanding:

- **Architecture**: Learn about the dual-path processing - see [Model Architectures](#3)
- **Training**: Understand the training pipeline and distributed setup - see [Training System](#4)
- **Audio Processing**: Explore STFT, normalization, and augmentation - see [Audio Processing](#6)
- **Customization**: Extend the system with custom components - see [Advanced Topics](#8)

**Sources:** [README.md:1-53](), [docs/source/index.rst:1-32](), [docs/source/usage/prerequisites.md:1-59](), [docs/source/usage/getting_started.md:1-116]()

---

