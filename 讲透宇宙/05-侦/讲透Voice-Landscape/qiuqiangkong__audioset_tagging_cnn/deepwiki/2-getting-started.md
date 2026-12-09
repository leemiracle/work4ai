<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 2 Getting Started · fetched 2026-12-09 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.MIT](LICENSE.MIT)
- [requirements.txt](requirements.txt)

</details>



This page provides installation instructions, basic setup procedures, and initial usage examples for the PANNs (Large-Scale Pretrained Audio Neural Networks) system. It covers the essential steps to get the repository running for both inference with pre-trained models and preparation for custom training workflows.

For comprehensive model architecture documentation, see [Model Architectures](#4). For detailed training procedures, see [Training System](#5). For advanced inference capabilities and fine-tuning, see [Inference System](#6).

## Prerequisites and Installation

The PANNs system requires Python with specific audio processing libraries and PyTorch for neural network operations. The system has been tested with the dependency versions specified in the requirements file.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.6+ |
| Storage | 50GB+ for full AudioSet dataset |
| Memory | 8GB+ RAM recommended |
| GPU | CUDA-compatible GPU recommended for training |

### Dependency Installation

Install the required Python packages using the provided requirements specification:

```bash
pip install -r requirements.txt
```

The core dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.0.1.post2 | Neural network framework |
| `torchlibrosa` | 0.0.4 | Audio preprocessing |
| `librosa` | 0.6.3 | Audio analysis |
| `soundfile` | 0.10.3.post1 | Audio I/O |
| `matplotlib` | 3.0.3 | Visualization |

**Sources:** [requirements.txt:1-5]()

## Setup Workflow

The system follows a structured setup process that prepares the environment, downloads necessary resources, and configures the data pipeline for either inference or training workflows.

### Setup Process Overview

```mermaid
flowchart TD
    START["Repository Clone"] --> DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    DEPS --> CHOICE{"Usage Goal?"}
    
    CHOICE --> INFERENCE["Inference Only"]
    CHOICE --> TRAINING["Training/Research"]
    
    INFERENCE --> PRETRAINED["Download Pre-trained Models<br/>inference.py handles this"]
    PRETRAINED --> INFER_READY["Ready for Audio Tagging"]
    
    TRAINING --> DATA_PREP["Data Preparation<br/>1_download → 2_pack → 3_index"]
    DATA_PREP --> TRAIN_READY["Ready for Training"]
    
    INFER_READY --> EXAMPLES["Run Example Scripts<br/>0_inference.sh"]
    TRAIN_READY --> TRAIN_EXAMPLES["Run Training Scripts<br/>4_train.sh"]
```

**Sources:** [requirements.txt:1-5]()

## Quick Start for Inference

For users who want to immediately use pre-trained models for audio classification, the inference system provides the fastest path to results.

### Basic Inference Workflow

```mermaid
flowchart LR
    AUDIO["Audio File<br/>.wav format"] --> SCRIPT["0_inference.sh<br/>Orchestration script"]
    SCRIPT --> INFERENCE["pytorch/inference.py<br/>Main inference engine"]
    
    INFERENCE --> MODELS["Pre-trained Models<br/>Cnn14, ResNet variants"]
    INFERENCE --> CONFIG["config.py<br/>527 AudioSet classes"]
    
    MODELS --> PREDICTIONS["Audio Tags<br/>+ Confidence scores"]
    CONFIG --> PREDICTIONS
    
    PREDICTIONS --> SED["Sound Event Detection<br/>Frame-wise predictions"]
    PREDICTIONS --> TAGS["Audio Tagging<br/>Clip-level predictions"]
```

### Running Your First Inference

1. **Prepare audio file**: Ensure your audio file is in WAV format
2. **Execute inference script**: Use the provided orchestration script
3. **Review results**: Examine both audio tagging and sound event detection outputs

The inference system automatically downloads required pre-trained models on first run and handles audio preprocessing internally.

**Sources:** [.gitignore:1-11]()

## File Structure for Getting Started

Understanding the key entry points and generated files helps navigate the system effectively:

| File Pattern | Purpose | Status |
|--------------|---------|---------|
| `*.sh` scripts | Orchestration commands | Version controlled |
| `pytorch/*.py` | Core implementation | Version controlled |
| `*.hdf5` | Processed datasets | Generated, ignored |
| `*.pth` | Model checkpoints | Generated, ignored |
| `*.wav` | Audio files | Generated, ignored |
| `_logs/` | Training logs | Generated, ignored |

### Key Entry Points

| Script | Purpose | Next Steps |
|--------|---------|------------|
| `0_inference.sh` | Quick inference demo | See [Quick Start Examples](#2.1) |
| `1_download_dataset.sh` | Data preparation start | See [Dataset Preparation Workflow](#3.1) |
| `4_train.sh` | Training pipeline | See [Training System](#5) |

**Sources:** [.gitignore:1-11]()

## License and Usage

The repository is distributed under the MIT License, allowing free use, modification, and distribution for both academic and commercial purposes. Users should retain the copyright notice in derivative works.

**Sources:** [LICENSE.MIT:1-22]()

## Next Steps

After completing the basic setup:

1. **For immediate usage**: Proceed to [Quick Start Examples](#2.1) for hands-on inference demonstrations
2. **For custom datasets**: Begin with [Dataset Preparation Workflow](#3.1) to prepare your own audio data
3. **For model training**: Review [Training System](#5) for comprehensive training configuration
4. **For model customization**: Explore [Model Architectures](#4) to understand available neural network options
5. **For performance analysis**: Reference [Evaluation and Analysis](#7) for metrics and visualization tools

The modular design allows users to engage with specific components based on their research or application requirements.

---

