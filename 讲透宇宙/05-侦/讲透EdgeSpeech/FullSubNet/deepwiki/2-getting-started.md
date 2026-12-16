<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/usage/getting_started.md](docs/source/usage/getting_started.md)
- [docs/source/usage/prerequisites.md](docs/source/usage/prerequisites.md)
- [docs/source/usage/presentation.md](docs/source/usage/presentation.md)
- [docs/source/usage/release.md](docs/source/usage/release.md)

</details>



This document provides an overview of the initial setup and basic usage workflows for the FullSubNet system. It covers system requirements, installation, dataset preparation, and the essential commands to train models and perform inference. For detailed information on each topic, refer to the subsection pages: [Prerequisites and Installation](#2.1), [Dataset Preparation](#2.2), [Quick Start: Training](#2.3), and [Quick Start: Inference](#2.4).

For in-depth coverage of model architectures, see [Model Architectures](#3). For advanced customization and extension, see [Advanced Topics](#8).

## Workflow Overview

The FullSubNet system follows a standard machine learning workflow consisting of four main phases:

```mermaid
graph LR
    Setup["Setup Phase<br/>━━━━━━━━━━━━━━━<br/>• Install dependencies<br/>• Clone repository<br/>• Create conda env"]
    
    Data["Data Phase<br/>━━━━━━━━━━━━━━━<br/>• Download DNS-2020<br/>• Download RIRs<br/>• Verify paths"]
    
    Train["Training Phase<br/>━━━━━━━━━━━━━━━<br/>• Configure train.toml<br/>• Run train.py<br/>• Monitor TensorBoard"]
    
    Infer["Inference Phase<br/>━━━━━━━━━━━━━━━<br/>• Configure inference.toml<br/>• Run inference.py<br/>• Evaluate metrics"]
    
    Setup --> Data
    Data --> Train
    Train --> Infer
    Infer -.->|Fine-tune| Train
```

**Sources**: [docs/source/usage/getting_started.md:1-116](), [docs/source/usage/prerequisites.md:1-59]()

## System Requirements

The FullSubNet system requires the following environment:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Operating System | Linux | Windows is not supported |
| Python | 3.10 | Specified in conda environment |
| PyTorch | 1.12.0 | Other versions may work but untested |
| CUDA | 11.3+ | Required for GPU training |
| Hardware | NVIDIA GPU | CPU training is not supported |
| Package Manager | Anaconda/Miniconda | Recommended for dependency management |

**Key Dependencies**:
- **Core**: `torch`, `torchvision`, `torchaudio`, `torch_complex`
- **Audio Processing**: `librosa`, `soundfile`, `pesq`, `pystoi`
- **Training Infrastructure**: `tensorboard`, `joblib`, `tqdm`
- **Configuration**: `toml`
- **Utilities**: `Cython`, `rich`, `matplotlib`

**Sources**: [docs/source/usage/prerequisites.md:1-9](), [README.md:13-14]()

## Installation Quick Reference

The installation process follows these steps:

```mermaid
graph TB
    Clone["git clone<br/>haoxiangsnr/FullSubNet"]
    
    CondaEnv["conda create<br/>--name FullSubNet<br/>python=3.10"]
    
    CondaPkg["conda install<br/>pytorch torchvision<br/>torchaudio cudatoolkit<br/>tensorboard joblib"]
    
    PipPkg["pip install<br/>Cython librosa pesq<br/>pystoi tqdm toml<br/>torch_complex rich"]
    
    PipPesq["pip install<br/>python-pesq from GitHub"]
    
    Verify["Verify Installation<br/>python -c 'import torch'"]
    
    Clone --> CondaEnv
    CondaEnv --> CondaPkg
    CondaPkg --> PipPkg
    PipPkg --> PipPesq
    PipPesq --> Verify
```

**Basic Installation Commands**:

```bash
# Clone repository
git clone https://github.com/haoxiangsnr/FullSubNet
cd FullSubNet

# Create conda environment
conda create --name FullSubNet python=3.10
conda activate FullSubNet

# Install conda packages
conda install pytorch torchvision torchaudio cudatoolkit=11.3 -c pytorch
conda install tensorboard joblib matplotlib -c conda-forge

# Install pip packages
pip install Cython
pip install librosa tbb tensorboard joblib matplotlib pesq pystoi tqdm toml torch_complex rich
pip install https://github.com/vBaiCai/python-pesq/archive/master.zip
```

For complete installation instructions including troubleshooting, see [Prerequisites and Installation](#2.1).

**Sources**: [docs/source/usage/prerequisites.md:10-59]()

## Dataset Requirements

The FullSubNet system requires two types of data:

### DNS-INTERSPEECH-2020 Dataset

| Component | Description | Quantity |
|-----------|-------------|----------|
| Clean Speech | 30-second clips | 65,000 clips |
| Noise | 10-second clips | 65,000 clips |
| Source | Microsoft DNS Challenge | INTERSPEECH 2020 branch |

**Download Location**: [https://github.com/microsoft/DNS-Challenge.git](https://github.com/microsoft/DNS-Challenge.git)

**Important**: The DNS Challenge repository has multiple branches. The `interspeech2020` branch contains the dataset used for the reported results in the FullSubNet paper.

### Room Impulse Responses (RIRs)

The RIRs are pre-packaged and available from the [GitHub Releases page](https://github.com/haoxiangsnr/FullSubNet/releases). The package includes:

- **rir/** directory: Single-channel RIRs extracted from source datasets
- **rir.txt** file: List of RIR file paths (must be modified for your system)

**Sources**:
- Multichannel Impulse Response Database
- The REVERB Challenge dataset

For detailed dataset preparation instructions, see [Dataset Preparation](#2.2).

**Sources**: [docs/source/usage/getting_started.md:3-15](), [docs/source/usage/release.md:23-28]()

## Directory Structure and Key Files

The FullSubNet repository is organized around recipes (experiment configurations) for specific datasets:

```mermaid
graph TB
    Root["FullSubNet/<br/>(repository root)"]
    
    Recipes["recipes/"]
    DNS["dns_interspeech_2020/"]
    Tools["tools/"]
    AudioZen["audio_zen/"]
    
    TrainPy["train.py<br/>Training entry point"]
    InferPy["inference.py<br/>Inference entry point"]
    
    FullSubNetDir["fullsubnet/"]
    FastDir["fast_fullsubnet/"]
    ImprovedDir["improved_fullsubnet/"]
    BaselineDir["fullband_baseline/"]
    
    TrainToml["train.toml<br/>Training configuration"]
    InferToml["inference.toml<br/>Inference configuration"]
    ModelPy["model.py<br/>Model architecture"]
    TrainerPy["trainer.py<br/>Training logic"]
    
    CalcMetrics["calculate_metrics.py<br/>Metric computation"]
    Preprocess["preprocessing_dataset.py<br/>Data curation"]
    
    Core["Core infrastructure:<br/>BaseTrainer, BaseModel,<br/>BaseInferencer"]
    
    Root --> Recipes
    Root --> Tools
    Root --> AudioZen
    
    Recipes --> DNS
    DNS --> TrainPy
    DNS --> InferPy
    DNS --> FullSubNetDir
    DNS --> FastDir
    DNS --> ImprovedDir
    DNS --> BaselineDir
    
    FullSubNetDir --> TrainToml
    FullSubNetDir --> InferToml
    FullSubNetDir --> ModelPy
    FullSubNetDir --> TrainerPy
    
    Tools --> CalcMetrics
    Tools --> Preprocess
    
    AudioZen --> Core
```

**Key Directories**:

| Path | Purpose |
|------|---------|
| `recipes/dns_interspeech_2020/` | Experiment configurations for DNS dataset |
| `recipes/dns_interspeech_2020/fullsubnet/` | FullSubNet model configuration and code |
| `recipes/dns_interspeech_2020/fast_fullsubnet/` | Fast FullSubNet variant |
| `recipes/dns_interspeech_2020/improved_fullsubnet/` | Improved FullSubNet variant |
| `recipes/dns_interspeech_2020/fullband_baseline/` | Baseline model |
| `audio_zen/` | Core infrastructure (trainers, models, datasets) |
| `tools/` | Utility scripts for metrics and preprocessing |

**Key Files**:

| File | Purpose |
|------|---------|
| `train.py` | Training entry point (uses `torchrun` for distributed training) |
| `inference.py` | Inference entry point (enhances noisy audio) |
| `train.toml` | Training configuration (model, dataset, optimizer, etc.) |
| `inference.toml` | Inference configuration (model checkpoint, input/output paths) |
| `model.py` | Model architecture definition |
| `trainer.py` | Recipe-specific training logic |

**Sources**: [docs/source/usage/getting_started.md:17-41](), [README.md:22-32]()

## Training Overview

Training a FullSubNet model involves the following workflow:

```mermaid
graph LR
    Config["Edit train.toml<br/>━━━━━━━━━━━━━━━<br/>• Dataset paths<br/>• Model parameters<br/>• Training settings"]
    
    Launch["Launch training<br/>━━━━━━━━━━━━━━━<br/>torchrun<br/>--nproc_per_node=2<br/>train.py -C train.toml"]
    
    Monitor["Monitor progress<br/>━━━━━━━━━━━━━━━<br/>tensorboard<br/>--logdir save_dir/train"]
    
    Checkpoint["Checkpoints saved<br/>━━━━━━━━━━━━━━━<br/>save_dir/train/<br/>checkpoints/<br/>• latest_model.tar<br/>• best_model.tar"]
    
    Config --> Launch
    Launch --> Monitor
    Launch --> Checkpoint
    Monitor -.->|View| Checkpoint
```

**Basic Training Command**:

```bash
# Navigate to recipe directory
cd recipes/dns_interspeech_2020

# Train FullSubNet with 2 GPUs
CUDA_VISIBLE_DEVICES=0,1 torchrun --standalone --nnodes=1 --nproc_per_node=2 \
  train.py -C fullsubnet/train.toml

# Train Fullband Baseline with 1 GPU
CUDA_VISIBLE_DEVICES=0 torchrun --standalone --nnodes=1 --nproc_per_node=1 \
  train.py -C fullband_baseline/train.toml

# Resume training from checkpoint
torchrun --standalone --nnodes=1 --nproc_per_node=2 \
  train.py -C fullsubnet/train.toml -R
```

**Training Output Structure**:

If `save_dir = "~/Experiments/FullSubNet"` in `train.toml`, the following structure is created:

```
~/Experiments/FullSubNet/train/
├── logs/                    # TensorBoard data
│   ├── events.out.tfevents  # Loss curves
│   └── ...                  # Audio samples, spectrograms
├── checkpoints/             # Model checkpoints
│   ├── latest_model.tar     # Most recent checkpoint
│   ├── best_model.tar       # Best validation performance
│   └── model_epoch_*.pth    # Per-epoch checkpoints
└── train.toml               # Backup of configuration
```

**Monitoring Training**:

```bash
# View TensorBoard logs
tensorboard --logdir ~/Experiments/FullSubNet/train --port 6006
```

TensorBoard displays:
- **Scalars**: Training/validation loss curves
- **Audio**: Enhanced audio samples during validation
- **Images**: Magnitude spectrogram comparisons

For detailed training configuration and advanced options, see [Quick Start: Training](#2.3) and [Training System](#4).

**Sources**: [docs/source/usage/getting_started.md:19-62]()

## Inference Overview

Inference uses a trained model to enhance noisy audio:

```mermaid
graph LR
    PrepConfig["Prepare inference.toml<br/>━━━━━━━━━━━━━━━<br/>• dataset_dir_list<br/>• sample_rate<br/>• inference_type"]
    
    PrepModel["Prepare checkpoint<br/>━━━━━━━━━━━━━━━<br/>• best_model.tar<br/>  from training<br/>• OR pre-trained<br/>  from releases"]
    
    RunInfer["Run inference<br/>━━━━━━━━━━━━━━━<br/>python inference.py<br/>-C inference.toml<br/>-M checkpoint.tar<br/>-O output_dir"]
    
    Enhanced["Enhanced audio<br/>━━━━━━━━━━━━━━━<br/>output_dir/<br/>• enhanced_*.wav<br/>• Same structure<br/>  as input"]
    
    PrepConfig --> RunInfer
    PrepModel --> RunInfer
    RunInfer --> Enhanced
```

**Basic Inference Command**:

```bash
# Navigate to recipe directory
cd recipes/dns_interspeech_2020

# Run inference with trained model
python inference.py \
  -C fullsubnet/inference.toml \
  -M ~/Experiments/FullSubNet/train/checkpoints/best_model.tar \
  -O ~/Experiments/FullSubNet/enhanced

# Run inference with pre-trained model
python inference.py \
  -C fullsubnet/inference.toml \
  -M ~/Downloads/fullsubnet_best_model_58epochs.tar \
  -O ~/Experiments/FullSubNet/enhanced
```

**Inference Configuration** (`inference.toml`):

Key sections to configure:

```toml
[dataset.args]
dataset_dir_list = [
    "/path/to/noisy/audio/dataset_1/",
    "/path/to/noisy/audio/dataset_2/",
]
sr = 16000  # Sample rate

[acoustics]
n_fft = 512
hop_length = 256
win_length = 512
```

**Using Pre-trained Models**:

Pre-trained checkpoints are available on the [Releases page](https://github.com/haoxiangsnr/FullSubNet/releases). Two models are provided:

| Model | Epoch | Normalization | Performance (With Reverb) |
|-------|-------|---------------|---------------------------|
| Original | 58 | Offline Laplace | WB-PESQ: 2.987, SI-SDR: 15.756 |
| Cumulative Norm | - | Cumulative Laplace | WB-PESQ: 2.978, SI-SDR: 15.820 |

For detailed inference configuration and options, see [Quick Start: Inference](#2.4) and [Inference System](#5).

**Sources**: [docs/source/usage/getting_started.md:64-99](), [docs/source/usage/release.md:3-21]()

## Evaluating Results

After inference, compute objective quality metrics using `calculate_metrics.py`:

```mermaid
graph LR
    Reference["Reference audio<br/>━━━━━━━━━━━━━━━<br/>Clean speech<br/>directory"]
    
    Enhanced["Enhanced audio<br/>━━━━━━━━━━━━━━━<br/>Inference output<br/>directory"]
    
    CalcMetrics["calculate_metrics.py<br/>━━━━━━━━━━━━━━━<br/>-R reference_dir<br/>-E enhanced_dir<br/>-M SI_SDR,STOI,<br/>   WB_PESQ,NB_PESQ<br/>-S DNS_1"]
    
    Results["Metric results<br/>━━━━━━━━━━━━━━━<br/>• Per-file scores<br/>• Mean scores<br/>• Excel export"]
    
    Reference --> CalcMetrics
    Enhanced --> CalcMetrics
    CalcMetrics --> Results
```

**Computing Metrics Command**:

```bash
# Navigate to repository root
cd FullSubNet

# Calculate metrics for DNS-INTERSPEECH-2020 dataset
python tools/calculate_metrics.py \
  -R /path/to/clean/reference/ \
  -E ~/Experiments/FullSubNet/enhanced/ \
  -M SI_SDR,STOI,WB_PESQ,NB_PESQ \
  -S DNS_1
```

**Supported Metrics**:

| Metric | Full Name | Range | Higher is Better |
|--------|-----------|-------|------------------|
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | (-∞, ∞) dB | Yes |
| STOI | Short-Time Objective Intelligibility | [0, 1] | Yes |
| WB-PESQ | Wideband Perceptual Evaluation of Speech Quality | [1, 4.5] | Yes |
| NB-PESQ | Narrowband PESQ | [1, 4.5] | Yes |

The `-S` parameter specifies the dataset type for proper file alignment:
- `DNS_1`: DNS-INTERSPEECH-2020 dataset
- Add custom dataset handlers in [tools/calculate_metrics.py:1-200]()

For detailed metric computation and interpretation, see [Evaluation and Metrics](#7).

**Sources**: [docs/source/usage/getting_started.md:101-115]()

## Next Steps

After completing the basic setup and running your first training/inference:

1. **Explore Model Variants**: Try different architectures (Fast FullSubNet, Improved FullSubNet) by changing the `-C` parameter to point to their respective `train.toml` files. See [Model Variants](#1.2) for comparisons.

2. **Customize Training**: Modify `train.toml` to adjust hyperparameters, change the model architecture, or use different normalization strategies. See [Training Configuration](#4.1).

3. **Understand the Architecture**: Learn about the full-band and sub-band fusion mechanism, frequency unfolding, and complex ratio masking. See [Model Architectures](#3).

4. **Extend the System**: Implement custom models, datasets, or training procedures using the plugin architecture. See [Advanced Topics](#8).

5. **Optimize Performance**: Configure distributed training across multiple GPUs, adjust batch sizes, and tune learning rates. See [Distributed Training](#4.5).

6. **Deploy Models**: Learn about model checkpointing, loading pre-trained weights, and inference optimizations. See [Working with Pre-trained Models](#5.4).

**Sources**: [docs/source/usage/getting_started.md:1-116](), [README.md:18-32]()

---

