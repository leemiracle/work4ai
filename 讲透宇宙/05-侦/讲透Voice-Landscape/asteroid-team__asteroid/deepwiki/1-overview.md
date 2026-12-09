<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 1 Overview · fetched 2026-12-09 -->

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

