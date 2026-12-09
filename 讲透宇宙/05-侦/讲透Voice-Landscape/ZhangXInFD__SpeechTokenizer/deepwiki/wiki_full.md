# Page: SpeechTokenizer Overview

# SpeechTokenizer Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the SpeechTokenizer repository, a unified speech tokenizer system designed for speech language models. SpeechTokenizer implements an encoder-decoder architecture with Residual Vector Quantization (RVQ) to disentangle semantic and acoustic information in speech signals hierarchically.

This overview covers the core concepts, system architecture, and component relationships. For detailed installation instructions, see [Installation and Setup](#1.1). For comprehensive training procedures, see [Training System](#3). For API documentation, see [API Reference](#7).

## What is SpeechTokenizer

SpeechTokenizer is a neural speech codec that tokenizes continuous speech waveforms into discrete representations while preserving both semantic content and acoustic characteristics. The system addresses a key challenge in speech language models: how to represent speech in a way that separates meaning from speaker-specific traits like voice timbre.

The core innovation lies in its hierarchical token separation approach. The first layer of the Residual Vector Quantizer produces semantic tokens containing content information, while subsequent layers generate timbre tokens that capture voice characteristics and acoustic details lost by the first quantizer.

**Key Features:**
- **Unified Tokenization**: Single model handles both semantic and acoustic aspects
- **Hierarchical Separation**: Different RVQ layers capture different speech aspects  
- **High Quality Reconstruction**: Adversarial training with multiple discriminators
- **Semantic Alignment**: Distillation loss using HuBERT representations
- **Flexible Architecture**: Configurable number of quantization layers

Sources: [README.md:1-24](), [README.md:94-109]()

## System Architecture Overview

The SpeechTokenizer system consists of four main subsystems that work together to process, train, and deploy the speech tokenization model:

```mermaid
graph TB
    subgraph "Core Model Architecture"
        SpeechTokenizer["SpeechTokenizer<br/>Main Model Class"]
        SEANetEncoder["SEANetEncoder<br/>Convolutional Encoder"]
        ResidualVectorQuantizer["ResidualVectorQuantizer<br/>RVQ Implementation"]
        SEANetDecoder["SEANetDecoder<br/>Convolutional Decoder"]
    end
    
    subgraph "Training Infrastructure"
        SpeechTokenizerTrainer["SpeechTokenizerTrainer<br/>Training Orchestrator"]
        MultiPeriodDiscriminator["MultiPeriodDiscriminator<br/>Temporal Analysis"]
        MultiScaleDiscriminator["MultiScaleDiscriminator<br/>Multi-Resolution Analysis"]
        MultiScaleSTFTDiscriminator["MultiScaleSTFTDiscriminator<br/>Frequency Domain Analysis"]
    end
    
    subgraph "Data Processing Pipeline"
        audioDataset["audioDataset<br/>Data Loading Class"]
        hubert_rep_extract["hubert_rep_extract.py<br/>Feature Extraction Script"]
        HuBERTModel["HuBERT Model<br/>Semantic Teacher"]
    end
    
    subgraph "Configuration System"
        spt_base_cfg["spt_base_cfg.json<br/>Model Configuration"]
        train_example["train_example.py<br/>Training Script"]
        hubert_extract_script["hubert_rep_extract.sh<br/>Data Prep Script"]
    end
    
    SpeechTokenizer --> SEANetEncoder
    SEANetEncoder --> ResidualVectorQuantizer  
    ResidualVectorQuantizer --> SEANetDecoder
    
    SpeechTokenizerTrainer --> SpeechTokenizer
    SpeechTokenizerTrainer --> MultiPeriodDiscriminator
    SpeechTokenizerTrainer --> MultiScaleDiscriminator
    SpeechTokenizerTrainer --> MultiScaleSTFTDiscriminator
    
    audioDataset --> SpeechTokenizerTrainer
    hubert_rep_extract --> HuBERTModel
    HuBERTModel --> audioDataset
    
    spt_base_cfg --> SpeechTokenizer
    spt_base_cfg --> SpeechTokenizerTrainer
    train_example --> SpeechTokenizerTrainer
    hubert_extract_script --> hubert_rep_extract
```

Sources: [README.md:134-149](), [README.md:124-149](), [setup.py:36]()

## Core Tokenization Process

The SpeechTokenizer model transforms raw audio waveforms into discrete tokens through a carefully designed encoder-decoder pipeline with hierarchical quantization:

```mermaid
graph LR
    subgraph "Input Processing"
        RawAudio["Raw Audio Waveform<br/>16kHz Monophonic"]
        Preprocessing["Audio Preprocessing<br/>Resampling & Normalization"]
    end
    
    subgraph "Encoding Pipeline"
        SEANetEnc["SEANetEncoder<br/>Convolutional Feature Extraction"]
        RVQProcess["ResidualVectorQuantizer<br/>Multi-layer Quantization"]
    end
    
    subgraph "Token Separation"
        SemanticTokens["Semantic Tokens<br/>RVQ Layer 1<br/>codes[:1, :, :]"]
        TimbreTokens["Timbre Tokens<br/>RVQ Layers 2+<br/>codes[1:, :, :]"]
    end
    
    subgraph "Decoding Pipeline"
        TokenConcat["Token Concatenation<br/>torch.cat([semantic, timbre])"]
        SEANetDec["SEANetDecoder<br/>Waveform Reconstruction"]
        OutputAudio["Reconstructed Audio<br/>High-fidelity Speech"]
    end
    
    subgraph "Semantic Supervision"
        HuBERTRep["HuBERT Representations<br/>768-dim Semantic Features"]
        DistillLoss["Distillation Loss<br/>Semantic Alignment"]
    end
    
    RawAudio --> Preprocessing
    Preprocessing --> SEANetEnc
    SEANetEnc --> RVQProcess
    RVQProcess --> SemanticTokens
    RVQProcess --> TimbreTokens
    SemanticTokens --> TokenConcat
    TimbreTokens --> TokenConcat
    TokenConcat --> SEANetDec
    SEANetDec --> OutputAudio
    
    HuBERTRep -.-> DistillLoss
    SemanticTokens -.-> DistillLoss
```

Sources: [README.md:82-109](), [README.md:94-99]()

## Package Structure and Dependencies

The SpeechTokenizer codebase is organized into several specialized modules, each handling specific aspects of the speech tokenization system:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `speechtokenizer` | Core model implementation | `SpeechTokenizer` class, model loading utilities |
| `speechtokenizer.quantization` | Vector quantization mechanisms | `ResidualVectorQuantizer`, quantization layers |
| `speechtokenizer.modules` | Neural network building blocks | `SEANetEncoder`, `SEANetDecoder`, activation functions |
| `speechtokenizer.trainer` | Training infrastructure | `SpeechTokenizerTrainer`, loss functions, optimizers |

**Key Dependencies:**
- **torch/torchaudio**: Core deep learning framework and audio processing
- **einops**: Tensor manipulation for efficient operations
- **huggingface-hub**: Model sharing and checkpoint management  
- **lion_pytorch**: Advanced optimization algorithms
- **accelerate**: Distributed training support
- **scipy/soundfile**: Audio file I/O and signal processing

Sources: [setup.py:36-37](), [setup.py:4-8]()

## Training and Inference Workflow

The system supports both training new models from scratch and using pre-trained models for inference. The workflow involves data preparation, model training with adversarial objectives, and deployment for tokenization tasks:

```mermaid
graph TD
    subgraph "Data Preparation Phase"
        LibriSpeech["LibriSpeech Dataset<br/>Raw Audio Files"]
        HuBERTExtract["hubert_rep_extract.sh<br/>Semantic Feature Extraction"]
        RepFiles["Semantic Representation Files<br/>.npy Format"]
        TrainValid["Train/Validation Splits<br/>File Path Lists"]
    end
    
    subgraph "Training Phase"
        ConfigLoad["spt_base_cfg.json<br/>Configuration Loading"]
        ModelInit["SpeechTokenizer Initialization<br/>Generator Network"]
        DiscInit["Discriminator Initialization<br/>MPD + MSD + MSTFTD"]
        TrainerSetup["SpeechTokenizerTrainer<br/>Training Loop Setup"]
        AdversarialTrain["Adversarial Training<br/>Generator vs Discriminators"]
        CheckpointSave["Model Checkpoints<br/>Periodic Saving"]
    end
    
    subgraph "Inference Phase"
        ModelLoad["Model Loading<br/>load_from_checkpoint()"]
        AudioInput["Input Audio<br/>Waveform Processing"]
        Encode["Speech Encoding<br/>model.encode()"]
        TokenOutput["Discrete Tokens<br/>Semantic + Timbre"]
        Decode["Speech Decoding<br/>model.decode()"]
        AudioOutput["Reconstructed Audio<br/>High-quality Speech"]
    end
    
    LibriSpeech --> HuBERTExtract
    HuBERTExtract --> RepFiles
    RepFiles --> TrainValid
    
    ConfigLoad --> ModelInit
    ConfigLoad --> DiscInit
    ModelInit --> TrainerSetup
    DiscInit --> TrainerSetup
    TrainValid --> TrainerSetup
    TrainerSetup --> AdversarialTrain
    AdversarialTrain --> CheckpointSave
    
    CheckpointSave --> ModelLoad
    AudioInput --> Encode
    Encode --> TokenOutput
    TokenOutput --> Decode
    Decode --> AudioOutput
```

Sources: [README.md:111-165](), [README.md:68-109](), [README.md:124-149]()

## Next Steps

This overview provides the foundation for understanding the SpeechTokenizer system. For deeper exploration:

- **Implementation Details**: See [Core Architecture](#2) for detailed model components
- **Training Procedures**: See [Training System](#3) for comprehensive training workflows  
- **Practical Usage**: See [Usage Examples](#6) for hands-on implementation guides
- **API Documentation**: See [API Reference](#7) for complete method specifications

The SpeechTokenizer represents a significant advancement in speech representation learning, enabling more effective speech language models through its unified tokenization approach and hierarchical information disentanglement.

Sources: [README.md:1-181]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document covers the installation requirements, setup procedures, and initial configuration for the SpeechTokenizer package. It provides instructions for installing dependencies, setting up the environment, and verifying the installation works correctly.

For information about the package structure and module organization, see [Package Structure](#1.2). For training setup and data preparation, see [Data Processing](#4) and [HuBERT Representation Extraction](#4.1).

## System Requirements

SpeechTokenizer requires specific software dependencies and hardware considerations for optimal performance.

### Software Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | ≥ 3.8.0 | Core runtime environment |
| PyTorch | Recent version | Neural network framework |
| CUDA | Optional but recommended | GPU acceleration |

The Python version requirement is enforced in [setup.py:9](). PyTorch version compatibility is handled automatically through dependency resolution.

Sources: [setup.py:9](), [README.md:52]()

### Hardware Recommendations

- **RAM**: Minimum 8GB, recommended 16GB+ for training
- **GPU**: CUDA-compatible GPU recommended for training and inference
- **Storage**: Several GB for model checkpoints and datasets

## Installation Methods

### Method 1: Package Installation via pip

Install the latest release directly from PyPI:

```bash
pip install -U speechtokenizer
```

This method installs the stable release with all required dependencies.

### Method 2: Development Installation from Source

For development or to use the latest features:

```bash
git clone https://github.com/ZhangXInFD/SpeechTokenizer.git
cd SpeechTokenizer
pip install .
```

This method provides access to the latest codebase and allows for local modifications.

Sources: [README.md:54-61]()

## Dependency Architecture

The following diagram shows the core dependencies and their relationships within the SpeechTokenizer ecosystem:

#### SpeechTokenizer Dependency Graph

```mermaid
graph TB
    subgraph "Core Dependencies"
        TORCH["torch<br/>Neural Network Framework"]
        TORCHAUDIO["torchaudio<br/>Audio Processing"]
        NUMPY["numpy<br/>Numerical Computing"]
    end
    
    subgraph "Audio Processing Stack"
        SOUNDFILE["soundfile<br/>Audio I/O"]
        SCIPY["scipy<br/>Scientific Computing"]
    end
    
    subgraph "Deep Learning Extensions"
        EINOPS["einops<br/>Tensor Operations"]
        HF_HUB["huggingface-hub<br/>Model Downloads"]
        ACCELERATE["accelerate<br/>Distributed Training"]
    end
    
    subgraph "Training Optimization"
        LION["lion_pytorch<br/>Lion Optimizer"]
        MATPLOTLIB["matplotlib<br/>Visualization"]
    end
    
    subgraph "SpeechTokenizer Modules"
        ST_CORE["speechtokenizer<br/>Core Module"]
        ST_QUANT["speechtokenizer.quantization<br/>RVQ Implementation"]
        ST_MODULES["speechtokenizer.modules<br/>Neural Components"]
        ST_TRAINER["speechtokenizer.trainer<br/>Training System"]
    end
    
    TORCH --> ST_CORE
    TORCH --> ST_QUANT
    TORCH --> ST_MODULES
    TORCH --> ST_TRAINER
    
    TORCHAUDIO --> ST_CORE
    NUMPY --> ST_QUANT
    EINOPS --> ST_MODULES
    SOUNDFILE --> ST_CORE
    HF_HUB --> ST_CORE
    LION --> ST_TRAINER
    ACCELERATE --> ST_TRAINER
    SCIPY --> ST_MODULES
    MATPLOTLIB --> ST_TRAINER
```

Sources: [setup.py:36-37]()

### Dependency Breakdown

The dependencies serve specific functions within the SpeechTokenizer architecture:

| Dependency | Version | Role in SpeechTokenizer |
|------------|---------|-------------------------|
| `torch` | Latest | Core neural network operations, model definition |
| `torchaudio` | Latest | Audio loading, resampling, feature extraction |
| `numpy` | Latest | Numerical operations, array manipulations |
| `einops` | Latest | Tensor reshaping operations in neural modules |
| `scipy` | Latest | Signal processing utilities |
| `huggingface-hub` | Latest | Downloading pre-trained model checkpoints |
| `soundfile` | Latest | Audio file I/O operations |
| `matplotlib` | Latest | Training progress visualization |
| `lion_pytorch` | Latest | Lion optimizer implementation |
| `accelerate` | Latest | Distributed training support |

Sources: [setup.py:37]()

## Package Structure After Installation

Once installed, SpeechTokenizer provides the following module hierarchy:

#### Installed Package Structure

```mermaid
graph TD
    ROOT["speechtokenizer"]
    
    subgraph "Core Modules"
        MAIN["speechtokenizer.__init__<br/>Main API Exports"]
        MODEL["speechtokenizer.model<br/>SpeechTokenizer Class"]
    end
    
    subgraph "Quantization System"
        QUANT_ROOT["speechtokenizer.quantization"]
        RVQ["speechtokenizer.quantization.residual_vq<br/>ResidualVQ Class"]
        VQ["speechtokenizer.quantization.vector_quantize<br/>VectorQuantize Class"]
    end
    
    subgraph "Neural Components"
        MODULES_ROOT["speechtokenizer.modules"]
        SEANET["speechtokenizer.modules.seanet<br/>SEANetEncoder/Decoder"]
        DISCRIMINATORS["speechtokenizer.modules.discriminators<br/>MPD/MSD/MSTFTD"]
    end
    
    subgraph "Training System"
        TRAINER_ROOT["speechtokenizer.trainer"]
        TRAIN_CLASS["speechtokenizer.trainer.trainer<br/>SpeechTokenizerTrainer"]
        DATASET["speechtokenizer.trainer.dataset<br/>audioDataset"]
    end
    
    ROOT --> MAIN
    ROOT --> MODEL
    ROOT --> QUANT_ROOT
    ROOT --> MODULES_ROOT  
    ROOT --> TRAINER_ROOT
    
    QUANT_ROOT --> RVQ
    QUANT_ROOT --> VQ
    
    MODULES_ROOT --> SEANET
    MODULES_ROOT --> DISCRIMINATORS
    
    TRAINER_ROOT --> TRAIN_CLASS
    TRAINER_ROOT --> DATASET
```

Sources: [setup.py:36]()

## Installation Verification

### Basic Import Test

Verify the installation by importing the main classes:

```python
from speechtokenizer import SpeechTokenizer, SpeechTokenizerTrainer
from speechtokenizer.discriminators import MultiPeriodDiscriminator
```

### Model Loading Test

Test model loading functionality:

```python
from speechtokenizer import SpeechTokenizer

# This will validate that all dependencies are properly installed
# and the model architecture can be instantiated
config_path = 'path/to/config.json'  # When available
ckpt_path = 'path/to/checkpoint.pt'   # When available

try:
    model = SpeechTokenizer.load_from_checkpoint(config_path, ckpt_path)
    print("Installation successful - model loading works")
except Exception as e:
    print(f"Installation issue: {e}")
```

Sources: [README.md:69-76]()

## Initial Configuration Setup

### Environment Setup

After installation, ensure your environment is configured for optimal performance:

1. **CUDA Setup** (if using GPU):
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **Audio Backend Configuration**:
   ```bash
   python -c "import torchaudio; print(torchaudio.get_audio_backend())"
   ```

### Configuration Files

SpeechTokenizer uses JSON configuration files for model and training parameters. The repository includes example configurations that should be customized for your use case:

- Model configuration: Contains architecture parameters, quantization settings
- Training configuration: Contains optimization parameters, loss weights, dataset paths

For detailed configuration options, see [Configuration](#5).

Sources: [README.md:115](), [README.md:131-133]()

## Common Installation Issues

### Missing Audio Dependencies

If audio processing fails, ensure system audio libraries are installed:

**Ubuntu/Debian:**
```bash
sudo apt-get install libsndfile1 ffmpeg
```

**macOS:**
```bash
brew install libsndfile ffmpeg
```

### CUDA Compatibility

For GPU acceleration, ensure PyTorch CUDA version matches your system CUDA version:

```bash
python -c "import torch; print(torch.version.cuda)"
nvidia-smi  # Check system CUDA version
```

Sources: [setup.py:37]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [speechtokenizer/__init__.py](speechtokenizer/__init__.py)

</details>



This document outlines the organization of the SpeechTokenizer package, detailing its modular structure, dependencies, and how the various components are organized within the codebase. For information about installation requirements, see [Installation and Setup](#1.1). For details about the core model architecture, see [Core Architecture](#2).

## Package Organization

The SpeechTokenizer package is structured as a hierarchical Python package with four main modules that separate concerns between model implementation, training infrastructure, neural network components, and quantization mechanisms.

## Package Structure Diagram

```mermaid
graph TB
    subgraph "speechtokenizer Package"
        INIT["__init__.py<br/>Main Exports"]
        MODEL["model.py<br/>SpeechTokenizer"]
        
        subgraph "speechtokenizer.modules"
            MODULES_INIT["modules/__init__.py"]
            SEANET["modules/seanet.py<br/>SEANetEncoder/Decoder"]
            CONV["modules/conv.py<br/>Conv1d Components"] 
            NORM["modules/norm.py<br/>Normalization Layers"]
        end
        
        subgraph "speechtokenizer.quantization"
            QUANT_INIT["quantization/__init__.py"]
            CORE_VQ["quantization/core_vq.py<br/>VectorQuantization"]
            RVQ["quantization/residual_vq.py<br/>ResidualVQ"]
        end
        
        subgraph "speechtokenizer.trainer"
            TRAINER_INIT["trainer/__init__.py"]
            SPT_TRAINER["trainer/speechtokenizer_trainer.py<br/>SpeechTokenizerTrainer"]
            DATASET["trainer/dataset.py<br/>audioDataset"]
            DISCRIMINATOR["trainer/discriminator.py<br/>MPD/MSD/MSTFTD"]
            LOSSES["trainer/losses.py<br/>Loss Functions"]
            OPTIMIZER["trainer/optimizer.py<br/>Optimizer Config"]
        end
    end
    
    INIT --> MODEL
    INIT --> SPT_TRAINER
    MODEL --> SEANET
    MODEL --> RVQ
    SPT_TRAINER --> DATASET
    SPT_TRAINER --> DISCRIMINATOR
    SPT_TRAINER --> LOSSES
    SPT_TRAINER --> OPTIMIZER
    RVQ --> CORE_VQ
```

Sources: [setup.py:36](), [speechtokenizer/__init__.py:1-4]()

## Main Package Structure

The package is organized into four primary submodules as defined in the setup configuration:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `speechtokenizer` | Core model implementation | `SpeechTokenizer` class |
| `speechtokenizer.modules` | Neural network building blocks | `SEANetEncoder`, `SEANetDecoder`, convolution layers |
| `speechtokenizer.quantization` | Vector quantization mechanisms | `ResidualVQ`, `VectorQuantization` |
| `speechtokenizer.trainer` | Training infrastructure | `SpeechTokenizerTrainer`, discriminators, loss functions |

Sources: [setup.py:36]()

## Core Exports and Entry Points

```mermaid
graph LR
    subgraph "Public API Surface"
        INIT_MODULE["speechtokenizer.__init__.py"]
        MAIN_EXPORTS["Main Exports"]
    end
    
    subgraph "Core Classes"
        ST_CLASS["SpeechTokenizer<br/>from .model"]
        STT_CLASS["SpeechTokenizerTrainer<br/>from .trainer"]
    end
    
    subgraph "Usage Patterns"
        INFERENCE["Inference Usage<br/>tokenizer = SpeechTokenizer()"]
        TRAINING["Training Usage<br/>trainer = SpeechTokenizerTrainer()"]
    end
    
    INIT_MODULE --> MAIN_EXPORTS
    MAIN_EXPORTS --> ST_CLASS
    MAIN_EXPORTS --> STT_CLASS
    ST_CLASS --> INFERENCE
    STT_CLASS --> TRAINING
```

The main package exposes two primary classes through its `__init__.py`:

- **`SpeechTokenizer`**: The core model class for encoding and decoding speech
- **`SpeechTokenizerTrainer`**: The training orchestrator for model training

Sources: [speechtokenizer/__init__.py:1-2]()

## Dependencies and Requirements

The package has a comprehensive set of dependencies that support different aspects of the system:

### Core Dependencies

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **Deep Learning** | `torch`, `torchaudio` | Core neural network framework and audio processing |
| **Numerical Computing** | `numpy`, `scipy` | Mathematical operations and scientific computing |
| **Audio Processing** | `soundfile` | Audio file I/O operations |
| **Tensor Operations** | `einops` | Enhanced tensor operations and reshaping |
| **Model Hub** | `huggingface-hub` | Model loading and sharing infrastructure |
| **Optimization** | `lion_pytorch` | Advanced optimizer implementation |
| **Training Infrastructure** | `accelerate` | Multi-GPU and distributed training support |
| **Visualization** | `matplotlib` | Training metrics and audio visualization |

Sources: [setup.py:37]()

## Module Dependencies Flow

```mermaid
graph TD
    subgraph "External Dependencies"
        TORCH["torch<br/>torchaudio"]
        NUMPY["numpy<br/>scipy"]
        HF["huggingface-hub"]
        AUDIO["soundfile"]
        UTILS["einops<br/>matplotlib"]
        OPT["lion_pytorch<br/>accelerate"]
    end
    
    subgraph "speechtokenizer Package"
        MODEL_MOD["speechtokenizer.model<br/>SpeechTokenizer"]
        MODULES_MOD["speechtokenizer.modules<br/>Neural Components"]
        QUANT_MOD["speechtokenizer.quantization<br/>Vector Quantization"]
        TRAINER_MOD["speechtokenizer.trainer<br/>Training System"]
    end
    
    TORCH --> MODEL_MOD
    TORCH --> MODULES_MOD
    TORCH --> QUANT_MOD
    TORCH --> TRAINER_MOD
    
    NUMPY --> MODEL_MOD
    NUMPY --> TRAINER_MOD
    
    HF --> MODEL_MOD
    AUDIO --> TRAINER_MOD
    UTILS --> MODEL_MOD
    UTILS --> TRAINER_MOD
    OPT --> TRAINER_MOD
    
    MODULES_MOD --> MODEL_MOD
    QUANT_MOD --> MODEL_MOD
    MODEL_MOD --> TRAINER_MOD
```

Sources: [setup.py:37](), [speechtokenizer/__init__.py:1-2]()

## Version Management

The package version is managed through a centralized approach where the version string is defined in the main `__init__.py` file and dynamically read by the setup script:

- **Version Definition**: [speechtokenizer/__init__.py:4]()
- **Version Reading**: [setup.py:11-16]()
- **Current Version**: `1.0.0`

This approach ensures version consistency across the package and simplifies version updates.

Sources: [setup.py:11-16](), [speechtokenizer/__init__.py:4]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speechtokenizer/model.py](speechtokenizer/model.py)

</details>



This document explains the fundamental architecture of the SpeechTokenizer model, focusing on its encoder-decoder structure with Residual Vector Quantization (RVQ) and the separation of semantic and timbre tokens. For implementation details of specific components, see [Neural Network Components](#2.3). For training-specific architecture, see [Training System](#3).

## Architecture Overview

The SpeechTokenizer follows an encoder-decoder architecture with a hierarchical tokenization approach using Residual Vector Quantization. The model separates speech into semantic tokens (content information) and timbre tokens (voice characteristics) across different quantization layers.

### High-Level Architecture

```mermaid
graph TD
    input["Raw Audio Waveform<br/>(batch, channels, timesteps)"]
    
    subgraph "SpeechTokenizer Model"
        encoder["SEANetEncoder<br/>self.encoder"]
        transform["Linear Transform<br/>self.transform"]
        quantizer["ResidualVectorQuantizer<br/>self.quantizer"]
        decoder["SEANetDecoder<br/>self.decoder"]
        
        subgraph "Token Separation"
            sem_tokens["Semantic Tokens<br/>RVQ Layer 0<br/>Content Information"]
            timbre_tokens["Timbre Tokens<br/>RVQ Layers 1+<br/>Voice Characteristics"]
        end
    end
    
    output["Reconstructed Audio<br/>(batch, channels, timesteps)"]
    codes["Discrete Codes<br/>(n_q, batch, timesteps)"]
    features["Semantic Features<br/>(batch, timesteps, dimension)"]
    
    input --> encoder
    encoder --> quantizer
    quantizer --> sem_tokens
    quantizer --> timbre_tokens
    quantizer --> decoder
    quantizer --> codes
    sem_tokens --> transform
    transform --> features
    decoder --> output
```

Sources: [speechtokenizer/model.py:14-51](), [README.md:6-8]()

## Core Components

The `SpeechTokenizer` class integrates four main architectural components that work together to achieve speech tokenization:

| Component | Class | Purpose | Configuration |
|-----------|-------|---------|---------------|
| Encoder | `SEANetEncoder` | Converts audio to latent representations | `n_filters`, `dimension`, `strides` |
| Quantizer | `ResidualVectorQuantizer` | Hierarchical vector quantization | `n_q`, `codebook_size`, `dimension` |
| Transform | `nn.Linear` or `nn.Identity` | Dimension alignment for semantic features | `semantic_dimension` |
| Decoder | `SEANetDecoder` | Reconstructs audio from quantized features | `n_filters`, `dimension`, `strides` |

Sources: [speechtokenizer/model.py:25-50]()

### Component Initialization

```mermaid
graph LR
    config["Config Dictionary"]
    
    subgraph "Component Creation"
        enc_init["SEANetEncoder<br/>n_filters, dimension, ratios"]
        quant_init["ResidualVectorQuantizer<br/>dimension, n_q, bins"]
        trans_init["Linear Transform<br/>dimension → semantic_dimension"]
        dec_init["SEANetDecoder<br/>n_filters, dimension, ratios"]
    end
    
    config --> enc_init
    config --> quant_init  
    config --> trans_init
    config --> dec_init
    
    enc_init --> encoder_obj["self.encoder"]
    quant_init --> quantizer_obj["self.quantizer"]
    trans_init --> transform_obj["self.transform"]
    dec_init --> decoder_obj["self.decoder"]
```

Sources: [speechtokenizer/model.py:25-50]()

## Forward Pass and Token Separation

The SpeechTokenizer processes audio through multiple stages, with the RVQ mechanism enabling hierarchical token separation:

### Forward Pass Flow

```mermaid
sequenceDiagram
    participant Input as "Audio Input<br/>(B,C,T)"
    participant Encoder as "SEANetEncoder<br/>self.encoder"
    participant RVQ as "ResidualVectorQuantizer<br/>self.quantizer"
    participant Transform as "self.transform"
    participant Decoder as "SEANetDecoder<br/>self.decoder"
    
    Input->>Encoder: forward(x)
    Encoder->>RVQ: encoded features (B,D,T)
    RVQ->>RVQ: quantize with n_q layers
    
    Note over RVQ: Layer 0: Semantic tokens<br/>Layers 1+: Timbre tokens
    
    RVQ->>Transform: quantized_list[0] → features
    RVQ->>Decoder: quantized (sum of all layers)
    Decoder->>Input: reconstructed audio (B,C,T)
    
    RVQ-->>Input: codes (n_q,B,T)
    Transform-->>Input: semantic features (B,T,D)
```

Sources: [speechtokenizer/model.py:80-111]()

### Token Type Separation

The hierarchical structure of RVQ enables semantic and timbre separation:

```mermaid
graph TD
    audio_input["Audio Input"]
    encoder_out["Encoder Output<br/>Continuous Features"]
    
    subgraph "Residual Vector Quantization"
        rvq_layer0["RVQ Layer 0<br/>Primary Quantization"]
        rvq_layer1["RVQ Layer 1<br/>Residual Quantization"]
        rvq_layern["RVQ Layer n<br/>Final Residual"]
        
        residual1["Residual 1"]
        residualn["Residual n"]
    end
    
    subgraph "Token Types"
        semantic["Semantic Tokens<br/>codes[0,:,:]<br/>Content Information"]
        timbre["Timbre Tokens<br/>codes[1:,:,:]<br/>Voice Characteristics"]
    end
    
    audio_input --> encoder_out
    encoder_out --> rvq_layer0
    rvq_layer0 --> semantic
    rvq_layer0 --> residual1
    residual1 --> rvq_layer1
    rvq_layer1 --> timbre
    rvq_layer1 --> residualn
    residualn --> rvq_layern
    rvq_layern --> timbre
```

Sources: [README.md:98-99](), [speechtokenizer/model.py:107-109]()

## Model Interface Methods

The `SpeechTokenizer` class provides three primary interface methods for different use cases:

### Encoding and Decoding Methods

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `encode()` | Audio waveform | Discrete codes | Extract token indices |
| `decode()` | Discrete codes | Audio waveform | Reconstruct from tokens |
| `forward()` | Audio waveform | Audio + features + loss | Full forward pass |

```mermaid
graph LR
    subgraph "Encoding Path"
        encode_in["Audio<br/>(B,C,T)"] --> encode_method["encode()"]
        encode_method --> codes_out["Codes<br/>(n_q,B,T)"]
    end
    
    subgraph "Decoding Path"  
        codes_in["Codes<br/>(n_q,B,T)"] --> decode_method["decode()"]
        decode_method --> audio_out["Audio<br/>(B,C,T)"]
    end
    
    subgraph "Training Path"
        train_in["Audio<br/>(B,C,T)"] --> forward_method["forward()"]
        forward_method --> train_out1["Reconstructed Audio"]
        forward_method --> train_out2["Commitment Loss"]
        forward_method --> train_out3["Semantic Features"]
    end
```

Sources: [speechtokenizer/model.py:136-162, 164-184, 80-111]()

## Integration Points

The SpeechTokenizer architecture integrates with external components for training and semantic supervision:

### External Integration Architecture

```mermaid
graph TB
    subgraph "SpeechTokenizer Core"
        st_model["SpeechTokenizer<br/>model.py"]
        semantic_features["Semantic Features<br/>self.transform output"]
    end
    
    subgraph "External Teachers"
        hubert["HuBERT Model<br/>Semantic Teacher"]
        hubert_features["HuBERT Features<br/>768-dim representations"]
    end
    
    subgraph "Training Infrastructure"
        trainer["SpeechTokenizerTrainer"]
        discriminators["Multiple Discriminators<br/>MPD, MSD, MSTFTD"]
    end
    
    hubert --> hubert_features
    hubert_features -.->|"Distillation Loss"| semantic_features
    st_model --> trainer
    discriminators --> trainer
    semantic_features --> trainer
```

Sources: [README.md:7-8, 114-115](), [speechtokenizer/model.py:108-109]()

The core architecture enables disentangled representation learning where semantic tokens capture content information while timbre tokens preserve voice characteristics, facilitating flexible speech synthesis and manipulation applications.

---

# Page: SpeechTokenizer Model

# SpeechTokenizer Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/model.py](speechtokenizer/model.py)
- [speechtokenizer/modules/seanet.py](speechtokenizer/modules/seanet.py)

</details>



This document details the implementation of the core `SpeechTokenizer` model, which performs neural audio compression through encoder-decoder architecture with residual vector quantization. The model encodes audio waveforms into discrete tokens and reconstructs them back to audio, enabling both semantic and acoustic representation learning.

For information about the quantization mechanism, see [Residual Vector Quantization](#2.2). For training procedures, see [SpeechTokenizerTrainer](#3.1).

## Model Architecture Overview

The `SpeechTokenizer` model implements an encoder-decoder architecture with residual vector quantization (RVQ) for neural audio codec functionality. The model separates speech into semantic tokens (content) and timbre tokens (voice characteristics) through multi-layer quantization.

```mermaid
graph TD
    subgraph "SpeechTokenizer Architecture"
        Input["Audio Waveform<br/>(batch, channels, timesteps)"]
        
        subgraph "Encoding Pipeline"
            Encoder["SEANetEncoder<br/>Convolutional downsampling"]
            Transform["Linear Transform<br/>Dimension matching"]
            Quantizer["ResidualVectorQuantizer<br/>Multi-layer quantization"]
        end
        
        subgraph "Token Outputs"
            SemanticTokens["Semantic Tokens<br/>Layer 0 (content)"]
            TimbreTokens["Timbre Tokens<br/>Layers 1+ (voice)"]
            Codes["Discrete Codes<br/>(n_q, batch, timesteps)"]
        end
        
        subgraph "Decoding Pipeline"
            Decoder["SEANetDecoder<br/>Convolutional upsampling"]
            Output["Reconstructed Audio<br/>(batch, channels, timesteps)"]
        end
        
        Losses["commit_loss<br/>VQ regularization"]
    end
    
    Input --> Encoder
    Encoder --> Quantizer
    Quantizer --> SemanticTokens
    Quantizer --> TimbreTokens
    Quantizer --> Codes
    Quantizer --> Transform
    Transform --> Decoder
    Quantizer --> Decoder
    Decoder --> Output
    Quantizer --> Losses
```

**Sources:** [speechtokenizer/model.py:14-51](), [speechtokenizer/model.py:80-111]()

## Core Components

### SpeechTokenizer Class

The `SpeechTokenizer` class serves as the main model interface, orchestrating the encoding, quantization, and decoding processes. It inherits from `nn.Module` and integrates all components into a unified architecture.

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `SEANetEncoder` | Downsamples audio to latent representation |
| `quantizer` | `ResidualVectorQuantizer` | Multi-layer discrete tokenization |
| `decoder` | `SEANetDecoder` | Reconstructs audio from quantized features |
| `transform` | `nn.Linear` or `nn.Identity` | Dimension matching for semantic features |

```mermaid
graph LR
    subgraph "SpeechTokenizer.__init__"
        Config["config: dict<br/>Model parameters"]
        
        subgraph "Component Initialization"
            InitEncoder["SEANetEncoder<br/>filters, dimension, ratios"]
            InitQuantizer["ResidualVectorQuantizer<br/>dimension, n_q, bins"]
            InitDecoder["SEANetDecoder<br/>filters, dimension, ratios"]
            InitTransform["Linear/Identity<br/>semantic_dimension"]
        end
        
        subgraph "Configuration Parameters"
            SampleRate["sample_rate"]
            NumQuantizers["n_q"]
            DownsampleRate["downsample_rate"]
        end
    end
    
    Config --> InitEncoder
    Config --> InitQuantizer
    Config --> InitDecoder
    Config --> InitTransform
    Config --> SampleRate
    Config --> NumQuantizers
    Config --> DownsampleRate
```

**Sources:** [speechtokenizer/model.py:15-51]()

### SEANet Encoder

The `SEANetEncoder` performs convolutional downsampling with residual blocks and optional LSTM layers. It transforms audio waveforms into dense latent representations suitable for quantization.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_filters` | 32 | Base convolution channel count |
| `dimension` | 128 | Output feature dimension |
| `ratios` | [8,5,4,2] | Downsampling ratios per layer |
| `lstm` | 2 | Number of LSTM layers |
| `n_residual_layers` | 1 | Residual blocks per downsampling stage |

```mermaid
graph TD
    subgraph "SEANetEncoder Forward Pass"
        AudioInput["Audio Input<br/>(batch, 1, timesteps)"]
        
        subgraph "Initial Convolution"
            InitConv["SConv1d<br/>1 → n_filters"]
        end
        
        subgraph "Downsampling Stages"
            Stage1["Stage 1: ratio=8<br/>SEANetResnetBlock + SConv1d"]
            Stage2["Stage 2: ratio=5<br/>SEANetResnetBlock + SConv1d"] 
            Stage3["Stage 3: ratio=4<br/>SEANetResnetBlock + SConv1d"]
            Stage4["Stage 4: ratio=2<br/>SEANetResnetBlock + SConv1d"]
        end
        
        subgraph "Final Processing"
            LSTM["SLSTM<br/>Bidirectional optional"]
            FinalConv["SConv1d<br/>→ dimension"]
        end
        
        EncodedOutput["Encoded Features<br/>(batch, dimension, time_steps)"]
    end
    
    AudioInput --> InitConv
    InitConv --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> LSTM
    LSTM --> FinalConv
    FinalConv --> EncodedOutput
```

**Sources:** [speechtokenizer/modules/seanet.py:85-164]()

### SEANet Decoder

The `SEANetDecoder` performs the inverse operation of the encoder, upsampling quantized features back to audio waveforms through transposed convolutions and residual blocks.

```mermaid
graph TD
    subgraph "SEANetDecoder Forward Pass"
        QuantizedInput["Quantized Features<br/>(batch, dimension, time_steps)"]
        
        subgraph "Initial Processing"
            InitDecConv["SConv1d<br/>dimension → mult*n_filters"]
            DecLSTM["SLSTM<br/>Optional bidirectional"]
        end
        
        subgraph "Upsampling Stages"
            DecStage1["Stage 1: ratio=8<br/>SConvTranspose1d + SEANetResnetBlock"]
            DecStage2["Stage 2: ratio=5<br/>SConvTranspose1d + SEANetResnetBlock"]
            DecStage3["Stage 3: ratio=4<br/>SConvTranspose1d + SEANetResnetBlock"]
            DecStage4["Stage 4: ratio=2<br/>SConvTranspose1d + SEANetResnetBlock"]
        end
        
        subgraph "Final Output"
            FinalDecConv["SConv1d<br/>n_filters → channels"]
        end
        
        AudioOutput["Reconstructed Audio<br/>(batch, 1, timesteps)"]
    end
    
    QuantizedInput --> InitDecConv
    InitDecConv --> DecLSTM
    DecLSTM --> DecStage1
    DecStage1 --> DecStage2
    DecStage2 --> DecStage3
    DecStage3 --> DecStage4
    DecStage4 --> FinalDecConv
    FinalDecConv --> AudioOutput
```

**Sources:** [speechtokenizer/modules/seanet.py:167-258]()

## Key Methods and Data Flow

### Forward Pass

The `forward` method implements the complete encode-quantize-decode pipeline, returning reconstructed audio, commitment loss, and semantic features.

```mermaid
graph TD
    subgraph "SpeechTokenizer.forward"
        ForwardInput["x: torch.tensor<br/>(batch, channels, timesteps)"]
        
        subgraph "Parameters"
            NQ["n_q: int<br/>Number of quantizers"]
            Layers["layers: list[int]<br/>RVQ layers to return"]
        end
        
        subgraph "Processing Steps"
            EncodeStep["e = self.encoder(x)"]
            QuantizeStep["quantized, codes, commit_loss,<br/>quantized_list = self.quantizer(e)"]
            TransformStep["feature = self.transform(<br/>rearrange(quantized_list[0]))"]
            DecodeStep["o = self.decoder(quantized)"]
        end
        
        subgraph "Outputs"
            ReconAudio["o: torch.tensor<br/>Reconstructed audio"]
            CommitLoss["commit_loss: torch.tensor<br/>VQ regularization"]
            SemanticFeat["feature: torch.tensor<br/>Semantic features"]
        end
    end
    
    ForwardInput --> EncodeStep
    EncodeStep --> QuantizeStep
    QuantizeStep --> TransformStep
    QuantizeStep --> DecodeStep
    DecodeStep --> ReconAudio
    QuantizeStep --> CommitLoss
    TransformStep --> SemanticFeat
```

**Sources:** [speechtokenizer/model.py:80-111]()

### Encode Method

The `encode` method extracts discrete codes from audio without reconstruction, useful for tokenization-only applications.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `x` | `torch.tensor` | Input audio waveform |
| `n_q` | `int` | Number of quantizer layers to use |
| `st` | `int` | Starting quantizer index |

**Return:** `codes` tensor with shape `(n_q, batch, timesteps)`

**Sources:** [speechtokenizer/model.py:136-162]()

### Decode Method

The `decode` method reconstructs audio from discrete codes, enabling generation from tokenized representations.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `codes` | `torch.tensor` | Discrete codes `(n_q, batch, timesteps)` |
| `st` | `int` | Starting quantizer index |

**Return:** `o` tensor with reconstructed audio `(batch, channels, timesteps)`

**Sources:** [speechtokenizer/model.py:164-184]()

## Model Loading and Configuration

### Checkpoint Loading

The `load_from_checkpoint` class method enables loading pre-trained models from configuration and checkpoint files.

```mermaid
graph LR
    subgraph "SpeechTokenizer.load_from_checkpoint"
        ConfigPath["config_path: str<br/>JSON configuration file"]
        CkptPath["ckpt_path: str<br/>Model checkpoint file"]
        
        subgraph "Loading Process"
            LoadConfig["json.load(config_path)"]
            CreateModel["cls(cfg)"]
            LoadParams["torch.load(ckpt_path)"]
            LoadState["model.load_state_dict(params)"]
        end
        
        LoadedModel["Loaded SpeechTokenizer<br/>Ready for inference"]
    end
    
    ConfigPath --> LoadConfig
    CkptPath --> LoadParams
    LoadConfig --> CreateModel
    LoadParams --> LoadState
    CreateModel --> LoadState
    LoadState --> LoadedModel
```

**Sources:** [speechtokenizer/model.py:52-77]()

### Configuration Parameters

The model accepts various configuration parameters that control architecture and behavior:

| Parameter | Purpose | Type |
|-----------|---------|------|
| `n_filters` | Base convolution channels | int |
| `dimension` | Latent feature dimension | int |
| `semantic_dimension` | Semantic feature dimension | int |
| `strides` | Downsampling ratios | list[int] |
| `n_q` | Number of quantizer layers | int |
| `codebook_size` | Quantizer vocabulary size | int |
| `sample_rate` | Audio sampling rate | int |
| `lstm_layers` | LSTM layer count | int |
| `bidirectional` | Bidirectional LSTM | bool |

**Sources:** [speechtokenizer/model.py:25-50]()

---

# Page: Residual Vector Quantization

# Residual Vector Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/quantization/__init__.py](speechtokenizer/quantization/__init__.py)
- [speechtokenizer/quantization/core_vq.py](speechtokenizer/quantization/core_vq.py)
- [speechtokenizer/quantization/vq.py](speechtokenizer/quantization/vq.py)

</details>



This document covers the Residual Vector Quantization (RVQ) system in SpeechTokenizer, which is responsible for discretizing continuous speech representations into tokens. RVQ enables efficient compression and reconstruction of speech features through multiple layers of vector quantization. For information about how RVQ integrates into the overall SpeechTokenizer model, see [SpeechTokenizer Model](#2.1).

## Overview

The RVQ system implements a hierarchical quantization scheme where multiple vector quantizers are applied sequentially to progressively encode the residual information from previous quantization stages. This approach allows for fine-grained control over compression rates and reconstruction quality.

```mermaid
graph TD
    subgraph "RVQ Architecture"
        Input["Input Features<br/>(B, D, T)"]
        
        subgraph "Quantization Layers"
            VQ1["VectorQuantization Layer 1<br/>Semantic Information"]
            VQ2["VectorQuantization Layer 2<br/>Timbre Information"]  
            VQ3["VectorQuantization Layer 3<br/>Fine Details"]
            VQN["VectorQuantization Layer N<br/>Residual Details"]
        end
        
        subgraph "Outputs"
            Codes["Quantized Codes<br/>(N_Q, B, T)"]
            Quantized["Reconstructed Features<br/>(B, D, T)"]
            Loss["Commitment Loss"]
        end
        
        Input --> VQ1
        VQ1 -->|"Residual"| VQ2
        VQ2 -->|"Residual"| VQ3
        VQ3 -->|"..."| VQN
        
        VQ1 --> Codes
        VQ2 --> Codes  
        VQ3 --> Codes
        VQN --> Codes
        
        VQ1 --> Quantized
        VQ2 --> Quantized
        VQ3 --> Quantized
        VQN --> Quantized
        
        VQ1 --> Loss
        VQ2 --> Loss
        VQ3 --> Loss
        VQN --> Loss
    end
```

Sources: [speechtokenizer/quantization/core_vq.py:314-367](), [speechtokenizer/quantization/vq.py:28-109]()

## Core Components

The RVQ system is built from several key components that work together to perform quantization:

```mermaid
graph TB
    subgraph "ResidualVectorQuantizer Interface"
        RVQ_Main["ResidualVectorQuantizer<br/>Main API Interface"]
        RVQ_Core["ResidualVectorQuantization<br/>Core Implementation"]
    end
    
    subgraph "Vector Quantization Layer"
        VQ["VectorQuantization<br/>Single Quantizer"]
        ProjectIn["project_in<br/>Linear(dim, codebook_dim)"]
        ProjectOut["project_out<br/>Linear(codebook_dim, dim)"]
    end
    
    subgraph "Codebook Management"
        Codebook["EuclideanCodebook<br/>Embedding Storage"]
        ClusterSize["cluster_size<br/>EMA Tracking"]
        EmbedAvg["embed_avg<br/>Moving Average"]
        DeadCode["Dead Code Detection<br/>threshold_ema_dead_code"]
    end
    
    subgraph "Initialization"
        KMeans["K-means Initialization<br/>kmeans()"]
        UniformInit["Uniform Initialization<br/>uniform_init()"]
    end
    
    RVQ_Main --> RVQ_Core
    RVQ_Core --> VQ
    VQ --> ProjectIn
    VQ --> ProjectOut
    VQ --> Codebook
    
    Codebook --> ClusterSize
    Codebook --> EmbedAvg
    Codebook --> DeadCode
    
    Codebook -.->|"kmeans_init=True"| KMeans
    Codebook -.->|"kmeans_init=False"| UniformInit
```

Sources: [speechtokenizer/quantization/vq.py:28-67](), [speechtokenizer/quantization/core_vq.py:232-312](), [speechtokenizer/quantization/core_vq.py:97-230]()

### ResidualVectorQuantizer

The main interface class that provides high-level quantization operations:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dimension` | int | 256 | Dimension of the codebooks |
| `n_q` | int | 8 | Number of residual vector quantizers |
| `bins` | int | 1024 | Codebook size |
| `decay` | float | 0.99 | EMA decay for codebook updates |
| `kmeans_init` | bool | True | Whether to use k-means initialization |
| `kmeans_iters` | int | 50 | K-means initialization iterations |
| `threshold_ema_dead_code` | int | 2 | Threshold for dead code replacement |

Sources: [speechtokenizer/quantization/vq.py:41-67]()

### EuclideanCodebook

The core codebook implementation that manages embedding vectors and handles quantization:

- **Embedding Storage**: Maintains learnable embedding vectors via `self.embed` buffer
- **EMA Updates**: Uses exponential moving averages for stable codebook learning via `self.embed_avg` and `self.cluster_size`
- **Dead Code Management**: Automatically replaces unused codes when their usage falls below `threshold_ema_dead_code`
- **K-means Initialization**: Optionally initializes codebook centers using k-means clustering on the first batch

Sources: [speechtokenizer/quantization/core_vq.py:97-230]()

## Quantization Process

The RVQ process involves sequential quantization across multiple layers, where each layer quantizes the residual from the previous layer:

```mermaid
graph TD
    subgraph "Forward Pass Flow"
        X0["Input x<br/>(B, D, T)"]
        
        subgraph "Layer 1"
            Q1["Quantize x"]
            QOut1["q1 (quantized)"]
            R1["residual1 = x - q1"]
        end
        
        subgraph "Layer 2" 
            Q2["Quantize residual1"]
            QOut2["q2 (quantized)"]
            R2["residual2 = residual1 - q2"]
        end
        
        subgraph "Layer N"
            QN["Quantize residualN-1"]
            QOutN["qN (quantized)"]
        end
        
        Sum["Final Output<br/>sum(q1 + q2 + ... + qN)"]
        Codes["Stacked Codes<br/>(N_Q, B, T)"]
        
        X0 --> Q1
        Q1 --> QOut1
        Q1 --> R1
        
        R1 --> Q2
        Q2 --> QOut2
        Q2 --> R2
        
        R2 -.-> QN
        QN --> QOutN
        
        QOut1 --> Sum
        QOut2 --> Sum
        QOutN --> Sum
        
        QOut1 --> Codes
        QOut2 --> Codes
        QOutN --> Codes
    end
```

Sources: [speechtokenizer/quantization/core_vq.py:324-345]()

### Encoding Process

The encoding process converts continuous features to discrete codes:

1. **Input Preprocessing**: Reshape input from `(B, D, T)` to `(B, T, D)` via `rearrange(x, "b d n -> b n d")`
2. **Projection**: Apply `project_in` linear layer if codebook dimension differs from input dimension  
3. **Distance Computation**: Calculate Euclidean distances to all codebook entries via `preprocess()` and `quantize()`
4. **Index Selection**: Select nearest codebook entry using `dist.max(dim=-1).indices`
5. **Sequential Quantization**: Apply process to residuals across all `n_q` quantizer layers

Sources: [speechtokenizer/quantization/core_vq.py:347-358](), [speechtokenizer/quantization/core_vq.py:280-284]()

### Decoding Process

The decoding process reconstructs features from discrete codes:

1. **Embedding Lookup**: Convert indices to embeddings using `F.embedding(embed_ind, self.embed)`
2. **Projection**: Apply `project_out` linear layer to match output dimension
3. **Accumulation**: Sum quantized outputs from all layers: `quantized_out = quantized_out + quantized`
4. **Reshape**: Convert output from `(B, T, D)` to `(B, D, T)` via `rearrange(quantize, "b n d -> b d n")`

Sources: [speechtokenizer/quantization/core_vq.py:360-366](), [speechtokenizer/quantization/core_vq.py:286-290]()

## Training and Optimization

The RVQ system includes several mechanisms for stable and efficient training:

```mermaid
graph TB
    subgraph "Training Components"
        subgraph "Loss Functions"
            CommitLoss["Commitment Loss<br/>MSE(quantized.detach(), input)"]
            StraightThrough["Straight-Through Estimator<br/>x + (quantized - x).detach()"]
        end
        
        subgraph "Codebook Updates"
            EMA["Exponential Moving Average<br/>embed_avg, cluster_size"]
            LaplaceSmoothie["Laplace Smoothing<br/>laplace_smoothing()"]
            Normalize["Codebook Normalization<br/>embed_avg / cluster_size"]
        end
        
        subgraph "Dead Code Management"
            ExpireCheck["Check cluster_size < threshold"]
            SampleReplace["Replace with sample_vectors()"]
            Broadcast["Sync across workers<br/>broadcast_tensors()"]
        end
    end
    
    CommitLoss --> StraightThrough
    EMA --> LaplaceSmoothie
    LaplaceSmoothie --> Normalize
    ExpireCheck --> SampleReplace
    SampleReplace --> Broadcast
```

Sources: [speechtokenizer/quantization/core_vq.py:299-311](), [speechtokenizer/quantization/core_vq.py:215-228](), [speechtokenizer/quantization/core_vq.py:157-167]()

### Commitment Loss

The commitment loss encourages the encoder output to stay close to the quantized representation:
- **Formula**: `F.mse_loss(quantized.detach(), x)` 
- **Weight**: Controlled by `commitment_weight` parameter
- **Purpose**: Prevents encoder from moving representations too far from codebook

Sources: [speechtokenizer/quantization/core_vq.py:305-307]()

### Exponential Moving Average Updates

During training, codebook embeddings are updated using EMA to ensure stability:
- **Cluster Size**: `ema_inplace(self.cluster_size, embed_onehot.sum(0), self.decay)`
- **Embedding Average**: `ema_inplace(self.embed_avg, embed_sum.t(), self.decay)`  
- **Normalization**: `self.embed_avg / cluster_size.unsqueeze(1)`

Sources: [speechtokenizer/quantization/core_vq.py:219-227]()

### Dead Code Replacement

Unused codebook entries are automatically replaced to maintain codebook utilization:
- **Detection**: Codes with `cluster_size < threshold_ema_dead_code` are marked as expired
- **Replacement**: Expired codes are replaced with random samples from the current batch
- **Synchronization**: Updates are broadcast across distributed training workers

Sources: [speechtokenizer/quantization/core_vq.py:157-167]()

## API Reference

### Key Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `forward()` | `x`, `n_q`, `layers` | `quantized`, `codes`, `loss`, `quantized_list` | Full quantization with loss computation |
| `encode()` | `x`, `n_q`, `st` | `codes` | Convert features to discrete codes |
| `decode()` | `codes`, `st` | `quantized` | Convert codes back to features |

### QuantizedResult Dataclass

The `QuantizedResult` dataclass contains quantization outputs:
- `quantized`: Reconstructed continuous representation
- `codes`: Discrete token indices for each quantizer layer  
- `bandwidth`: Bandwidth usage in kb/s per batch item
- `penalty`: Optional quantization penalty term
- `metrics`: Dictionary of additional metrics

Sources: [speechtokenizer/quantization/vq.py:19-26](), [speechtokenizer/quantization/vq.py:69-109]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/modules/__init__.py](speechtokenizer/modules/__init__.py)
- [speechtokenizer/modules/conv.py](speechtokenizer/modules/conv.py)
- [speechtokenizer/modules/lstm.py](speechtokenizer/modules/lstm.py)
- [speechtokenizer/modules/norm.py](speechtokenizer/modules/norm.py)

</details>



This document covers the fundamental neural network building blocks used throughout the SpeechTokenizer architecture. These components provide normalized convolutions, padding utilities, recurrent layers, and other primitives that form the foundation of the encoder-decoder structure.

For information about how these components are assembled into complete models, see [SpeechTokenizer Model](#2.1). For details about the training system that uses these components, see [Training System](#3).

## Overview

The neural network components are organized into several categories of reusable building blocks that handle common operations like convolution with normalization, padding for causal inference, and recurrent processing of sequential data.

```mermaid
graph TB
    subgraph "Neural Network Components"
        subgraph "Convolution Components"
            NormConv1d["NormConv1d<br/>1D Conv + Normalization"]
            NormConv2d["NormConv2d<br/>2D Conv + Normalization"] 
            NormConvTranspose1d["NormConvTranspose1d<br/>1D Transposed Conv + Normalization"]
            NormConvTranspose2d["NormConvTranspose2d<br/>2D Transposed Conv + Normalization"]
            SConv1d["SConv1d<br/>1D Conv + Padding + Normalization"]
            SConvTranspose1d["SConvTranspose1d<br/>1D Transposed Conv + Padding + Normalization"]
        end
        
        subgraph "Normalization Components"
            ConvLayerNorm["ConvLayerNorm<br/>LayerNorm for Convolutions"]
            WeightNorm["weight_norm<br/>Weight Normalization"]
            SpectralNorm["spectral_norm<br/>Spectral Normalization"]
            GroupNorm["GroupNorm<br/>Group Normalization"]
        end
        
        subgraph "Recurrent Components"
            SLSTM["SLSTM<br/>Simplified LSTM for Conv Data"]
        end
        
        subgraph "Utility Functions"
            pad1d["pad1d<br/>1D Padding with Reflection"]
            unpad1d["unpad1d<br/>1D Padding Removal"]
            padding_utils["get_extra_padding_for_conv1d<br/>pad_for_conv1d"]
        end
    end
    
    subgraph "Higher-Level Models"
        SEANetEncoder["SEANetEncoder<br/>Complete Encoder Architecture"]
        SEANetDecoder["SEANetDecoder<br/>Complete Decoder Architecture"]
    end
    
    NormConv1d --> SEANetEncoder
    NormConvTranspose1d --> SEANetDecoder
    SConv1d --> SEANetEncoder
    SConvTranspose1d --> SEANetDecoder
    SLSTM --> SEANetEncoder
    SLSTM --> SEANetDecoder
    ConvLayerNorm --> NormConv1d
    ConvLayerNorm --> NormConvTranspose1d
    pad1d --> SConv1d
    unpad1d --> SConvTranspose1d
```

**Sources:** [speechtokenizer/modules/__init__.py:10-21]()

## Convolution Components

The convolution components provide normalized convolution operations with various padding strategies and normalization techniques.

### Basic Normalized Convolutions

The `NormConv1d`, `NormConv2d`, `NormConvTranspose1d`, and `NormConvTranspose2d` classes wrap standard PyTorch convolution layers with configurable normalization.

| Component | Purpose | Normalization Options |
|-----------|---------|----------------------|
| `NormConv1d` | 1D convolution + normalization | weight_norm, spectral_norm, layer_norm, time_group_norm |
| `NormConv2d` | 2D convolution + normalization | weight_norm, spectral_norm, layer_norm, time_group_norm |
| `NormConvTranspose1d` | 1D transposed convolution + normalization | weight_norm, spectral_norm, layer_norm, time_group_norm |
| `NormConvTranspose2d` | 2D transposed convolution + normalization | weight_norm, spectral_norm, layer_norm, time_group_norm |

```mermaid
graph LR
    input["Input Tensor"] --> conv["Convolution Layer"]
    conv --> param_norm["Parametrization Norm<br/>(weight_norm/spectral_norm)"]
    param_norm --> norm_module["Normalization Module<br/>(LayerNorm/GroupNorm/Identity)"]
    norm_module --> output["Output Tensor"]
    
    subgraph "Normalization Application"
        apply_param["apply_parametrization_norm()"]
        get_norm["get_norm_module()"]
    end
    
    conv -.-> apply_param
    norm_module -.-> get_norm
```

**Sources:** [speechtokenizer/modules/conv.py:108-173](), [speechtokenizer/modules/conv.py:25-52]()

### Advanced Convolutions with Padding

The `SConv1d` and `SConvTranspose1d` classes extend the basic normalized convolutions with sophisticated padding handling for causal and non-causal scenarios.

#### SConv1d Architecture

```mermaid
graph TB
    input["Input Tensor<br/>[B, C, T]"] --> padding_calc["Calculate Padding<br/>padding_total = (kernel_size - 1) * dilation - (stride - 1)"]
    padding_calc --> causal_check{"Causal Mode?"}
    
    causal_check -->|Yes| left_pad["Left Padding Only<br/>pad1d(x, (padding_total, extra_padding))"]
    causal_check -->|No| asym_pad["Asymmetric Padding<br/>padding_left = padding_total - padding_right<br/>padding_right = padding_total // 2"]
    
    left_pad --> norm_conv["NormConv1d<br/>Convolution + Normalization"]
    asym_pad --> norm_conv
    norm_conv --> output["Output Tensor"]
    
    subgraph "Padding Modes"
        reflect_mode["reflect<br/>(default)"]
        zero_mode["zero"]
        other_modes["other F.pad modes"]
    end
```

**Sources:** [speechtokenizer/modules/conv.py:175-211]()

#### SConvTranspose1d Architecture

```mermaid
graph TB
    input["Input Tensor"] --> convtr["NormConvTranspose1d<br/>Transposed Convolution + Normalization"]
    convtr --> padding_calc["Calculate Padding<br/>padding_total = kernel_size - stride"]
    
    padding_calc --> causal_check{"Causal Mode?"}
    causal_check -->|Yes| trim_calc["Calculate Trim<br/>padding_right = ceil(padding_total * trim_right_ratio)<br/>padding_left = padding_total - padding_right"]
    causal_check -->|No| asym_trim["Asymmetric Trim<br/>padding_right = padding_total // 2<br/>padding_left = padding_total - padding_right"]
    
    trim_calc --> unpad["unpad1d(y, (padding_left, padding_right))"]
    asym_trim --> unpad
    unpad --> output["Output Tensor"]
```

**Sources:** [speechtokenizer/modules/conv.py:213-253]()

## Normalization Components

### ConvLayerNorm

The `ConvLayerNorm` class adapts PyTorch's `LayerNorm` for convolutional data by rearranging dimensions before and after normalization.

```mermaid
graph LR
    input["Input Tensor<br/>[B, C, T]"] --> rearrange1["einops.rearrange<br/>'b ... t -> b t ...'"]
    rearrange1 --> layer_norm["LayerNorm<br/>Standard PyTorch LayerNorm"]
    layer_norm --> rearrange2["einops.rearrange<br/>'b t ... -> b ... t'"]
    rearrange2 --> output["Output Tensor<br/>[B, C, T]"]
```

**Sources:** [speechtokenizer/modules/norm.py:16-29]()

### Normalization Strategy Selection

The normalization system uses a unified interface to select between different normalization techniques:

| Normalization Type | Implementation | Causal Support |
|-------------------|----------------|----------------|
| `none` | `nn.Identity()` | ✓ |
| `weight_norm` | `torch.nn.utils.weight_norm` | ✓ |
| `spectral_norm` | `torch.nn.utils.spectral_norm` | ✓ |
| `layer_norm` | `ConvLayerNorm` | ✓ |
| `time_group_norm` | `nn.GroupNorm(1, channels)` | ✗ |

**Sources:** [speechtokenizer/modules/conv.py:21-52]()

## Recurrent Components

### SLSTM

The `SLSTM` (Simplified LSTM) class provides LSTM functionality optimized for convolutional data layouts, handling the tensor permutations automatically.

```mermaid
graph TB
    input["Input Tensor<br/>[B, C, T]<br/>Convolutional Layout"] --> permute1["Permute to LSTM Layout<br/>[T, B, C]"]
    permute1 --> lstm["nn.LSTM<br/>dimension -> dimension<br/>num_layers, bidirectional"]
    lstm --> bidirectional_check{"Bidirectional?"}
    
    bidirectional_check -->|Yes| repeat_input["Repeat Input<br/>x = x.repeat(1, 1, 2)"]
    bidirectional_check -->|No| skip_check{"Skip Connection?"}
    repeat_input --> skip_check
    
    skip_check -->|Yes| residual["y = y + x<br/>Add Residual Connection"]
    skip_check -->|No| permute2["Permute to Conv Layout<br/>[B, C, T]"]
    residual --> permute2
    permute2 --> output["Output Tensor<br/>[B, C, T]"]
```

**Sources:** [speechtokenizer/modules/lstm.py:12-32]()

## Utility Functions

### Padding Utilities

The padding system provides sophisticated padding calculations for maintaining proper sequence lengths through convolution operations.

```mermaid
graph TB
    subgraph "Padding Calculation Flow"
        get_extra["get_extra_padding_for_conv1d()<br/>Calculate extra padding needed"]
        pad_for_conv["pad_for_conv1d()<br/>Apply calculated padding"]
        pad1d_func["pad1d()<br/>Enhanced F.pad with reflection handling"]
        unpad1d_func["unpad1d()<br/>Remove padding from output"]
    end
    
    subgraph "Key Calculations"
        calc1["n_frames = (length - kernel_size + padding_total) / stride + 1"]
        calc2["ideal_length = (ceil(n_frames) - 1) * stride + (kernel_size - padding_total)"]
        calc3["extra_padding = ideal_length - length"]
    end
    
    get_extra --> calc1
    calc1 --> calc2
    calc2 --> calc3
    calc3 --> pad_for_conv
    pad_for_conv --> pad1d_func
```

**Sources:** [speechtokenizer/modules/conv.py:54-106]()

## Component Integration Architecture

The neural network components integrate together to form the complete SpeechTokenizer architecture:

```mermaid
graph TD
    subgraph "Component Usage in SpeechTokenizer"
        subgraph "Encoder Path"
            audio_in["Audio Input"] --> sconv_enc["SConv1d Layers<br/>Downsampling"]
            sconv_enc --> slstm_enc["SLSTM<br/>Sequential Processing"]
            slstm_enc --> norm_conv_enc["NormConv1d<br/>Feature Transformation"]
        end
        
        subgraph "Decoder Path"
            norm_conv_dec["NormConv1d<br/>Feature Transformation"] --> slstm_dec["SLSTM<br/>Sequential Processing"]
            slstm_dec --> sconvtr_dec["SConvTranspose1d Layers<br/>Upsampling"]
            sconvtr_dec --> audio_out["Audio Output"]
        end
        
        subgraph "Shared Components"
            padding_utils["Padding Utilities<br/>pad1d, unpad1d"]
            norm_components["Normalization<br/>ConvLayerNorm, weight_norm"]
        end
    end
    
    sconv_enc -.-> padding_utils
    sconvtr_dec -.-> padding_utils
    norm_conv_enc -.-> norm_components
    norm_conv_dec -.-> norm_components
    slstm_enc -.-> norm_components
    slstm_dec -.-> norm_components
```

**Sources:** [speechtokenizer/modules/__init__.py:10-21](), [speechtokenizer/modules/conv.py:175-253](), [speechtokenizer/modules/lstm.py:12-32]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speechtokenizer/trainer/__init__.py](speechtokenizer/trainer/__init__.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document covers the training infrastructure for the SpeechTokenizer model, including the adversarial training setup, loss functions, optimization strategies, and data processing pipeline. The training system is built around the `SpeechTokenizerTrainer` class which orchestrates the entire training process using multiple discriminators and various loss functions.

For information about the core model architecture being trained, see [Core Architecture](#2). For details about data preprocessing and HuBERT representation extraction, see [Data Processing](#4).

## Training Architecture Overview

The SpeechTokenizer training system employs an adversarial training approach with a generator-discriminator setup. The generator is the `SpeechTokenizer` model itself, while multiple discriminators provide adversarial supervision from different perspectives.

```mermaid
graph TB
    subgraph "Generator Training"
        SpeechTokenizer["SpeechTokenizer<br/>(Generator)"]
        GenOptim["optim_g<br/>(AdamW Optimizer)"]
        GenSched["scheduler_g<br/>(CosineAnnealingLR)"]
    end
    
    subgraph "Discriminator Training"
        MPD["MultiPeriodDiscriminator<br/>(Temporal Analysis)"]
        MSD["MultiScaleDiscriminator<br/>(Multi-Resolution)"]
        MSTFTD["MultiScaleSTFTDiscriminator<br/>(Frequency Domain)"]
        DiscOptim["optim_d<br/>(AdamW Optimizer)"]
        DiscSched["scheduler_d<br/>(CosineAnnealingLR)"]
    end
    
    subgraph "Training Orchestration"
        Trainer["SpeechTokenizerTrainer<br/>(Main Training Loop)"]
        Accelerator["Accelerator<br/>(Distributed Training)"]
        DataLoader["get_dataloader<br/>(Data Pipeline)"]
    end
    
    subgraph "Loss Computation"
        MelLoss["mel_loss<br/>(Perceptual Quality)"]
        ReconLoss["recon_loss<br/>(L1 Waveform)"]
        AdvLoss["adversarial_loss<br/>(Fool Discriminators)"]
        DistillLoss["distill_loss<br/>(Semantic Alignment)"]
        CommitLoss["loss_q<br/>(VQ Commitment)"]
        DiscLoss["discriminator_loss<br/>(Real vs Fake)"]
        FeatLoss["feature_loss<br/>(Intermediate Features)"]
    end
    
    Trainer --> SpeechTokenizer
    Trainer --> MPD
    Trainer --> MSD
    Trainer --> MSTFTD
    Trainer --> Accelerator
    Trainer --> DataLoader
    
    SpeechTokenizer --> MelLoss
    SpeechTokenizer --> ReconLoss
    SpeechTokenizer --> AdvLoss
    SpeechTokenizer --> DistillLoss
    SpeechTokenizer --> CommitLoss
    
    MPD --> DiscLoss
    MSD --> DiscLoss
    MSTFTD --> DiscLoss
    MPD --> FeatLoss
    MSD --> FeatLoss
    MSTFTD --> FeatLoss
    
    GenOptim --> SpeechTokenizer
    GenSched --> GenOptim
    DiscOptim --> MPD
    DiscOptim --> MSD
    DiscOptim --> MSTFTD
    DiscSched --> DiscOptim
```

Sources: [speechtokenizer/trainer/trainer.py:57-429](), [README.md:111-165]()

## Core Training Components

### SpeechTokenizerTrainer

The `SpeechTokenizerTrainer` class serves as the central orchestrator for the entire training process. It manages both generator and discriminator training in an adversarial setup.

| Component | Type | Purpose |
|-----------|------|---------|
| `generator` | `SpeechTokenizer` | The main model being trained |
| `discriminators` | `dict` | Collection of discriminator models |
| `optim_g` | `torch.optim.AdamW` | Generator optimizer |
| `optim_d` | `torch.optim.AdamW` | Discriminator optimizer |
| `scheduler_g` | `CosineAnnealingLR` | Generator learning rate scheduler |
| `scheduler_d` | `CosineAnnealingLR` | Discriminator learning rate scheduler |
| `accelerator` | `Accelerator` | Distributed training support |

The trainer initialization occurs in the `__init__` method which sets up all components, data loaders, optimizers, and training configuration parameters.

Sources: [speechtokenizer/trainer/trainer.py:57-224]()

### Training Loop Workflow

The training process follows a structured adversarial training loop where discriminators and generator are trained alternately:

```mermaid
graph TD
    Start["Training Loop Start"] --> LoadBatch["Load Batch<br/>(x, semantic_feature)"]
    LoadBatch --> GenForward["Generator Forward<br/>x_hat, loss_q, feature = generator(x)"]
    
    GenForward --> DiscTrain["Discriminator Training Phase"]
    
    subgraph "Discriminator Phase"
        DiscTrain --> ZeroDiscGrad["optim_d.zero_grad()"]
        ZeroDiscGrad --> DiscForward["Discriminator Forward<br/>(Real vs Fake Classification)"]
        DiscForward --> DiscLossComp["Compute discriminator_loss"]
        DiscLossComp --> DiscBackward["accelerator.backward(loss_disc_all)"]
        DiscBackward --> DiscStep["optim_d.step()"]
    end
    
    DiscStep --> GenTrain["Generator Training Phase"]
    
    subgraph "Generator Phase"
        GenTrain --> ZeroGenGrad["optim_g.zero_grad()"]
        ZeroGenGrad --> GenLossComp["Compute Combined Loss<br/>mel + recon + adversarial + distill + commit"]
        GenLossComp --> GenBackward["accelerator.backward(loss_generator_all)"]
        GenBackward --> GenStep["optim_g.step()"]
    end
    
    GenStep --> UpdateLR["Update Learning Rate<br/>(Warmup or Cosine Schedule)"]
    UpdateLR --> Validation["Validation & Checkpointing<br/>(Every save_model_steps)"]
    Validation --> NextBatch["Next Batch"]
    NextBatch --> LoadBatch
```

Sources: [speechtokenizer/trainer/trainer.py:302-423]()

## Loss Functions

The training system employs multiple loss functions that work together to train the SpeechTokenizer effectively:

### Generator Losses

| Loss Type | Function | Weight Parameter | Purpose |
|-----------|----------|------------------|---------|
| Mel-Spectrogram Loss | `mel_loss` | `mel_loss_lambdas` | Perceptual audio quality |
| Reconstruction Loss | `recon_loss` | `recon_loss_lambda` | L1 waveform reconstruction |
| Adversarial Loss | `adversarial_loss` | Implicit | Fool discriminators |
| Distillation Loss | `distill_loss` | `distill_loss_lambda` | Semantic alignment with HuBERT |
| Commitment Loss | `loss_q` | `commitment_loss_lambda` | Vector quantization regularization |

### Distillation Loss Types

The system supports two types of distillation loss controlled by the `distill_type` configuration:

```mermaid
graph LR
    subgraph "Distillation Loss Selection"
        Config["distill_type config"] --> DAxis["d_axis_distill_loss<br/>(Default)"]
        Config --> TAxis["t_axis_distill_loss<br/>(Alternative)"]
        
        TAxis --> LambdaSim["lambda_sim parameter<br/>(Similarity weight)"]
    end
    
    subgraph "HuBERT Alignment"
        SemanticFeature["semantic_feature<br/>(HuBERT representations)"] --> DistillLoss["distill_loss function"]
        GeneratorFeature["feature<br/>(Generator output)"] --> DistillLoss
        DistillLoss --> Alignment["Semantic Alignment Loss"]
    end
```

The loss computation occurs in the main training loop where all losses are combined:

```python
loss_generator_all = loss_feature + loss_adversarial + loss_mel + loss_q * self.commitment_loss_lambda + loss_recon * self.recon_loss_lambda + self.distill_loss_lambda * loss_distill
```

Sources: [speechtokenizer/trainer/trainer.py:110-127](), [speechtokenizer/trainer/trainer.py:341-346]()

## Data Loading Pipeline

### Dataset and DataLoader Setup

The training system uses the `audioDataset` class to handle audio file loading and preprocessing:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `audioDataset` | Training dataset | Loads audio files and semantic features |
| `get_dataloader` | Batch processing | Creates PyTorch DataLoader with batching |
| `segment_size` | Audio segmentation | Determines input audio length |
| `downsample_rate` | Rate matching | Matches model's expected input rate |

The data loading setup distinguishes between training and validation datasets:

```mermaid
graph TB
    subgraph "Training Data"
        TrainFiles["train_files<br/>(File list)"] --> TrainDataset["audioDataset<br/>(Training)"]
        TrainDataset --> TrainLoader["DataLoader<br/>(Batch training)"]
        TrainLoader --> SegmentSize["segment_size<br/>(Dynamic length)"]
    end
    
    subgraph "Validation Data"
        ValidFiles["valid_files<br/>(File list)"] --> ValidDataset["audioDataset<br/>(Validation)"]
        ValidDataset --> ValidLoader["DataLoader<br/>(Single samples)"]
        ValidLoader --> FixedLength["30 seconds<br/>(Fixed length)"]
    end
    
    subgraph "Data Configuration"
        SampleRate["sample_rate<br/>(Audio sampling rate)"]
        DownsampleRate["downsample_rate<br/>(Model rate matching)"]
        BatchSize["batch_size<br/>(Training batch size)"]
    end
    
    SampleRate --> TrainDataset
    SampleRate --> ValidDataset
    DownsampleRate --> TrainDataset
    DownsampleRate --> ValidDataset
    BatchSize --> TrainLoader
```

Each data file entry follows the format: `"<audio_file_path>\t<semantic_file_path>"` linking audio files with their pre-extracted HuBERT semantic representations.

Sources: [speechtokenizer/trainer/trainer.py:136-167]()

## Optimization and Scheduling

### Optimizer Configuration

Both generator and discriminator use AdamW optimizers with identical hyperparameters:

| Parameter | Configuration Source | Description |
|-----------|---------------------|-------------|
| Learning Rate | `cfg.get("learning_rate")` | Base learning rate |
| Weight Decay | `cfg.get("wd")` | L2 regularization |
| Betas | `cfg.get("betas")` | Adam momentum parameters |

### Learning Rate Scheduling

The system implements a two-phase learning rate schedule:

1. **Warmup Phase**: Linear interpolation from `initial_learning_rate` to `learning_rate`
2. **Cosine Annealing**: Cosine decay over the total training steps

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        Steps["Training Steps"] --> Warmup["Warmup Phase<br/>(steps < num_warmup_steps)"]
        Steps --> Cosine["Cosine Annealing<br/>(steps >= num_warmup_steps)"]
        
        Warmup --> LinearLR["Linear Interpolation<br/>initial_lr → lr"]
        Cosine --> CosineLR["CosineAnnealingLR<br/>T_max = num_train_steps"]
    end
    
    subgraph "Schedule Application"
        GenScheduler["scheduler_g<br/>(Generator)"] --> UpdateGenLR["Update Generator LR"]
        DiscScheduler["scheduler_d<br/>(Discriminator)"] --> UpdateDiscLR["Update Discriminator LR"]
    end
```

The total number of training steps is calculated as: `epochs * dataset_size // batch_size`

Sources: [speechtokenizer/trainer/trainer.py:169-192](), [speechtokenizer/trainer/trainer.py:285-290](), [speechtokenizer/trainer/trainer.py:409-421]()

## Distributed Training Support

The training system leverages the HuggingFace Accelerate library for distributed training capabilities:

| Component | Purpose |
|-----------|---------|
| `Accelerator` | Distributed training orchestration |
| `DistributedDataParallelKwargs` | DDP configuration |
| `DataLoaderConfiguration` | Data loading for distributed setup |
| `split_batches` | Batch splitting strategy |

All models, optimizers, schedulers, and data loaders are prepared through the accelerator's `prepare()` method to ensure proper distributed training setup.

Sources: [speechtokenizer/trainer/trainer.py:20](), [speechtokenizer/trainer/trainer.py:67-97](), [speechtokenizer/trainer/trainer.py:197-221]()

---

# Page: SpeechTokenizerTrainer

# SpeechTokenizerTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/trainer/__init__.py](speechtokenizer/trainer/__init__.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



The `SpeechTokenizerTrainer` class is the central orchestrator for training SpeechTokenizer models using adversarial training. It manages the complete training pipeline including generator and discriminator optimization, loss computation, validation, checkpointing, and distributed training coordination.

For information about the core SpeechTokenizer model architecture, see [SpeechTokenizer Model](#2.1). For details about discriminator models used in training, see [Discriminator Models](#3.2). For loss function implementations, see [Loss Functions](#3.3).

## Architecture Overview

The `SpeechTokenizerTrainer` coordinates multiple components in an adversarial training setup where a generator (SpeechTokenizer) is trained against multiple discriminators to produce high-quality speech reconstruction.

### Training System Architecture

```mermaid
graph TB
    subgraph "SpeechTokenizerTrainer"
        TRAINER["SpeechTokenizerTrainer<br/>Training Orchestrator"]
        
        subgraph "Model Components"
            GEN["generator<br/>SpeechTokenizer"]
            DISCS["discriminators<br/>Dict[str, Discriminator]"]
        end
        
        subgraph "Optimization"
            OPT_G["optim_g<br/>Generator Optimizer"]
            OPT_D["optim_d<br/>Discriminator Optimizer"]
            SCHED_G["scheduler_g<br/>CosineAnnealingLR"]
            SCHED_D["scheduler_d<br/>CosineAnnealingLR"]
        end
        
        subgraph "Data Pipeline"
            DS["ds<br/>audioDataset"]
            VALID_DS["valid_ds<br/>audioDataset"]
            DL["dl<br/>DataLoader"]
            VALID_DL["valid_dl<br/>DataLoader"]
        end
        
        subgraph "Infrastructure"
            ACCEL["accelerator<br/>Accelerator"]
            WRITER["writer<br/>SummaryWriter"]
            RESULTS["results_folder<br/>Path"]
        end
    end
    
    TRAINER --> GEN
    TRAINER --> DISCS
    TRAINER --> OPT_G
    TRAINER --> OPT_D
    TRAINER --> SCHED_G
    TRAINER --> SCHED_D
    TRAINER --> DS
    TRAINER --> VALID_DS
    TRAINER --> DL
    TRAINER --> VALID_DL
    TRAINER --> ACCEL
    TRAINER --> WRITER
    TRAINER --> RESULTS
```

Sources: [speechtokenizer/trainer/trainer.py:57-224]()

### Loss Function Integration

```mermaid
graph TD
    subgraph "Generator Losses"
        RECON["loss_recon<br/>recon_loss()"]
        MEL["loss_mel<br/>mel_loss()"]
        FEAT["loss_feature<br/>feature_loss()"]
        ADV["loss_adversarial<br/>adversarial_loss()"]
        DISTILL["loss_distill<br/>distill_loss()"]
        COMMIT["loss_q<br/>Commitment Loss"]
    end
    
    subgraph "Discriminator Loss"
        DISC["loss_disc_all<br/>discriminator_loss()"]
    end
    
    subgraph "Loss Computation"
        GEN_TOTAL["loss_generator_all<br/>Combined Generator Loss"]
        LAMBDAS["Loss Weights<br/>mel_loss_lambdas<br/>commitment_loss_lambda<br/>recon_loss_lambda<br/>distill_loss_lambda"]
    end
    
    RECON --> GEN_TOTAL
    MEL --> GEN_TOTAL
    FEAT --> GEN_TOTAL
    ADV --> GEN_TOTAL
    DISTILL --> GEN_TOTAL
    COMMIT --> GEN_TOTAL
    LAMBDAS --> GEN_TOTAL
```

Sources: [speechtokenizer/trainer/trainer.py:341-346]()

## Key Components

### Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `generator` | `SpeechTokenizer` | The main model being trained |
| `discriminators` | `dict` | Dictionary of discriminator models |
| `cfg` | `dict` | Configuration dictionary with training parameters |
| `accelerate_kwargs` | `dict` | Additional arguments for Accelerator setup |

Sources: [speechtokenizer/trainer/trainer.py:59-65]()

### Core Attributes

The trainer manages several critical attributes:

- **Model Components**: `generator`, `discriminators` store the neural network models
- **Optimization**: `optim_g`, `optim_d` for generator and discriminator optimizers, with `scheduler_g`, `scheduler_d` for learning rate scheduling
- **Data Handling**: `ds`, `valid_ds` for datasets and `dl`, `valid_dl` for data loaders
- **Training State**: `steps` tracks training progress, `best_dev_mel_loss` for model selection
- **Infrastructure**: `accelerator` for distributed training, `writer` for TensorBoard logging

Sources: [speechtokenizer/trainer/trainer.py:102-223]()

### Loss Configuration

The trainer configures multiple loss functions with learnable weights:

```python
# Loss lambdas configured from cfg
self.mel_loss_lambdas = cfg.get('mel_loss_lambdas')
self.commitment_loss_lambda = cfg.get('commitment_loss_lambda')
self.recon_loss_lambda = cfg.get('recon_loss_lambda')
self.distill_loss_lambda = cfg.get('distill_loss_lambda')
```

Multi-scale mel spectrograms are computed with different parameters for each scale, stored in `mel_loss_kwargs_list`.

Sources: [speechtokenizer/trainer/trainer.py:110-131]()

## Training Process

### Training Loop Flow

```mermaid
graph TD
    START["train() Method Start"]
    EPOCH["For Each Epoch"]
    BATCH["For Each Batch"]
    
    subgraph "Discriminator Training"
        FORWARD_D["Forward Pass with Detached x_hat"]
        LOSS_D["Compute discriminator_loss"]
        BACKWARD_D["Backward + optim_d.step()"]
    end
    
    subgraph "Generator Training"
        FORWARD_G["Forward Pass x, x_hat, feature"]
        LOSS_G["Compute All Generator Losses<br/>recon + mel + feature + adversarial + distill + commit"]
        BACKWARD_G["Backward + optim_g.step()"]
    end
    
    LOG["Logging (if step % log_steps)"]
    VALIDATE["Validation (if step % save_model_steps)"]
    SAVE["Save Checkpoint"]
    UPDATE_LR["Update Learning Rate"]
    
    START --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD_D
    FORWARD_D --> LOSS_D
    LOSS_D --> BACKWARD_D
    BACKWARD_D --> FORWARD_G
    FORWARD_G --> LOSS_G
    LOSS_G --> BACKWARD_G
    BACKWARD_G --> LOG
    LOG --> VALIDATE
    VALIDATE --> SAVE
    SAVE --> UPDATE_LR
    UPDATE_LR --> BATCH
```

Sources: [speechtokenizer/trainer/trainer.py:302-423]()

### Adversarial Training Steps

The training alternates between optimizing discriminators and the generator:

1. **Discriminator Step** [speechtokenizer/trainer/trainer.py:331-336]():
   - Forward pass with detached generator output
   - Compute discriminator loss for real vs fake classification
   - Backward pass and discriminator optimizer step

2. **Generator Step** [speechtokenizer/trainer/trainer.py:339-350]():
   - Forward pass through generator and discriminators
   - Compute multiple loss components
   - Combine losses with configured weights
   - Backward pass and generator optimizer step

## Validation and Checkpointing

### Validation Process

During validation [speechtokenizer/trainer/trainer.py:372-401](), the trainer:

- Sets generator to eval mode
- Processes validation dataset without gradients
- Computes mel error and distillation loss metrics
- Logs sample audio and spectrograms for monitoring
- Tracks best validation mel loss for model selection

### Checkpoint Management

The `save()` method [speechtokenizer/trainer/trainer.py:225-241]() handles:

- Saving best model based on validation mel loss
- Managing checkpoint history (keeping only `num_ckpt_keep` recent checkpoints)
- Storing complete training state including optimizers and schedulers

The `load()` method [speechtokenizer/trainer/trainer.py:243-264]() can restore:

- Model parameters for generator and discriminators
- Optimizer and scheduler states (if `restore_optimizer=True`)
- Training step counter and best validation loss

## Distributed Training Support

The trainer leverages Hugging Face Accelerate for distributed training:

- **Setup**: `Accelerator` with configurable `split_batches` and `DistributedDataParallelKwargs`
- **Model Preparation**: All models, optimizers, and data loaders are wrapped via `accelerator.prepare()`
- **Gradient Synchronization**: `accelerator.backward()` handles gradient accumulation across devices
- **Process Coordination**: `accelerator.wait_for_everyone()` ensures synchronization

Properties like `is_main`, `is_distributed`, and `device` provide convenient access to distributed training state.

Sources: [speechtokenizer/trainer/trainer.py:92-97](), [speechtokenizer/trainer/trainer.py:197-216](), [speechtokenizer/trainer/trainer.py:274-283]()

## Key Methods

### Core Training Methods

| Method | Purpose |
|--------|---------|
| `train()` | Main training loop with alternating discriminator/generator optimization |
| `continue_train()` | Resume training from latest checkpoint |
| `warmup(step)` | Learning rate warmup schedule implementation |

### State Management Methods

| Method | Purpose |
|--------|---------|
| `save(path, best_dev_mel_loss)` | Save training checkpoint with model selection |
| `load(path, restore_optimizer)` | Load checkpoint and optionally restore training state |
| `log(values, step, type)` | Log scalars, audio, or figures to TensorBoard |

### Utility Properties

| Property | Returns |
|----------|---------|
| `device` | Current device from accelerator |
| `is_main` | Whether current process is main process |
| `is_distributed` | Whether running in distributed mode |

Sources: [speechtokenizer/trainer/trainer.py:266-301]()

---

# Page: Discriminator Models

# Discriminator Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_example.py](scripts/train_example.py)
- [speechtokenizer/discriminators.py](speechtokenizer/discriminators.py)

</details>



This document covers the discriminator models used in the adversarial training setup of SpeechTokenizer. These models serve as the adversarial component that learns to distinguish between real and generated audio, providing training signals to improve the generator's quality. The discriminators operate across multiple temporal, spectral, and frequency domain perspectives to ensure comprehensive audio quality assessment.

For information about the training orchestration that coordinates these discriminators, see [SpeechTokenizerTrainer](#3.1). For details about the loss functions computed using discriminator outputs, see [Loss Functions](#3.3).

## Discriminator Architecture Overview

The SpeechTokenizer training system employs three complementary discriminator types that analyze audio from different perspectives. Each discriminator type contains multiple sub-discriminators operating at different scales or periods.

```mermaid
graph TB
    subgraph "Discriminator Ensemble"
        subgraph "MultiPeriodDiscriminator"
            MPD["MultiPeriodDiscriminator"]
            DP2["DiscriminatorP(period=2)"]
            DP3["DiscriminatorP(period=3)"]
            DP5["DiscriminatorP(period=5)"]
            DP7["DiscriminatorP(period=7)"]
            DP11["DiscriminatorP(period=11)"]
            
            MPD --> DP2
            MPD --> DP3
            MPD --> DP5
            MPD --> DP7
            MPD --> DP11
        end
        
        subgraph "MultiScaleDiscriminator"
            MSD["MultiScaleDiscriminator"]
            DS0["DiscriminatorS(spectral_norm)"]
            DS1["DiscriminatorS(scale=1)"]
            DS2["DiscriminatorS(scale=2)"]
            POOL1["AvgPool1d(4,2,pad=2)"]
            POOL2["AvgPool1d(4,2,pad=2)"]
            
            MSD --> DS0
            MSD --> DS1
            MSD --> DS2
            DS0 --> POOL1
            POOL1 --> DS1
            DS1 --> POOL2
            POOL2 --> DS2
        end
        
        subgraph "MultiScaleSTFTDiscriminator"
            MSTFTD["MultiScaleSTFTDiscriminator"]
            STFT1["DiscriminatorSTFT(n_fft=1024)"]
            STFT2["DiscriminatorSTFT(n_fft=2048)"]
            STFT3["DiscriminatorSTFT(n_fft=512)"]
            STFT4["DiscriminatorSTFT(n_fft=256)"]
            STFT5["DiscriminatorSTFT(n_fft=128)"]
            
            MSTFTD --> STFT1
            MSTFTD --> STFT2
            MSTFTD --> STFT3
            MSTFTD --> STFT4
            MSTFTD --> STFT5
        end
    end
    
    subgraph "Input Audio"
        REAL["Real Audio (y)"]
        FAKE["Generated Audio (y_hat)"]
    end
    
    subgraph "Outputs"
        LOGITS["Discriminator Logits"]
        FMAPS["Feature Maps"]
    end
    
    REAL --> MPD
    FAKE --> MPD
    REAL --> MSD
    FAKE --> MSD
    REAL --> MSTFTD
    FAKE --> MSTFTD
    
    MPD --> LOGITS
    MSD --> LOGITS
    MSTFTD --> LOGITS
    MPD --> FMAPS
    MSD --> FMAPS
    MSTFTD --> FMAPS
```

**Sources:** [speechtokenizer/discriminators.py:58-142](), [scripts/train_example.py:17]()

## Multi-Period Discriminator (MPD)

The `MultiPeriodDiscriminator` analyzes temporal patterns by reshaping 1D audio into 2D representations based on different periods. This approach captures periodic structures in speech that occur at different time scales.

### Architecture

The MPD consists of five `DiscriminatorP` sub-discriminators with periods 2, 3, 5, 7, and 11. Each sub-discriminator:

1. Reshapes input audio from shape `(B, C, T)` to `(B, C, T//period, period)` 
2. Applies reflection padding if necessary to make length divisible by period
3. Processes through five 2D convolutional layers with increasing channel dimensions
4. Outputs classification logits and intermediate feature maps

```mermaid
graph LR
    subgraph "DiscriminatorP Forward Pass"
        INPUT["Audio Input<br/>(B, C, T)"]
        RESHAPE["Reshape to 2D<br/>(B, C, T//period, period)"]
        
        subgraph "Convolutional Layers"
            CONV1["Conv2d: 1→32<br/>kernel=(5,1), stride=(3,1)"]
            CONV2["Conv2d: 32→128<br/>kernel=(5,1), stride=(3,1)"]
            CONV3["Conv2d: 128→512<br/>kernel=(5,1), stride=(3,1)"]
            CONV4["Conv2d: 512→1024<br/>kernel=(5,1), stride=(3,1)"]
            CONV5["Conv2d: 1024→1024<br/>kernel=(5,1), stride=(1,1)"]
        end
        
        CONV_POST["Conv2d: 1024→1<br/>kernel=(3,1), stride=(1,1)"]
        FLATTEN["Flatten Output"]
        
        LOGITS["Classification Logits"]
        FMAPS["Feature Maps"]
    end
    
    INPUT --> RESHAPE
    RESHAPE --> CONV1
    CONV1 --> CONV2
    CONV2 --> CONV3
    CONV3 --> CONV4
    CONV4 --> CONV5
    CONV5 --> CONV_POST
    CONV_POST --> FLATTEN
    FLATTEN --> LOGITS
    CONV1 --> FMAPS
    CONV2 --> FMAPS
    CONV3 --> FMAPS
    CONV4 --> FMAPS
    CONV5 --> FMAPS
    CONV_POST --> FMAPS
```

### Implementation Details

| Component | Configuration |
|-----------|---------------|
| Periods | [2, 3, 5, 7, 11] |
| Kernel Size | 5 |
| Stride | 3 |
| Normalization | Weight Norm |
| Activation | LeakyReLU (slope=0.1) |
| Channel Progression | 1 → 32 → 128 → 512 → 1024 → 1024 → 1 |

**Sources:** [speechtokenizer/discriminators.py:22-82]()

## Multi-Scale Discriminator (MSD)

The `MultiScaleDiscriminator` operates on audio at multiple temporal resolutions using average pooling downsampling. This captures features at different time scales and provides multi-resolution analysis.

### Architecture

The MSD contains three `DiscriminatorS` sub-discriminators:
1. First discriminator processes original resolution audio
2. Second discriminator processes audio downsampled by factor 2  
3. Third discriminator processes audio downsampled by factor 4

Each `DiscriminatorS` uses 1D convolutions with grouped operations for computational efficiency:

```mermaid
graph TB
    subgraph "MultiScaleDiscriminator Processing"
        AUDIO_IN["Input Audio"]
        
        subgraph "Scale 0 (Original)"
            DS0["DiscriminatorS<br/>(spectral_norm=True)"]
        end
        
        subgraph "Scale 1 (Downsampled x2)"
            POOL1["AvgPool1d(4, 2, pad=2)"]
            DS1["DiscriminatorS<br/>(weight_norm)"]
        end
        
        subgraph "Scale 2 (Downsampled x4)"
            POOL2["AvgPool1d(4, 2, pad=2)"]
            DS2["DiscriminatorS<br/>(weight_norm)"]
        end
        
        AUDIO_IN --> DS0
        AUDIO_IN --> POOL1
        POOL1 --> DS1
        DS1 --> POOL2
        POOL2 --> DS2
        
        DS0 --> OUT0["Logits + Features"]
        DS1 --> OUT1["Logits + Features"]
        DS2 --> OUT2["Logits + Features"]
    end
```

### DiscriminatorS Layer Configuration

| Layer | Input Channels | Output Channels | Kernel Size | Stride | Groups |
|-------|----------------|-----------------|-------------|--------|---------|
| Conv1 | 1 | 128 | 15 | 1 | 1 |
| Conv2 | 128 | 128 | 41 | 2 | 4 |
| Conv3 | 128 | 256 | 41 | 2 | 16 |
| Conv4 | 256 | 512 | 41 | 4 | 16 |
| Conv5 | 512 | 1024 | 41 | 4 | 16 |
| Conv6 | 1024 | 1024 | 41 | 1 | 16 |
| Conv7 | 1024 | 1024 | 5 | 1 | 16 |
| Conv_post | 1024 | 1 | 3 | 1 | 1 |

**Sources:** [speechtokenizer/discriminators.py:85-142]()

## Multi-Scale STFT Discriminator (MSTFTD)

The `MultiScaleSTFTDiscriminator` operates in the frequency domain by analyzing STFT spectrograms at multiple time-frequency resolutions. This provides complementary information to the time-domain discriminators.

### Architecture

The MSTFTD contains five `DiscriminatorSTFT` sub-discriminators with different FFT parameters:

| Sub-Discriminator | n_fft | hop_length | win_length |
|-------------------|-------|------------|------------|
| STFT1 | 1024 | 256 | 1024 |
| STFT2 | 2048 | 512 | 2048 |
| STFT3 | 512 | 128 | 512 |
| STFT4 | 256 | 64 | 256 |
| STFT5 | 128 | 32 | 128 |

### DiscriminatorSTFT Processing Pipeline

```mermaid
graph LR
    subgraph "DiscriminatorSTFT Forward Pass"
        AUDIO["Audio Input<br/>(B, 1, T)"]
        STFT["STFT Transform<br/>torchaudio.transforms.Spectrogram"]
        COMPLEX["Complex Spectrogram<br/>(B, 2, Freq, Frames)"]
        CONCAT["Concatenate Real/Imag<br/>(B, 2*in_channels, Freq, Frames)"]
        REARRANGE["Rearrange Dimensions<br/>(B, C, Time, Freq)"]
        
        subgraph "2D Convolution Stack"
            CONV_INIT["NormConv2d: 2→filters<br/>kernel=(3,9)"]
            CONV_LAYERS["Dilated Conv2d Layers<br/>dilations=[1,2,4]<br/>stride=(1,2)"]
            CONV_FINAL["NormConv2d: final_chs→final_chs<br/>kernel=(3,3)"]
        end
        
        CONV_POST["NormConv2d: final_chs→1<br/>kernel=(3,3)"]
        
        AUDIO --> STFT
        STFT --> COMPLEX
        COMPLEX --> CONCAT
        CONCAT --> REARRANGE
        REARRANGE --> CONV_INIT
        CONV_INIT --> CONV_LAYERS
        CONV_LAYERS --> CONV_FINAL
        CONV_FINAL --> CONV_POST
        
        CONV_POST --> LOGITS["Output Logits"]
        CONV_INIT --> FMAPS["Feature Maps"]
        CONV_LAYERS --> FMAPS
        CONV_FINAL --> FMAPS
    end
```

**Sources:** [speechtokenizer/discriminators.py:154-265]()

## Integration with Training System

The discriminators are instantiated and integrated into the training system through the `SpeechTokenizerTrainer`. Each discriminator receives both real audio (`y`) and generated audio (`y_hat`) and outputs:

1. **Logits**: Classification scores for real vs fake detection
2. **Feature Maps**: Intermediate representations used for feature matching loss

### Training Integration

```mermaid
graph TB
    subgraph "Training Integration"
        TRAINER["SpeechTokenizerTrainer"]
        GENERATOR["SpeechTokenizer (Generator)"]
        
        subgraph "Discriminator Dictionary"
            MPD_KEY["'mpd': MultiPeriodDiscriminator()"]
            MSD_KEY["'msd': MultiScaleDiscriminator()"]
            MSTFTD_KEY["'mstftd': MultiScaleSTFTDiscriminator(32)"]
        end
        
        subgraph "Forward Pass"
            REAL_AUDIO["Real Audio (y)"]
            FAKE_AUDIO["Generated Audio (y_hat)"]
        end
        
        subgraph "Discriminator Outputs"
            LOGITS_REAL["Real Logits"]
            LOGITS_FAKE["Fake Logits"]
            FMAPS_REAL["Real Feature Maps"]
            FMAPS_FAKE["Fake Feature Maps"]
        end
        
        TRAINER --> GENERATOR
        TRAINER --> MPD_KEY
        TRAINER --> MSD_KEY
        TRAINER --> MSTFTD_KEY
        
        REAL_AUDIO --> MPD_KEY
        REAL_AUDIO --> MSD_KEY
        REAL_AUDIO --> MSTFTD_KEY
        
        FAKE_AUDIO --> MPD_KEY
        FAKE_AUDIO --> MSD_KEY
        FAKE_AUDIO --> MSTFTD_KEY
        
        MPD_KEY --> LOGITS_REAL
        MSD_KEY --> LOGITS_REAL
        MSTFTD_KEY --> LOGITS_REAL
        
        MPD_KEY --> LOGITS_FAKE
        MSD_KEY --> LOGITS_FAKE
        MSTFTD_KEY --> LOGITS_FAKE
        
        MPD_KEY --> FMAPS_REAL
        MSD_KEY --> FMAPS_REAL
        MSTFTD_KEY --> FMAPS_REAL
        
        MPD_KEY --> FMAPS_FAKE
        MSD_KEY --> FMAPS_FAKE
        MSTFTD_KEY --> FMAPS_FAKE
    end
```

### Common Interface

All discriminators follow a consistent interface pattern:

- **Input**: `(y, y_hat)` - real and generated audio tensors
- **Output**: `(y_d_rs, y_d_gs, fmap_rs, fmap_gs)` - real logits, fake logits, real feature maps, fake feature maps
- **Activation**: LeakyReLU with slope 0.1 throughout all discriminators
- **Normalization**: Weight normalization (with spectral normalization for MSD scale 0)

**Sources:** [scripts/train_example.py:16-21](), [speechtokenizer/discriminators.py:11]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/trainer/loss.py](speechtokenizer/trainer/loss.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document describes the loss functions used in the SpeechTokenizer training system. The loss functions are responsible for training both the generator (SpeechTokenizer model) and discriminators in an adversarial setup, ensuring high-quality speech reconstruction while maintaining semantic consistency.

For information about the overall training orchestration, see [SpeechTokenizerTrainer](#3.1). For details about the discriminator models that work with these losses, see [Discriminator Models](#3.2).

## Overview

The SpeechTokenizer training system employs a comprehensive loss function framework that combines multiple objectives to achieve high-quality speech tokenization and reconstruction. The loss system operates within an adversarial training framework, where generator and discriminator losses are computed separately and optimized alternately.

### Loss Function Architecture

```mermaid
graph TD
    subgraph "Generator Loss Components"
        RECON["recon_loss<br/>L1 Waveform Loss"]
        MEL["mel_loss<br/>Multi-Scale Mel Loss"]
        ADV["adversarial_loss<br/>Generator Adversarial Loss"]
        FEAT["feature_loss<br/>Feature Matching Loss"]
        DISTILL["distill_loss<br/>Semantic Distillation Loss"]
        COMMIT["loss_q<br/>VQ Commitment Loss"]
    end
    
    subgraph "Discriminator Loss Components"
        DISC_LOSS["discriminator_loss<br/>Real/Fake Classification"]
    end
    
    subgraph "Input Data"
        AUDIO["x<br/>Ground Truth Audio"]
        AUDIO_HAT["x_hat<br/>Reconstructed Audio"]
        SEM_FEAT["semantic_feature<br/>HuBERT Features"]
        QUANT_FEAT["feature<br/>Quantized Features"]
    end
    
    subgraph "Discriminator Outputs"
        DISC_REAL["disc_real_outputs"]
        DISC_FAKE["disc_generated_outputs"]
        FEAT_REAL["fmap_r<br/>Real Feature Maps"]
        FEAT_FAKE["fmap_g<br/>Generated Feature Maps"]
    end
    
    AUDIO --> RECON
    AUDIO_HAT --> RECON
    AUDIO --> MEL
    AUDIO_HAT --> MEL
    DISC_FAKE --> ADV
    FEAT_REAL --> FEAT
    FEAT_FAKE --> FEAT
    QUANT_FEAT --> DISTILL
    SEM_FEAT --> DISTILL
    DISC_REAL --> DISC_LOSS
    DISC_FAKE --> DISC_LOSS
    
    classDef loss fill:#f9f9f9
    classDef input fill:#e8f5e8
    classDef output fill:#fff3e0
    
    class RECON,MEL,ADV,FEAT,DISTILL,COMMIT,DISC_LOSS loss
    class AUDIO,AUDIO_HAT,SEM_FEAT,QUANT_FEAT input
    class DISC_REAL,DISC_FAKE,FEAT_REAL,FEAT_FAKE output
```

Sources: [speechtokenizer/trainer/loss.py:48-96](), [speechtokenizer/trainer/trainer.py:330-346]()

## Reconstruction Losses

### Waveform Reconstruction Loss

The `recon_loss` function computes L1 distance between original and reconstructed waveforms to ensure faithful audio reconstruction at the sample level.

```mermaid
graph LR
    X["x<br/>Original Audio<br/>[B, C, T]"]
    X_HAT["x_hat<br/>Reconstructed Audio<br/>[B, C, T]"]
    LENGTH["length<br/>min(x.size(-1), x_hat.size(-1))"]
    L1["torch.nn.functional.l1_loss"]
    LOSS["L1 Reconstruction Loss"]
    
    X --> LENGTH
    X_HAT --> LENGTH
    X --> L1
    X_HAT --> L1
    LENGTH --> L1
    L1 --> LOSS
```

The loss handles variable-length sequences by truncating to the shorter length, ensuring robust training with different audio durations.

Sources: [speechtokenizer/trainer/loss.py:48-50]()

### Mel Spectrogram Loss

The `mel_loss` function computes L1 distance between mel spectrograms of original and reconstructed audio, providing perceptually-motivated supervision in the frequency domain.

```mermaid
graph TD
    subgraph "Mel Spectrogram Computation"
        X_MEL["mel_spectrogram(x.squeeze(1), **kwargs)"]
        X_HAT_MEL["mel_spectrogram(x_hat.squeeze(1), **kwargs)"]
    end
    
    subgraph "Loss Computation"
        LENGTH_MEL["length = min(x_mel.size(2), x_hat_mel.size(2))"]
        L1_MEL["torch.nn.functional.l1_loss"]
        MEL_LOSS["Mel Spectrogram Loss"]
    end
    
    X_MEL --> LENGTH_MEL
    X_HAT_MEL --> LENGTH_MEL
    X_MEL --> L1_MEL
    X_HAT_MEL --> L1_MEL
    LENGTH_MEL --> L1_MEL
    L1_MEL --> MEL_LOSS
```

The mel spectrogram computation uses configurable parameters for multi-scale analysis, with different resolutions specified in the training configuration.

Sources: [speechtokenizer/trainer/loss.py:52-56](), [speechtokenizer/trainer/trainer.py:121-130]()

## Adversarial Losses

### Discriminator Loss

The `discriminator_loss` function implements the discriminator objective using least-squares GAN loss, encouraging the discriminator to classify real audio as 1 and generated audio as 0.

```mermaid
graph TD
    subgraph "Real Audio Path"
        DISC_REAL["disc_real_outputs<br/>Discriminator outputs for real audio"]
        R_LOSS["r_loss = torch.mean((1-dr)**2)<br/>Real audio should be classified as 1"]
    end
    
    subgraph "Generated Audio Path"
        DISC_GEN["disc_generated_outputs<br/>Discriminator outputs for generated audio"]
        G_LOSS["g_loss = torch.mean(dg**2)<br/>Generated audio should be classified as 0"]
    end
    
    TOTAL_LOSS["Total Discriminator Loss<br/>r_loss + g_loss"]
    
    DISC_REAL --> R_LOSS
    DISC_GEN --> G_LOSS
    R_LOSS --> TOTAL_LOSS
    G_LOSS --> TOTAL_LOSS
```

Sources: [speechtokenizer/trainer/loss.py:67-74]()

### Adversarial Loss

The `adversarial_loss` function implements the generator's adversarial objective, encouraging the generator to fool the discriminators by producing outputs classified as real.

```mermaid
graph LR
    DISC_OUTPUTS["disc_outputs<br/>Discriminator outputs for generated audio"]
    LOSS_COMP["torch.mean((1-dg)**2)<br/>Generated audio should be classified as 1"]
    ADV_LOSS["Generator Adversarial Loss"]
    
    DISC_OUTPUTS --> LOSS_COMP
    LOSS_COMP --> ADV_LOSS
```

Sources: [speechtokenizer/trainer/loss.py:77-83]()

### Feature Matching Loss

The `feature_loss` function computes L1 distance between intermediate feature maps from discriminators, providing additional supervision for generating realistic audio characteristics.

```mermaid
graph TD
    subgraph "Feature Map Comparison"
        FMAP_R["fmap_r<br/>Feature maps from real audio"]
        FMAP_G["fmap_g<br/>Feature maps from generated audio"]
    end
    
    subgraph "Multi-Layer Loss"
        LAYER_LOSS["torch.mean(torch.abs(rl - gl))<br/>L1 loss per layer"]
        TOTAL_FEAT["Total Feature Loss * 2"]
    end
    
    FMAP_R --> LAYER_LOSS
    FMAP_G --> LAYER_LOSS
    LAYER_LOSS --> TOTAL_FEAT
```

The feature maps come from different layers of the discriminators, providing multi-level perceptual supervision.

Sources: [speechtokenizer/trainer/loss.py:58-64]()

## Semantic Losses

### Distillation Loss

The distillation loss aligns the quantized features from the SpeechTokenizer with semantic features from a pre-trained HuBERT model. Two variants are available:

#### D-Axis Distillation Loss

The `d_axis_distill_loss` computes cosine similarity along the feature dimension, encouraging semantic alignment.

```mermaid
graph TD
    subgraph "Feature Alignment"
        FEATURE["feature<br/>Quantized features from SpeechTokenizer"]
        TARGET["target_feature<br/>HuBERT semantic features"]
        N["n = min(feature.size(1), target_feature.size(1))"]
    end
    
    subgraph "Similarity Computation"
        COSINE["torch.nn.functional.cosine_similarity<br/>feature[:, :n], target_feature[:, :n], axis=1"]
        SIGMOID["torch.sigmoid(cosine_sim)"]
        LOG_LOSS["-torch.log(sigmoid_output).mean()"]
    end
    
    FEATURE --> N
    TARGET --> N
    FEATURE --> COSINE
    TARGET --> COSINE
    N --> COSINE
    COSINE --> SIGMOID
    SIGMOID --> LOG_LOSS
```

Sources: [speechtokenizer/trainer/loss.py:86-89]()

#### T-Axis Distillation Loss

The `t_axis_distill_loss` combines L1 loss and cosine similarity along the time dimension for more comprehensive semantic alignment.

Sources: [speechtokenizer/trainer/loss.py:91-96]()

## Loss Combination and Weighting

The training system combines multiple loss components with configurable weights to balance different training objectives.

### Generator Loss Combination

```mermaid
graph TD
    subgraph "Loss Components"
        L_FEAT["loss_feature<br/>Feature Matching"]
        L_ADV["loss_adversarial<br/>Adversarial"]
        L_MEL["loss_mel<br/>Multi-scale Mel"]
        L_Q["loss_q<br/>VQ Commitment"]
        L_RECON["loss_recon<br/>Waveform Reconstruction"]
        L_DISTILL["loss_distill<br/>Semantic Distillation"]
    end
    
    subgraph "Weighted Combination"
        LAMBDA_COMMIT["commitment_loss_lambda"]
        LAMBDA_RECON["recon_loss_lambda"]
        LAMBDA_DISTILL["distill_loss_lambda"]
        MEL_LAMBDAS["mel_loss_lambdas<br/>[λ₁, λ₂, λ₃]"]
    end
    
    L_GENERATOR["loss_generator_all<br/>Total Generator Loss"]
    
    L_FEAT --> L_GENERATOR
    L_ADV --> L_GENERATOR
    L_MEL --> L_GENERATOR
    L_Q --> LAMBDA_COMMIT
    LAMBDA_COMMIT --> L_GENERATOR
    L_RECON --> LAMBDA_RECON
    LAMBDA_RECON --> L_GENERATOR
    L_DISTILL --> LAMBDA_DISTILL
    LAMBDA_DISTILL --> L_GENERATOR
    MEL_LAMBDAS --> L_MEL
```

The final generator loss is computed as:
```
loss_generator_all = loss_feature + loss_adversarial + loss_mel + 
                    loss_q * commitment_loss_lambda + 
                    loss_recon * recon_loss_lambda + 
                    distill_loss_lambda * loss_distill
```

Sources: [speechtokenizer/trainer/trainer.py:110-114](), [speechtokenizer/trainer/trainer.py:341-346]()

### Multi-Scale Mel Loss Configuration

The mel loss is computed at multiple scales with different resolutions, providing supervision across different temporal granularities.

| Scale | n_fft | hop_size | win_size |
|-------|-------|----------|----------|
| 1     | n_fft | hop_size | win_size |
| 2     | n_fft/2 | hop_size/2 | win_size/2 |
| 3     | n_fft/4 | hop_size/4 | win_size/4 |

Sources: [speechtokenizer/trainer/trainer.py:121-127]()

## Integration with Training Process

The loss functions are integrated into the training loop through the `SpeechTokenizerTrainer`, which handles the alternating optimization of generator and discriminator parameters.

### Training Step Flow

```mermaid
graph TD
    subgraph "Forward Pass"
        AUDIO_BATCH["Audio Batch<br/>(x, semantic_feature)"]
        GEN_FORWARD["x_hat, loss_q, feature = generator(x)"]
    end
    
    subgraph "Discriminator Step"
        DISC_FORWARD["discriminator_outputs = discriminators(x, x_hat.detach())"]
        DISC_LOSS_COMP["loss_disc_all = sum(discriminator_loss)"]
        DISC_BACKWARD["accelerator.backward(loss_disc_all)"]
        DISC_STEP["optim_d.step()"]
    end
    
    subgraph "Generator Step"
        GEN_DISC_FORWARD["discriminator_outputs = discriminators(x, x_hat)"]
        ALL_LOSSES["Compute all generator losses"]
        GEN_LOSS_COMP["loss_generator_all = combine losses"]
        GEN_BACKWARD["accelerator.backward(loss_generator_all)"]
        GEN_STEP["optim_g.step()"]
    end
    
    AUDIO_BATCH --> GEN_FORWARD
    GEN_FORWARD --> DISC_FORWARD
    DISC_FORWARD --> DISC_LOSS_COMP
    DISC_LOSS_COMP --> DISC_BACKWARD
    DISC_BACKWARD --> DISC_STEP
    DISC_STEP --> GEN_DISC_FORWARD
    GEN_DISC_FORWARD --> ALL_LOSSES
    ALL_LOSSES --> GEN_LOSS_COMP
    GEN_LOSS_COMP --> GEN_BACKWARD
    GEN_BACKWARD --> GEN_STEP
```

The discriminator parameters are updated first with detached generator outputs to prevent gradients from flowing back to the generator. Then the generator is updated with all loss components to improve reconstruction quality and fool the discriminators.

Sources: [speechtokenizer/trainer/trainer.py:330-350]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/trainer/optimizer.py](speechtokenizer/trainer/optimizer.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document covers the optimization strategies and learning rate scheduling used during SpeechTokenizer training. The optimization system manages separate optimizers for the generator and discriminator components, implements cosine annealing with warmup, and provides parameter grouping for weight decay.

For information about the overall training orchestration, see [SpeechTokenizerTrainer](#3.1). For details about loss computation, see [Loss Functions](#3.3).

## Optimizer Configuration

The SpeechTokenizer training system uses separate optimizers for the generator and discriminator components to enable adversarial training. The optimizer configuration supports multiple optimizer types including AdamW, Adam, and Lion.

```mermaid
graph TB
    subgraph "Optimizer Setup"
        CONFIG["Configuration"] --> OPT_FUNC["get_optimizer()"]
        
        subgraph "Generator Optimization"
            GEN_PARAMS["generator.parameters()"] --> OPT_G["optim_g: AdamW/Adam/Lion"]
            OPT_G --> SCHED_G["scheduler_g: CosineAnnealingLR"]
        end
        
        subgraph "Discriminator Optimization"
            DISC_PARAMS["discriminators.parameters()"] --> OPT_D["optim_d: AdamW/Adam/Lion"]
            OPT_D --> SCHED_D["scheduler_d: CosineAnnealingLR"]
        end
        
        subgraph "Parameter Grouping"
            PARAMS["Model Parameters"] --> WD_PARAMS["Weight Decay Params<br/>ndim >= 2"]
            PARAMS --> NO_WD_PARAMS["No Weight Decay Params<br/>ndim < 2"]
        end
    end
    
    OPT_FUNC --> OPT_G
    OPT_FUNC --> OPT_D
    WD_PARAMS --> OPT_G
    NO_WD_PARAMS --> OPT_G
    WD_PARAMS --> OPT_D
    NO_WD_PARAMS --> OPT_D
```

The `get_optimizer` function in [speechtokenizer/trainer/optimizer.py:11-41]() provides flexible optimizer creation with parameter grouping for weight decay. Parameters are separated based on dimensionality - parameters with `ndim >= 2` receive weight decay while lower-dimensional parameters (typically biases and layer norm parameters) do not.

The trainer initializes two separate optimizers:
- Generator optimizer: optimizes `SpeechTokenizer` parameters [speechtokenizer/trainer/trainer.py:174-179]()
- Discriminator optimizer: optimizes all discriminator parameters using `itertools.chain` [speechtokenizer/trainer/trainer.py:181-186]()

Sources: [speechtokenizer/trainer/optimizer.py:11-41](), [speechtokenizer/trainer/trainer.py:174-186]()

## Learning Rate Scheduling

The training system implements cosine annealing learning rate scheduling with a linear warmup phase. The scheduling operates independently for generator and discriminator optimizers.

| Component | Type | Configuration |
|-----------|------|---------------|
| Warmup | Linear | `num_warmup_steps` steps from `initial_learning_rate` to `learning_rate` |
| Main Schedule | Cosine Annealing | `T_max = num_train_steps` |
| Calculation | `num_train_steps = epochs * len(dataset) / batch_size` | [speechtokenizer/trainer/trainer.py:190]() |

```mermaid
graph TB
    subgraph "Learning Rate Schedule"
        WARMUP["Warmup Phase<br/>warmup()"] --> CHECK{"step < num_warmup_steps?"}
        CHECK -->|Yes| LINEAR["Linear Interpolation<br/>initial_lr → learning_rate"]
        CHECK -->|No| COSINE["CosineAnnealingLR<br/>scheduler.step()"]
        
        LINEAR --> APPLY_LR["Apply LR to param_groups"]
        COSINE --> APPLY_LR
        
        subgraph "Schedule Parameters"
            INITIAL_LR["initial_learning_rate"]
            TARGET_LR["learning_rate"]
            WARMUP_STEPS["num_warmup_steps"]
            TOTAL_STEPS["T_max = num_train_steps"]
        end
    end
```

The warmup implementation uses linear interpolation: [speechtokenizer/trainer/trainer.py:285-289]()

```python
def warmup(self, step):
    if step < self.num_warmup_steps:
        return self.initial_lr + (self.lr - self.initial_lr) * step / self.num_warmup_steps
    else:
        return self.lr
```

Sources: [speechtokenizer/trainer/trainer.py:285-289](), [speechtokenizer/trainer/trainer.py:188-192]()

## Training Loop Integration

The optimization system integrates into the training loop with separate update steps for discriminators and generator, following the GAN training paradigm.

```mermaid
graph TB
    subgraph "Training Step Optimization Flow"
        BATCH["Batch Data"] --> FORWARD["Forward Pass<br/>generator(x)"]
        
        subgraph "Discriminator Update"
            FORWARD --> ZERO_D["optim_d.zero_grad()"]
            ZERO_D --> DISC_LOSS["Discriminator Loss<br/>discriminator_loss()"]
            DISC_LOSS --> BACKWARD_D["accelerator.backward(loss_disc_all)"]
            BACKWARD_D --> STEP_D["optim_d.step()"]
        end
        
        subgraph "Generator Update"
            STEP_D --> ZERO_G["optim_g.zero_grad()"]
            ZERO_G --> GEN_LOSS["Generator Loss<br/>Combined Losses"]
            GEN_LOSS --> BACKWARD_G["accelerator.backward(loss_generator_all)"]
            BACKWARD_G --> STEP_G["optim_g.step()"]
        end
        
        subgraph "Learning Rate Update"
            STEP_G --> LR_CHECK{"step < warmup_steps?"}
            LR_CHECK -->|Yes| WARMUP_LR["Apply warmup LR<br/>warmup(step)"]
            LR_CHECK -->|No| SCHED_STEP["scheduler_g.step()<br/>scheduler_d.step()"]
        end
    end
```

The training loop updates learning rates after each optimization step: [speechtokenizer/trainer/trainer.py:409-421]()

During warmup, learning rates are manually set for both optimizers:
- Generator: [speechtokenizer/trainer/trainer.py:414-415]()
- Discriminator: [speechtokenizer/trainer/trainer.py:416-417]()

After warmup, the cosine annealing schedulers handle learning rate updates: [speechtokenizer/trainer/trainer.py:419-421]()

Sources: [speechtokenizer/trainer/trainer.py:330-350](), [speechtokenizer/trainer/trainer.py:409-421]()

## Parameter Grouping Strategy

The optimizer setup includes automatic parameter grouping to apply weight decay selectively based on parameter characteristics.

```mermaid
graph TB
    subgraph "Parameter Grouping Logic"
        PARAMS["Model Parameters"] --> FILTER["separate_weight_decayable_params()"]
        
        FILTER --> GROUP1["Weight Decay Group<br/>param.ndim >= 2<br/>Weights, Embeddings"]
        FILTER --> GROUP2["No Weight Decay Group<br/>param.ndim < 2<br/>Biases, Layer Norms"]
        
        GROUP1 --> OPTIMIZER["Optimizer Creation<br/>{'params': wd_params}"]
        GROUP2 --> OPTIMIZER
        
        OPTIMIZER --> WD_APPLIED["Weight Decay Applied<br/>to appropriate params only"]
    end
```

The `separate_weight_decayable_params` function implements the grouping logic: [speechtokenizer/trainer/optimizer.py:4-9]()

```python
def separate_weight_decayable_params(params):
    wd_params, no_wd_params = [], []
    for param in params:
        param_list = no_wd_params if param.ndim < 2 else wd_params
        param_list.append(param)
    return wd_params, no_wd_params
```

This strategy prevents weight decay from being applied to bias terms and normalization layer parameters, which is a common best practice that can improve training stability and generalization.

Sources: [speechtokenizer/trainer/optimizer.py:4-9](), [speechtokenizer/trainer/optimizer.py:27-33]()

## Optimizer Type Selection

The system supports three optimizer types through the `use_lion` flag and automatic selection based on weight decay settings:

| Optimizer | Selection Criteria | Use Case |
|-----------|-------------------|----------|
| `Lion` | `use_lion=True` | Memory-efficient alternative to AdamW |
| `Adam` | `weight_decay=0` | Standard Adam optimization |
| `AdamW` | `weight_decay>0` | Default choice with weight decay |

The selection logic in [speechtokenizer/trainer/optimizer.py:35-41]():

```python
if use_lion:
    return Lion(params, lr = lr, betas = betas, weight_decay = wd)

if not has_wd:
    return Adam(params, lr = lr, betas = betas, eps = eps)

return AdamW(params, lr = lr, weight_decay = wd, betas = betas, eps = eps)
```

The Lion optimizer from `lion_pytorch` provides a memory-efficient alternative that can achieve similar performance to AdamW while using less memory for gradient storage.

Sources: [speechtokenizer/trainer/optimizer.py:35-41](), [speechtokenizer/trainer/optimizer.py:1-2]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/trainer/dataset.py](speechtokenizer/trainer/dataset.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This page documents the data loading system used during SpeechTokenizer training. It covers the dataset implementation, data preprocessing pipeline, and integration with the training loop. The data loading system handles paired audio and semantic feature data required for the distillation-based training approach.

For information about the broader training system that uses this data loading pipeline, see [SpeechTokenizerTrainer](#3.1). For details about HuBERT representation extraction that prepares the semantic features, see [HuBERT Representation Extraction](#4.1).

## Data Loading Architecture

The data loading system follows a standard PyTorch pattern with custom implementations for handling paired audio-semantic data. The system loads raw audio files alongside pre-extracted HuBERT semantic representations for training the SpeechTokenizer model.

```mermaid
graph TD
    subgraph "File System"
        TRAIN_LIST["train_files.txt<br/>Audio + Feature Paths"]
        VALID_LIST["valid_files.txt<br/>Audio + Feature Paths"]
        AUDIO_FILES["Audio Files<br/>.wav/.flac"]
        FEATURE_FILES["Feature Files<br/>.npy HuBERT Features"]
    end
    
    subgraph "Dataset Layer"
        AUDIO_DATASET["audioDataset<br/>Custom Dataset Class"]
        COLLATE["collate_fn<br/>Batch Collation"]
    end
    
    subgraph "DataLoader Layer"
        TRAIN_DL["Training DataLoader<br/>Shuffled, Drop Last"]
        VALID_DL["Validation DataLoader<br/>Sequential, No Drop"]
    end
    
    subgraph "Training Pipeline"
        TRAINER["SpeechTokenizerTrainer<br/>Training Loop"]
        GENERATOR["SpeechTokenizer Model<br/>Forward Pass"]
    end
    
    TRAIN_LIST --> AUDIO_DATASET
    VALID_LIST --> AUDIO_DATASET
    AUDIO_FILES --> AUDIO_DATASET
    FEATURE_FILES --> AUDIO_DATASET
    
    AUDIO_DATASET --> COLLATE
    COLLATE --> TRAIN_DL
    COLLATE --> VALID_DL
    
    TRAIN_DL --> TRAINER
    VALID_DL --> TRAINER
    TRAINER --> GENERATOR
```

Sources: [speechtokenizer/trainer/trainer.py:140-167](), [speechtokenizer/trainer/dataset.py:1-71]()

## Dataset Implementation

The core data loading functionality is implemented in the `audioDataset` class, which handles loading and preprocessing of paired audio-semantic data.

### audioDataset Class Structure

```mermaid
graph LR
    subgraph "audioDataset Class"
        INIT["__init__<br/>Configuration"]
        LEN["__len__<br/>Dataset Size"]
        GETITEM["__getitem__<br/>Data Loading Logic"]
    end
    
    subgraph "Data Processing"
        LOAD_AUDIO["Load Audio<br/>torchaudio.load"]
        LOAD_FEATURE["Load Feature<br/>np.load + torch.from_numpy"]
        RESAMPLE["Resample Audio<br/>torchaudio.functional.resample"]
        SEGMENT["Segment Data<br/>Random/Fixed Windowing"]
        PAD["Pad Short Audio<br/>Zero Padding"]
    end
    
    INIT --> LEN
    LEN --> GETITEM
    GETITEM --> LOAD_AUDIO
    GETITEM --> LOAD_FEATURE
    LOAD_AUDIO --> RESAMPLE
    RESAMPLE --> SEGMENT
    SEGMENT --> PAD
```

Sources: [speechtokenizer/trainer/dataset.py:33-71]()

### Key Dataset Parameters

| Parameter | Purpose | Configuration Source |
|-----------|---------|---------------------|
| `file_list` | List of audio-feature file pairs | [speechtokenizer/trainer/trainer.py:140-144]() |
| `segment_size` | Audio segment length in samples | [speechtokenizer/trainer/trainer.py:136-151]() |
| `sample_rate` | Target audio sampling rate | [speechtokenizer/trainer/trainer.py:79]() |
| `downsample_rate` | Factor for feature downsampling | [speechtokenizer/trainer/trainer.py:148]() |
| `valid` | Validation mode flag | [speechtokenizer/trainer/trainer.py:150-154]() |

## Data Loading Process

### File Format and Structure

The dataset expects training and validation file lists where each line contains tab-separated paths:
```
/path/to/audio.wav	/path/to/features.npy
```

The `audioDataset.__getitem__` method processes each file pair through the following steps:

1. **File Path Parsing**: Split tab-separated audio and feature file paths [speechtokenizer/trainer/dataset.py:53-54]()
2. **Audio Loading**: Load audio using `torchaudio.load` and convert to mono [speechtokenizer/trainer/dataset.py:55-57]()
3. **Feature Loading**: Load NumPy features and convert to PyTorch tensors [speechtokenizer/trainer/dataset.py:56]()
4. **Sample Rate Conversion**: Resample audio if needed [speechtokenizer/trainer/dataset.py:58-59]()
5. **Segmentation**: Extract segments based on training/validation mode [speechtokenizer/trainer/dataset.py:60-67]()
6. **Padding**: Pad short audio sequences during training [speechtokenizer/trainer/dataset.py:69-70]()

### Segmentation Strategy

```mermaid
graph TD
    subgraph "Training Mode"
        RANDOM_START["Random Audio Start Position<br/>audio_start = random.randint(0, max_start)"]
        CALC_FEATURE["Calculate Feature Start<br/>feature_start = audio_start / downsample_rate"]
        EXTRACT_SEGMENT["Extract Segments<br/>audio[start:start+segment_size]"]
    end
    
    subgraph "Validation Mode"
        FIXED_START["Fixed Start Position<br/>audio_start = 0"]
        FIXED_SEGMENT["Fixed Segment Length<br/>30 seconds"]
    end
    
    RANDOM_START --> CALC_FEATURE
    CALC_FEATURE --> EXTRACT_SEGMENT
    FIXED_START --> FIXED_SEGMENT
```

Sources: [speechtokenizer/trainer/dataset.py:60-67]()

## DataLoader Configuration

### Batch Collation

The `collate_fn` handles batching of variable-length sequences:

```mermaid
graph LR
    subgraph "Collation Process"
        INPUT["Batch Data<br/>List of (audio, feature) tuples"]
        CHECK["Check Data Type<br/>Tensor vs Scalar"]
        PAD_SEQ["Pad Sequences<br/>pad_sequence for tensors"]
        TENSOR_CONV["Convert Scalars<br/>torch.tensor for numbers"]
        OUTPUT["Batched Output<br/>Tuple of padded tensors"]
    end
    
    INPUT --> CHECK
    CHECK --> PAD_SEQ
    CHECK --> TENSOR_CONV
    PAD_SEQ --> OUTPUT
    TENSOR_CONV --> OUTPUT
```

Sources: [speechtokenizer/trainer/dataset.py:8-28]()

### DataLoader Parameters

The training system creates separate dataloaders for training and validation with different configurations:

| Configuration | Training | Validation |
|---------------|----------|------------|
| Batch Size | `cfg.batch_size` | 1 |
| Shuffle | `True` | `False` |
| Drop Last | `cfg.drop_last` (default `True`) | `False` |
| Num Workers | `cfg.num_workers` | 1 |

Sources: [speechtokenizer/trainer/trainer.py:166-167]()

## Integration with Training Pipeline

### Dataset Creation in Trainer

The `SpeechTokenizerTrainer` initializes datasets during construction:

```mermaid
graph TD
    subgraph "Trainer Initialization"
        READ_FILES["Read File Lists<br/>train_files, valid_files"]
        CREATE_TRAIN_DS["Create Training Dataset<br/>audioDataset(train_file_list, ...)"]
        CREATE_VALID_DS["Create Validation Dataset<br/>audioDataset(valid_file_list, ...)"]
        CREATE_DL["Create DataLoaders<br/>get_dataloader(...)"]
        PREPARE_ACCEL["Prepare with Accelerator<br/>accelerator.prepare(...)"]
    end
    
    READ_FILES --> CREATE_TRAIN_DS
    READ_FILES --> CREATE_VALID_DS
    CREATE_TRAIN_DS --> CREATE_DL
    CREATE_VALID_DS --> CREATE_DL
    CREATE_DL --> PREPARE_ACCEL
```

Sources: [speechtokenizer/trainer/trainer.py:140-167](), [speechtokenizer/trainer/trainer.py:199-215]()

### Data Flow in Training Loop

During training, data flows from the dataloader through the following pipeline:

1. **Batch Loading**: DataLoader yields `(audio, semantic_feature)` tuples [speechtokenizer/trainer/trainer.py:326]()
2. **Tensor Reshaping**: Audio tensors are unsqueezed to add channel dimension [speechtokenizer/trainer/trainer.py:327]()
3. **Model Forward Pass**: Both audio and features are passed to the generator [speechtokenizer/trainer/trainer.py:328]()
4. **Loss Computation**: Semantic features are used for distillation loss calculation [speechtokenizer/trainer/trainer.py:345]()

Sources: [speechtokenizer/trainer/trainer.py:322-346]()

### Validation Data Processing

During validation, the system processes data with inference mode enabled and logs sample outputs:

- Fixed-length segments for consistent evaluation [speechtokenizer/trainer/dataset.py:61-62]()
- Batch size of 1 for detailed sample-by-sample analysis [speechtokenizer/trainer/trainer.py:167]()
- Audio and spectrogram logging for first `showpiece_num` samples [speechtokenizer/trainer/trainer.py:388-396]()

Sources: [speechtokenizer/trainer/trainer.py:377-400]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/hubert_rep_extract.py](scripts/hubert_rep_extract.py)
- [scripts/hubert_rep_extract.sh](scripts/hubert_rep_extract.sh)

</details>



This document covers the data processing pipeline for SpeechTokenizer, which prepares raw audio data for training by extracting semantic representations and organizing datasets. The primary focus is on preprocessing audio files to create the semantic teacher signals needed for the distillation-based training approach.

For information about the runtime data loading during training, see [Data Loading](#3.5). For details about the training configuration that controls data processing parameters, see [Configuration](#5).

## Overview

The SpeechTokenizer data processing pipeline converts raw audio files into structured training data by extracting semantic representations using a pre-trained HuBERT model. This preprocessing step is essential because SpeechTokenizer uses semantic distillation to learn meaningful speech tokenization.

The pipeline consists of three main stages:
1. **Semantic Extraction**: Extract HuBERT representations from raw audio files
2. **File Organization**: Save representations and create file mappings 
3. **Dataset Splitting**: Generate training and validation file lists

```mermaid
graph TB
    subgraph "Input Data"
        RAW["Raw Audio Files<br/>(.flac, .wav, etc.)"]
        CONFIG["Configuration File<br/>(spt_base_cfg.json)"]
    end
    
    subgraph "Extraction Process"
        SCRIPT["hubert_rep_extract.sh<br/>Orchestration Script"]
        EXTRACT["hubert_rep_extract.py<br/>Processing Logic"]
        HUBERT_MODEL["HubertModel<br/>(from transformers)"]
        FEATURE_EXT["Wav2Vec2FeatureExtractor<br/>(preprocessing)"]
    end
    
    subgraph "Output Data"
        REP_FILES["Semantic Representations<br/>(.hubert.npy files)"]
        TRAIN_LIST["train_files<br/>(audio_path + semantic_path)"]
        VALID_LIST["valid_files<br/>(audio_path + semantic_path)"]
    end
    
    RAW --> SCRIPT
    CONFIG --> SCRIPT
    SCRIPT --> EXTRACT
    EXTRACT --> HUBERT_MODEL
    EXTRACT --> FEATURE_EXT
    FEATURE_EXT --> REP_FILES
    HUBERT_MODEL --> REP_FILES
    REP_FILES --> TRAIN_LIST
    REP_FILES --> VALID_LIST
```

Sources: [README.md:114-121](), [scripts/hubert_rep_extract.py:1-69](), [scripts/hubert_rep_extract.sh:1-16]()

## Semantic Representation Extraction

The core of the data processing pipeline is extracting semantic representations using a pre-trained HuBERT model. This process transforms raw audio waveforms into dense feature vectors that capture semantic content.

### Extraction Process

The `hubert_rep_extract.py` script implements the extraction logic:

```mermaid
graph TB
    subgraph "Audio Processing"
        AUDIO_FILE["Audio File<br/>(input)"]
        LOAD["torchaudio.load()<br/>Load audio"]
        RESAMPLE["torchaudio.functional.resample()<br/>Match sample_rate"]
        PAD["torch.nn.functional.pad()<br/>Minimum segment_size"]
    end
    
    subgraph "Feature Extraction"
        FEATURE_EXT["feature_extractor()<br/>Wav2Vec2FeatureExtractor"]
        INPUT_VALUES["input_values<br/>(preprocessed audio)"]
    end
    
    subgraph "Model Inference"
        HUBERT["model(input_values)<br/>HubertModel.forward()"]
        HIDDEN_STATES["output.hidden_states<br/>(all layer outputs)"]
        TARGET_LAYER["target_layer selection<br/>('avg' or specific layer)"]
        REP["rep<br/>(final representation)"]
    end
    
    subgraph "Output"
        SAVE["np.save()<br/>Save as .hubert.npy"]
        FILE_LIST["Append to train/valid lists<br/>(audio_path + rep_path)"]
    end
    
    AUDIO_FILE --> LOAD
    LOAD --> RESAMPLE
    RESAMPLE --> PAD
    PAD --> FEATURE_EXT
    FEATURE_EXT --> INPUT_VALUES
    INPUT_VALUES --> HUBERT
    HUBERT --> HIDDEN_STATES
    HIDDEN_STATES --> TARGET_LAYER
    TARGET_LAYER --> REP
    REP --> SAVE
    REP --> FILE_LIST
```

Sources: [scripts/hubert_rep_extract.py:27-65]()

### Key Processing Steps

| Step | Implementation | Purpose |
|------|----------------|---------|
| **Audio Loading** | `torchaudio.load()` [scripts/hubert_rep_extract.py:44]() | Load audio file as tensor |
| **Sample Rate Conversion** | `torchaudio.functional.resample()` [scripts/hubert_rep_extract.py:45-46]() | Ensure consistent sample rate |
| **Padding** | `torch.nn.functional.pad()` [scripts/hubert_rep_extract.py:47-48]() | Meet minimum segment size requirements |
| **Feature Extraction** | `feature_extractor()` [scripts/hubert_rep_extract.py:49]() | Preprocess for HuBERT model |
| **Model Inference** | `model()` [scripts/hubert_rep_extract.py:50]() | Extract hidden representations |
| **Layer Selection** | `target_layer` logic [scripts/hubert_rep_extract.py:51-54]() | Choose specific layer or average |
| **File Saving** | `np.save()` [scripts/hubert_rep_extract.py:59]() | Save as NumPy array |

Sources: [scripts/hubert_rep_extract.py:44-59]()

### Layer Selection Strategy

The extraction supports two layer selection strategies controlled by the `semantic_model_layer` configuration parameter:

- **Average Representation** (`'avg'`): Averages hidden states across all HuBERT layers using `torch.mean(torch.stack(output.hidden_states), axis=0)` [scripts/hubert_rep_extract.py:52]()
- **Specific Layer**: Uses a specific layer index to extract `output.hidden_states[target_layer]` [scripts/hubert_rep_extract.py:54]()

Sources: [scripts/hubert_rep_extract.py:51-54]()

## File Organization and Dataset Splitting

The processing script automatically organizes output files and creates dataset splits for training and validation.

### File Structure

The script creates a parallel directory structure where each audio file has a corresponding semantic representation file:

```
Original:  /path/to/audio/speaker/file.flac
Generated: /path/to/representations/speaker/file.hubert.npy
```

The replacement logic is implemented as: `audio_file.replace(args.audio_dir, args.rep_dir).split('.')[0] + '.hubert.npy'` [scripts/hubert_rep_extract.py:55]()

### Dataset Splitting

The script automatically splits the dataset into training and validation sets:

| Parameter | Type | Description |
|-----------|------|-------------|
| `split_seed` | `int` | Random seed for reproducible splitting [scripts/hubert_rep_extract.py:39]() |
| `valid_set_size` | `float` or `int` | Validation set size (proportion if <1, absolute count if ≥1) [scripts/hubert_rep_extract.py:32-35]() |

The splitting logic:
1. Shuffle file list with `random.shuffle(file_list)` [scripts/hubert_rep_extract.py:40]()
2. First `valid_set_size` files go to validation set [scripts/hubert_rep_extract.py:60-62]()
3. Remaining files go to training set [scripts/hubert_rep_extract.py:63-65]()

Sources: [scripts/hubert_rep_extract.py:32-65]()

## Configuration Parameters

The data processing pipeline is controlled by several configuration parameters defined in the JSON config file:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `semantic_model_path` | HuBERT model identifier | `"microsoft/hubert-base-ls960"` |
| `semantic_model_layer` | Target layer for extraction | `"avg"` or layer index |
| `sample_rate` | Target audio sample rate | `16000` |
| `segment_size` | Minimum audio length | `16000` (1 second at 16kHz) |
| `train_files` | Training file list path | `"data/train_files.txt"` |
| `valid_files` | Validation file list path | `"data/valid_files.txt"` |

Sources: [scripts/hubert_rep_extract.py:26-38](), [README.md:115-116]()

## Script Usage

The data processing pipeline is executed using the provided shell script:

```bash
bash scripts/hubert_rep_extract.sh
```

The shell script [scripts/hubert_rep_extract.sh]() defines the following parameters:

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `CONFIG` | `"config/spt_base_cfg.json"` | Configuration file path |
| `AUDIO_DIR` | LibriSpeech path | Root directory containing audio files |
| `REP_DIR` | Representation path | Output directory for semantic files |
| `EXTS` | `"flac"` | Audio file extensions to process |
| `SPLIT_SEED` | `0` | Random seed for dataset splitting |
| `VALID_SET_SIZE` | `1500` | Number of validation samples |

Sources: [scripts/hubert_rep_extract.sh:1-16](), [README.md:114-121]()

## Integration with Training System

The output of the data processing pipeline directly feeds into the training system through the file lists created:

- **Training Files**: `train_files` parameter in configuration points to the generated training file list
- **Validation Files**: `valid_files` parameter in configuration points to the generated validation file list
- **File Format**: Each line contains `<audio_file_path>\t<semantic_file_path>` [scripts/hubert_rep_extract.py:62](), [scripts/hubert_rep_extract.py:65]()

These file lists are consumed by the `audioDataset` class during training to load paired audio and semantic data. For details on how this data is loaded during training, see [Data Loading](#3.5).

Sources: [scripts/hubert_rep_extract.py:60-65](), [README.md:152-153]()

---

# Page: HuBERT Representation Extraction

# HuBERT Representation Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/hubert_rep_extract.py](scripts/hubert_rep_extract.py)
- [scripts/hubert_rep_extract.sh](scripts/hubert_rep_extract.sh)

</details>



## Purpose and Scope

The HuBERT Representation Extraction system preprocesses audio data for SpeechTokenizer training by extracting semantic representations using a pre-trained HuBERT model. This system converts raw audio files into semantic feature vectors that serve as supervision signals during the semantic tokenization training process.

This page covers the data preprocessing pipeline that occurs before model training. For information about how these extracted representations are used during training, see [Data Loading](#3.5). For the overall training system, see [Training System](#3).

## System Overview

The HuBERT representation extraction system processes large audio datasets to create semantic representations that guide the training of SpeechTokenizer's semantic tokens. The system uses Facebook's pre-trained HuBERT model to extract meaningful semantic features from speech audio.

### Architecture Overview

```mermaid
graph TD
    subgraph "Input Processing"
        AUDIO_DIR["Audio Directory<br/>(LibriSpeech)"]
        CONFIG["Configuration File<br/>(spt_base_cfg.json)"]
        SCRIPT_SH["hubert_rep_extract.sh<br/>Shell Orchestration"]
    end
    
    subgraph "HuBERT Processing Pipeline"
        SCRIPT_PY["hubert_rep_extract.py<br/>Main Processing Logic"]
        FEATURE_EXTRACTOR["Wav2Vec2FeatureExtractor<br/>Audio Preprocessing"]
        HUBERT_MODEL["HubertModel<br/>Semantic Representation"]
        LAYER_SELECT["Layer Selection<br/>target_layer or avg"]
    end
    
    subgraph "Output Generation"
        REP_FILES["Representation Files<br/>(.hubert.npy)"]
        TRAIN_LIST["Training File List<br/>(audio_path + rep_path)"]
        VALID_LIST["Validation File List<br/>(audio_path + rep_path)"]
    end
    
    AUDIO_DIR --> SCRIPT_PY
    CONFIG --> SCRIPT_PY
    SCRIPT_SH --> SCRIPT_PY
    SCRIPT_PY --> FEATURE_EXTRACTOR
    FEATURE_EXTRACTOR --> HUBERT_MODEL
    HUBERT_MODEL --> LAYER_SELECT
    LAYER_SELECT --> REP_FILES
    SCRIPT_PY --> TRAIN_LIST
    SCRIPT_PY --> VALID_LIST
```

Sources: [scripts/hubert_rep_extract.py:1-69](), [scripts/hubert_rep_extract.sh:1-16]()

## Configuration Parameters

The extraction process is controlled by configuration parameters defined in the JSON config file and command-line arguments:

| Parameter | Source | Purpose | Example Value |
|-----------|--------|---------|---------------|
| `semantic_model_path` | Config file | HuBERT model path | Pre-trained model identifier |
| `semantic_model_layer` | Config file | Layer to extract features from | Target layer index or "avg" |
| `sample_rate` | Config file | Target sample rate | Audio sampling rate |
| `segment_size` | Config file | Minimum audio segment size | Padding threshold |
| `train_files` | Config file | Training file list output path | File path for training pairs |
| `valid_files` | Config file | Validation file list output path | File path for validation pairs |
| `--audio_dir` | Command line | Input audio directory | Source audio folder |
| `--rep_dir` | Command line | Output representation directory | Target representation folder |
| `--exts` | Command line | Audio file extensions | "flac,wav" |
| `--valid_set_size` | Command line | Validation set size | 1500 files or 0.1 ratio |
| `--split_seed` | Command line | Random seed for data splitting | 0 |

Sources: [scripts/hubert_rep_extract.py:14-21](), [scripts/hubert_rep_extract.py:24-38]()

## Processing Pipeline

### Audio Loading and Preprocessing

```mermaid
graph LR
    subgraph "Audio Processing Steps"
        LOAD["torchaudio.load()<br/>Load Audio File"]
        RESAMPLE["torchaudio.functional.resample()<br/>Match Target Sample Rate"]
        PAD["torch.nn.functional.pad()<br/>Ensure Minimum Length"]
        EXTRACT["feature_extractor()<br/>Wav2Vec2 Preprocessing"]
    end
    
    LOAD --> RESAMPLE
    RESAMPLE --> PAD  
    PAD --> EXTRACT
```

The system processes each audio file through several preprocessing steps:

1. **Audio Loading**: Uses `torchaudio.load()` to load audio files [scripts/hubert_rep_extract.py:44]()
2. **Resampling**: Resamples to target sample rate if necessary [scripts/hubert_rep_extract.py:45-46]()
3. **Padding**: Pads short audio segments to minimum length [scripts/hubert_rep_extract.py:47-48]()
4. **Feature Extraction**: Converts to HuBERT input format using `Wav2Vec2FeatureExtractor` [scripts/hubert_rep_extract.py:49]()

Sources: [scripts/hubert_rep_extract.py:44-49]()

### HuBERT Feature Extraction

The core extraction process uses the pre-trained HuBERT model to generate semantic representations:

```python
# Model inference with hidden state extraction
ouput = model(input_values.to(model.device), output_hidden_states=True)

# Layer selection logic
if target_layer == 'avg':
    rep = torch.mean(torch.stack(ouput.hidden_states), axis=0)
else:
    rep = ouput.hidden_states[target_layer]
```

The system supports two extraction modes:
- **Specific Layer**: Extract features from a designated transformer layer
- **Average Pooling**: Average across all hidden states for richer representation

Sources: [scripts/hubert_rep_extract.py:50-54]()

### File Organization and Output

```mermaid
graph TD
    subgraph "Output File Structure"
        AUDIO_PATH["Original Audio Path<br/>/path/to/audio.flac"]
        REP_PATH["Representation Path<br/>/path/to/audio.hubert.npy"]
        TRAIN_ENTRY["Training List Entry<br/>audio_path\\trep_path"]
        VALID_ENTRY["Validation List Entry<br/>audio_path\\trep_path"]
    end
    
    AUDIO_PATH --> REP_PATH
    AUDIO_PATH --> TRAIN_ENTRY
    REP_PATH --> TRAIN_ENTRY
    AUDIO_PATH --> VALID_ENTRY
    REP_PATH --> VALID_ENTRY
```

The system creates a parallel directory structure for representations and maintains file lists that pair audio files with their corresponding representations:

1. **Representation Files**: Saved as NumPy arrays with `.hubert.npy` extension [scripts/hubert_rep_extract.py:55-59]()
2. **Training Lists**: Tab-separated pairs of audio and representation file paths [scripts/hubert_rep_extract.py:64-65]()
3. **Validation Lists**: Similar format for validation data [scripts/hubert_rep_extract.py:61-62]()

Sources: [scripts/hubert_rep_extract.py:55-65]()

## Data Splitting Strategy

The system implements a configurable train/validation split:

```mermaid
graph LR
    subgraph "Data Split Process"
        FILE_LIST["Complete File List<br/>All Audio Files"]
        SHUFFLE["random.shuffle()<br/>Randomize Order"]
        SPLIT_LOGIC["Split Logic<br/>valid_set_size Parameter"]
        TRAIN_SET["Training Set<br/>Remaining Files"]
        VALID_SET["Validation Set<br/>First N Files"]
    end
    
    FILE_LIST --> SHUFFLE
    SHUFFLE --> SPLIT_LOGIC
    SPLIT_LOGIC --> VALID_SET
    SPLIT_LOGIC --> TRAIN_SET
```

Split behavior depends on the `valid_set_size` parameter:
- **Absolute Count**: If `valid_set_size >= 1`, use as exact number of validation files
- **Percentage**: If `0 < valid_set_size < 1`, use as fraction of total files
- **No Validation**: If `valid_set_size == 0`, all files go to training set

Sources: [scripts/hubert_rep_extract.py:32-41](), [scripts/hubert_rep_extract.py:60-65]()

## Usage Example

The typical workflow uses the provided shell script:

```bash
# Configuration in hubert_rep_extract.sh
CONFIG="config/spt_base_cfg.json"
AUDIO_DIR="/path/to/LibriSpeech"
REP_DIR="/path/to/hubert_representations"
EXTS="flac"
VALID_SET_SIZE=1500

# Execute extraction
CUDA_VISIBLE_DEVICES=0 python scripts/hubert_rep_extract.py \
    --config ${CONFIG} \
    --audio_dir ${AUDIO_DIR} \
    --rep_dir ${REP_DIR} \
    --exts ${EXTS} \
    --valid_set_size ${VALID_SET_SIZE}
```

This command processes all `.flac` files in the LibriSpeech directory, extracts HuBERT representations, and creates training/validation file lists for subsequent SpeechTokenizer training.

Sources: [scripts/hubert_rep_extract.sh:1-16]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/spt_base_cfg.json](config/spt_base_cfg.json)

</details>



This document explains the configuration system used throughout the SpeechTokenizer codebase. The configuration controls all aspects of model architecture, training parameters, data processing, and loss functions through a centralized JSON configuration file.

For information about the training system that uses these configurations, see [Training System](#3). For data preprocessing configuration usage, see [HuBERT Representation Extraction](#4.1).

## Configuration System Overview

The SpeechTokenizer configuration system is centered around a single JSON configuration file that defines parameters for all system components. The main configuration file is located at [config/spt_base_cfg.json:1-54]() and contains approximately 50 parameters organized into logical groups.

### Configuration Flow Diagram

```mermaid
graph TD
    CONFIG["spt_base_cfg.json<br/>Central Configuration"]
    
    subgraph "Model Components"
        MODEL["SpeechTokenizer<br/>Model Initialization"]
        ENCODER["SEANetEncoder<br/>Architecture Parameters"]
        RVQ["ResidualVectorQuantizer<br/>Quantization Config"]
        DECODER["SEANetDecoder<br/>Architecture Parameters"]
    end
    
    subgraph "Training Components"
        TRAINER["SpeechTokenizerTrainer<br/>Training Orchestration"]
        OPTIMIZER["Optimizers<br/>Learning Rate & Schedules"]
        LOSSES["Loss Functions<br/>Loss Weights & Types"]
    end
    
    subgraph "Data Processing"
        DATASET["audioDataset<br/>Data Loading Parameters"]
        HUBERT_EXTRACT["hubert_rep_extract.py<br/>Preprocessing Config"]
        SEMANTIC["Semantic Teacher<br/>HuBERT Configuration"]
    end
    
    CONFIG --> MODEL
    CONFIG --> TRAINER
    CONFIG --> DATASET
    CONFIG --> HUBERT_EXTRACT
    
    MODEL --> ENCODER
    MODEL --> RVQ
    MODEL --> DECODER
    
    TRAINER --> OPTIMIZER
    TRAINER --> LOSSES
    
    HUBERT_EXTRACT --> SEMANTIC
```

Sources: [config/spt_base_cfg.json:1-54](), [README.md:130-146]()

## Configuration Parameter Categories

The configuration parameters are organized into several logical categories that correspond to different system components:

### Model Architecture Parameters

```mermaid
graph LR
    subgraph "Architecture Config"
        FILTERS["n_filters: 64<br/>Base Filter Count"]
        STRIDES["strides: [8,5,4,2]<br/>Encoder Stride Pattern"]
        DIM["dimension: 1024<br/>Hidden Dimension"]
        SEM_DIM["semantic_dimension: 768<br/>Semantic Feature Size"]
    end
    
    subgraph "Network Structure"
        LSTM["lstm_layers: 2<br/>LSTM Stack Depth"]
        RESIDUAL["n_residual_layers: 1<br/>Residual Block Count"]
        ACTIVATION["activation: ELU<br/>Activation Function"]
        BIDIR["bidirectional: true<br/>LSTM Direction"]
    end
    
    subgraph "Quantization"
        CODEBOOK["codebook_size: 1024<br/>VQ Codebook Size"]
        N_Q["n_q: 8<br/>RVQ Layer Count"]
        DILATION["dilation_base: 2<br/>Convolution Dilation"]
        KERNEL["residual_kernel_size: 3<br/>Residual Kernel Size"]
    end
```

Sources: [config/spt_base_cfg.json:2-13]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_filters` | 64 | Base number of convolutional filters |
| `strides` | [8,5,4,2] | Stride pattern for encoder layers |
| `dimension` | 1024 | Hidden dimension size |
| `semantic_dimension` | 768 | Dimension of semantic features (HuBERT output) |
| `bidirectional` | true | Whether LSTM layers are bidirectional |
| `lstm_layers` | 2 | Number of LSTM layers |
| `activation` | "ELU" | Activation function type |
| `codebook_size` | 1024 | Size of vector quantization codebooks |
| `n_q` | 8 | Number of residual quantization layers |

### Audio Processing Parameters

```mermaid
graph TB
    subgraph "Spectral Analysis"
        N_FFT["n_fft: 1024<br/>FFT Window Size"]
        HOP["hop_size: 240<br/>STFT Hop Length"]
        WIN["win_size: 1024<br/>Window Size"]
        FREQ["num_freq: 1025<br/>Frequency Bins"]
    end
    
    subgraph "Mel Spectrogram"
        MELS["num_mels: 80<br/>Mel Filter Banks"]
        FMIN["fmin: 0<br/>Minimum Frequency"]
        FMAX["fmax: 8000<br/>Maximum Frequency"]
        FMAX_LOSS["fmax_for_loss: null<br/>Loss Computation Limit"]
    end
    
    subgraph "Audio Format"
        SR["sample_rate: 16000<br/>Audio Sample Rate"]
        SEG["segment_size: 48000<br/>Training Segment Length"]
    end
```

Sources: [config/spt_base_cfg.json:15-22](), [config/spt_base_cfg.json:36](), [config/spt_base_cfg.json:46]()

### Loss Function Configuration

The configuration defines multiple loss functions and their relative weights:

| Loss Type | Parameter | Value | Purpose |
|-----------|-----------|-------|---------|
| Mel Spectrogram | `mel_loss_lambdas` | [45, 1, 1, 1] | Multi-scale mel loss weights |
| Reconstruction | `recon_loss_lambda` | 500 | L1 waveform reconstruction weight |
| Commitment | `commitment_loss_lambda` | 10 | VQ commitment loss weight |
| Distillation | `distill_loss_lambda` | 120 | Semantic distillation weight |
| Distillation Type | `distill_type` | "d_axis" | Distillation axis (d_axis or t_axis) |

Sources: [config/spt_base_cfg.json:23-28]()

### Training Parameters

```mermaid
graph TD
    subgraph "Dataset Configuration"
        TRAIN_FILES["train_files<br/>Training File List"]
        VALID_FILES["valid_files<br/>Validation File List"]
        BATCH["batch_size: 6<br/>Training Batch Size"]
        WORKERS["num_workers: 8<br/>Data Loading Workers"]
    end
    
    subgraph "Optimization"
        LR["learning_rate: 1e-4<br/>Base Learning Rate"]
        BETAS["betas: [0.9, 0.99]<br/>Adam Beta Parameters"]
        DECAY["lr_decay: 0.98<br/>Learning Rate Decay"]
        WD["wd: 0<br/>Weight Decay"]
    end
    
    subgraph "Training Control"
        EPOCHS["epochs: 10<br/>Training Epochs"]
        SEED["seed: 1234<br/>Random Seed"]
        LOG["log_steps: 100<br/>Logging Frequency"]
        SAVE["save_model_steps: 2500<br/>Checkpoint Frequency"]
    end
```

Sources: [config/spt_base_cfg.json:33-53]()

### Semantic Teacher Configuration

The configuration specifies parameters for the HuBERT semantic teacher model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `semantic_model_path` | "/remote-home/share/models/hubert/ls_960/hubert-base-ls960" | Path to HuBERT model |
| `semantic_model_layer` | "avg" | Layer selection strategy ("avg" for average across all layers) |

Sources: [config/spt_base_cfg.json:30-31]()

## Configuration Usage in Code

### Model Initialization

The configuration is used to initialize the `SpeechTokenizer` model:

```python
# From README example
with open('<CONFIG_FILE_PATH>') as f:
    cfg = json.load(f)

generator = SpeechTokenizer(cfg)
```

### Trainer Configuration

The `SpeechTokenizerTrainer` uses the same configuration object:

```python
trainer = SpeechTokenizerTrainer(generator=generator,
                                discriminators=discriminators,
                                cfg=cfg)
```

Sources: [README.md:130-146]()

### Data Preprocessing Configuration

The configuration is also referenced in data preprocessing scripts, particularly for HuBERT representation extraction where `semantic_model_path` and `semantic_model_layer` are used to configure the semantic teacher model.

Sources: [README.md:114-121]()

## Configuration File Structure

```mermaid
graph TD
    ROOT["spt_base_cfg.json"]
    
    subgraph "Model Architecture"
        ARCH_PARAMS["Architecture Parameters<br/>n_filters, strides, dimension<br/>lstm_layers, activation"]
        QUANT_PARAMS["Quantization Parameters<br/>codebook_size, n_q"]
    end
    
    subgraph "Audio Processing"
        AUDIO_PARAMS["Audio Parameters<br/>sample_rate, segment_size"]
        SPEC_PARAMS["Spectral Parameters<br/>n_fft, hop_size, num_mels"]
    end
    
    subgraph "Training Configuration"
        OPT_PARAMS["Optimizer Parameters<br/>learning_rate, betas, lr_decay"]
        DATA_PARAMS["Data Parameters<br/>train_files, valid_files, batch_size"]
        LOG_PARAMS["Logging Parameters<br/>log_steps, save_model_steps"]
    end
    
    subgraph "Loss Configuration"
        LOSS_WEIGHTS["Loss Weights<br/>mel_loss_lambdas, recon_loss_lambda"]
        DISTILL_CONFIG["Distillation Config<br/>distill_loss_lambda, distill_type"]
    end
    
    subgraph "Semantic Teacher"
        SEMANTIC_CONFIG["Semantic Configuration<br/>semantic_model_path, semantic_model_layer"]
    end
    
    ROOT --> ARCH_PARAMS
    ROOT --> QUANT_PARAMS
    ROOT --> AUDIO_PARAMS
    ROOT --> SPEC_PARAMS
    ROOT --> OPT_PARAMS
    ROOT --> DATA_PARAMS
    ROOT --> LOG_PARAMS
    ROOT --> LOSS_WEIGHTS
    ROOT --> DISTILL_CONFIG
    ROOT --> SEMANTIC_CONFIG
```

Sources: [config/spt_base_cfg.json:1-54]()

The configuration system provides a centralized way to control all aspects of the SpeechTokenizer system, from model architecture to training parameters, ensuring consistency across different components and making experimentation straightforward through parameter modifications.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)
- [samples/example_input.wav](samples/example_input.wav)
- [scripts/train_example.py](scripts/train_example.py)
- [scripts/train_example.sh](scripts/train_example.sh)

</details>



This page provides practical examples of using the SpeechTokenizer system for both inference and training tasks. It demonstrates the key workflows and code patterns needed to work with the SpeechTokenizer model, including audio encoding/decoding and model training procedures.

For detailed API documentation of the core classes, see [SpeechTokenizer API](#7.1) and [Training API](#7.2). For configuration options, see [Configuration](#5).

## Overview

The SpeechTokenizer system supports two primary usage patterns:

1. **Inference**: Loading a pre-trained model and using it to encode audio into discrete tokens and decode tokens back to audio
2. **Training**: Training a new SpeechTokenizer model or continuing training from checkpoints using adversarial training with multiple discriminators

The system provides both programmatic APIs and command-line scripts for these workflows.

Sources: [example.py:1-83](), [scripts/train_example.py:1-26](), [scripts/train_example.sh:1-15]()

## Inference Workflow

The inference process involves loading a pre-trained model, preprocessing audio, encoding to tokens, and optionally decoding back to audio.

```mermaid
graph TB
    subgraph "Model Loading"
        CONFIG["config.json"]
        CHECKPOINT["SpeechTokenizer.pt"]
        LOAD_METHOD["SpeechTokenizer.load_from_checkpoint()"]
    end
    
    subgraph "Audio Processing"
        INPUT_AUDIO["Input Audio File"]
        TORCHAUDIO["torchaudio.load()"]
        RESAMPLE["Resample Transform"]
        MONO["Monophonic Conversion"]
        PREPROCESSED["Preprocessed Waveform"]
    end
    
    subgraph "Token Generation"
        ENCODE_METHOD["model.encode()"]
        RVQ_CODES["RVQ Codes (n_q, B, T)"]
        RVQ_1["RVQ_1: Semantic Tokens"]
        RVQ_SUPP["RVQ_supplement: Timbre Tokens"]
    end
    
    subgraph "Audio Reconstruction"
        DECODE_METHOD["model.decode()"]
        OUTPUT_AUDIO["Reconstructed Audio"]
        SAVE_WAV["write() to .wav file"]
    end
    
    CONFIG --> LOAD_METHOD
    CHECKPOINT --> LOAD_METHOD
    LOAD_METHOD --> MODEL["SpeechTokenizer Model"]
    
    INPUT_AUDIO --> TORCHAUDIO
    TORCHAUDIO --> RESAMPLE
    RESAMPLE --> MONO
    MONO --> PREPROCESSED
    
    MODEL --> ENCODE_METHOD
    PREPROCESSED --> ENCODE_METHOD
    ENCODE_METHOD --> RVQ_CODES
    RVQ_CODES --> RVQ_1
    RVQ_CODES --> RVQ_SUPP
    
    RVQ_1 --> DECODE_METHOD
    RVQ_SUPP --> DECODE_METHOD
    MODEL --> DECODE_METHOD
    DECODE_METHOD --> OUTPUT_AUDIO
    OUTPUT_AUDIO --> SAVE_WAV
```

**Key Inference Components:**
- `SpeechTokenizer.load_from_checkpoint()`: Static method for loading pre-trained models
- `model.encode()`: Converts audio waveform to discrete RVQ codes
- `model.decode()`: Reconstructs audio from RVQ codes
- Semantic tokens (`RVQ_1`): First quantizer layer containing content information
- Timbre tokens (`RVQ_supplement`): Remaining quantizer layers with voice characteristics

Sources: [example.py:44-82]()

## Training Workflow

The training process uses adversarial training with multiple discriminators and various loss functions to train the SpeechTokenizer model.

```mermaid
graph TB
    subgraph "Configuration"
        CONFIG_FILE["spt_base_cfg.json"]
        JSON_LOAD["json.load()"]
        CFG_DICT["Configuration Dictionary"]
    end
    
    subgraph "Model Initialization"
        GENERATOR["SpeechTokenizer(cfg)"]
        MPD["MultiPeriodDiscriminator()"]
        MSD["MultiScaleDiscriminator()"]
        MSTFTD["MultiScaleSTFTDiscriminator(32)"]
        DISC_DICT["discriminators dict"]
    end
    
    subgraph "Training Setup"
        TRAINER["SpeechTokenizerTrainer"]
        TRAIN_METHOD["trainer.train()"]
        CONTINUE_METHOD["trainer.continue_train()"]
    end
    
    subgraph "Execution Environment"
        ACCELERATE["accelerate launch"]
        CUDA_DEVICES["CUDA_VISIBLE_DEVICES"]
        DISTRIBUTED["Multi-GPU Training"]
    end
    
    CONFIG_FILE --> JSON_LOAD
    JSON_LOAD --> CFG_DICT
    
    CFG_DICT --> GENERATOR
    GENERATOR --> TRAINER
    
    MPD --> DISC_DICT
    MSD --> DISC_DICT
    MSTFTD --> DISC_DICT
    DISC_DICT --> TRAINER
    
    CFG_DICT --> TRAINER
    
    TRAINER --> TRAIN_METHOD
    TRAINER --> CONTINUE_METHOD
    
    ACCELERATE --> DISTRIBUTED
    CUDA_DEVICES --> DISTRIBUTED
    DISTRIBUTED --> TRAIN_METHOD
    DISTRIBUTED --> CONTINUE_METHOD
```

**Key Training Components:**
- `SpeechTokenizer`: Generator model initialized from configuration
- `MultiPeriodDiscriminator`: Analyzes temporal patterns at different periods
- `MultiScaleDiscriminator`: Multi-resolution discriminator for different scales
- `MultiScaleSTFTDiscriminator`: Frequency domain discriminator using STFT
- `SpeechTokenizerTrainer`: Orchestrates the adversarial training process

Sources: [scripts/train_example.py:16-26](), [scripts/train_example.sh:13-15]()

## Basic Code Examples

### Inference Example

```python
# Load pre-trained model
model = SpeechTokenizer.load_from_checkpoint(config_path, ckpt_path)
model.eval()

# Process audio
wav, sr = torchaudio.load(speech_file)
wav = resample_and_convert_to_mono(wav, sr, model.sample_rate)

# Encode to tokens
with torch.no_grad():
    codes = model.encode(wav)  # Shape: (n_q, B, T)

# Separate semantic and timbre tokens
RVQ_1 = codes[:1, :, :]  # Semantic tokens
RVQ_supplement = codes[1:, :, :]  # Timbre tokens

# Decode back to audio
wav_out = model.decode(torch.cat([RVQ_1, RVQ_supplement], axis=0))
```

### Training Example

```python
# Load configuration
with open(config_file) as f:
    cfg = json.load(f)

# Initialize models
generator = SpeechTokenizer(cfg)
discriminators = {
    'mpd': MultiPeriodDiscriminator(),
    'msd': MultiScaleDiscriminator(), 
    'mstftd': MultiScaleSTFTDiscriminator(32)
}

# Create trainer
trainer = SpeechTokenizerTrainer(
    generator=generator,
    discriminators=discriminators,
    cfg=cfg
)

# Start training
trainer.train()  # or trainer.continue_train()
```

Sources: [example.py:44-77](), [scripts/train_example.py:13-26]()

## Command Line Usage

### Training with Distributed Setup

The training script supports distributed training using `accelerate`:

```bash
CUDA_VISIBLE_DEVICES=1,2,6,7 accelerate launch scripts/train_example.py \
    --config config/spt_base_cfg.json \
    --continue_train
```

**Key Parameters:**
- `--config`: Path to JSON configuration file
- `--continue_train`: Flag to resume training from checkpoints
- `CUDA_VISIBLE_DEVICES`: Specify GPU devices for training

Sources: [scripts/train_example.sh:13-15](), [scripts/train_example.py:10-12]()

## Detailed Examples

For comprehensive examples with full code implementations:

- **Inference workflows**: See [Inference Example](#6.1) for complete audio processing pipelines
- **Training procedures**: See [Training Example](#6.2) for detailed training setup and execution

These child pages provide step-by-step walkthroughs with complete code examples and explanations of each component in the workflow.

Sources: [example.py:1-83](), [scripts/train_example.py:1-26]()

---

# Page: Inference Example

# Inference Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)
- [samples/example_input.wav](samples/example_input.wav)

</details>



This document demonstrates how to use SpeechTokenizer for inference, including loading models, encoding speech to discrete tokens, and decoding tokens back to speech. This covers the practical usage of a trained SpeechTokenizer model for speech tokenization and reconstruction.

For information about training SpeechTokenizer models, see [Training Example](#6.2). For detailed API documentation, see [SpeechTokenizer API](#7.1).

## Inference Pipeline Overview

The SpeechTokenizer inference process follows a straightforward encode-decode pipeline that separates semantic and timbre information through hierarchical tokenization.

**SpeechTokenizer Inference Flow**
```mermaid
graph LR
    INPUT["Raw Audio Waveform"]
    PREPROCESS["Audio Preprocessing"]
    MODEL["SpeechTokenizer Model"]
    ENCODE["model.encode()"]
    TOKENS["Discrete Tokens"]
    SEMANTIC["RVQ Layer 1<br/>Semantic Tokens"]
    TIMBRE["RVQ Layers 2+<br/>Timbre Tokens"]
    DECODE["model.decode()"]
    OUTPUT["Reconstructed Audio"]
    
    INPUT --> PREPROCESS
    PREPROCESS --> ENCODE
    ENCODE --> MODEL
    MODEL --> TOKENS
    TOKENS --> SEMANTIC
    TOKENS --> TIMBRE
    SEMANTIC --> DECODE
    TIMBRE --> DECODE
    DECODE --> OUTPUT
```

**Code Entity Mapping for Inference**
```mermaid
graph TB
    subgraph "SpeechTokenizer Class"
        LOAD["SpeechTokenizer.load_from_checkpoint()"]
        ENCODE_METHOD["model.encode()"]
        DECODE_METHOD["model.decode()"]
        SAMPLE_RATE["model.sample_rate"]
    end
    
    subgraph "Audio Processing"
        TORCHAUDIO["torchaudio.load()"]
        RESAMPLE["torchaudio.functional.resample()"]
        TRANSFORMS["torchaudio.transforms.Resample()"]
    end
    
    subgraph "Token Structure"
        CODES["codes: (n_q, B, T)"]
        RVQ1["codes[:1, :, :]"]
        RVQSUPP["codes[1:, :, :]"]
    end
    
    LOAD --> ENCODE_METHOD
    LOAD --> DECODE_METHOD
    LOAD --> SAMPLE_RATE
    TORCHAUDIO --> RESAMPLE
    TORCHAUDIO --> TRANSFORMS
    ENCODE_METHOD --> CODES
    CODES --> RVQ1
    CODES --> RVQSUPP
```

Sources: [README.md:67-109](), [example.py:1-83]()

## Model Loading

SpeechTokenizer models are loaded using the `load_from_checkpoint` class method, which requires both a configuration file and a checkpoint file.

The loading process requires two files:
- **Configuration file**: JSON file containing model architecture parameters
- **Checkpoint file**: PyTorch checkpoint containing trained model weights

**Basic Model Loading**
```python
from speechtokenizer import SpeechTokenizer

# Load model from checkpoint
model = SpeechTokenizer.load_from_checkpoint(config_path, ckpt_path)
model.eval()
```

The model provides a `sample_rate` attribute that indicates the expected input sampling rate. Pre-trained models are typically configured for 16kHz monophonic speech.

Sources: [README.md:68-76](), [example.py:44-49]()

## Audio Preprocessing

Raw audio files must be preprocessed to match the model's expected format before encoding. This involves format conversion, resampling, and ensuring monophonic input.

**Preprocessing Requirements**
| Requirement | Purpose | Implementation |
|-------------|---------|----------------|
| Monophonic | Single channel input | `wav[:1, :]` if multi-channel |
| Sample Rate | Match model expectations | `torchaudio.functional.resample()` |
| Tensor Format | PyTorch tensor with batch dimension | `wav.unsqueeze(0)` |

**Preprocessing Pipeline**
```mermaid
graph LR
    LOAD["torchaudio.load()"]
    CHECK_MONO["Check Monophonic<br/>wav.shape[0] > 1"]
    CONVERT_MONO["wav = wav[:1, :]"]
    CHECK_SR["Check Sample Rate<br/>sr != model.sample_rate"]
    RESAMPLE["torchaudio.functional.resample()"]
    ADD_BATCH["wav.unsqueeze(0)"]
    
    LOAD --> CHECK_MONO
    CHECK_MONO -->|"Multi-channel"| CONVERT_MONO
    CHECK_MONO -->|"Already mono"| CHECK_SR
    CONVERT_MONO --> CHECK_SR
    CHECK_SR -->|"Wrong SR"| RESAMPLE
    CHECK_SR -->|"Correct SR"| ADD_BATCH
    RESAMPLE --> ADD_BATCH
```

Sources: [README.md:82-93](), [example.py:51-64]()

## Speech Encoding Process

The `encode` method converts preprocessed audio waveforms into discrete token representations. The output follows a specific tensor structure that separates different levels of speech information.

**Encoding Method Signature**
```python
with torch.no_grad():
    codes = model.encode(wav)  # codes: (n_q, B, T)
```

**Token Tensor Structure**
- **Dimensions**: `(n_q, B, T)` where:
  - `n_q`: Number of quantizer layers (typically 3-8)
  - `B`: Batch size
  - `T`: Time steps (sequence length)

**Hierarchical Token Organization**
```mermaid
graph TB
    CODES["codes: (n_q, B, T)"]
    RVQ1["RVQ Layer 1<br/>codes[:1, :, :]<br/>Semantic Tokens"]
    RVQ2PLUS["RVQ Layers 2+<br/>codes[1:, :, :]<br/>Timbre Tokens"]
    
    CODES --> RVQ1
    CODES --> RVQ2PLUS
    
    subgraph "Token Content"
        SEMANTIC["Content Information<br/>- Phonetic content<br/>- Linguistic meaning"]
        TIMBRE["Voice Characteristics<br/>- Speaker identity<br/>- Prosody<br/>- Acoustic details"]
    end
    
    RVQ1 --> SEMANTIC
    RVQ2PLUS --> TIMBRE
```

Sources: [README.md:94-100](), [example.py:67-74]()

## Token Structure and Separation

SpeechTokenizer uses Residual Vector Quantization (RVQ) to hierarchically separate different aspects of speech information across quantizer layers.

**Token Layer Roles**
| Layer | Token Type | Information Content | Usage |
|-------|------------|-------------------|-------|
| RVQ Layer 1 | Semantic | Phonetic content, linguistic meaning | Can be used independently for content-only tasks |
| RVQ Layers 2+ | Timbre | Speaker characteristics, prosody, acoustic details | Supplements semantic tokens for full reconstruction |

**Token Extraction Examples**
```python
# Extract semantic tokens only
RVQ_1 = codes[:1, :, :]  # Content information

# Extract supplementary timbre tokens  
RVQ_supplement = codes[1:, :, :]  # Timbre information

# Extract specific quantizer range (i to j)
specific_range = codes[i:(j+1), :, :]
```

Sources: [README.md:98-100](), [example.py:71-74]()

## Speech Decoding Process

The `decode` method reconstructs audio waveforms from discrete tokens. It supports flexible decoding from different token combinations and quantizer ranges.

**Basic Decoding Operations**

**Full Reconstruction**
```python
# Decode using all available tokens
wav_reconstructed = model.decode(torch.cat([RVQ_1, RVQ_supplement], axis=0))
```

**Selective Quantizer Decoding**
```python
# Decode from specific quantizer range (i to j)
wav_partial = model.decode(codes[i:(j+1)], st=i)
```

**Decoding Flow Diagram**
```mermaid
graph LR
    TOKENS["Input Tokens<br/>(n_q, B, T)"]
    CONCAT["torch.cat()"]
    DECODE["model.decode()"]
    WAVEFORM["Output Waveform<br/>(B, 1, samples)"]
    
    subgraph "Token Combinations"
        FULL["Full: RVQ_1 + RVQ_supplement"]
        PARTIAL["Partial: codes[i:j+1]"]
        SEMANTIC_ONLY["Semantic Only: codes[:1]"]
    end
    
    FULL --> CONCAT
    PARTIAL --> DECODE
    SEMANTIC_ONLY --> DECODE
    CONCAT --> DECODE
    DECODE --> WAVEFORM
```

**Decoding Parameters**
| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `codes` | Input token tensor | Required: token codes to decode |
| `st` | Start quantizer index | Optional: when decoding partial ranges |

Sources: [README.md:102-109](), [example.py:76-82]()

## Complete Inference Workflow

The complete inference process demonstrates loading a model, processing audio, encoding to tokens, and decoding back to audio.

**End-to-End Inference Example Structure**
```mermaid
graph TB
    subgraph "Model Setup"
        CONFIG["config.json"]
        CHECKPOINT["SpeechTokenizer.pt"]
        LOAD_MODEL["SpeechTokenizer.load_from_checkpoint()"]
    end
    
    subgraph "Audio Input"
        INPUT_FILE["Input Audio File"]
        LOAD_AUDIO["torchaudio.load()"]
        PREPROCESS["Preprocessing Pipeline"]
    end
    
    subgraph "Token Processing"
        ENCODE["model.encode()"]
        TOKEN_SPLIT["Token Separation"]
        TOKEN_ANALYSIS["RVQ_1 + RVQ_supplement"]
    end
    
    subgraph "Audio Output"
        DECODE["model.decode()"]
        SAVE_AUDIO["write() / save output"]
        OUTPUT_FILE["Reconstructed Audio"]
    end
    
    CONFIG --> LOAD_MODEL
    CHECKPOINT --> LOAD_MODEL
    INPUT_FILE --> LOAD_AUDIO
    LOAD_AUDIO --> PREPROCESS
    LOAD_MODEL --> ENCODE
    PREPROCESS --> ENCODE
    ENCODE --> TOKEN_SPLIT
    TOKEN_SPLIT --> TOKEN_ANALYSIS
    TOKEN_ANALYSIS --> DECODE
    DECODE --> SAVE_AUDIO
    SAVE_AUDIO --> OUTPUT_FILE
```

The [example.py:1-83]() file provides a complete working implementation that demonstrates:

1. **Model Loading**: Using `SpeechTokenizer.load_from_checkpoint()` with configuration and checkpoint paths
2. **Audio Preprocessing**: Loading with `torchaudio.load()`, resampling, and ensuring monophonic input
3. **Token Encoding**: Using `model.encode()` to extract discrete representations  
4. **Token Analysis**: Separating semantic and timbre tokens from the RVQ layers
5. **Audio Reconstruction**: Using `model.decode()` to reconstruct the waveform
6. **Output Saving**: Saving the reconstructed audio using `scipy.io.wavfile.write()`

**Key Implementation Details**
- **Model Download**: Automatic download from Hugging Face Hub using `snapshot_download()`
- **Command Line Interface**: Argument parsing for flexible file paths and configuration
- **Error Handling**: Proper preprocessing steps to ensure compatibility
- **Output Format**: NumPy array conversion for standard audio file writing

Sources: [example.py:1-83](), [README.md:67-109]()

---

# Page: Training Example

# Training Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train_example.py](scripts/train_example.py)
- [scripts/train_example.sh](scripts/train_example.sh)

</details>



This document demonstrates how to train a SpeechTokenizer model from scratch or continue training from existing checkpoints using the provided training scripts and configuration system. For architectural details about the training system components, see [Training System](#3). For configuration parameters reference, see [Configuration](#5).

## Training Workflow Overview

The SpeechTokenizer training process follows a multi-step workflow that includes data preparation, model initialization, and adversarial training execution.

**Training Workflow Process**

```mermaid
graph TD
    CONFIG["config/spt_base_cfg.json<br/>Configuration File"]
    PREP["Data Preparation<br/>HuBERT Representation Extraction"]
    
    subgraph "Training Script Components"
        SCRIPT["scripts/train_example.py<br/>Main Training Script"]
        GENERATOR["SpeechTokenizer(cfg)<br/>Generator Model"]
        DISCRIMINATORS["MultiPeriodDiscriminator<br/>MultiScaleDiscriminator<br/>MultiScaleSTFTDiscriminator"]
        TRAINER["SpeechTokenizerTrainer<br/>Training Orchestrator"]
    end
    
    subgraph "Training Execution"
        INIT["trainer.train()<br/>Start from Scratch"]
        CONTINUE["trainer.continue_train()<br/>Resume from Checkpoint"]
    end
    
    subgraph "Training Options"
        SINGLE["Single GPU Training<br/>python train_example.py"]
        MULTI["Multi-GPU Training<br/>accelerate launch<br/>torchrun"]
    end
    
    CONFIG --> SCRIPT
    PREP --> SCRIPT
    SCRIPT --> GENERATOR
    SCRIPT --> DISCRIMINATORS
    GENERATOR --> TRAINER
    DISCRIMINATORS --> TRAINER
    TRAINER --> INIT
    TRAINER --> CONTINUE
    SCRIPT --> SINGLE
    SCRIPT --> MULTI
```

Sources: [scripts/train_example.py:1-26](), [scripts/train_example.sh:1-15](), [README.md:111-165]()

## Training Script Architecture

The training implementation follows a modular design where the main script orchestrates model initialization and training execution.

**Training Script Component Relationships**

```mermaid
graph TB
    subgraph "scripts/train_example.py"
        MAIN["__main__<br/>Entry Point"]
        ARGPARSE["argparse.ArgumentParser<br/>Command Line Arguments"]
        CONFIG_LOAD["json.load(args.config)<br/>Configuration Loading"]
    end
    
    subgraph "Model Components"
        GEN["SpeechTokenizer(cfg)<br/>Generator Model"]
        MPD["MultiPeriodDiscriminator()<br/>Temporal Pattern Analysis"]
        MSD["MultiScaleDiscriminator()<br/>Multi-Resolution Analysis"]  
        MSTFTD["MultiScaleSTFTDiscriminator(32)<br/>Frequency Domain Analysis"]
        DISC_DICT["discriminators = {<br/>'mpd': MPD,<br/>'msd': MSD,<br/>'mstftd': MSTFTD<br/>}"]
    end
    
    subgraph "Training Control"
        TRAINER_INIT["SpeechTokenizerTrainer(<br/>generator=generator,<br/>discriminators=discriminators,<br/>cfg=cfg<br/>)"]
        TRAIN_BRANCH["if args.continue_train:<br/>trainer.continue_train()<br/>else:<br/>trainer.train()"]
    end
    
    MAIN --> ARGPARSE
    ARGPARSE --> CONFIG_LOAD
    CONFIG_LOAD --> GEN
    CONFIG_LOAD --> MPD
    CONFIG_LOAD --> MSD
    CONFIG_LOAD --> MSTFTD
    MPD --> DISC_DICT
    MSD --> DISC_DICT
    MSTFTD --> DISC_DICT
    GEN --> TRAINER_INIT
    DISC_DICT --> TRAINER_INIT
    CONFIG_LOAD --> TRAINER_INIT
    TRAINER_INIT --> TRAIN_BRANCH
```

Sources: [scripts/train_example.py:7-26]()

## Basic Training Setup

The training script requires minimal setup and follows a standard pattern for initializing models and starting training.

### Required Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Generator | `SpeechTokenizer` | Main model for speech tokenization |
| Discriminators | `MultiPeriodDiscriminator` | Temporal pattern discrimination |
| | `MultiScaleDiscriminator` | Multi-resolution discrimination |
| | `MultiScaleSTFTDiscriminator` | Frequency domain discrimination |
| Trainer | `SpeechTokenizerTrainer` | Training loop orchestration |

### Script Arguments

The training script accepts the following command-line arguments:

- `--config` / `-c`: Path to the JSON configuration file
- `--continue_train`: Flag to resume training from existing checkpoints

Sources: [scripts/train_example.py:9-12]()

## Configuration Requirements

Before training, ensure your configuration file contains the required parameters:

### Essential Configuration Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `train_files` | Path to training file list | `"data/train_files.txt"` |
| `valid_files` | Path to validation file list | `"data/valid_files.txt"` |
| `semantic_model_path` | Path to HuBERT model | `"path/to/hubert_model.pt"` |
| `distill_type` | Distillation loss type | `"d_axis"` or `"t_axis"` |

The file lists should follow the format: `<audio_file_path>\t<semantic_file_path>` per line.

Sources: [README.md:151-153]()

## Running Training

### Starting New Training

To start training from scratch:

```bash
python scripts/train_example.py --config config/spt_base_cfg.json
```

### Continuing from Checkpoints

To resume training from existing checkpoints:

```bash
python scripts/train_example.py --config config/spt_base_cfg.json --continue_train
```

Sources: [scripts/train_example.py:23-26]()

## Advanced Training Options

### Multi-GPU Training with Accelerate

The provided shell script demonstrates multi-GPU training using the `accelerate` library:

```bash
CUDA_VISIBLE_DEVICES=1,2,6,7 accelerate launch scripts/train_example.py \
    --config config/spt_base_cfg.json \
    --continue_train
```

### Multi-GPU Training with TorchRun

Alternative multi-GPU setup using `torchrun` (commented in the shell script):

```bash
NPROC_PER_NODE=4
CUDA_VISIBLE_DEVICES=1,2,6,7 torchrun \
    --nnode 1 \
    --nproc_per_node $NPROC_PER_NODE \
    --master_port 50025 \
    scripts/train_example.py \
    --config config/spt_base_cfg.json
```

Sources: [scripts/train_example.sh:5-15]()

### Complete Training Pipeline

For a full training setup following the experimental configuration:

1. **Extract semantic representations:**
   ```bash
   bash scripts/hubert_rep_extract.sh
   ```

2. **Start training:**
   ```bash
   bash scripts/train_example.sh
   ```

This approach automatically handles data preprocessing and training execution with the provided configuration.

Sources: [README.md:156-165]()

## Integration with Training System

The training example integrates with the broader training system architecture by:

- Instantiating the `SpeechTokenizer` generator model as documented in [SpeechTokenizer Model](#2.1)
- Creating discriminator instances as described in [Discriminator Models](#3.2)
- Utilizing the `SpeechTokenizerTrainer` for orchestration as detailed in [SpeechTokenizerTrainer](#3.1)
- Loading configuration parameters as specified in [Configuration](#5)

Sources: [scripts/train_example.py:16-21]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/__init__.py](speechtokenizer/__init__.py)
- [speechtokenizer/model.py](speechtokenizer/model.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document provides comprehensive API documentation for the SpeechTokenizer codebase, covering the main classes and functions used for model inference and training. The API is organized into two primary components: the core `SpeechTokenizer` model for encoding and decoding speech, and the `SpeechTokenizerTrainer` for training new models.

For detailed model usage examples, see [Usage Examples](#6). For configuration options, see [Configuration](#5).

## API Architecture Overview

The SpeechTokenizer API follows a clear separation between inference and training functionality:

```mermaid
graph TB
    subgraph "Core API Entry Points"
        INIT["speechtokenizer.__init__<br/>Package Exports"]
        ST_CLASS["SpeechTokenizer<br/>Main Model Class"]
        STT_CLASS["SpeechTokenizerTrainer<br/>Training Orchestrator"]
    end
    
    subgraph "SpeechTokenizer Model API"
        LOAD_METHOD["load_from_checkpoint()<br/>Class Method"]
        FORWARD_METHOD["forward()<br/>Full Processing"]
        ENCODE_METHOD["encode()<br/>Audio → Tokens"]
        DECODE_METHOD["decode()<br/>Tokens → Audio"]
        FORWARD_FEATURE["forward_feature()<br/>Feature Extraction"]
    end
    
    subgraph "SpeechTokenizerTrainer API"
        INIT_TRAINER["__init__()<br/>Setup Training"]
        TRAIN_METHOD["train()<br/>Main Training Loop"]
        CONTINUE_TRAIN["continue_train()<br/>Resume Training"]
        SAVE_METHOD["save()<br/>Save Checkpoint"]
        LOAD_METHOD["load()<br/>Load Checkpoint"]
    end
    
    subgraph "Supporting Components"
        CONFIG["JSON Configuration<br/>Model Parameters"]
        DATASET["audioDataset<br/>Data Loading"]
        OPTIMIZERS["Optimizers<br/>AdamW Configuration"]
        DISCRIMINATORS["Discriminator Models<br/>MPD, MSD, MSTFTD"]
    end
    
    INIT --> ST_CLASS
    INIT --> STT_CLASS
    
    ST_CLASS --> LOAD_METHOD
    ST_CLASS --> FORWARD_METHOD
    ST_CLASS --> ENCODE_METHOD
    ST_CLASS --> DECODE_METHOD
    ST_CLASS --> FORWARD_FEATURE
    
    STT_CLASS --> INIT_TRAINER
    STT_CLASS --> TRAIN_METHOD
    STT_CLASS --> CONTINUE_TRAIN
    STT_CLASS --> SAVE_METHOD
    STT_CLASS --> LOAD_METHOD
    
    CONFIG --> ST_CLASS
    CONFIG --> STT_CLASS
    DATASET --> STT_CLASS
    OPTIMIZERS --> STT_CLASS
    DISCRIMINATORS --> STT_CLASS
```

Sources: [speechtokenizer/__init__.py:1-4](), [speechtokenizer/model.py:14-184](), [speechtokenizer/trainer/trainer.py:57-429]()

## Code Entity Mapping

This diagram maps the high-level API concepts to specific code entities in the repository:

```mermaid
graph LR
    subgraph "Python Package Structure"
        PKG_INIT["speechtokenizer/__init__.py<br/>from .model import SpeechTokenizer<br/>from .trainer import SpeechTokenizerTrainer"]
        MODEL_FILE["speechtokenizer/model.py<br/>class SpeechTokenizer"]
        TRAINER_FILE["speechtokenizer/trainer/trainer.py<br/>class SpeechTokenizerTrainer"]
    end
    
    subgraph "Core Model Methods"
        ST_FORWARD["SpeechTokenizer.forward()<br/>Line 80-111"]
        ST_ENCODE["SpeechTokenizer.encode()<br/>Line 136-162"]
        ST_DECODE["SpeechTokenizer.decode()<br/>Line 164-184"]
        ST_LOAD["SpeechTokenizer.load_from_checkpoint()<br/>Line 52-77"]
        ST_FORWARD_FEAT["SpeechTokenizer.forward_feature()<br/>Line 113-134"]
    end
    
    subgraph "Training Methods"
        STT_INIT["SpeechTokenizerTrainer.__init__()<br/>Line 58-224"]
        STT_TRAIN["SpeechTokenizerTrainer.train()<br/>Line 302-423"]
        STT_SAVE["SpeechTokenizerTrainer.save()<br/>Line 225-241"]
        STT_LOAD["SpeechTokenizerTrainer.load()<br/>Line 243-264"]
        STT_CONTINUE["SpeechTokenizerTrainer.continue_train()<br/>Line 425-427"]
    end
    
    PKG_INIT --> MODEL_FILE
    PKG_INIT --> TRAINER_FILE
    
    MODEL_FILE --> ST_FORWARD
    MODEL_FILE --> ST_ENCODE
    MODEL_FILE --> ST_DECODE
    MODEL_FILE --> ST_LOAD
    MODEL_FILE --> ST_FORWARD_FEAT
    
    TRAINER_FILE --> STT_INIT
    TRAINER_FILE --> STT_TRAIN
    TRAINER_FILE --> STT_SAVE
    TRAINER_FILE --> STT_LOAD
    TRAINER_FILE --> STT_CONTINUE
```

Sources: [speechtokenizer/__init__.py:1-4](), [speechtokenizer/model.py:52-184](), [speechtokenizer/trainer/trainer.py:58-429]()

## Main API Classes

### SpeechTokenizer

The `SpeechTokenizer` class is the primary interface for speech tokenization operations. It provides methods for encoding audio to discrete tokens and decoding tokens back to audio.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `load_from_checkpoint()` | Load pre-trained model | config_path, ckpt_path | SpeechTokenizer instance |
| `forward()` | Full encode-decode cycle | audio tensor | reconstructed audio, loss, features |
| `encode()` | Audio to tokens | audio tensor | token indices |
| `decode()` | Tokens to audio | token indices | reconstructed audio |
| `forward_feature()` | Extract quantized features | audio tensor | quantized feature list |

**Key Parameters:**
- Input audio shape: `(batch, channels, timesteps)`
- Token output shape: `(n_q, batch, timesteps)` 
- Supports configurable number of quantization layers via `n_q` parameter

Sources: [speechtokenizer/model.py:14-184]()

### SpeechTokenizerTrainer  

The `SpeechTokenizerTrainer` class orchestrates the adversarial training process for SpeechTokenizer models.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `__init__()` | Initialize training setup | generator, discriminators, config | trainer instance |
| `train()` | Execute training loop | - | trained model |
| `continue_train()` | Resume from checkpoint | - | continued training |
| `save()` | Save model checkpoint | path, best_loss | saved checkpoint |
| `load()` | Load from checkpoint | path, restore_optimizer | loaded state |

**Key Features:**
- Multi-discriminator adversarial training
- Automatic checkpoint management with configurable retention
- Integrated validation and logging via TensorBoard
- Distributed training support via Accelerate
- Cosine annealing learning rate scheduling

Sources: [speechtokenizer/trainer/trainer.py:57-429]()

## Training Configuration

The trainer accepts a comprehensive configuration dictionary with the following key sections:

| Section | Key Parameters | Purpose |
|---------|----------------|---------|
| Model | `n_filters`, `dimension`, `strides`, `n_q` | Architecture configuration |
| Training | `batch_size`, `learning_rate`, `epochs` | Training hyperparameters |
| Loss Weights | `mel_loss_lambdas`, `commitment_loss_lambda` | Loss function balancing |
| Data | `train_files`, `valid_files`, `segment_size` | Dataset configuration |
| Logging | `log_steps`, `save_model_steps`, `results_folder` | Output and monitoring |

Sources: [speechtokenizer/trainer/trainer.py:68-194]()

## Detailed API Documentation

For comprehensive documentation of individual methods and parameters:

- **SpeechTokenizer Model API**: See [SpeechTokenizer API](#7.1) for detailed method signatures, parameters, and usage examples
- **Training System API**: See [Training API](#7.2) for trainer configuration, loss functions, and training loop details

## Error Handling

The API includes several validation checks:

- Dataset size validation: Ensures sufficient samples for training batches [speechtokenizer/trainer/trainer.py:160-161]()
- Checkpoint path validation: Automatic checkpoint discovery if path not specified [speechtokenizer/trainer/trainer.py:244-246]()
- Configuration validation: Required parameters checked during initialization

Sources: [speechtokenizer/trainer/trainer.py:160-161](), [speechtokenizer/trainer/trainer.py:244-246]()

---

# Page: SpeechTokenizer API

# SpeechTokenizer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speechtokenizer/__init__.py](speechtokenizer/__init__.py)
- [speechtokenizer/model.py](speechtokenizer/model.py)

</details>



This document provides comprehensive API documentation for the `SpeechTokenizer` class, which is the core interface for speech tokenization operations. The API enables encoding speech audio into discrete tokens and decoding tokens back into audio waveforms using a residual vector quantization (RVQ) approach.

For training-related APIs, see [Training API](#7.2). For usage examples and practical demonstrations, see [Inference Example](#6.1).

## API Overview

The `SpeechTokenizer` class provides a unified interface for speech tokenization through an encoder-decoder architecture with residual vector quantization. The class separates semantic tokens (from the first quantizer) and timbre tokens (from subsequent quantizers) to enable flexible speech manipulation.

```mermaid
graph TB
    subgraph "SpeechTokenizer Class API"
        INIT["__init__(config)"]
        LOAD["load_from_checkpoint(config_path, ckpt_path)"]
        
        subgraph "Core Methods"
            ENCODE["encode(x, n_q, st)"]
            DECODE["decode(codes, st)"]
            FORWARD["forward(x, n_q, layers)"]
            FORWARD_FEAT["forward_feature(x, layers)"]
        end
        
        subgraph "Model Components"
            ENCODER["self.encoder: SEANetEncoder"]
            DECODER["self.decoder: SEANetDecoder"] 
            QUANTIZER["self.quantizer: ResidualVectorQuantizer"]
            TRANSFORM["self.transform: nn.Linear | nn.Identity"]
        end
        
        subgraph "Properties"
            SAMPLE_RATE["self.sample_rate: int"]
            N_Q["self.n_q: int"]
            DOWNSAMPLE["self.downsample_rate: int"]
        end
    end
    
    INIT --> ENCODER
    INIT --> DECODER
    INIT --> QUANTIZER
    INIT --> TRANSFORM
    LOAD --> INIT
    
    ENCODE --> ENCODER
    ENCODE --> QUANTIZER
    DECODE --> QUANTIZER
    DECODE --> DECODER
    FORWARD --> ENCODE
    FORWARD --> DECODE
    FORWARD_FEAT --> ENCODER
    FORWARD_FEAT --> QUANTIZER
```

**Sources:** [speechtokenizer/model.py:14-184](), [speechtokenizer/__init__.py:1-4]()

## Initialization Methods

### Constructor

The `SpeechTokenizer` class is initialized with a configuration dictionary containing model parameters.

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `dict` | Configuration dictionary with model hyperparameters |

Key configuration parameters include:
- `n_filters`: Number of filters in encoder/decoder
- `dimension`: Model hidden dimension
- `strides`: Downsampling ratios for encoder layers
- `n_q`: Number of quantizers in RVQ
- `codebook_size`: Size of each quantizer codebook
- `sample_rate`: Audio sample rate
- `semantic_dimension`: Dimension for semantic features

```python
from speechtokenizer import SpeechTokenizer
import json

with open('config.json') as f:
    config = json.load(f)
model = SpeechTokenizer(config)
```

**Sources:** [speechtokenizer/model.py:15-50]()

### Loading from Checkpoint

The `load_from_checkpoint` class method provides a convenient way to load a pre-trained model.

| Parameter | Type | Description |
|-----------|------|-------------|
| `config_path` | `str` | Path to JSON configuration file |
| `ckpt_path` | `str` | Path to model checkpoint file |

| Returns | Type | Description |
|---------|------|-------------|
| `model` | `SpeechTokenizer` | Loaded model instance |

```python
model = SpeechTokenizer.load_from_checkpoint(
    config_path='/path/to/config.json',
    ckpt_path='/path/to/checkpoint.pt'
)
```

**Sources:** [speechtokenizer/model.py:52-77]()

## Encoding Methods

### Primary Encoding

The `encode` method converts audio waveforms into discrete token indices using the residual vector quantization scheme.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `x` | `torch.Tensor` | - | Input audio tensor with shape `(batch, channels, timesteps)` |
| `n_q` | `int` | `None` | Number of quantizers to use (defaults to all) |
| `st` | `int` | `None` | Starting quantizer index (defaults to 0) |

| Returns | Type | Description |
|---------|------|-------------|
| `codes` | `torch.Tensor` | Token indices with shape `(n_q, batch, timesteps)` |

```python
import torch
import torchaudio

# Load audio
wav, sr = torchaudio.load('speech.wav')
if sr != model.sample_rate:
    wav = torchaudio.functional.resample(wav, sr, model.sample_rate)

# Encode to tokens
with torch.no_grad():
    codes = model.encode(wav.unsqueeze(0))
    
# Separate semantic and timbre tokens
semantic_tokens = codes[:1, :, :]  # First quantizer
timbre_tokens = codes[1:, :, :]    # Remaining quantizers
```

**Sources:** [speechtokenizer/model.py:136-162]()

### Feature Extraction

The `forward_feature` method extracts quantized features from specific RVQ layers without full reconstruction.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `x` | `torch.Tensor` | - | Input audio tensor with shape `(batch, channels, timesteps)` |
| `layers` | `list[int]` | `None` | RVQ layers to extract (defaults to all layers) |

| Returns | Type | Description |
|---------|------|-------------|
| `quantized_list` | `list[torch.Tensor]` | List of quantized features for each specified layer |

**Sources:** [speechtokenizer/model.py:113-134]()

## Decoding Methods

### Primary Decoding

The `decode` method reconstructs audio waveforms from discrete token indices.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `codes` | `torch.Tensor` | - | Token indices with shape `(n_q, batch, timesteps)` |
| `st` | `int` | `0` | Starting quantizer index for reconstruction |

| Returns | Type | Description |
|---------|------|-------------|
| `output` | `torch.Tensor` | Reconstructed audio with shape `(batch, channels, timesteps)` |

```python
# Decode from all tokens
reconstructed = model.decode(codes)

# Decode from semantic tokens only (first quantizer)
semantic_only = model.decode(codes[:1, :, :])

# Decode from specific quantizer range
partial_reconstruction = model.decode(codes[1:3, :, :], st=1)
```

**Sources:** [speechtokenizer/model.py:164-184]()

## Training Methods

### Forward Pass

The `forward` method performs a complete encode-decode cycle for training purposes, returning reconstruction loss components.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `x` | `torch.Tensor` | - | Input audio tensor with shape `(batch, channels, timesteps)` |
| `n_q` | `int` | `None` | Number of quantizers to use (defaults to all) |
| `layers` | `list[int]` | `[0]` | RVQ layers to return features from |

| Returns | Type | Description |
|---------|------|-------------|
| `output` | `torch.Tensor` | Reconstructed audio with shape `(batch, channels, timesteps)` |
| `commit_loss` | `torch.Tensor` | Commitment loss from vector quantizers |
| `feature` | `torch.Tensor` | Transformed features from first quantizer with shape `(batch, timesteps, dimension)` |

**Sources:** [speechtokenizer/model.py:80-111]()

## Data Flow Pipeline

```mermaid
graph LR
    subgraph "Encoding Pipeline"
        INPUT["Raw Audio<br/>(B, C, T)"]
        ENCODER_CALL["self.encoder(x)"]
        QUANTIZER_ENCODE["self.quantizer.encode(e, n_q, st)"]
        CODES["Token Indices<br/>(n_q, B, T')"]
    end
    
    subgraph "Decoding Pipeline" 
        CODES_IN["Token Indices<br/>(n_q, B, T')"]
        QUANTIZER_DECODE["self.quantizer.decode(codes, st)"]
        DECODER_CALL["self.decoder(quantized)"]
        OUTPUT["Reconstructed Audio<br/>(B, C, T)"]
    end
    
    subgraph "Internal Components"
        SEANET_ENC["SEANetEncoder"]
        RVQ["ResidualVectorQuantizer"]
        SEANET_DEC["SEANetDecoder"]
    end
    
    INPUT --> ENCODER_CALL
    ENCODER_CALL --> QUANTIZER_ENCODE
    QUANTIZER_ENCODE --> CODES
    
    CODES_IN --> QUANTIZER_DECODE
    QUANTIZER_DECODE --> DECODER_CALL
    DECODER_CALL --> OUTPUT
    
    ENCODER_CALL -.-> SEANET_ENC
    QUANTIZER_ENCODE -.-> RVQ
    QUANTIZER_DECODE -.-> RVQ
    DECODER_CALL -.-> SEANET_DEC
```

**Sources:** [speechtokenizer/model.py:80-184]()

## Model Properties

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `sample_rate` | `int` | Audio sampling rate the model expects |
| `n_q` | `int` | Total number of quantizers in RVQ |
| `downsample_rate` | `int` | Total downsampling factor (product of strides) |
| `encoder` | `SEANetEncoder` | Convolutional encoder network |
| `decoder` | `SEANetDecoder` | Convolutional decoder network |
| `quantizer` | `ResidualVectorQuantizer` | Multi-layer vector quantizer |
| `transform` | `nn.Module` | Linear transform or identity for semantic features |

### Usage Example

```python
# Check model properties
print(f"Sample rate: {model.sample_rate}")
print(f"Number of quantizers: {model.n_q}")
print(f"Downsampling rate: {model.downsample_rate}")

# Ensure audio matches expected sample rate
if audio_sr != model.sample_rate:
    audio = torchaudio.functional.resample(audio, audio_sr, model.sample_rate)
```

**Sources:** [speechtokenizer/model.py:34-50](), [README.md:89-90]()

## Token Separation Strategy

The `SpeechTokenizer` API is designed around the principle that different quantizer layers capture different aspects of speech:

- **Semantic Tokens**: First quantizer layer (`codes[:1, :, :]`) contains content/linguistic information
- **Timbre Tokens**: Subsequent quantizer layers (`codes[1:, :, :]`) contain speaker characteristics and acoustic details

This separation enables applications like voice conversion, where semantic tokens from one speaker can be combined with timbre tokens from another speaker.

**Sources:** [README.md:98-99](), [speechtokenizer/model.py:107-109]()

---

# Page: Training API

# Training API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speechtokenizer/trainer/__init__.py](speechtokenizer/trainer/__init__.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document covers the public API for training SpeechTokenizer models, focusing on the `SpeechTokenizerTrainer` class and related training infrastructure. The Training API provides a high-level interface for orchestrating the complete training process, including adversarial training with multiple discriminators, loss computation, optimization, and checkpoint management.

For information about the internal implementation details of the trainer, see [SpeechTokenizerTrainer](#3.1). For configuration options, see [Configuration](#5). For data loading specifics, see [Data Loading](#3.5).

## SpeechTokenizerTrainer Class

The `SpeechTokenizerTrainer` class serves as the primary interface for training SpeechTokenizer models. It orchestrates the entire training pipeline including generator and discriminator training, loss computation, validation, and model checkpointing.

### Training API Architecture

```mermaid
graph TD
    subgraph "Training API Interface"
        API["SpeechTokenizerTrainer"]
        INIT["__init__(generator, discriminators, cfg)"]
        TRAIN["train()"]
        CONTINUE["continue_train()"]
        SAVE["save(path, best_dev_mel_loss)"]
        LOAD["load(path, restore_optimizer)"]
    end
    
    subgraph "Core Components"
        GEN["SpeechTokenizer<br/>generator"]
        DISC["discriminators<br/>dict"]
        CFG["cfg<br/>configuration"]
        OPTIM_G["optim_g<br/>AdamW"]
        OPTIM_D["optim_d<br/>AdamW"]
        SCHED_G["scheduler_g<br/>CosineAnnealingLR"]
        SCHED_D["scheduler_d<br/>CosineAnnealingLR"]
    end
    
    subgraph "Training Infrastructure"
        ACCEL["Accelerator<br/>distributed training"]
        DL["DataLoader<br/>training data"]
        VALID_DL["DataLoader<br/>validation data"]
        WRITER["tensorboard.SummaryWriter<br/>logging"]
    end
    
    API --> INIT
    API --> TRAIN
    API --> CONTINUE
    API --> SAVE
    API --> LOAD
    
    INIT --> GEN
    INIT --> DISC
    INIT --> CFG
    INIT --> OPTIM_G
    INIT --> OPTIM_D
    INIT --> SCHED_G
    INIT --> SCHED_D
    INIT --> ACCEL
    INIT --> DL
    INIT --> VALID_DL
    INIT --> WRITER
    
    TRAIN --> OPTIM_G
    TRAIN --> OPTIM_D
    TRAIN --> SCHED_G
    TRAIN --> SCHED_D
    CONTINUE --> LOAD
    CONTINUE --> TRAIN
```

Sources: [speechtokenizer/trainer/trainer.py:57-429](), [speechtokenizer/trainer/__init__.py:1]()

### Constructor Parameters

The `SpeechTokenizerTrainer` constructor accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `generator` | `SpeechTokenizer` | The SpeechTokenizer model to train |
| `discriminators` | `dict` | Dictionary of discriminator models |
| `cfg` | `dict` | Configuration dictionary containing training parameters |
| `accelerate_kwargs` | `dict` | Optional arguments for Accelerate framework |

```python
trainer = SpeechTokenizerTrainer(
    generator=generator,
    discriminators={'mpd': MultiPeriodDiscriminator(), 
                   'msd': MultiScaleDiscriminator(), 
                   'mstftd': MultiScaleSTFTDiscriminator(32)},
    cfg=cfg
)
```

Sources: [speechtokenizer/trainer/trainer.py:58-66](), [README.md:141-143]()

## Training Methods

### Primary Training Methods

The Training API provides several methods for controlling the training process:

#### `train()`
Starts training from the current state. This method runs the complete training loop including:
- Generator and discriminator training steps
- Loss computation and backpropagation
- Learning rate scheduling
- Validation and checkpointing

#### `continue_train()`
Loads the latest checkpoint and continues training. This method:
1. Calls `load()` to restore model and optimizer states
2. Calls `train()` to resume the training loop

```python
# Start fresh training
trainer.train()

# Continue from checkpoint
trainer.continue_train()
```

Sources: [speechtokenizer/trainer/trainer.py:302-427](), [speechtokenizer/trainer/trainer.py:425-427]()

### Training Workflow

```mermaid
graph TD
    START["Start Training"]
    EPOCH["For Each Epoch"]
    BATCH["For Each Batch"]
    
    subgraph "Discriminator Training"
        DISC_FORWARD["Discriminator Forward Pass"]
        DISC_LOSS["Compute Discriminator Loss"]
        DISC_BACKWARD["Discriminator Backward Pass"]
        DISC_UPDATE["Update Discriminator"]
    end
    
    subgraph "Generator Training"
        GEN_FORWARD["Generator Forward Pass"]
        GEN_LOSSES["Compute Generator Losses<br/>• Reconstruction Loss<br/>• Mel Loss<br/>• Adversarial Loss<br/>• Feature Loss<br/>• Distillation Loss<br/>• Commitment Loss"]
        GEN_BACKWARD["Generator Backward Pass"]
        GEN_UPDATE["Update Generator"]
    end
    
    subgraph "Validation & Checkpointing"
        VALIDATE["Validation Loop"]
        SAVE_MODEL["Save Checkpoint"]
        LOG["Log Metrics"]
    end
    
    UPDATE_LR["Update Learning Rate"]
    
    START --> EPOCH
    EPOCH --> BATCH
    BATCH --> DISC_FORWARD
    DISC_FORWARD --> DISC_LOSS
    DISC_LOSS --> DISC_BACKWARD
    DISC_BACKWARD --> DISC_UPDATE
    DISC_UPDATE --> GEN_FORWARD
    GEN_FORWARD --> GEN_LOSSES
    GEN_LOSSES --> GEN_BACKWARD
    GEN_BACKWARD --> GEN_UPDATE
    GEN_UPDATE --> UPDATE_LR
    UPDATE_LR --> VALIDATE
    VALIDATE --> SAVE_MODEL
    SAVE_MODEL --> LOG
    LOG --> BATCH
```

Sources: [speechtokenizer/trainer/trainer.py:322-422]()

## Checkpoint Management

### Save and Load Operations

The Training API provides robust checkpoint management with automatic best model tracking:

#### `save(path, best_dev_mel_loss)`
Saves training state including:
- Generator model state
- Discriminator model states  
- Optimizer states
- Scheduler states
- Best validation mel loss

```python
# Automatic saving during training
model_path = str(self.results_folder / f'SpeechTokenizerTrainer_{steps:08d}')
self.save(model_path, total_mel_error / num)
```

#### `load(path, restore_optimizer)`
Loads training state from checkpoint:
- If `path` is None, loads latest checkpoint automatically
- `restore_optimizer` controls whether to restore optimizer states
- Updates step counter to continue from correct position

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | `str` | `None` | Path to checkpoint file |
| `restore_optimizer` | `bool` | `True` | Whether to restore optimizer states |

Sources: [speechtokenizer/trainer/trainer.py:225-264]()

### Automatic Checkpoint Management

The trainer automatically manages checkpoints with:
- **Best Model Tracking**: Saves best validation model as `SpeechTokenizer_best_dev.pt`
- **Checkpoint Cleanup**: Maintains only the most recent N checkpoints (configured via `num_ckpt_keep`)
- **Step-based Naming**: Checkpoints named with step numbers for easy identification

```mermaid
graph LR
    subgraph "Checkpoint Strategy"
        REGULAR["Regular Checkpoints<br/>SpeechTokenizerTrainer_XXXXXXXX"]
        BEST["Best Model<br/>SpeechTokenizer_best_dev.pt"]
        CLEANUP["Automatic Cleanup<br/>Keep N recent checkpoints"]
    end
    
    REGULAR --> CLEANUP
    BEST --> CLEANUP
    
    subgraph "Checkpoint Contents"
        GEN_STATE["generator state_dict"]
        DISC_STATE["discriminators state_dict"]
        OPTIM_G_STATE["optim_g state_dict"]
        OPTIM_D_STATE["optim_d state_dict"]
        SCHED_G_STATE["scheduler_g state_dict"]
        SCHED_D_STATE["scheduler_d state_dict"]
        BEST_LOSS["best_dev_mel_loss"]
    end
```

Sources: [speechtokenizer/trainer/trainer.py:225-241](), [speechtokenizer/trainer/trainer.py:229-231]()

## Loss Function Integration

The Training API integrates multiple loss functions for comprehensive training:

### Generator Loss Components

| Loss Component | Weight Parameter | Purpose |
|----------------|------------------|---------|
| Mel Spectrogram Loss | `mel_loss_lambdas` | Perceptual quality matching |
| Reconstruction Loss | `recon_loss_lambda` | Waveform reconstruction fidelity |
| Adversarial Loss | Automatic | Fool discriminators |
| Feature Loss | Automatic | Match discriminator features |
| Distillation Loss | `distill_loss_lambda` | Semantic alignment with teacher |
| Commitment Loss | `commitment_loss_lambda` | VQ regularization |

### Loss Computation Flow

```mermaid
graph TD
    INPUT["Audio Input x"]
    OUTPUT["Generated Audio x_hat"]
    SEMANTIC["Semantic Features"]
    
    subgraph "Generator Losses"
        MEL["Mel Loss<br/>mel_loss(x, x_hat)"]
        RECON["Reconstruction Loss<br/>recon_loss(x, x_hat)"]
        DISTILL["Distillation Loss<br/>distill_loss(feature, semantic_feature)"]
        COMMIT["Commitment Loss<br/>loss_q"]
    end
    
    subgraph "Adversarial Losses"
        ADV["Adversarial Loss<br/>adversarial_loss()"]
        FEAT["Feature Loss<br/>feature_loss()"]
    end
    
    TOTAL["Total Generator Loss<br/>loss_generator_all"]
    
    INPUT --> OUTPUT
    OUTPUT --> MEL
    INPUT --> MEL
    INPUT --> RECON
    OUTPUT --> RECON
    SEMANTIC --> DISTILL
    OUTPUT --> COMMIT
    OUTPUT --> ADV
    OUTPUT --> FEAT
    
    MEL --> TOTAL
    RECON --> TOTAL
    DISTILL --> TOTAL
    COMMIT --> TOTAL
    ADV --> TOTAL
    FEAT --> TOTAL
```

Sources: [speechtokenizer/trainer/trainer.py:110-127](), [speechtokenizer/trainer/trainer.py:341-346]()

## Configuration Integration

The Training API is configured through a comprehensive configuration dictionary that controls all aspects of training:

### Key Configuration Parameters

| Category | Parameters | Description |
|----------|------------|-------------|
| **Training Control** | `epochs`, `batch_size`, `learning_rate` | Basic training parameters |
| **Loss Weights** | `mel_loss_lambdas`, `recon_loss_lambda`, `distill_loss_lambda` | Loss function weights |
| **Checkpointing** | `save_model_steps`, `num_ckpt_keep`, `results_folder` | Checkpoint management |
| **Logging** | `log_steps`, `stdout_steps`, `showpiece_num` | Training monitoring |
| **Data** | `train_files`, `valid_files`, `segment_size` | Dataset configuration |
| **Optimization** | `num_warmup_steps`, `wd`, `betas` | Optimizer settings |

### Configuration Loading

```python
import json
from speechtokenizer import SpeechTokenizer, SpeechTokenizerTrainer

# Load configuration
with open('<CONFIG_FILE_PATH>') as f:
    cfg = json.load(f)

# Initialize trainer with configuration
trainer = SpeechTokenizerTrainer(generator=generator, 
                                discriminators=discriminators, 
                                cfg=cfg)
```

Sources: [speechtokenizer/trainer/trainer.py:68-193](), [README.md:130-146]()

## Usage Example

Complete example of using the Training API:

```python
from speechtokenizer import SpeechTokenizer, SpeechTokenizerTrainer
from speechtokenizer.discriminators import (
    MultiPeriodDiscriminator, 
    MultiScaleDiscriminator, 
    MultiScaleSTFTDiscriminator
)
import json

# Load configuration
with open('config/spt_base_cfg.json') as f:
    cfg = json.load(f)

# Initialize generator
generator = SpeechTokenizer(cfg)

# Initialize discriminators
discriminators = {
    'mpd': MultiPeriodDiscriminator(), 
    'msd': MultiScaleDiscriminator(), 
    'mstftd': MultiScaleSTFTDiscriminator(32)
}

# Initialize trainer
trainer = SpeechTokenizerTrainer(
    generator=generator,
    discriminators=discriminators,
    cfg=cfg
)

# Start training
trainer.train()

# Or continue from checkpoint
trainer.continue_train()
```

Sources: [README.md:124-149]()