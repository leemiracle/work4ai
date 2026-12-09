# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [asteroid/__init__.py](asteroid/__init__.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json](egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md](egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt](egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh](egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



Asteroid is a PyTorch-based audio source separation toolkit designed for researchers. It provides a modular and extensible framework for developing, training, and evaluating audio source separation models. This document provides a high-level overview of Asteroid's architecture and its core components.

For installation instructions, see [Installation](#1.1). For a quick start guide, see [Getting Started](#1.2).

## Purpose and Scope

Asteroid aims to enable fast experimentation on common audio source separation datasets by providing:

1. A modular architecture with reusable components
2. Support for multiple model architectures
3. Integration with PyTorch Lightning for efficient training
4. Ready-to-use recipes for reproducing research papers
5. Utilities for model sharing and evaluation

The framework is designed around the concept of audio source separation, which involves isolating individual sound sources (like voices or instruments) from a mixed audio signal.

Sources: [README.md:22-38](), [setup.py:33-34]()

## High-Level Architecture

Asteroid follows a modular architecture that separates different concerns into distinct components. Below is a diagram showing the main components and their relationships:

**Asteroid Framework Architecture**
```mermaid
graph TD
    A["Asteroid Framework"] --> B["Models"]
    A --> C["Training Framework"]
    A --> D["Data & Datasets"]
    A --> E["Evaluation & Metrics"]
    A --> F["DSP Components"]
    
    B --> B1["BaseModel"]
    B --> B2["Model Architectures"]
    B --> B3["Model Sharing"]
    
    B2 --> BC["ConvTasNet"]
    B2 --> BD["DPRNNTasNet"]
    B2 --> BE["DPTNet"]
    B2 --> BF["Other Models"]
    
    C --> C1["System Class"]
    C --> C2["Optimizers"]
    C --> C3["Schedulers"]
    
    D --> D1["Dataset Classes"]
    D --> D2["Data Loaders"]
    
    E --> E1["PITLossWrapper"]
    E --> E2["SDR-based Losses"]
    E --> E3["Metrics Calculation"]
    
    F --> F1["Filterbanks"]
    F --> F2["Beamforming"]
    F --> F3["Overlap-Add"]
```

Sources: [README.md:180-189](), [asteroid/__init__.py:3-31](), [setup.py:38-56]()

## Core Components

### Models

Asteroid provides various model architectures for audio source separation. Most models follow an encoder-masker-decoder pattern:

**Source Separation Model Pattern**
```mermaid
graph LR
    A["Input Audio"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Audio"]
    
    subgraph "BaseEncoderMaskerDecoder Pattern"
        B
        D
        F
        H
    end
```

The base models in Asteroid include:
- `BaseModel`: The fundamental model class that all models inherit from
- `ConvTasNet`: A fully-convolutional time-domain audio separation network
- `DPRNNTasNet`: Dual-path recurrent neural network for long sequence modeling
- `DPTNet`: Dual-path transformer network
- `LSTMTasNet`: LSTM-based separation network
- `DCUNet`: Dense convolutional network for audio source separation
- `DCCRNet`: Deep complex convolutional recurrent network
- Other specialized models

Sources: [asteroid/__init__.py:3-31](), [README.md:105-120]()

### Training Framework

Asteroid integrates with PyTorch Lightning for efficient training. The training workflow is organized as follows:

**Training Workflow**
```mermaid
flowchart TD
    A["Dataset"] --> B["DataLoader"]
    
    B --> C["System Class"]
    D["Model"] --> C
    E["Optimizer"] --> C
    F["Loss Function"] --> C
    G["Scheduler"] --> C
    
    C --> H["PyTorch Lightning Trainer"]
    
    H --> I["Training Loop"]
    H --> J["Validation"]
    H --> K["Checkpointing"]
    
    I --> L["Model Weights"]
    
    L --> M["Evaluation"]
    
    M --> N["Metrics"]
    N --> N1["SI-SDR"]
    N --> N2["SDR/SIR/SAR"]
    N --> N3["STOI/PESQ"]
    
    L --> O["Model Publishing"]
    O --> P["Zenodo"]
    O --> Q["Hugging Face Hub"]
```

A key component is the `PITLossWrapper`, which solves the permutation problem in source separation by finding the optimal assignment of estimated sources to reference sources.

Sources: [setup.py:47-52](), [CHANGELOG.md:142-147]()

### Source Separation Recipes

Asteroid provides recipes for reproducing research papers. A typical recipe structure includes:

**Recipe Structure**
```mermaid
graph TD
    A["run.sh"] --> B["Stage 0: Data Preparation"]
    B --> C["Stage 1: Dataset Generation"]
    C --> D["Stage 2: Metadata Creation"]
    D --> E["Stage 3: Training"]
    E --> F["Stage 4: Evaluation"]
    
    E --> G["train.py"]
    F --> H["eval.py"]
    
    I["conf.yml"] --> G
    I --> H
```

For example, the Multi-Decoder DPRNN recipe demonstrates a model for source separation with variable numbers of speakers:

```mermaid
graph TD
    A["MultiDecoderDPRNN"] --> B["Encoder"]
    A --> C["DPRNN_MultiStage"]
    A --> D["Decoder_Select"]
    
    C --> C1["Bottleneck"]
    C --> C2["DPRNNBlocks"]
    
    D --> D1["Selector Network"]
    D --> D2["Multiple Decoders"]
    
    D1 --> E["Speaker Count Estimation"]
    D2 --> F["Source Separation"]
```

This architecture can handle a variable number of speakers with high accuracy in speaker number classification.

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:1-12](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:47-162]()

## Supported Datasets

Asteroid supports numerous datasets for audio source separation:

| Dataset | Description | Task |
|---------|-------------|------|
| WSJ0-2mix/WSJ03mix | Two or three speaker mixtures | Speech separation |
| WHAM | Noisy speech mixtures | Speech separation in noise |
| WHAMR | Noisy and reverberant speech | Speech separation with dereverberation |
| LibriMix | Large-scale speech separation dataset | Speech separation |
| MUSDB18 | Music separation dataset | Music source separation |
| FUSS | Free Universal Sound Separation | General audio separation |
| Microsoft DNS Challenge | Dataset for speech enhancement | Speech denoising |

Sources: [README.md:122-133]()

## Model Sharing and Publishing

Asteroid integrates with:
- Hugging Face Hub for model sharing
- Zenodo for model publishing

This enables reproducible research and makes it easy to share and reuse pretrained models.

The framework provides utilities for downloading pretrained models:

```python
# List available models
asteroid.show_available_models()

# Load a pretrained model
model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM_sepclean")
```

Sources: [asteroid/__init__.py:10-19](), [setup.py:57-64]()

## Guiding Principles

Asteroid is designed with the following principles in mind:

1. **Modularity**: Building blocks are designed to be plugged together seamlessly. Filterbanks, encoders, maskers, decoders, and losses are all combined in a flexible way.

2. **Extensibility**: Extending Asteroid with new features is simple. New filterbanks, architectures, datasets, or recipes can be easily added.

3. **Reproducibility**: Recipes provide a way to reproduce results with data preparation, system design, training, and evaluation in a single script.

Sources: [README.md:180-189]()

## Dependencies

Asteroid depends on several key libraries:
- PyTorch: Core deep learning framework
- PyTorch Lightning: For organizing the training loop
- asteroid-filterbanks: For time-frequency transforms
- HuggingFace Hub: For model sharing
- PyYAML: For configuration files
- pandas: For data manipulation
- pb_bss_eval, torch_stoi: For evaluation metrics

Sources: [setup.py:38-56]()

This overview provides a high-level understanding of Asteroid's architecture and components. For more detailed information about specific components, refer to the respective documentation pages.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CHANGELOG.md](CHANGELOG.md)
- [asteroid/__init__.py](asteroid/__init__.py)
- [requirements.txt](requirements.txt)
- [requirements/install.txt](requirements/install.txt)
- [requirements/torchhub.txt](requirements/torchhub.txt)
- [setup.py](setup.py)
- [tests/dsp/overlap_add_test.py](tests/dsp/overlap_add_test.py)

</details>



This document provides instructions for installing Asteroid, a PyTorch-based audio source separation toolkit. This page focuses specifically on installation procedures and requirements. For information about using Asteroid after installation, see [Getting Started](#1.2).

## Prerequisites

Before installing Asteroid, ensure you have:

- Python 3.8, 3.9, or 3.10 (as specified in the setup.py classifiers)
- [PyTorch](https://pytorch.org/get-started/locally/) 2.0.0 or higher

Sources: [setup.py:68-74]()

## Installation Methods

### Standard Installation via PyPI

The simplest way to install Asteroid is through pip:

```bash
pip install asteroid
```

This installs the latest stable version along with all required dependencies.

### Installation from Source

To install the latest development version:

```bash
git clone https://github.com/asteroid-team/asteroid
cd asteroid
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing code changes to be immediately reflected without reinstallation.

Sources: [setup.py:27-76]()

## Dependency Structure

### Core and Supplementary Dependencies

```mermaid
graph TD
    A["asteroid"] --> B["Core Dependencies"]
    A --> C["Additional Dependencies"]
    
    B --> B1["torch (>=2.0.0)"]
    B --> B2["pytorch-lightning (>=2.0.0)"]
    B --> B3["asteroid-filterbanks (>=0.4.0)"]
    B --> B4["torchaudio (>=0.8.0)"]
    
    C --> C1["numpy (>=1.16.4)"]
    C --> C2["scipy (>=1.10.1)"]
    C --> C3["PyYAML (>=5.0)"]
    C --> C4["SoundFile (>=0.10.2)"]
    C --> C5["huggingface_hub (>=0.0.2)"]
    C --> C6["pb_bss_eval (>=0.0.2)"]
    C --> C7["torch_stoi (>=0.0.1)"]
    C --> C8["torch_optimizer"]
    C --> C9["julius"]
    C --> C10["pandas (>=0.23.4)"]
    C --> C11["torchmetrics (<=0.11.4)"]
```

Sources: [setup.py:38-56](), [requirements/install.txt:1-12](), [requirements/torchhub.txt:1-11]()

### Dependencies Explained

| Dependency | Purpose |
|------------|---------|
| torch | Main deep learning framework |
| pytorch-lightning | High-level interface for PyTorch, simplifying training loops |
| asteroid-filterbanks | Time-frequency transforms and filter-bank operations |
| torchaudio | Audio I/O and transformations |
| numpy/scipy | Numerical operations and signal processing |
| SoundFile | Audio file I/O |
| huggingface_hub | Access to pre-trained models from Hugging Face |
| pb_bss_eval | Evaluation metrics for source separation |
| torch_stoi | Short-Time Objective Intelligibility measure |
| torch_optimizer | Additional optimization algorithms |
| julius | Audio resampling and processing |
| PyYAML | Configuration file parsing |
| pandas | Data manipulation and analysis |
| torchmetrics | Performance metrics for PyTorch |

Sources: [setup.py:38-56]()

## Alternative Installation Methods

### TorchHub Minimal Installation

If you only need to use Asteroid models via PyTorch's Hub without installing the complete package:

```bash
pip install -r https://raw.githubusercontent.com/asteroid-team/asteroid/master/requirements/torchhub.txt
```

This installs only the minimal dependencies needed to load and run pre-trained models.

Sources: [requirements/torchhub.txt:1-11]()

### Conda Installation

Alternatively, create a Conda environment with all necessary dependencies:

```bash
git clone https://github.com/asteroid-team/asteroid
cd asteroid
conda env create -f environment.yml
conda activate asteroid
pip install -e .
```

Sources: [CHANGELOG.md:197-198]()

## Verifying Installation

To verify successful installation, run:

```bash
python -c "import asteroid; print(asteroid.__version__)"
```

You should see the version number of the installed Asteroid package (currently 0.7.1dev).

To check available pre-trained models:

```bash
python -c "import asteroid; asteroid.show_available_models()"
```

Sources: [asteroid/__init__.py:6-13](), [asteroid/__init__.py:10-19]()

## Installation in the Context of Asteroid Architecture

### Mapping Between Installation Components and Functional Modules

```mermaid
flowchart TD
    subgraph "Installation Structure"
        setup["setup.py"] --> req_install["requirements/install.txt"]
        setup --> req_torchhub["requirements/torchhub.txt"]
        pip_full["pip install asteroid"] --> full_install["Full Installation"]
        pip_min["pip install -r torchhub.txt"] --> min_install["Minimal Installation"]
    end
    
    subgraph "Asteroid Framework Components"
        models["Models\n(ConvTasNet, DPRNNTasNet, etc.)"]
        training["Training Framework\n(System, Lightning integration)"]
        data["Data & Datasets\n(LibriMix, WHAM, etc.)"]
        eval["Evaluation & Metrics\n(PITLossWrapper, SDR)"]
        dsp["DSP Components\n(Filterbanks, Overlap-Add)"]
    end
    
    full_install --> models
    full_install --> training
    full_install --> data
    full_install --> eval
    full_install --> dsp
    
    min_install --> models
```

Sources: [asteroid/__init__.py:3-4](), [setup.py:38-56](), [asteroid/dsp/overlap_add.py:5]()

The diagram shows how installation options correspond to functional components. Full installation gives access to all Asteroid capabilities, while minimal installation only provides model loading and inference.

## Breaking Changes in Installation Requirements

When upgrading Asteroid, be aware of these breaking changes in recent versions:

| Version | Breaking Changes in Requirements |
|---------|----------------------------------|
| 0.7.0   | Upgrade to PyTorch 2.0+ and PyTorch-Lightning 2.0+ |
| 0.6.1   | Limit torch and pytorch-lightning to 1.x |
| 0.6.0   | Upgrade to PyTorch-Lightning 1.5+ |
| 0.4.0   | Drop support for torch<1.8.0 |

Sources: [CHANGELOG.md:16-23](), [CHANGELOG.md:91-92](), [CHANGELOG.md:159-161](), [CHANGELOG.md:189-192]()

## Troubleshooting

### Common Installation Issues

1. **Dependency conflicts**: If you encounter conflicts, try `pip install asteroid --no-dependencies` and then manually install the dependencies with compatible versions.

2. **PyTorch installation issues**: Install PyTorch separately following the instructions on the [PyTorch website](https://pytorch.org/get-started/locally/) before installing Asteroid.

3. **CUDA compatibility**: Ensure your PyTorch version is compatible with your CUDA version.

4. **ImportError after installation**: Verify all dependencies are installed, especially if you used the `--no-dependencies` flag.

5. **Version mismatch errors**: Check the Breaking Changes table above to ensure you're using compatible versions of major dependencies.

Sources: [setup.py:38-56](), [CHANGELOG.md:16-23]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [asteroid/__init__.py](asteroid/__init__.py)
- [egs/fuss/baseline/run.sh](egs/fuss/baseline/run.sh)
- [egs/sms_wsj/CaCGMM/local/prepare_data.sh](egs/sms_wsj/CaCGMM/local/prepare_data.sh)
- [egs/sms_wsj/CaCGMM/run.sh](egs/sms_wsj/CaCGMM/run.sh)
- [egs/wham/ConvTasNet/run.sh](egs/wham/ConvTasNet/run.sh)
- [egs/wham/DPRNN/run.sh](egs/wham/DPRNN/run.sh)
- [egs/wham/DynamicMixing/run.sh](egs/wham/DynamicMixing/run.sh)
- [egs/wham/TwoStep/run.sh](egs/wham/TwoStep/run.sh)
- [egs/whamr/TasNet/run.sh](egs/whamr/TasNet/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json](egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md](egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt](egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh](egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py)
- [egs/wsj0-mix/DeepClustering/run.sh](egs/wsj0-mix/DeepClustering/run.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a quick start guide to using Asteroid for audio source separation. Asteroid is a PyTorch-based toolkit that enables fast experimentation with various source separation models and datasets. This guide will help you install Asteroid, use pretrained models, and run example recipes. For information on specific model architectures, see [Core Architecture](#2).

## Installation

Asteroid can be installed using several methods:

### Installation Methods

```mermaid
graph TD
    A["Installation Options"] --> B["pip install asteroid"]
    A --> C["From Source"]
    A --> D["Using conda"]
    
    C --> C1["git clone https://github.com/asteroid-team/asteroid"]
    C1 --> C2["cd asteroid"]
    C2 --> C3["pip install -e ."]
    
    D --> D1["git clone https://github.com/asteroid-team/asteroid"]
    D1 --> D2["cd asteroid"]
    D2 --> D3["conda env create -f environment.yml"]
    D3 --> D4["conda activate asteroid"]
```

Sources: [README.md:52-78](), [setup.py:27-76]()

### Dependencies

Asteroid requires several key dependencies:

```
torch>=2.0.0
asteroid-filterbanks>=0.4.0
pytorch-lightning>=2.0.0
SoundFile>=0.10.2
huggingface_hub>=0.0.2
```

For a complete list of dependencies, refer to the setup.py file.

Sources: [setup.py:38-55]()

## Quick Start: Using Pretrained Models

Asteroid provides easy access to pretrained models via its model hub functionality:

### Loading and Using a Model

```python
# Import a model architecture
from asteroid.models import ConvTasNet

# Load a pretrained model
model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM_sepclean")

# View available pretrained models
from asteroid import show_available_models
show_available_models()
```

Sources: [asteroid/__init__.py:10-19]()

### Audio Separation Workflow

```mermaid
graph TD
    A["Audio Mixture"] --> B["Load Audio (SoundFile)"]
    B --> C["Convert to Tensor (torch.tensor)"]
    C --> D["model.separate(waveform)"]
    D --> E["Separated Sources Tensor"]
    E --> F["Save Separated Sources (SoundFile)"]
    
    subgraph "Model Architecture (BaseEncoderMaskerDecoder)"
        G["Encoder/Filterbank"] --> H["Masker Network"]
        H --> I["Decoder/Filterbank"]
    end
    
    D --> G
    I --> E
```

Sources: [README.md:180-186]()

### Command Line Interface

Asteroid also provides a command-line interface for source separation:

```bash
# Separate sources in an audio file using a pretrained model
asteroid-infer --model="mpariente/ConvTasNet_WHAM_sepclean" --file="mixture.wav" --output="./separated"
```

Sources: [setup.py:57-63]()

## Running Recipes

Asteroid includes recipes to reproduce state-of-the-art models on standard datasets.

### Recipe Structure

```mermaid
graph TD
    A["run.sh"] --> B["Stage 0: Convert sphere files to wav"]
    B --> C["Stage 1: Generate dataset mixtures"]
    C --> D["Stage 2: Generate json metadata files"]
    D --> E["Stage 3: Training with train.py"]
    E --> F["Stage 4: Evaluation with eval.py"]
    
    G["CUDA_VISIBLE_DEVICES=0,1 ./run.sh"] --> A
    H["./run.sh --stage 3 --tag my_experiment"] --> |"Skip to training"| E
    
    E --> I["exp/train_MODEL_TAG/"]
    F --> J["Metrics: SI-SDR, SDR, etc."]
```

Sources: [egs/wham/ConvTasNet/run.sh:63-128](), [egs/wham/DPRNN/run.sh:66-133](), [egs/whamr/TasNet/run.sh:64-125]()

### Basic Recipe Usage

To run a recipe:

1. Navigate to a recipe directory:
```bash
cd egs/wham/ConvTasNet
```

2. Run the script:
```bash
./run.sh
```

The script will:
- Download and prepare the dataset if needed
- Train the model
- Evaluate performance

Most recipes follow a staged approach that you can control:

```bash
# Start from training stage with custom settings
./run.sh --stage 3 --tag my_experiment --task sep_clean --batch_size 8 --id 0,1
```

Sources: [egs/wham/ConvTasNet/run.sh:23-34](), [egs/wham/DPRNN/run.sh:22-33]()

### Available Recipes

Asteroid provides recipes for various source separation tasks and architectures:

| Recipe | Architecture | Dataset | Description |
|--------|--------------|---------|-------------|
| wham/ConvTasNet | ConvTasNet | WHAM | Speaker separation |
| wham/DPRNN | DPRNNTasNet | WHAM | Speaker separation with DPRNN |
| whamr/TasNet | TasNet | WHAMR | Separation with reverberation |
| wsj0-mix-var/Multi-Decoder-DPRNN | Multi-Decoder DPRNN | WSJ0-mix | Variable number of speakers |
| wsj0-mix/DeepClustering | Deep Clustering | WSJ0-mix | Embeddings-based separation |
| wham/TwoStep | Two-step model | WHAM | Two-stage optimization |

Sources: [README.md:105-118](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:1-67]()

## Training Your Own Model

You can train models using either recipes or custom scripts.

### Using a Recipe (Recommended)

1. Choose and modify a suitable recipe:
```bash
cd egs/wham/ConvTasNet
```

2. Edit parameters in run.sh or pass them as arguments:
```bash
./run.sh --batch_size 16 --epochs 200 --lr 0.001
```

The model training parameters are defined in each recipe's run.sh:

```bash
# Example training parameters from ConvTasNet recipe
batch_size=8
num_workers=8
lr=0.001
epochs=200
n_blocks=8
n_repeats=3
mask_nonlinear=relu
```

Sources: [egs/wham/ConvTasNet/run.sh:38-48](), [egs/wham/DPRNN/run.sh:38-51]()

### Model Performance Visualization

You can visualize training metrics using TensorBoard:

```bash
# Launch tensorboard
tensorboard --logdir exp/ --port 6006

# For remote machines, set up port forwarding
ssh -L 6006:localhost:6006 user@remote_machine
```

Then open http://localhost:6006/ in your browser.

Sources: [README.md:160-175]()

## Example: Separating Audio with Multi-Decoder DPRNN

For a more advanced example, here's how to use the Multi-Decoder DPRNN model that handles variable numbers of speakers:

```python
import torch
import torchaudio
from model import MultiDecoderDPRNN

# Load a mixture
mixture, sample_rate = torchaudio.load("mixture.wav")

# Load pretrained model
model = MultiDecoderDPRNN.from_pretrained("JunzheJosephZhu/MultiDecoderDPRNN").eval()

# Separate sources (model automatically detects number of speakers)
sources_est = model.separate(mixture)

# Save separated sources
for i, source in enumerate(sources_est):
    torchaudio.save(f"source_{i}.wav", source[None], sample_rate)
```

Or using the provided script:

```bash
python separate.py --wav_file mixture.wav
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py:1-29](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:11-30]()

## Next Steps

After getting started with Asteroid, you might want to explore:
- [Core Architecture](#2) for details on model architectures
- [Neural Network Components](#3) for masknet implementations
- [Audio Processing](#4) for DSP components like filterbanks
- [Training Framework](#5) for more on the PyTorch Lightning integration
- [Evaluation and Metrics](#6) for understanding performance metrics

Sources: [README.md:39-51]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [asteroid/__init__.py](asteroid/__init__.py)
- [asteroid/dsp/overlap_add.py](asteroid/dsp/overlap_add.py)
- [asteroid/models/__init__.py](asteroid/models/__init__.py)
- [asteroid/models/base_models.py](asteroid/models/base_models.py)
- [asteroid/separate.py](asteroid/separate.py)
- [asteroid/utils/deprecation_utils.py](asteroid/utils/deprecation_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/models/models_test.py](tests/models/models_test.py)
- [tests/utils/deprecation_utils_test.py](tests/utils/deprecation_utils_test.py)

</details>



This document details the foundational architecture of Asteroid, explaining how key components fit together to support audio source separation. It focuses on the base model classes, core architectural patterns, and the mechanisms for model creation, serialization, and separation. For information on specific model implementations, see [Model Implementations](#2.2), and for neural network components, see [Neural Network Components](#3).

## Overview of Asteroid's Architecture

Asteroid is a PyTorch-based audio source separation toolkit that follows a modular design pattern. Its core architecture is built around extensible base classes that standardize model interfaces while allowing flexible implementations of various separation algorithms.

```mermaid
graph TD
    A["Audio Input"] --> B["BaseModel"]
    B --> C["BaseEncoderMaskerDecoder"]
    C --> D["Specific Model Implementations"]
    D --> D1["ConvTasNet"]
    D --> D2["DPRNNTasNet"]
    D --> D3["DPTNet"]
    D --> D4["Other Models"]
    
    B --> E["Model Registry"]
    E -- "register_model()" --> F["Custom Models"]
    E -- "get()" --> G["Model Retrieval"]
    
    B --> H["separate()"]
    H --> I["torch_separate()"]
    H --> J["numpy_separate()"]
    H --> K["file_separate()"]
    
    L["LambdaOverlapAdd"] --> H
    M["DualPathProcessing"] --> D2
    M --> D3
```

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/models/__init__.py:1-64](), [asteroid/separate.py:20-219]()

## Base Model Classes

The foundation of Asteroid's architecture is built on two key base classes:

### BaseModel

`BaseModel` is the abstract base class for all source separation models in Asteroid. It defines the essential interface and functionality that all models must implement.

```mermaid
classDiagram
    class BaseModel {
        +sample_rate: float
        +in_channels: int
        +forward(*args, **kwargs)
        +forward_wav(wav, *args, **kwargs)
        +separate(*args, **kwargs)
        +torch_separate(*args, **kwargs)
        +numpy_separate(*args, **kwargs)
        +file_separate(*args, **kwargs)
        +from_pretrained(pretrained_model_conf_or_path)
        +serialize()
        +get_state_dict()
        +get_model_args()
    }
    
    BaseModel <|-- BaseEncoderMaskerDecoder
    BaseEncoderMaskerDecoder <|-- ConvTasNet
    BaseEncoderMaskerDecoder <|-- DPRNNTasNet
    BaseEncoderMaskerDecoder <|-- DPTNet
    BaseModel <|-- DeMask
    BaseModel <|-- DCUNet
    BaseModel <|-- DCCRNet
```

Key features of `BaseModel`:

1. **Separation Interface**: Provides a unified interface through the `separate` method family
2. **Model Serialization**: Handles model serialization and deserialization via `serialize` and `from_pretrained`
3. **Sample Rate Handling**: Tracks the operating sample rate for correct audio processing 

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/__init__.py:3-31]()

### BaseEncoderMaskerDecoder

`BaseEncoderMaskerDecoder` extends `BaseModel` and implements the encoder-masker-decoder pattern common to many source separation models.

```mermaid
classDiagram
    class BaseEncoderMaskerDecoder {
        +encoder: Encoder
        +masker: nn.Module
        +decoder: Decoder
        +encoder_activation: str
        +forward(wav)
        +forward_encoder(wav)
        +forward_masker(tf_rep)
        +apply_masks(tf_rep, est_masks)
        +forward_decoder(masked_tf_rep)
    }
    
    BaseEncoderMaskerDecoder --> Encoder: uses
    BaseEncoderMaskerDecoder --> Masker: uses
    BaseEncoderMaskerDecoder --> Decoder: uses
```

Key features of `BaseEncoderMaskerDecoder`:

1. **Modular Components**: Separates functionality into encoder, masker, and decoder components
2. **Forward Pipeline**: Implements a standard forward path that processes audio through these components
3. **Flexible Subclassing**: Allows model-specific implementations while maintaining a consistent interface

Sources: [asteroid/models/base_models.py:184-290]()

## The Encoder-Masker-Decoder Pattern

Most Asteroid models follow the encoder-masker-decoder pattern, which is a common architecture for audio source separation:

```mermaid
flowchart LR
    A["Input Audio\nwav"] --> B["Encoder\n(forward_encoder)"]
    B --> C["Time-Frequency\nRepresentation\ntf_rep"]
    C --> D["Masker Network\n(forward_masker)"]
    D --> E["Estimated Masks\nest_masks"]
    C --> F["Apply Masks\n(apply_masks)"]
    E --> F
    F --> G["Masked Representation\nmasked_tf_rep"]
    G --> H["Decoder\n(forward_decoder)"]
    H --> I["Separated Audio\ndecoded"]
```

The data flow through this pattern is:

1. **Encoding**: The encoder transforms the waveform into a latent representation (typically a time-frequency representation)
2. **Masking**: The masker network estimates separation masks
3. **Mask Application**: The masks are applied to the original representation
4. **Decoding**: The decoder transforms the masked representations back into separated waveforms

This pattern is implemented in the `forward` method of `BaseEncoderMaskerDecoder`, which orchestrates the entire separation process.

Sources: [asteroid/models/base_models.py:203-224]()

## Model Registry and Component Access

Asteroid implements a registry system for models and components, allowing them to be easily retrieved by name:

```mermaid
graph TD
    A["Models Registry"] --> B["register_model()"]
    A --> C["get()"]
    
    C --> D["ConvTasNet"]
    C --> E["DPRNNTasNet"] 
    C --> F["DPTNet"]
    C --> G["Other Models"]
    
    B --> H["Custom Models"]
```

The registry system enables:

1. **Dynamic Model Access**: Models can be retrieved by string identifiers, facilitating configuration-driven architecture
2. **Custom Model Registration**: User-defined models can be registered and accessed through the same interface
3. **Serialization Support**: Registered models can be correctly deserialized when loading pretrained models

Sources: [asteroid/models/__init__.py:34-64]()

## Model Serialization and Loading

Asteroid provides a robust system for saving and loading trained models:

```mermaid
flowchart TD
    A["Trained Model"] --> B["model.serialize()"]
    B --> C["Save Model Config\n- model_name\n- state_dict\n- model_args\n- infos"]
    
    D["Model Config"] --> E["BaseModel.from_pretrained()"]
    E --> F["Instantiate Model Class"]
    F --> G["Load State Dict"]
    G --> H["Restored Model"]
```

Key features:

1. **Standardized Serialization**: The `serialize` method creates a dictionary with all information needed to recreate the model
2. **Class Method Loading**: The `from_pretrained` class method can instantiate models from config dictionaries or paths
3. **Versioning Information**: Model metadata includes the versions of software used for training

Sources: [asteroid/models/base_models.py:92-181]()

## Separation Interfaces

Asteroid provides a flexible interface for separating audio sources through the `separate` function:

```mermaid
flowchart TD
    A["separate()"] --> B{"Input Type?"}
    B -- "torch.Tensor" --> C["torch_separate()"]
    B -- "numpy.ndarray" --> D["numpy_separate()"]
    B -- "filename (str)" --> E["file_separate()"]
    
    C --> F["model.forward_wav()"]
    D --> G["Convert to Tensor"] --> C
    E --> H["Load Audio File"] --> G
    
    F --> I["Separated Sources"]
    I --> J["Return as Tensor/Array\nor Save as Files"]
```

The separation interface supports:

1. **Multiple Input Types**: Handles PyTorch tensors, NumPy arrays, and filenames
2. **Automatic Resampling**: Can resample inputs if their sample rate doesn't match the model's
3. **File Saving**: Automatically saves separated sources when processing from files

Sources: [asteroid/separate.py:45-218]()

## Continuous Audio Processing

For processing long audio files that don't fit in memory, Asteroid provides specialized components:

### LambdaOverlapAdd

```mermaid
flowchart TD
    A["Long Audio Input"] --> B["Segment Audio\n(window_size, hop_size)"]
    B --> C["Process Each Segment\nwith model"]
    C --> D["Optional: Reorder Sources\nbetween segments"]
    D --> E["Apply Window Function"]
    E --> F["Overlap-Add Segments"]
    F --> G["Reconstructed Full Audio"]
```

`LambdaOverlapAdd` processes long audio files by:

1. Segmenting the input audio into overlapping chunks
2. Applying the separation model to each chunk
3. Optionally reordering sources between consecutive chunks for consistency
4. Combining the processed chunks using overlap-add technique

Sources: [asteroid/dsp/overlap_add.py:6-157]()

### DualPathProcessing

```mermaid
flowchart TD
    A["Input Features"] --> B["unfold()\nChunk into Segments"]
    B --> C["intra_process()\nProcess Within Chunks"]
    C --> D["inter_process()\nProcess Between Chunks"]
    D --> E["fold()\nRecombine Chunks"]
    E --> F["Output Features"]
```

`DualPathProcessing` is used by models like `DPRNNTasNet` and `DPTNet` to process feature representations in dual paths:

1. **Intra-Chunk Processing**: Processing within each chunk
2. **Inter-Chunk Processing**: Processing the relationships between chunks

This approach allows for efficient modeling of both local and global dependencies in the audio.

Sources: [asteroid/dsp/overlap_add.py:205-338]()

## Model Loading and Hub Integration

Asteroid integrates with external repositories for model sharing:

```mermaid
flowchart TD
    A["Model Hub"] --> B["BaseModel.from_pretrained()"]
    B --> C["Download Model\nif URL or ID"]
    C --> D["Load Model Config"]
    D --> E["Instantiate Model"]
    E --> F["Load State Dict"]
    F --> G["Ready-to-use Model"]
```

Key features:

1. **Hub Integration**: Models can be loaded from Hugging Face Hub or other repositories
2. **Configuration Handling**: Automatically processes model configurations to instantiate the correct architecture
3. **Versioning Support**: Records software versions for reproducibility

Sources: [asteroid/models/base_models.py:92-148]()

## System Architecture Integration

To illustrate how these core components fit together within the larger Asteroid ecosystem:

```mermaid
graph TD
    A["Audio Input"] --> B["BaseModel"]
    B --> C["Separation"]
    C --> D["Separated Audio"]
    
    B --> E["Training\n(PyTorch Lightning)"]
    E --> F["Trained Model"]
    F --> G["Model Serialization"]
    G --> H["Model Sharing"]
    
    I["Pretrained Models"] --> J["from_pretrained()"]
    J --> B
    
    K["Data / Datasets"] --> E
    L["Losses / Metrics"] --> E
```

This illustrates how the core architecture components (models, separation, serialization) interface with the broader aspects of the framework like training, data handling, and evaluation.

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/separate.py:20-219]()

---

# Page: Base Models

# Base Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/dsp/overlap_add.py](asteroid/dsp/overlap_add.py)
- [asteroid/models/__init__.py](asteroid/models/__init__.py)
- [asteroid/models/base_models.py](asteroid/models/base_models.py)
- [asteroid/separate.py](asteroid/separate.py)
- [asteroid/utils/deprecation_utils.py](asteroid/utils/deprecation_utils.py)
- [tests/models/models_test.py](tests/models/models_test.py)
- [tests/utils/deprecation_utils_test.py](tests/utils/deprecation_utils_test.py)

</details>



This page documents the foundational model classes in Asteroid that all source separation models inherit from. It covers the abstract base classes, their interfaces, and their relationships within the framework. For specific model implementations built on these base classes, see [Model Implementations](#2.2).

## Overview

Asteroid's base models provide a standardized interface for audio source separation models, with built-in functionality for model serialization, loading pretrained models, and performing separation on various input types (tensors, NumPy arrays, and audio files).

```mermaid
classDiagram
    class "torch.nn.Module" {
        +forward()
        +state_dict()
        +load_state_dict()
    }
    
    class "BaseModel" {
        +sample_rate: float
        +in_channels: Optional[int]
        +forward()
        +forward_wav()
        +separate()
        +torch_separate()
        +numpy_separate()
        +file_separate()
        +serialize()
        +get_model_args()
        +from_pretrained()
    }
    
    class "BaseEncoderMaskerDecoder" {
        +encoder
        +masker
        +decoder
        +encoder_activation
        +forward()
        +forward_encoder()
        +forward_masker()
        +apply_masks()
        +forward_decoder()
    }
    
    "torch.nn.Module" <|-- "BaseModel"
    "BaseModel" <|-- "BaseEncoderMaskerDecoder"
    "BaseEncoderMaskerDecoder" <|-- "ConvTasNet"
    "BaseEncoderMaskerDecoder" <|-- "DPRNNTasNet"
    "BaseEncoderMaskerDecoder" <|-- "DPTNet"
    
    note for "BaseEncoderMaskerDecoder" "Also known as BaseTasNet\nfor backward compatibility"
```

Sources: [asteroid/models/base_models.py:23-311](), [asteroid/models/__init__.py:1-64]()

## BaseModel Class

The `BaseModel` class is the primary abstract base class for all separation models in Asteroid. It inherits from PyTorch's `nn.Module` and adds functionality specific to audio source separation tasks.

### Initialization and Attributes

```python
class BaseModel(torch.nn.Module):
    def __init__(self, sample_rate: float, in_channels: Optional[int] = 1):
        super().__init__()
        self.__sample_rate = sample_rate
        self.in_channels = in_channels
```

Key attributes:
- `sample_rate`: Operating sample rate of the model (required)
- `in_channels`: Number of input channels (defaults to 1 for mono audio)

Sources: [asteroid/models/base_models.py:23-44]()

### Core Methods

The `BaseModel` class defines several key methods that must be implemented or can be used by subclasses:

- `forward()`: Abstract method that must be implemented by subclasses
- `forward_wav()`: Interface for waveform processing, calls `forward()` by default
- `get_model_args()`: Abstract method that must return arguments needed to re-instantiate the model

Sources: [asteroid/models/base_models.py:45-46](), [asteroid/models/base_models.py:78-89](), [asteroid/models/base_models.py:179-181]()

### Separation Interface

The `BaseModel` class integrates with Asteroid's separation API through several convenience methods:

```mermaid
flowchart TD
    A["User"] -->|"model.separate(wav)"| B["BaseModel.separate()"]
    B --> C{"Input type?"}
    C -->|"Filename"| D["file_separate()"]
    C -->|"NumPy array"| E["numpy_separate()"]
    C -->|"Torch tensor"| F["torch_separate()"]
    D --> G["Load audio file"]
    G --> H["Convert to tensor"]
    E --> H
    H --> I["model.forward_wav()"]
    F --> I
    I --> J["Return separated sources"]
```

Sources: [asteroid/models/base_models.py:62-76](), [asteroid/separate.py:45-89]()

### Serialization and Loading

The `BaseModel` class provides methods for model serialization and loading:

- `serialize()`: Converts the model to a dictionary representation
- `from_pretrained()`: Class method to load a model from a serialized representation

The serialization system stores:
- Model name
- State dictionary
- Model arguments
- Additional metadata including software versions

Sources: [asteroid/models/base_models.py:91-178]()

## BaseEncoderMaskerDecoder Class

The `BaseEncoderMaskerDecoder` class implements the encoder-masker-decoder architecture common to many source separation models like ConvTasNet and DPRNNTasNet.

### Architecture

```mermaid
flowchart LR
    A["Input Audio"] --> B["Encoder"]
    B --> |"Time-Frequency\nRepresentation"| C["Masker Network"]
    C --> |"Estimated\nMasks"| D["Apply Masks"]
    B --> |"Time-Frequency\nRepresentation"| D
    D --> |"Masked\nRepresentation"| E["Decoder"]
    E --> F["Separated Audio"]
    
    subgraph "BaseEncoderMaskerDecoder Components"
        B
        C
        D
        E
    end
```

Sources: [asteroid/models/base_models.py:184-290]()

### Initialization

```python
class BaseEncoderMaskerDecoder(BaseModel):
    def __init__(self, encoder, masker, decoder, encoder_activation=None):
        super().__init__(sample_rate=getattr(encoder, "sample_rate", None))
        self.encoder = encoder
        self.masker = masker
        self.decoder = decoder
        self.encoder_activation = encoder_activation
        self.enc_activation = activations.get(encoder_activation or "linear")()
```

Key components:
- `encoder`: Transforms waveform to time-frequency domain (typically a filterbank)
- `masker`: Neural network that estimates separation masks
- `decoder`: Transforms masked representations back to waveform
- `encoder_activation`: Optional activation function applied after encoding

Sources: [asteroid/models/base_models.py:195-202]()

### Forward Process

The forward process is implemented as a sequence of operations:

1. `forward_encoder()`: Applies the encoder to get a time-frequency representation
2. `forward_masker()`: Estimates masks using the masker network
3. `apply_masks()`: Applies the estimated masks to the time-frequency representation
4. `forward_decoder()`: Converts the masked representation back to time-domain

```python
def forward(self, wav):
    # Reshape input to 3D
    shape = jitable_shape(wav)
    wav = _unsqueeze_to_3d(wav)
    
    # Core processing pipeline
    tf_rep = self.forward_encoder(wav)
    est_masks = self.forward_masker(tf_rep)
    masked_tf_rep = self.apply_masks(tf_rep, est_masks)
    decoded = self.forward_decoder(masked_tf_rep)
    
    # Reshape output to match input shape
    reconstructed = pad_x_to_y(decoded, wav)
    return _shape_reconstructed(reconstructed, shape)
```

Sources: [asteroid/models/base_models.py:203-262]()

## Integration with the Asteroid Ecosystem

Base models integrate seamlessly with other components of the Asteroid framework.

### Model Registry

Models are registered with Asteroid's model registry, allowing them to be instantiated via string identifiers:

```python
from asteroid import models

# Get a model class by name
model_class = models.get("ConvTasNet")

# Register a custom model
models.register_model(MyCustomModel)
```

Sources: [asteroid/models/__init__.py:34-64]()

### Processing Long Audio with LambdaOverlapAdd

For processing long audio files that exceed the model's capacity, the `LambdaOverlapAdd` class wraps base models to process audio in chunks:

```mermaid
flowchart LR
    A["Long Audio"] --> B["Segment into Chunks"]
    B --> C["Process Each Chunk"]
    C --> D["Reorder Sources"]
    D --> E["Overlap-Add Reconstruction"]
    E --> F["Separated Sources"]
    
    subgraph "LambdaOverlapAdd"
    B
    C
    D
    E
    end
```

Sources: [asteroid/dsp/overlap_add.py:6-158]()

## Usage Examples

### Creating a Custom Model

A minimal example of creating a custom model by inheriting from `BaseModel`:

```python
class MyCustomModel(BaseModel):
    def __init__(self, n_src=2, sample_rate=8000):
        super().__init__(sample_rate=sample_rate)
        self.n_src = n_src
        # Initialize model components
        
    def forward(self, x):
        # Implementation of the separation logic
        return separated_sources
        
    def get_model_args(self):
        return {
            "n_src": self.n_src,
            "sample_rate": self.sample_rate
        }
```

### Creating an Encoder-Masker-Decoder Model

Example of creating a model using the `BaseEncoderMaskerDecoder` class:

```python
from asteroid_filterbanks import make_enc_dec
from asteroid.masknn import TDConvNet

class MyEMDModel(BaseEncoderMaskerDecoder):
    def __init__(self, n_src=2, sample_rate=8000):
        # Create encoder and decoder
        enc, dec = make_enc_dec("stft", n_filters=512)
        
        # Create masker network
        masker = TDConvNet(input_dim=512, n_src=n_src)
        
        # Initialize parent class
        super().__init__(enc, masker, dec, encoder_activation="relu")
```

### Separating Audio Sources

```python
# Create a model
model = ConvTasNet(n_src=2)

# Separate from a tensor
wav_tensor = torch.randn(1, 8000)  # [batch, time]
separated = model.separate(wav_tensor)  # [batch, n_src, time]

# Separate from a file
model.separate("mixture.wav")  # Saves to mixture_est1.wav, mixture_est2.wav
```

Sources: [tests/models/models_test.py:59-89]()

## Best Practices

### Sample Rate Handling

Always specify the correct sample rate when creating models:

```python
model = ConvTasNet(n_src=2, sample_rate=16000)
```

The sample rate is used for:
- File-based separation to ensure the correct processing
- Model sharing to document the expected input rate
- Automatic resampling when needed

Sources: [asteroid/models/base_models.py:47-60](), [asteroid/separate.py:122-175]()

### Serialization and Loading

When implementing a new model:

1. Always implement `get_model_args()` to return all parameters needed to reconstruct the model
2. Use `serialize()` to save your model in a standardized format
3. Use `from_pretrained()` to load models from saved configurations

```python
# Save a model
model_conf = model.serialize()
torch.save(model_conf, "my_model.pth")

# Load a model
loaded_model = MyModel.from_pretrained("my_model.pth")
```

Sources: [asteroid/models/base_models.py:150-178](), [asteroid/models/base_models.py:91-148]()

### Model Component Registration

When creating custom components, you can register them with Asteroid's component registry:

```python
from asteroid import models

# Register a custom model
models.register_model(MyCustomModel)

# Later use it by name
model_class = models.get("MyCustomModel")
```

Sources: [asteroid/models/__init__.py:34-46](), [tests/models/models_test.py:285-296]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



This page provides an overview of the concrete model implementations available in the Asteroid toolkit. These implementations represent state-of-the-art architectures for audio source separation tasks. For information about the base model classes that these implementations inherit from, see [Base Models](#2.1).

## Overview of the Encoder-Masker-Decoder Pattern

Most models in Asteroid follow an encoder-masker-decoder architecture pattern:

1. **Encoder**: Transforms time-domain audio into a latent representation (typically a time-frequency representation)
2. **Masker**: Estimates source separation masks from this representation
3. **Decoder**: Applies the masks and transforms back to the time domain

```mermaid
flowchart LR
    A["Input Mixture"] --> B["Encoder"]
    B --> C["Latent Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder"]
    H --> I["Separated Sources"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class B,D,F,H component
```

Sources: [asteroid/models/base_models.py](), [asteroid/masknn/convolutional.py:97-228]()

## Available Model Implementations

Asteroid offers several model implementations that follow the encoder-masker-decoder pattern, each using different architectures for the masker network:

```mermaid
flowchart TD
    BaseEncoderMaskerDecoder --> ConvTasNet
    BaseEncoderMaskerDecoder --> DPRNNTasNet
    BaseEncoderMaskerDecoder --> DPTNet
    BaseEncoderMaskerDecoder --> LSTMTasNet
    BaseEncoderMaskerDecoder --> SuDORMRFNet
    BaseEncoderMaskerDecoder --> SuDORMRFImprovedNet
    
    ConvTasNet --> |"uses"| TDConvNet["TDConvNet Masker"]
    DPRNNTasNet --> |"uses"| DPRNN["DPRNN Masker"]
    DPTNet --> |"uses"| DPTransformer["DPTransformer Masker"]
    LSTMTasNet --> |"uses"| LSTMMasker["LSTM Masker"]
    SuDORMRFNet --> |"uses"| SuDORMRF["SuDORMRF Masker"]
    SuDORMRFImprovedNet --> |"uses"| SuDORMRFImproved["SuDORMRFImproved Masker"]
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef masker fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    class ConvTasNet,DPRNNTasNet,DPTNet,LSTMTasNet,SuDORMRFNet,SuDORMRFImprovedNet model
    class TDConvNet,DPRNN,DPTransformer,LSTMMasker,SuDORMRF,SuDORMRFImproved masker
```

Sources: [asteroid/models/conv_tasnet.py](), [asteroid/models/dprnn_tasnet.py](), [asteroid/models/dptnet.py](), [asteroid/models/lstm_tasnet.py](), [asteroid/models/sudormrf.py](), [asteroid/masknn/__init__.py]()

### ConvTasNet

ConvTasNet is a time-domain audio separation network that uses a fully-convolutional architecture for mask estimation. It was introduced in the paper "Conv-TasNet: Surpassing Ideal Time-Frequency Magnitude Masking for Speech Separation" by Yi Luo and Nima Mesgarani.

Key features:
- Uses a Temporal Convolutional Network (TDConvNet) for mask estimation
- Employs dilated convolutions to model long-term dependencies
- Can use different types of normalization (gLN, cLN, BN)

```python
# Example instantiation
from asteroid.models import ConvTasNet

model = ConvTasNet(
    n_src=2,              # Number of sources to separate
    n_blocks=8,           # Number of convolutional blocks in each repeat
    n_repeats=3,          # Number of repeats
    bn_chan=128,          # Bottleneck channels
    hid_chan=512,         # Hidden channels in conv blocks
    skip_chan=128,        # Skip connection channels
    conv_kernel_size=3,   # Kernel size in convolutional blocks
    norm_type="gLN",      # Normalization type
    mask_act="sigmoid",   # Mask activation function
)
```

Sources: [asteroid/models/conv_tasnet.py:8-114](), [asteroid/masknn/convolutional.py:100-237]()

### DPRNNTasNet

DPRNNTasNet (Dual-Path Recurrent Neural Network TasNet) uses a combination of RNNs operating on both intra-chunk and inter-chunk paths to model both local and global dependencies in the latent representation. It was introduced in "Dual-path RNN: efficient long sequence modeling for time-domain single-channel speech separation" by Yi Luo et al.

Key features:
- Processes the latent representation in both time and feature dimensions
- Uses recurrent networks (LSTM/GRU/RNN) for sequence modeling
- Efficiently handles long sequences through its dual-path architecture

```python
# Example instantiation
from asteroid.models import DPRNNTasNet

model = DPRNNTasNet(
    n_src=2,              # Number of sources to separate
    n_repeats=6,          # Number of DPRNN blocks
    bn_chan=128,          # Bottleneck channels
    hid_size=128,         # Hidden size in RNN
    chunk_size=100,       # Chunk size for dual-path processing
    norm_type="gLN",      # Normalization type
    mask_act="sigmoid",   # Mask activation function
    rnn_type="LSTM",      # Type of RNN cell
    bidirectional=True,   # Bidirectional RNN
)
```

Sources: [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/masknn/recurrent.py:232-497]()

### DPTNet

DPTNet (Dual-Path Transformer Network) replaces the RNNs in DPRNNTasNet with Transformer modules for modeling dependencies. It was introduced in "Dual-Path Transformer Network: Direct Context-Aware Modeling for End-to-End Monaural Speech Separation" by Jingjing Chen et al.

Key features:
- Uses self-attention mechanisms instead of recurrent connections
- Maintains the dual-path architecture for efficient processing
- Generally better at capturing long-range dependencies than RNNs

```python
# Example instantiation
from asteroid.models import DPTNet

model = DPTNet(
    n_src=2,              # Number of sources to separate
    n_heads=4,            # Number of attention heads
    n_repeats=6,          # Number of transformer blocks
    ff_hid=256,           # Feed-forward hidden dimension
    chunk_size=100,       # Chunk size for dual-path processing
    norm_type="gLN",      # Normalization type
    mask_act="relu",      # Mask activation function
)
```

Sources: [asteroid/models/dptnet.py:6-105]()

### LSTMTasNet

LSTMTasNet is a simpler version of the TasNet architecture that uses LSTMs for mask estimation. It was introduced in "Real-time Single-channel Dereverberation and Separation with Time-domain Audio Separation Network" by Yi Luo et al.

Key features:
- Uses a gated convolutional encoder
- Employs stacked LSTM layers for mask estimation
- Simpler architecture compared to ConvTasNet and DPRNNTasNet

```python
# Example instantiation
from asteroid.models import LSTMTasNet

model = LSTMTasNet(
    n_src=2,              # Number of sources to separate
    hid_size=512,         # Hidden size in LSTM
    n_layers=4,           # Number of LSTM layers
    dropout=0.3,          # Dropout rate
    mask_act="sigmoid",   # Mask activation function
    bidirectional=True,   # Bidirectional LSTM
)
```

Sources: [asteroid/models/lstm_tasnet.py:10-111](), [asteroid/masknn/recurrent.py:500-591]()

### SuDORMRFNet

SuDORMRFNet (Sudo rm -rf Network) is an efficient architecture for universal audio source separation. It was introduced in "Sudo rm -rf: Efficient Networks for Universal Audio Source Separation" by Tzinis et al.

Key features:
- Uses a U-Net-style architecture with bottleneck blocks
- Employs upsampling and downsampling operations
- Designed to be computationally efficient while maintaining high performance

```python
# Example instantiation
from asteroid.models import SuDORMRFNet

model = SuDORMRFNet(
    n_src=2,              # Number of sources to separate
    bn_chan=128,          # Bottleneck channels
    num_blocks=16,        # Number of U-Blocks
    upsampling_depth=4,   # Depth of upsampling
    mask_act="softmax",   # Mask activation function
)
```

Sources: [asteroid/models/sudormrf.py:11-84](), [asteroid/masknn/convolutional.py:588-680]()

## Model Architecture Components

The following diagram illustrates the internal structure of a typical model implementation, showing how different components interact:

```mermaid
flowchart TD
    subgraph "Model"
        Encoder["Encoder (Filterbank)"]
        Masker["Masker Network"]
        Decoder["Decoder (Filterbank)"]
        
        Encoder --> Masker
        Masker --> Decoder
    end
    
    subgraph "Masker Implementations"
        TDConvNet["TDConvNet (ConvTasNet)"]
        DPRNN["DPRNN (DPRNNTasNet)"]
        DPTransformer["DPTransformer (DPTNet)"]
        LSTMMasker["LSTMMasker (LSTMTasNet)"]
        SuDORMRF["SuDORMRF (SuDORMRFNet)"]
    end
    
    subgraph "Encoder/Decoder Options"
        FreeFilterbank["Free Filterbank"]
        ParamSincFilterbank["Parametric Sinc Filterbank"]
        STFTFilterbank["STFT Filterbank"]
        AnalyticFreeFilterbank["Analytic Free Filterbank"]
    end
    
    Masker --> TDConvNet
    Masker --> DPRNN
    Masker --> DPTransformer
    Masker --> LSTMMasker
    Masker --> SuDORMRF
    
    Encoder --> FreeFilterbank
    Encoder --> ParamSincFilterbank
    Encoder --> STFTFilterbank
    Encoder --> AnalyticFreeFilterbank
    
    Decoder --> FreeFilterbank
    Decoder --> ParamSincFilterbank
    Decoder --> STFTFilterbank
    Decoder --> AnalyticFreeFilterbank
```

Sources: [asteroid/models/conv_tasnet.py](), [asteroid/models/dprnn_tasnet.py](), [asteroid/models/dptnet.py](), [asteroid/models/lstm_tasnet.py](), [asteroid/models/sudormrf.py]()

## Model Configuration Parameters

Most models share a common set of parameters, with some model-specific variations:

| Parameter | Description | Used in |
|-----------|-------------|---------|
| `n_src` | Number of sources to separate | All models |
| `out_chan` | Number of output channels in the masks | All models |
| `fb_name` | Filterbank name (e.g., 'free', 'stft', 'param_sinc') | All models |
| `n_filters` | Number of filters in the filterbank | All models |
| `kernel_size` | Kernel size of the convolutional filters | All models |
| `stride` | Stride of the convolution | All models |
| `norm_type` | Type of normalization ('gLN', 'cLN', 'BN') | All models |
| `mask_act` | Activation function for mask generation | All models |
| `n_blocks` | Number of convolutional blocks | ConvTasNet |
| `n_repeats` | Number of repeated blocks | ConvTasNet, DPRNNTasNet, DPTNet |
| `bn_chan` | Bottleneck channels | ConvTasNet, DPRNNTasNet, SuDORMRFNet |
| `hid_chan` | Hidden channels in convolutional blocks | ConvTasNet |
| `skip_chan` | Skip connection channels | ConvTasNet |
| `hid_size` | Hidden size in RNN | DPRNNTasNet, LSTMTasNet |
| `chunk_size` | Chunk size for dual-path processing | DPRNNTasNet, DPTNet |
| `hop_size` | Hop size for dual-path processing | DPRNNTasNet, DPTNet |
| `bidirectional` | Whether to use bidirectional RNNs | DPRNNTasNet, LSTMTasNet |
| `rnn_type` | Type of RNN cell ('RNN', 'LSTM', 'GRU') | DPRNNTasNet, LSTMTasNet |
| `n_heads` | Number of attention heads | DPTNet |
| `ff_hid` | Feed-forward hidden dimension | DPTNet |
| `num_blocks` | Number of U-Blocks | SuDORMRFNet |
| `upsampling_depth` | Depth of upsampling | SuDORMRFNet |

Sources: [asteroid/models/conv_tasnet.py:11-46](), [asteroid/models/dprnn_tasnet.py:9-45](), [asteroid/models/dptnet.py:7-44](), [asteroid/models/lstm_tasnet.py:11-41](), [asteroid/models/sudormrf.py:12-35]()

## Complex Model Support

Asteroid also provides support for complex-valued models like DCUNet and DCCRN:

```mermaid
flowchart TD
    ComplexTensor["ComplexTensor (PyTorch Native Complex)"]
    
    ComplexTensor --> DCUMaskNet["DCUMaskNet (Phase-aware)"]
    ComplexTensor --> DCCRMaskNet["DCCRMaskNet (Complex RNN)"]
    
    subgraph "Complex Building Blocks"
        ComplexConv2d["ComplexConv2d"]
        ComplexConvTranspose2d["ComplexConvTranspose2d"]
        ComplexSingleRNN["ComplexSingleRNN"]
        ComplexMultiplicationWrapper["ComplexMultiplicationWrapper"]
    end
    
    DCUMaskNet --> ComplexConv2d
    DCUMaskNet --> ComplexConvTranspose2d
    DCCRMaskNet --> ComplexConv2d
    DCCRMaskNet --> ComplexConvTranspose2d
    DCCRMaskNet --> ComplexSingleRNN
    
    ComplexConv2d --> ComplexMultiplicationWrapper
    ComplexConvTranspose2d --> ComplexMultiplicationWrapper
    ComplexSingleRNN --> ComplexMultiplicationWrapper
```

Sources: [asteroid/complex_nn.py](), [asteroid/masknn/convolutional.py:412-586](), [asteroid/masknn/recurrent.py:594-697]()

## Usage Example

Most model implementations follow a similar usage pattern:

```python
# Import the desired model
from asteroid.models import ConvTasNet

# Instantiate the model
model = ConvTasNet(
    n_src=2,              # Number of sources to separate
    n_filters=512,        # Number of filters in the encoder/decoder
    kernel_size=16,       # Length of the filters
    n_blocks=8,           # Number of convolutional blocks in each repeat
    n_repeats=3,          # Number of repeats
    bn_chan=128,          # Bottleneck channels
    hid_chan=512,         # Hidden channels in convolutional blocks
    skip_chan=128,        # Skip connection channels
    norm_type="gLN",      # Normalization type
    mask_act="sigmoid",   # Mask activation function
    sample_rate=8000,     # Sampling rate
)

# Forward pass
import torch
mixture = torch.randn(1, 8000)  # [batch, time]
est_sources = model(mixture)    # [batch, n_src, time]
```

For more detailed examples and model-specific parameters, see the individual model documentation on the dedicated pages: [ConvTasNet](#2.2.1), [DPRNNTasNet](#2.2.2), and [Other Models](#2.2.3).

---

# Page: ConvTasNet

# ConvTasNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)

</details>



This document provides technical documentation for the ConvTasNet model implementation in Asteroid. ConvTasNet is a time-domain audio source separation model that follows the encoder-masker-decoder architecture pattern. For information about other separation models in Asteroid, see [Model Implementations](#2.2).

## Model Overview

ConvTasNet was introduced in the paper "Conv-TasNet: Surpassing ideal time-frequency magnitude masking for speech separation" by Yi Luo and Nima Mesgarani. It is implemented as a subclass of `BaseEncoderMaskerDecoder` in Asteroid, providing a complete end-to-end solution for audio source separation tasks.

```mermaid
graph TD
    A["Input Audio Mixture"] --> B["Encoder (1D Conv)"]
    B --> C["Encoded Representation"]
    C --> D["Masker Network (TDConvNet)"]
    D --> E["Separation Masks"]
    C --> F["Mask Application"]
    E --> F
    F --> G["Masked Representations"]
    G --> H["Decoder (1D Transposed Conv)"]
    H --> I["Separated Audio Sources"]
    
    subgraph "ConvTasNet Architecture"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [asteroid/models/conv_tasnet.py:8-109]()

## Implementation Details

The ConvTasNet model is defined in the `ConvTasNet` class, which extends `BaseEncoderMaskerDecoder`. Its implementation includes three primary components:

1. **Encoder**: Transforms time-domain audio signal to a latent representation
2. **Masker**: A TDConvNet that generates source separation masks
3. **Decoder**: Transforms masked representations back to time-domain audio signals

```mermaid
graph TD
    subgraph "ConvTasNet Implementation"
        A["ConvTasNet Class"] --> B["make_enc_dec()"]
        B --> C["Encoder"]
        B --> D["Decoder"]
        A --> E["TDConvNet Masker"]
        A --> F["BaseEncoderMaskerDecoder.__init__()"]
        
        C --> C1["n_filters (default: 512)"]
        C --> C2["kernel_size (default: 16)"]
        C --> C3["stride (default: 8)"]
        
        E --> E1["n_blocks (default: 8)"]
        E --> E2["n_repeats (default: 3)"]
        E --> E3["skip_connections (default: 128)"]
    end
```

Sources: [asteroid/models/conv_tasnet.py:49-109]()

## Initialization Parameters

The ConvTasNet implementation accepts numerous parameters that configure its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_src | int | required | Number of sources to separate |
| out_chan | int | None | Number of bins in masks (defaults to in_chan) |
| n_blocks | int | 8 | Number of convolutional blocks in each repeat |
| n_repeats | int | 3 | Number of repeats |
| bn_chan | int | 128 | Channels after bottleneck |
| hid_chan | int | 512 | Channels in convolutional blocks |
| skip_chan | int | 128 | Channels in skip connections |
| conv_kernel_size | int | 3 | Kernel size in convolutional blocks |
| norm_type | str | "gLN" | Normalization type ("BN", "gLN", "cLN") |
| mask_act | str | "sigmoid" | Non-linear activation for mask generation |
| causal | bool | False | Whether convolutions are causal |
| fb_name | str | "free" | Filterbank type ("free", "analytic_free", "param_sinc", "stft") |
| n_filters | int | 512 | Number of filters in encoder/decoder |
| kernel_size | int | 16 | Length of the filters |
| stride | int | 8 | Stride of the convolution |
| sample_rate | float | 8000 | Sampling rate in Hz |

Sources: [asteroid/models/conv_tasnet.py:11-46](), [asteroid/models/conv_tasnet.py:49-70]()

## TDConvNet Masker Architecture

The masker network is a Time-Dilated Convolutional Network (TDConvNet) which consists of several repeats of convolutional blocks with dilated convolutions. This architecture enables a large receptive field while maintaining computational efficiency.

```mermaid
graph TD
    A["TDConvNet Input"] --> B["Bottleneck Conv1D"]
    B --> C["Layer Normalization"]
    
    C --> D["Repeats (n_repeats)"]
    D --> E["Blocks (n_blocks)"]
    
    E --> F["1D-Conv"]
    F --> G["PReLU"]
    G --> H["Layer Normalization"]
    H --> I["1D-Conv"]
    I --> J["PReLU"]
    J --> K["Layer Normalization"]
    
    H --> L["Skip Connection"]
    K --> M["Skip Connection"]
    
    M --> N["Skip Aggregation"]
    N --> O["Output Conv1D"]
    O --> P["Mask Activation (sigmoid)"]
```

Sources: [asteroid/models/conv_tasnet.py:95-108]()

## Initialization Process

The initialization process for ConvTasNet follows these steps:

1. Create encoder and decoder using `make_enc_dec()` with specified parameters
2. Determine the number of features output from the encoder
3. Ensure `in_chan` matches the encoder output features
4. For causal configuration, enforce appropriate normalization ("cgLN" or "cLN")
5. Create the TDConvNet masker with appropriate parameters
6. Initialize the parent class (`BaseEncoderMaskerDecoder`) with encoder, masker, and decoder

Sources: [asteroid/models/conv_tasnet.py:71-109]()

## VADNet Extension

ConvTasNet also has a simple extension called `VADNet` that modifies the decoder output with a sigmoid activation function. This specialization is designed for voice activity detection tasks.

Sources: [asteroid/models/conv_tasnet.py:112-114]()

## Relationship with Other Models

ConvTasNet is part of a family of source separation models in Asteroid that follow the encoder-masker-decoder architecture. Other models include:

- DPRNNTasNet: Uses a Dual-Path RNN masker instead of TDConvNet
- DPTNet: Employs a Dual-Path Transformer masker
- SuDORMRFNet: Implements another convolutional architecture with different design
- LSTMTasNet: Uses an LSTM-based masker

What distinguishes ConvTasNet is its use of temporal convolutions for mask estimation, rather than recurrent or transformer-based approaches.

Sources: [asteroid/models/conv_tasnet.py:8-109](), [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/models/dptnet.py:6-105](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/lstm_tasnet.py:10-111]()

## References

- Yi Luo, Nima Mesgarani, "Conv-TasNet: Surpassing ideal time-frequency magnitude masking for speech separation" IEEE/ACM Transactions on Audio, Speech, and Language Processing (TASLP), 2019.

---

# Page: DPRNNTasNet

# DPRNNTasNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)

</details>



DPRNNTasNet is a neural network model for audio source separation in the Asteroid toolkit, based on the Dual-Path Recurrent Neural Network (DPRNN) architecture. This document covers the implementation, configuration options, and usage of the DPRNNTasNet model. For information about other models such as ConvTasNet, see [ConvTasNet](#2.2.1), or for transformer-based approaches, see [DPTNet](#2.2.3).

## 1. Overview

DPRNNTasNet builds upon the encoder-masker-decoder architecture pattern implemented in Asteroid's BaseEncoderMaskerDecoder class. It was introduced in the paper "Dual-path RNN: efficient long sequence modeling for time-domain single-channel speech separation" by Yi Luo et al. The model is specifically designed to handle long audio sequences efficiently through its dual-path processing mechanism.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "DPRNNTasNet"
        A["Input Audio"] --> B["Encoder (Filterbank)"]
        B --> C["Time-Frequency Representation"]
        C --> D["DPRNN Masker"]
        D --> E["Estimated Masks"]
        C -- "Multiply" --> F["Masked Representation"]
        E --> F
        F --> G["Decoder (Filterbank)"]
        G --> H["Separated Audio Sources"]
    end
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources: [asteroid/models/dprnn_tasnet.py:1-111]()

## 2. Implementation Details

DPRNNTasNet is implemented in the `asteroid/models/dprnn_tasnet.py` file and follows the encoder-masker-decoder pattern that is common across many Asteroid models.

### 2.1 Class Definition and Parameters

The `DPRNNTasNet` class is defined with a comprehensive set of parameters that control various aspects of the model architecture:

```mermaid
classDiagram
    class DPRNNTasNet {
        +__init__(n_src, out_chan, bn_chan, hid_size, chunk_size, hop_size, ...)
        +forward(x)
    }
    
    BaseEncoderMaskerDecoder <|-- DPRNNTasNet
    
    class BaseEncoderMaskerDecoder {
        +forward(x)
        +separate(x)
    }
    
    DPRNNTasNet --> "1" Encoder
    DPRNNTasNet --> "1" DPRNN
    DPRNNTasNet --> "1" Decoder
```

Sources: [asteroid/models/dprnn_tasnet.py:6-111]()

### 2.2 Key Parameters

The DPRNNTasNet model accepts numerous parameters that control its behavior and architecture:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| n_src | int | Number of sources to separate | Required |
| out_chan | int or None | Number of bins in estimated masks | None (= in_chan) |
| bn_chan | int | Number of channels after bottleneck | 128 |
| hid_size | int | Number of neurons in RNN cell state | 128 |
| chunk_size | int | Window size for overlap-add processing | 100 |
| hop_size | int or None | Hop size for overlap-add processing | None (= chunk_size/2) |
| n_repeats | int | Number of repeats of the DPRNN block | 6 |
| norm_type | str | Type of normalization ('gLN', 'cLN') | 'gLN' |
| mask_act | str | Non-linear function for mask generation | 'sigmoid' |
| bidirectional | bool | Whether Inter-Chunk RNN is bidirectional | True |
| rnn_type | str | Type of RNN ('RNN', 'LSTM', 'GRU') | 'LSTM' |
| num_layers | int | Number of layers in each RNN | 1 |
| dropout | float | Dropout ratio [0,1] | 0 |
| fb_name | str | Filterbank type | 'free' |
| n_filters | int | Number of filters in filterbank | 64 |
| kernel_size | int | Length of filters | 16 |
| stride | int | Stride of convolution | 8 |
| sample_rate | float | Sampling rate | 8000 |

Sources: [asteroid/models/dprnn_tasnet.py:9-44](), [asteroid/models/dprnn_tasnet.py:52-75]()

## 3. The Dual-Path RNN Architecture

The core innovation in DPRNNTasNet is its Dual-Path RNN (DPRNN) masker network, which efficiently processes long sequences by splitting the time dimension into chunks and processing them in two different paths.

### 3.1 DPRNN Processing Flow

```mermaid
flowchart TD
    A["Input Feature Sequence"] --> B["Chunking (segment into blocks)"]
    B --> C["Intra-Chunk RNN (local processing)"]
    C --> D["Inter-Chunk RNN (global processing)"]
    D --> E["Repeat n_repeats times"]
    E --> F["Output Mask Estimation"]
    
    subgraph "DPRNN Block Detail"
        C1["Intra-Chunk RNN"] --> C2["Layer Norm"] --> C3["Feed-Forward"] --> C4["Skip Connection"]
        D1["Inter-Chunk RNN"] --> D2["Layer Norm"] --> D3["Feed-Forward"] --> D4["Skip Connection"]
    end
```

Sources: [asteroid/models/dprnn_tasnet.py:93-110]()

### 3.2 Key Advantages of DPRNN

1. **Efficient Long Sequence Processing**: By processing audio in chunks, DPRNN can handle long sequences more efficiently than traditional RNNs.
  
2. **Dual Path Mechanism**: 
   - Intra-chunk processing captures local patterns within each chunk
   - Inter-chunk processing captures dependencies between chunks
   
3. **Reduced Computational Complexity**: The dual-path approach reduces the computational burden compared to applying RNNs to the entire sequence at once.

## 4. Model Initialization and Usage

The DPRNNTasNet model is initialized by creating an encoder-decoder pair via the `make_enc_dec` function, and a DPRNN masker with the specified parameters.

### 4.1 Model Creation

```python
# Example of creating a DPRNNTasNet model
model = DPRNNTasNet(
    n_src=2,         # Separate into 2 sources
    n_filters=64,    # Number of filters in encoder/decoder
    bn_chan=128,     # Bottleneck channels
    hid_size=128,    # RNN hidden size
    chunk_size=100,  # Chunk size for dual-path processing
    n_repeats=6,     # Number of DPRNN block repeats
    norm_type='gLN', # Global Layer Normalization
    mask_act='sigmoid' # Activation for mask generation
)
```

Sources: [asteroid/models/dprnn_tasnet.py:52-111]()

### 4.2 End-to-End Processing Flow

The full processing flow in DPRNNTasNet follows these steps:

1. The encoder (filterbank) transforms the waveform into a time-frequency representation
2. The DPRNN masker processes this representation and estimates separation masks
3. The masks are applied to the time-frequency representation
4. The decoder (filterbank) transforms the masked representation back to time-domain signals

The model inherits the `forward()` and `separate()` methods from BaseEncoderMaskerDecoder, which handle this processing flow.

## 5. Comparison with Other Models

DPRNNTasNet belongs to a family of encoder-masker-decoder models in Asteroid. Here's how it compares to other similar models:

| Model | Masker Network | Key Characteristics |
|-------|---------------|---------------------|
| DPRNNTasNet | DPRNN | Uses dual-path RNNs for efficient sequence processing |
| ConvTasNet | TDConvNet | Uses temporal convolutional networks |
| DPTNet | DPTransformer | Replaces RNNs with transformers in the dual-path framework |
| LSTMTasNet | LSTMMasker | Uses stacked LSTMs without the dual-path structure |
| SuDORMRFNet | SuDORMRF | Uses a different U-net style architecture |

Sources: [asteroid/models/conv_tasnet.py:8-111](), [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/models/dptnet.py:6-105](), [asteroid/models/lstm_tasnet.py:10-111](), [asteroid/models/sudormrf.py:11-110]()

## 6. When to Use DPRNNTasNet

DPRNNTasNet is particularly useful in the following scenarios:

1. **Long Audio Sequences**: The dual-path architecture is designed to handle long sequences efficiently.

2. **Limited Computational Resources**: Compared to transformer-based models, DPRNNTasNet can be more computationally efficient.

3. **Source Separation Tasks**: Particularly effective for speech separation and denoising tasks.

DPRNNTasNet often provides a good balance between performance and computational efficiency, making it a practical choice for many audio source separation applications.

---

# Page: Other Models

# Other Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



This page documents additional source separation models available in the Asteroid toolkit beyond the core ConvTasNet and DPRNNTasNet models. For detailed information about ConvTasNet, see [ConvTasNet](#2.2.1). For detailed information about DPRNNTasNet, see [DPRNNTasNet](#2.2.2).

## Model Architecture Overview

Asteroid's models follow a consistent architecture pattern based on the encoder-masker-decoder approach. While the encoder and decoder components are typically implemented as learned or fixed filterbanks, the primary differences between models are in the masker network design.

```mermaid
flowchart LR
    A["Input Mixture"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Sources"]
    
    subgraph "Model Variations"
        D1["TDConvNet (ConvTasNet)"]
        D2["DPRNN (DPRNNTasNet)"]
        D3["LSTMMasker (LSTMTasNet)"]
        D4["SuDORMRF"]
        D5["DPTransformer (DPTNet)"]
        D6["DCUMaskNet/DCCRMaskNet"]
    end
    
    D --"implements"---> D1
    D --"implements"---> D2
    D --"implements"---> D3
    D --"implements"---> D4
    D --"implements"---> D5
    D --"implements"---> D6
```

Sources: [asteroid/models/base_models.py](), [asteroid/masknn/__init__.py:1-12]()

## LSTMTasNet

LSTMTasNet is a source separation model that uses a bidirectional LSTM-based mask network. Unlike more complex models like ConvTasNet or DPRNNTasNet, LSTMTasNet uses a simpler masker architecture with a stack of LSTM layers.

### Architecture

The model consists of three main components:

1. **Gated Encoder**: Combines a ReLU-activated and sigmoid-activated encoder to perform a gated filtering operation on the input signal
2. **LSTM Masker**: A multi-layer bidirectional LSTM network that estimates separation masks
3. **Decoder**: Converts the masked representations back to the time domain

```mermaid
flowchart TD
    A["Input Waveform"] --> B["_GatedEncoder"]
    B --> C["ReLU Encoder"] 
    B --> D["Sigmoid Encoder"]
    C --> E["ReLU Output"]
    D --> F["Sigmoid Output"]
    E --> G["Gated Output (E * F)"]
    F --> G
    G --> H["LSTMMasker"]
    H --> I["Mask Estimation"]
    H --> J["BiLSTM Layers"]
    H --> K["Linear Output"] 
    H --> L["Activation Function"]
    G --> M["Apply Masks"]
    I --> M
    M --> N["Decoder"]
    N --> O["Separated Waveforms"]
```

Sources: [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/masknn/recurrent.py:500-591]()

### Implementation

The LSTMMasker network consists of:
- Layer normalization (Global LayerNorm for bidirectional, Cumulative LayerNorm for unidirectional)
- A stack of bidirectional LSTM layers
- A final linear projection to generate source masks
- An output activation function (default: sigmoid)

```python
# Key parameters
n_src = 2       # Number of sources to separate
n_layers = 4    # Number of LSTM layers
hid_size = 512  # Hidden size in LSTM
mask_act = "sigmoid"  # Mask activation function
```

Sources: [asteroid/masknn/recurrent.py:500-591]()

## SuDORMRF Models

SuDORMRF (Sudo rm -rf) models are efficient networks for universal audio source separation. They use a U-Net inspired architecture with a series of blocks that perform successive downsampling and upsampling.

### Architecture

There are two variants of SuDORMRF in Asteroid:
1. **SuDORMRFNet**: The original architecture, using a series of UBlocks
2. **SuDORMRFImprovedNet**: An improved version with additional normalization and convolutional UConvBlocks

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Encoder/Filterbank"]
    B --> C["U-Net Style Masker"]
    C --> D["SuDORMRF"] 
    C --> E["SuDORMRFImproved"]
    D --> F1["GroupNorm"]
    F1 --> F2["1D Convolution"]
    F2 --> F3["UBlocks x N"]
    F3 --> F4["2D Convolution"]
    F4 --> F5["Activation"]
    
    E --> G1["Global LayerNorm"]
    G1 --> G2["Bottleneck Conv"]
    G2 --> G3["UConvBlocks x N"]
    G3 --> G4["PReLU + Conv"]
    G4 --> G5["Reshape + Activation"]
    
    F5 --> H["Estimated Masks"]
    G5 --> H
    H --> I["Apply Masks"]
    C --> I
    I --> J["Decoder/Filterbank"]
    J --> K["Separated Waveforms"]
```

Sources: [asteroid/models/sudormrf.py:11-112](), [asteroid/masknn/convolutional.py:588-763]()

### Key Components

#### UBlock
The UBlock is a custom block with a "reduce-split-transform-merge" pattern, inspired by U-Net:
- Bottleneck projection layer
- Sequential downsampling through dilated depthwise separable convolutions
- Upsampling and merging of features

#### UConvBlock
The UConvBlock is an improved version of UBlock that:
- Uses global layer normalization
- Includes additional convolutions
- Has a simpler residual connection

```mermaid
flowchart LR
    A["Input"] --> B["proj_1x1"]
    B --> C["Split into multiple paths"]
    C --> D1["spp_dw[0]"]
    C --> D2["spp_dw[1]"]
    C --> D3["spp_dw[2]"]
    C --> D4["..."]
    
    D2 --> E2["Downsample"]
    D3 --> E3["Downsample"]
    D4 --> E4["Downsample"]
    
    E4 --> F3["Upsample"]
    E3 --> F2["Upsample"]
    F3 --> F2
    F2 --> F1["Upsample"]
    F1 --> D1
    
    D1 --> G["final_norm"]
    G --> H["conv_1x1_exp"]
    H --> I["module_act"]
    A --> I
    I --> J["Output"]
```

Sources: [asteroid/masknn/convolutional.py:764-883]()

## DPTNet

DPTNet (Dual-Path Transformer Network) replaces the RNN layers in DPRNNTasNet with transformer layers. It maintains the dual-path processing structure but uses self-attention mechanisms to better capture long-range dependencies.

### Architecture

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Encoder/Filterbank"]
    B --> C["Latent Representation"]
    C --> D["Overlap-Add Chunking"]
    D --> E["DPTransformer"]
    
    subgraph "DPTransformer Block x N"
        F1["Intra-Chunk Transformer"]
        F1 --> F2["Layer Norm"]
        F2 --> F3["Linear Projection"]
        F3 --> F4["Residual Connection"]
        
        F4 --> G1["Inter-Chunk Transformer"]
        G1 --> G2["Layer Norm"]
        G2 --> G3["Linear Projection"]
        G3 --> G4["Residual Connection"]
    end
    
    E --> H["Mask Estimation"]
    C --> I["Apply Masks"]
    H --> I
    I --> J["Decoder/Filterbank"]
    J --> K["Separated Waveforms"]
```

Sources: [asteroid/models/dptnet.py:6-105]()

### Key Features

- **Transformer-based Processing**: Uses self-attention mechanisms instead of RNNs
- **Dual-Path Structure**: Maintains the intra-chunk and inter-chunk processing paths of DPRNN
- **Position-wise Feed-Forward Networks**: Standard transformer FFN layers for feature transformation
- **Layer Normalization**: Applied before attention and feed-forward layers

DPTNet generally achieves better performance than DPRNNTasNet while maintaining a similar computational structure, with the added benefit of parallel processing through the transformer architecture.

Sources: [asteroid/models/dptnet.py:6-105]()

## Complex-Valued Models

Asteroid also includes models that operate directly on complex-valued spectrograms, preserving phase information throughout the separation process.

### DCUNet (Deep Complex U-Net)

DCUMaskNet implements the Deep Complex U-Net architecture for phase-aware speech enhancement. It operates on complex spectrograms using complex-valued convolutional layers.

```mermaid
flowchart TD
    A["Complex Spectrogram Input"] --> B["DCUMaskNet"]
    
    subgraph "DCUNet Encoder Path"
        C1["DCUNetComplexEncoderBlock 1"]
        C2["DCUNetComplexEncoderBlock 2"]
        C3["DCUNetComplexEncoderBlock N"]
        
        C1 --> C2 --> C3
    end
    
    subgraph "DCUNet Decoder Path"
        D1["DCUNetComplexDecoderBlock 1"]
        D2["DCUNetComplexDecoderBlock 2"]
        D3["DCUNetComplexDecoderBlock N"]
        
        D1 --> D2 --> D3
    end
    
    B --> C1
    C3 --> D1
    
    C1 --"Skip Connection"--> D3
    C2 --"Skip Connection"--> D2
    C3 --"Skip Connection"--> D1
    
    D3 --> E["Complex Mask"]
    E --> F["Apply to Input"]
    A --> F
    F --> G["Enhanced Complex Spectrogram"]
```

Sources: [asteroid/masknn/convolutional.py:412-585](), [asteroid/complex_nn.py:13-201]()

### DCCRN (Deep Complex Convolutional Recurrent Network)

DCCRMaskNet implements the Deep Complex Convolutional Recurrent Network, which combines complex convolutional layers with complex RNN layers for phase-aware speech enhancement.

```mermaid
flowchart TD
    A["Complex Spectrogram Input"] --> B["DCCRMaskNet"]
    
    subgraph "DCCRN Architecture"
        C1["Complex Encoder Blocks"]
        C2["ComplexSingleRNN"]
        C3["Complex Decoder Blocks"]
        
        C1 --> C2 --> C3
    end
    
    B --> C1
    C3 --> D["Complex Mask"]
    D --> E["Apply to Input"]
    A --> E
    E --> F["Enhanced Complex Spectrogram"]
```

Sources: [asteroid/masknn/recurrent.py:594-698](), [asteroid/complex_nn.py:102-156]()

### Complex Neural Network Components

Asteroid provides specialized components for complex-valued processing:

- **ComplexMultiplicationWrapper**: Implements proper complex multiplication rules for neural network layers
- **ComplexConv2d/ComplexConvTranspose2d**: Complex-valued 2D convolution and transposed convolution
- **ComplexSingleRNN**: Complex-valued RNN layers (LSTM, GRU, RNN)
- **BoundComplexMask**: Implements various types of complex mask bounding

These complex-valued models maintain phase information throughout the separation process, which can lead to better performance in phase-sensitive tasks like speech enhancement.

Sources: [asteroid/complex_nn.py:59-201]()

## Model Comparison

The following table summarizes the key characteristics of the various source separation models in Asteroid:

| Model | Masker Type | Key Features | Typical Applications | Code Reference |
|-------|-------------|--------------|---------------------|----------------|
| ConvTasNet | TDConvNet | 1D convolutional blocks with dilated convolutions | Speech separation | [asteroid/models/conv_tasnet.py:8-111]() |
| DPRNNTasNet | DPRNN | Dual-path RNN with intra/inter-chunk processing | Speech separation with long context | [asteroid/models/dprnn_tasnet.py:6-111]() |
| LSTMTasNet | LSTMMasker | Simple multi-layer LSTM, gated encoder | Speech separation, dereverberation | [asteroid/models/lstm_tasnet.py:10-112]() |
| SuDORMRFNet | SuDORMRF | U-Net style with UBlocks | Universal source separation | [asteroid/models/sudormrf.py:11-83]() |
| SuDORMRFImprovedNet | SuDORMRFImproved | U-Net style with improved UConvBlocks | Universal source separation | [asteroid/models/sudormrf.py:86-158]() |
| DPTNet | DPTransformer | Transformer-based dual-path processing | Speech separation with long context | [asteroid/models/dptnet.py:6-105]() |
| DCUMaskNet | DCUMaskNet | Complex-valued U-Net | Phase-aware speech enhancement | [asteroid/masknn/convolutional.py:508-546]() |
| DCCRMaskNet | DCCRMaskNet | Complex-valued CNN-RNN | Phase-aware speech enhancement | [asteroid/masknn/recurrent.py:640-697]() |

Sources: [asteroid/masknn/__init__.py:1-12](), [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/dptnet.py:6-105]()

## Usage Pattern

All models in Asteroid follow a consistent usage pattern, inheriting from the `BaseEncoderMaskerDecoder` class:

```mermaid
flowchart LR
    A["BaseEncoderMaskerDecoder"] --> B["ConvTasNet"]
    A --> C["DPRNNTasNet"]
    A --> D["LSTMTasNet"]
    A --> E["SuDORMRFNet"]
    A --> F["SuDORMRFImprovedNet"]
    A --> G["DPTNet"]
    
    H["Instantiate Model"] --> I["Forward Pass"]
    I --> J["Obtain Separated Sources"]
    
    K["Common Parameters"] --> K1["n_src: Number of sources"]
    K --> K2["fb_name: Filterbank type"]
    K --> K3["n_filters: Filterbank channels"]
    K --> K4["kernel_size: Filterbank kernel"]
```

Each model can be instantiated with specific parameters, but they all share a common interface inherited from `BaseEncoderMaskerDecoder`, making them interchangeable in training and inference pipelines.

Sources: [asteroid/models/conv_tasnet.py:8-111](), [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/dptnet.py:6-105]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/engine/optimizers.py](asteroid/engine/optimizers.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/activations.py](asteroid/masknn/activations.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/norms.py](asteroid/masknn/norms.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



The Asteroid toolkit provides a rich set of neural network building blocks specifically designed for audio source separation tasks. These components serve as the fundamental elements for constructing various source separation architectures. This page documents the core neural network components available in Asteroid, their functionality, and how they can be used together to build separation models.

For information about complete model implementations that use these components, see [Model Implementations](#2.2).

## Component Registry Pattern

Asteroid implements a flexible component registry pattern across different types of neural network components. This pattern allows components to be:

1. Referenced by string identifiers
2. Extended with custom implementations
3. Retrieved through a consistent interface

```mermaid
flowchart TD
    A["User Code"] --> B{"Component Registry"}
    B --> C["get('activation_name')"]
    B --> D["get('norm_name')"]
    B --> E["get('optimizer_name')"]
    
    C --> F["ReLU, PReLU, etc."]
    D --> G["gLN, cLN, bN, etc."]
    E --> H["Adam, SGD, RAdam, etc."]
    
    I["register_activation(custom_act)"] --> B
    J["register_norm(custom_norm)"] --> B
    K["register_optimizer(custom_opt)"] --> B
    
    style B stroke-width:2px
```

The registry pattern is implemented consistently across normalization layers, activation functions, and optimizers. This enables configuration through simple string identifiers, which is especially useful for YAML configuration files.

Example usage:
```python
from asteroid.masknn import norms, activations
from asteroid.engine import optimizers

# Get components by string identifier
norm_layer = norms.get("gLN")
activation = activations.get("prelu")
optimizer_class = optimizers.get("adam")

# Register custom components
norms.register_norm(MyCustomNorm)
activations.register_activation(MyCustomActivation)
optimizers.register_optimizer(MyCustomOptimizer)
```

Sources: [asteroid/masknn/norms.py:140-170](), [asteroid/masknn/activations.py:51-83](), [asteroid/engine/optimizers.py:71-101]()

## Normalization Layers

Asteroid provides several specialized normalization layers for audio processing tasks:

```mermaid
classDiagram
    class _LayerNorm {
        +channel_size
        +gamma
        +beta
        +apply_gain_and_bias()
    }
    
    class GlobLN {
        +forward(x)
    }
    
    class ChanLN {
        +forward(x)
    }
    
    class CumLN {
        +forward(x)
    }
    
    class FeatsGlobLN {
        +forward(x)
    }
    
    class BatchNorm {
        +_check_input_dim()
    }
    
    _LayerNorm <|-- GlobLN
    _LayerNorm <|-- ChanLN
    _LayerNorm <|-- CumLN
    _LayerNorm <|-- FeatsGlobLN
    
    note for GlobLN "Alias: gLN"
    note for ChanLN "Alias: cLN"
    note for CumLN "Alias: cgLN"
    note for FeatsGlobLN "Alias: fgLN"
    note for BatchNorm "Alias: bN"
```

| Normalization | Description | Use Case |
|---------------|-------------|----------|
| `GlobLN` (gLN) | Global Layer Normalization: normalizes across all dimensions except batch | General-purpose normalization for non-causal models |
| `ChanLN` (cLN) | Channel-wise Layer Normalization: normalizes across channel dimension | When independent normalization per channel is needed |
| `CumLN` (cgLN) | Cumulative Global Layer Normalization: cumulative normalization | For causal models (e.g., real-time processing) |
| `FeatsGlobLN` (fgLN) | Feature-wise Global Layer Normalization: normalizes over frames for each channel | Used in specific architectures like TDCNpp |
| `BatchNorm` (bN) | Wrapper for PyTorch BatchNorm1D/2D | Standard batch normalization |

All these normalization classes implement a `forward()` method that applies the respective normalization to the input tensor. The normalization parameters (scale and bias) are learnable.

Sources: [asteroid/masknn/norms.py:13-181]()

## Activation Functions

Asteroid provides common activation functions through a consistent interface:

```mermaid
flowchart LR
    A["activations.get()"] --> B{"Identifier"}
    B -->|"'relu'"| C["nn.ReLU()"]
    B -->|"'prelu'"| D["nn.PReLU()"]
    B -->|"'sigmoid'"| E["nn.Sigmoid()"]
    B -->|"'softmax'"| F["nn.Softmax(dim)"]
    B -->|"'tanh'"| G["nn.Tanh()"]
    B -->|"'gelu'"| H["nn.GELU()"]
    B -->|"'swish'"| I["Swish()"]
    B -->|"'linear'"| J["nn.Identity()"]
    B -->|"'leaky_relu'"| K["nn.LeakyReLU()"]
    
    L["register_activation()"] --> A
    
    style A stroke-width:2px
```

The `activations` module also provides a `get_complex()` function that converts any activation to operate on complex numbers by applying it independently to real and imaginary parts.

Example usage:
```python
from asteroid.masknn import activations

# Get activation by string identifier 
relu_activation = activations.get("relu")
softmax_activation = activations.get("softmax")

# Get complex version of an activation
complex_relu = activations.get_complex("relu")
```

Sources: [asteroid/masknn/activations.py:1-93](), [asteroid/complex_nn.py:38-74]()

## Masking Networks

Masking networks are the core component of most source separation models in Asteroid. These networks estimate masks in time-frequency or time-domain representations that are then applied to separate audio sources.

```mermaid
flowchart TD
    A["Input Mixture"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency/Time-Domain Representation"]
    C --> D["Masking Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Sources"]
    
    subgraph "Masking Network Implementations"
        D1["TDConvNet"]
        D2["DPRNN"]
        D3["SuDORMRF/SuDORMRFImproved"]
        D4["LSTMMasker"]
        D5["DPTransformer"]
    end
    
    D --- D1
    D --- D2
    D --- D3
    D --- D4
    D --- D5
    
    style D stroke-width:2px
```

### Convolutional Masking Networks

#### TDConvNet

The Time-Domain Convolutional Network (`TDConvNet`) is used in Conv-TasNet and consists of:
- A bottleneck layer to reduce dimensions
- A series of dilated 1D convolutional blocks with exponentially increasing dilation
- Skip connections to preserve information flow
- A mask generation layer

```mermaid
flowchart LR
    A["Input"] --> B["Bottleneck\nLayerNorm + Conv1D"]
    B --> C["Conv1DBlock\nDilation=1"]
    C --> D["Conv1DBlock\nDilation=2"]
    D --> E["Conv1DBlock\nDilation=4"]
    E --> F["..."]
    F --> G["Conv1DBlock\nDilation=2^N"]
    
    C --> H["Skip Connection"]
    D --> H
    E --> H
    G --> H
    
    H --> I["Mask Network\nPReLU + Conv1D"]
    I --> J["Output Activation"]
    J --> K["Masks"]
    
    subgraph "Conv1DBlock"
        CB1["In Conv"] --> CB2["PReLU"] --> CB3["Norm"] --> CB4["Depthwise Conv"] --> CB5["PReLU"] --> CB6["Norm"]
        CB6 --> CB7["Out Conv"] --> CB8["Skip Conv"]
    end
```

Sources: [asteroid/masknn/convolutional.py:100-237](), [asteroid/masknn/convolutional.py:29-97]()

#### SuDORMRF

The `SuDORMRF` (Sudo rm -rf) model is an efficient network for universal audio source separation. It uses:
- A group normalization and bottleneck layer
- A sequence of upsampling blocks (UBlocks)
- A 2D convolution for mask generation

`SuDORMRFImproved` is an enhanced version that uses global layer normalization and modified UBlocks (UConvBlocks).

Sources: [asteroid/masknn/convolutional.py:588-883]()

### Recurrent Masking Networks

#### DPRNN

The Dual-Path RNN (`DPRNN`) efficiently processes long sequences by:
1. Chunking the input sequence into smaller segments
2. Processing within each chunk (intra-chunk)
3. Processing across chunks (inter-chunk)
4. Using a series of dual-path blocks

```mermaid
flowchart TD
    A["Input [batch, chan, time]"] --> B["Bottleneck"]
    B --> C["Chunking\n[batch, chan, chunk_size, n_chunks]"]
    C --> D["DPRNN Block 1"]
    D --> E["DPRNN Block 2"]
    E --> F["..."]
    F --> G["DPRNN Block N"]
    G --> H["Mask Network"]
    H --> I["Output Masks"]
    
    subgraph "DPRNN Block"
        DB1["Intra-Chunk RNN\n(Bidirectional)"] --> DB2["Linear + Norm"]
        DB2 --> DB3["Inter-Chunk RNN\n(Unidirectional/Bidirectional)"] --> DB4["Linear + Norm"]
    end
```

Sources: [asteroid/masknn/recurrent.py:232-325](), [asteroid/masknn/recurrent.py:327-497]()

#### LSTMMasker

`LSTMMasker` is a simpler recurrent network for mask estimation, consisting of:
- Normalization (global or cumulative, depending on whether it's bidirectional)
- A multi-layer LSTM network
- A linear layer for mask generation

Sources: [asteroid/masknn/recurrent.py:500-591]()

## Complex Neural Network Components

Audio processing often involves complex-valued operations. Asteroid provides adaptations of standard neural network components to work with complex numbers:

```mermaid
flowchart TD
    A["PyTorch Native Complex Tensors\n(complex64/complex128)"] --> B["Complex Neural Network Components"]
    
    B --> C["OnReIm\nApplies real module to real part\nApplies imag module to imag part"]
    B --> D["ComplexMultiplicationWrapper\nImplements complex multiplication rules"]
    
    C --> E["Complex Activations\nvia activations.get_complex()"]
    D --> F["ComplexConv2d\nComplexConvTranspose2d"]
    D --> G["ComplexSingleRNN\nComplex RNN/LSTM/GRU"]
    
    H["BoundComplexMask\nMagnitude/Phase mask bounding"] --> I["Unbounded (UBD)"]
    H --> J["Sigmoid (BDSS)"]
    H --> K["Tanh (BDT)"]
```

These components allow building networks that directly operate on complex-valued representations, which is often more mathematically appropriate for audio processing tasks like speech enhancement or separation.

Example usage:
```python
# Get complex activation
complex_relu = activations.get_complex("relu")

# Create complex RNN
complex_rnn = ComplexSingleRNN("lstm", input_size=128, hidden_size=256)

# Bound a complex mask
bounded_mask = bound_complex_mask(complex_mask, bound_type="tanh")
```

Sources: [asteroid/complex_nn.py:1-202]()

## Common Building Blocks

Asteroid provides several common neural network building blocks that are used across different masking networks:

### SingleRNN and MulCatRNN

- `SingleRNN`: A wrapper for PyTorch's RNN/LSTM/GRU with convenience features
- `MulCatRNN`: A block with two parallel RNNs whose outputs are multiplied and concatenated with input

```python
# Example of SingleRNN
rnn = SingleRNN(
    rnn_type="lstm", 
    input_size=128, 
    hidden_size=256,
    n_layers=2,
    dropout=0.1,
    bidirectional=True
)
```

Sources: [asteroid/masknn/recurrent.py:14-123]()

### Stacked Residual RNNs

- `StackedResidualRNN`: Stacked RNN with residual connections for unidirectional processing
- `StackedResidualBiRNN`: Stacked RNN with residual connections for bidirectional processing

Sources: [asteroid/masknn/recurrent.py:126-229]()

## Utility Functions

Several utility functions support the neural network components:

- `has_arg()`: Checks if a callable accepts a given keyword argument
- `script_if_tracing()`: Makes functions TorchScript-compatible when tracing
- `pad_x_to_y()`: Pads or trims a tensor to match another tensor's shape

These utilities make it easier to build and combine different neural network components.

Sources: [asteroid/utils/generic_utils.py:6-24]()

## Summary

Asteroid provides a comprehensive set of neural network components designed specifically for audio source separation tasks. The component registry pattern ensures consistency and extensibility across different types of components. The various masking networks implement state-of-the-art architectures for source separation, while the complex neural network components enable direct processing of complex-valued representations.

By combining these components, users can build custom source separation models or use the pre-defined model architectures provided by Asteroid.

---

# Page: Mask Networks

# Mask Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



## Purpose and Overview

Mask Networks are a fundamental component in the Asteroid audio source separation framework. They generate separation masks from time-frequency representations, allowing the system to isolate and extract individual audio sources from mixed signals. 

In the encoder-masker-decoder pattern used by most Asteroid models, mask networks constitute the "masker" part, situated between the encoder (which transforms audio into time-frequency representations) and the decoder (which reconstructs separated audio signals). These networks learn to estimate masks that, when applied to the mixture representation, separate the desired sources.

For information about the overall model architecture, see [Core Architecture](#2). For details on specific model implementations like ConvTasNet or DPRNNTasNet, see [Model Implementations](#2.2).

Sources: [asteroid/masknn/__init__.py:1-12]()

## Mask Network Architecture

Mask networks in Asteroid follow a common pattern while implementing different internal architectures:

```mermaid
graph TD
    A["Time-Frequency Representation"] --> B["Mask Network"]
    B --> C["Estimated Masks"]
    A --> D["Apply Masks"]
    C --> D
    D --> E["Masked Representation"]
    
    subgraph "Mask Network Types"
        B1["Convolutional (TDConvNet, SuDORMRF)"]
        B2["Recurrent (DPRNN, LSTMMasker)"]
        B3["Attention (DPTransformer)"]
    end
    
    B --> B1
    B --> B2
    B --> B3
```

Sources: [asteroid/masknn/convolutional.py:100-237](), [asteroid/masknn/recurrent.py:327-497]()

Most mask networks share these common characteristics:

1. An input transformation (e.g., bottleneck layer)
2. A core processing block (convolutional, recurrent, or attention-based)
3. A final mask generation layer with an activation function
4. Configuration for the number of sources to separate

## Types of Mask Networks

Asteroid implements several types of mask networks, categorized by their underlying architectural approach:

| Type | Networks | Key Characteristics | Use Cases |
|------|----------|---------------------|-----------|
| **Convolutional** | TDConvNet, TDConvNetpp, SuDORMRF, SuDORMRFImproved | Fast parallel processing, dilated convolutions | General purpose, ConvTasNet |
| **Recurrent** | DPRNN, LSTMMasker | Temporal modeling, handles long sequences | Speech separation, DPRNNTasNet |
| **Attention** | DPTransformer | Self-attention mechanism, global context | Speech separation, DPTNet |

Sources: [asteroid/masknn/__init__.py:1-12]()

### Convolutional Mask Networks

```mermaid
graph TD
    subgraph "TDConvNet Internal Architecture"
        A["Input (batch, feats, frames)"] --> B["Layernorm + Bottleneck Conv"]
        B --> C["Stacked Convolutional Blocks"]
        
        C --> C1["Block 1 (dilation=1)"]
        C --> C2["Block 2 (dilation=2)"]
        C --> C3["..."]
        C --> C4["Block N (dilation=2^N)"]
        
        C1 --> D1["Skip Connection 1"]
        C2 --> D2["Skip Connection 2"]
        C3 --> D3["..."]
        C4 --> D4["Skip Connection N"]
        
        D1 --> E["Sum of Skip Connections"]
        D2 --> E
        D3 --> E
        D4 --> E
        
        E --> F["PReLU + Conv"]
        F --> G["Output Activation"]
        G --> H["Output Masks (batch, n_src, feats, frames)"]
    end
```

Sources: [asteroid/masknn/convolutional.py:100-237]()

#### TDConvNet

TDConvNet (Temporal Dilated Convolutional Network) is the mask network used in ConvTasNet. It processes the encoded representation through a series of 1D convolutional blocks with exponentially increasing dilation rates.

Key features:
- Bottleneck layer to reduce dimensionality
- Stacked dilated convolutional blocks for increasing receptive field
- Optional skip connections between blocks
- Configurable normalization (gLN, cLN, etc.)
- Configurable output activation function
- Support for causal convolutions

Sources: [asteroid/masknn/convolutional.py:100-237]()

#### TDConvNetpp

TDConvNetpp is an improved version of TDConvNet used for Universal Sound Separation tasks. It adds the following enhancements:

- Long-range skip-residual connections from earlier repeats to later repeats
- Learnable scaling parameters for each layer with exponential initialization
- Source consistency weights via softmax
- Channel-wise layer normalization

Sources: [asteroid/masknn/convolutional.py:240-409]()

#### SuDORMRF and SuDORMRFImproved

SuDORMRF ("Sudo rm -rf") networks use U-shaped blocks for efficient source separation:

- SuDORMRF uses UBlocks with downsampling and upsampling paths
- SuDORMRFImproved uses UConvBlocks with improved normalization and connectivity
- Both are designed for computational efficiency and performance

Sources: [asteroid/masknn/convolutional.py:588-761]()

### Recurrent Mask Networks

```mermaid
graph TD
    subgraph "DPRNN Internal Architecture"
        A["Input (batch, feats, frames)"] --> B["Layernorm + Bottleneck Conv"]
        B --> C["Chunking: Overlap-Add"]
        C --> D["Stacked DPRNNBlocks"]
        
        D --> D1["Block 1"]
        D --> D2["..."]
        D --> D3["Block N"]
        
        subgraph "DPRNNBlock"
            E["Input (B, N, K, L)"] --> F["Intra-Chunk RNN"]
            F --> G["Linear + Norm"]
            G --> H["Residual Add"]
            E --> H
            H --> I["Inter-Chunk RNN"]
            I --> J["Linear + Norm"]
            J --> K["Residual Add"]
            H --> K
        end
        
        D3 --> L["2D Conv + Output"]
        L --> M["Overlap-Add Reconstruction"]
        M --> N["Gate Mechanism"]
        N --> O["Mask Generation"]
        O --> P["Output Masks (batch, n_src, feats, frames)"]
    end
```

Sources: [asteroid/masknn/recurrent.py:232-497]()

#### DPRNN

DPRNN (Dual-Path Recurrent Neural Network) processes audio in both intra-chunk and inter-chunk paths:

- Processes input with overlap-add chunking for efficient long sequence modeling
- Uses bidirectional RNNs for intra-chunk processing (local patterns)
- Uses unidirectional or bidirectional RNNs for inter-chunk processing (global patterns)
- Features residual connections in both paths
- Supports different RNN types (LSTM, GRU, RNN)
- Optional MulCat RNN variant for improved performance

Sources: [asteroid/masknn/recurrent.py:232-497]()

#### LSTMMasker

LSTMMasker is a simpler masking network using stacked LSTMs:

- Global LayerNorm or Cumulative LayerNorm
- Multiple stacked bidirectional or unidirectional LSTM layers
- Linear projection to output dimension
- Configurable output activation function

Sources: [asteroid/masknn/recurrent.py:500-591]()

## Implementation Details

### Common Interface Pattern

All mask networks in Asteroid follow a similar interface pattern:

```mermaid
graph TD
    A["MaskNetwork"] --> B["__init__(in_chan, n_src, ...)"]
    A --> C["forward(mixture_w)"]
    A --> D["get_config()"]
    
    C --> E["mixture_w: Time-frequency representation 
              (batch, in_chan, frames)"]
    C --> F["Return: Separation masks 
              (batch, n_src, out_chan, frames)"]
    
    D --> G["Return: Dictionary of configuration parameters"]
```

Sources: [asteroid/masknn/convolutional.py:222-237](), [asteroid/masknn/recurrent.py:479-497]()

### Mask Activation Functions

Asteroid supports various activation functions for the output masks:

- `sigmoid`: Values between 0 and 1, suitable for ratio masks
- `relu`: Non-negative values, suitable for magnitude masks
- `softmax`: Sum to 1 across sources, suitable for mixture consistency
- `tanh`: Values between -1 and 1, suitable for complex masks

The activation function is chosen based on the mask type required by the specific separation task.

Sources: [asteroid/masknn/convolutional.py:186-192](), [asteroid/utils/generic_utils.py:6-24]()

### Complex Mask Networks

For phase-aware separation, Asteroid includes complex mask networks:

- DCUMaskNet: Deep Complex U-Net mask network
- DCCRMaskNet: Deep Complex Convolution Recurrent network

These networks operate on complex-valued representations and estimate complex masks that modify both magnitude and phase.

Sources: [asteroid/masknn/convolutional.py:508-551](), [asteroid/complex_nn.py:1-201]()

## Integration with Models

Mask networks are integrated with the rest of the separation system through the BaseEncoderMaskerDecoder pattern:

```mermaid
graph TD
    A["BaseEncoderMaskerDecoder"] --> B["encode()"]
    A --> C["mask()"]
    A --> D["decode()"]
    
    B --> E["mixture_w: Time-frequency representation"]
    E --> F["Mask Network (masknn)"]
    F --> G["est_masks: Estimated masks"]
    G --> H["Apply masks to mixture_w"]
    E --> H
    H --> I["masked_mixture_w: Masked representation"]
    I --> D
    D --> J["Separated sources"]
    
    subgraph "Model Examples"
        K["ConvTasNet: TDConvNet"]
        L["DPRNNTasNet: DPRNN"]
        M["SuDORMRFTasNet: SuDORMRF"]
        N["DPTNet: DPTransformer"]
    end
    
    F --> K
    F --> L
    F --> M
    F --> N
```

Sources: [asteroid/masknn/convolutional.py:100-237](), [asteroid/masknn/recurrent.py:327-497]()

## Usage Example

To use a mask network in a separation model:

1. Select an appropriate mask network based on the task requirements
2. Configure the network with parameters like input dimension, number of sources, etc.
3. Integrate it with encoders and decoders in a BaseEncoderMaskerDecoder model

For example, to use TDConvNet in a model:

```python
from asteroid.masknn import TDConvNet

# Create a mask network for 2-source separation
mask_net = TDConvNet(
    in_chan=512,        # Number of input channels from encoder
    n_src=2,            # Number of sources to separate
    n_blocks=8,         # Number of convolutional blocks in each repeat
    n_repeats=3,        # Number of repeats
    bn_chan=128,        # Bottleneck channels
    hid_chan=512,       # Hidden channels in conv blocks
    skip_chan=128,      # Skip connection channels
    norm_type="gLN",    # Normalization type
    mask_act="sigmoid"  # Mask activation function
)

# Forward pass (in real usage, this would be called by the model)
# mixture_w has shape [batch, in_chan, time]
est_masks = mask_net(mixture_w)  # Shape: [batch, n_src, in_chan, time]
```

Sources: [asteroid/masknn/convolutional.py:100-237]()

---

# Page: Normalization and Activation

# Normalization and Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/engine/optimizers.py](asteroid/engine/optimizers.py)
- [asteroid/masknn/activations.py](asteroid/masknn/activations.py)
- [asteroid/masknn/norms.py](asteroid/masknn/norms.py)
- [tests/engine/optimizers_test.py](tests/engine/optimizers_test.py)
- [tests/masknn/activations_test.py](tests/masknn/activations_test.py)
- [tests/masknn/norms_test.py](tests/masknn/norms_test.py)

</details>



This document covers the normalization layers and activation functions used in Asteroid's neural network components. These are essential building blocks for creating source separation models with appropriate regularization and non-linearity characteristics. For information about mask networks that utilize these components, see [Mask Networks](#3.1).

## Overview

Asteroid provides a flexible system for normalization layers and activation functions that includes:

1. Multiple normalization techniques specialized for audio processing
2. Common activation functions for introducing non-linearities
3. A registry system for referencing components by string identifiers
4. Support for both real-valued and complex-valued operations

```mermaid
graph TD
    subgraph "Neural Network Components"
        A["Neural Network Building Blocks"]
        A --> B["Normalization Layers"]
        A --> C["Activation Functions"]
        A --> D["Other Components"]
    end
    
    subgraph "Registry System"
        E["String Identifiers"]
        F["Function Retrieval"]
        G["Component Registration"]
        E --> F
        G --> F
    end
    
    B --> E
    C --> E
```

Sources: [asteroid/masknn/norms.py:1-182](), [asteroid/masknn/activations.py:1-93]()

## Normalization Layers

Asteroid implements several specialized normalization techniques designed for audio processing tasks, particularly for source separation models.

### Normalization Class Hierarchy

```mermaid
classDiagram
    class _LayerNorm {
        +channel_size
        +gamma: Parameter
        +beta: Parameter
        +apply_gain_and_bias(normed_x)
    }
    
    class GlobLN {
        +forward(x, EPS)
    }
    
    class ChanLN {
        +forward(x, EPS)
    }
    
    class CumLN {
        +forward(x, EPS)
    }
    
    class FeatsGlobLN {
        +forward(x, EPS)
    }
    
    class BatchNorm {
        +_check_input_dim(input)
    }
    
    _LayerNorm <|-- GlobLN
    _LayerNorm <|-- ChanLN
    _LayerNorm <|-- CumLN
    _LayerNorm <|-- FeatsGlobLN
    
    note for _LayerNorm "Base class with learnable\nscale and shift parameters"
    note for GlobLN "Normalizes across all\ndimensions except batch"
    note for ChanLN "Normalizes across all\ndimensions except batch and channel"
    note for CumLN "Cumulative normalization\nfor time-domain signals"
    note for FeatsGlobLN "Normalizes across all\ndimensions except batch and channel"
```

Sources: [asteroid/masknn/norms.py:32-137]()

### Available Normalization Layers

Asteroid provides the following normalization techniques:

| Class Name | Alias | Description | Dimensions Normalized |
|------------|-------|-------------|------------------------|
| `GlobLN` | `gLN` | Global Layer Normalization | All except batch |
| `ChanLN` | `cLN` | Channel-wise Layer Normalization | All except batch and channel |
| `CumLN` | `cgLN` | Cumulative Global Layer Normalization | Cumulative over time dimension |
| `FeatsGlobLN` | `fgLN` | Feature-wise Global Layer Normalization | All except batch and channel, applied individually for each channel |
| `BatchNorm` | `bN` | Wrapper for PyTorch's BatchNorm | Batch normalization |

Sources: [asteroid/masknn/norms.py:32-137]()

### Normalization Implementation Details

All layer normalization classes inherit from `_LayerNorm`, which provides learnable scale (`gamma`) and shift (`beta`) parameters. Each normalization type implements its own normalization strategy in the `forward` method:

- **Global Layer Normalization (GlobLN/gLN)**: Normalizes across all dimensions except the batch dimension, making it suitable for standardizing inputs across the entire feature space.

- **Channel-wise Layer Normalization (ChanLN/cLN)**: Normalizes across all dimensions except batch and channel dimensions, allowing different channels to maintain their relative scales.

- **Cumulative Global Layer Normalization (CumLN/cgLN)**: Applies normalization cumulatively over the time dimension, useful for processing signals sequentially.

- **Feature-wise Global Layer Normalization (FeatsGlobLN/fgLN)**: Normalizes across time for each channel separately, preserving channel-specific characteristics.

- **BatchNorm**: A wrapper for PyTorch's BatchNorm that adds compatibility with Asteroid's normalization interface.

Sources: [asteroid/masknn/norms.py:32-137]()

## Activation Functions

Asteroid provides a set of common activation functions for introducing non-linearities into neural networks.

```mermaid
graph LR
    subgraph "Activation Functions"
        A["Input"] --> B["Activation Function"]
        B --> C["Output"]
        
        B --> D["Linear (Identity)"]
        B --> E["ReLU"]
        B --> F["PReLU"]
        B --> G["LeakyReLU"]
        B --> H["Sigmoid"]
        B --> I["Softmax"]
        B --> J["Tanh"]
        B --> K["GELU"]
        B --> L["Swish"]
    end
    
    subgraph "Function Call Pattern"
        M["activation_function = activations.get('relu')"]
        N["activated_tensor = activation_function()(tensor)"]
        M --> N
    end
```

Sources: [asteroid/masknn/activations.py:1-93]()

### Available Activation Functions

Asteroid provides the following activation functions:

| Function Name | Description |
|---------------|-------------|
| `linear` | No activation (identity function) |
| `relu` | Rectified Linear Unit |
| `prelu` | Parametric ReLU with learnable parameter |
| `leaky_relu` | Leaky ReLU with fixed negative slope |
| `sigmoid` | Sigmoid activation (0 to 1) |
| `softmax` | Softmax normalization across specified dimension |
| `tanh` | Hyperbolic tangent (-1 to 1) |
| `gelu` | Gaussian Error Linear Unit |
| `swish` | Swish activation (x * sigmoid(x)) |

Sources: [asteroid/masknn/activations.py:7-48]()

### Custom Swish Activation

Asteroid implements a custom Swish activation function, which is defined as `x * sigmoid(x)`:

```python
class Swish(nn.Module):
    def __init__(self):
        super(Swish, self).__init__()

    def forward(self, x):
        return x * torch.sigmoid(x)
```

Sources: [asteroid/masknn/activations.py:7-12]()

## The Registry System

Asteroid uses a registry pattern for both normalization layers and activation functions. This allows components to be referenced by string identifiers, which enables flexible configuration through configuration files.

```mermaid
flowchart TD
    subgraph "Component Registry System"
        A["User Configuration"] --> B["String Identifier\n(e.g., 'gLN', 'relu')"]
        B --> C{"Component\nRegistry"}
        C --> D["Instantiated Component"]
        
        E["Custom Component"] --> F["register_norm() or\nregister_activation()"]
        F --> C
        
        G["get(identifier)"] --> C
        C --> H["Component Classes or Functions"]
    end
```

Sources: [asteroid/masknn/norms.py:140-181](), [asteroid/masknn/activations.py:51-82]()

### Using the Registry System

Components can be retrieved using the `get()` function from their respective modules:

```python
# Getting a normalization layer
norm_layer = norms.get('gLN')(channel_size=64)

# Getting an activation function
activation_func = activations.get('relu')()
```

The `get()` function supports:
- String identifiers (e.g., 'gLN', 'relu')
- Callable objects (returns them as-is)
- None (returns None)

Sources: [asteroid/masknn/norms.py:152-172](), [asteroid/masknn/activations.py:63-83]()

### Registering Custom Components

Users can extend Asteroid with custom normalization layers and activation functions by registering them with the registry system:

```python
# Registering a custom normalization layer
class MyCustomNorm(nn.Module):
    # Implementation...
    pass

norms.register_norm(MyCustomNorm)

# Registering a custom activation function
def my_custom_activation():
    # Implementation...
    return custom_activation_module

activations.register_activation(my_custom_activation)
```

After registration, custom components can be retrieved using their class/function name as a string identifier.

Sources: [asteroid/masknn/norms.py:140-149](), [asteroid/masknn/activations.py:51-60]()

## Complex-Valued Support

Asteroid supports complex-valued operations by providing special handling for complex normalization and activation through the `get_complex()` function:

```mermaid
graph TD
    subgraph "Complex-Valued Support"
        A["Complex Tensor\n(Real and Imaginary Parts)"] --> B["get_complex('gLN')"]
        B --> C["OnReIm Wrapper"]
        C --> D["Apply Normalization/Activation\nto Real and Imaginary Parts"]
        D --> E["Processed Complex Tensor"]
    end
```

Sources: [asteroid/masknn/norms.py:175-181](), [asteroid/masknn/activations.py:86-92]()

The `get_complex()` function wraps real-valued normalization layers and activation functions with the `OnReIm` utility, which applies the operation separately to the real and imaginary parts of complex tensors.

Example usage:
```python
# Get a complex-compatible normalization
complex_norm = norms.get_complex('gLN')(channel_size=64)

# Get a complex-compatible activation
complex_activation = activations.get_complex('relu')()
```

Sources: [asteroid/masknn/norms.py:175-181](), [asteroid/masknn/activations.py:86-92]()

## Integration with Model Components

Normalization layers and activation functions are essential components in audio source separation models. They are commonly used in the masker networks within encoder-masker-decoder architectures.

```mermaid
graph TD
    subgraph "Typical Usage in Models"
        A["Input Features"] --> B["Conv Layer"]
        B --> C["Normalization Layer\n(e.g., gLN, cLN)"]
        C --> D["Activation Function\n(e.g., relu, prelu)"]
        D --> E["Next Layer"]
    end
    
    subgraph "Model Configuration"
        F["model_config = {\n  'norm_type': 'gLN',\n  'activation': 'relu'\n}"]
        G["norm_layer = norms.get(model_config['norm_type'])"]
        H["activation = activations.get(model_config['activation'])"]
        F --> G
        F --> H
    end
```

The modular design allows model architectures to be configured with different normalization and activation combinations, enabling experimentation with various model variants.

Sources: [asteroid/masknn/norms.py:1-182](), [asteroid/masknn/activations.py:1-93]()

## Summary

Normalization layers and activation functions are fundamental building blocks in Asteroid's neural network architecture:

- **Normalization layers** provide various ways to normalize inputs across different dimensions, helping stabilize training and improve convergence.
- **Activation functions** introduce non-linearities that enable neural networks to learn complex patterns.
- The **registry system** facilitates easy configuration and extension of these components.
- **Complex-valued support** extends functionality to complex-valued tensors, which are common in audio processing.

Together, these components provide the flexibility needed to build effective audio source separation models while maintaining a clean and modular architecture.

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [asteroid/dsp/__init__.py](asteroid/dsp/__init__.py)
- [asteroid/dsp/beamforming.py](asteroid/dsp/beamforming.py)
- [docs/source/package_reference/dsp.rst](docs/source/package_reference/dsp.rst)
- [requirements/install.txt](requirements/install.txt)
- [requirements/torchhub.txt](requirements/torchhub.txt)
- [tests/dsp/beamforming_test.py](tests/dsp/beamforming_test.py)
- [tests/dsp/overlap_add_test.py](tests/dsp/overlap_add_test.py)

</details>



This page provides an overview of the Digital Signal Processing (DSP) components used in Asteroid for processing audio signals. These components form a crucial part of the audio source separation pipeline, enabling efficient and effective transformation and manipulation of audio data. 

The document covers three main audio processing components: Filterbanks, Beamforming, and Overlap-Add techniques. For information about loss functions and metrics used in audio separation, see [Evaluation and Metrics](#6).

## Overview of Audio Processing in Asteroid

Asteroid's audio processing components provide the foundation for manipulating audio signals within the source separation framework. These components handle tasks such as time-frequency transformation, spatial audio processing, and efficient processing of long audio sequences.

```mermaid
flowchart LR
    A["Input Audio"] --> B["Audio Processing"]
    B --> C["Filterbanks"]
    B --> D["Beamforming"]
    B --> E["Overlap-Add"]
    
    C --> F["Time-Frequency Representation"]
    D --> G["Spatial Audio Enhancement"]
    E --> H["Long Sequence Processing"]
    
    F --> I["Model Processing"]
    G --> I
    H --> I
    
    I --> J["Output Audio"]
```

Sources: [asteroid/dsp/__init__.py:1-16](), [docs/source/package_reference/dsp.rst:1-39]()

## Filterbanks

Filterbanks in Asteroid provide time-frequency transforms that convert audio signals from the time domain to a time-frequency representation and back. These transforms are essential for audio source separation tasks, as many separation algorithms operate in the time-frequency domain.

While the core filterbank implementations are provided by the separate `asteroid-filterbanks` package, they integrate seamlessly with Asteroid's architecture. Filterbanks are used as encoders and decoders in encoder-masker-decoder model architectures.

```mermaid
flowchart LR
    A["Time-Domain Signal"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Time-Domain Signal"]
```

Sources: [requirements/torchhub.txt:1-11](), [tests/dsp/beamforming_test.py:1-100]()

## Beamforming

Beamforming is a spatial audio processing technique used to enhance signals from a specific direction while suppressing noise from other directions. Asteroid provides several beamforming implementations through its `Beamformer` classes.

### Beamforming Architecture

```mermaid
flowchart TD
    A["Multi-Channel Audio"] --> B["STFT"]
    B --> C["Spatial Covariance Matrix Computation"]
    C --> D["Target SCM"]
    C --> E["Noise SCM"]
    D --> F["Beamformer Calculation"]
    E --> F
    F --> G["Apply Beamforming Vector"]
    B --> G
    G --> H["Enhanced STFT"]
    H --> I["ISTFT"]
    I --> J["Enhanced Audio"]
    
    subgraph "Beamformer Types"
        K["RTFMVDRBeamformer"]
        L["SoudenMVDRBeamformer"]
        M["SDWMWFBeamformer"]
        N["GEVBeamformer"]
        O["GEVDBeamformer"]
    end
```

Asteroid provides a comprehensive set of beamformer implementations for multi-channel audio enhancement:

1. **Base Beamformer Class** - `Beamformer`: Provides common utilities for applying beamforming vectors and reference microphone selection.

2. **RTF-based MVDR** - `RTFMVDRBeamformer`: Implements the Minimum Variance Distortionless Response beamformer using Relative Transfer Functions (RTF).

3. **Souden's MVDR** - `SoudenMVDRBeamformer`: Implements Souden's formulation of the MVDR beamformer.

4. **SDW-MWF** - `SDWMWFBeamformer`: Implements the Speech Distortion Weighted Multichannel Wiener Filter.

5. **GEV** - `GEVBeamformer`: Implements the Generalized Eigenvalue beamformer.

6. **GEVD** - `GEVDBeamformer`: Implements the Generalized Eigenvalue Decomposition beamformer.

7. **SCM Computation** - `SCM`: Class for computing the Spatial Covariance Matrix from STFT signals.

Each beamformer works with spatial covariance matrices (SCM) that represent the spatial characteristics of the target and noise signals.

Example usage flow:
1. Compute STFT of the multi-channel mixture
2. Compute target and noise SCMs
3. Apply an appropriate beamformer to get the enhanced signal
4. Convert back to time domain using ISTFT

Sources: [asteroid/dsp/beamforming.py:1-526](), [tests/dsp/beamforming_test.py:1-100](), [docs/source/package_reference/dsp.rst:9-17]()

### Beamforming Mathematical Formulations

The beamformers in Asteroid implement different mathematical approaches to compute the optimal beamforming vector:

| Beamformer | Mathematical Formulation | Description |
|------------|--------------------------|-------------|
| RTFMVDRBeamformer | w = Σₙₙ⁻¹a / (a^H Σₙₙ⁻¹a) | MVDR using Relative Transfer Function |
| SoudenMVDRBeamformer | w = Σₙₙ⁻¹Σₛₛ / Tr(Σₙₙ⁻¹Σₛₛ)u | Souden's formulation of MVDR |
| SDWMWFBeamformer | w = (Σₛₛ + μΣₙₙ)⁻¹Σₛₛ | Speech Distortion Weighted MWF |
| GEVBeamformer | w = MaxEig{Σₙₙ⁻¹Σₛₛ} | Generalized Eigenvalue beamformer |
| GEVDBeamformer | Low-rank approximation based MWF | GEV with low-rank approximation |

Where:
- Σₛₛ: Target speech spatial covariance matrix
- Σₙₙ: Noise spatial covariance matrix
- a: Relative transfer function vector
- u: Reference microphone selection vector
- μ: Speech distortion weight parameter

Sources: [asteroid/dsp/beamforming.py:74-333]()

## Overlap-Add Processing

For processing long audio sequences that exceed the capacity of neural network models, Asteroid provides an overlap-add framework that chunks the audio, processes each chunk, and then recombines them.

```mermaid
flowchart LR
    A["Long Audio Signal"] --> B["Chunk into Segments"]
    B --> C["Apply Window"]
    C --> D["Process Each Segment"]
    D --> E["Apply Window"]
    E --> F["Overlap-Add Reconstruction"]
    F --> G["Reconstructed Long Signal"]
    
    subgraph "Implemented Classes"
        H["LambdaOverlapAdd"]
        I["DualPathProcessing"]
    end
```

### Key Components

1. **LambdaOverlapAdd**: Applies a neural network function to chunks of audio data with overlap-add reconstruction.
   - Handles any callable function (including neural networks)
   - Supports various window functions for smooth transitions
   - Automatically handles proper scaling and overlap

2. **DualPathProcessing**: A specialized form of chunk-based processing inspired by the dual-path RNN architecture.

### Implementation Details

The `LambdaOverlapAdd` class divides the input signal into overlapping chunks, applies the processing function to each chunk, and then reconstructs the output signal by adding the overlapping segments together. This approach enables processing arbitrarily long sequences while maintaining context across chunk boundaries.

The window function (e.g., Hann window) helps ensure smooth transitions between chunks, preventing artifacts at the chunk boundaries. The hop size parameter controls the amount of overlap between consecutive chunks.

Sources: [asteroid/dsp/__init__.py:1-16](), [tests/dsp/overlap_add_test.py:1-19](), [docs/source/package_reference/dsp.rst:19-22]()

## Integration with the Asteroid Framework

The audio processing components are designed to integrate seamlessly with Asteroid's model architecture and training framework.

```mermaid
flowchart TD
    A["Audio Processing Components"] --> B["Models"]
    A --> C["Training"]
    
    B --> D["BaseEncoderMaskerDecoder"]
    D --> E["Encoder"]
    D --> F["Masker"]
    D --> G["Decoder"]
    
    E --> H["Filterbanks"]
    F --> I["Neural Networks"]
    G --> J["Filterbanks"]
    
    K["Multi-Channel Input"] --> L["Beamforming"]
    L --> M["Single-Channel Enhanced Signal"]
    
    N["Long Audio"] --> O["Overlap-Add Processing"]
    O --> P["Processed Long Audio"]
```

The audio processing components fit into the overall framework as follows:

1. **Filterbanks**: Used in encoder-masker-decoder architectures as the encoder and decoder components.

2. **Beamforming**: Used as a pre-processing step for multi-channel inputs or as a post-processing step to enhance separated signals.

3. **Overlap-Add**: Used to process long audio sequences with models designed for shorter segments.

Sources: [asteroid/dsp/__init__.py:1-16](), [docs/source/package_reference/dsp.rst:1-39]()

## Additional Audio Processing Utilities

Asteroid provides additional audio processing utilities for specific tasks:

1. **Mixture Consistency**: Ensures that the separated signals sum to the original mixture.

2. **Voice Activity Detection (VAD)**: Detects regions of speech activity in an audio signal.

3. **Delta Features**: Computes delta and acceleration features from feature vectors.

Sources: [docs/source/package_reference/dsp.rst:29-39](), [asteroid/dsp/__init__.py:1-16]()

## Dependencies

The audio processing components in Asteroid rely on several external libraries:

- **PyTorch**: For tensor operations and automatic differentiation
- **NumPy/SciPy**: For numerical operations
- **asteroid-filterbanks**: For time-frequency transforms
- **torchaudio**: For additional audio processing utilities
- **julius**: For audio resampling and other DSP operations

Sources: [requirements/install.txt:1-12](), [requirements/torchhub.txt:1-11]()

---

# Page: Filterbanks

# Filterbanks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/engine/optimizers_test.py](tests/engine/optimizers_test.py)
- [tests/masknn/activations_test.py](tests/masknn/activations_test.py)
- [tests/masknn/norms_test.py](tests/masknn/norms_test.py)

</details>



Filterbanks are a cornerstone of audio processing in Asteroid, providing critical time-frequency transformation capabilities for audio source separation tasks. They serve as the interface between time-domain audio signals and time-frequency representations where separation algorithms can efficiently operate.

For information about other audio processing components, see [Beamforming](#4.2) and [Overlap-Add](#4.3).

## Purpose and Function

In the audio source separation pipeline, filterbanks serve dual roles:

1. **Encoding (Analysis)**: Converting time-domain audio waveforms into time-frequency representations
2. **Decoding (Synthesis)**: Transforming processed time-frequency representations back to time-domain audio signals

This bidirectional transformation capability is fundamental to the encoder-masker-decoder pattern used in most source separation models within Asteroid.

```mermaid
graph LR
    A["Input Audio"] --> B["Filterbank Encoder"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masking Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Filterbank Decoder"]
    H --> I["Separated Audio"]
    
    subgraph "Filterbank Components"
        B
        H
    end
```

Sources: High-level system overview diagrams

## Types of Filterbanks

Asteroid implements several types of filterbanks, ranging from traditional fixed transforms to fully learnable options:

```mermaid
graph TD
    A["Filterbanks"] --> B["Learnable Filterbanks"]
    A --> C["Fixed Filterbanks"]
    
    B --> B1["FreeFB"]
    B --> B2["Parameterized Filterbanks"]
    
    B2 --> B2a["AnalyticFB"]
    B2 --> B2b["ParamSincFB"]
    
    C --> C1["STFTFB"]
    C --> C2["MelFB"]
```

### Fixed Filterbanks
These use predetermined filter shapes:
- **STFTFB**: Short-Time Fourier Transform-based filterbank using sinusoidal bases
- **MelFB**: Mel-scale filterbank that approximates human auditory perception

### Learnable Filterbanks
These optimize their filter shapes during training:
- **FreeFB**: Unconstrained filterbank that learns optimal filter shapes for the task
- **AnalyticFB**: Filterbank constrained to use analytic filters with learnable parameters
- **ParamSincFB**: Parameterized sinc-based filterbank with learnable band parameters

Sources: Model architecture pattern diagrams

## Implementation Architecture

Filterbanks in Asteroid follow an object-oriented design pattern where all implementations extend from a base `Filterbank` class that defines common functionality:

```mermaid
classDiagram
    class "Filterbank" {
        <<Abstract>>
        +forward(waveform)
        +inverse(spec)
        +sample_rate
        +n_filters
        +stride
    }
    
    "Filterbank" <|-- "FreeFB"
    "Filterbank" <|-- "AnalyticFB"
    "Filterbank" <|-- "ParamSincFB"
    "Filterbank" <|-- "STFTFB"
    "Filterbank" <|-- "MelFB"
    
    class "FreeFB" {
        +kernel_size
        +stride
        +forward(waveform)
        +inverse(spec)
    }
    
    class "STFTFB" {
        +n_filters
        +kernel_size
        +stride
        +window
        +forward(waveform)
        +inverse(spec)
    }
```

Sources: High-level system overview diagrams

## Integration with Asteroid Models

Filterbanks integrate with Asteroid's model architecture through the `BaseEncoderMaskerDecoder` pattern (see [Base Models](#2.1)). This pattern employs a filterbank as both encoder and decoder, with a masking network in between:

```mermaid
graph TD
    A["BaseEncoderMaskerDecoder"] --> B["Encoder (Filterbank)"]
    A --> C["Masker Network"]
    A --> D["Decoder (Filterbank)"]
    
    B --> B1["STFTFB"]
    B --> B2["FreeFB"]
    B --> B3["ParamSincFB"]
    
    C --> C1["TDConvNet"]
    C --> C2["DPRNN"]
    C --> C3["Transformer-based"]
    
    D --> D1["STFTFB"]
    D --> D2["FreeFB"]
    D --> D3["ParamSincFB"]
```

Sources: Model architecture pattern diagrams

## Common Properties and Parameters

Most filterbanks in Asteroid share these configurable parameters:

| Parameter | Description |
|-----------|-------------|
| `n_filters` | Number of filters (frequency bands) |
| `kernel_size` | Time-domain filter length |
| `stride` | Hop size between frames |
| `sample_rate` | Audio sampling rate (for some filterbanks) |
| `min_freq` | Minimum frequency (for parameterized filterbanks) |
| `max_freq` | Maximum frequency (for parameterized filterbanks) |

Sources: High-level system overview diagrams

## Interaction with Other Components

Filterbanks work in conjunction with other key components in Asteroid:

1. **Mask Networks ([3.1](#3.1))**: Process filterbank encoder outputs to estimate separation masks
2. **Beamforming ([4.2](#4.2))**: May use filterbank outputs for spatial processing in multi-channel audio
3. **Overlap-Add ([4.3](#4.3))**: Enables processing long audio sequences with filterbanks designed for short segments

## Selection Considerations

When choosing a filterbank for a source separation task, consider:

1. **Time-Frequency Resolution**: Different filterbanks offer different trade-offs between time and frequency resolution
2. **Computational Efficiency**: Some transforms require more processing power than others
3. **Parameter Count**: Learnable filterbanks add trainable parameters to your model
4. **Reconstruction Quality**: Some filterbanks provide perfect reconstruction while others are approximate
5. **Domain Knowledge**: For certain applications, traditional transforms like STFT may be preferred based on domain expertise

Sources: High-level system overview diagrams, Model architecture pattern diagrams

## Implementation Features

Asteroid's filterbanks utilize PyTorch's capabilities for maximum efficiency:

- **PyTorch Integration**: Implemented as `nn.Module` subclasses for seamless integration with neural networks
- **GPU Acceleration**: All operations can run on GPU for faster processing
- **Batch Processing**: Efficient handling of batches of audio signals
- **Gradient Flow**: Supports backpropagation through both encoding and decoding operations

Sources: High-level system overview diagrams

---

# Page: Beamforming

# Beamforming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [asteroid/dsp/__init__.py](asteroid/dsp/__init__.py)
- [asteroid/dsp/beamforming.py](asteroid/dsp/beamforming.py)
- [docs/source/package_reference/dsp.rst](docs/source/package_reference/dsp.rst)
- [tests/dsp/beamforming_test.py](tests/dsp/beamforming_test.py)

</details>



Beamforming is a spatial audio processing technique implemented in Asteroid for multi-channel audio source separation. This module provides various beamforming algorithms that can be used to extract target signals from noisy multi-microphone recordings by exploiting spatial information.

For information about time-frequency transforms used in conjunction with beamforming, see [Filterbanks](#4.1). For longer sequence processing that may be used with beamforming outputs, see [Overlap-Add](#4.3).

Sources: [asteroid/dsp/beamforming.py:1-526]()

## Overview

Beamforming in Asteroid focuses on estimating and applying spatial filters to multi-channel audio in the time-frequency domain. The implementation follows a modular approach with a base `Beamformer` class and several specific algorithms derived from it.

```mermaid
flowchart TD
    A["Input Multi-Channel Audio"] --> B["STFT Transform"]
    B --> C["Compute SCMs (Spatial Covariance Matrices)"]
    C --> D["Estimate Beamforming Vectors"]
    D --> E["Apply Beamforming"]
    E --> F["ISTFT Transform"]
    F --> G["Enhanced Audio Output"]
    
    subgraph "SCM Computation"
        C1["Target SCM"] --> C
        C2["Noise SCM"] --> C
    end
    
    subgraph "Beamforming Types"
        D1["MVDR (RTF/Souden)"]
        D2["SDW-MWF"]
        D3["GEV"]
        D4["GEVD"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources: [asteroid/dsp/beamforming.py:7-333]()

## Core Classes

Asteroid's beamforming implementation is built around the following key classes:

```mermaid
classDiagram
    class Beamformer {
        +apply_beamforming_vector(bf_vector, mix)
        +get_reference_mic_vects(ref_mic, bf_mat, target_scm, noise_scm)
    }
    
    class SCM {
        +forward(x, mask, normalize)
    }
    
    Beamformer <|-- RTFMVDRBeamformer
    Beamformer <|-- SoudenMVDRBeamformer
    Beamformer <|-- SDWMWFBeamformer
    Beamformer <|-- GEVBeamformer
    Beamformer <|-- GEVDBeamformer
    
    note for Beamformer "Base class for all beamforming algorithms"
    note for SCM "Computes Spatial Covariance Matrices"
```

Sources: [asteroid/dsp/beamforming.py:7-15](), [asteroid/dsp/beamforming.py:335-356]()

### Base Beamformer Class

The `Beamformer` class serves as the foundation for all beamforming implementations. It provides common utility methods:

- `apply_beamforming_vector`: Applies a beamforming vector to a mixture signal
- `get_reference_mic_vects`: Handles reference microphone selection, which is crucial for many beamforming techniques

Sources: [asteroid/dsp/beamforming.py:13-71]()

### Spatial Covariance Matrix (SCM)

The `SCM` class computes spatial covariance matrices from STFT signals, which are essential for all beamforming algorithms. The computation can be optionally masked (for example, to focus on time-frequency bins dominated by the target signal).

```python
# Example usage
scm = SCM()
target_scm = scm(target_stft, mask=target_mask)
noise_scm = scm(noise_stft, mask=noise_mask)
```

Sources: [asteroid/dsp/beamforming.py:7-10](), [asteroid/dsp/beamforming.py:335-356]()

## Beamforming Algorithms

Asteroid implements several state-of-the-art beamforming algorithms, each suited for different scenarios.

### MVDR Beamformers

Two implementations of Minimum Variance Distortionless Response (MVDR) beamformers are provided:

1. **RTF-based MVDR** (`RTFMVDRBeamformer`): Uses the relative transfer function (RTF) estimated from the target SCM.
2. **Souden's MVDR** (`SoudenMVDRBeamformer`): Implements Souden's formulation, which can be more robust in some scenarios.

MVDR beamformers aim to minimize noise power while maintaining a distortionless response in the target direction.

Sources: [asteroid/dsp/beamforming.py:74-172]()

### SDW-MWF Beamformer

The Speech Distortion Weighted Multichannel Wiener Filter (`SDWMWFBeamformer`) allows controlling the trade-off between noise reduction and speech distortion through a μ parameter. Higher μ values prioritize noise reduction at the cost of more speech distortion.

Sources: [asteroid/dsp/beamforming.py:175-214]()

### GEV Beamformer

The Generalized Eigenvector (`GEVBeamformer`) approach finds the spatial filter that maximizes the signal-to-noise ratio. It achieves this by extracting the eigenvector corresponding to the maximum eigenvalue of the generalized eigenvalue decomposition of the target SCM and noise SCM.

Sources: [asteroid/dsp/beamforming.py:217-248]()

### GEVD Beamformer

The Generalized Eigenvalue Decomposition (`GEVDBeamformer`) beamformer extends the GEV approach by incorporating a speech distortion parameter (similar to SDW-MWF) and allowing for low-rank approximations of the target covariance matrix.

Sources: [asteroid/dsp/beamforming.py:251-332]()

## Supported Configurations

The beamforming algorithms work with various microphone configurations:

| Algorithm | Configurable Parameters | Supported Features |
|-----------|------------------------|-------------------|
| RTF-MVDR | - | Relative Transfer Function estimation |
| Souden-MVDR | Reference microphone | A-posteriori SNR reference mic selection |
| SDW-MWF | μ parameter, Reference microphone | Trade-off between noise reduction and distortion |
| GEV | - | Maximum SNR beamforming |
| GEVD | μ parameter, rank | Low-rank approximation, Distortion control |

Sources: [asteroid/dsp/beamforming.py:74-332](), [tests/dsp/beamforming_test.py:25-93]()

## Implementation Details

### Tensor Shapes

Beamforming operations in Asteroid expect specific tensor shapes:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `mix` | (batch, mics, freqs, frames) | Mixed STFT signal |
| `target_scm` | (batch, mics, mics, freqs) | Target spatial covariance matrix |
| `noise_scm` | (batch, mics, mics, freqs) | Noise spatial covariance matrix |
| `bf_vector` | (batch, mics, freqs) | Computed beamforming vector |
| `output` | (batch, freqs, frames) | Beamformed STFT signal |

Sources: [asteroid/dsp/beamforming.py:17-24](), [asteroid/dsp/beamforming.py:88-93]()

### Numerical Stability

Beamforming involves matrix operations that can be numerically unstable. Asteroid includes specialized functions to ensure stability:

- `stable_solve`: Ensures matrix inversion is stable by adding regularization if needed
- `stable_cholesky`: Computes stable Cholesky decomposition with regularization
- `condition_scm`: Conditions SCM matrices to improve stability

These functions automatically handle precision conversions and apply appropriate regularization when needed.

Sources: [asteroid/dsp/beamforming.py:390-454]()

## Usage Example

Here's a typical workflow for using beamforming in Asteroid:

```python
# 1. Compute STFT of the multichannel signals
mix_stft = stft(mix)  # shape: (batch, mics, freqs, frames)

# 2. Compute SCMs for target and noise
scm = SCM()
target_scm = scm(target_stft, mask=target_mask)
noise_scm = scm(noise_stft, mask=noise_mask)

# 3. Create and apply a beamformer
beamformer = SoudenMVDRBeamformer()
enhanced_stft = beamformer(mix=mix_stft, target_scm=target_scm, noise_scm=noise_scm)

# 4. Convert back to time domain
enhanced_audio = istft(enhanced_stft)
```

Sources: [tests/dsp/beamforming_test.py:25-42]()

## Technical Notes

### Reference Microphone Selection

Many beamforming algorithms require selecting a reference microphone. Asteroid supports several methods:

1. Explicit index specification
2. Per-batch reference microphone indices
3. Optimal reference microphone selection based on a-posteriori SNR

The function `get_optimal_reference_mic` implements automatic selection of the microphone with the highest post-beamforming SNR.

Sources: [asteroid/dsp/beamforming.py:27-71](), [asteroid/dsp/beamforming.py:359-387]()

### Complex Number Support

The beamforming implementation in Asteroid relies on PyTorch's complex number support, which requires PyTorch 1.8 or later. All internal operations handle complex tensors appropriately.

Sources: [tests/dsp/beamforming_test.py:17]()

---

# Page: Overlap-Add

# Overlap-Add

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [asteroid/dsp/overlap_add.py](asteroid/dsp/overlap_add.py)
- [asteroid/models/__init__.py](asteroid/models/__init__.py)
- [asteroid/models/base_models.py](asteroid/models/base_models.py)
- [asteroid/separate.py](asteroid/separate.py)
- [asteroid/utils/deprecation_utils.py](asteroid/utils/deprecation_utils.py)
- [requirements/install.txt](requirements/install.txt)
- [requirements/torchhub.txt](requirements/torchhub.txt)
- [tests/dsp/overlap_add_test.py](tests/dsp/overlap_add_test.py)
- [tests/models/models_test.py](tests/models/models_test.py)
- [tests/utils/deprecation_utils_test.py](tests/utils/deprecation_utils_test.py)

</details>



## Purpose and Scope

This document explains the overlap-add functionality in Asteroid, which enables processing of long audio sequences with models designed for shorter segments. Overlap-add is a critical technique that allows neural network models to handle arbitrarily long audio signals by breaking them into manageable chunks, processing each chunk independently, and recombining them seamlessly.

For information about other DSP components, see [Audio Processing](#4) or [Filterbanks](#4.1).

## Core Overlap-Add Classes

Asteroid implements two primary classes for overlap-add processing:

1. `LambdaOverlapAdd`: For applying any function (typically a neural network) to segments of a signal
2. `DualPathProcessing`: For dual-path processing as used in DPRNN (Dual-Path RNN) models

### Overlap-Add Processing Flow

```mermaid
graph TD
    A["Input Signal"] --> B["Segment into Overlapping Chunks"]
    B --> C["Process Each Chunk Independently"]
    C --> D["Apply Windowing"]
    D --> E["Recombine using Overlap-Add"]
    E --> F["Output Signal"]
```

Sources: [asteroid/dsp/overlap_add.py:1-339]()

## LambdaOverlapAdd Class

The `LambdaOverlapAdd` class allows any function (most commonly a neural network) to be applied to segments of an audio signal and then recombined using the overlap-add technique.

```mermaid
classDiagram
    class LambdaOverlapAdd {
        +nnet: callable
        +window_size: int
        +hop_size: int
        +n_src: int
        +window: Tensor
        +reorder_chunks: bool
        +enable_grad: bool
        
        +ola_forward(x): Tensor
        +forward(x): Tensor
        +_separate(wav): Tensor
    }
    
    LambdaOverlapAdd --|> nn.Module
    LambdaOverlapAdd --|> Separatable
```

Sources: [asteroid/dsp/overlap_add.py:6-158]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `nnet` | callable | Function to apply to each segment (typically a neural network) |
| `n_src` | int, optional | Number of sources in the output (if None, determined by network) |
| `window_size` | int | Size of segmenting window (must be even) |
| `hop_size` | int, optional | Segmentation hop size (default: window_size // 2) |
| `window` | str, optional | Window function name (e.g., "hann") |
| `reorder_chunks` | bool | Whether to reorder sources between consecutive segments |
| `enable_grad` | bool | Whether to enable gradient flow through the overlap-add process |

Sources: [asteroid/dsp/overlap_add.py:52-83]()

### Implementation Details

The core implementation is in the `ola_forward` method, which:

1. Segments the input signal using `torch.nn.functional.unfold`
2. Applies the neural network to each segment
3. Reorders sources between segments if `reorder_chunks=True`
4. Applies windowing for smooth transitions
5. Recombines segments using `torch.nn.functional.fold`

Sources: [asteroid/dsp/overlap_add.py:84-134]()

### Source Reordering

A key challenge in using overlap-add for source separation is ensuring consistent assignment of sources across segments (i.e., ensuring that "source 1" in one segment corresponds to the same sound source in the next segment). The `_reorder_sources` function addresses this by maximizing correlation in the overlapping regions:

```mermaid
graph TD
    A["Previous Chunk"] -->|"Extract Overlap Region"| C["Compute Correlation"]
    B["Current Chunk"] -->|"Extract Overlap Region"| C
    C --> D["Find Optimal Permutation using PIT"]
    D --> E["Reorder Current Chunk Sources"]
```

Sources: [asteroid/dsp/overlap_add.py:160-202]()

### Usage Example

```python
from asteroid import ConvTasNet
from asteroid.dsp import LambdaOverlapAdd

# Load a trained separation model
nnet = ConvTasNet(n_src=2)

# Create an overlap-add processor
continuous_nnet = LambdaOverlapAdd(
    nnet=nnet,
    n_src=2,
    window_size=64000,  # 4 seconds at 16 kHz
    hop_size=32000,     # 50% overlap
    window="hanning",
    reorder_chunks=True,
)

# Process a long audio signal
wav = torch.randn(1, 1, 500000)  # long audio (31.25 seconds at 16 kHz)
separated_sources = continuous_nnet(wav)  # (1, 2, ~500000)
```

Sources: [asteroid/dsp/overlap_add.py:31-50]()

## DualPathProcessing Class

The `DualPathProcessing` class implements a specialized form of overlap-add used in DPRNN (Dual-Path RNN) models. This approach enables efficient modeling of long sequences by alternating between intra-chunk and inter-chunk processing.

```mermaid
classDiagram
    class DualPathProcessing {
        +chunk_size: int
        +hop_size: int
        +n_orig_frames: int
        
        +unfold(x): Tensor
        +fold(x, output_size): Tensor
        +intra_process(x, module): Tensor
        +inter_process(x, module): Tensor
    }
    
    DualPathProcessing --|> nn.Module
```

Sources: [asteroid/dsp/overlap_add.py:205-339]()

### Dual-Path Processing Flow

```mermaid
graph TD
    A["Input Tensor (batch, channels, time)"] --> B["unfold()"]
    B --> C["Chunked Tensor (batch, channels, chunk_size, n_chunks)"]
    
    subgraph "Repeat for each Dual-Path block"
        C --> D["intra_process() - Process within chunks"]
        D --> E["inter_process() - Process across chunks"]
    end
    
    E --> F["fold()"]
    F --> G["Output Tensor (batch, channels, time)"]
```

Sources: [asteroid/dsp/overlap_add.py:207-217]()

### Key Methods

| Method | Description |
|--------|-------------|
| `unfold(x)` | Segments input tensor from (batch, channels, time) to (batch, channels, chunk_size, n_chunks) |
| `fold(x, output_size=None)` | Recombines chunked tensor back to original shape using overlap-add |
| `intra_process(x, module)` | Applies processing within each chunk (chunk_size dimension) |
| `inter_process(x, module)` | Applies processing across chunks (n_chunks dimension) |

Sources: [asteroid/dsp/overlap_add.py:225-338]()

### Implementation Details

- `unfold`: Reshapes the input using `torch.nn.functional.unfold` and caches the original frame length
- `fold`: Uses `torch.nn.functional.fold` to recombine chunks and scales by `chunk_size/hop_size`
- `intra_process`: Reshapes tensor to apply a module to each chunk independently
- `inter_process`: Reshapes tensor to apply a module across chunks

Sources: [asteroid/dsp/overlap_add.py:225-338]()

## Integration with Separation Pipeline

The `LambdaOverlapAdd` class implements the `Separatable` protocol, allowing it to be used seamlessly with Asteroid's separation functions:

```mermaid
graph TD
    A["Input Audio"] --> B["separate.separate()"]
    B --> C["LambdaOverlapAdd"]
    C --> D["Neural Network Model"]
    D --> C
    C --> E["Separated Audio"]
```

Sources: [asteroid/separate.py:1-219](), [asteroid/dsp/overlap_add.py:150-157]()

## Technical Considerations

### Window Functions

Proper windowing is crucial for smooth transitions between segments. The window function (typically a Hann window) ensures that the segments taper smoothly at the edges, preventing artifacts when recombined.

Sources: [asteroid/dsp/overlap_add.py:71-80]()

### Hop Size and Overlap

By default, the hop size is set to half the window size, providing 50% overlap between segments. This is a common choice that balances processing efficiency and reconstruction quality.

Sources: [asteroid/dsp/overlap_add.py:67]()

### Memory Efficiency

The `LambdaOverlapAdd` class processes segments one by one in a loop to minimize memory usage, rather than applying the network to all segments at once.

Sources: [asteroid/dsp/overlap_add.py:101-115]()

### Gradient Flow

The `enable_grad` parameter controls whether gradients flow through the overlap-add process, allowing for end-to-end training if needed.

Sources: [asteroid/dsp/overlap_add.py:146-147]()

## Practical Usage

The overlap-add functionality is particularly useful for:

1. Processing audio files of arbitrary length with fixed-size models
2. Reducing memory requirements when processing long sequences
3. Implementing efficient dual-path architectures like DPRNN

In real-world applications, you can use `LambdaOverlapAdd` to wrap any pretrained model for deployment on long-form audio:

```python
# Wrap a model for file separation
from asteroid.separate import file_separate
from asteroid.dsp import LambdaOverlapAdd

model = ConvTasNet(n_src=2)
continuous_model = LambdaOverlapAdd(model, n_src=2, window_size=64000)

# Separate an audio file
file_separate(continuous_model, "example.wav")
```

Sources: [asteroid/dsp/overlap_add.py:47-49](), [tests/models/models_test.py:317-329]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/engine/schedulers.py](asteroid/engine/schedulers.py)
- [asteroid/engine/system.py](asteroid/engine/system.py)
- [asteroid/utils/test_utils.py](asteroid/utils/test_utils.py)
- [egs/librimix/ConvTasNet/train.py](egs/librimix/ConvTasNet/train.py)
- [egs/wham/ConvTasNet/train.py](egs/wham/ConvTasNet/train.py)
- [egs/wham/DPRNN/train.py](egs/wham/DPRNN/train.py)
- [egs/wham/DPTNet/train.py](egs/wham/DPTNet/train.py)
- [egs/wham/DynamicMixing/train.py](egs/wham/DynamicMixing/train.py)
- [egs/wham/FilterbankDesign/train.py](egs/wham/FilterbankDesign/train.py)
- [egs/wham/TwoStep/train.py](egs/wham/TwoStep/train.py)
- [egs/whamr/TasNet/train.py](egs/whamr/TasNet/train.py)
- [tests/engine/scheduler_test.py](tests/engine/scheduler_test.py)
- [tests/engine/system_test.py](tests/engine/system_test.py)

</details>



The Asteroid Training Framework provides a standardized way to train audio source separation models using PyTorch Lightning. It offers abstractions that simplify the training process while providing flexibility for customization. This page documents the core components and usage of the training framework.

For information about specific model implementations, see [Model Implementations](#2.2). For details on evaluation and metrics, see [Evaluation and Metrics](#6).

## Core Components

The training framework is built around the `System` class, which wraps a model and provides standardized interfaces for training and evaluation. It integrates with PyTorch Lightning to enable efficient GPU training, distributed computing, and other advanced features.

```mermaid
flowchart TD
    A["PyTorch Lightning Trainer"] --> B["System Class"]
    
    B --> C["Model"]
    B --> D["Loss Function"]
    B --> E["Optimizer"]
    B --> F["Scheduler"]
    B --> G["DataLoaders"]
    
    C --> C1["Separation Model<br>(ConvTasNet, DPRNNTasNet, etc.)"]
    D --> D1["PITLossWrapper"]
    E --> E1["Adam, SGD, etc."]
    F --> F1["ReduceLROnPlateau, NoamScheduler, etc."]
    G --> G1["Train Loader"]
    G --> G2["Validation Loader"]
    
    style B stroke-width:3px
```

Sources: [asteroid/engine/system.py:1-204](), [egs/wham/ConvTasNet/train.py:1-142]()

## System Class

The `System` class serves as the core of the training framework. It inherits from PyTorch Lightning's `LightningModule` and provides the necessary methods for training and validation.

### Class Structure

```mermaid
classDiagram
    class System {
        +model
        +optimizer
        +loss_func
        +train_loader
        +val_loader
        +scheduler
        +config
        +forward()
        +common_step()
        +training_step()
        +validation_step()
        +configure_optimizers()
        +train_dataloader()
        +val_dataloader()
    }
    
    System --|> LightningModule
```

Sources: [asteroid/engine/system.py:8-204]()

### Key Methods

The `System` class provides several key methods that control the training process:

- `forward()`: Passes inputs through the model
- `common_step()`: Common logic between training and validation steps
- `training_step()`: Defines what happens in a training step
- `validation_step()`: Defines what happens in a validation step
- `configure_optimizers()`: Sets up optimizers and schedulers
- `train_dataloader()` and `val_dataloader()`: Return the appropriate dataloaders

Sources: [asteroid/engine/system.py:67-178]()

## Training Pipeline

The typical training pipeline in Asteroid involves:

1. Creating a dataset and dataloader
2. Instantiating a model
3. Creating an optimizer and scheduler
4. Configuring a loss function
5. Creating a `System` instance
6. Setting up callbacks for checkpointing and early stopping
7. Training with PyTorch Lightning's `Trainer`

```mermaid
flowchart TB
    A["Dataset Definition"] --> B["DataLoader Creation"]
    B --> C["Model Instantiation"]
    C --> D["Optimizer & Scheduler Setup"]
    D --> E["Loss Function Configuration"]
    E --> F["System Instantiation"]
    F --> G["Callback Setup<br>(Checkpointing, Early Stopping)"]
    G --> H["Training with Lightning Trainer"]
    H --> I["Model Saving & Publishing"]
    
    subgraph "System Class Scope"
        F
        H
    end
```

Sources: [egs/wham/ConvTasNet/train.py:28-119](), [egs/wham/DPRNN/train.py:27-118]()

### Example Training Flow

Here's how a typical training script in Asteroid is structured:

1. Define datasets and dataloaders:
```python
train_set = WhamDataset(
    conf["data"]["train_dir"],
    conf["data"]["task"],
    sample_rate=conf["data"]["sample_rate"],
    nondefault_nsrc=conf["data"]["nondefault_nsrc"],
)
train_loader = DataLoader(
    train_set,
    shuffle=True,
    batch_size=conf["training"]["batch_size"],
    num_workers=conf["training"]["num_workers"],
    drop_last=True,
)
```

2. Create model and optimizer:
```python
model = ConvTasNet(
    **conf["filterbank"], **conf["masknet"], sample_rate=conf["data"]["sample_rate"]
)
optimizer = make_optimizer(model.parameters(), **conf["optim"])
```

3. Configure loss function:
```python
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from="pw_mtx")
```

4. Create System instance:
```python
system = System(
    model=model,
    loss_func=loss_func,
    optimizer=optimizer,
    train_loader=train_loader,
    val_loader=val_loader,
    scheduler=scheduler,
    config=conf,
)
```

5. Set up callbacks and train:
```python
callbacks = []
checkpoint = ModelCheckpoint(
    checkpoint_dir, monitor="val_loss", mode="min", save_top_k=5, verbose=True
)
callbacks.append(checkpoint)
if conf["training"]["early_stop"]:
    callbacks.append(EarlyStopping(monitor="val_loss", mode="min", patience=30, verbose=True))

trainer = pl.Trainer(
    max_epochs=conf["training"]["epochs"],
    callbacks=callbacks,
    default_root_dir=exp_dir,
    accelerator="gpu" if torch.cuda.is_available() else "cpu",
    strategy="ddp",
    devices="auto",
    limit_train_batches=1.0,
    gradient_clip_val=5.0,
)
trainer.fit(system)
```

Sources: [egs/wham/ConvTasNet/train.py:28-119](), [egs/librimix/ConvTasNet/train.py:27-108]()

## Schedulers

Asteroid provides several learning rate schedulers in addition to those available in PyTorch:

### Available Schedulers

| Scheduler | Description |
|-----------|-------------|
| `NoamScheduler` | Implements the scheduler from "Attention is All You Need" with warmup steps and inverse square root decay |
| `DPTNetScheduler` | Scheduler used in Dual-Path Transformer Network with warmup and exponential decay |
| `SinkPITBetaScheduler` | Scheduler for the beta parameter in SinkPIT loss function |

```mermaid
flowchart TD
    A["BaseScheduler"] --> B["NoamScheduler"]
    A --> C["DPTNetScheduler"]
    D["pytorch_lightning.callbacks.Callback"] --> E["SinkPITBetaScheduler"]
    
    B --> F["step()"]
    C --> G["step()"]
    E --> H["on_train_epoch_start()"]
```

Sources: [asteroid/engine/schedulers.py:8-61](), [asteroid/engine/schedulers.py:61-151](), [asteroid/engine/schedulers.py:159-189]()

### Integration with System Class

The `System` class handles schedulers in the `configure_optimizers` method. It supports:

- Single schedulers
- Multiple schedulers
- Dictionary configurations with monitoring metrics
- Step-based and epoch-based schedulers

```python
def configure_optimizers(self):
    if self.scheduler is None:
        return self.optimizer
    
    # Support for multiple schedulers
    if not isinstance(self.scheduler, (list, tuple)):
        self.scheduler = [self.scheduler]
        
    # Configure scheduler parameters
    epoch_schedulers = []
    for sched in self.scheduler:
        # Handle plain schedulers
        if not isinstance(sched, dict):
            if isinstance(sched, ReduceLROnPlateau):
                sched = {"scheduler": sched, "monitor": self.default_monitor}
            epoch_schedulers.append(sched)
        # Handle dict-configured schedulers
        else:
            sched.setdefault("monitor", self.default_monitor)
            sched.setdefault("frequency", 1)
            # Backward compatibility
            if sched["interval"] == "batch":
                sched["interval"] = "step"
            epoch_schedulers.append(sched)
            
    return [self.optimizer], epoch_schedulers
```

Sources: [asteroid/engine/system.py:139-164]()

## Custom Training Logic

### Extending the System Class

To customize training behavior, you can subclass the `System` class and override methods:

```python
class CustomSystem(System):
    def common_step(self, batch, batch_nb, train=True):
        # Custom processing logic
        inputs, targets = batch
        est_targets = self(inputs)
        
        # Custom loss computation
        loss = self.loss_func(est_targets, targets)
        
        # Additional metrics or logging
        if train:
            self.log("train_metric", some_metric(est_targets, targets))
        else:
            self.log("val_metric", some_metric(est_targets, targets))
            
        return loss
```

For handling Lightning hooks, you can pass them to the model:

```python
class MySystem(System):
    def on_train_batch_start(self, batch, batch_idx, dataloader_idx):
        return self.model.on_train_batch_start(batch, batch_idx, dataloader_idx)
```

Sources: [asteroid/engine/system.py:9-42](), [asteroid/engine/system.py:75-103]()

## Performance Considerations

The training framework leverages PyTorch Lightning's features for efficient training:

- Distributed data-parallel training (DDP)
- Mixed-precision training
- Gradient accumulation
- Gradient clipping

These features can be configured through the PyTorch Lightning `Trainer`:

```python
trainer = pl.Trainer(
    max_epochs=conf["training"]["epochs"],
    accelerator="gpu" if torch.cuda.is_available() else "cpu",
    strategy="ddp",  # Distributed training
    devices="auto",  # Use all available GPUs
    gradient_clip_val=5.0,  # Clip gradients
    precision=16,  # Mixed precision (16-bit)
    accumulate_grad_batches=2,  # Gradient accumulation
)
```

Sources: [egs/wham/ConvTasNet/train.py:97-106](), [egs/wham/DPRNN/train.py:96-105]()

## Checkpoint Management

The training framework integrates with PyTorch Lightning's checkpoint system to save and load models:

```mermaid
flowchart LR
    A["ModelCheckpoint Callback"] --> B["monitor: 'val_loss'"]
    A --> C["save_top_k: 5"]
    A --> D["mode: 'min'"]
    
    E["System.on_save_checkpoint()"] --> F["Save training config"]
    
    G["Load state_dict"] --> H["system.load_state_dict()"]
    H --> I["Model serialization"]
    I --> J["Save best_model.pth"]
```

Sources: [egs/wham/ConvTasNet/train.py:87-119](), [asteroid/engine/system.py:180-183]()

## Common Training Patterns

### Training with Half LR

A common pattern in Asteroid recipes is to use `ReduceLROnPlateau` with a factor of 0.5:

```python
scheduler = None
if conf["training"]["half_lr"]:
    scheduler = ReduceLROnPlateau(optimizer=optimizer, factor=0.5, patience=5)
```

Sources: [egs/wham/ConvTasNet/train.py:65-67](), [egs/wham/DPRNN/train.py:64-66]()

### Early Stopping

Early stopping is commonly used to prevent overfitting:

```python
if conf["training"]["early_stop"]:
    callbacks.append(EarlyStopping(monitor="val_loss", mode="min", patience=30, verbose=True))
```

Sources: [egs/wham/ConvTasNet/train.py:94-95](), [egs/wham/DPRNN/train.py:93-94]()

## Testing the Training Framework

Asteroid includes unit tests for the training framework to ensure its reliability:

```python
def test_system():
    model = nn.Sequential(nn.Linear(10, 10), nn.ReLU())
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer)
    dataset = DummyDataset()
    loader = data.DataLoader(dataset, batch_size=2, num_workers=4)
    system = System(
        model,
        optimizer,
        loss_func=nn.MSELoss(),
        train_loader=loader,
        val_loader=loader,
        scheduler=scheduler,
    )
    trainer = Trainer(
        max_epochs=1, fast_dev_run=True, accelerator="cpu", strategy="ddp", devices="auto"
    )
    trainer.fit(system)
```

Sources: [tests/engine/system_test.py:9-26](), [tests/engine/scheduler_test.py:32-50]()

## Summary

Asteroid's Training Framework provides a clean, standardized way to train audio source separation models. By leveraging PyTorch Lightning, it offers advanced features like distributed training and mixed precision while keeping the training code concise and readable.

The `System` class serves as the central component, integrating the model, loss function, optimizer, and data loaders. Custom training logic can be implemented by subclassing `System` and overriding specific methods.

The framework also includes specialized schedulers for audio source separation tasks, such as `NoamScheduler` and `DPTNetScheduler`.

---

# Page: System Class

# System Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/engine/schedulers.py](asteroid/engine/schedulers.py)
- [asteroid/engine/system.py](asteroid/engine/system.py)
- [asteroid/utils/test_utils.py](asteroid/utils/test_utils.py)
- [tests/engine/scheduler_test.py](tests/engine/scheduler_test.py)
- [tests/engine/system_test.py](tests/engine/system_test.py)

</details>



The System class is the core component of Asteroid's training framework, providing the foundation for training audio source separation models. It integrates a PyTorch model, optimizer, loss function, dataloaders, and learning rate scheduler into a cohesive training system. For information about optimizers and schedulers specifically, see [Optimizers and Schedulers](#5.2).

## Overview

The System class extends PyTorch Lightning's LightningModule class, enabling seamless integration with PyTorch Lightning's training and validation pipeline. It serves as a bridge between Asteroid's models and PyTorch Lightning's training framework.

```mermaid
classDiagram
    class LightningModule {
        +forward()
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class System {
        -model
        -optimizer
        -loss_func
        -train_loader
        -val_loader
        -scheduler
        -config
        +forward()
        +common_step()
        +training_step()
        +validation_step()
        +configure_optimizers()
        +train_dataloader()
        +val_dataloader()
        +on_save_checkpoint()
        +config_to_hparams()
    }
    
    LightningModule <|-- System
```

Sources: [asteroid/engine/system.py:8-42]()

## Core Components

The System class encapsulates the following components:

| Component | Description | Required |
|-----------|-------------|----------|
| model | The neural network model for source separation | Yes |
| optimizer | The optimizer for parameter updates | Yes |
| loss_func | Loss function with signature (est_targets, targets) | Yes |
| train_loader | DataLoader for training data | Yes |
| val_loader | DataLoader for validation data | No |
| scheduler | Learning rate scheduler | No |
| config | Configuration dictionary | No |

These components are initialized in the constructor and stored as instance attributes.

Sources: [asteroid/engine/system.py:44-65]()

## Training Workflow

The System class implements the training and validation workflow through several key methods that coordinate the interaction between the model, loss function, and PyTorch Lightning.

```mermaid
flowchart TD
    A["PyTorch Lightning Trainer"] --> B["System.training_step()"]
    B --> C["System.common_step()"]
    C --> D["model.forward()"]
    D --> E["loss_func()"]
    E --> F["Log metrics"]

    A --> G["System.validation_step()"]
    G --> C
    
    A --> H["System.configure_optimizers()"]
    H --> I["Return optimizer and scheduler"]
    
    J["system = System(model, optimizer, loss_func, ...)"] --> K["trainer.fit(system)"]
    K --> A
```

Sources: [asteroid/engine/system.py:75-138](), [asteroid/engine/system.py:139-171](), [tests/engine/system_test.py:9-46]()

## Key Methods

### common_step

The `common_step` method is central to the training workflow. It:
1. Unpacks the batch data
2. Passes inputs through the model
3. Calculates the loss

This method is used by both `training_step` and `validation_step`, ensuring consistent processing in both phases.

```python
def common_step(self, batch, batch_nb, train=True):
    inputs, targets = batch
    est_targets = self(inputs)
    loss = self.loss_func(est_targets, targets)
    return loss
```

Sources: [asteroid/engine/system.py:75-103]()

### training_step and validation_step

These methods call `common_step` and log the resulting loss for training and validation respectively.

Sources: [asteroid/engine/system.py:105-132]()

### configure_optimizers

This method sets up the optimizer(s) and scheduler(s) for PyTorch Lightning. It supports:
- Multiple schedulers
- Step-wise and epoch-wise schedulers
- ReduceLROnPlateau scheduler with monitoring

Sources: [asteroid/engine/system.py:139-171]()

## Customizing System Class

The System class is designed to be extended. The most common customization is overriding the `common_step` method to implement custom data processing or loss computation.

```mermaid
flowchart TD
    A["System Base Class"] --> B["Custom System Class"]
    B --> C["Override common_step()"]
    B --> D["Override training_step()"]
    B --> E["Override validation_step()"]
    B --> F["Add custom callbacks"]
```

For example, to create a custom system with a different training step:

```python
class MySystem(System):
    def common_step(self, batch, batch_nb, train=True):
        # Custom implementation here
        inputs, targets = batch
        est_targets = self(inputs)
        loss = self.loss_func(est_targets, targets)
        # Additional processing
        return loss
```

Sources: [asteroid/engine/system.py:8-42]()

## Integration with PyTorch Lightning

The System class integrates with PyTorch Lightning's Trainer for efficient training:

```python
# Create a system
system = System(
    model=my_model,
    optimizer=optimizer,
    loss_func=loss_function,
    train_loader=train_dataloader,
    val_loader=val_dataloader,
    scheduler=scheduler,
    config=config_dict
)

# Create a trainer
trainer = pl.Trainer(
    max_epochs=100,
    gpus=1,
    logger=logger
)

# Train the model
trainer.fit(system)
```

Sources: [tests/engine/system_test.py:9-27](), [tests/engine/system_test.py:29-46]()

## Hyperparameter Handling

The System class provides a mechanism to convert configuration dictionaries to a format compatible with PyTorch Lightning's logging:

1. The `config_to_hparams` method flattens nested dictionaries
2. Converts None values to strings
3. Converts lists and tuples to tensors

This enables proper hyperparameter logging in TensorBoard or other loggers.

Sources: [asteroid/engine/system.py:185-203]()

## Checkpoint Saving

The System class automatically saves the training configuration in each checkpoint:

```python
def on_save_checkpoint(self, checkpoint):
    checkpoint["training_config"] = self.config
    return checkpoint
```

This ensures that all relevant training parameters are preserved when checkpointing a model.

Sources: [asteroid/engine/system.py:180-183]()

## Using System with Custom Schedulers

The System class works with both standard PyTorch schedulers and custom Asteroid schedulers like NoamScheduler and DPTNetScheduler. When working with custom schedulers, they should be provided as a dictionary with scheduler configuration:

```python
scheduler = {
    "scheduler": NoamScheduler(optimizer, d_model=512, warmup_steps=4000),
    "interval": "step",  # or "epoch"
}

system = System(
    model=model,
    optimizer=optimizer,
    loss_func=loss_function,
    train_loader=train_loader,
    val_loader=val_loader,
    scheduler=scheduler
)
```

Sources: [asteroid/engine/system.py:139-171](), [tests/engine/scheduler_test.py:32-50]()

---

# Page: Optimizers and Schedulers

# Optimizers and Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/engine/optimizers.py](asteroid/engine/optimizers.py)
- [asteroid/engine/schedulers.py](asteroid/engine/schedulers.py)
- [asteroid/engine/system.py](asteroid/engine/system.py)
- [asteroid/masknn/activations.py](asteroid/masknn/activations.py)
- [asteroid/masknn/norms.py](asteroid/masknn/norms.py)
- [asteroid/utils/test_utils.py](asteroid/utils/test_utils.py)
- [tests/engine/scheduler_test.py](tests/engine/scheduler_test.py)
- [tests/engine/system_test.py](tests/engine/system_test.py)

</details>



This document describes the optimization components in Asteroid, including optimizers for parameter updates and learning rate schedulers for dynamic learning rate adjustments during training. These components are integral to the training framework and work closely with the System class for streamlined model training.

For information about the overall training framework and System class, see [System Class](#5.1).

## Optimizers

Asteroid provides a comprehensive set of optimizers for neural network training through a flexible registry system.

### Available Optimizers

Asteroid includes optimizers from both PyTorch and the torch_optimizer library:

| Source | Available Optimizers |
|--------|----------------------|
| PyTorch | Adam, RMSprop, SGD, Adadelta, Adagrad, Adamax, AdamW, ASGD |
| torch_optimizer | AccSGD, AdaBound, AdaMod, DiffGrad, Lamb, NovoGrad, PID, QHAdam, QHM, RAdam, SGDW, Yogi, Ranger, RangerQH, RangerVA |

Sources: [asteroid/engine/optimizers.py:2-19]()

### Optimizer Registry

Asteroid implements a registry pattern that enables retrieving optimizers via string identifiers, facilitating easy configuration through YAML files and command-line arguments.

**Diagram: Optimizer Registry System**
```mermaid
graph TD
    A["User Code"] --> B["make_optimizer()"]
    B --> C["get()"]
    C --> D{"Optimizer Registry"}
    D --> E["PyTorch Optimizers"]
    E --> E1["adam"]
    E --> E2["rmsprop"]
    E --> E3["sgd"]
    
    D --> F["torch_optimizer Optimizers"]
    F --> F1["radam"]
    F --> F2["lamb"]
    
    D --> G["Custom Optimizers"]
    G <-- "register_optimizer()" --> H["User-defined Optimizer"]
```

Sources: [asteroid/engine/optimizers.py:51-101]()

### Using Optimizers

The main functions for working with optimizers are:

1. `make_optimizer(params, optimizer="adam", **kwargs)` - Creates an optimizer instance with given parameters
2. `get(identifier)` - Returns an optimizer class from a string identifier
3. `register_optimizer(custom_opt)` - Registers a custom optimizer for use in the framework

Example usage:

```python
from asteroid.engine import optimizers

# Create an Adam optimizer with custom parameters
opt = optimizers.make_optimizer(model.parameters(), optimizer='adam', lr=1e-3)

# Register and use a custom optimizer
optimizers.register_optimizer(MyCustomOptimizer)
opt = optimizers.make_optimizer(model.parameters(), optimizer='MyCustomOptimizer')
```

Sources: [asteroid/engine/optimizers.py:51-101]()

## Schedulers

Learning rate schedulers adjust the learning rate during training based on predefined schedules or metrics. Asteroid provides custom schedulers designed specifically for audio source separation tasks.

**Diagram: Scheduler Class Hierarchy**
```mermaid
graph TD
    A["BaseScheduler"] --> B["NoamScheduler"]
    A --> C["DPTNetScheduler"]
    D["PyTorch Lightning Callback"] --> E["SinkPITBetaScheduler"]
    
    subgraph "BaseScheduler API"
        F["step()"] --> G["_get_lr()"]
        H["state_dict()"]
        I["load_state_dict()"]
        J["plot()"]
    end
```

Sources: [asteroid/engine/schedulers.py:8-59]()

### BaseScheduler

The `BaseScheduler` class provides the foundation for step-wise learning rate schedulers in Asteroid. It handles:

- Learning rate updates at each step
- State saving and loading
- Schedule visualization for debugging

Key methods include:

- `step()` - Updates the learning rate
- `_get_lr()` - Abstract method that computes the new learning rate
- `state_dict()` and `load_state_dict()` - For checkpoint serialization
- `plot()` - Visualizes the learning rate schedule

Sources: [asteroid/engine/schedulers.py:8-59]()

### NoamScheduler

The `NoamScheduler` implements the learning rate schedule from the "Attention is All You Need" paper, commonly used with Transformer models:

**Diagram: NoamScheduler Learning Rate Pattern**
```mermaid
graph LR
    subgraph "NoamScheduler"
        A["Initial Steps"] --> B["Warmup Phase"]
        B --> C["Decay Phase"]
        
        B -- "Linear Increase" --> D["Peak LR"]
        D -- "Inverse Square Root Decay" --> E["Final LR"]
    end
```

The schedule increases learning rate linearly for `warmup_steps`, then decreases it proportionally to the inverse square root of the step number:

```
lr = scale * d_model^(-0.5) * min(step_num^(-0.5), step_num * warmup_steps^(-1.5))
```

Sources: [asteroid/engine/schedulers.py:61-95]()

### DPTNetScheduler

The `DPTNetScheduler` is designed specifically for the Dual-Path Transformer Network architecture:

- During warmup: Uses Noam schedule (linear increase)
- After warmup: Applies exponential decay of 0.98 every two epochs

This specialized scheduler helps DPTNet converge effectively on speech separation tasks.

Sources: [asteroid/engine/schedulers.py:98-152]()

### SinkPITBetaScheduler

Unlike the other schedulers that adjust learning rates, the `SinkPITBetaScheduler` is a PyTorch Lightning callback that adjusts the temperature parameter (beta) in the SinkPIT loss function:

- Implemented as a Lightning callback that runs at the start of each epoch
- By default, increases beta exponentially: β = min(1.02^epoch, 10)
- Supports custom cooling schedules via a callable

Sources: [asteroid/engine/schedulers.py:155-189]()

## Integration with System Class

Schedulers and optimizers are integrated into Asteroid's training pipeline through the System class, which handles the proper configuration for PyTorch Lightning.

**Diagram: System Class Optimizer Integration**
```mermaid
graph TD
    A["System Class"] --> B["configure_optimizers()"]
    B --> C["Return Configuration"]
    
    subgraph "Scheduler Options"
        D["interval: 'step' or 'epoch'"]
        E["monitor: metric to track"]
        F["frequency: update frequency"]
    end
    
    C --> G["PyTorch Lightning Trainer"]
    G --> H["Training Loop"]
    H --> I["Optimizer Step"]
    H --> J["Scheduler Step"]
```

Sources: [asteroid/engine/system.py:139-164]()

### Scheduler Configuration in System

The `configure_optimizers` method in System handles different scheduler configurations:

- Single or multiple schedulers
- Step-wise schedulers via `"interval": "step"`
- Epoch-wise schedulers via `"interval": "epoch"`
- Metric-based schedulers like ReduceLROnPlateau with `"monitor": "val_loss"`

Example configuration:

```python
# Step-wise NoamScheduler
scheduler = {
    "scheduler": NoamScheduler(optimizer, d_model=512, warmup_steps=4000),
    "interval": "step"
}

# Create a system with the scheduler
system = System(
    model, optimizer, loss_func, train_loader, val_loader, scheduler=scheduler
)
```

Sources: [asteroid/engine/system.py:139-164](), [tests/engine/scheduler_test.py:32-50]()

## Complete Example

Here's a complete example of setting up a training pipeline with an optimizer and scheduler:

```python
import torch
from torch import nn
from asteroid.engine import optimizers, schedulers
from asteroid.engine.system import System
from pytorch_lightning import Trainer

# Create model and dataset loaders
model = MyModel()
train_loader = create_train_loader()
val_loader = create_val_loader()

# Create optimizer
optimizer = optimizers.make_optimizer(model.parameters(), optimizer='adam', lr=1e-3)

# Create DPTNet scheduler (specialized for speech separation)
scheduler = {
    "scheduler": schedulers.DPTNetScheduler(
        optimizer, 
        steps_per_epoch=len(train_loader),
        d_model=512, 
        warmup_steps=4000
    ),
    "interval": "step"
}

# Create system
system = System(
    model,
    optimizer,
    loss_func=nn.MSELoss(),
    train_loader=train_loader,
    val_loader=val_loader,
    scheduler=scheduler
)

# Train with PyTorch Lightning
trainer = Trainer(max_epochs=100)
trainer.fit(system)
```

Sources: [asteroid/engine/system.py:8-65](), [tests/engine/scheduler_test.py:52-70]()

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/binarize.py](asteroid/binarize.py)
- [asteroid/data/__init__.py](asteroid/data/__init__.py)
- [asteroid/data/vad_dataset.py](asteroid/data/vad_dataset.py)
- [asteroid/losses/soft_f1.py](asteroid/losses/soft_f1.py)
- [asteroid/metrics.py](asteroid/metrics.py)
- [egs/LibriVAD/README.md](egs/LibriVAD/README.md)
- [egs/LibriVAD/eval.py](egs/LibriVAD/eval.py)
- [egs/LibriVAD/local/conf.yml](egs/LibriVAD/local/conf.yml)
- [egs/LibriVAD/local/generate_librivad.sh](egs/LibriVAD/local/generate_librivad.sh)
- [egs/LibriVAD/local/prepare_data.sh](egs/LibriVAD/local/prepare_data.sh)
- [egs/kinect-wsj/DeepClustering/eval.py](egs/kinect-wsj/DeepClustering/eval.py)
- [egs/wham/ConvTasNet/eval.py](egs/wham/ConvTasNet/eval.py)
- [egs/wham/DPRNN/eval.py](egs/wham/DPRNN/eval.py)
- [egs/wham/DynamicMixing/eval.py](egs/wham/DynamicMixing/eval.py)
- [egs/wham/TwoStep/eval.py](egs/wham/TwoStep/eval.py)
- [egs/whamr/TasNet/eval.py](egs/whamr/TasNet/eval.py)
- [egs/wsj0-mix/DeepClustering/eval.py](egs/wsj0-mix/DeepClustering/eval.py)
- [tests/metrics_test.py](tests/metrics_test.py)

</details>



This page documents the evaluation framework and performance metrics used in Asteroid for assessing audio source separation and enhancement models. The evaluation system provides standardized methods to calculate various audio quality metrics and offers utilities for tracking, reporting, and visualizing model performance.

For information about loss functions used during training, see [Loss Functions](#6.1).

## Overview of Evaluation in Asteroid

Asteroid offers a comprehensive evaluation framework that enables researchers to:

1. Compute standard audio source separation metrics
2. Compare model performance with baseline methods
3. Track metrics across experiments
4. Generate evaluation reports and visualizations
5. Publish models with performance metadata

```mermaid
flowchart TD
    A["Audio Separation Model"] --> B["Model Output (Estimated Sources)"]
    C["Ground Truth Sources"] --> D["Metrics Calculation"]
    B --> D
    E["Mixture"] --> D
    
    D --> F["Single-example Metrics"]
    F --> G["Metrics Tracker"]
    G --> H["Summary Metrics"]
    H --> I["Reporting & Visualization"]
    H --> J["Model Publishing"]
    
    subgraph "Asteroid Metrics Framework"
        D
        G
    end
    
    subgraph "Input/Output"
        A
        B
        C
        E
    end
    
    subgraph "Reporting & Model Sharing"
        I
        J
    end
```

Sources: [asteroid/metrics.py:17-117](), [egs/wham/ConvTasNet/eval.py:42-126]()

## Supported Metrics

Asteroid supports various metrics for evaluating audio source separation and enhancement performance. These metrics can be broadly categorized as:

### Source Separation Metrics

These metrics quantify how well the model separates sources from mixtures:

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | -∞ to ∞ | Yes |
| SDR | Signal-to-Distortion Ratio | -∞ to ∞ | Yes |
| SIR | Signal-to-Interference Ratio | -∞ to ∞ | Yes |
| SAR | Signal-to-Artifacts Ratio | -∞ to ∞ | Yes |

### Speech Quality Metrics

These metrics are specifically designed to evaluate speech quality:

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| STOI | Short-Time Objective Intelligibility | 0 to 1 | Yes |
| PESQ | Perceptual Evaluation of Speech Quality | -0.5 to 4.5 | Yes |

### Classification Metrics

For tasks like Voice Activity Detection (VAD):

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| F1 Score | Harmonic mean of precision and recall | 0 to 1 | Yes |
| Accuracy | Ratio of correct predictions | 0 to 1 | Yes |
| Precision | Ratio of true positives to predicted positives | 0 to 1 | Yes |
| Recall | Ratio of true positives to actual positives | 0 to 1 | Yes |

### Speech Recognition Metrics

For evaluating the impact on speech recognition:

| Metric | Description | Range | Lower is Better |
|--------|-------------|-------|------------------|
| WER | Word Error Rate | 0 to ∞ | No |

Sources: [asteroid/metrics.py:14](), [egs/LibriVAD/eval.py:39](), [egs/wham/ConvTasNet/eval.py:39]()

## Core Metrics API

### `get_metrics` Function

The central function for computing metrics in Asteroid is `get_metrics()`:

```python
def get_metrics(
    mix,
    clean,
    estimate,
    sample_rate=16000,
    metrics_list="all",
    average=True,
    compute_permutation=False,
    ignore_metrics_errors=False,
    filename=None
):
```

This function takes mixture signals, clean reference signals, and estimated signals, then computes a range of metrics for both the input (mixture against clean) and output (estimate against clean).

Key parameters:
- `mix`: Mixture array
- `clean`: Reference array with clean sources
- `estimate`: Model's estimated source array
- `sample_rate`: Sampling rate of the audio clips
- `metrics_list`: Metrics to compute (default is all supported metrics)
- `average`: Whether to return averages (True) or per-sample metrics (False)
- `compute_permutation`: Whether to compute optimal permutation for multi-source evaluation
- `ignore_metrics_errors`: Whether to continue if some metrics fail to compute

The function returns a dictionary containing all requested metrics, with `input_` prefix for input metrics and no prefix for output metrics.

Sources: [asteroid/metrics.py:17-117]()

### Metric Tracking Classes

Asteroid provides specialized classes for tracking metrics during evaluation:

#### `MetricTracker`

```python
class MetricTracker:
    def __init__(
        self,
        sample_rate,
        metrics_list=tuple(ALL_METRICS),
        average=True,
        compute_permutation=False,
        ignore_metrics_errors=False,
    ):
```

This class tracks audio source separation metrics across multiple examples and provides methods to generate summary reports.

Key methods:
- `__call__`: Compute and store metrics for a single example
- `as_df`: Return metrics as a pandas DataFrame
- `final_report`: Generate summary metrics and optionally save to JSON

Sources: [asteroid/metrics.py:120-202]()

#### `F1Tracker`

```python
class F1Tracker(nn.Module):
    def __init__(self, epsilon=1e-7):
        # ...
    
    def forward(self, y_pred, y_true):
        # Computes accuracy, precision, recall, and F1 score
```

Specialized for binary classification tasks like Voice Activity Detection (VAD).

Sources: [asteroid/metrics.py:401-424]()

#### `WERTracker`

```python
class WERTracker:
    def __init__(self, model_name, trans_df, use_gpu=True):
        # ...
```

For tracking Word Error Rate in speech separation tasks, providing insight into how separation performance affects speech recognition.

Sources: [asteroid/metrics.py:216-398]()

## Evaluation Workflow

```mermaid
flowchart TD
    A["Load Model"] --> B["Load Test Dataset"]
    B --> C["Process Test Examples"]
    
    C --> D["For each example:"]
    D --> E["Forward pass through model"]
    E --> F["Compute metrics using get_metrics()"]
    F --> G["Store metrics"]
    F --> H["Save audio examples (optional)"]
    
    G --> I["Generate summary metrics"]
    I --> J["Save metrics to CSV/JSON"]
    I --> K["Visualization (optional)"]
    I --> L["Model publishing with metrics"]
    
    subgraph "Core Evaluation Process"
        C
        D
        E
        F
        G
    end
```

A typical evaluation script in Asteroid follows this pattern:

1. **Setup**: Load model and test dataset
2. **Process examples**: For each test example:
   - Forward pass through the model
   - Compute metrics using `get_metrics`
   - Save audio examples (optional)
3. **Generate reports**: Compute summary metrics and save to files
4. **Publish model**: Save model with performance metadata (optional)

Sources: [egs/wham/ConvTasNet/eval.py:42-126](), [egs/wham/DPRNN/eval.py:41-123](), [egs/whamr/TasNet/eval.py:44-117]()

### Computing Metrics for a Batch

The following pattern is commonly used in evaluation scripts to compute metrics for a single example:

```python
# Forward the network on the mixture
mix, sources = tensors_to_device(test_set[idx], device=model_device)
est_sources = model(mix[None, None])
loss, reordered_sources = loss_func(est_sources, sources[None], return_est=True)

# Convert to numpy for metrics calculation
mix_np = mix[None].cpu().data.numpy()
sources_np = sources.cpu().data.numpy()
est_sources_np = reordered_sources.squeeze(0).cpu().data.numpy()

# Compute metrics
utt_metrics = get_metrics(
    mix_np,
    sources_np,
    est_sources_np,
    sample_rate=conf["sample_rate"],
    metrics_list=compute_metrics,
)
```

This computes metrics comparing the estimated sources against the ground truth, with the mixture as a baseline.

Sources: [egs/wham/ConvTasNet/eval.py:66-81](), [egs/wham/DPRNN/eval.py:65-80]()

### Generating Summary Metrics

After computing metrics for all examples, summary statistics are generated:

```python
# Print and save summary metrics
final_results = {}
for metric_name in compute_metrics:
    input_metric_name = "input_" + metric_name
    ldf = all_metrics_df[metric_name] - all_metrics_df[input_metric_name]
    final_results[metric_name] = all_metrics_df[metric_name].mean()
    final_results[metric_name + "_imp"] = ldf.mean()
```

This computes both the absolute metric values and the improvements over the baseline (mixture).

Sources: [egs/wham/ConvTasNet/eval.py:108-113](), [egs/wham/DPRNN/eval.py:107-112]()

## Example Output Format

Evaluation results are typically saved in multiple formats:

### Per-Example Metrics

Individual example metrics are saved as JSON files:

```json
{
  "si_sdr": 12.45,
  "input_si_sdr": -5.27,
  "sdr": 12.83,
  "input_sdr": 0.14,
  "sir": 23.67,
  "input_sir": 0.14,
  "sar": 13.23,
  "input_sar": 65.57,
  "stoi": 0.96,
  "input_stoi": 0.71,
  "mix_path": "path/to/mixture.wav"
}
```

Sources: [egs/wham/ConvTasNet/eval.py:100-101]()

### Summary Metrics

Summary metrics are saved in a JSON file:

```json
{
  "si_sdr": 10.21,
  "si_sdr_imp": 15.48,
  "sdr": 10.44,
  "sdr_imp": 10.30,
  "sir": 20.11,
  "sir_imp": 19.97,
  "sar": 11.30,
  "sar_imp": -54.27,
  "stoi": 0.92,
  "stoi_imp": 0.21
}
```

The `_imp` suffix indicates the improvement over the input mixture.

Sources: [egs/wham/ConvTasNet/eval.py:116-117]()

### Full Metrics Table

All metrics for all examples are saved in a CSV file, allowing for detailed analysis:

```
,si_sdr,input_si_sdr,sdr,input_sdr,sir,input_sir,sar,input_sar,stoi,input_stoi,mix_path
0,12.45,-5.27,12.83,0.14,23.67,0.14,13.23,65.57,0.96,0.71,path/to/mix1.wav
1,8.97,-6.34,9.25,-0.24,19.54,-0.24,9.87,55.21,0.89,0.68,path/to/mix2.wav
...
```

Sources: [egs/wham/ConvTasNet/eval.py:104-105]()

## Integration with Model Publishing

Evaluation metrics are integrated with Asteroid's model publishing functionality, allowing models to be shared with their performance data:

```python
publishable = save_publishable(
    os.path.join(conf["exp_dir"], "publish_dir"),
    model_dict,
    metrics=final_results,
    train_conf=train_conf,
)
```

This enables seamless sharing of models along with their evaluation results on platforms like Hugging Face Hub.

Sources: [egs/wham/ConvTasNet/eval.py:121-126](), [egs/wham/DPRNN/eval.py:118-123]()

## Specialized Evaluation for Voice Activity Detection

For Voice Activity Detection (VAD) tasks, Asteroid provides specialized evaluation tools:

```mermaid
flowchart TD
    A["VAD Model"] --> B["Estimated Activity (0-1)"]
    B --> C["Binarize"]
    C --> D["Binary Sequence (0 or 1)"]
    E["Ground Truth"] --> F["F1Tracker"]
    D --> F
    F --> G["Metrics Calculation"]
    G --> H["accuracy / precision / recall / f1_score"]
    
    subgraph "VAD Evaluation Pipeline"
        B
        C
        D
        F
        G
    end
```

The `Binarize` class converts continuous predictions (0-1) to binary values (0 or 1) with stability constraints, and `F1Tracker` computes classification metrics.

Sources: [asteroid/binarize.py:5-175](), [egs/LibriVAD/eval.py:40-92](), [asteroid/metrics.py:401-424]()

## Usage Example

Here's a simple example of how to use the metrics functionality in Asteroid:

```python
import numpy as np
from asteroid.metrics import get_metrics

# Create example arrays
mix = np.random.randn(1, 16000)  # Single-channel mixture, 1 second at 16kHz
clean = np.random.randn(2, 16000)  # Two sources, 1 second each
est = np.random.randn(2, 16000)  # Estimated sources

# Compute metrics
metrics_dict = get_metrics(
    mix, 
    clean, 
    est, 
    sample_rate=16000, 
    metrics_list=["si_sdr", "sdr", "stoi"]
)

print(metrics_dict)
```

For more advanced use cases, `MetricTracker` can be used to track metrics across multiple examples:

```python
from asteroid.metrics import MetricTracker

# Initialize a tracker
tracker = MetricTracker(
    sample_rate=16000,
    metrics_list=["si_sdr", "sdr", "stoi"]
)

# Process multiple examples
for mix, clean, est in examples:
    tracker(mix=mix, clean=clean, estimate=est, filename="example.wav")

# Get final report
report = tracker.final_report(dump_path="final_metrics.json")
print(report)
```

Sources: [asteroid/metrics.py:55-76](), [asteroid/metrics.py:120-202]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/losses/__init__.py](asteroid/losses/__init__.py)
- [asteroid/losses/mse.py](asteroid/losses/mse.py)
- [asteroid/losses/multi_scale_spectral.py](asteroid/losses/multi_scale_spectral.py)
- [asteroid/losses/pit_wrapper.py](asteroid/losses/pit_wrapper.py)
- [asteroid/losses/sdr.py](asteroid/losses/sdr.py)
- [asteroid/losses/sinkpit_wrapper.py](asteroid/losses/sinkpit_wrapper.py)
- [asteroid/models/demask.py](asteroid/models/demask.py)
- [asteroid/utils/parser_utils.py](asteroid/utils/parser_utils.py)
- [tests/losses/loss_functions_test.py](tests/losses/loss_functions_test.py)
- [tests/losses/pit_wrapper_test.py](tests/losses/pit_wrapper_test.py)
- [tests/losses/sinkpit_wrapper_test.py](tests/losses/sinkpit_wrapper_test.py)

</details>



This page documents the loss functions available in Asteroid and their implementations for audio source separation tasks. Loss functions are critical components that quantify the difference between the estimated separated sources and the target sources during model training. This page also covers the permutation invariant training (PIT) approach, which is key to addressing the source assignment ambiguity in separation tasks. For information about the evaluation metrics used after training, see [Metrics Calculation](#6.2).

## The Permutation Problem in Source Separation

In audio source separation, the order of the separated sources doesn't matter as long as they individually match the target sources. This creates a fundamental challenge: how to assign estimated sources to their corresponding reference sources during training.

```mermaid
graph TD
    A["Input Mixture"] --> B["Source Separation Model"]
    B --> C1["Estimated Source 1"]
    B --> C2["Estimated Source 2"]
    D1["Target Source 1"] --> E["Loss Function"]
    D2["Target Source 2"] --> E
    C1 --> E
    C2 --> E
    E --> F["Training Signal"]
    
    subgraph "Permutation Problem"
        P1["Which estimated source\nmatches which target?"]
    end
    
    style P1 stroke-width:2px,stroke-dasharray:5 5
```

Sources: [asteroid/losses/pit_wrapper.py:7-63]()

Asteroid tackles this challenge through Permutation Invariant Training (PIT), which evaluates all possible assignments between estimated and target sources, selecting the one with the minimum loss.

## Loss Wrappers

Asteroid provides several loss wrapper implementations that handle the permutation problem in different ways.

### PITLossWrapper

The `PITLossWrapper` is the primary loss wrapper that implements Permutation Invariant Training. It works by computing the loss for all possible permutations of source-estimate pairs and selecting the permutation with the minimum loss.

```mermaid
graph TD
    A["est_targets: (batch, n_src, time)"] --> B["PITLossWrapper"]
    C["targets: (batch, n_src, time)"] --> B
    D["loss_func: pairwise_neg_sisdr, etc."] --> B
    E["pit_from: 'pw_mtx', 'pw_pt', or 'perm_avg'"] --> B
    
    B --> F["Calculate all permutation losses"]
    F --> G["Find best permutation"]
    G --> H["Compute final loss"]
    G --> I["Reorder estimates (optional)"]
    
    H --> J["Loss value"]
    I --> K["Reordered estimates for metrics"]
```

Sources: [asteroid/losses/pit_wrapper.py:7-133]()

The `PITLossWrapper` supports three different modes specified by the `pit_from` parameter:

| Mode | Description | Use Case |
|------|-------------|----------|
| `pw_mtx` | Pairwise matrix - Loss function computes a matrix of losses between each source-estimate pair | Most efficient for complex loss functions |
| `pw_pt` | Pairwise point - Loss function computes loss between single source-estimate pairs | For losses that don't naturally output a pairwise matrix |
| `perm_avg` | Permutation average - Loss function computes the average loss for a given permutation | Least efficient but most flexible |

Sources: [asteroid/losses/pit_wrapper.py:10-36]()

### SinkPITLossWrapper

For scenarios with many sources, the `SinkPITLossWrapper` provides an efficient approximation to the PIT loss using the Sinkhorn algorithm.

```mermaid
flowchart TD
    A["est_targets + targets"] --> B["SinkPITLossWrapper"]
    B --> C["Compute pairwise losses"]
    C --> D["Training mode?"]
    D -->|"Yes"| E["Sinkhorn algorithm"]
    D -->|"No"| F["Hungarian algorithm (exact)"]
    E --> G["Soft permutation matrix"]
    F --> H["Best permutation indices"]
    G --> I["Compute final loss"]
    H --> J["Compute final loss"]
    J --> K["Reorder estimates (if return_est=True)"]
```

Sources: [asteroid/losses/sinkpit_wrapper.py:7-148]()

## SDR-based Losses

Signal-to-Distortion Ratio (SDR) based losses are commonly used in source separation because they correlate well with human perception of separation quality.

### Types of SDR Losses

Asteroid implements three variants of SDR-based losses:

1. **SI-SDR (Scale-Invariant SDR)**: Invariant to scaling of the signal, focusing on separation quality regardless of volume
2. **SD-SDR (Scale-Dependent SDR)**: Considers scaling as part of the distortion
3. **SNR (Signal-to-Noise Ratio)**: Classical SNR calculation

For each variant, Asteroid provides three implementations:

| Implementation | Class | Use Case |
|----------------|-------|----------|
| Pairwise | `PairwiseNegSDR` | For use with `PITLossWrapper` in `pw_mtx` mode |
| Single-source | `SingleSrcNegSDR` | For single-source separation or with `PITLossWrapper` in `pw_pt` mode |
| Multi-source | `MultiSrcNegSDR` | For multi-source separation with known assignment or with `PITLossWrapper` in `perm_avg` mode |

Sources: [asteroid/losses/sdr.py:5-253]()

### SDR Loss Computation

The SDR losses follow this general calculation pattern:

```mermaid
flowchart TD
    A["Targets and Estimates"] --> B["Optional Zero-Mean Normalization"]
    B --> C["Compute Projection"]
    C --> D["Compute Distortion/Noise"]
    D --> E["Calculate SDR = Projection Energy / Noise Energy"]
    E --> F["Apply -10*log10 Transform"]
    F --> G["Return Negative SDR (for minimization)"]
    
    subgraph "SDR Variants"
        V1["SI-SDR: e_noise = target - projection"]
        V2["SD-SDR: e_noise = target - estimate"]
        V3["SNR: projection = target (no projection)"]
    end
```

Sources: [asteroid/losses/sdr.py:45-81](), [asteroid/losses/sdr.py:132-163]()

## MSE-based Losses

Asteroid also provides Mean Squared Error (MSE) based losses, which are simpler but still effective for many source separation tasks.

Like SDR-based losses, MSE losses come in three implementations:
- `PairwiseMSE`: For use with `PITLossWrapper` in `pw_mtx` mode
- `SingleSrcMSE`: For single-source separation or with `PITLossWrapper` in `pw_pt` mode
- `MultiSrcMSE`: Alias of `SingleSrcMSE`, used with `PITLossWrapper` in `perm_avg` mode

Sources: [asteroid/losses/mse.py:4-71]()

## Specialized Losses

### Multi-Scale Spectral Loss

The `SingleSrcMultiScaleSpectral` loss computes the spectral loss over multiple STFT resolutions, which helps capture both fine and coarse time-frequency structures in the audio.

```mermaid
flowchart TD
    A["est_target + target"] --> B["Apply multiple STFTs"]
    B --> C["Compute magnitude spectrograms"]
    C --> D["Linear loss: ||S_est - S_target||_1"]
    C --> E["Log loss: ||log(S_est) - log(S_target)||_1"]
    D --> F["Combined loss = linear_loss + α * log_loss"]
    E --> F
    F --> G["Sum across all STFT scales"]
```

Sources: [asteroid/losses/multi_scale_spectral.py:8-88]()

### Other Specialized Losses

Asteroid includes additional specialized losses for particular use cases:

- `SingleSrcPMSQE`: Perceptually-motivated loss based on the PMSQE metric
- `SingleSrcNegSTOI`: STOI-based perceptual loss for speech intelligibility
- `deep_clustering_loss`: Loss for deep clustering approaches to source separation

Sources: [asteroid/losses/__init__.py:1-44]()

## Using Loss Functions in Training

Loss functions are typically used in combination with PyTorch Lightning through Asteroid's `System` class. Here's how you would typically use losses in a training setup:

```python
# Instantiate a loss function with PITLossWrapper
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from="pw_mtx")

# Use it in your training system
system = System(
    model,
    optimizer,
    loss_func=loss_func,
    train_loader=train_loader,
    val_loader=val_loader
)

# Train with PyTorch Lightning
trainer = pl.Trainer(max_epochs=100)
trainer.fit(system)
```

For more complex scenarios like setting up schedules for SinkPIT's temperature parameter, specialized callbacks can be used:

```mermaid
flowchart LR
    A["Training Loop"] --> B["System Class"]
    B --> C["Model Forward Pass"]
    C --> D["Loss Computation"]
    D --> E["Backward Pass"]
    
    D1["PITLossWrapper/SinkPITLossWrapper"] --> D
    F["SinkPITBetaScheduler Callback"] -.-> D1
```

Sources: [asteroid/losses/sinkpit_wrapper.py:8-54]()

## Loss Function Selection Guidelines

When selecting a loss function for source separation, consider:

1. **Nature of your audio signals**: SDR-based losses generally work well for speech and most audio sources
2. **Scale sensitivity**: Use SI-SDR if scale invariance is desired, otherwise SD-SDR or SNR
3. **Computational efficiency**: For many sources (>3), SinkPIT may be more efficient than standard PIT
4. **Perceptual quality**: For perceptually-focused tasks, consider specialized losses like PMSQE or STOI

Sources: [asteroid/losses/sdr.py:5-39](), [asteroid/losses/pit_wrapper.py:39-42]()

For detailed implementation and testing examples, refer to the loss function tests in the codebase.

---

# Page: PIT Loss Wrapper

# PIT Loss Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/losses/__init__.py](asteroid/losses/__init__.py)
- [asteroid/losses/mse.py](asteroid/losses/mse.py)
- [asteroid/losses/pit_wrapper.py](asteroid/losses/pit_wrapper.py)
- [asteroid/losses/sdr.py](asteroid/losses/sdr.py)
- [asteroid/losses/sinkpit_wrapper.py](asteroid/losses/sinkpit_wrapper.py)
- [asteroid/utils/parser_utils.py](asteroid/utils/parser_utils.py)
- [tests/losses/pit_wrapper_test.py](tests/losses/pit_wrapper_test.py)
- [tests/losses/sinkpit_wrapper_test.py](tests/losses/sinkpit_wrapper_test.py)

</details>



## Purpose and Overview

The `PITLossWrapper` is a crucial component in Asteroid that implements Permutation Invariant Training (PIT) for audio source separation. It solves the "permutation problem" where the order of separated sources doesn't naturally correspond to the order of reference sources, making straightforward loss calculation ineffective.

For alternative approaches, see other loss wrappers like `MixITLossWrapper` and `SinkPITLossWrapper` in [Loss Functions](#6.1).

## The Permutation Problem

In source separation, a fundamental challenge arises from the ambiguity in the ordering of separated sources:

### Diagram: The Permutation Problem in Source Separation

```mermaid
graph TD
    M["Mixed Audio"] --> Model["Separation Model"]
    Model --> E1["Estimated Source 1"]
    Model --> E2["Estimated Source 2"]
    
    T1["Target Source 1"] -.- L1["?"]
    E1 -.- L1
    T2["Target Source 2"] -.- L2["?"]
    E2 -.- L2
    
    subgraph "Permutation Ambiguity"
        P1["Permutation 1:"]
        P1A["Target 1 → Est 1"]
        P1B["Target 2 → Est 2"]
        
        P2["Permutation 2:"]
        P2A["Target 1 → Est 2"]
        P2B["Target 2 → Est 1"]
    end
```

If we calculate losses using a fixed assignment between estimated and target sources, the model could receive incorrect gradients even when its separation is correct but in a different order. PIT solves this by finding the optimal assignment that minimizes the loss.

Sources: [asteroid/losses/pit_wrapper.py:7-63]()

## How PITLossWrapper Works

The `PITLossWrapper` computes losses for all possible permutations of source assignments and selects the one with the minimum loss:

### Diagram: PITLossWrapper Operation Flow

```mermaid
flowchart TD
    E["est_targets\n(batch, n_src, ...)"] --> PIT["PITLossWrapper"]
    T["targets\n(batch, n_src, ...)"] --> PIT
    
    PIT --> Mode{"pit_from mode?"}
    
    Mode -->|"pw_mtx"| M1["Calculate pairwise loss matrix\ndirectly from loss_func"]
    Mode -->|"pw_pt"| M2["Build pairwise loss matrix\nfrom single-pair loss_func"]
    Mode -->|"perm_avg"| M3["Evaluate all permutations\ndirectly with loss_func"]
    
    M1 --> Algo{"n_src ≤ 3 or\nperm_reduce?"}
    M2 --> Algo
    
    Algo -->|"Yes"| A1["Factorial Method\n(try all permutations)"]
    Algo -->|"No"| A2["Hungarian Algorithm\n(efficient assignment)"]
    
    A1 --> Result["min_loss, batch_indices"]
    A2 --> Result
    M3 --> Result
    
    Result --> Return["Return Loss\n(+ reordered sources if requested)"]
```

Sources: [asteroid/losses/pit_wrapper.py:75-132]()

## Implementation Modes

The wrapper supports three different approaches to computing permutation-invariant losses:

1. **`pw_mtx` (Pairwise Matrix)**: The loss function returns a matrix of shape `(batch, n_src, n_src)` containing losses between all combinations of estimates and targets.

2. **`pw_pt` (Pairwise Point)**: The loss function computes loss for a single estimate-target pair. The wrapper builds the full matrix by calling it for all combinations.

3. **`perm_avg` (Permutation Average)**: The loss function directly computes the average loss for a complete permutation of sources.

Sources: [asteroid/losses/pit_wrapper.py:7-41](), [asteroid/losses/pit_wrapper.py:98-117]()

## Finding the Best Permutation

Two algorithms are used to find the optimal permutation, selected automatically based on the number of sources:

1. **Factorial Method** (`find_best_perm_factorial`): Evaluates all possible permutations. Used for small source counts (≤3) or with custom reduction.

2. **Hungarian Algorithm** (`find_best_perm_hungarian`): An efficient combinatorial optimization algorithm for the assignment problem. Used for larger source counts.

Sources: [asteroid/losses/pit_wrapper.py:197-318]()

## Usage Examples

### Basic Usage

```python
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Create example data
sources = torch.randn(10, 3, 16000)  # Batch of 10, 3 sources, 16000 samples
est_sources = torch.randn(10, 3, 16000)  # Model estimates

# Create PIT wrapper with SI-SDR loss
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from='pw_mtx')

# Compute loss
loss_val = loss_func(est_sources, sources)
```

### With Source Reordering

```python
# Get both loss and reordered sources
loss_val, reordered = loss_func(est_sources, sources, return_est=True)

# Reordered sources match target order for metrics
metrics = compute_metrics(reordered, sources)
```

### Custom Permutation Reduction

```python
def custom_reduce(perm_losses, src):
    # Weight by source energy
    weighted = perm_losses * src.norm(dim=-1, keepdim=True)
    return torch.mean(weighted, dim=-1)

# Create PIT wrapper with custom reduction
loss_func = PITLossWrapper(
    pairwise_neg_sisdr, 
    pit_from='pw_mtx',
    perm_reduce=custom_reduce
)

# Pass additional arguments to the reduce function
loss_val = loss_func(est_sources, sources, reduce_kwargs={'src': sources})
```

Sources: [asteroid/losses/pit_wrapper.py:44-61]()

## Compatible Loss Functions

Asteroid provides several loss functions designed to work with the `PITLossWrapper`:

| Loss Function | Description | Compatible Mode |
|---------------|-------------|----------------|
| `pairwise_neg_sisdr` | Scale-invariant SDR | `pw_mtx` |
| `pairwise_neg_sdsdr` | Scale-dependent SDR | `pw_mtx` |
| `pairwise_neg_snr` | Signal-to-noise ratio | `pw_mtx` |
| `pairwise_mse` | Mean squared error | `pw_mtx` |
| `singlesrc_neg_sisdr` | SI-SDR for single source | `pw_pt` |
| `multisrc_neg_sisdr` | SI-SDR for multiple sources | `perm_avg` |

Sources: [asteroid/losses/sdr.py:5-253](), [asteroid/losses/mse.py:4-71]()

## PITReorder for Evaluation

For evaluation purposes, Asteroid provides a `PITReorder` class that only performs source reordering without computing loss gradients:

```python
from asteroid.losses import PITReorder, pairwise_neg_sisdr

# Create reorderer
reorderer = PITReorder(pairwise_neg_sisdr, pit_from='pw_mtx')

# Get reordered sources to match reference order
reordered = reorderer(est_sources, sources)

# Calculate metrics using reordered sources
metrics = compute_metrics(reordered, sources)
```

Sources: [asteroid/losses/pit_wrapper.py:321-333]()

## Technical Implementation Details

- The wrapper handles batch processing, allowing efficient training on multiple examples simultaneously.
- For larger source counts (>3), the Hungarian algorithm is used for efficiency unless a custom permutation reduction function is provided.
- When using custom reduction functions, additional arguments can be passed via the `reduce_kwargs` parameter.
- The implementation supports PyTorch's autograd for end-to-end training.

Sources: [asteroid/losses/pit_wrapper.py:197-227]()

## Integration with Asteroid Training Framework

The `PITLossWrapper` integrates seamlessly with Asteroid's training system:

```python
from asteroid.engine import System
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Set up training system with PIT loss
system = System(
    model=separation_model,
    optimizer=optimizer,
    loss_func=PITLossWrapper(pairwise_neg_sisdr),
    train_loader=train_loader,
    val_loader=val_loader
)

# Train with PyTorch Lightning
trainer.fit(system)
```

The `PITLossWrapper` is a fundamental component for effective training of source separation models, ensuring that the model learns to separate sources correctly regardless of their order in the output.

---

# Page: SDR-based Losses

# SDR-based Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/losses/__init__.py](asteroid/losses/__init__.py)
- [asteroid/losses/mse.py](asteroid/losses/mse.py)
- [asteroid/losses/multi_scale_spectral.py](asteroid/losses/multi_scale_spectral.py)
- [asteroid/losses/pit_wrapper.py](asteroid/losses/pit_wrapper.py)
- [asteroid/losses/sdr.py](asteroid/losses/sdr.py)
- [asteroid/losses/sinkpit_wrapper.py](asteroid/losses/sinkpit_wrapper.py)
- [asteroid/models/demask.py](asteroid/models/demask.py)
- [asteroid/utils/parser_utils.py](asteroid/utils/parser_utils.py)
- [tests/losses/loss_functions_test.py](tests/losses/loss_functions_test.py)
- [tests/losses/pit_wrapper_test.py](tests/losses/pit_wrapper_test.py)
- [tests/losses/sinkpit_wrapper_test.py](tests/losses/sinkpit_wrapper_test.py)

</details>



This page documents the Signal-to-Distortion Ratio (SDR) based loss functions implemented in Asteroid for training audio source separation models. These losses are critical for measuring the quality of separated audio signals and provide differentiable metrics for model optimization. For information about the Permutation Invariant Training (PIT) wrapper that is commonly used with these losses, see [PIT Loss Wrapper](#6.1.1).

## Overview of SDR-based Losses

Asteroid implements three variants of SDR-based losses:

1. **SI-SDR** (Scale-Invariant Signal-to-Distortion Ratio): Measures separation quality while being invariant to scaling of the output signal
2. **SD-SDR** (Scale-Dependent Signal-to-Distortion Ratio): Similar to SI-SDR but considers scaling as part of the distortion
3. **SNR** (Signal-to-Noise Ratio): Classic metric that treats all differences as noise

Each of these metrics is implemented as a negative value (for minimization during training) and is available in three interface variants: pairwise, single-source, and multi-source.

```mermaid
flowchart TD
    SDR["SDR-based Losses"] --> SISDR["SI-SDR (Scale-Invariant)"]
    SDR --> SDSDR["SD-SDR (Scale-Dependent)"]
    SDR --> SNR["SNR (Signal-to-Noise Ratio)"]
    
    subgraph "Interface Variants"
        Pairwise["Pairwise\n(batch, n_src, n_src)"]
        SingleSrc["Single-Source\n(batch)"]
        MultiSrc["Multi-Source\n(batch)"]
    end
    
    SISDR --> Pairwise
    SISDR --> SingleSrc
    SISDR --> MultiSrc
    SDSDR --> Pairwise
    SDSDR --> SingleSrc
    SDSDR --> MultiSrc
    SNR --> Pairwise
    SNR --> SingleSrc
    SNR --> MultiSrc
```

Sources: [asteroid/losses/sdr.py:5-42](), [asteroid/losses/sdr.py:244-253]()

## Mathematical Definition

Each SDR variant computes the ratio between the power of the desired signal and the power of the distortion. The differences lie in how the desired signal is defined:

- **SI-SDR**: Projects the estimate onto the target, making it invariant to scaling
- **SD-SDR**: Compares the estimate directly to the target (scale matters)
- **SNR**: Similar to SD-SDR but with a different formulation of the error term

The losses are typically computed as:

```
SDR = 10 * log10(||desired_signal||²/||error_term||²)
```

Where `desired_signal` and `error_term` differ based on the SDR variant.

Sources: [asteroid/losses/sdr.py:52-81](), [asteroid/losses/sdr.py:138-162](), [asteroid/losses/sdr.py:215-241]()

## Implementation Classes

Asteroid implements three main classes for SDR-based losses:

```mermaid
classDiagram
    class PairwiseNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +EPS: float
        +forward(est_targets, targets): Tensor
    }
    
    class SingleSrcNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +reduction: str
        +EPS: float
        +forward(est_target, target): Tensor
    }
    
    class MultiSrcNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +EPS: float
        +forward(est_targets, targets): Tensor
    }
    
    PairwiseNegSDR --|> _Loss
    SingleSrcNegSDR --|> _Loss
    MultiSrcNegSDR --|> _Loss
```

Sources: [asteroid/losses/sdr.py:5-253]()

### PairwiseNegSDR

This class computes pairwise negative SDR metrics between all combinations of estimated and target sources. It's primarily used with the PITLossWrapper to find the optimal assignment of sources.

**Key features:**
- Input shape: `(batch, nsrc, time)`
- Output shape: `(batch, nsrc, nsrc)`
- Each element `(b, i, j)` is the loss between target source `i` and estimated source `j`

**Parameters:**
- `sdr_type`: One of "snr", "sisdr", or "sdsdr"
- `zero_mean`: Whether to zero-mean the signals before computation (default: `True`)
- `take_log`: Whether to return log10 of the ratio (default: `True`)

Sources: [asteroid/losses/sdr.py:5-81]()

### SingleSrcNegSDR

Used for computing SDR between single pairs of estimated and target sources.

**Key features:**
- Input shape: `(batch, time)`
- Output shape: `(batch)` or scalar if `reduction='mean'`
- Used when only one source is present or with PITLossWrapper in `pw_pt` mode

**Parameters:**
- Same as PairwiseNegSDR, plus
- `reduction`: 'none' or 'mean' (default: 'none')

Sources: [asteroid/losses/sdr.py:84-163]()

### MultiSrcNegSDR

Used when a fixed permutation of sources is already known.

**Key features:**
- Input shape: `(batch, nsrc, time)`
- Output shape: `(batch)`
- Computes the average loss over all sources for each batch item

**Parameters:**
- Same as PairwiseNegSDR

Sources: [asteroid/losses/sdr.py:166-241]()

### Convenience Functions

Asteroid provides pre-configured aliases for all combinations of SDR types and interface variants:

| Function | SDR Type | Interface |
|----------|----------|-----------|
| `pairwise_neg_sisdr` | SI-SDR | Pairwise |
| `pairwise_neg_sdsdr` | SD-SDR | Pairwise |
| `pairwise_neg_snr` | SNR | Pairwise |
| `singlesrc_neg_sisdr` | SI-SDR | Single-Source |
| `singlesrc_neg_sdsdr` | SD-SDR | Single-Source |
| `singlesrc_neg_snr` | SNR | Single-Source |
| `multisrc_neg_sisdr` | SI-SDR | Multi-Source |
| `multisrc_neg_sdsdr` | SD-SDR | Multi-Source |
| `multisrc_neg_snr` | SNR | Multi-Source |

Sources: [asteroid/losses/sdr.py:244-253](), [asteroid/losses/__init__.py:4-8]()

## Usage with Permutation Invariant Training (PIT)

SDR-based losses are typically used with the PIT approach to handle the source assignment problem in source separation. Three different usage patterns are supported:

```mermaid
flowchart LR
    subgraph "Loss Computation Modes"
        PW_MTX["pw_mtx Mode\n(Using pairwise loss)"]
        PW_PT["pw_pt Mode\n(Using singlesrc loss)"]
        PERM_AVG["perm_avg Mode\n(Using multisrc loss)"]
    end
    
    Loss["SDR-based Loss"] --> PW_MTX
    Loss --> PW_PT
    Loss --> PERM_AVG
    
    PW_MTX --> PITWrapper["PITLossWrapper"]
    PW_PT --> PITWrapper
    PERM_AVG --> PITWrapper
    
    PITWrapper --> Assignment["Optimal Assignment"]
    Assignment --> FinalLoss["Training Loss"]
```

### Example Usage

```python
import torch
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Create some example data
targets = torch.randn(10, 2, 16000)  # 10 batches, 2 sources, 16000 samples
est_targets = torch.randn(10, 2, 16000)

# Using SI-SDR with PITLossWrapper
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from='pw_mtx')
loss_value = loss_func(est_targets, targets)

# Alternatively, with source reordering for metrics computation
loss_value, reordered_estimates = loss_func(est_targets, targets, return_est=True)
```

Sources: [asteroid/losses/pit_wrapper.py:7-133](), [tests/losses/loss_functions_test.py:47-82]()

## Implementation Details

### Zero-Mean Normalization

By default, all SDR losses apply zero-mean normalization to both target and estimated signals before computing the metric. This can be disabled by setting `zero_mean=False`.

### Scale Invariance in SI-SDR

For SI-SDR, the scale-invariance is achieved by projecting the estimated signal onto the target signal:

1. Compute the dot product between estimate and target: `dot = sum(est_target * target)`
2. Compute the target energy: `s_target_energy = sum(target^2)`
3. Compute the scaled target: `scaled_target = dot * target / s_target_energy`
4. Compute the error: `e_noise = est_target - scaled_target`
5. Calculate SI-SDR: `10 * log10(sum(scaled_target^2) / sum(e_noise^2))`

The projection ensures that the metric is invariant to scaling of the estimate.

Sources: [asteroid/losses/sdr.py:52-81](), [asteroid/losses/sdr.py:138-162](), [asteroid/losses/sdr.py:215-241]()

## Test Cases and Validation

The Asteroid codebase includes comprehensive tests for the SDR-based losses, ensuring their correctness and consistency. Test cases include:

1. Validation of shape handling
2. Comparison of different interface variants (pairwise, single-source, multi-source)
3. Testing with PITLossWrapper in different modes
4. Correct permutation handling

Sources: [tests/losses/loss_functions_test.py:47-93]()

## Related Pages

- [PIT Loss Wrapper](#6.1.1) - Documenting the permutation invariant training wrapper
- [Metrics Calculation](#6.2) - For post-training evaluation using SDR metrics

---

# Page: Metrics Calculation

# Metrics Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/binarize.py](asteroid/binarize.py)
- [asteroid/data/__init__.py](asteroid/data/__init__.py)
- [asteroid/data/vad_dataset.py](asteroid/data/vad_dataset.py)
- [asteroid/losses/soft_f1.py](asteroid/losses/soft_f1.py)
- [asteroid/metrics.py](asteroid/metrics.py)
- [egs/LibriVAD/README.md](egs/LibriVAD/README.md)
- [egs/LibriVAD/eval.py](egs/LibriVAD/eval.py)
- [egs/LibriVAD/local/conf.yml](egs/LibriVAD/local/conf.yml)
- [egs/LibriVAD/local/generate_librivad.sh](egs/LibriVAD/local/generate_librivad.sh)
- [egs/LibriVAD/local/prepare_data.sh](egs/LibriVAD/local/prepare_data.sh)
- [tests/metrics_test.py](tests/metrics_test.py)

</details>



## Purpose and Scope

This document describes the metrics calculation system in Asteroid, which provides functionalities to evaluate the performance of audio source separation and enhancement models. These metrics quantify how well the separated audio signals match the ground truth reference signals. For information about the loss functions used during training, see [Loss Functions](#6.1). 

## Overview of Metrics Calculation System

The metrics calculation system in Asteroid provides tools for comprehensive evaluation of separation performance. It supports a variety of standard audio quality and perceptual metrics.

```mermaid
graph TD
    A["Input Signals"] --> B["get_metrics()"]
    B --> C["Computed Metrics"]
    B --> |"Uses"| D["pb_bss_eval"]
    
    E["MetricTracker"] --> |"Uses"| B
    E --> F["Metrics DataFrame"]
    E --> G["JSON Report"]
    
    H["WERTracker"] --> I["Word Error Rate"]
    H --> |"Uses"| J["ESPNet ASR"]
    
    K["F1Tracker"] --> L["F1/Precision/Recall"]
    
    subgraph "Asteroid Metrics Framework"
        B
        E
        H
        K
    end
```

Sources: [asteroid/metrics.py:12-118](), [asteroid/metrics.py:119-202](), [asteroid/metrics.py:205-399](), [asteroid/metrics.py:400-424]()

## Available Metrics

Asteroid provides several metrics for evaluating source separation performance:

| Metric | Description | Purpose |
|--------|-------------|---------|
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | Measures separation quality with scale invariance |
| SDR | Signal-to-Distortion Ratio | Overall separation quality |
| SIR | Signal-to-Interference Ratio | Interference suppression |
| SAR | Signal-to-Artifacts Ratio | Measures artifacts introduced |
| STOI | Short-Time Objective Intelligibility | Speech intelligibility |
| PESQ | Perceptual Evaluation of Speech Quality | Perceptual speech quality |
| WER | Word Error Rate | Automatic speech recognition-based evaluation |
| F1 | F1 Score | Binary classification performance (e.g., for VAD) |

All metrics (except WER) are calculated through the `get_metrics` function which interfaces with the `pb_bss_eval` library. The system distinguishes between input metrics (comparing mixture to clean) and output metrics (comparing estimate to clean).

Sources: [asteroid/metrics.py:14](), [asteroid/metrics.py:17-117]()

## Metrics Calculation Flow

The following diagram illustrates how audio signals flow through the metrics calculation process in Asteroid:

```mermaid
flowchart LR
    A["Mixture Signal"] --> D["InputMetrics"]
    B["Clean Signal"] --> D
    B --> E["OutputMetrics"]
    C["Estimated Signal"] --> E
    
    D --> |"input_si_sdr,\n input_sdr, etc."| F["Metrics Dictionary"]
    E --> |"si_sdr,\n sdr, etc."| F
    
    F --> |"average=True"| G["Averaged Metrics"]
    F --> |"average=False"| H["Per-channel Metrics"]
    
    subgraph "get_metrics() function"
        D
        E
        F
    end
```

Sources: [asteroid/metrics.py:17-117]()

## MetricTracker

The `MetricTracker` class provides a convenient way to track metrics during evaluation of multiple audio samples:

```mermaid
sequenceDiagram
    participant User
    participant MetricTracker
    participant get_metrics
    participant DataFrame
    
    User->>MetricTracker: Create(sample_rate, metrics_list)
    loop For each audio example
        User->>MetricTracker: __call__(mix, clean, estimate, filename)
        MetricTracker->>get_metrics: Calculate metrics
        get_metrics-->>MetricTracker: Return metrics dict
        MetricTracker->>MetricTracker: Store in series_list
    end
    User->>MetricTracker: as_df()
    MetricTracker->>DataFrame: Create DataFrame
    DataFrame-->>User: Return metrics DataFrame
    User->>MetricTracker: final_report()
    MetricTracker->>MetricTracker: Calculate averages and improvements
    MetricTracker-->>User: Return final metrics dict
```

The `MetricTracker` enables:
- Tracking metrics for multiple audio examples
- Storing additional information (e.g., filenames)
- Generating a DataFrame of all results
- Creating a final summary report with average metrics and improvements

Sources: [asteroid/metrics.py:120-202]()

## Using Metrics in Evaluation

### Basic Usage Example

Here's how to use the `get_metrics` function to evaluate a single separation example:

```python
# Example usage
mix = np.random.randn(1, 16000)      # Mixture signal (1 channel, 16000 samples)
clean = np.random.randn(2, 16000)    # Clean sources (2 speakers, 16000 samples)
est = np.random.randn(2, 16000)      # Estimated sources (2 speakers, 16000 samples)

# Calculate all available metrics
metrics_dict = get_metrics(mix, clean, est, sample_rate=8000, metrics_list='all')

# Result contains both input and output metrics
print(metrics_dict['sdr'])           # Output SDR (estimate vs clean)
print(metrics_dict['input_sdr'])     # Input SDR (mixture vs clean)
```

Sources: [asteroid/metrics.py:55-76]()

### Using MetricTracker for Systematic Evaluation

For evaluating multiple examples and tracking metrics throughout an evaluation run:

```python
# Create a metric tracker
metric_tracker = MetricTracker(sample_rate=8000, metrics_list=['si_sdr', 'stoi'])

# Evaluate multiple examples
for i in range(num_examples):
    mix, clean, est = load_example(i)  # Load example audio
    metric_tracker(mix=mix, clean=clean, estimate=est, filename=f"example_{i}.wav")

# Generate DataFrame with all results
results_df = metric_tracker.as_df()

# Get final summary with averages
summary = metric_tracker.final_report(dump_path="final_metrics.json")
```

Sources: [asteroid/metrics.py:119-202](), [tests/metrics_test.py:74-87]()

## Error Handling in Metrics Calculation

The metrics calculation includes robust error handling:

1. **Metrics-specific errors**: When a specific metric calculation fails, the system can either:
   - Raise an error with the filename for debugging
   - Ignore the error and continue with other metrics (via `ignore_metrics_errors=True`)

2. **Traceback printing**: When ignoring errors, a traceback is printed to help with debugging.

This allows for graceful degradation when certain metrics cannot be calculated.

Sources: [asteroid/metrics.py:95-113](), [tests/metrics_test.py:36-71]()

## Special Case: Word Error Rate Tracking

The `WERTracker` provides ASR-based evaluation by leveraging ESPNet models to transcribe the audio signals and calculate WER:

```mermaid
graph TD
    A["Audio Signals"] --> B["WERTracker"]
    B --> |"Uses"| C["ESPNet Speech2Text"]
    C --> D["Transcriptions"]
    D --> E["WER Calculation"]
    
    B --> F["Mix WER"]
    B --> G["Clean WER"]
    B --> H["Estimate WER"]
    
    F --> I["Final Report"]
    G --> I
    H --> I
    
    I --> J["Markdown Table"]
```

The WER tracking process:
1. Loads a pretrained ASR model from ESPNet Model Zoo
2. Transcribes mixture, clean, and estimated signals
3. Compares transcriptions to ground truth using text normalization
4. Calculates and reports WER metrics

Sources: [asteroid/metrics.py:216-398]()

## F1 Score for Binary Classification Tasks

For binary classification tasks like Voice Activity Detection (VAD), Asteroid provides the `F1Tracker`:

```mermaid
flowchart LR
    A["Binary Predictions"] --> B["F1Tracker"]
    C["Ground Truth"] --> B
    
    B --> D["Accuracy"]
    B --> E["Precision"]
    B --> F["Recall"]
    B --> G["F1 Score"]
```

The F1 score calculation is especially useful for evaluating VAD models, which predict whether speech is present or not at each time frame.

Sources: [asteroid/metrics.py:401-424](), [egs/LibriVAD/eval.py:11-62]()

## Integration in the Evaluation Pipeline

Metrics calculation is a key component of the evaluation pipeline in Asteroid. Here's how it integrates with the broader evaluation framework:

```mermaid
flowchart TD
    A["Evaluation Script"] --> B["Load Model"]
    A --> C["Load Test Dataset"]
    
    B --> D["Predict Separated Sources"]
    C --> D
    
    D --> E["Metrics Calculation"]
    E --> |"Uses"| F["get_metrics() / MetricTracker"]
    
    F --> G["Per-example Metrics"]
    G --> H["Save Examples"]
    G --> I["Average Metrics"]
    
    I --> J["Final Report"]
    J --> K["JSON Output"]
    J --> L["CSV Output"]
```

This pipeline enables:
1. Systematic evaluation of separation models
2. Tracking of multiple metrics across test examples
3. Generation of comprehensive reports
4. Storage of example outputs for qualitative assessment

Sources: [egs/LibriVAD/eval.py:42-97]()

## Conclusion

The metrics calculation system in Asteroid provides a comprehensive framework for evaluating source separation and enhancement models. By supporting a wide range of metrics and offering convenient tracking mechanisms, it enables thorough assessment of model performance across different dimensions of audio quality.

The system's integration with `pb_bss_eval` for standard separation metrics and ESPNet for ASR-based evaluation makes it a versatile tool for researchers and practitioners in the field of audio source separation.

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/dns_dataset.py](asteroid/data/dns_dataset.py)
- [asteroid/data/kinect_wsj.py](asteroid/data/kinect_wsj.py)
- [asteroid/data/librimix_dataset.py](asteroid/data/librimix_dataset.py)
- [asteroid/data/musdb18_dataset.py](asteroid/data/musdb18_dataset.py)
- [asteroid/data/wham_dataset.py](asteroid/data/wham_dataset.py)
- [asteroid/data/whamr_dataset.py](asteroid/data/whamr_dataset.py)
- [asteroid/models/publisher.py](asteroid/models/publisher.py)
- [asteroid/models/zenodo.py](asteroid/models/zenodo.py)

</details>



## Purpose and Scope

This document describes the data handling component in Asteroid, which provides a standardized interface for loading, processing, and managing audio datasets for source separation tasks. The data handling system is responsible for:

- Loading audio files for training and evaluation
- Segmenting long audio files into fixed-length chunks for training
- Converting raw audio into appropriate tensor representations
- Providing consistent interfaces for all supported datasets
- Retrieving dataset metadata for model publishing

For information about models, see [Core Architecture](#2), and for training functionality, see [Training Framework](#5).

## Dataset Architecture

The data handling architecture in Asteroid follows a consistent pattern where all dataset classes extend PyTorch's `torch.utils.data.Dataset` class. This enables seamless integration with PyTorch's data loading utilities and training pipelines.

```mermaid
classDiagram
    class Dataset {
        +__init__()
        +__len__()
        +__getitem__(index)
    }
    
    class AsteroidDataset {
        +dataset_name: str
        +__init__()
        +__len__()
        +__getitem__(index)
        +get_infos()
    }
    
    Dataset <|-- AsteroidDataset
    AsteroidDataset <|-- WhamDataset
    AsteroidDataset <|-- LibriMix
    AsteroidDataset <|-- WhamRDataset
    AsteroidDataset <|-- MUSDB18Dataset
    AsteroidDataset <|-- Wsj0mixDataset
    Wsj0mixDataset <|-- KinectWsjMixDataset
    AsteroidDataset <|-- DNSDataset
```

Sources:
- [asteroid/data/wham_dataset.py:35-196]()
- [asteroid/data/librimix_dataset.py:17-233]()
- [asteroid/data/whamr_dataset.py:50-195]()
- [asteroid/data/musdb18_dataset.py:9-220]()
- [asteroid/data/kinect_wsj.py:33-118]()
- [asteroid/data/dns_dataset.py:8-68]()

## Dataset Workflow

When working with datasets in Asteroid, the typical workflow involves loading audio files, segmenting them as needed, and converting them to PyTorch tensors for model training or evaluation.

```mermaid
flowchart TD
    A["Audio Files"] --> B["Dataset __getitem__"]
    B --> C{"Training or Evaluation?"}
    C -->|"Training"| D["Fixed-length segment"]
    C -->|"Evaluation"| E["Full-length audio"]
    D --> F["Random offset selection"]
    E --> G["Process full audio"]
    F --> H["Load audio segments"]
    G --> H
    H --> I["Convert to PyTorch tensors"]
    I --> J["Return mixture and sources"]
    J --> K["DataLoader batching"]
    K --> L["Model"]
```

Sources:
- [asteroid/data/wham_dataset.py:146-179]()
- [asteroid/data/librimix_dataset.py:83-121]()
- [asteroid/data/whamr_dataset.py:152-179]()

## Available Datasets

Asteroid provides implementations for several common source separation datasets, each supporting different tasks and scenarios.

| Dataset Class | Source Dataset | Tasks | Features |
|---------------|----------------|-------|----------|
| `LibriMix` | LibriMix | Speech separation (clean/noisy), Speech enhancement | Includes mini-version for fast experimentation |
| `WhamDataset` | WHAM | Speech separation, Speech enhancement | Enhanced with ambient noise, variable sources |
| `WhamRDataset` | WHAMR | Speech separation | Adds reverberation to WHAM, multiple conditions |
| `MUSDB18Dataset` | MUSDB18 | Music source separation | Separates drums, bass, vocals, and other instruments |
| `KinectWsjMixDataset` | KinectWSJ | Speech separation | Includes noise channels, speaker localization |
| `DNSDataset` | DNS Challenge | Speech enhancement | Focused on noise suppression |

### Dataset Instantiation and Configuration

All dataset classes follow a similar initialization pattern that accepts parameters for dataset location, task specification, audio sample rate, and segmentation settings:

```python
# Example using WhamDataset
dataset = WhamDataset(
    json_dir="path/to/wham/json",
    task="sep_clean",  # Task specification
    sample_rate=8000,  # Sample rate in Hz
    segment=4.0,       # Segment length in seconds
    nondefault_nsrc=None,  # Number of sources
    normalize_audio=False  # Whether to normalize audio
)
```

Sources:
- [asteroid/data/wham_dataset.py:65-94]()
- [asteroid/data/librimix_dataset.py:41-78]()
- [asteroid/data/whamr_dataset.py:81-131]()
- [asteroid/data/musdb18_dataset.py:94-124]()

## Common Interface

All Asteroid dataset classes implement a common interface to ensure consistent behavior across different datasets.

### Core Methods

- `__len__()`: Returns the number of examples in the dataset
- `__getitem__(idx)`: Retrieves the mixture and sources for a specific example
- `get_infos()`: Returns dataset metadata used for model publishing

### The `__getitem__` Method

The `__getitem__` method is the core of each dataset implementation, responsible for loading audio data and preparing it for the model:

```mermaid
flowchart LR
    A["__getitem__(idx)"] --> B{"Random segment?"}
    B -->|"Yes"| C["Calculate random offset"]
    B -->|"No"| D["Use full audio"]
    C --> E["Load mixture at offset"]
    D --> E
    E --> F["Load source files"]
    F --> G["Convert to tensors"]
    G --> H["Apply normalization?"] 
    H -->|"Yes"| I["Normalize audio"]
    H -->|"No"| J["Return as is"]
    I --> K["Return mixture, sources"]
    J --> K
```

Sources:
- [asteroid/data/wham_dataset.py:146-179]()
- [asteroid/data/librimix_dataset.py:83-121]()
- [asteroid/data/whamr_dataset.py:152-179]()
- [asteroid/data/musdb18_dataset.py:126-175]()

## Dataset Metadata and Licensing

Each dataset implementation includes a `get_infos()` method that returns metadata about the dataset, including the dataset name, task, and licensing information. This information is used when publishing trained models.

```mermaid
flowchart TD
    A["get_infos()"] --> B["Return dataset metadata"]
    B --> C["dataset_name"]
    B --> D["task"]
    B --> E["licenses"]
    E --> F["Multiple license dicts"]
    F --> G["title"]
    F --> H["author"]
    F --> I["license type"]
    F --> J["commercial usage?"]
    K["Model Publishing"] --> L["save_publishable()"]
    L --> M["Include dataset metadata"]
    M --> N["Upload to model repositories"]
```

Sources:
- [asteroid/data/wham_dataset.py:181-195]()
- [asteroid/models/publisher.py:20-60]()
- [asteroid/models/publisher.py:197-225]()

## Data Loading Utilities

The dataset classes are designed to work with PyTorch's `DataLoader` for batch processing. Some datasets also provide convenience methods for creating ready-to-use data loaders:

```python
# Example using LibriMix's convenience method
train_loader, val_loader = LibriMix.loaders_from_mini(
    batch_size=4, 
    task='sep_clean'
)
```

This is particularly useful for quickly setting up experiments with smaller datasets like MiniLibriMix.

Sources:
- [asteroid/data/librimix_dataset.py:124-148]()
- [asteroid/data/kinect_wsj.py:9-30]()

## Custom Dataset Creation

When working with a new dataset, you can create a custom dataset class by extending the appropriate base class and implementing the required methods:

1. Extend `torch.utils.data.Dataset`
2. Implement `__init__`, `__len__`, and `__getitem__`
3. Add a `get_infos()` method for model publishing compatibility

The most important aspect is implementing `__getitem__` to properly load and process the audio data according to your dataset's format and requirements.

## Practical Usage Example

Here's a typical workflow for using a dataset in Asteroid:

1. Instantiate the dataset for training and validation sets
2. Create `DataLoader` instances for batch processing
3. Pass these loaders to your training loop or the `System` class

```python
# Create datasets
train_set = WhamDataset(
    json_dir="path/to/train/json",
    task="sep_clean",
    sample_rate=8000,
    segment=4.0
)

val_set = WhamDataset(
    json_dir="path/to/val/json",
    task="sep_clean",
    sample_rate=8000,
    segment=4.0
)

# Create data loaders
train_loader = DataLoader(
    train_set, 
    batch_size=8, 
    shuffle=True, 
    num_workers=4, 
    drop_last=True
)

val_loader = DataLoader(
    val_set, 
    batch_size=8, 
    shuffle=False, 
    num_workers=4, 
    drop_last=True
)

# Use with System class
system = YourSystem(
    model, 
    optimizer, 
    loss_func, 
    train_loader, 
    val_loader
)
```

Sources:
- [asteroid/data/kinect_wsj.py:9-30]()
- [asteroid/data/librimix_dataset.py:124-148]()

## Conclusion

The data handling system in Asteroid provides a flexible and consistent way to work with audio datasets for source separation tasks. By extending PyTorch's Dataset class and implementing a common interface, Asteroid ensures compatibility with standard PyTorch workflows while adding domain-specific functionality for audio separation tasks.

---

# Page: Dataset Classes

# Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/dns_dataset.py](asteroid/data/dns_dataset.py)
- [asteroid/data/kinect_wsj.py](asteroid/data/kinect_wsj.py)
- [asteroid/data/librimix_dataset.py](asteroid/data/librimix_dataset.py)
- [asteroid/data/musdb18_dataset.py](asteroid/data/musdb18_dataset.py)
- [asteroid/data/wham_dataset.py](asteroid/data/wham_dataset.py)
- [asteroid/data/whamr_dataset.py](asteroid/data/whamr_dataset.py)
- [asteroid/models/publisher.py](asteroid/models/publisher.py)
- [asteroid/models/zenodo.py](asteroid/models/zenodo.py)

</details>



## Purpose and Scope

This document provides detailed information about the dataset classes available in the Asteroid audio source separation toolkit. Dataset classes handle the loading, segmentation, and processing of audio data for training and evaluating source separation models. All dataset classes implement PyTorch's `Dataset` interface, making them compatible with PyTorch's `DataLoader` for efficient batch processing.

For information about general data utilities like loaders and preprocessors, see [Data Utilities](#7.2).

## Dataset Class Architecture

Asteroid provides several dataset classes for popular audio source separation datasets. Each dataset class follows a consistent pattern while implementing dataset-specific functionality.

```mermaid
classDiagram
    class "torch.utils.data.Dataset" {
        +__getitem__(idx)
        +__len__()
    }
    "torch.utils.data.Dataset" <|-- "WhamDataset"
    "torch.utils.data.Dataset" <|-- "LibriMix"
    "torch.utils.data.Dataset" <|-- "MUSDB18Dataset"
    "torch.utils.data.Dataset" <|-- "DNSDataset"
    "torch.utils.data.Dataset" <|-- "Wsj0mixDataset"
    "torch.utils.data.Dataset" <|-- "WhamRDataset"
    "Wsj0mixDataset" <|-- "KinectWsjMixDataset"
    
    class "WhamDataset" {
        +dataset_name: str
        +__init__(json_dir, task, sample_rate, segment, etc)
        +__getitem__(idx)
        +__len__()
        +get_infos()
    }
    
    class "LibriMix" {
        +dataset_name: str
        +__init__(csv_dir, task, sample_rate, n_src, etc)
        +__getitem__(idx)
        +__len__()
        +get_infos()
        +mini_from_download()
        +loaders_from_mini()
    }
```

Sources: [asteroid/data/wham_dataset.py:35-196](), [asteroid/data/librimix_dataset.py:17-233](), [asteroid/data/whamr_dataset.py:50-195](), [asteroid/data/musdb18_dataset.py:9-220](), [asteroid/data/kinect_wsj.py:33-118](), [asteroid/data/dns_dataset.py:8-68]()

## Common Dataset Interface

All dataset classes in Asteroid share a common structure:

### Core Methods

- `__init__`: Initializes the dataset, loading metadata and configuring parameters
- `__len__`: Returns the number of items in the dataset
- `__getitem__`: Loads and returns a mixture/sources pair
- `get_infos()`: Returns dataset metadata (for model publishing)

### Key Parameters

Most dataset classes support these common parameters:

| Parameter | Description |
|-----------|-------------|
| `task` | Specifies the separation task (e.g., `sep_clean`, `enh_single`) |
| `sample_rate` | The sampling rate of the audio files |
| `segment` | Length of audio segments in seconds (for training) |
| `n_src` | Number of sources to separate |

### Data Loading Pattern

```mermaid
flowchart TD
    A["Dataset Initialization"] --> B["Load Metadata Files"]
    B --> C["Filter Short Utterances"]
    C --> D["Store Paths to Mixtures/Sources"]
    
    E["__getitem__(idx)"] --> F["Select Random Segment"]
    F --> G["Load Mixture Audio"]
    F --> H["Load Source Audio"]
    G --> I["Convert to PyTorch Tensors"]
    H --> I
    I --> J["Return mixture, sources"]
```

Sources: [asteroid/data/wham_dataset.py:146-179](), [asteroid/data/librimix_dataset.py:83-121](), [asteroid/data/whamr_dataset.py:152-179]()

## Audio Source Separation Datasets

### WhamDataset

The `WhamDataset` class handles the WHAM (WSJ0 Hipster Ambient Mixtures) dataset, which adds real-world noise to clean speech mixtures.

```python
# Example initialization
dataset = WhamDataset(
    json_dir="/path/to/wham/json",
    task="sep_clean",
    sample_rate=8000,
    segment=4.0
)
```

Supported tasks:
- `enh_single`: Single speaker speech enhancement
- `enh_both`: Multi-speaker speech enhancement
- `sep_clean`: Two-speaker clean source separation
- `sep_noisy`: Two-speaker noisy source separation

Sources: [asteroid/data/wham_dataset.py:35-196]()

### LibriMix

The `LibriMix` class handles the LibriMix dataset, which is derived from LibriSpeech and designed for source separation.

```python
# Example initialization
dataset = LibriMix(
    csv_dir="/path/to/librimix/metadata",
    task="sep_clean",
    sample_rate=16000,
    n_src=2,
    segment=3
)

# Mini-dataset for quick experimentation
train_loader, val_loader = LibriMix.loaders_from_mini(
    task="sep_clean", 
    batch_size=4
)
```

Supported tasks:
- `enh_single`: Single speaker speech enhancement
- `enh_both`: Multi-speaker speech enhancement
- `sep_clean`: Two-speaker clean source separation
- `sep_noisy`: Two-speaker noisy source separation

The `LibriMix` class provides utility methods for downloading and using a small version of the dataset (`MiniLibriMix`) for quick experimentation.

Sources: [asteroid/data/librimix_dataset.py:17-233]()

### WhamRDataset

The `WhamRDataset` class handles the WHAMR dataset, which extends WHAM with reverberant conditions.

```python
# Example initialization
dataset = WhamRDataset(
    json_dir="/path/to/whamr/json",
    task="sep_reverb",
    sample_rate=8000,
    segment=4.0
)
```

Supported tasks:
- `sep_clean`: Clean anechoic source separation
- `sep_noisy`: Noisy anechoic source separation
- `sep_reverb`: Clean reverberant source separation
- `sep_reverb_noisy`: Noisy reverberant source separation

Sources: [asteroid/data/whamr_dataset.py:50-195]()

### MUSDB18Dataset

The `MUSDB18Dataset` class handles the MUSDB18 music separation dataset, which consists of music tracks with isolated stems.

```python
# Example initialization
dataset = MUSDB18Dataset(
    root="/path/to/musdb18",
    sources=["vocals", "bass", "drums", "other"],
    targets=["vocals"],  # Only separate vocals
    segment=6.0,
    random_segments=True
)
```

Features:
- Music source separation with isolated stems (vocals, bass, drums, other)
- Support for random track mixing (mixing sources from different tracks)
- Configurable source augmentations

Sources: [asteroid/data/musdb18_dataset.py:9-220]()

### KinectWsjMixDataset

The `KinectWsjMixDataset` class handles the Kinect-WSJ dataset, which is used for studying speaker localization errors in speech separation.

```python
# Example initialization
dataset = KinectWsjMixDataset(
    json_dir="/path/to/kinect_wsj/json",
    n_src=2,
    sample_rate=16000,
    segment=4.0
)
```

This dataset extends the base `Wsj0mixDataset` and adds handling for noise sources, returning mixture, sources, and noise.

Sources: [asteroid/data/kinect_wsj.py:33-118]()

### DNSDataset

The `DNSDataset` class handles the Deep Noise Suppression Challenge dataset for speech enhancement.

```python
# Example initialization
dataset = DNSDataset(json_dir="/path/to/dns/json")
```

This dataset returns mixture, clean speech, and noise for speech enhancement tasks.

Sources: [asteroid/data/dns_dataset.py:8-68]()

## Dataset Integration with the Training Pipeline

Dataset classes play a crucial role in the Asteroid training pipeline. They are used with PyTorch's `DataLoader` to provide batched data to the training system.

```mermaid
flowchart LR
    A["Dataset Class"] --> B["DataLoader"]
    B --> C["System Class"]
    C --> D["Training Loop"]
    
    E["Audio Files"] --> A
    F["Metadata Files"] --> A
    
    subgraph "Dataset Processing"
        G["Load Audio"] --> H["Segment"]
        H --> I["Convert to Tensor"]
    end
    
    A --> G
```

Sources: [asteroid/data/librimix_dataset.py:123-148](), [asteroid/data/kinect_wsj.py:9-30]()

## Dataset Licensing and Model Publishing

Asteroid includes a model publishing system that uses dataset metadata for proper attribution. All dataset classes implement a `get_infos()` method that returns information about the dataset, task, and licenses.

```python
# Example dataset information
infos = {
    "dataset": "LibriMix",
    "task": "sep_clean",
    "licenses": [
        {
            "title": "LibriSpeech ASR corpus",
            "title_link": "http://www.openslr.org/12",
            "author": "Vassil Panayotov",
            "author_link": "https://github.com/vdp",
            "license": "CC BY 4.0",
            "license_link": "https://creativecommons.org/licenses/by/4.0/",
            "non_commercial": False
        }
    ]
}
```

This information is used when publishing models to ensure proper attribution of the datasets used for training.

Sources: [asteroid/data/librimix_dataset.py:215-233](), [asteroid/models/publisher.py:20-226]()

## Creating Custom Datasets

To create a custom dataset for Asteroid, you should:

1. Inherit from `torch.utils.data.Dataset`
2. Implement `__len__` and `__getitem__` methods
3. Implement `get_infos()` for model publishing
4. Follow the pattern of returning mixture and sources as PyTorch tensors

```python
class CustomDataset(torch.utils.data.Dataset):
    dataset_name = "CustomDataset"
    
    def __init__(self, data_dir, sample_rate=16000, segment=4.0, n_src=2):
        # Initialize and load metadata
        pass
        
    def __len__(self):
        # Return number of items
        pass
        
    def __getitem__(self, idx):
        # Load and return mixture, sources
        pass
        
    def get_infos(self):
        # Return dataset information
        return {
            "dataset": self.dataset_name,
            "task": "custom_task",
            "licenses": [custom_license]
        }
```

Sources: [asteroid/data/wham_dataset.py:35-196](), [asteroid/data/librimix_dataset.py:17-233]()

---

# Page: Data Utilities

# Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/dns_dataset.py](asteroid/data/dns_dataset.py)
- [asteroid/data/kinect_wsj.py](asteroid/data/kinect_wsj.py)
- [asteroid/data/librimix_dataset.py](asteroid/data/librimix_dataset.py)
- [asteroid/data/musdb18_dataset.py](asteroid/data/musdb18_dataset.py)
- [asteroid/data/wham_dataset.py](asteroid/data/wham_dataset.py)
- [asteroid/data/whamr_dataset.py](asteroid/data/whamr_dataset.py)
- [asteroid/models/publisher.py](asteroid/models/publisher.py)
- [asteroid/models/zenodo.py](asteroid/models/zenodo.py)
- [tests/utils/utils_test.py](tests/utils/utils_test.py)

</details>



## Overview

This document covers the utility functions and helper methods provided by Asteroid for data handling, processing, and manipulation. These utilities support the various dataset classes and streamline audio data preparation and processing for source separation tasks. For information about specific dataset implementations, see [Dataset Classes](#7.1).

The utilities described here range from audio normalization and segment selection to dataset publishing tools and common tensor operations.

## Audio Processing Utilities

Asteroid provides several utilities for processing audio data to prepare it for model training and evaluation.

### Audio Normalization

Audio normalization is a common preprocessing step that helps models converge faster by standardizing input data. Asteroid provides a utility function to normalize audio tensors by subtracting the mean and dividing by the standard deviation.

```mermaid
flowchart LR
    A["Raw Audio Tensor"] --> B["normalize_tensor_wav()"]
    B --> C["Normalized Audio Tensor"]
    
    subgraph "Normalization Process"
    D["Calculate Mean"] --> E["Subtract Mean"]
    F["Calculate StdDev"] --> G["Divide by StdDev"]
    end
```

Sources: [asteroid/data/wham_dataset.py:28-32]()

### Random Segment Selection

For training on long audio files, Asteroid provides utilities to extract random segments of specified length. This helps with batch processing and data augmentation.

```mermaid
flowchart TD
    A["Full Audio File"] --> B["get_wav_random_start_stop()"]
    B --> C["Determine Random Start"]
    C --> D["Extract Segment"]
    D --> E["Training Segment"]
    
    subgraph "Dataset __getitem__ Implementation"
    F["Calculate rand_start"] --> G["Determine stop point"]
    G --> H["Read Audio File with start/stop"]
    end
```

Sources: [asteroid/data/wham_dataset.py:147-165](), [tests/utils/utils_test.py:94-103]()

## Dataset Helper Functions

Asteroid includes several helper functions that simplify working with audio datasets for source separation.

### Dataset Combination

Some dataset classes implement the `__add__` method to combine multiple datasets, handling edge cases like mismatched segment lengths.

```mermaid
flowchart LR
    A["Dataset A"] --> C["__add__()"]
    B["Dataset B"] --> C
    C --> D["Check n_src compatibility"]
    D --> E["Handle segment length mismatch"]
    E --> F["Combine mix lists"]
    F --> G["Combine source lists"]
    G --> H["Combined Dataset"]
```

Sources: [asteroid/data/wham_dataset.py:127-147](), [asteroid/data/whamr_dataset.py:133-147]()

### Dataset Information Retrieval

Each dataset class includes a `get_infos()` method that returns standardized metadata about the dataset, including the dataset name, task, and licenses.

```mermaid
flowchart TD
    A["Dataset Instance"] --> B["get_infos()"]
    B --> C["Create info dictionary"]
    C --> D["Set dataset name"]
    D --> E["Set task type"]
    E --> F["Add license information"]
    F --> G["Return metadata dict"]
```

Sources: [asteroid/data/wham_dataset.py:181-195](), [asteroid/data/librimix_dataset.py:215-229]()

### Dataset Downloading

Some dataset classes provide class methods to download dataset files from repositories like Zenodo.

```mermaid
flowchart TD
    A["LibriMix.mini_download()"] --> B["Create directory"]
    B --> C{"Check if already downloaded"}
    C -->|"No"| D["Download from Zenodo"]
    C -->|"Yes"| E["Skip download"]
    D --> F["Extract ZIP file"]
    E --> F
    F --> G["Organize metadata"]
    G --> H["Return metadata path"]
```

Sources: [asteroid/data/librimix_dataset.py:151-213]()

## Common Data Utilities

Asteroid includes various utilities for handling tensors, dictionaries, and other data structures commonly used in the source separation pipeline.

### Tensor and Dictionary Operations

```mermaid
flowchart LR
    subgraph "Tensor Operations"
    A1["tensors_to_device()"] --> B1["Move Tensors to Device"]
    end
    
    subgraph "Dictionary Operations"
    A2["flatten_dict()"] --> B2["Flattened Dictionary"]
    A3["average_arrays_in_dic()"] --> B3["Dictionary with Averaged Arrays"]
    end
    
    subgraph "Command Line Parsing"
    A4["prepare_parser_from_dict()"] --> B4["Configured ArgumentParser"]
    A5["parse_args_as_dict()"] --> B5["Arguments as Dictionary"]
    end
```

Sources: [tests/utils/utils_test.py:51-91]()

## Publishing Utilities

Asteroid provides utilities for publishing trained models along with dataset information to repositories like Zenodo.

### Model Publishing Process

```mermaid
flowchart TD
    A["Trained Model"] --> B["save_publishable()"]
    B --> C["Add Metadata"]
    C --> D["upload_publishable()"]
    
    D --> E["_populate_publishable()"]
    E --> F["Add Uploader Info"]
    F --> G["Create License Notice"]
    
    D --> H["zenodo_upload()"]
    H --> I["Create Zenodo Deposition"]
    I --> J["Upload Model File"]
    J --> K["Publish or Preview"]
```

Sources: [asteroid/models/publisher.py:20-61](), [asteroid/models/publisher.py:63-151]()

### Metadata and License Handling

The publishing utilities handle metadata creation and license information for dataset attribution.

```mermaid
flowchart LR
    A["Model Dict"] --> B["make_metadata_from_model()"]
    B --> C["Extract Model Info"]
    C --> D["Format Description"]
    D --> E["Add Training Config"]
    E --> F["Add Evaluation Results"]
    F --> G["Add License Notice"]
    G --> H["Zenodo Metadata"]
    
    I["Licenses"] --> J["make_license_notice()"]
    J --> K["Format Attribution"]
    K --> L["Human-readable License"]
```

Sources: [asteroid/models/publisher.py:266-325](), [asteroid/models/publisher.py:197-225]()

## Utility Classes for Zenodo Integration

Asteroid includes a `Zenodo` class that facilitates interaction with the Zenodo REST API for publishing models and datasets.

```mermaid
flowchart TD
    A["Zenodo Class"] --> B["create_new_deposition()"]
    A --> C["change_metadata_in_deposition()"]
    A --> D["upload_new_file_to_deposition()"]
    A --> E["publish_deposition()"]
    A --> F["get_deposition()"]
    A --> G["remove_deposition()"]
    
    B --> H["Zenodo REST API"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [asteroid/models/zenodo.py:7-167]()

## Integration with Dataset Classes

The data utilities are closely integrated with dataset classes to provide a seamless experience for loading, processing, and using audio data for source separation.

```mermaid
flowchart TD
    A["Dataset Classes"] --> B["Common Attributes"]
    B --> B1["dataset_name"]
    B --> B2["sample_rate"]
    B --> B3["seg_len"]
    B --> B4["n_src"]
    
    A --> C["Common Methods"]
    C --> C1["__len__()"]
    C --> C2["__getitem__()"]
    C --> C3["get_infos()"]
    C --> C4["__add__()"]
    
    D["Data Utilities"] --> E["Support Functions"]
    E --> E1["normalize_tensor_wav()"]
    E --> E2["get_wav_random_start_stop()"]
    E --> E3["tensors_to_device()"]
    
    C2 --- E1
    C2 --- E2
    A --- D
```

Sources: [asteroid/data/wham_dataset.py:35-179](), [asteroid/data/librimix_dataset.py:17-123](), [asteroid/data/whamr_dataset.py:50-195]()

## Summary

The data utilities in Asteroid provide essential functionality for working with audio datasets for source separation tasks. They handle common operations like audio normalization, segment selection, and dataset combination, as well as more specialized functionality like publishing models and datasets to Zenodo. These utilities are designed to work seamlessly with the dataset classes, providing a coherent framework for data handling in source separation tasks.

---

# Page: Model Sharing

# Model Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/test_model_consistency.yml](.github/workflows/test_model_consistency.yml)
- [.github/workflows/test_torch_hub.yml](.github/workflows/test_torch_hub.yml)
- [asteroid/utils/hub_utils.py](asteroid/utils/hub_utils.py)
- [docs/source/_templates/theme_variables.jinja](docs/source/_templates/theme_variables.jinja)
- [egs/wham/DPTNet/utils/prepare_python_env.sh](egs/wham/DPTNet/utils/prepare_python_env.sh)
- [hubconf.py](hubconf.py)
- [tests/models/publish_test.py](tests/models/publish_test.py)
- [tests/utils/hub_utils_test.py](tests/utils/hub_utils_test.py)
- [tests/version_consistency/dummy_test.py](tests/version_consistency/dummy_test.py)

</details>



This document describes Asteroid's model sharing ecosystem, which enables users to publish their trained models and easily download pre-trained models from various repositories. This functionality is central to Asteroid's goal of promoting reproducible research in audio source separation. For information about model implementations themselves, see [Model Implementations](#2.2).

## Model Sharing Architecture

The model sharing functionality in Asteroid consists of two main components:
1. **Model Publishing** - Tools to package and upload trained models to repositories
2. **Model Consumption** - Methods to download and instantiate pretrained models

```mermaid
graph TD
    subgraph "Model Sharing System"
        A["Model Publishing"]
        B["Model Consumption"]
    end
    
    A --> C["save_publishable()"]
    A --> D["upload_publishable()"]
    
    B --> E["BaseModel.from_pretrained()"]
    B --> F["PyTorch Hub Integration"]
    B --> G["cached_download()"]
    
    C --> H["Local Model Package"]
    H --> D
    D --> I["Zenodo Repository"]
    
    E --> J["HuggingFace Hub"]
    E --> I
    E --> K["Direct URL"]
    E --> L["Local File"]
    
    F --> M["hubconf.py Functions"]
    M --> E
    
    G --> N["Model Cache"]
    J --> G
    I --> G
    K --> G
```

Sources: [asteroid/utils/hub_utils.py](), [hubconf.py](), [tests/models/publish_test.py]()

## Model Publishing

Asteroid provides tools to publish models to online repositories like Zenodo. This workflow allows researchers to share their trained models with the community.

### Publishing Process

```mermaid
sequenceDiagram
    participant User
    participant save_publishable
    participant upload_publishable
    participant Zenodo
    
    User->>save_publishable: "Call with model and metadata"
    Note over save_publishable: "Packages model weights,<br/>configuration and metadata"
    save_publishable->>User: "Returns local package directory"
    User->>upload_publishable: "Call with package directory"
    upload_publishable->>Zenodo: "Upload to Zenodo"
    Zenodo->>upload_publishable: "Return DOI and metadata"
    upload_publishable->>User: "Return upload confirmation"
```

Sources: [tests/models/publish_test.py]()

### Publishing a Model to Zenodo

To publish a model to Zenodo, you first need to create a publishable model package, then upload it:

1. **Create a publishable package**:
   ```python
   from asteroid.models import save_publishable
   
   # Prepare model configuration
   model_conf = model.serialize()
   model_conf.update(train_set.get_infos())
   
   # Save the publishable package
   save_publishable("publish_dir", model_conf, metrics={}, train_conf={})
   ```

2. **Upload to Zenodo**:
   ```python
   from asteroid.models import upload_publishable
   
   # Upload to Zenodo (requires an access token)
   zenodo, record = upload_publishable(
       "publish_dir",
       uploader="Your Name",
       affiliation="Your Institution",
       git_username="your-github-username"
   )
   ```

When uploading to Zenodo, the model is automatically tagged with `asteroid-models` to make it part of the Asteroid models community.

Sources: [tests/models/publish_test.py:18-56]()

## Consuming Pretrained Models

Asteroid makes it easy to use pretrained models from various sources:
- Hugging Face Model Hub
- Zenodo
- Direct URLs
- Local files

### Model Loading Architecture

```mermaid
classDiagram
    class BaseModel {
        +from_pretrained(pretrained_model_path_or_url)
        +load_state_dict(state_dict)
        +serialize()
    }
    
    class ConvTasNet {
        +from_pretrained(pretrained_model_path_or_url)
    }
    
    class DPRNNTasNet {
        +from_pretrained(pretrained_model_path_or_url)
    }
    
    class cached_download {
        +download_from_url(url)
        +download_from_hf_hub(model_id)
        +use_local_file(path)
    }
    
    BaseModel <|-- ConvTasNet
    BaseModel <|-- DPRNNTasNet
    BaseModel ..> cached_download : uses
```

Sources: [asteroid/utils/hub_utils.py:34-88](), [hubconf.py]()

### Loading Pretrained Models

There are two main ways to load pretrained models in Asteroid:

1. **Using the model's `from_pretrained` method**:
   ```python
   from asteroid.models import ConvTasNet
   
   # Load from Hugging Face Hub
   model = ConvTasNet.from_pretrained("julien-c/DPRNNTasNet-ks16_WHAM_sepclean")
   
   # Load from Zenodo (using model name in MODELS_URLS_HASHTABLE)
   model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM!_sepclean")
   
   # Load from direct URL
   model = ConvTasNet.from_pretrained("https://zenodo.org/record/3862942/files/model.pth")
   
   # Load from local file
   model = ConvTasNet.from_pretrained("local/path/to/model.pth")
   ```

2. **Using PyTorch Hub**:
   ```python
   import torch
   
   # Load without pretrained weights (specify model parameters)
   model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', n_src=2)
   
   # Load with pretrained weights
   model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                         'mpariente/ConvTasNet_WHAM!_sepclean')
   ```

Sources: [hubconf.py:33-57](), [asteroid/utils/hub_utils.py:34-88]()

## Model Identification and Resolution

When loading a pretrained model, Asteroid attempts to resolve the model identifier in the following order:

1. Check if it's a local file path
2. Check if it's a URL (starting with http:// or https://)
3. Check if it's a known model name in the `MODELS_URLS_HASHTABLE`
4. Try to find it on the Hugging Face Model Hub

```mermaid
flowchart TD
    A["cached_download(filename_or_url)"] --> B{"Is local file?"}
    B -->|Yes| C["Return local path"]
    B -->|No| D{"Is URL?"}
    D -->|Yes| E["Download from URL"]
    D -->|No| F{"In MODELS_URLS_HASHTABLE?"}
    F -->|Yes| G["Get URL from hashtable"]
    G --> E
    F -->|No| H["Try Hugging Face Hub"]
    H --> I{"Found on HF Hub?"}
    I -->|Yes| J["Download from HF Hub"]
    I -->|No| K["Error: Model not found"]
    E --> L["Cache and return path"]
    J --> C
```

Sources: [asteroid/utils/hub_utils.py:34-88]()

## Model Caching

Downloaded models are cached to avoid repeated downloads. The cache directory is determined by:

1. The environment variable `ASTEROID_CACHE` if set
2. Otherwise, defaults to `~/.cache/torch/asteroid`

This enables efficient reuse of pretrained models across different runs and projects.

Sources: [asteroid/utils/hub_utils.py:11-14](), [asteroid/utils/hub_utils.py:98-101]()

## Available Pretrained Models

Asteroid provides several ways to discover available pretrained models:

### Predefined Models

The `hub_utils.py` file contains a predefined list of models in the `MODELS_URLS_HASHTABLE` dictionary. These models are hosted on Zenodo and can be referenced by their identifiers.

```python
# Example models in MODELS_URLS_HASHTABLE
"mpariente/ConvTasNet_WHAM!_sepclean"
"mpariente/DPRNNTasNet_WHAM!_sepclean"
"Cosentino/ConvTasNet_LibriMix_sep_clean"
"r-sawata/XUMX_MUSDB18_music_separation"
```

Sources: [asteroid/utils/hub_utils.py:15-29]()

### Hugging Face Model Hub

You can list all models with the "asteroid" tag on the Hugging Face Model Hub:

```python
from asteroid.utils.hub_utils import model_list

# Get all models with "asteroid" tag (returns full metadata)
models = model_list()

# Get just the model identifiers
model_ids = model_list(name_only=True)
```

Sources: [asteroid/utils/hub_utils.py:104-115]()

## Integration with PyTorch Hub

Asteroid integrates with PyTorch Hub through the `hubconf.py` file at the root of the repository. This allows for easy loading of models directly through PyTorch's hub API:

```python
import torch

# List available models
available_models = torch.hub.list('asteroid-team/asteroid')

# Get help for a specific model
help_text = torch.hub.help('asteroid-team/asteroid', 'conv_tasnet')

# Load a model (without pretrained weights)
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', n_src=2)

# Load a model (with pretrained weights)
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                      'mpariente/ConvTasNet_WHAM!_sepclean')
```

All model architectures supported by Asteroid are available through PyTorch Hub, including:
- ConvTasNet
- DPRNNTasNet
- LSTMTasNet
- DPTNet
- SuDORMRFNet
- SuDORMRFImprovedNet
- DeMask

Sources: [hubconf.py]()

## Common Use Cases

### Example: Loading a Model for Inference

```python
# Option 1: Direct model loading
from asteroid.models import ConvTasNet
model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM!_sepclean")

# Option 2: PyTorch Hub
import torch
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                      'mpariente/ConvTasNet_WHAM!_sepclean')

# Use the model for inference
import torch
# Load your audio (example)
mixture = torch.randn(1, 16000)  # Assuming 1 second of audio at 16kHz
# Separate sources
sources = model(mixture)
# sources.shape = (1, n_src, 16000)
```

### Example: Publishing Your Own Model

```python
from asteroid.models import save_publishable, upload_publishable

# After training your model
# ...

# Prepare model configuration
model_conf = model.serialize()
model_conf.update(train_set.get_infos())

# Save the publishable package
save_publishable("publish_dir", model_conf, metrics=my_metrics, train_conf=training_config)

# Upload to Zenodo (requires ZENODO_ACCESS_TOKEN environment variable)
zenodo, record = upload_publishable(
    "publish_dir",
    uploader="Your Name",
    affiliation="Your Institution",
    git_username="your-github-username"
)

print(f"Model published to Zenodo with DOI: {record.json()['doi']}")
```

Sources: [tests/models/publish_test.py:18-56]()

---

# Page: Model Hub

# Model Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/utils/hub_utils.py](asteroid/utils/hub_utils.py)
- [tests/utils/hub_utils_test.py](tests/utils/hub_utils_test.py)

</details>



The Model Hub provides functionality to discover, download, and use pretrained audio source separation models in Asteroid. It integrates with both Zenodo and the Hugging Face Hub to provide access to a wide range of models with minimal code.

For information about publishing your own models to be accessible via the Model Hub, see [Publishing Tools](#8.2).

## Model Discovery and Download System

The Model Hub offers a unified interface for accessing models from multiple sources, with built-in caching to prevent redundant downloads.

```mermaid
flowchart TD
    A["cached_download(filename_or_url)"] --> B{"Is local file?"}
    B -->|"Yes"| C["Return file path"]
    B -->|"No"| D{"Is URL?"}
    D -->|"Yes"| E["Download from URL"]
    D -->|"No"| F{"In MODELS_URLS_HASHTABLE?"}
    F -->|"Yes"| G["Get URL from hashtable"]
    F -->|"No"| H["Try Hugging Face Hub"]
    H --> I{"Contains '@'?"}
    I -->|"Yes"| J["Split into model_id and revision"]
    I -->|"No"| K["Use as model_id, revision=None"]
    J --> L["hf_hub_download()"]
    K --> L
    G --> M["Download and cache"]
    E --> M
    L --> N["Return file path"]
    M --> N
```

Sources: [asteroid/utils/hub_utils.py:34-88]()

## Caching System

Downloaded models are automatically cached locally to improve performance when the same model is requested multiple times.

```mermaid
flowchart LR
    A["URL"] --> B["SHA-256 Hash"]
    B --> C["Cached Filename"]
    C --> D["ASTEROID_CACHE/hash"]
    D --> E["model.pth"]
    
    F["Environment Variable\nASTEROID_CACHE"] -.-> G["Cache Directory"]
    H["Default Path\n~/.cache/torch/asteroid"] -.-> G
    G --> D
```

Sources: [asteroid/utils/hub_utils.py:11-14](), [asteroid/utils/hub_utils.py:78-88](), [asteroid/utils/hub_utils.py:91-101]()

## Supported Models

Asteroid contains a predefined list of models hosted on Zenodo in the `MODELS_URLS_HASHTABLE`. These models can be accessed using their identifiers without needing to know the actual URL.

| Model Identifier | Description |
|------------------|-------------|
| mpariente/ConvTasNet_WHAM!_sepclean | ConvTasNet trained on WHAM! for clean source separation |
| mpariente/DPRNNTasNet_WHAM!_sepclean | DPRNNTasNet trained on WHAM! for clean source separation |
| mpariente/DPRNNTasNet(ks=16)_WHAM!_sepclean | DPRNNTasNet with kernel size 16 |
| Cosentino/ConvTasNet_LibriMix_sep_clean | ConvTasNet trained on LibriMix clean |
| popcornell/DeMask_Surgical_mask_speech_enhancement_v1 | Speech enhancement for surgical masks |
| r-sawata/XUMX_MUSDB18_music_separation | XUMX for music source separation |

Each model is also associated with its sample rate in the `SR_HASHTABLE`.

Sources: [asteroid/utils/hub_utils.py:15-31]()

## Hugging Face Hub Integration

In addition to the predefined models on Zenodo, Asteroid integrates with the Hugging Face Hub to provide access to a wider range of community-contributed models.

### Downloading from Hugging Face Hub

Models can be downloaded from the Hugging Face Hub using their model identifiers. You can also specify a particular revision (branch, tag, or commit) by appending `@revision` to the model identifier.

```python
# Download the latest version
model_path = hub_utils.cached_download("julien-c/DPRNNTasNet-ks16_WHAM_sepclean")

# Download a specific revision
model_path = hub_utils.cached_download("julien-c/DPRNNTasNet-ks16_WHAM_sepclean@8ab5ef18ef")
```

Sources: [asteroid/utils/hub_utils.py:60-76](), [tests/utils/hub_utils_test.py:22-39]()

### Listing Available Models

The `model_list()` function retrieves models from the Hugging Face Hub that have the 'asteroid' tag:

```python
# Get detailed information about all models
models = hub_utils.model_list()

# Get just the model identifiers
model_ids = hub_utils.model_list(name_only=True)
```

Sources: [asteroid/utils/hub_utils.py:104-115](), [tests/utils/hub_utils_test.py:42-44]()

## Integration with Asteroid Framework

The Model Hub is a core component of Asteroid's model sharing ecosystem. It connects with other framework components to enable seamless model loading.

```mermaid
graph TD
    A["User Code"] --> B["BaseModel.from_pretrained()"]
    B --> C["hub_utils.cached_download()"]
    C --> D["Local Model Path"]
    D --> E["torch.load()"]
    E --> F["Instantiated Model"]
    
    G["Model Registry"] --> B
    
    subgraph "External Sources"
        H["Hugging Face Hub"] --> C
        I["Zenodo"] --> C
        J["Local Files"] --> C
    end
```

The `hub_utils` module is typically used through Asteroid's model loading functions, particularly `BaseModel.from_pretrained()`, which loads a pretrained model from a specified source.

Sources: [asteroid/utils/hub_utils.py]()

## Usage Example

Here's a complete example of how to use the Model Hub to download and use a pretrained model:

```python
import torch
from asteroid.utils import hub_utils
from asteroid.models import BaseModel

# List available models
model_ids = hub_utils.model_list(name_only=True)
print(f"Available models: {model_ids[:5]}...")  # Show first 5 models

# Download a pretrained model
model_path = hub_utils.cached_download("mpariente/ConvTasNet_WHAM!_sepclean")

# Load the model
model = BaseModel.from_pretrained(model_path)

# Use the model for inference
waveform = torch.randn(1, 1, 16000)  # Example input
separated_sources = model(waveform)
```

This workflow allows users to quickly access state-of-the-art models for audio source separation without needing to train them from scratch.

Sources: [asteroid/utils/hub_utils.py](), [tests/utils/hub_utils_test.py]()

---

# Page: Publishing Tools

# Publishing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/test_model_consistency.yml](.github/workflows/test_model_consistency.yml)
- [.github/workflows/test_torch_hub.yml](.github/workflows/test_torch_hub.yml)
- [asteroid/data/dns_dataset.py](asteroid/data/dns_dataset.py)
- [asteroid/data/kinect_wsj.py](asteroid/data/kinect_wsj.py)
- [asteroid/data/librimix_dataset.py](asteroid/data/librimix_dataset.py)
- [asteroid/data/musdb18_dataset.py](asteroid/data/musdb18_dataset.py)
- [asteroid/data/wham_dataset.py](asteroid/data/wham_dataset.py)
- [asteroid/data/whamr_dataset.py](asteroid/data/whamr_dataset.py)
- [asteroid/models/publisher.py](asteroid/models/publisher.py)
- [asteroid/models/zenodo.py](asteroid/models/zenodo.py)
- [docs/source/_templates/theme_variables.jinja](docs/source/_templates/theme_variables.jinja)
- [egs/wham/DPTNet/utils/prepare_python_env.sh](egs/wham/DPTNet/utils/prepare_python_env.sh)
- [hubconf.py](hubconf.py)
- [tests/models/publish_test.py](tests/models/publish_test.py)
- [tests/version_consistency/dummy_test.py](tests/version_consistency/dummy_test.py)

</details>



This page documents the model publishing tools provided by Asteroid, which allow researchers to share their trained models with the community. These tools manage the process of packaging models with necessary metadata and uploading them to public repositories like Zenodo. For information about using published models from repositories, see [Model Hub](#8.1).

## Overview

Asteroid provides a streamlined workflow for publishing trained models with proper metadata, licensing, and attribution. The publishing tools handle packaging models with their configuration, training information, evaluation metrics, and dataset licenses. These published models can then be easily shared and reused by other researchers.

```mermaid
flowchart TD
    A["Trained Model"] --> B["save_publishable()"]
    C["Dataset Information"] --> B
    D["Evaluation Metrics"] --> B
    E["Training Configuration"] --> B
    
    B --> F["Publishable Model (.pth)"]
    F --> G["upload_publishable()"]
    H["User Credentials"] --> G
    
    G --> I["Zenodo API"]
    I --> J["Published Model"]
    
    style F fill:#f5f5f5,stroke:#333,stroke-width:2px
    style J fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [asteroid/models/publisher.py:20-60](), [asteroid/models/publisher.py:63-151]()

## Model Publishing Workflow

Publishing an Asteroid model follows this general workflow:

1. Train a model using one of Asteroid's datasets
2. Gather metadata about the model, dataset, and training configuration
3. Create a publishable model package using `save_publishable()`
4. Upload the model to Zenodo using `upload_publishable()`

```mermaid
sequenceDiagram
    participant User
    participant Publisher as "Publisher Module"
    participant Dataset as "Dataset Class"
    participant Zenodo as "Zenodo API"
    
    User->>Publisher: save_publishable(publish_dir, model_dict, metrics, train_conf)
    Publisher->>Publisher: Add recipe name and metadata
    Publisher->>Publisher: Save model to publish_dir/model.pth
    Publisher-->>User: Return updated model_dict
    
    User->>Publisher: upload_publishable(publish_dir, uploader, ...)
    Publisher->>Publisher: _populate_publishable()
    Publisher->>Publisher: Add license notice
    Publisher->>Zenodo: zenodo_upload()
    Zenodo->>Zenodo: Create new deposition
    Zenodo->>Zenodo: Upload metadata
    Zenodo->>Zenodo: Upload model file
    Zenodo-->>User: Return deposit URL/confirmation
```

Sources: [asteroid/models/publisher.py:20-60](), [asteroid/models/publisher.py:63-151](), [tests/models/publish_test.py:19-56]()

## Key Components

### Save Publishable

The `save_publishable()` function prepares a model for publication by packaging it with the necessary metadata:

```python
save_publishable(publish_dir, model_dict, metrics=None, train_conf=None, recipe=None)
```

Key parameters:
- `publish_dir`: Path to the publishing directory
- `model_dict`: Dictionary containing model arguments, state_dict, dataset, and licenses
- `metrics`: Evaluation metrics from model testing
- `train_conf`: Training configuration
- `recipe`: Name of the recipe used for training

This function ensures all required metadata is present and saves the publishable model to `publish_dir/model.pth`.

Sources: [asteroid/models/publisher.py:20-60]()

### Upload Publishable

The `upload_publishable()` function handles the actual upload to Zenodo:

```python
upload_publishable(publish_dir, uploader, affiliation=None, git_username=None, 
                  token=None, force_publish=False, use_sandbox=False)
```

Key parameters:
- `publish_dir`: Path to the publishing directory with a saved publishable model
- `uploader`: Full name of the uploader
- `affiliation`: Affiliation of the uploader
- `git_username`: GitHub username
- `token`: Zenodo access token
- `use_sandbox`: Whether to use Zenodo's sandbox for testing

This function loads the saved model, populates additional metadata, and uploads it to Zenodo.

Sources: [asteroid/models/publisher.py:63-151]()

### Zenodo API Interface

The `Zenodo` class provides a clean interface to Zenodo's REST API:

```mermaid
classDiagram
    class Zenodo {
        +zenodo_address
        +api_key
        +create_new_deposition(metadata)
        +change_metadata_in_deposition(dep_id, metadata)
        +upload_new_file_to_deposition(dep_id, file, name)
        +publish_deposition(dep_id)
        +get_deposition(dep_id)
        +remove_deposition(dep_id)
    }
```

This class manages:
- Creating new depositions (unpublished records)
- Uploading files and metadata
- Publishing or removing depositions

Sources: [asteroid/models/zenodo.py:7-167]()

## Dataset Information and Licensing

Each dataset in Asteroid implements a `get_infos()` method that returns important metadata, especially regarding licensing. This information is crucial for proper attribution when publishing models trained on these datasets.

```mermaid
flowchart LR
    A["BaseDataset"] -->|"implements"| B["get_infos()"]
    B -->|"returns"| C["dataset name"]
    B -->|"returns"| D["task type"]
    B -->|"returns"| E["licenses"]
    
    F["WhamDataset"] -->|"inherits"| A
    G["LibriMixDataset"] -->|"inherits"| A
    H["MUSDB18Dataset"] -->|"inherits"| A
    I["DNSDataset"] -->|"inherits"| A
```

Each dataset's `get_infos()` returns a dictionary containing:
- `dataset`: The name of the dataset
- `task`: The separation/enhancement task
- `licenses`: A list of license dictionaries with title, author, license details, etc.

This information is automatically incorporated into the model metadata when publishing.

Sources: [asteroid/data/wham_dataset.py:181-195](), [asteroid/data/librimix_dataset.py:215-229](), [asteroid/data/whamr_dataset.py:181-195](), [asteroid/data/musdb18_dataset.py:208-218](), [asteroid/data/dns_dataset.py:47-57]()

## Metadata Structure

Published models include comprehensive metadata to ensure proper attribution and reproducibility:

| Metadata Category | Description | Contents |
|-------------------|-------------|----------|
| Basic Information | Model and dataset identifiers | Model name, dataset name, task |
| Description | Formatted HTML description | Training details, configuration, results |
| Creator Information | Author details | Uploader name, affiliation |
| License Information | Licensing details | Dataset licenses, model license (CC-BY-SA-3.0) |
| Performance Metrics | Evaluation results | Performance metrics (excluding PESQ due to licensing) |
| Software Versions | Environment information | Versions of libraries used |

Sources: [asteroid/models/publisher.py:266-326]()

## License Generation

The framework automatically generates appropriate license notices based on the dataset licenses:

```mermaid
flowchart TD
    A["make_license_notice()"] --> B["Create attribution text"]
    B --> C["Add dataset licenses"]
    C --> D["Add model license"]
    D --> E["Return complete license notice"]
```

The generated notice includes:
- Model attribution
- Reference to original datasets and their licenses
- Clear statement that the model is licensed under CC-BY-SA-3.0

Sources: [asteroid/models/publisher.py:197-225]()

## Command-Line Usage

In addition to programmatic use, Asteroid provides a command-line interface for uploading models:

```
asteroid-upload <publish_dir> --uploader "Your name here"
```

This makes it easy to share models without writing additional code.

Sources: [asteroid/models/publisher.py:7-12]()

## Examples

Here's an example of how to publish a trained model:

```python
# Assume we have a trained model and dataset
train_set = WhamDataset("path/to/wham", task="sep_clean")
model = ConvTasNet(n_src=2, n_repeats=2, n_blocks=2, bn_chan=16, 
                  hid_chan=4, skip_chan=8, n_filters=32)

# Get model and dataset info
model_conf = model.serialize()
model_conf.update(train_set.get_infos())

# Save publishable model
save_publishable("publish_dir", model_conf, 
                metrics={"si_sdr": 12.5}, 
                train_conf={"optimizer": "adam", "lr": 0.001})

# Upload to Zenodo
upload_publishable("publish_dir",
                  uploader="Your Name",
                  affiliation="Your Institution")
```

Sources: [tests/models/publish_test.py:19-56]()

## Integration with Hugging Face Hub

While Zenodo is the primary platform for publishing complete models with detailed metadata, Asteroid also supports integration with Hugging Face Hub as shown in the PyTorch Hub configuration:

```python
# Loading from Hugging Face Hub
URL = "popcornell/DeMask_Surgical_mask_speech_enhancement_v1"
model = models.DeMask.from_pretrained(URL)
```

Sources: [hubconf.py:1-192]()

## Best Practices

When publishing models, follow these best practices:

1. **Complete Metadata**: Provide comprehensive details about training configuration and hyperparameters
2. **Thorough Evaluation**: Include multiple evaluation metrics to give users a complete picture of model performance
3. **Clear Attribution**: Ensure all dataset sources are properly attributed with correct licensing information
4. **Descriptive Naming**: Use clear naming conventions that indicate the model architecture, dataset, and task

Sources: [asteroid/models/publisher.py:20-60](), [asteroid/models/publisher.py:63-151]()

---

# Page: Example Recipes

# Example Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/fuss/baseline/run.sh](egs/fuss/baseline/run.sh)
- [egs/sms_wsj/CaCGMM/local/prepare_data.sh](egs/sms_wsj/CaCGMM/local/prepare_data.sh)
- [egs/sms_wsj/CaCGMM/run.sh](egs/sms_wsj/CaCGMM/run.sh)
- [egs/wham/ConvTasNet/run.sh](egs/wham/ConvTasNet/run.sh)
- [egs/wham/DPRNN/run.sh](egs/wham/DPRNN/run.sh)
- [egs/wham/DynamicMixing/run.sh](egs/wham/DynamicMixing/run.sh)
- [egs/wham/TwoStep/run.sh](egs/wham/TwoStep/run.sh)
- [egs/whamr/TasNet/run.sh](egs/whamr/TasNet/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json](egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md](egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt](egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh](egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py)
- [egs/wsj0-mix/DeepClustering/run.sh](egs/wsj0-mix/DeepClustering/run.sh)

</details>



This document provides an overview of the example recipes in Asteroid, explaining their purpose, structure, and how to use them. These recipes are self-contained implementations that reproduce results from key papers in audio source separation.

## Purpose of Asteroid Recipes

Asteroid recipes serve several important functions:

1. **Reproducibility**: They enable direct replication of published methods and results
2. **Educational**: They demonstrate how to use Asteroid's components effectively
3. **Benchmarking**: They provide standard implementations for fair comparisons
4. **Starting Points**: They can be adapted for new research projects

The recipes are organized in the `egs/` directory (short for "examples") and are grouped by dataset, with subdirectories for different model architectures implemented on that dataset.

## Recipe Structure and Workflow

### Recipe Directory Organization

```mermaid
graph TD
    A["egs/ (Example Recipes)"] --> B1["wham/"]
    A --> B2["whamr/"]
    A --> B3["wsj0-mix/"]
    A --> B4["wsj0-mix-var/"]
    A --> B5["librimix/"]
    A --> B6["Other Datasets"]
    
    B1 --> C1["ConvTasNet/"]
    B1 --> C2["DPRNN/"]
    B1 --> C3["TwoStep/"]
    
    B3 --> D1["DeepClustering/"]
    
    B4 --> E1["Multi-Decoder-DPRNN/"]
    
    C1 --> F1["run.sh"]
    C1 --> F2["train.py"]
    C1 --> F3["eval.py"]
    C1 --> F4["local/"]
    
    F4 --> G1["preprocess_wham.py"]
    F4 --> G2["Other utilities"]
```

Sources: [README.md:104-118]()

### Standard Recipe Components

Each recipe follows a common pattern:

1. **`run.sh`**: The main shell script that orchestrates the entire workflow
2. **`train.py`**: Python script for model training
3. **`eval.py`**: Python script for model evaluation
4. **`local/`**: Directory containing dataset-specific utilities
5. **Configuration files**: Parameters for the model and training process

### Recipe Workflow

```mermaid
flowchart TD
    A["Input Data Sources"] --> B["Stage 0: Data Preparation\nConvert to WAV format"]
    B --> C["Stage 1: Dataset Creation\nGenerate mixtures"]
    C --> D["Stage 2: Metadata Generation\nCreate JSON files"]
    D --> E["Stage 3: Model Training\ntrain.py"]
    E --> F["Stage 4: Model Evaluation\neval.py"]
    
    E --> G["Model Checkpoints"]
    G --> F
    G --> H["Model Publishing"]
    H --> I["Zenodo/HuggingFace Hub"]
    
    J["Configuration Parameters\n- task (sep_clean, sep_noisy)\n- sample_rate\n- batch_size\n- lr\n- model-specific params"] --> E
    
    K["run.sh Script"] --> |"Orchestrates"| B
    K --> |"Orchestrates"| C
    K --> |"Orchestrates"| D
    K --> |"Orchestrates"| E
    K --> |"Orchestrates"| F
    
    L["Command Line Options\n./run.sh --stage 3 --tag exp1"] --> K
```

Sources: [egs/wham/ConvTasNet/run.sh:64-128](), [egs/wham/DPRNN/run.sh:66-133]()

The `run.sh` script typically divides the workflow into stages:

- **Stage 0**: Convert data sources (e.g., sphere files) to WAV format
- **Stage 1**: Generate dataset mixtures (e.g., WHAM, WSJ0-mix)
- **Stage 2**: Create JSON metadata files with paths and durations
- **Stage 3**: Train the model
- **Stage 4**: Evaluate the model on test data

This staged approach allows users to start from any stage once previous stages have been completed.

## Recipe Configuration Parameters

Recipes are designed to be highly configurable through command-line arguments. Here are the main categories of parameters:

### Data Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `task` | Separation task | `sep_clean`, `sep_noisy`, `enh_single` |
| `sample_rate` | Audio sampling rate | `8000`, `16000` |
| `mode` | Data mode | `min`, `max` |

### Training Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `batch_size` | Training batch size | `8` |
| `num_workers` | DataLoader workers | `8` |
| `optimizer` | Optimization algorithm | `adam` |
| `lr` | Learning rate | `0.001` |
| `epochs` | Number of training epochs | `200` |
| `weight_decay` | L2 regularization strength | `0.00001` |

### Model-Specific Parameters

These vary by model architecture:

- **ConvTasNet**: `n_blocks`, `n_repeats`, `mask_nonlinear`
- **DPRNN**: `kernel_size`, `stride`, `chunk_size`, `hop_size`
- **TasNet**: `kernel_size`, `stride`, `n_layers`, `n_units`

Sources: [egs/wham/ConvTasNet/run.sh:26-50](), [egs/wham/DPRNN/run.sh:26-53](), [egs/whamr/TasNet/run.sh:26-52]()

## Running a Recipe

To use a recipe, follow these steps:

1. **Navigate to the recipe directory**:
   ```bash
   cd egs/{dataset}/{model}/
   ```

2. **Customize parameters** (optional):
   ```bash
   ./run.sh --stage 3 --tag my_experiment --lr 0.0005 --batch_size 16
   ```

3. **Run the recipe**:
   ```bash
   ./run.sh
   ```

Parameters can be customized via command-line arguments, which override the defaults defined in the script.

## Available Recipes

Asteroid includes recipes for various datasets and model architectures:

### WHAM Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wham/ConvTasNet]() | ConvTasNet | Clean/noisy source separation with time-domain convolutional network |
| [egs/wham/DPRNN]() | DPRNN | Clean/noisy source separation with dual-path recurrent network |
| [egs/wham/TwoStep]() | Two-Step | Separate optimization of filterbank and separator |
| [egs/wham/DynamicMixing]() | DPRNN | On-the-fly data augmentation with dynamic mixing |

### WHAMR Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/whamr/TasNet]() | TasNet | Reverberant source separation |

### WSJ0-mix Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wsj0-mix/DeepClustering]() | Deep Clustering | Embedding-based separation |

### Advanced Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wsj0-mix-var/Multi-Decoder-DPRNN]() | Multi-Decoder DPRNN | Variable number of speakers |
| [egs/fuss/baseline]() | Baseline models | FUSS dataset separation |
| [egs/sms_wsj/CaCGMM]() | Complex Angular Central Gaussian | Model-based spatial separation |

Sources: [README.md:105-120]()

## Recipe Relationship with Core Components

```mermaid
graph TD
    A["Example Recipes\negs/"] --> B["Recipe Components"]
    A --> C["Dataset-specific Implementation"]
    
    B --> B1["run.sh\nWorkflow orchestration"]
    B --> B2["train.py\nTraining code"]
    B --> B3["eval.py\nEvaluation code"]
    
    C --> C1["local/\nDataset utilities"]
    C --> C2["conf.yml\nModel configuration"]
    
    D["Asteroid Core Components"] --> D1["asteroid.models\nModel implementations"]
    D --> D2["asteroid.losses\nLoss functions"]
    D --> D3["asteroid.filterbanks\nTime-frequency transforms"]
    D --> D4["asteroid.masknn\nMask estimation networks"]
    
    B1 --> |"Calls"| B2
    B1 --> |"Calls"| B3
    B2 --> |"Uses"| D
    B3 --> |"Uses"| D
    C1 --> |"Feeds data to"| B2
    C2 --> |"Configures"| B2
```

Sources: [README.md:180-191]()

## Spotlight Recipe: Multi-Decoder DPRNN

The Multi-Decoder DPRNN recipe is a sophisticated example that handles source separation with a variable number of speakers.

### Architecture Overview

```mermaid
graph TD
    A["Audio Mixture\nVariable # Speakers"] --> B["Encoder\n(Time-domain to latent)"]
    B --> C["DPRNN_MultiStage\n(Shared processing)"]
    
    C --> D["Decoder_Select\nEstimates # of speakers"]
    C --> E1["2-Speaker Decoder"]
    C --> E2["3-Speaker Decoder"]
    C --> E3["4-Speaker Decoder"]
    C --> E4["5-Speaker Decoder"]
    
    D --> F["Selection Logic"]
    
    F --> |"Choose"| E1
    F --> |"Choose"| E2
    F --> |"Choose"| E3
    F --> |"Choose"| E4
    
    E1 --> G["Separated Sources\n(Time-domain signals)"]
    E2 --> G
    E3 --> G
    E4 --> G
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:47-117](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:1-10]()

This model extends the DPRNN architecture with:

1. **Multiple Decoder Heads**: Each decoder specializes in a specific number of speakers (2-5)
2. **Decoder Selection Network**: Estimates the number of speakers in the mixture
3. **Single-Pass Processing**: Processes the audio once, regardless of speaker count

Key features:
- 98.5% accuracy in speaker number classification
- Constant runtime regardless of the number of speakers
- Competitive separation quality compared to specialized models

### Using the Multi-Decoder DPRNN

```python
from model import MultiDecoderDPRNN
model = MultiDecoderDPRNN.from_pretrained("JunzheJosephZhu/MultiDecoderDPRNN")
separated_sources = model.separate(mixture)
```

For command-line separation:

```bash
python separate.py --wav_file path_to_mixture.wav
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py:1-29](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:12-30]()

## Creating Custom Recipes

To create a new recipe:

1. **Copy an existing recipe** as a starting point
2. **Modify the model architecture** in `train.py`
3. **Adjust the hyperparameters** in `run.sh`
4. **Update the data preprocessing** in `local/` if needed

For new datasets, you'll need to implement appropriate preprocessing scripts in the `local/` directory.

## Best Practices for Using Recipes

When working with Asteroid recipes:

1. **Use the stage parameter** to skip completed stages (e.g., `--stage 3` to start from training)
2. **Assign a meaningful tag** to identify your experiments (e.g., `--tag convtasnet_lr0.001`)
3. **Save configuration** for reproducibility
4. **Monitor training** with TensorBoard (enabled by default in recipes)
5. **Compare results** with published baselines

Sources: [README.md:160-175]()

---

# Page: WHAM Recipes

# WHAM Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/fuss/baseline/run.sh](egs/fuss/baseline/run.sh)
- [egs/kinect-wsj/DeepClustering/eval.py](egs/kinect-wsj/DeepClustering/eval.py)
- [egs/librimix/ConvTasNet/train.py](egs/librimix/ConvTasNet/train.py)
- [egs/sms_wsj/CaCGMM/local/prepare_data.sh](egs/sms_wsj/CaCGMM/local/prepare_data.sh)
- [egs/sms_wsj/CaCGMM/run.sh](egs/sms_wsj/CaCGMM/run.sh)
- [egs/wham/ConvTasNet/eval.py](egs/wham/ConvTasNet/eval.py)
- [egs/wham/ConvTasNet/run.sh](egs/wham/ConvTasNet/run.sh)
- [egs/wham/ConvTasNet/train.py](egs/wham/ConvTasNet/train.py)
- [egs/wham/DPRNN/eval.py](egs/wham/DPRNN/eval.py)
- [egs/wham/DPRNN/run.sh](egs/wham/DPRNN/run.sh)
- [egs/wham/DPRNN/train.py](egs/wham/DPRNN/train.py)
- [egs/wham/DPTNet/train.py](egs/wham/DPTNet/train.py)
- [egs/wham/DynamicMixing/eval.py](egs/wham/DynamicMixing/eval.py)
- [egs/wham/DynamicMixing/run.sh](egs/wham/DynamicMixing/run.sh)
- [egs/wham/DynamicMixing/train.py](egs/wham/DynamicMixing/train.py)
- [egs/wham/FilterbankDesign/train.py](egs/wham/FilterbankDesign/train.py)
- [egs/wham/TwoStep/eval.py](egs/wham/TwoStep/eval.py)
- [egs/wham/TwoStep/run.sh](egs/wham/TwoStep/run.sh)
- [egs/wham/TwoStep/train.py](egs/wham/TwoStep/train.py)
- [egs/whamr/TasNet/eval.py](egs/whamr/TasNet/eval.py)
- [egs/whamr/TasNet/run.sh](egs/whamr/TasNet/run.sh)
- [egs/whamr/TasNet/train.py](egs/whamr/TasNet/train.py)
- [egs/wsj0-mix/DeepClustering/eval.py](egs/wsj0-mix/DeepClustering/eval.py)
- [egs/wsj0-mix/DeepClustering/run.sh](egs/wsj0-mix/DeepClustering/run.sh)

</details>



This page provides technical documentation for the WHAM (WSJ0 Hi-res Additional Microphone) recipes in the Asteroid audio source separation framework. These recipes provide a complete pipeline for training and evaluating audio source separation models on the WHAM dataset, which is derived from the Wall Street Journal (WSJ0) corpus with additional mixing configurations.

## Overview of WHAM Recipes

The WHAM recipes in Asteroid offer complete implementations for training and evaluating various source separation models. Each recipe includes scripts for dataset preparation, model training, and evaluation using consistent interfaces and metrics.

### Recipe Workflow Structure

```mermaid
flowchart TD
    A["run.sh: Main Control Script"] --> B["Stage 0: Convert sphere files to wav"]
    B --> C["Stage 1: Generate WHAM dataset"]
    C --> D["Stage 2: Generate JSON metadata"]
    D --> E["Stage 3: Training"]
    E --> F["Stage 4: Evaluation"]
    
    E --> G["train.py"]
    F --> H["eval.py"]
    
    I["conf.yml"] --> G
    I --> H
    
    J["Data Storage/Directory Setup"]:::setup --> A
    
    subgraph "Setup Configuration":::setup
    J
    end
    
    classDef setup fill:#f5f5f5,stroke:#333
```

Sources: [egs/wham/ConvTasNet/run.sh:64-128](), [egs/wham/DPRNN/run.sh:66-133]()

### Available Models and Recipe Directories

WHAM recipes in Asteroid include implementations for several state-of-the-art separation models:

| Model | Description | Directory |
|-------|-------------|-----------|
| ConvTasNet | Fully convolutional time-domain audio separation network | egs/wham/ConvTasNet/ |
| DPRNNTasNet | Dual-path RNN-based separation network | egs/wham/DPRNN/ |
| DPTNet | Dual-path transformer network | egs/wham/DPTNet/ |
| TwoStep | Two-stage approach with separate filterbank and separator training | egs/wham/TwoStep/ |
| FilterbankDesign | Experiments with learnable filterbanks | egs/wham/FilterbankDesign/ |
| DynamicMixing | DPRNN with dynamic mixing data augmentation | egs/wham/DynamicMixing/ |

Sources: [egs/wham/ConvTasNet/run.sh](), [egs/wham/DPRNN/run.sh](), [egs/wham/TwoStep/run.sh](), [egs/wham/DynamicMixing/run.sh]()

## Recipe Components

### Data Flow and Training Process

```mermaid
flowchart LR
    A["WhamDataset"] --> B["DataLoader"]
    B --> C["System (PyTorch Lightning)"]
    C --> D["Model"]
    D --> E["PITLossWrapper"]
    E --> F["pairwise_neg_sisdr Loss"]
    
    C --> G["Optimizer"]
    C --> H["Scheduler"]
    
    I["conf.yml / Command-line args"] --> J["train.py"]
    J --> C
    
    C -.-> K["ModelCheckpoint"]
    C -.-> L["EarlyStopping"]
    
    M["Lightning Trainer"] --> C
```

Sources: [egs/wham/ConvTasNet/train.py:28-107](), [egs/wham/DPRNN/train.py:27-105]()

### Evaluation Process

```mermaid
flowchart TD
    A["eval.py"] --> B["Load best model"]
    B --> C["Create WhamDataset for test set"]
    C --> D["Process test mixtures"]
    D --> E["Apply PIT reordering"]
    E --> F["Compute metrics"]
    F --> G["Save audio examples"]
    F --> H["Compute & save summary metrics"]
    
    I["exp_dir/best_model.pth"] --> B
    J["test_dir/metadata.json"] --> C
```

Sources: [egs/wham/ConvTasNet/eval.py:42-126](), [egs/wham/DPRNN/eval.py:41-123]()

## Dataset and Tasks

The WHAM dataset supports various source separation tasks that can be specified in the recipe:

| Task | Description |
|------|-------------|
| sep_clean | Clean source separation (no noise) |
| sep_noisy | Source separation with additive noise |
| enh_single | Single-channel speech enhancement |
| enh_both | Both speech enhancement and separation |

Sources: [egs/wham/ConvTasNet/run.sh:33](), [egs/wham/DPRNN/run.sh:33]()

## Using WHAM Recipes

### Directory Structure

Each WHAM recipe follows a consistent directory structure:

```
egs/wham/[ModelName]/
├── run.sh              # Main control script
├── train.py            # Training script
├── eval.py             # Evaluation script
├── local/
│   ├── conf.yml        # Default configuration
│   ├── preprocess_wham.py  # Data preprocessing script
│   └── ...             # Other helper scripts
└── utils/              # Utility scripts (shared across recipes)
```

### Running a Recipe

The typical way to use a WHAM recipe is through the `run.sh` script:

```bash
cd egs/wham/ConvTasNet/
./run.sh --stage 3 --tag my_experiment --task sep_clean --id 0,1
```

Key parameters for `run.sh`:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| --stage | Starting stage (0-4) | 0 | --stage 3 |
| --tag | Experiment tag for output directory | UUID | --tag convtasnet_test |
| --task | Separation task | sep_clean | --task sep_noisy |
| --sample_rate | Audio sample rate | 8000 | --sample_rate 16000 |
| --mode | Data mode (min/max) | min | --mode max |
| --id | GPU IDs to use | CUDA_VISIBLE_DEVICES | --id 0,1 |

Sources: [egs/wham/ConvTasNet/run.sh:27-62](), [egs/wham/DPRNN/run.sh:27-53]()

### Training Components

The training process (`train.py`) uses these key components:

1. **WhamDataset**: Loads and processes WHAM data
2. **Model**: Separation model architecture (ConvTasNet, DPRNNTasNet, etc.)
3. **System**: PyTorch Lightning module that encapsulates training logic
4. **PITLossWrapper**: Handles permutation invariance in source separation
5. **Lightning Trainer**: Manages the training loop, checkpointing, etc.

Sources: [egs/wham/ConvTasNet/train.py:28-107](), [egs/wham/DPRNN/train.py:27-105]()

### Model Architecture Hierarchy

```mermaid
classDiagram
    BaseModel <|-- BaseEncoderMaskerDecoder
    BaseEncoderMaskerDecoder <|-- ConvTasNet
    BaseEncoderMaskerDecoder <|-- DPRNNTasNet
    BaseEncoderMaskerDecoder <|-- DPTNet
    
    class BaseModel {
        +forward()
        +separate()
        +serialize()
    }
    
    class BaseEncoderMaskerDecoder {
        +encoder
        +masker
        +decoder
        +forward()
    }
    
    class ConvTasNet {
        +n_blocks
        +n_repeats
        +mask_nonlinear
    }
    
    class DPRNNTasNet {
        +chunk_size
        +hop_size
        +bidirectional
    }
    
    class DPTNet {
        +n_layers
        +n_heads
    }
```

Sources: [egs/wham/ConvTasNet/train.py:60-62](), [egs/wham/DPRNN/train.py:59-61]()

## Model Training Flow

The training flow in WHAM recipes follows this process:

```mermaid
sequenceDiagram
    participant R as run.sh
    participant T as train.py
    participant D as WhamDataset
    participant M as Model
    participant S as System
    participant P as PyTorch Lightning
    
    R->>T: Execute with parameters
    T->>D: Create train/val datasets
    T->>M: Initialize model architecture
    T->>S: Create System(model, loss, optimizer)
    T->>P: Initialize Trainer
    P->>S: fit()
    loop each epoch
        S->>D: Get batch
        S->>M: Forward pass
        S->>S: Compute loss
        S->>S: Backward pass
        S->>S: Update parameters
    end
    P->>T: Return best model
    T->>R: Save model and metadata
```

Sources: [egs/wham/ConvTasNet/train.py:28-118](), [egs/wham/DPRNN/train.py:27-117]()

## Configuration

Each recipe includes a default configuration file (`local/conf.yml`) that defines model architecture, training parameters, and data processing options. These settings can be overridden through command-line arguments to `run.sh`.

Key configuration sections:

| Section | Description |
|---------|-------------|
| data | Dataset configuration (paths, sample rate, etc.) |
| filterbank | Encoder/decoder filterbank parameters |
| masknet | Masker network architecture parameters |
| optim | Optimizer settings |
| training | Training parameters (batch size, epochs, etc.) |

Sources: [egs/wham/ConvTasNet/train.py:125-142](), [egs/wham/DPRNN/train.py:128-139]()

## Metrics and Evaluation

The evaluation script (`eval.py`) computes these metrics:

| Metric | Description |
|--------|-------------|
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio |
| SDR | Signal-to-Distortion Ratio |
| SIR | Signal-to-Interference Ratio |
| SAR | Signal-to-Artifacts Ratio |
| STOI | Short-Time Objective Intelligibility |

Sources: [egs/wham/ConvTasNet/eval.py:39](), [egs/wham/DPRNN/eval.py:38]()

## Common Run Script Parameters

The `run.sh` script includes parameters for all stages of the separation process:

### Storage Parameters
- `storage_dir`: Main storage directory for data
- `sphere_dir`: Directory containing WSJ0 sphere files
- `wsj0_wav_dir`: Directory containing WSJ0 WAV files
- `wham_wav_dir`: Directory for WHAM mixtures

### Data Parameters
- `task`: Separation task (sep_clean, sep_noisy, etc.)
- `sample_rate`: Audio sample rate (8000 or 16000)
- `mode`: Data mode (min or max)

### Training Parameters
- `batch_size`: Batch size for training
- `num_workers`: Number of data loading workers
- `lr`: Learning rate
- `epochs`: Number of training epochs

### Model-specific Parameters
- ConvTasNet: `n_blocks`, `n_repeats`, `mask_nonlinear`
- DPRNN: `kernel_size`, `stride`, `chunk_size`, `hop_size`

Sources: [egs/wham/ConvTasNet/run.sh:7-113](), [egs/wham/DPRNN/run.sh:7-118]()

## Recipe Output Directory Structure

After running a recipe, the experiment directory contains these files and directories:

```
exp/train_[model]_[tag]/
├── best_model.pth         # Best model weights
├── conf.yml               # Configuration used
├── checkpoints/           # Training checkpoints
├── examples/              # Audio examples (mix, sources, estimates)
├── all_metrics.csv        # Detailed metrics for each test utterance
├── final_metrics.json     # Summary metrics
├── train.log              # Training log
└── eval.log               # Evaluation log
```

Sources: [egs/wham/ConvTasNet/train.py:118-119](), [egs/wham/ConvTasNet/eval.py:101-117]()

## Related Recipes

For information on other dataset recipes in Asteroid:
- LibriMix recipes: See page covering LibriMix implementation
- WSJ0-Mix recipes: See page covering WSJ0-Mix implementation
- WHAMR recipes: See page covering WHAMR implementation

For information on specific models:
- ConvTasNet: See page covering ConvTasNet implementation details
- DPRNNTasNet: See page covering DPRNN implementation details

Sources: [egs/wham/ConvTasNet](), [egs/wham/DPRNN](), [egs/whamr/TasNet]()

---

# Page: MultiDecoderDPRNN

# MultiDecoderDPRNN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json](egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md](egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt](egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh](egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py)

</details>



MultiDecoderDPRNN is a model designed for audio source separation with an unknown number of speakers. It extends the Dual-Path Recurrent Neural Network (DPRNN) architecture to handle a variable number of speakers using multiple decoder heads and a selector network. The model achieves high accuracy in speaker number estimation while maintaining competitive separation quality compared to specialized models trained for specific speaker counts.

## Overview and Purpose

The MultiDecoderDPRNN architecture addresses a significant limitation in traditional source separation models, which typically assume a fixed number of sources. In real-world applications, the number of speakers is often unknown beforehand. This model solves this problem by:

1. Using multiple output heads (decoders), each specialized for a specific number of speakers
2. Implementing a selector network that determines which decoder to use based on the estimated number of speakers
3. Providing constant runtime complexity regardless of the number of speakers

The model was introduced in the paper "Multi-Decoder DPRNN: Source Separation for Variable Number of Speakers" by Junzhe Zhu, Raymond A. Yeh, and Mark Hasegawa-Johnson.

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:1-7](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:1-12]()

## System Architecture

### High-Level Design

The MultiDecoderDPRNN model follows the encoder-masker-decoder pattern common in source separation models, with the added capability of handling variable numbers of speakers through its multi-decoder approach.

```mermaid
flowchart TD
    A["Input Audio Mixture"] --> B["Encoder (Filterbank)"]
    B --> C["Time-Frequency Representation"]
    C --> D["DPRNN Masker Network"]
    D --> E["Decoder Selector"]
    
    E --> F["Speaker Count Estimation"]
    E --> G["Decoder Selection"]
    
    G --> H1["Decoder (2 Speakers)"]
    G --> H2["Decoder (3 Speakers)"]
    G --> H3["Decoder (4 Speakers)"]
    G --> H4["Decoder (5 Speakers)"]
    
    H1 --> I["Separated Sources"]
    H2 --> I
    H3 --> I
    H4 --> I
    
    subgraph "MultiDecoderDPRNN"
        B
        D
        E
        G
        H1
        H2
        H3
        H4
    end
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:47-169]()

### Component Interaction and Data Flow

The following diagram illustrates how data flows through the MultiDecoderDPRNN system during inference:

```mermaid
sequenceDiagram
    participant Input as "Audio Mixture"
    participant Encoder as "Encoder"
    participant DPRNN as "DPRNN_MultiStage"
    participant Selector as "Decoder_Select"
    participant Decoder as "SingleDecoder (Selected)"
    participant Output as "Separated Sources"
    
    Input->>Encoder: Raw waveform
    Encoder->>DPRNN: Time-frequency representation
    DPRNN->>Selector: Multi-stage mask embeddings
    Selector->>Selector: Estimate number of speakers
    Selector->>Decoder: Select appropriate decoder
    DPRNN->>Decoder: Mask embeddings
    Encoder->>Decoder: Time-frequency representation
    Decoder->>Output: Generate separated waveforms
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:149-169](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:415-453]()

## Core Components

### MultiDecoderDPRNN Class

The main model class `MultiDecoderDPRNN` inherits from Asteroid's `BaseModel` and integrates three key components:

1. **Encoder**: Transforms the input audio into a time-frequency representation
2. **DPRNN masker**: Creates mask embeddings for source separation
3. **Decoder selector**: Chooses which decoder to use based on the estimated number of speakers

Key methods:
- `forward()`: Processes audio input during training and validation
- `forward_wav()`: Processes audio for inference, handling long sequences with overlapping chunks
- `separate()`: The inference API method inherited from `BaseModel`

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:47-212]()

### DPRNN_MultiStage

The `DPRNN_MultiStage` class implements the mask generation component using a series of DPRNN blocks:

```mermaid
flowchart LR
    A["Input (mixture_w)"] --> B["Bottleneck"]
    B --> C["Unfold (chunk)"]
    C --> D["DPRNN Block 1"]
    D --> E["DPRNN Block 2"]
    E --> F{...}
    F --> G["DPRNN Block n"]
    G --> H["Multi-stage Outputs"]
    
    subgraph "DPRNN Block"
        I["Intra-Chunk RNN"]
        J["Inter-Chunk RNN"]
        I --> J
    end
    
    style H stroke-dasharray: 5 5
```

This component:
- Takes the encoder output and processes it through a bottleneck
- Divides the sequence into chunks
- Processes chunks through multiple DPRNN blocks
- Returns outputs from all stages for multi-stage supervision during training

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:215-291]()

### Decoder Selection System

The decoder selection consists of two main classes:

1. **Decoder_Select**: Determines the number of speakers and selects the appropriate decoder
2. **SingleDecoder**: Implements a decoder for a specific number of speakers

```mermaid
flowchart TD
    A["DPRNN Output"] --> B["Selector Network"]
    B --> C["Number of Speakers Estimate"]
    
    A --> D["Multiple Decoders"]
    D --> D1["SingleDecoder (2 spk)"]
    D --> D2["SingleDecoder (3 spk)"]
    D --> D3["SingleDecoder (4 spk)"]
    D --> D4["SingleDecoder (5 spk)"]
    
    C --> E["Select Appropriate Decoder"]
    E --> D1
    E --> D2
    E --> D3
    E --> D4
    
    D1 --> F["Output Sources"]
    D2 --> F
    D3 --> F
    D4 --> F
```

The `Decoder_Select` class:
- Contains a collection of `SingleDecoder` instances for different speaker counts
- Includes a selector network that estimates the number of speakers
- Can use either the estimated number of speakers or ground truth during training

The `SingleDecoder` class:
- Processes the mask embeddings to generate separation masks
- Applies the masks to the time-frequency representation
- Reconstructs separated audio waveforms using a transposed convolution

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:294-453]()

## Implementation Details

### Model Configuration

The MultiDecoderDPRNN model can be configured with various parameters to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| n_srcs | List of possible speaker counts | [2, 3, 4, 5] |
| bn_chan | Number of channels after bottleneck | 128 |
| hid_size | Number of neurons in RNN cell state | 128 |
| chunk_size | Window size for overlap-add processing | 100 |
| hop_size | Hop size for overlap-add | chunk_size // 2 |
| n_repeats | Number of DPRNN block repeats | 6 |
| mask_act | Activation function for mask generation | "sigmoid" |
| kernel_size | Length of the filters | 16 |
| n_filters | Number of filters | 64 |
| stride | Stride of convolution | 8 |

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:81-101]()

### Forward Pass Operation

During the forward pass, the model:

1. Encodes the input waveform into a time-frequency representation
2. Processes this representation through the DPRNN masker to get mask embeddings
3. Uses the decoder selector to determine the number of speakers and select a decoder
4. Applies the appropriate decoder to generate separated sources

During training, the decoder selection can be guided by ground truth speaker counts, while during inference, it relies on the selector network's estimation.

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:149-161]()

### Processing Long Sequences

For processing long audio files during inference, the model uses an overlap-add approach with the `forward_wav()` method:

1. The input audio is divided into overlapping chunks
2. Each chunk is processed independently
3. The permutation-invariant training (PIT) approach is used to align the outputs from consecutive chunks
4. Overlapping regions are crossfaded to produce smooth transitions

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:163-212]()

## Usage

### Model Instantiation

To create a MultiDecoderDPRNN instance:

```python
from model import MultiDecoderDPRNN

# Create a model that can handle 2-5 speakers
model = MultiDecoderDPRNN(
    n_srcs=[2, 3, 4, 5],
    bn_chan=128,
    hid_size=128,
    n_filters=64
)
```

Alternatively, load a pretrained model:

```python
model = MultiDecoderDPRNN.from_pretrained("JunzheJosephZhu/MultiDecoderDPRNN")
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py:18](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:25-29]()

### Training

Training the model involves:

1. Preparing WSJ0-mix datasets with variable numbers of speakers
2. Running the training script with appropriate configuration
3. Using a custom loss function that combines separation quality with speaker count accuracy

```bash
# Run the training script
python train.py \
    --train_dir $train_dir \
    --valid_dir $valid_dir \
    --sample_rate 8000 \
    --optimizer adam \
    --lr 0.001 \
    --epochs 200 \
    --batch_size 2 \
    --lambda 0.05
```

The `lambda` parameter controls the balance between separation quality and speaker count accuracy in the loss function.

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh:112-130]()

### Inference

For inference on audio mixtures:

```python
# Load the model
model = MultiDecoderDPRNN.from_pretrained("JunzheJosephZhu/MultiDecoderDPRNN").eval()

# Load audio mixture
mixture, sample_rate = torchaudio.load("mixture.wav")

# Separate sources
sources = model.separate(mixture)
```

The model automatically:
1. Estimates the number of speakers in the mixture
2. Selects the appropriate decoder
3. Returns the separated sources as a tensor

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py:16-24]()

## Evaluation and Performance

### Metrics

The model is evaluated using two primary metrics:

1. **Counting Accuracy**: The accuracy in estimating the correct number of speakers
2. **P-Si-SNR (Penalized Scale-Invariant Signal-to-Noise Ratio)**: Measures separation quality while accounting for incorrect speaker count estimation

The evaluation script computes these metrics across the test set and saves example separations for auditory inspection.

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py:106-108](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py:142-147]()

### Reported Results

According to the paper, the MultiDecoderDPRNN model achieves:

- 98.5% accuracy in speaker number classification
- Competitive separation quality compared to models trained for specific speaker counts
- Constant runtime regardless of the number of speakers

The confusion matrix from the original paper shows excellent performance in speaker counting:

| True/Pred | 2 | 3 | 4 | 5 |
|-----------|---|---|---|---|
| 2 | 2998 | 17 | 1 | 0 |
| 3 | 2 | 2977 | 27 | 0 |
| 4 | 0 | 6 | 2928 | 80 |
| 5 | 0 | 0 | 44 | 2920 |

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:2-4](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:58-64]()

## Conclusion

MultiDecoderDPRNN provides a practical solution for source separation with an unknown number of speakers by combining multiple specialized decoders with a selector network. Its key innovation is the ability to accurately determine the number of speakers while maintaining high separation quality, all with a single model that works for various speaker counts.

For more information about the broader Asteroid framework, see [Core Architecture](#2) and [Model Implementations](#2.2).

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/rebase.yml](.github/workflows/rebase.yml)
- [.github/workflows/test_asteroid_package.yml](.github/workflows/test_asteroid_package.yml)
- [.github/workflows/test_docs.yml](.github/workflows/test_docs.yml)
- [.github/workflows/test_formatting.yml](.github/workflows/test_formatting.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [asteroid/models/README.md](asteroid/models/README.md)
- [asteroid/scripts/__init__.py](asteroid/scripts/__init__.py)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This page provides a comprehensive overview of the development tools, processes, and resources for the Asteroid project. It covers the testing framework, continuous integration and deployment (CI/CD) pipelines, documentation system, and coding standards. For information about using Asteroid for audio source separation, see [Getting Started](#1.2).

## Development Environment Setup

Before contributing to Asteroid, you'll need to set up your development environment. This involves installing the necessary dependencies and configuring your local repository.

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Environment"]
    
    subgraph "Install Dependencies"
        B1["pip install -r requirements/dev.txt"]
        B2["Install libsndfile"]
    end
    
    C --> D["Ready for Development"]
```

### Dependencies

Asteroid has different sets of requirements for various development aspects:

| Purpose | Requirement File | Description |
|---------|------------------|-------------|
| Development | `requirements/dev.txt` | Tools for development, testing and linting |
| Documentation | `requirements/docs.txt` | Dependencies for building docs |
| Core Requirements | `requirements.txt` | Minimal dependencies for using Asteroid |

Additionally, you'll need to install `libsndfile` for audio file handling:
- **Ubuntu/Debian**: `sudo apt install libsndfile1-dev libsndfile1`
- **macOS**: `brew install libsndfile`

Sources: [.github/workflows/test_asteroid_package.yml:25-28](), [.github/workflows/test_docs.yml:31-36]()

## Testing Framework

Asteroid uses pytest for unit testing. The testing infrastructure is designed to ensure code quality and prevent regressions.

```mermaid
flowchart TD
    A["Test Suite"] --> B["Unit Tests"]
    A --> C["Model Tests"]
    A --> D["CLI Tests"]
    
    B --> B1["Core Components Tests"]
    B --> B2["Audio Processing Tests"]
    B --> B3["Model Architecture Tests"]
    
    C --> C1["Model Publishing Tests"]
    
    D --> D1["Command Line Interface Tests"]
    
    E["Coverage Reporting"] --> F["codecov.io"]
```

### Running Tests

To run the complete test suite locally:

```bash
# Run unit tests
pytest tests --ignore tests/models/publish_test.py

# Run CLI tests
./tests/cli_test.sh

# Run model publishing tests (requires API tokens)
pytest tests/models/publish_test.py
```

### Test Coverage

Asteroid monitors test coverage using the `coverage` tool, which generates reports showing how much of the codebase is covered by tests. Coverage reports are uploaded to Codecov after CI runs.

Sources: [.github/workflows/test_asteroid_package.yml:48-70]()

## Continuous Integration and Deployment

Asteroid uses GitHub Actions for CI/CD. The workflows ensure that code quality is maintained throughout the development process.

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["CI Workflow"]
    A --> C["Documentation Workflow"]
    A --> D["Linting Workflow"]
    A --> E["Automation Workflows"]
    
    B --> B1["Run Tests"]
    B --> B2["Coverage Reporting"]
    
    C --> C1["Build Documentation"]
    C --> C2["Deploy to GitHub Pages"]
    
    D --> D1["Black Code Formatting Check"]
    D --> D2["Flake8 Linting"]
    
    E --> E1["Automated Rebase"]
    E --> E2["Automated Linting"]
    
    B1 --> F["Python Matrix Tests"]
    F --> F1["Python 3.8"]
    F --> F2["PyTorch 1.8.0"]
    F --> F3["PyTorch Nightly"]
```

### CI Workflow

The main CI workflow runs on push events and pull requests, testing the codebase with different Python and PyTorch versions.

Key components:
- Unit tests execution
- Model publishing tests
- CLI tests
- Coverage reporting

### Documentation Workflow

Documentation is built and deployed using a dedicated workflow that runs on pushes to the master branch.

### Linting and Formatting

Code quality is enforced through automated linting and formatting checks:
- Black is used for code formatting
- Flake8 is used for linting

### Automation Workflows

Asteroid includes automation workflows triggered by comments on pull requests:
- `/lint` - Automatically formats code with Black
- `/rebase` - Automatically rebases a pull request

Sources: [.github/workflows/test_asteroid_package.yml:1-77](), [.github/workflows/test_docs.yml:1-80](), [.github/workflows/lint.yml:1-30](), [.github/workflows/test_formatting.yml:1-26](), [.github/workflows/rebase.yml:1-21]()

## Code Style and Standards

Asteroid follows specific coding standards to maintain consistency throughout the codebase.

```mermaid
flowchart LR
    A["Code Standards"] --> B["Black Formatting"]
    A --> C["Flake8 Linting"]
    A --> D["Code Organization"]
    
    B --> B1["pyproject.toml Configuration"]
    C --> C1[".flake8 Configuration"]
    
    D --> D1["Modular Architecture"]
    D --> D2["Logical File Structure"]
```

### Code Formatting

Black is the formatter of choice with specific configuration in `pyproject.toml`:
- Line length: 119 characters
- Target directories: `asteroid`, `tests`, `egs`

### Linting Rules

Flake8 is used with custom configuration:
- Critical rules (`F6`, `F7`, `F82`, `F52`) cause CI failure
- Other rules are warnings only

Sources: [.github/workflows/test_formatting.yml:16-25](), [.github/workflows/lint.yml:21-23]()

## Documentation System

Asteroid uses Sphinx for documentation generation with a custom theme. The documentation includes API references, guides, and examples.

```mermaid
flowchart TD
    A["Documentation System"] --> B["Sphinx"]
    A --> C["Source Files"]
    A --> D["Build Process"]
    A --> E["Deployment"]
    
    B --> B1["asteroid_sphinx_theme"]
    B --> B2["Extensions"]
    
    C --> C1["RST Files"]
    C --> C2["Markdown Files"]
    C --> C3["Jupyter Notebooks"]
    C --> C4["API Documentation"]
    
    D --> D1["make html"]
    
    E --> E1["GitHub Pages"]
    
    C4 --> F["sphinx-apidoc"]
```

### Documentation Structure

Documentation is organized in the `docs/` directory:
- `source/` - Documentation source files
- `build/` - Generated documentation
- `Makefile` - Build commands
- `source/conf.py` - Sphinx configuration

### Building Documentation

To build documentation locally:

```bash
cd docs
make html
```

The built documentation will be available in `docs/build/html/`.

### API Documentation

API documentation is generated automatically from docstrings in the source code using `sphinx-apidoc`. The configuration in `conf.py` sets up auto-generation of API docs.

### Documentation Extensions

Asteroid's documentation system uses several Sphinx extensions:
- `sphinx.ext.autodoc` - API documentation generation
- `sphinx.ext.napoleon` - Google-style docstring support
- `sphinx.ext.linkcode` - Links to source code on GitHub
- `m2r2` - Markdown support
- `nbsphinx` - Jupyter Notebook support

Sources: [docs/source/conf.py:1-419](), [docs/Makefile:1-24](), [docs/make.bat:1-35](), [.github/workflows/test_docs.yml:47-52]()

## Contributing to Asteroid

The Asteroid project welcomes contributions following the defined development workflow.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
    
    C --> C1["Implement Feature/Fix"]
    C --> C2["Update Documentation"]
    C --> C3["Add Tests"]
    
    D --> D1["pytest"]
    D --> D2["Black Formatting"]
    D --> D3["Flake8 Linting"]
```

### Contribution Process

1. Fork the repository
2. Create a new branch for your feature/fix
3. Implement changes with appropriate tests and documentation
4. Ensure all tests pass and code is properly formatted
5. Submit a pull request
6. Address any review comments

### Model Publishing

If you're contributing a new model, follow the guidelines in [Model Sharing](#8) for publishing models to Zenodo and Hugging Face.

Sources: [asteroid/models/README.md:1-7]()

## License

Asteroid is licensed under the MIT License, which allows for free use, modification, and distribution of the code.

Sources: [LICENSE:1-22]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/rebase.yml](.github/workflows/rebase.yml)
- [.github/workflows/test_asteroid_package.yml](.github/workflows/test_asteroid_package.yml)
- [.github/workflows/test_docs.yml](.github/workflows/test_docs.yml)
- [.github/workflows/test_formatting.yml](.github/workflows/test_formatting.yml)

</details>



This document provides a comprehensive overview of the testing framework within the Asteroid project. It covers the automated testing processes, continuous integration workflows, code quality checks, and guidelines for developers to write and run tests. For information about continuous integration and deployment, see [CI/CD](#10.2).

## Testing Architecture Overview

Asteroid employs a comprehensive testing strategy that includes unit tests, integration tests, and code quality checks. The testing architecture is designed to ensure the reliability and stability of the codebase through automated processes.

```mermaid
flowchart TD
    A["Testing in Asteroid"] --> B["Unit & Integration Tests"]
    A --> C["Documentation Tests"]
    A --> D["Code Quality Checks"]
    A --> E["Coverage Reporting"]
    
    B --> B1["Source Code Tests"]
    B --> B2["Model-sharing Tests"]
    B --> B3["CLI Tests"]
    
    C --> C1["Sphinx Build Tests"]
    C --> C2["Doc Formatting Checks"]
    
    D --> D1["Black Formatting"]
    D --> D2["Flake8 Linting"]
    
    E --> E1["Coverage Analysis"]
    E --> E2["Codecov Integration"]
```

Sources: [.github/workflows/test_asteroid_package.yml](), [.github/workflows/test_docs.yml](), [.github/workflows/test_formatting.yml]()

## Test Execution Framework

Asteroid uses pytest as its primary test execution framework. Tests are organized by component and automatically executed as part of the continuous integration process. The test workflow runs on multiple Python and PyTorch versions to ensure compatibility across environments.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant Pytest as "Pytest"
    participant Cov as "Coverage.py"
    participant Codecov as "Codecov"
    
    Dev->>GH: Push code or create PR
    GH->>GH: Set up test environment
    GH->>Pytest: Run source code tests
    GH->>Pytest: Run model-sharing tests
    GH->>Pytest: Run CLI tests
    Pytest->>Cov: Record test coverage
    Cov->>GH: Generate coverage report
    GH->>Codecov: Upload coverage data
    Codecov->>GH: Report coverage metrics
    GH->>Dev: Report test results
```

Sources: [.github/workflows/test_asteroid_package.yml:48-70]()

## Test Categories

### Source Code Tests

These tests verify the core functionality of Asteroid's components, including models, audio processing utilities, and training framework. They are run using pytest and are the most comprehensive set of tests in the project.

| Test Category | Description | Command |
|--------------|-------------|---------|
| Source Code | Core functionality tests | `pytest tests --ignore tests/models/publish_test.py` |
| Model-sharing | Tests for model publishing features | `pytest tests/models/publish_test.py` |
| CLI | Command-line interface tests | `./tests/cli_test.sh` |

Sources: [.github/workflows/test_asteroid_package.yml:48-66]()

### Documentation Tests

Documentation tests ensure that the project's documentation builds correctly and is formatted properly. This includes building the Sphinx documentation and checking for any errors or warnings.

| Test Category | Description | Command |
|--------------|-------------|---------|
| Sphinx Build | Tests for building documentation | `make html` in docs directory |
| Doc Validation | Checks for "System Message" errors | `grep -qHrn "System Message" build/html` |

Sources: [.github/workflows/test_docs.yml:47-53]()

### Code Quality Checks

Code quality is maintained through automated linting and formatting checks. These checks ensure that all code adheres to the project's style guidelines.

| Check | Tool | Purpose |
|-------|------|---------|
| Formatting | Black | Ensures consistent code formatting |
| Linting | Flake8 | Identifies potential errors and style issues |

Sources: [.github/workflows/test_formatting.yml:16-25]()

## Continuous Integration

Asteroid uses GitHub Actions for continuous integration. Tests are automatically run on every push and pull request to ensure that changes do not break existing functionality.

```mermaid
flowchart LR
    A["GitHub Repository"] --> B["Push/PR Trigger"]
    B --> C["GitHub Actions Workflow"]
    C --> D["Setup Environment"]
    D --> E["Install Dependencies"]
    E --> F["Run Tests"]
    F --> G["Generate Coverage"]
    G --> H["Report Results"]
    
    subgraph "Test Matrix"
        I["Python 3.8 + PyTorch 1.8.0"]
        J["Python 3.8 + PyTorch Nightly"]
    end
    
    E --> I
    E --> J
    I --> F
    J --> F
```

Sources: [.github/workflows/test_asteroid_package.yml:7-17](), [.github/workflows/test_docs.yml:13-21]()

## Code Coverage

Code coverage is tracked using Coverage.py and reported to Codecov. This provides insight into which parts of the codebase are being tested and helps identify areas that need more test coverage.

The coverage report is generated after all tests are run and uploaded to Codecov for visualization and analysis.

Sources: [.github/workflows/test_asteroid_package.yml:68-76]()

## Automated Code Quality Improvements

Asteroid incorporates automated tools to maintain code quality:

### Automatic Linting

Developers can trigger automatic code formatting by commenting `/lint` on a pull request. This runs Black and commits the formatting changes automatically.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant Lint as "Lint Workflow"
    participant Repo as "Repository"
    
    Dev->>GH: Comment "/lint" on PR
    GH->>Lint: Trigger lint workflow
    Lint->>Lint: Setup Python
    Lint->>Lint: Install Black & Flake8
    Lint->>Lint: Run Black formatter
    Lint->>Repo: Commit formatted code
    Repo->>GH: Update PR
    GH->>Dev: Show updated code
```

Sources: [.github/workflows/lint.yml:1-29]()

### Rebase Assistance

To help maintain a clean git history, developers can trigger an automatic rebase by commenting `/rebase` on a pull request.

Sources: [.github/workflows/rebase.yml:1-21]()

## Running Tests Locally

While the GitHub Actions workflows handle testing in the CI environment, developers can also run tests locally for faster feedback.

### Prerequisites

Before running tests locally, ensure you have:
1. Installed Asteroid with development dependencies (`pip install -e ".[dev]"` or `pip install -r requirements/dev.txt`)
2. Installed libsndfile (`sudo apt install libsndfile1-dev libsndfile1` on Ubuntu)

### Running Unit Tests

To run the unit tests locally:

```bash
# Run all tests
pytest tests

# Run specific test file
pytest tests/path/to/test_file.py

# Run with coverage
coverage run -m pytest tests
coverage report -m
```

Sources: [.github/workflows/test_asteroid_package.yml:48-52]()

## Writing Tests

When contributing to Asteroid, it's important to write tests for new features or bug fixes. Here are some guidelines for writing effective tests:

1. **Test Location**: Place tests in the `tests` directory, mirroring the structure of the `asteroid` package
2. **Naming Convention**: Name test files with a `test_` prefix and test functions with a `test_` prefix
3. **Coverage**: Aim to test both normal operation and edge cases
4. **Independence**: Make sure tests are independent and don't rely on state from other tests
5. **Use Fixtures**: Leverage pytest fixtures for setup and teardown

Example test structure:
```
tests/
├── test_module1.py
├── models/
│   ├── test_model1.py
│   └── test_model2.py
└── utils/
    └── test_utility.py
```

## Testing Dependencies

The key testing dependencies used in Asteroid include:

| Dependency | Purpose |
|------------|---------|
| pytest | Test framework for writing and executing tests |
| coverage | Measures code coverage during test execution |
| black | Code formatter to ensure consistent style |
| flake8 | Linter to identify potential issues |

These dependencies are specified in the `requirements/dev.txt` file.

Sources: [.github/workflows/test_asteroid_package.yml:30-46](), [.github/workflows/test_formatting.yml:16-17]()

## Conclusion

Testing in Asteroid is a comprehensive process that combines unit tests, integration tests, and code quality checks. The automated testing workflows ensure that all changes to the codebase maintain its reliability and stability. Developers are encouraged to run tests locally before submitting pull requests and to write tests for new features to maintain high code quality standards.

---

# Page: CI/CD

# CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/rebase.yml](.github/workflows/rebase.yml)
- [.github/workflows/test_asteroid_package.yml](.github/workflows/test_asteroid_package.yml)
- [.github/workflows/test_docs.yml](.github/workflows/test_docs.yml)
- [.github/workflows/test_formatting.yml](.github/workflows/test_formatting.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) system used in the Asteroid project. It covers the automated testing, code quality checks, documentation building, and deployment workflows that run when code changes are pushed or when pull requests are created.

For information about the testing framework itself, see the [Testing](#10.1) page. For documentation generation details, see [Documentation](#10.3).

## Overview

Asteroid uses GitHub Actions for its CI/CD pipeline, which automates various aspects of the development workflow. These workflows help maintain code quality, ensure tests pass, and keep documentation up-to-date.

```mermaid
flowchart TD
    A["Code Changes\n(Push or PR)"] --> B["CI Workflow"]
    A --> C["Linter Workflow"]
    A --> D["Documentation Workflow"]
    
    B --> E["Unit Tests"]
    B --> F["Model-sharing Tests"]
    B --> G["CLI Tests"]
    B --> H["Coverage Report"]
    H --> I["Upload to Codecov"]
    
    C --> J["Black Code Formatting Check"]
    C --> K["Flake8 Linting"]
    
    D --> L["Build Documentation"]
    D --> M{"Is Master Branch?"}
    M -->|Yes| N["Deploy to GitHub Pages"]
    M -->|No| O["Documentation Build Check"]
    
    P["Comment: /lint"] --> Q["Automatic Linting"]
    R["Comment: /rebase"] --> S["Automatic Rebasing"]
```

Sources: [.github/workflows/test_asteroid_package.yml](), [.github/workflows/test_docs.yml](), [.github/workflows/test_formatting.yml](), [.github/workflows/lint.yml](), [.github/workflows/rebase.yml]()

## Main CI Workflow

The main CI workflow runs when code is pushed or a pull request is created. It tests the core functionality of the Asteroid package across different Python and PyTorch versions.

### Workflow Components

```mermaid
flowchart TD
    A["GitHub Actions Runner\n(Ubuntu Latest)"] --> B["Setup Python\n(Version Matrix)"]
    B --> C["Install Dependencies\n(PyTorch Versions Matrix)"]
    C --> D["Run Source Code Tests"]
    D --> E["Run Model-sharing Tests"]
    E --> F["Run CLI Tests"]
    F --> G["Generate Coverage Report"]
    G --> H["Upload to Codecov"]
    
    subgraph "Test Matrix"
    I["Python: 3.8"]
    J["PyTorch: 1.8.0"]
    K["PyTorch: nightly"]
    end
```

Sources: [.github/workflows/test_asteroid_package.yml:7-76]()

### Key Features

- **Test Matrix**: Tests run against Python 3.8 and multiple PyTorch versions (1.8.0 and nightly build)
- **Comprehensive Testing**: Includes unit tests, model-sharing functionality tests, and command-line interface tests
- **Coverage Reporting**: Generates test coverage reports and uploads them to Codecov

## Documentation Workflow

The documentation workflow builds the Sphinx documentation and, for the master branch, deploys it to GitHub Pages.

```mermaid
flowchart TD
    A["Push/PR to Master Branch"] --> B["Setup Environment"]
    B --> C["Install Documentation Dependencies"]
    C --> D["Build Sphinx Documentation"]
    D --> E["Check for System Message Errors"]
    E --> F["Create Documentation Artifact"]
    F --> G{"Is Master Branch?"}
    G -->|Yes| H["Deploy to GitHub Pages"]
    G -->|No| I["Documentation Build Check Complete"]
```

Sources: [.github/workflows/test_docs.yml:1-79]()

### Key Features

- **Automated Documentation**: Builds the HTML documentation on each push or pull request to master
- **Validation**: Checks for documentation build errors
- **Conditional Deployment**: Only deploys to GitHub Pages when changes are pushed to the master branch
- **Artifact Creation**: Saves the built documentation as a workflow artifact for inspection

## Code Quality Workflows

Asteroid maintains code quality through automated linting and formatting checks.

### Standard Linter Workflow

This workflow runs on every push and pull request to check code formatting and quality.

```mermaid
flowchart TD
    A["Push or Pull Request"] --> B["Setup Python 3.8"]
    B --> C["Install Black and Flake8"]
    C --> D["Run Black Format Check"]
    C --> E["Run Flake8 Linting"]
    E --> F["Report Critical Linting Errors"]
    E --> G["Report Non-Critical Warnings"]
```

Sources: [.github/workflows/test_formatting.yml:1-26]()

### Automatic Linting Workflow

This workflow can be triggered by commenting `/lint` on a pull request, which will automatically apply Black formatting to the code.

```mermaid
flowchart TD
    A["PR Comment: /lint"] --> B["Check if Comment is '/lint'"]
    B --> C["Setup Python 3.8"]
    C --> D["Checkout PR Branch"]
    D --> E["Install Black and Flake8"]
    E --> F["Apply Black Formatting"]
    F --> G["Commit Formatted Code"]
```

Sources: [.github/workflows/lint.yml:1-30]()

## Maintenance Workflows

Asteroid provides automated workflows for common maintenance tasks.

### Automatic Rebase Workflow

This workflow allows contributors to rebase their pull request by commenting `/rebase`, which automatically rebases the PR branch on the target branch.

```mermaid
flowchart TD
    A["PR Comment: /rebase"] --> B["Check if Comment is '/rebase'"]
    B --> C["Checkout PR Branch"]
    C --> D["Run Automatic Rebase"]
```

Sources: [.github/workflows/rebase.yml:1-21]()

## CI/CD Tools and Technologies

Asteroid's CI/CD system leverages several tools and technologies:

| Tool | Purpose |
|------|---------|
| GitHub Actions | CI/CD platform for running workflows |
| pytest | Testing framework for Python code |
| coverage.py | Test coverage measurement |
| Codecov | Service for visualizing test coverage |
| Black | Code formatter to ensure consistent style |
| Flake8 | Linter for style guide enforcement |
| Sphinx | Documentation generator |
| GitHub Pages | Hosting platform for documentation |

## Workflow Configuration Details

### Main Test Workflow Configuration

The main test workflow (`test_asteroid_package.yml`) is configured to:

1. Run on Ubuntu with Python 3.8
2. Test against PyTorch 1.8.0 and nightly builds
3. Install system dependencies (libsndfile)
4. Install Python dependencies based on the PyTorch version matrix
5. Run source code tests with coverage tracking
6. Run model-sharing tests (with access token for Zenodo interactions)
7. Run CLI tests
8. Generate and upload coverage reports

Sources: [.github/workflows/test_asteroid_package.yml:10-76]()

### Documentation Workflow Configuration

The documentation workflow (`test_docs.yml`) is configured to:

1. Trigger only on the master branch
2. Install documentation-specific dependencies
3. Build HTML documentation using Sphinx
4. Check for documentation build errors
5. Deploy to GitHub Pages when on the master branch

Sources: [.github/workflows/test_docs.yml:14-79]()

## Contributing and Interacting with CI/CD

As a contributor to Asteroid, you can interact with the CI/CD system in several ways:

1. **Pull Requests**: When you create a PR, all standard CI checks will run automatically
2. **Automatic Linting**: Comment `/lint` on your PR to automatically apply Black formatting
3. **Automatic Rebasing**: Comment `/rebase` on your PR to rebase it on the target branch
4. **CI Feedback**: Check the "Checks" tab on your PR for detailed CI feedback and logs

### Secrets and Environment Variables

Some workflows require GitHub secrets for proper operation:

| Secret | Purpose | Used In |
|--------|---------|---------|
| ACCESS_TOKEN | Authentication for model-sharing tests | test_asteroid_package.yml |
| GITHUB_TOKEN | Automatic for GitHub operations | All workflows |

Sources: [.github/workflows/test_asteroid_package.yml:58-59]()

## CI/CD Pipeline Mapping to Codebase

```mermaid
flowchart LR
    A["GitHub Events"] --> B["Workflow Files"]
    
    B --> C["test_asteroid_package.yml"]
    B --> D["test_docs.yml"]
    B --> E["test_formatting.yml"]
    B --> F["lint.yml"]
    B --> G["rebase.yml"]
    
    C --> H["pytest tests/"]
    C --> I["test CLI scripts"]
    
    H --> J["Asteroid Package Tests"]
    
    D --> K["Sphinx docs/ build"]
    K --> L["HTML Documentation"]
    
    E --> M["Black & Flake8 Checks"]
    F --> N["Black Auto-formatting"]
    
    subgraph "Code Coverage"
    O["coverage run"]
    P["coverage report"]
    Q["codecov upload"]
    end
    
    H --> O
    O --> P
    P --> Q
    
    subgraph "Test Scopes"
    R["Models Tests"]
    S["Audio Processing Tests"]
    T["Utils Tests"]
    U["Data Tests"]
    V["Losses Tests"]
    end
```

Sources: [.github/workflows/test_asteroid_package.yml](), [.github/workflows/test_docs.yml](), [.github/workflows/test_formatting.yml](), [.github/workflows/lint.yml](), [.github/workflows/rebase.yml]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [asteroid/models/README.md](asteroid/models/README.md)
- [asteroid/scripts/__init__.py](asteroid/scripts/__init__.py)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This page describes the documentation system used in the Asteroid project. It covers how documentation is generated, the tools and configurations involved, and best practices for documenting code. For information about developing code for Asteroid, see [Development](#10).

## Documentation System Overview

Asteroid uses [Sphinx](https://www.sphinx-doc.org/) as its documentation generation system. Sphinx is a powerful documentation generator that converts reStructuredText (reST) files into HTML, PDF, and other formats. The documentation system integrates with the codebase to automatically generate API documentation from docstrings and provides a user-friendly web interface.

```mermaid
flowchart TD
    subgraph "Documentation Generation"
        A["Source Code with Docstrings"] --> B["Sphinx"]
        C["Markdown/reST Files"] --> B
        D["Jupyter Notebooks"] --> B
        B --> E["HTML Documentation"]
        B --> F["PDF Documentation"]
        G["sphinx-apidoc"] --> B
    end
    
    subgraph "Configuration"
        H["conf.py"] --> B
        I["Makefile/make.bat"] --> B
    end
    
    subgraph "Extensions"
        J["autodoc"] --> B
        K["napoleon"] --> B
        L["linkcode"] --> B
        M["nbsphinx"] --> B
        N["m2r2"] --> B
    end
```

Sources: [docs/source/conf.py:57-74](), [docs/Makefile](), [docs/make.bat]()

## Documentation Structure

The documentation is organized into the following directory structure:

```mermaid
flowchart TD
    A["docs/"] --> B["source/"]
    A --> C["Makefile"]
    A --> D["make.bat"]
    
    B --> E["conf.py"]
    B --> F["index.rst"]
    B --> G["_static/"]
    B --> H["_templates/"]
    B --> I["apidoc/"]
    
    I --> J["auto-generated API docs"]
```

Sources: [docs/Makefile](), [docs/make.bat](), [docs/source/conf.py]()

The main components of the documentation system are:

| Component | Description |
|-----------|-------------|
| docs/source/ | Contains the source reST files and configuration |
| docs/source/conf.py | The Sphinx configuration file |
| docs/source/apidoc/ | Generated API documentation (not checked into git) |
| docs/Makefile | Build script for Unix-like platforms |
| docs/make.bat | Build script for Windows |

The `docs/source/apidoc/` directory is automatically generated and contains API documentation extracted from docstrings in the codebase. This directory is excluded from version control, as indicated in the `.gitignore` file.

Sources: [.gitignore:75-76]()

## Sphinx Configuration

The configuration for Sphinx is defined in `docs/source/conf.py`. This file contains settings for various aspects of the documentation system, including extensions, themes, and build options.

### Extensions

Asteroid's documentation uses several Sphinx extensions to enhance functionality:

| Extension | Purpose |
|-----------|---------|
| autodoc | Automatically generates API documentation from docstrings |
| autosummary | Creates summary tables for modules and classes |
| napoleon | Supports NumPy and Google style docstrings |
| linkcode | Links documentation to source code on GitHub |
| m2r2 | Converts Markdown to reST format |
| nbsphinx | Integrates Jupyter notebooks into documentation |

Sources: [docs/source/conf.py:57-74]()

### Theme Configuration

Asteroid uses a custom Sphinx theme called `asteroid_sphinx_theme`, which is based on the PyTorch theme:

```python
html_theme = "asteroid_sphinx_theme"
html_theme_path = [asteroid_sphinx_theme.get_html_theme_path()]

html_theme_options = {
    "pytorch_project": "docs",
    "canonical_url": "https://github.com/asteroid-team/asteroid",
    "collapse_navigation": False,
    "display_version": True,
    "logo_only": False,
}
```

Sources: [docs/source/conf.py:171-184]()

## Building the Documentation

The documentation can be built using the provided Makefile (for Unix-like systems) or make.bat (for Windows).

### Building with Make

To build the HTML documentation:

```bash
cd docs
make html
```

To clean the built documentation and generated API docs:

```bash
cd docs
make clean
```

Sources: [docs/Makefile]()

### Building with Windows Batch Script

On Windows, you can use:

```bash
cd docs
make.bat html
```

Sources: [docs/make.bat]()

## Automatic API Documentation

Asteroid uses Sphinx's autodoc extension to automatically generate API documentation from docstrings in the codebase. This is configured in the `conf.py` file and is run as part of the documentation build process.

```mermaid
flowchart LR
    A["Python Code with Docstrings"] --> B["sphinx-apidoc"]
    B --> C["Generated reST Files"]
    C --> D["Sphinx Build"]
    D --> E["HTML Documentation"]
    
    subgraph "Configuration"
        F["autodoc_default_flags"]
        G["autodoc_member_order"]
        H["autodoc_inherit_docstring"]
    end
    
    F --> B
    G --> B
    H --> B
```

The API documentation generation is handled by the `run_apidoc` function in `conf.py`. It uses sphinx-apidoc to generate reST files from the Python code:

```python
def run_apidoc(_):
    os.makedirs(os.path.join(PATH_HERE, "apidoc"), exist_ok=True)
    for pkg in PACKAGES:
        argv = [
            "-e",
            "-o",
            os.path.join(PATH_HERE, "apidoc"),
            os.path.join(PATH_HERE, PATH_ROOT, pkg),
            "**/test_*",
            "--force",
            "--private",
            "--module-first",
        ]
        # ... code to call apidoc ...
```

Sources: [docs/source/conf.py:296-319]()

The autodoc configuration preferences set in `conf.py` include:

```python
autodoc_inherit_docstring = False
autodoc_default_flags = ["members", "show-inheritance"]
autodoc_member_order = "bysource"
```

These settings determine how the API documentation is generated, such as which members to include and the order in which they appear.

Sources: [docs/source/conf.py:399-403]()

## Source Code Linking

Asteroid's documentation includes links to the source code on GitHub, allowing readers to easily view the implementation of documented classes and functions. This is implemented using the `linkcode` extension and the `linkcode_resolve` function:

```python
def linkcode_resolve(domain, info):
    if domain != "py" or not info["module"]:
        return None
    info["module"] = info["module"].replace("asteroid.filterbanks", "asteroid_filterbanks")
    link_to_afb = "asteroid_filterbanks" in info["module"]
    repos_name = "asteroid_filterbanks" if link_to_afb else "asteroid"
    
    # ... code to find source file and line numbers ...
    
    # Generate URL to GitHub
    if "asteroid_filterbanks" in filename:
        base_url = "https://github.com/asteroid-team/asteroid-filterbanks/blob/master/%s"
    else:
        base_url = f"https://github.com/asteroid-team/asteroid/blob/{tag}/%s"
    
    try:
        file, start, end = find_source()
    except:
        return base_url % str_from(filename, start=repos_name)
    out = base_url % str_from(file, start=repos_name) + "#L%d-L%d" % (start, end)
    return out.replace("asteroid/asteroid/asteroid/", "asteroid/")
```

This function generates links to the appropriate repository (either asteroid or asteroid-filterbanks) and includes line numbers for the specific code being documented.

Sources: [docs/source/conf.py:125-160]()

## Jupyter Notebook Integration

Asteroid integrates Jupyter notebooks into its documentation using the `nbsphinx` extension. This allows tutorials and examples written as notebooks to be included in the documentation.

The configuration in `conf.py` specifies that notebooks should not be executed during documentation build, which improves build times and avoids errors due to missing dependencies:

```python
nbsphinx_execute = "never"
nbsphinx_allow_errors = True
```

Sources: [docs/source/conf.py:89-90]()

## Markdown Support

In addition to reStructuredText, Asteroid's documentation system supports Markdown through the `m2r2` extension. This allows documentation to be written in the more widely-used Markdown format while still being processed by Sphinx.

The configuration in `conf.py` defines the file extensions that should be treated as Markdown:

```python
source_suffix = {
    ".rst": "restructuredtext",
    ".txt": "markdown",
    ".ipynb": "nbsphinx",
}
```

Sources: [docs/source/conf.py:97-102]()

## Intersphinx Integration

Asteroid uses the Intersphinx extension to link to documentation of external projects, such as Python, NumPy, PyTorch, and PyTorch Lightning:

```python
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("http://docs.scipy.org/doc/numpy/", None),
    "torch": ("https://pytorch.org/docs/master/", None),
    "pytorch_lightning": ("https://pytorch-lightning.readthedocs.io/en/latest/", None),
}
```

This allows references to classes and functions from these libraries to be properly linked in the Asteroid documentation.

Sources: [docs/source/conf.py:274-279]()

## Writing Documentation Guidelines

When writing documentation for Asteroid, here are some best practices to follow:

1. Use Google or NumPy style docstrings for Python code
2. Document all public functions, classes, and methods
3. Include examples in docstrings where appropriate
4. Write clear and concise explanations
5. Use cross-references to link related documentation

The Napoleon extension is configured to properly parse NumPy and Google style docstrings:

```python
napoleon_include_special_with_doc = True
napoleon_use_ivar = True
napoleon_use_rtype = False
```

Sources: [docs/source/conf.py:77-80]()

## Documentation Workflow

The following diagram illustrates the typical workflow for updating and building documentation in Asteroid:

```mermaid
flowchart TD
    A["Write Code with Docstrings"] --> B["Write/Update reST/MD Files"]
    B --> C["Build Documentation Locally"]
    C --> D["Review Documentation"]
    D -->|"Issues Found"| A
    D -->|"No Issues"| E["Commit Changes"]
    E --> F["Push to GitHub"]
    F --> G["Continuous Integration"]
    G --> H["Documentation Published"]
```

This workflow ensures that documentation stays in sync with code changes and is regularly verified for accuracy.

Sources: [docs/source/conf.py](), [docs/Makefile]()

## Summary

Asteroid's documentation system is built on Sphinx with several extensions to enhance functionality. It automatically generates API documentation from docstrings, integrates with GitHub for source code linking, and supports various documentation formats including reStructuredText, Markdown, and Jupyter notebooks. The system is configured to produce comprehensive, user-friendly documentation that helps users understand and effectively use the Asteroid library.