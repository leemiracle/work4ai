# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of ClearerVoice-Studio, an open-source speech processing toolkit designed for researchers, developers, and end-users. It covers the system's architecture, core components, and their interactions within the unified platform.

ClearerVoice-Studio encompasses three distinct but integrated subsystems: ClearVoice (inference platform), Train (model development), and SpeechScore (quality assessment). For detailed installation instructions, see [Installation and Setup](#2). For specific usage of individual components, refer to [ClearVoice Inference Platform](#3), [Training Platform](#4), and [SpeechScore Evaluation Platform](#5).

## System Purpose and Capabilities

ClearerVoice-Studio provides state-of-the-art speech processing capabilities through pre-trained models and comprehensive training infrastructure. The toolkit supports multiple speech processing tasks including speech enhancement, speech separation, speech super-resolution, and target speaker extraction across various sampling rates and conditioning modalities.

### Repository Architecture

```mermaid
graph TB
    subgraph "ClearerVoice-Studio Repository Structure"
        ROOT["/"]
        CV["clearvoice/<br/>Unified Inference Platform"]
        TR["train/<br/>Model Development Pipeline"]
        SS["speechscore/<br/>Quality Assessment Toolkit"]
        README["README.md<br/>Project Documentation"]
        LICENSE["LICENSE<br/>Apache 2.0"]
    end
    
    subgraph "ClearVoice Components"
        CV_MAIN["clearvoice/__init__.py"]
        CV_MODELS["clearvoice/ClearVoice.py"]
        CV_DEMO["clearvoice/demo_*.py"]
    end
    
    subgraph "Training Components"
        TR_SE["train/speech_enhancement/"]
        TR_SS["train/speech_separation/"]
        TR_SR["train/speech_super_resolution/"]
        TR_TSE["train/target_speaker_extraction/"]
        TR_DATA["train/data_generation/"]
    end
    
    subgraph "SpeechScore Components"
        SS_MAIN["speechscore/__init__.py"]
        SS_FACTORY["speechscore/SpeechScore.py"]
        SS_METRICS["speechscore/scores/"]
    end
    
    ROOT --> CV
    ROOT --> TR
    ROOT --> SS
    ROOT --> README
    ROOT --> LICENSE
    
    CV --> CV_MAIN
    CV --> CV_MODELS
    CV --> CV_DEMO
    
    TR --> TR_SE
    TR --> TR_SS
    TR --> TR_SR
    TR --> TR_TSE
    TR --> TR_DATA
    
    SS --> SS_MAIN
    SS --> SS_FACTORY
    SS --> SS_METRICS
```

Sources: [README.md:36-66]()

## Core System Components

### 1. ClearVoice Inference Platform

ClearVoice serves as the unified inference platform providing access to pre-trained models for immediate use. It offers a simplified interface that abstracts the complexity of different model architectures while maintaining flexibility for advanced users.

**Key Features:**
- Unified API for multiple speech processing tasks
- Support for various audio formats and sampling rates
- Pre-trained model integration from HuggingFace and ModelScope
- Python package installation via `pip install clearvoice`

### 2. Training Platform

The training platform provides comprehensive infrastructure for model development, fine-tuning, and research. It supports multiple speech processing tasks with dedicated training pipelines and extensive configuration options.

**Supported Training Tasks:**
- Speech Enhancement (16kHz & 48kHz)
- Speech Separation (8kHz & 16kHz) 
- Speech Super-Resolution (48kHz)
- Target Speaker Extraction with multiple conditioning modalities

### 3. SpeechScore Evaluation Platform

SpeechScore provides a comprehensive toolkit for speech quality assessment, implementing both intrusive and non-intrusive metrics commonly used in speech processing research.

**Evaluation Capabilities:**
- 16+ speech quality metrics
- Intrusive metrics (PESQ, STOI, SI-SDR)
- Non-intrusive metrics (DNSMOS, NISQA, DISTILL_MOS)
- Unified evaluation interface

## System Integration and Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        AUDIO["Audio Files<br/>wav, mp3, flac, etc."]
        VIDEO["Video Files<br/>avi, mp4, mov, webm"]
        NUMPY["NumPy Arrays<br/>Programmatic Interface"]
        DATASETS["Training Datasets<br/>Research Collections"]
    end
    
    subgraph "ClearVoice Processing"
        CV_CLASS["ClearVoice class"]
        CV_CALL["__call__ method"]
        CV_MODELS["Model Implementations<br/>FRCRN, MossFormer2, etc."]
    end
    
    subgraph "Training Pipeline"
        TR_SOLVER["Solver classes"]
        TR_CONFIG["YAML Configurations"]
        TR_DATA["DataLoader implementations"]
    end
    
    subgraph "Evaluation System"
        SS_FACTORY["SpeechScore Factory"]
        SS_SCORELIST["ScoresList orchestration"]
        SS_METRICS["Metric implementations"]
    end
    
    subgraph "Model Storage"
        HF_MODELS["HuggingFace Models"]
        MS_MODELS["ModelScope Models"]
        CHECKPOINTS["Training Checkpoints"]
    end
    
    subgraph "Output Products"
        ENHANCED["Enhanced Audio"]
        SEPARATED["Separated Sources"]
        METRICS_OUT["Quality Scores"]
        TRAINED_MODELS["Trained Models"]
    end
    
    AUDIO --> CV_CLASS
    VIDEO --> CV_CLASS
    NUMPY --> CV_CLASS
    
    CV_CLASS --> CV_CALL
    CV_CALL --> CV_MODELS
    CV_MODELS --> ENHANCED
    CV_MODELS --> SEPARATED
    
    DATASETS --> TR_SOLVER
    TR_SOLVER --> TR_CONFIG
    TR_SOLVER --> TR_DATA
    TR_DATA --> TRAINED_MODELS
    TRAINED_MODELS --> HF_MODELS
    TRAINED_MODELS --> MS_MODELS
    
    HF_MODELS --> CV_MODELS
    MS_MODELS --> CV_MODELS
    
    ENHANCED --> SS_FACTORY
    SEPARATED --> SS_FACTORY
    SS_FACTORY --> SS_SCORELIST
    SS_SCORELIST --> SS_METRICS
    SS_METRICS --> METRICS_OUT
    
    SS_METRICS -.->|"evaluation feedback"| TR_SOLVER
```

Sources: [README.md:39-65]()

## Supported Tasks and Models

### Speech Processing Tasks

| Task | Sampling Rates | Models | Component |
|------|----------------|---------|-----------|
| Speech Enhancement | 16kHz, 48kHz | FRCRN, MossFormer2, MossFormerGAN | ClearVoice + Train |
| Speech Separation | 8kHz, 16kHz | MossFormer2_SS | ClearVoice + Train |
| Speech Super-Resolution | 48kHz | MossFormer2_SR | ClearVoice + Train |
| Target Speaker Extraction | 8kHz, 16kHz | Audio-Visual, Neuro-steered | Train |

### Model Architecture Integration

```mermaid
graph TB
    subgraph "Model Architectures"
        FRCRN["FRCRN_SE_16K<br/>Frequency Recurrent CRN"]
        MOSS_SE["MossFormer2_SE_48K<br/>Full-band Enhancement"]
        MOSS_GAN["MossFormerGAN_SE_16K<br/>GAN-based Enhancement"]
        MOSS_SS["MossFormer2_SS_16K<br/>Speech Separation"]
        MOSS_SR["MossFormer2_SR_48K<br/>Super-Resolution"]
        AV_TSE["AV_MossFormer2_TSE_16K<br/>Audio-Visual TSE"]
    end
    
    subgraph "ClearVoice Interface"
        CV_INIT["ClearVoice.__init__<br/>task + model_names"]
        CV_CALL["ClearVoice.__call__<br/>input processing"]
        CV_DECODE["decode_one_audio_batch<br/>model-specific logic"]
    end
    
    subgraph "Training Interface"
        SOLVER_BASE["SolverBase<br/>Abstract training logic"]
        SE_SOLVER["SESolver<br/>Enhancement training"]
        SS_SOLVER["SSSolver<br/>Separation training"]
        SR_SOLVER["SRSolver<br/>Super-resolution training"]
        TSE_SOLVER["TSESolver<br/>Extraction training"]
    end
    
    CV_INIT --> CV_CALL
    CV_CALL --> CV_DECODE
    
    CV_DECODE --> FRCRN
    CV_DECODE --> MOSS_SE
    CV_DECODE --> MOSS_GAN
    CV_DECODE --> MOSS_SS
    CV_DECODE --> MOSS_SR
    CV_DECODE --> AV_TSE
    
    SOLVER_BASE --> SE_SOLVER
    SOLVER_BASE --> SS_SOLVER
    SOLVER_BASE --> SR_SOLVER
    SOLVER_BASE --> TSE_SOLVER
    
    SE_SOLVER --> FRCRN
    SE_SOLVER --> MOSS_SE
    SE_SOLVER --> MOSS_GAN
    SS_SOLVER --> MOSS_SS
    SR_SOLVER --> MOSS_SR
    TSE_SOLVER --> AV_TSE
```

Sources: [README.md:45-53]()

## External Interfaces and Deployment

ClearerVoice-Studio provides multiple access methods for different user needs:

### Web Interfaces
- **HuggingFace Demo**: Interactive web interface for ClearVoice inference
- **ModelScope Demo**: Alternative web interface with extended GPU quota
- **SpeechScore Demo**: Dedicated interface for quality assessment

### Programmatic Access
- **Python Package**: `pip install clearvoice` for direct integration
- **Command Line Interface**: CLI tools for batch processing
- **NumPy Interface**: Direct array processing for pipeline integration

### Model Distribution
- **HuggingFace Hub**: Pre-trained model hosting and distribution
- **ModelScope Platform**: Alternative model hosting for Chinese users

## Quality Assurance and Metrics

The integrated SpeechScore system provides comprehensive evaluation capabilities with 16+ metrics covering:

- **Perceptual Quality**: PESQ, DNSMOS, NISQA
- **Intelligibility**: STOI measurements
- **Signal Fidelity**: SI-SDR, SNR variants
- **Spectral Analysis**: LSD, MCD, LLR metrics
- **Source Separation**: BSSEval metrics

This evaluation framework enables continuous quality monitoring across all speech processing tasks and supports research validation workflows.

Sources: [README.md:57-64](), [README.md:7](), [README.md:18](), [README.md:21-27]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth](clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth)
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py](clearvoice/clearvoice/models/mossformer2_sr/__init__.py)
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py](clearvoice/clearvoice/models/mossformer2_ss/__init__.py)
- [clearvoice/pyproject.toml](clearvoice/pyproject.toml)
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py](train/target_speaker_extraction/models/visual_frontend/resnet18.py)
- [train/target_speaker_extraction/requirements.txt](train/target_speaker_extraction/requirements.txt)

</details>



This document provides comprehensive instructions for installing and configuring ClearerVoice-Studio, a unified speech processing toolkit. It covers the installation of the core `clearvoice` inference platform, training infrastructure dependencies, and environment configuration required for speech enhancement, separation, super-resolution, and target speaker extraction tasks.

For information about using the ClearVoice inference platform after installation, see [ClearVoice Usage Guide](#3.3). For training setup specifics, see [Training Infrastructure](#4.5).

## System Components Overview

ClearerVoice-Studio consists of three main components that can be installed independently based on your use case:

```mermaid
graph TD
    subgraph "ClearerVoice-Studio Installation"
        CV["clearvoice Package<br/>📦 pip install clearvoice<br/>Inference Platform"]
        TR["train/ Directory<br/>🔧 Training Infrastructure<br/>Manual Setup Required"]  
        SS["SpeechScore Module<br/>📊 Evaluation Toolkit<br/>Included with clearvoice"]
    end
    
    subgraph "Core Dependencies"
        TORCH["torch>=2.0.1<br/>torchaudio>=2.0.2"]
        AUDIO["librosa==0.10.2.post1<br/>soundfile==0.12.1"]
        CV_DEPS["opencv-python==4.10.0.84<br/>pydub, scipy"]
        HF["huggingface-hub>=0.26.2<br/>Model Downloads"]
    end
    
    subgraph "Training Dependencies"
        TRAIN_DEPS["mir_eval==0.7<br/>pesq==0.0.4<br/>pystoi==0.4.1"]
        TB["tensorboard==2.14.0<br/>Training Visualization"]
        COMPLEX["torch-complex==0.4.4<br/>rotary-embedding-torch==0.8.3"]
    end
    
    CV --> TORCH
    CV --> AUDIO  
    CV --> CV_DEPS
    CV --> HF
    
    TR --> TRAIN_DEPS
    TR --> TB
    TR --> COMPLEX
    TR --> TORCH
    
    SS --> CV
```

Sources: [clearvoice/pyproject.toml:21-43](), [train/target_speaker_extraction/requirements.txt:1-18]()

## Installation Methods

### Method 1: Core Inference Platform (Recommended)

For most users who want to use pre-trained models for speech processing:

```bash
pip install clearvoice
```

This installs the main `clearvoice` package with all dependencies required for inference tasks.

### Method 2: Development Installation

For users who want to modify the codebase or train custom models:

```bash
git clone https://github.com/modelscope/ClearerVoice-Studio.git
cd ClearerVoice-Studio
pip install -e clearvoice/
```

### Method 3: Training Environment Setup

For users who want to train models, additional dependencies are required:

```bash
# After installing clearvoice
pip install -r train/target_speaker_extraction/requirements.txt
```

Sources: [clearvoice/pyproject.toml:8-10](), [train/target_speaker_extraction/requirements.txt:1-18]()

## Dependency Architecture

The following diagram shows the relationship between package components and their dependencies:

```mermaid
graph LR
    subgraph "clearvoice Package Structure"
        MAIN["clearvoice/__init__.py<br/>Main Entry Point"]
        MODELS["clearvoice/models/<br/>Model Implementations"]
        CONFIG["clearvoice/config/<br/>YAML Configurations"]
    end
    
    subgraph "Model Modules"
        FRCRN["clearvoice.models.frcrn_se_16k<br/>FRCRN_SE_16K"]
        MOSS_SE["clearvoice.models.mossformer2_se_48k<br/>MossFormer2_SE_48K"]
        MOSS_SS["clearvoice.models.mossformer2_ss<br/>MossFormer2_SS_16K"]
        AV_TSE["clearvoice.models.av_mossformer2_tse<br/>AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Runtime Dependencies"
        TORCH_LIB["torch, torchaudio<br/>Deep Learning Framework"]
        AUDIO_LIB["librosa, soundfile<br/>Audio Processing"]
        CV_LIB["opencv-python<br/>Video Processing"]
        HF_LIB["huggingface_hub<br/>Model Downloads"]
    end
    
    MAIN --> MODELS
    MAIN --> CONFIG
    
    MODELS --> FRCRN
    MODELS --> MOSS_SE  
    MODELS --> MOSS_SS
    MODELS --> AV_TSE
    
    FRCRN --> TORCH_LIB
    MOSS_SE --> TORCH_LIB
    MOSS_SS --> TORCH_LIB
    AV_TSE --> CV_LIB
    
    MODELS --> AUDIO_LIB
    MODELS --> HF_LIB
```

Sources: [clearvoice/pyproject.toml:48-56](), [clearvoice/clearvoice/models/mossformer2_ss/__init__.py:1](), [clearvoice/clearvoice/models/mossformer2_sr/__init__.py:1]()

## Core Dependencies

### Required Python Version

```bash
python >= 3.8
```

### Essential Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `>=2.0.1` | Deep learning framework |
| `torchaudio` | `>=2.0.2` | Audio processing with PyTorch |
| `librosa` | `==0.10.2.post1` | Audio analysis and feature extraction |
| `soundfile` | `==0.12.1` | Audio file I/O |
| `numpy` | `>=1.24.3,<2.0` | Numerical computations |
| `scipy` | `>=1.10.1` | Scientific computing |
| `opencv-python` | `==4.10.0.84` | Video processing for AV models |
| `huggingface-hub` | `>=0.26.2` | Model downloads |

### Optional Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pydub` | Latest | Additional audio format support |
| `gdown` | Latest | Google Drive downloads |
| `tqdm` | Latest | Progress bars |
| `yamlargparse` | Latest | Configuration parsing |

Sources: [clearvoice/pyproject.toml:21-43]()

## Training Environment Dependencies

For users setting up the training environment, additional packages are required:

### Evaluation Metrics
```bash
mir_eval==0.7          # Music information retrieval evaluation
pesq==0.0.4           # Perceptual evaluation of speech quality  
pystoi==0.4.1         # Short-time objective intelligibility
```

### Training Infrastructure
```bash
tensorboard==2.14.0    # Training visualization
torch-complex==0.4.4   # Complex number support for PyTorch
typeguard==4.3.0      # Runtime type checking
```

### Audio Processing Extensions
```bash
python_speech_features==0.6  # Speech feature extraction
rotary-embedding-torch==0.8.3  # Rotary position embeddings
```

Sources: [train/target_speaker_extraction/requirements.txt:1-18]()

## Model Downloads and Storage

The system automatically downloads pre-trained models on first use. The download process involves:

```mermaid
graph TD
    subgraph "Model Download Workflow"
        INIT["Model Initialization<br/>First Use"]
        CHECK["Check Local Cache<br/>~/.cache/huggingface/"]
        DL["Download from HuggingFace<br/>huggingface-hub"]
        LOAD["Load Model Weights<br/>torch.load()"]
    end
    
    subgraph "Model Sources"
        HF_REPO["HuggingFace Repository<br/>alibabasglab/*"]
        MS_REPO["ModelScope Repository<br/>Alternative Source"]
        LOCAL["Local Model Files<br/>Custom Checkpoints"]
    end
    
    INIT --> CHECK
    CHECK -->|"Not Found"| DL
    CHECK -->|"Found"| LOAD
    DL --> LOAD
    
    DL --> HF_REPO
    DL --> MS_REPO
    LOAD --> LOCAL
```

### Storage Locations

- **HuggingFace Models**: `~/.cache/huggingface/hub/`
- **Downloaded Weights**: Model-specific cache directories
- **Configuration Files**: Included in package installation

Sources: [train/target_speaker_extraction/models/visual_frontend/resnet18.py:22-27]()

## Environment Configuration

### CUDA Support

For GPU acceleration, ensure CUDA-compatible PyTorch installation:

```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"

# Install CUDA-enabled PyTorch (if needed)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Memory Requirements

| Component | RAM | VRAM (GPU) |
|-----------|-----|------------|
| Inference (16kHz) | 4GB | 2GB |
| Inference (48kHz) | 8GB | 4GB |
| Training | 16GB+ | 8GB+ |
| Batch Processing | Varies | Varies |

## Installation Verification

### Basic Installation Test

```python
# Test core package import
import clearvoice
print(f"ClearVoice version: {clearvoice.__version__}")

# Test model availability
from clearvoice import ClearVoice
model = ClearVoice(task="speech_enhancement", 
                   model_names=["MossFormer2_SE_48K"])
print("✓ Installation successful")
```

### Dependency Verification

```python
# Test key dependencies
import torch
import torchaudio  
import librosa
import soundfile
import cv2  # opencv-python
from huggingface_hub import hf_hub_download

print("✓ All core dependencies available")
```

### Training Environment Test

```python
# Test training dependencies (if installed)
try:
    import mir_eval
    import pesq
    import pystoi
    import tensorboard
    print("✓ Training environment ready")
except ImportError as e:
    print(f"Training dependencies missing: {e}")
```

Sources: [clearvoice/pyproject.toml:8-19]()

## Troubleshooting Common Issues

### Import Errors

1. **ModuleNotFoundError**: Ensure `clearvoice` is installed in the active environment
2. **CUDA Issues**: Verify PyTorch CUDA compatibility with your GPU
3. **Audio Library Conflicts**: Use exact versions specified in requirements

### Model Download Issues

1. **Network Connectivity**: Check internet connection for HuggingFace downloads
2. **Disk Space**: Ensure sufficient space in `~/.cache/` directory
3. **Authentication**: Some models may require HuggingFace authentication

### Memory Issues

1. **Insufficient RAM**: Reduce batch size or use 16kHz models
2. **GPU Memory**: Enable gradient checkpointing for training
3. **Disk Space**: Monitor model cache directory size

Sources: [clearvoice/pyproject.toml:26-42](), [train/target_speaker_extraction/requirements.txt:1-18]()

---

# Page: ClearVoice Inference Platform

# ClearVoice Inference Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/README.md](clearvoice/README.md)
- [clearvoice/demo.py](clearvoice/demo.py)
- [clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav](clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav)
- [clearvoice/streamlit_app.py](clearvoice/streamlit_app.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the ClearVoice unified inference platform, which provides a streamlined interface for running pre-trained speech processing models. ClearVoice enables speech enhancement, speech separation, speech super-resolution, and audio-visual target speaker extraction through a single, consistent API.

For information about training these models, see [Training Platform](#4). For evaluation and quality assessment, see [SpeechScore Evaluation Platform](#5). For detailed model architectures, see [Model Architectures](#6).

## Overview

ClearVoice serves as the production inference component of ClearerVoice-Studio, automatically managing model downloads from HuggingFace and providing a unified interface across multiple speech processing tasks. The platform supports both programmatic and interactive usage through Python APIs, command-line interfaces, and web applications.

### Supported Tasks and Models

| Task | Sampling Rate | Available Models |
|------|---------------|------------------|
| Speech Enhancement | 16kHz & 48kHz | `MossFormer2_SE_48K`, `FRCRN_SE_16K`, `MossFormerGAN_SE_16K` |
| Speech Separation | 16kHz | `MossFormer2_SS_16K` |
| Speech Super-Resolution | 48kHz | `MossFormer2_SR_48K` |
| Audio-Visual Target Speaker Extraction | 16kHz | `AV_MossFormer2_TSE_16K` |

**Sources:** [clearvoice/README.md:14-19]()

## Core Architecture

### ClearVoice Class Structure

```mermaid
graph TD
    subgraph "ClearVoice Core API"
        CV["ClearVoice(task, model_names)"]
        CALL["__call__(input_path, online_write, output_path)"]
        WRITE["write(output_wav, output_path)"]
    end
    
    subgraph "Input Processing"
        SINGLE["Single File Processing"]
        BATCH["Directory Processing"]
        SCP["SCP File Processing"]
        NUMPY["NumPy Array Processing"]
    end
    
    subgraph "Model Management"
        HF_AUTO["Automatic HuggingFace Download"]
        MODEL_LOAD["Model Loading & Initialization"]
        CHECKPOINT["./clearvoice/checkpoints/"]
    end
    
    subgraph "Output Handling"
        ONLINE["online_write=True"]
        RETURN["online_write=False"]
        FORMATS["Multiple Audio Formats"]
    end
    
    CV --> CALL
    CV --> WRITE
    CV --> MODEL_LOAD
    
    CALL --> SINGLE
    CALL --> BATCH
    CALL --> SCP
    CALL --> NUMPY
    
    MODEL_LOAD --> HF_AUTO
    HF_AUTO --> CHECKPOINT
    
    CALL --> ONLINE
    CALL --> RETURN
    WRITE --> FORMATS
    
    SINGLE --> ONLINE
    SINGLE --> RETURN
    BATCH --> ONLINE
    SCP --> ONLINE
```

**Sources:** [clearvoice/README.md:32-117](), [clearvoice/demo.py:1-117]()

### Processing Pipeline Architecture

```mermaid
graph LR
    subgraph "Input Layer"
        AUDIO_IN["Audio Files\n(.wav, .mp3, .flac, etc.)"]
        VIDEO_IN["Video Files\n(.avi, .mp4, .mov, .webm)"]
        NUMPY_IN["NumPy Arrays\n(programmatic input)"]
    end
    
    subgraph "ClearVoice Processing"
        DECODE["decode_one_audio_batch()"]
        SEGMENT["Segmentation Logic\n(Long Audio Handling)"]
        OVERLAP["Overlap Processing\n(Quality Preservation)"]
    end
    
    subgraph "Model Implementations"
        FRCRN["FRCRN_SE_16K"]
        MOSS_SE["MossFormer2_SE_48K"]
        MOSS_GAN["MossFormerGAN_SE_16K"]
        MOSS_SS["MossFormer2_SS_16K"]
        MOSS_SR["MossFormer2_SR_48K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Output Layer"
        ENHANCED["Enhanced Audio"]
        SEPARATED["Separated Speakers"]
        SUPER_RES["Super-Resolution Audio"]
        EXTRACTED["Extracted Target Speaker"]
    end
    
    AUDIO_IN --> DECODE
    VIDEO_IN --> DECODE
    NUMPY_IN --> DECODE
    
    DECODE --> SEGMENT
    SEGMENT --> OVERLAP
    
    OVERLAP --> FRCRN
    OVERLAP --> MOSS_SE
    OVERLAP --> MOSS_GAN
    OVERLAP --> MOSS_SS
    OVERLAP --> MOSS_SR
    OVERLAP --> AV_TSE
    
    FRCRN --> ENHANCED
    MOSS_SE --> ENHANCED
    MOSS_GAN --> ENHANCED
    MOSS_SS --> SEPARATED
    MOSS_SR --> SUPER_RES
    AV_TSE --> EXTRACTED
```

**Sources:** [clearvoice/README.md:88-89](), [clearvoice/demo.py:8-116]()

## Key Components

### Model Initialization and Management

The `ClearVoice` class constructor requires two primary parameters:
- `task`: Specifies the processing task (`'speech_enhancement'`, `'speech_separation'`, `'speech_super_resolution'`, `'target_speaker_extraction'`)
- `model_names`: List of model identifiers corresponding to pre-trained models

Models are automatically downloaded from HuggingFace repositories and cached locally in `./clearvoice/checkpoints/`. If automatic download fails, models can be manually downloaded from ModelScope.

**Sources:** [clearvoice/README.md:21-22](), [clearvoice/README.md:98-99]()

### Input Processing Methods

The `__call__` method supports multiple input modes:

1. **Single File Processing**: Direct file path input
2. **Directory Processing**: Processes all compatible files in a directory
3. **SCP File Processing**: Processes files listed in a script file format
4. **NumPy Array Processing**: Direct array input for programmatic usage

**Sources:** [clearvoice/README.md:100-108](), [clearvoice/demo.py:8-15]()

### Output Management

ClearVoice provides two output modes controlled by the `online_write` parameter:

- `online_write=True`: Automatically saves processed audio to specified output paths during processing
- `online_write=False`: Returns processed audio arrays for programmatic handling, requiring manual saving via the `write()` method

**Sources:** [clearvoice/README.md:115-116](), [clearvoice/demo.py:8-9]()

## Interface Options

### Python API

```python
from clearvoice import ClearVoice

# Initialize for speech enhancement
myClearVoice = ClearVoice(task='speech_enhancement', 
                         model_names=['MossFormer2_SE_48K'])

# Process single file
output_wav = myClearVoice(input_path='input.wav', online_write=False)
myClearVoice.write(output_wav, output_path='output.wav')
```

**Sources:** [clearvoice/README.md:95-102]()

### Web Interface

The platform includes a Streamlit-based web application (`streamlit_app.py`) providing:

- Interactive file upload for audio/video processing
- Model selection interface
- Real-time processing with progress indicators
- VAD (Voice Activity Detection) preprocessing options
- Support for all core ClearVoice tasks

**Sources:** [clearvoice/streamlit_app.py:28-220]()

### Demo Applications

Multiple demonstration scripts showcase different usage patterns:

- `demo.py`: Comprehensive examples for all supported tasks and models
- `demo_with_more_comments.py`: Detailed commented examples
- `demo_Numpy2Numpy.py`: NumPy-to-NumPy processing examples

**Sources:** [clearvoice/README.md:67-87](), [clearvoice/demo.py:1-117]()

## Format Support

### Audio Formats
Supported input formats include `.wav`, `.mp3`, `.flac`, `.ogg`, `.aac`, `.aiff`

### Video Formats  
Supported input formats include `.avi`, `.mp4`, `.mov`, `.webm`

Video processing extracts audio tracks for speech processing while preserving video content in target speaker extraction tasks.

**Sources:** [clearvoice/README.md:88-89](), [clearvoice/demo.py:47-58]()

## Integration Architecture

```mermaid
graph TB
    subgraph "External Access Points"
        HF_DEMO["HuggingFace Space Demo"]
        MS_DEMO["ModelScope Space Demo"]
        PYTHON_API["Python API"]
        STREAMLIT["Streamlit Web App"]
    end
    
    subgraph "ClearVoice Core"
        CV_CLASS["ClearVoice Class"]
        CALL_METHOD["__call__ Method"]
        WRITE_METHOD["write Method"]
    end
    
    subgraph "Model Storage"
        HF_MODELS["HuggingFace Models"]
        MS_MODELS["ModelScope Models"]
        LOCAL_CACHE["Local Checkpoint Cache"]
    end
    
    subgraph "Processing Tasks"
        SE_TASK["speech_enhancement"]
        SS_TASK["speech_separation"] 
        SR_TASK["speech_super_resolution"]
        TSE_TASK["target_speaker_extraction"]
    end
    
    HF_DEMO --> CV_CLASS
    MS_DEMO --> CV_CLASS
    PYTHON_API --> CV_CLASS
    STREAMLIT --> CV_CLASS
    
    CV_CLASS --> CALL_METHOD
    CV_CLASS --> WRITE_METHOD
    
    CV_CLASS -.->|downloads| HF_MODELS
    CV_CLASS -.->|downloads| MS_MODELS
    HF_MODELS --> LOCAL_CACHE
    MS_MODELS --> LOCAL_CACHE
    
    CV_CLASS --> SE_TASK
    CV_CLASS --> SS_TASK
    CV_CLASS --> SR_TASK
    CV_CLASS --> TSE_TASK
```

**Sources:** [clearvoice/README.md:3](), [clearvoice/streamlit_app.py:1-10]()

---

# Page: ClearVoice Architecture

# ClearVoice Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/__init__.py](clearvoice/clearvoice/__init__.py)
- [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml](clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml)
- [clearvoice/clearvoice/models/frcrn_se/frcrn.py](clearvoice/clearvoice/models/frcrn_se/frcrn.py)
- [clearvoice/clearvoice/networks.py](clearvoice/clearvoice/networks.py)
- [clearvoice/clearvoice/utils/bandwidth_sub.py](clearvoice/clearvoice/utils/bandwidth_sub.py)
- [clearvoice/clearvoice/utils/decode_batch.py](clearvoice/clearvoice/utils/decode_batch.py)
- [clearvoice/demo_Numpy2Numpy.py](clearvoice/demo_Numpy2Numpy.py)
- [clearvoice/samples/speech2_short.wav](clearvoice/samples/speech2_short.wav)

</details>



This document provides a comprehensive technical overview of the ClearVoice inference platform's internal architecture, including its class hierarchy, processing pipeline, and model implementations. It covers the core components that enable unified inference across multiple speech processing tasks.

For information about model training infrastructure, see [Training Platform](#4). For usage examples and API documentation, see [ClearVoice Usage Guide](#3.3). For details about specific model architectures, see [Model Architectures](#6).

## Architecture Overview

ClearVoice implements a unified inference platform using a hierarchical class structure built around a common `SpeechModel` base class. The architecture supports multiple speech processing tasks through task-specific model implementations while providing a consistent interface through the main `ClearVoice` class.

```mermaid
graph TB
    subgraph "Public Interface Layer"
        CV["ClearVoice"]
        NW["network_wrapper()"]
    end
    
    subgraph "Model Abstraction Layer"
        SM["SpeechModel (Base Class)"]
        FRCRN["CLS_FRCRN_SE_16K"]
        MOSS_SE["CLS_MossFormer2_SE_48K"]
        MOSS_GAN["CLS_MossFormerGAN_SE_16K"]
        MOSS_SS["CLS_MossFormer2_SS_16K"]
        MOSS_SR["CLS_MossFormer2_SR_48K"]
        AV_TSE["CLS_AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Processing Layer"
        DR["DataReader"]
        DECODE["decode_one_audio_batch()"]
        BATCH_DECODE["decode_one_audio()"]
    end
    
    subgraph "Model Implementations"
        FRCRN_MODEL["DCCRN"]
        MOSS_MODELS["MossFormer2 variants"]
        AV_MODEL["AV_MossFormer2"]
    end
    
    CV --> NW
    NW --> SM
    SM --> FRCRN
    SM --> MOSS_SE
    SM --> MOSS_GAN
    SM --> MOSS_SS
    SM --> MOSS_SR
    SM --> AV_TSE
    
    FRCRN --> DR
    MOSS_SE --> DR
    MOSS_GAN --> DR
    MOSS_SS --> DR
    MOSS_SR --> DR
    AV_TSE --> DR
    
    SM --> DECODE
    SM --> BATCH_DECODE
    
    DECODE --> FRCRN_MODEL
    DECODE --> MOSS_MODELS
    DECODE --> AV_MODEL
```

**Sources:** [clearvoice/__init__.py:12-89](), [clearvoice/networks.py:31-641]()

## Core Class Hierarchy

The ClearVoice architecture is built around a well-defined class hierarchy that provides consistent interfaces while allowing for model-specific implementations.

### Main Interface Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `ClearVoice` | Public API entry point | `__call__()`, `call_t2t_mode()`, `call_io_mode()` |
| `network_wrapper` | Model factory function | Returns configured model instances |
| `SpeechModel` | Abstract base class | `process()`, `decode()`, `load_model()` |

### Model Implementation Classes

```mermaid
graph TD
    SM["SpeechModel"]
    
    subgraph "Speech Enhancement Models"
        FRCRN["CLS_FRCRN_SE_16K"]
        MOSS_SE["CLS_MossFormer2_SE_48K"]
        MOSS_GAN["CLS_MossFormerGAN_SE_16K"]
    end
    
    subgraph "Speech Separation"
        MOSS_SS["CLS_MossFormer2_SS_16K"]
    end
    
    subgraph "Speech Super-Resolution"
        MOSS_SR["CLS_MossFormer2_SR_48K"]
    end
    
    subgraph "Target Speaker Extraction"
        AV_TSE["CLS_AV_MossFormer2_TSE_16K"]
    end
    
    SM --> FRCRN
    SM --> MOSS_SE
    SM --> MOSS_GAN
    SM --> MOSS_SS
    SM --> MOSS_SR
    SM --> AV_TSE
    
    FRCRN -.->|"self.model"| DCCRN_MODEL["DCCRN"]
    MOSS_SE -.->|"self.model"| MOSS_MODEL["MossFormer2_SE_48K"]
    MOSS_SR -.->|"self.model[0,1]"| SR_MODELS["MossFormer2 + Generator"]
```

**Sources:** [clearvoice/networks.py:453-641](), [clearvoice/__init__.py:16-42]()

## Processing Pipeline Architecture

The processing pipeline handles two primary modes: file I/O mode and tensor-to-tensor mode, with different processing paths optimized for each use case.

### Dual Processing Modes

```mermaid
flowchart TD
    INPUT[Input]
    
    subgraph "Mode Detection"
        CHECK{"`Input Type?`"}
    end
    
    subgraph "File I/O Mode"
        IO_PROCESS["call_io_mode()"]
        DATA_READER["DataReader"]
        BATCH_LOOP["Batch Processing Loop"]
        WRITE_OUTPUT["write_audio()"]
    end
    
    subgraph "Tensor Mode"
        T2T_PROCESS["call_t2t_mode()"]
        DECODE_DATA["decode_data()"]
        BATCH_DECODE["decode_one_audio_batch()"]
    end
    
    subgraph "Core Decoding"
        NETWORK_SWITCH{"`args.network`"}
        FRCRN_DECODE["decode_one_audio_frcrn_se_16k()"]
        MOSS_SE_DECODE["decode_one_audio_mossformer2_se_48k()"]
        MOSS_GAN_DECODE["decode_one_audio_mossformergan_se_16k()"]
        MOSS_SS_DECODE["decode_one_audio_mossformer2_ss_16k()"]
        MOSS_SR_DECODE["decode_one_audio_mossformer2_sr_48k()"]
    end
    
    INPUT --> CHECK
    CHECK -->|"str"| IO_PROCESS
    CHECK -->|"np.ndarray/torch.Tensor"| T2T_PROCESS
    
    IO_PROCESS --> DATA_READER
    DATA_READER --> BATCH_LOOP
    BATCH_LOOP --> WRITE_OUTPUT
    
    T2T_PROCESS --> DECODE_DATA
    DECODE_DATA --> BATCH_DECODE
    
    BATCH_DECODE --> NETWORK_SWITCH
    NETWORK_SWITCH --> FRCRN_DECODE
    NETWORK_SWITCH --> MOSS_SE_DECODE
    NETWORK_SWITCH --> MOSS_GAN_DECODE
    NETWORK_SWITCH --> MOSS_SS_DECODE
    NETWORK_SWITCH --> MOSS_SR_DECODE
```

**Sources:** [clearvoice/__init__.py:44-72](), [clearvoice/utils/decode_batch.py:22-51](), [clearvoice/networks.py:238-323]()

### Segmentation and Windowing

ClearVoice implements intelligent audio segmentation for processing long audio sequences efficiently while maintaining quality through overlap handling.

```mermaid
graph TB
    subgraph "Segmentation Decision"
        AUDIO_LENGTH{"`Audio Length > \none_time_decode_length?`"}
        NO_SEG["Direct Processing"]
        USE_SEG["Segmented Processing"]
    end
    
    subgraph "Segmented Processing Pipeline"
        WINDOW_CALC["window = sampling_rate * decode_window"]
        STRIDE_CALC["stride = window * 0.75"]
        PADDING["Padding Logic"]
        OVERLAP_HANDLING["give_up_length = (window - stride) // 2"]
        SEGMENT_LOOP["Sliding Window Loop"]
        RECONSTRUCTION["Output Reconstruction"]
    end
    
    AUDIO_LENGTH -->|"No"| NO_SEG
    AUDIO_LENGTH -->|"Yes"| USE_SEG
    
    USE_SEG --> WINDOW_CALC
    WINDOW_CALC --> STRIDE_CALC
    STRIDE_CALC --> PADDING
    PADDING --> OVERLAP_HANDLING
    OVERLAP_HANDLING --> SEGMENT_LOOP
    SEGMENT_LOOP --> RECONSTRUCTION
```

**Sources:** [clearvoice/utils/decode_batch.py:69-124](), [clearvoice/utils/decode_batch.py:143-193]()

## Model-Specific Decoding Implementations

Each model type implements specialized decoding logic optimized for its architecture and task requirements.

### FRCRN Speech Enhancement Pipeline

```mermaid
graph LR
    subgraph "FRCRN Processing"
        INPUT_AUDIO["Input Audio Tensor"]
        STFT_CONV["ConvSTFT"]
        COMPLEX_SPLIT["Complex Split (Real/Imag)"]
        UNET1["UNet (First Stage)"]
        UNET2["UNet (Second Stage)"]
        MASK_APPLY["apply_mask()"]
        ISTFT_CONV["ConviSTFT"]
        OUTPUT_AUDIO["Enhanced Audio"]
    end
    
    INPUT_AUDIO --> STFT_CONV
    STFT_CONV --> COMPLEX_SPLIT
    COMPLEX_SPLIT --> UNET1
    UNET1 --> UNET2
    UNET2 --> MASK_APPLY
    MASK_APPLY --> ISTFT_CONV
    ISTFT_CONV --> OUTPUT_AUDIO
```

**Sources:** [clearvoice/utils/decode_batch.py:126-193](), [clearvoice/models/frcrn_se/frcrn.py:125-163]()

### MossFormer2 Speech Enhancement Pipeline

```mermaid
graph LR
    subgraph "MossFormer2 SE Processing"
        AUDIO_IN["Input Audio"]
        NORMALIZE["Normalize to MAX_WAV_VALUE"]
        FBANK_COMPUTE["compute_fbank()"]
        DELTA_COMPUTE["Delta Computation"]
        CONCAT_FEATURES["Concatenate Features"]
        MOSSFORMER["MossFormer2 Model"]
        PRED_MASK["Predicted Mask"]
        STFT_APPLY["STFT + Mask Application"]
        ISTFT_RECONSTRUCT["ISTFT Reconstruction"]
        DENORMALIZE["Denormalize Output"]
    end
    
    AUDIO_IN --> NORMALIZE
    NORMALIZE --> FBANK_COMPUTE
    FBANK_COMPUTE --> DELTA_COMPUTE
    DELTA_COMPUTE --> CONCAT_FEATURES
    CONCAT_FEATURES --> MOSSFORMER
    MOSSFORMER --> PRED_MASK
    PRED_MASK --> STFT_APPLY
    STFT_APPLY --> ISTFT_RECONSTRUCT
    ISTFT_RECONSTRUCT --> DENORMALIZE
```

**Sources:** [clearvoice/utils/decode_batch.py:315-479]()

### Multi-Speaker Separation Output Handling

```mermaid
graph TD
    subgraph "Speech Separation Output"
        MODEL_OUTPUT["Model Output List"]
        SPEAKER_LOOP["For each speaker"]
        RMS_NORMALIZE["RMS Normalization"]
        SPEAKER_OUTPUTS["outputs[spk]"]
    end
    
    subgraph "Output Format"
        NUMPY_ARRAY["np.array(out)"]
        SHAPE_INFO["`Shape: [num_spks, batch, length]`"]
    end
    
    MODEL_OUTPUT --> SPEAKER_LOOP
    SPEAKER_LOOP --> RMS_NORMALIZE
    RMS_NORMALIZE --> SPEAKER_OUTPUTS
    SPEAKER_OUTPUTS --> NUMPY_ARRAY
    NUMPY_ARRAY --> SHAPE_INFO
```

**Sources:** [clearvoice/utils/decode_batch.py:112-124]()

## Device Management and Model Loading

ClearVoice implements automatic device detection and model loading with fallback mechanisms for both local and remote model checkpoints.

### Device Selection Logic

```mermaid
graph TD
    START["Device Selection"]
    MPS_CHECK{"`mps.is_available()?`"}
    CUDA_CHECK{"`torch.cuda.is_available()?`"}
    GPU_SELECT["get_free_gpu()"]
    GPU_FOUND{"`free_gpu_id is not None?`"}
    
    subgraph "Device Assignment"
        USE_MPS["device = torch.device('cpu')"]
        USE_CUDA["device = torch.device('cuda')"]
        USE_CPU["device = torch.device('cpu')"]
    end
    
    START --> MPS_CHECK
    MPS_CHECK -->|"Yes"| USE_MPS
    MPS_CHECK -->|"No"| CUDA_CHECK
    CUDA_CHECK -->|"Yes"| GPU_SELECT
    CUDA_CHECK -->|"No"| USE_CPU
    GPU_SELECT --> GPU_FOUND
    GPU_FOUND -->|"Yes"| USE_CUDA
    GPU_FOUND -->|"No"| USE_CPU
```

**Sources:** [clearvoice/networks.py:55-76](), [clearvoice/networks.py:83-111]()

### Model Loading Strategy

```mermaid
graph TB
    subgraph "Model Loading Pipeline"
        CHECK_LOCAL{"`best_name exists?`"}
        DOWNLOAD["download_model()"]
        DOWNLOAD_SUCCESS{"`Download successful?`"}
        LOAD_LOGIC{"`isinstance(model, nn.ModuleList)?`"}
        LOAD_SINGLE["_load_model(single)"]
        LOAD_MULTI["_load_model(multiple)"]
        STATE_MATCHING["State Dict Key Matching"]
    end
    
    subgraph "State Dict Matching Logic"
        EXACT_MATCH["Exact key match"]
        MODULE_STRIP["key.replace('module.', '')"]
        MODULE_ADD["'module.' + key"]
        SHAPE_CHECK["state[key].shape == pretrained[key].shape"]
    end
    
    CHECK_LOCAL -->|"No"| DOWNLOAD
    CHECK_LOCAL -->|"Yes"| LOAD_LOGIC
    DOWNLOAD --> DOWNLOAD_SUCCESS
    DOWNLOAD_SUCCESS -->|"Yes"| LOAD_LOGIC
    DOWNLOAD_SUCCESS -->|"No"| LOAD_LOGIC
    
    LOAD_LOGIC -->|"Yes"| LOAD_MULTI
    LOAD_LOGIC -->|"No"| LOAD_SINGLE
    
    LOAD_SINGLE --> STATE_MATCHING
    LOAD_MULTI --> STATE_MATCHING
    STATE_MATCHING --> EXACT_MATCH
    STATE_MATCHING --> MODULE_STRIP  
    STATE_MATCHING --> MODULE_ADD
    STATE_MATCHING --> SHAPE_CHECK
```

**Sources:** [clearvoice/networks.py:112-183]()

## Configuration Management

ClearVoice uses YAML configuration files to manage model parameters, decoding settings, and task-specific configurations.

### Configuration Structure

| Parameter Category | Key Parameters | Example Values |
|-------------------|----------------|----------------|
| **Model Config** | `network`, `checkpoint_dir` | `"MossFormer2_SS_16K"`, `"checkpoints/MossFormer2_SS_16K"` |
| **Audio Processing** | `sampling_rate`, `num_spks` | `16000`, `2` |
| **Decoding Settings** | `one_time_decode_length`, `decode_window` | `2`, `2` |
| **Model Architecture** | `encoder_kernel_size`, `mossformer_sequence_dim` | `16`, `512` |

**Sources:** [clearvoice/config/inference/MossFormer2_SS_16K.yaml:1-22]()

## Error Handling and Validation

The architecture includes robust error handling for model loading failures, unsupported input formats, and device compatibility issues.

```mermaid
graph TD
    subgraph "Error Handling Points"
        MODEL_DOWNLOAD_FAIL["Model Download Failure"]
        UNSUPPORTED_NETWORK["Unsupported Network Type"]
        DEVICE_ERROR["Device Assignment Error"]
        INPUT_TYPE_ERROR["Unknown Input Type"]
    end
    
    subgraph "Fallback Mechanisms"
        MANUAL_DOWNLOAD_MSG["Manual download message"]
        NETWORK_ERROR_MSG["'No network found!' message"]
        CPU_FALLBACK["Fallback to CPU"]
        TYPE_ERROR_MSG["'Unknown type:' message"]
    end
    
    MODEL_DOWNLOAD_FAIL --> MANUAL_DOWNLOAD_MSG
    UNSUPPORTED_NETWORK --> NETWORK_ERROR_MSG
    DEVICE_ERROR --> CPU_FALLBACK
    INPUT_TYPE_ERROR --> TYPE_ERROR_MSG
```

**Sources:** [clearvoice/networks.py:144-147](), [clearvoice/utils/decode_batch.py:49-50](), [clearvoice/__init__.py:50]()

---

# Page: ClearVoice Models and Capabilities

# ClearVoice Models and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/README.md](clearvoice/README.md)
- [clearvoice/clearvoice/__init__.py](clearvoice/clearvoice/__init__.py)
- [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml](clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml)
- [clearvoice/clearvoice/models/frcrn_se/frcrn.py](clearvoice/clearvoice/models/frcrn_se/frcrn.py)
- [clearvoice/demo.py](clearvoice/demo.py)
- [clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav](clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav)
- [clearvoice/samples/speech2_short.wav](clearvoice/samples/speech2_short.wav)
- [clearvoice/streamlit_app.py](clearvoice/streamlit_app.py)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive documentation of all models supported by the ClearVoice unified inference platform, including their capabilities, specifications, and performance characteristics. For architecture details and implementation specifics, see [ClearVoice Architecture](#3.1). For practical usage examples, see [ClearVoice Usage Guide](#3.3).

## Overview

ClearVoice supports four main speech processing tasks through six pre-trained models, each optimized for specific sampling rates and use cases. All models are automatically downloaded from HuggingFace during initialization and cached locally in `./clearvoice/checkpoints/`.

## Supported Tasks and Models

The following table summarizes all supported tasks and their corresponding models:

| Task | Sampling Rate | Model Names | HuggingFace Links |
|------|---------------|-------------|-------------------|
| Speech Enhancement | 16kHz & 48kHz | `MossFormer2_SE_48K`, `FRCRN_SE_16K`, `MossFormerGAN_SE_16K` | [MossFormer2_SE_48K](https://huggingface.co/alibabasglab/MossFormer2_SE_48K), [FRCRN_SE_16K](https://huggingface.co/alibabasglab/FRCRN_SE_16K), [MossFormerGAN_SE_16K](https://huggingface.co/alibabasglab/MossFormerGAN_SE_16K) |
| Speech Separation | 16kHz | `MossFormer2_SS_16K` | [MossFormer2_SS_16K](https://huggingface.co/alibabasglab/MossFormer2_SS_16K) |
| Speech Super-Resolution | 48kHz | `MossFormer2_SR_48K` | [MossFormer2_SR_48K](https://huggingface.co/alibabasglab/MossFormer2_SR_48K) |
| Target Speaker Extraction | 16kHz | `AV_MossFormer2_TSE_16K` | [AV_MossFormer2_TSE_16K](https://huggingface.co/alibabasglab/AV_MossFormer2_TSE_16K) |

## Task-to-Model-to-Code Mapping

```mermaid
graph TB
    subgraph "Task Layer"
        SE["speech_enhancement"]
        SS["speech_separation"]
        SR["speech_super_resolution"]
        TSE["target_speaker_extraction"]
    end
    
    subgraph "Model Layer"
        MOSS_SE["MossFormer2_SE_48K"]
        FRCRN["FRCRN_SE_16K"]
        MOSS_GAN["MossFormerGAN_SE_16K"]
        MOSS_SS["MossFormer2_SS_16K"]
        MOSS_SR["MossFormer2_SR_48K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Implementation Layer"
        FRCRN_PY["models/frcrn_se/frcrn.py<br/>FRCRN_SE_16K class"]
        MOSS_PY["models/mossformer2_se_48k/<br/>MossFormer2_SE_48K class"]
        MOSS_GAN_PY["models/mossformergan_se_16k/<br/>MossFormerGAN_SE_16K class"]
        MOSS_SS_PY["models/mossformer2_ss_16k/<br/>MossFormer2_SS_16K class"]
        MOSS_SR_PY["models/mossformer2_sr_48k/<br/>MossFormer2_SR_48K class"]
        AV_PY["models/av_mossformer2_tse_16k/<br/>AV_MossFormer2_TSE_16K class"]
    end
    
    SE --> MOSS_SE
    SE --> FRCRN
    SE --> MOSS_GAN
    SS --> MOSS_SS
    SR --> MOSS_SR
    TSE --> AV_TSE
    
    FRCRN --> FRCRN_PY
    MOSS_SE --> MOSS_PY
    MOSS_GAN --> MOSS_GAN_PY
    MOSS_SS --> MOSS_SS_PY
    MOSS_SR --> MOSS_SR_PY
    AV_TSE --> AV_PY
```

Sources: [clearvoice/README.md:14-19](), [clearvoice/__init__.py:22-32]()

## Model Architecture Categories

ClearVoice models fall into three main architectural categories:

### FRCRN-Based Models
- **FRCRN_SE_16K**: Full-band Recurrent Convolutional Neural Network for 16kHz speech enhancement
- Built on DCCRN architecture with enhanced UNet components
- Uses complex-valued processing with dual UNet masks

### MossFormer2-Based Models  
- **MossFormer2_SE_48K**: 48kHz full-band speech enhancement
- **MossFormer2_SS_16K**: 16kHz speech separation  
- **MossFormer2_SR_48K**: 48kHz speech super-resolution
- Transformer-based architecture optimized for speech processing

### GAN-Enhanced Models
- **MossFormerGAN_SE_16K**: GAN-enhanced MossFormer for 16kHz speech enhancement
- Combines transformer architecture with adversarial training

### Audio-Visual Models
- **AV_MossFormer2_TSE_16K**: Audio-visual target speaker extraction
- Processes both audio and visual modalities for speaker-specific enhancement

Sources: [clearvoice/models/frcrn_se/frcrn.py:88-106](), [clearvoice/README.md:14-19]()

## Model Initialization and Loading

```mermaid
graph LR
    subgraph "ClearVoice Class"
        INIT["__init__(task, model_names)"]
        WRAPPER["network_wrapper()"]
        MODELS["self.models[]"]
    end
    
    subgraph "Model Loading Process"
        TASK_MAP["Task Validation"]
        MODEL_FETCH["HuggingFace Download"]
        CONFIG_LOAD["YAML Config Loading"]
        CHECKPOINT["Checkpoint Loading"]
    end
    
    subgraph "Model Objects"
        MODEL_OBJ["Individual Model Objects"]
        PROCESS["process() method"]
        DECODE["decode_data() method"]
    end
    
    INIT --> WRAPPER
    WRAPPER --> TASK_MAP
    TASK_MAP --> MODEL_FETCH
    MODEL_FETCH --> CONFIG_LOAD
    CONFIG_LOAD --> CHECKPOINT
    CHECKPOINT --> MODEL_OBJ
    MODEL_OBJ --> MODELS
    MODELS --> PROCESS
    MODELS --> DECODE
```

Sources: [clearvoice/__init__.py:16-42](), [clearvoice/__init__.py:38-42]()

## Speech Enhancement Models

### MossFormer2_SE_48K
- **Sampling Rate**: 48kHz
- **Use Case**: Full-band speech enhancement with highest quality
- **Architecture**: MossFormer2 transformer-based 
- **Input/Output**: Single-channel audio → Enhanced single-channel audio

### FRCRN_SE_16K  
- **Sampling Rate**: 16kHz
- **Use Case**: Real-time speech enhancement applications
- **Architecture**: Complex-valued RNN with dual UNet masks
- **Key Features**: Low computational complexity, complex spectral processing

### MossFormerGAN_SE_16K
- **Sampling Rate**: 16kHz  
- **Use Case**: High-quality speech enhancement with perceptual optimization
- **Architecture**: MossFormer with GAN training
- **Key Features**: Best perceptual quality in 16kHz category

Sources: [clearvoice/README.md:122-152](), [clearvoice/models/frcrn_se/frcrn.py:50-86]()

## Speech Separation Models

### MossFormer2_SS_16K
- **Sampling Rate**: 16kHz
- **Use Case**: Separating mixed speech from multiple speakers
- **Architecture**: MossFormer2 with dual-path processing
- **Input/Output**: Mixed audio → Separated speaker tracks
- **Configuration**: Supports 2-speaker separation by default

**Key Parameters**:
```yaml
num_spks: 2
encoder_kernel_size: 16  
encoder_embedding_dim: 512
mossformer_sequence_dim: 512
num_mossformer_layer: 24
```

Sources: [clearvoice/config/inference/MossFormer2_SS_16K.yaml:17-22](), [clearvoice/README.md:154-169]()

## Speech Super-Resolution Models

### MossFormer2_SR_48K
- **Sampling Rate**: 48kHz output (from lower-rate inputs)
- **Use Case**: Upsampling speech from 16kHz/24kHz/32kHz to 48kHz
- **Architecture**: MossFormer2 with frequency upsampling layers
- **Input/Output**: Low-rate audio → High-rate (48kHz) audio
- **Typical Workflow**: Often combined with speech enhancement for noisy inputs

Sources: [clearvoice/README.md:171-180](), [clearvoice/demo.py:17-36]()

## Target Speaker Extraction Models  

### AV_MossFormer2_TSE_16K
- **Sampling Rate**: 16kHz
- **Use Case**: Extracting target speaker from multi-speaker audio using visual cues
- **Architecture**: Audio-visual MossFormer2 with cross-modal attention
- **Input/Output**: Video file → Enhanced audio of target speaker
- **Modalities**: Audio + Visual facial information

Sources: [clearvoice/README.md:18-19](), [clearvoice/demo.py:108-116]()

## Model Performance Characteristics

### Speech Enhancement Performance (VoiceBank+DEMAND 16kHz)

| Model | PESQ | STOI | SI-SDR | SNR | P808_MOS |
|-------|------|------|---------|-----|----------|
| FRCRN_SE_16K | 3.23 | 0.95 | 19.22 | 19.16 | 3.59 |
| MossFormerGAN_SE_16K | **3.47** | **0.96** | **19.45** | **19.36** | 3.57 |
| MossFormer2_SE_48K | 3.16 | 0.95 | 19.38 | 19.22 | 3.53 |

### Speech Separation Performance (SI-SNRi)

| Model | LRS2_2Mix (16kHz) | WSJ0-2Mix (8kHz) | Libri2Mix (8kHz) | WHAM! (8kHz) |
|-------|-------------------|------------------|------------------|--------------|
| MossFormer2_SS_16K | **15.5** | 22.0 | 16.7 | **17.4** |

Sources: [clearvoice/README.md:126-141](), [clearvoice/README.md:158-167]()

## Processing Capabilities

### Input Format Support
- **Audio**: `.wav`, `.mp3`, `.flac`, `.ogg`, `.aac`, `.aiff`
- **Video**: `.avi`, `.mp4`, `.mov`, `.webm` (for TSE models)
- **Data**: NumPy arrays, PyTorch tensors (tensor-to-tensor mode)

### Processing Modes
- **Single File**: Process individual audio/video files
- **Batch Directory**: Process all files in a directory  
- **SCP Lists**: Process files listed in `.scp` format
- **Streaming**: Online write mode for large-scale processing

### Decode Parameters
- **Segmentation**: Automatic chunking for long audio (>2s default)
- **Overlap Handling**: Seamless reconstruction of segmented audio
- **Memory Management**: Efficient processing of large files

Sources: [clearvoice/demo.py:88-89](), [clearvoice/__init__.py:44-72](), [clearvoice/config/inference/MossFormer2_SS_16K.yaml:14-15]()

## Model Selection Guidelines

```mermaid
graph TD
    INPUT["Input Audio"]
    
    RATE_CHECK{"Sampling Rate?"}
    TASK_CHECK{"Processing Task?"}
    
    ENHANCE_16["Speech Enhancement<br/>16kHz"]
    ENHANCE_48["Speech Enhancement<br/>48kHz"]
    SEPARATE["Speech Separation"]
    SUPERRES["Super Resolution"]
    TSE["Target Speaker<br/>Extraction"]
    
    MODEL_16_QUALITY{"Quality Priority?"}
    MODEL_16_SPEED{"Speed Priority?"}
    
    FRCRN_FINAL["FRCRN_SE_16K<br/>Fast, Real-time"]
    MOSSGAN_FINAL["MossFormerGAN_SE_16K<br/>Best Quality"]
    MOSS48_FINAL["MossFormer2_SE_48K<br/>Full-band"]
    MOSS_SS_FINAL["MossFormer2_SS_16K<br/>Multi-speaker"]
    MOSS_SR_FINAL["MossFormer2_SR_48K<br/>Upsampling"]
    AV_FINAL["AV_MossFormer2_TSE_16K<br/>Audio-Visual"]
    
    INPUT --> TASK_CHECK
    TASK_CHECK -->|"Enhancement"| RATE_CHECK
    TASK_CHECK -->|"Separation"| SEPARATE
    TASK_CHECK -->|"Super-resolution"| SUPERRES  
    TASK_CHECK -->|"Target extraction"| TSE
    
    RATE_CHECK -->|"16kHz"| ENHANCE_16
    RATE_CHECK -->|"48kHz"| ENHANCE_48
    
    ENHANCE_16 --> MODEL_16_QUALITY
    MODEL_16_QUALITY -->|"High Quality"| MOSSGAN_FINAL
    MODEL_16_QUALITY -->|"Balanced"| MODEL_16_SPEED
    MODEL_16_SPEED -->|"Speed"| FRCRN_FINAL
    
    ENHANCE_48 --> MOSS48_FINAL
    SEPARATE --> MOSS_SS_FINAL
    SUPERRES --> MOSS_SR_FINAL
    TSE --> AV_FINAL
```

Sources: [clearvoice/README.md:126-152](), [clearvoice/demo.py:1-117]()

---

# Page: ClearVoice Usage Guide

# ClearVoice Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/README.md](clearvoice/README.md)
- [clearvoice/clearvoice/networks.py](clearvoice/clearvoice/networks.py)
- [clearvoice/clearvoice/utils/bandwidth_sub.py](clearvoice/clearvoice/utils/bandwidth_sub.py)
- [clearvoice/clearvoice/utils/decode_batch.py](clearvoice/clearvoice/utils/decode_batch.py)
- [clearvoice/demo.py](clearvoice/demo.py)
- [clearvoice/demo_Numpy2Numpy.py](clearvoice/demo_Numpy2Numpy.py)
- [clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav](clearvoice/samples/path_to_input_wavs_sr/LJSpeech-001-0001-22k.wav)
- [clearvoice/streamlit_app.py](clearvoice/streamlit_app.py)
- [requirements.txt](requirements.txt)

</details>



This document provides practical guidance on using the ClearVoice unified inference platform for speech processing tasks. It covers installation procedures, API usage patterns, input/output modes, and task-specific examples. For architectural details of ClearVoice, see [ClearVoice Architecture](#3.1). For information about available models and their capabilities, see [ClearVoice Models and Capabilities](#3.2).

## Installation and Setup

### PyPI Installation

The simplest installation method uses the published package:

```bash
pip install clearvoice
```

### GitHub Installation

For development or accessing the latest features:

```bash
git clone https://github.com/modelscope/ClearerVoice-Studio.git
cd ClearerVoice-Studio/clearvoice
pip install --editable .
```

### FFmpeg Dependency

ClearVoice requires FFmpeg for non-WAV audio format conversion. Installation varies by platform:

| Platform | Installation Command |
|----------|---------------------|
| Ubuntu/Debian | `sudo apt update && sudo apt install ffmpeg` |
| macOS | `brew install ffmpeg` |
| Windows | Download from https://ffmpeg.org/download.html |

**Sources:** [clearvoice/README.md:36-51]()

## Core Usage Interface

### ClearVoice Class Initialization

The primary interface is the `ClearVoice` class, which requires task specification and model selection:

```python
from clearvoice import ClearVoice

# Initialize for speech enhancement
myClearVoice = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
```

### Supported Tasks and Models

| Task | Available Models | Sampling Rate |
|------|------------------|---------------|
| `speech_enhancement` | `FRCRN_SE_16K`, `MossFormer2_SE_48K`, `MossFormerGAN_SE_16K` | 16kHz, 48kHz |
| `speech_separation` | `MossFormer2_SS_16K` | 16kHz |
| `speech_super_resolution` | `MossFormer2_SR_48K` | 48kHz |
| `target_speaker_extraction` | `AV_MossFormer2_TSE_16K` | 16kHz |

**Sources:** [clearvoice/README.md:14-19](), [clearvoice/networks.py:453-639]()

## Input Processing Modes

### File Path Processing

ClearVoice supports multiple input path types through the `input_path` parameter:

```mermaid
graph TB
    INPUT["ClearVoice.__call__()"]
    
    subgraph "Input Types"
        SINGLE["Single Audio File<br/>input.wav"]
        DIR["Directory<br/>path_to_input_wavs/"]
        SCP["SCP List File<br/>audio_samples.scp"]
        VIDEO["Video File<br/>video.mp4 (TSE only)"]
    end
    
    subgraph "DataReader Processing"
        READER["DataReader class"]
        LOADER["Audio loading & validation"]
        METADATA["Extract metadata<br/>(sample_rate, channels, etc.)"]
    end
    
    subgraph "Model Processing"
        DECODE["decode_one_audio()"]
        BATCH["decode_one_audio_batch()"]
    end
    
    INPUT --> SINGLE
    INPUT --> DIR
    INPUT --> SCP
    INPUT --> VIDEO
    
    SINGLE --> READER
    DIR --> READER
    SCP --> READER
    VIDEO --> READER
    
    READER --> LOADER
    LOADER --> METADATA
    METADATA --> DECODE
    METADATA --> BATCH
```

**Sources:** [clearvoice/demo.py:8-15](), [clearvoice/networks.py:238-322]()

### Numpy Array Processing

For programmatic access, ClearVoice supports direct numpy array input:

```python
import numpy as np
import soundfile as sf

# Load audio as numpy array
audio, sr = sf.read('input.wav')
if sr != 48000:
    audio = librosa.resample(audio, orig_sr=sr, target_sr=48000)

# Reshape for batch processing
audio = np.reshape(audio, [1, audio.shape[0]])
audio = audio.astype(np.float32)

# Process with ClearVoice
output_wav = myClearVoice(audio, False)  # False = don't use online_write
```

**Sources:** [clearvoice/demo_Numpy2Numpy.py:15-26]()

## Output Modes

### Online vs Offline Writing

ClearVoice provides two output modes controlled by the `online_write` parameter:

```mermaid
graph LR
    subgraph "online_write=True"
        ONLINE_INPUT["Input Processing"]
        ONLINE_PROCESS["Model Inference"]
        ONLINE_WRITE["write_audio()"]
        ONLINE_DISK["Direct to Disk"]
        
        ONLINE_INPUT --> ONLINE_PROCESS
        ONLINE_PROCESS --> ONLINE_WRITE
        ONLINE_WRITE --> ONLINE_DISK
    end
    
    subgraph "online_write=False"
        OFFLINE_INPUT["Input Processing"]
        OFFLINE_PROCESS["Model Inference"]
        OFFLINE_MEMORY["Return to Memory"]
        OFFLINE_WRITE["myClearVoice.write()"]
        OFFLINE_DISK["Save Later"]
        
        OFFLINE_INPUT --> OFFLINE_PROCESS
        OFFLINE_PROCESS --> OFFLINE_MEMORY
        OFFLINE_MEMORY --> OFFLINE_WRITE
        OFFLINE_WRITE --> OFFLINE_DISK
    end
```

### Output Writing Methods

| Method | Usage | Best For |
|--------|-------|----------|
| `online_write=True` | Automatic disk writing during processing | Batch processing, memory efficiency |
| `online_write=False` + `write()` | Manual writing after processing | Single files, custom output handling |
| Direct numpy output | Return arrays without file I/O | Integration with other systems |

**Sources:** [clearvoice/README.md:115-116](), [clearvoice/networks.py:300-322]()

## Task-Specific Usage Examples

### Speech Enhancement

```python
# 48kHz full-band enhancement
myClearVoice = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
output_wav = myClearVoice(input_path='noisy_audio.wav', online_write=False)
myClearVoice.write(output_wav, output_path='enhanced_audio.wav')

# 16kHz enhancement with FRCRN
myClearVoice = ClearVoice(task='speech_enhancement', model_names=['FRCRN_SE_16K'])
myClearVoice(input_path='input_directory/', online_write=True, output_path='output_directory/')
```

### Speech Separation

```python
myClearVoice = ClearVoice(task='speech_separation', model_names=['MossFormer2_SS_16K'])
output_wav = myClearVoice(input_path='mixed_speech.wav', online_write=False)

# Output contains separated speakers
# output_wav shape: [num_speakers, batch, length]
for spk in range(2):  # Assuming 2 speakers
    speaker_file = f'separated_speaker_{spk+1}.wav'
    sf.write(speaker_file, output_wav[spk, 0, :], 16000)
```

### Audio-Visual Target Speaker Extraction

```python
myClearVoice = ClearVoice(task='target_speaker_extraction', model_names=['AV_MossFormer2_TSE_16K'])

# Process video files containing target speaker
myClearVoice(input_path='video_directory/', online_write=True, output_path='extracted_audio/')

# Or process individual video
myClearVoice(input_path='target_speaker_video.mp4', online_write=True, output_path='output/')
```

**Sources:** [clearvoice/demo.py:38-117](), [clearvoice/demo_Numpy2Numpy.py:10-101]()

## Advanced Processing Patterns

### Cascaded Processing

For complex workflows, models can be chained together:

```python
# Speech enhancement followed by super-resolution
enhancer = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
super_resolver = ClearVoice(task='speech_super_resolution', model_names=['MossFormer2_SR_48K'])

# Enhance first
enhanced = enhancer(input_path='noisy_speech.wav', online_write=False)
enhancer.write(enhanced, output_path='temp_enhanced.wav')

# Then super-resolve
final_output = super_resolver(input_path='temp_enhanced.wav', online_write=False)
super_resolver.write(final_output, output_path='final_output.wav')
```

### Batch Processing Architecture

```mermaid
graph TB
    subgraph "ClearVoice Batch Processing"
        INIT["ClearVoice(task, model_names)"]
        LOAD_MODEL["SpeechModel.load_model()"]
        
        subgraph "Processing Loop"
            READER["DataReader.__getitem__()"]
            SEGMENT["Audio Segmentation<br/>(if length > decode_window)"]
            DECODE["decode_one_audio()"]
            WRITE["write_audio()"]
        end
        
        subgraph "Model Classes"
            FRCRN["CLS_FRCRN_SE_16K"]
            MOSS48["CLS_MossFormer2_SE_48K"]
            MOSSGAN["CLS_MossFormerGAN_SE_16K"]
            MOSSS["CLS_MossFormer2_SS_16K"]
            MOSSSR["CLS_MossFormer2_SR_48K"]
            AV_TSE["CLS_AV_MossFormer2_TSE_16K"]
        end
    end
    
    INIT --> LOAD_MODEL
    LOAD_MODEL --> FRCRN
    LOAD_MODEL --> MOSS48
    LOAD_MODEL --> MOSSGAN
    LOAD_MODEL --> MOSSS
    LOAD_MODEL --> MOSSSR
    LOAD_MODEL --> AV_TSE
    
    FRCRN --> READER
    MOSS48 --> READER
    MOSSGAN --> READER
    MOSSS --> READER
    MOSSSR --> READER
    AV_TSE --> READER
    
    READER --> SEGMENT
    SEGMENT --> DECODE
    DECODE --> WRITE
```

### Memory-Efficient Processing

For long audio files, ClearVoice automatically segments processing:

```python
# Automatic segmentation for files > decode_window length
# decode_window typically 4-20 seconds depending on model
myClearVoice = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])

# This will automatically segment a 1-hour audio file
output = myClearVoice(input_path='long_audio_1hour.wav', online_write=False)
```

**Sources:** [clearvoice/demo.py:17-36](), [clearvoice/clearvoice/utils/decode_batch.py:77-124](), [clearvoice/networks.py:31-82]()

## Format Support and Limitations

### Supported Formats

| Format Type | Extensions | Notes |
|-------------|------------|-------|
| Audio | `.wav`, `.flac`, `.mp3`, `.ogg`, `.aac`, `.aiff` | Requires FFmpeg for non-WAV |
| Video | `.avi`, `.mp4`, `.mov`, `.webm` | For target speaker extraction only |

### Sampling Rate Requirements

Each model has specific sampling rate requirements that are automatically handled:

| Model | Required Sample Rate | Auto-Resampling |
|-------|---------------------|-----------------|
| `FRCRN_SE_16K` | 16kHz | Yes |
| `MossFormer2_SE_48K` | 48kHz | Yes |
| `MossFormerGAN_SE_16K` | 16kHz | Yes |
| `MossFormer2_SS_16K` | 16kHz | Yes |
| `MossFormer2_SR_48K` | 48kHz | Yes |

**Sources:** [clearvoice/README.md:88-89](), [clearvoice/demo_Numpy2Numpy.py:16-18]()

---

# Page: Training Platform

# Training Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [clearvoice/samples/test.wav](clearvoice/samples/test.wav)
- [train/speech_enhancement/solver.py](train/speech_enhancement/solver.py)
- [train/speech_separation/solver.py](train/speech_separation/solver.py)

</details>



## Purpose and Scope

The Training Platform provides comprehensive infrastructure for developing and fine-tuning speech processing models within ClearerVoice-Studio. This platform supports training for multiple speech processing tasks including speech enhancement, speech separation, speech super-resolution, and target speaker extraction. It offers both full model training and fine-tuning capabilities with support for distributed training, checkpoint management, and comprehensive monitoring.

For information about using pre-trained models for inference, see [ClearVoice Inference Platform](#3). For evaluating model performance, see [SpeechScore Evaluation Platform](#5). For detailed documentation of specific training tasks, see [Speech Enhancement Training](#4.1), [Speech Separation Training](#4.2), [Speech Super-Resolution Training](#4.3), and [Target Speaker Extraction Training](#4.4).

## Training Architecture Overview

The Training Platform is built around a modular architecture that separates core training infrastructure from task-specific implementations. The system supports multiple speech processing tasks through unified interfaces while allowing task-specific customization.

```mermaid
graph TB
    subgraph "Training Tasks"
        SE["Speech Enhancement<br/>FRCRN_SE_16K<br/>MossFormer2_SE_48K<br/>MossFormerGAN_SE_16K"]
        SS["Speech Separation<br/>MossFormer2_SS_8K<br/>MossFormer2_SS_16K"]
        SR["Speech Super-Resolution<br/>MossFormer2_SR_48K"]
        TSE["Target Speaker Extraction<br/>Audio-Visual & Neuro-steered"]
    end
    
    subgraph "Core Infrastructure"
        SOLVER["Solver Classes<br/>train/*/solver.py"]
        CONFIG["YAML Configurations<br/>Hyperparameters & Settings"]
        DATA["Data Loaders<br/>Dataset Management"]
        LOSS["Loss Functions<br/>losses/loss.py"]
    end
    
    subgraph "Training Components"
        OPT["Optimizers<br/>Adam, AdamW"]
        SCHED["Schedulers<br/>Learning Rate Control"]
        CKPT["Checkpoint Management<br/>Model State Persistence"]
        TB["TensorBoard<br/>Training Visualization"]
        DIST["Distributed Training<br/>Multi-GPU Support"]
    end
    
    subgraph "Model Storage"
        HF["HuggingFace Models<br/>Pretrained Weights"]
        MS["ModelScope Models<br/>Pretrained Weights"]
        LOCAL["Local Checkpoints<br/>Training States"]
    end
    
    SE --> SOLVER
    SS --> SOLVER
    SR --> SOLVER
    TSE --> SOLVER
    
    SOLVER --> CONFIG
    SOLVER --> DATA
    SOLVER --> LOSS
    
    SOLVER --> OPT
    SOLVER --> SCHED
    SOLVER --> CKPT
    SOLVER --> TB
    SOLVER --> DIST
    
    CKPT --> HF
    CKPT --> MS
    CKPT --> LOCAL
```

Sources: [README.md:42-53](), [train/speech_enhancement/solver.py:12-45](), [train/speech_separation/solver.py:9-32]()

## Core Training Infrastructure

The training infrastructure is centered around the `Solver` class pattern, which provides unified training management across different tasks. Each task implements its own solver with task-specific training loops while sharing common infrastructure components.

```mermaid
graph TD
    subgraph "Solver Base Infrastructure"
        INIT["_init()<br/>Training State Initialization"]
        LOAD["_load_model()<br/>Checkpoint Loading"]
        SAVE["save_checkpoint()<br/>Model Persistence"]
        TRAIN["train()<br/>Main Training Loop"]
    end
    
    subgraph "Speech Enhancement Solver"
        SE_SOLVER["train/speech_enhancement/solver.py<br/>Solver"]
        SE_FRCRN["_run_one_epoch_frcrn_se_16k()<br/>FRCRN Training Loop"]
        SE_MOSS["_run_one_epoch_mossformer2_se_48k()<br/>MossFormer2 Training Loop"]
        SE_GAN["_run_one_epoch_mossformergan_se_16k()<br/>GAN Training Loop"]
    end
    
    subgraph "Speech Separation Solver"
        SS_SOLVER["train/speech_separation/solver.py<br/>Solver"]
        SS_EPOCH["_run_one_epoch_mossformer2_ss()<br/>Separation Training Loop"]
    end
    
    subgraph "Training Components"
        DDP["DistributedDataParallel<br/>Multi-GPU Training"]
        WRITER["SummaryWriter<br/>TensorBoard Logging"]
        OPTIM["Optimizer<br/>Parameter Updates"]
        LOSS_FN["Loss Functions<br/>Task-specific Losses"]
    end
    
    INIT --> LOAD
    LOAD --> TRAIN
    TRAIN --> SAVE
    
    SE_SOLVER --> INIT
    SE_SOLVER --> SE_FRCRN
    SE_SOLVER --> SE_MOSS
    SE_SOLVER --> SE_GAN
    
    SS_SOLVER --> INIT
    SS_SOLVER --> SS_EPOCH
    
    SE_SOLVER --> DDP
    SE_SOLVER --> WRITER
    SE_SOLVER --> OPTIM
    SE_SOLVER --> LOSS_FN
    
    SS_SOLVER --> DDP
    SS_SOLVER --> WRITER
    SS_SOLVER --> OPTIM
    SS_SOLVER --> LOSS_FN
```

Sources: [train/speech_enhancement/solver.py:12-73](), [train/speech_separation/solver.py:9-62]()

## Supported Tasks and Models

The Training Platform supports four main categories of speech processing tasks, each with specific model architectures and training requirements:

| Task | Models | Sample Rates | Key Features |
|------|--------|--------------|--------------|
| Speech Enhancement | FRCRN_SE_16K, MossFormer2_SE_48K, MossFormerGAN_SE_16K | 16kHz, 48kHz | Complex mask estimation, GAN-based training |
| Speech Separation | MossFormer2_SS_8K, MossFormer2_SS_16K | 8kHz, 16kHz | Multi-speaker separation |
| Speech Super-Resolution | MossFormer2_SR_48K | 48kHz | Bandwidth extension |
| Target Speaker Extraction | Audio-Visual, Neuro-steered variants | 8kHz, 16kHz | Multi-modal conditioning |

### Task-Specific Training Methods

Each task implements specialized training methods that handle task-specific requirements:

- **Speech Enhancement**: Supports three different architectures with distinct loss functions including complex mask estimation (`loss_frcrn_se_16k`), full-band processing (`loss_mossformer2_se_48k`), and adversarial training (`loss_mossformergan_se_16k`)
- **Speech Separation**: Implements permutation-invariant training with loss thresholding for stable convergence
- **Speech Super-Resolution**: Focuses on bandwidth extension from low-resolution to high-resolution audio
- **Target Speaker Extraction**: Supports multiple conditioning modalities including face recordings, body gestures, and EEG signals

Sources: [README.md:45-52](), [train/speech_enhancement/solver.py:37-44](), [train/speech_separation/solver.py:29-32]()

## Training Workflow

The training workflow follows a consistent pattern across all tasks, managed by the `Solver.train()` method:

```mermaid
graph TD
    START["Training Start"]
    EPOCH["For Each Epoch"]
    
    subgraph "Training Phase"
        TR_MODE["model.train()"]
        TR_LOOP["_run_one_epoch(train_data)"]
        TR_LOSS["Calculate Training Loss"]
    end
    
    subgraph "Validation Phase"
        VAL_MODE["model.eval()"]
        VAL_LOOP["_run_one_epoch(validation_data)"]
        VAL_LOSS["Calculate Validation Loss"]
    end
    
    subgraph "Test Phase (Optional)"
        TEST_MODE["model.eval()"]
        TEST_LOOP["_run_one_epoch(test_data)"]
        TEST_LOSS["Calculate Test Loss"]
    end
    
    subgraph "Model Management"
        BEST_CHECK["Check Best Model"]
        SAVE_CKPT["save_checkpoint()"]
        HALVING["Learning Rate Halving"]
        EARLY_STOP["Early Stopping Check"]
    end
    
    subgraph "Logging"
        TB_LOG["TensorBoard Logging"]
        PRINT_STATS["Print Statistics"]
    end
    
    START --> EPOCH
    EPOCH --> TR_MODE
    TR_MODE --> TR_LOOP
    TR_LOOP --> TR_LOSS
    
    TR_LOSS --> VAL_MODE
    VAL_MODE --> VAL_LOOP
    VAL_LOOP --> VAL_LOSS
    
    VAL_LOSS --> TEST_MODE
    TEST_MODE --> TEST_LOOP
    TEST_LOOP --> TEST_LOSS
    
    TEST_LOSS --> BEST_CHECK
    BEST_CHECK --> SAVE_CKPT
    SAVE_CKPT --> HALVING
    HALVING --> EARLY_STOP
    
    BEST_CHECK --> TB_LOG
    TB_LOG --> PRINT_STATS
    
    EARLY_STOP -->|Continue| EPOCH
    EARLY_STOP -->|Stop| END["Training Complete"]
```

### Key Training Features

The training infrastructure provides several advanced features:

**Gradient Accumulation**: Controlled by `args.accu_grad` and `args.effec_batch_size` to simulate larger batch sizes on limited hardware.

**Distributed Training**: Automatic setup using `DistributedDataParallel` when `args.distributed` is enabled, with proper tensor reduction across processes.

**Adaptive Learning Rate**: Implements learning rate halving when validation loss plateaus for 5 epochs, with early stopping after 10 epochs without improvement.

**Checkpoint Management**: Maintains both latest checkpoints and best model checkpoints, with support for resuming training from any saved state.

Sources: [train/speech_enhancement/solver.py:185-252](), [train/speech_separation/solver.py:164-231]()

## Configuration and Data Management

The training system uses YAML configuration files to manage hyperparameters and training settings. Key configuration categories include:

- **Model Architecture**: Network selection and architecture-specific parameters
- **Training Parameters**: Learning rates, batch sizes, gradient accumulation settings
- **Data Configuration**: Dataset paths, preprocessing parameters, augmentation settings
- **Distributed Training**: Multi-GPU setup and synchronization parameters
- **Checkpoint Management**: Save frequencies and checkpoint directory settings

The data loading infrastructure supports various dataset formats and implements efficient batching strategies optimized for different speech processing tasks. Each task has specialized data loaders that handle task-specific requirements such as multi-speaker mixtures for separation or multi-modal inputs for target speaker extraction.

Sources: [README.md:19-21](), [train/speech_enhancement/solver.py:13-28](), [train/speech_separation/solver.py:10-26]()

---

# Page: Speech Enhancement Training

# Speech Enhancement Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/samples/test.wav](clearvoice/samples/test.wav)
- [train/speech_enhancement/README.md](train/speech_enhancement/README.md)
- [train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml](train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml)
- [train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml](train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml)
- [train/speech_enhancement/config/inference/MossFormerGAN_SE_16K.yaml](train/speech_enhancement/config/inference/MossFormerGAN_SE_16K.yaml)
- [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml](train/speech_enhancement/config/train/FRCRN_SE_16K.yaml)
- [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml](train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml)
- [train/speech_enhancement/config/train/MossFormerGAN_SE_16K.yaml](train/speech_enhancement/config/train/MossFormerGAN_SE_16K.yaml)
- [train/speech_enhancement/data/cv_demand_testset_16k.scp](train/speech_enhancement/data/cv_demand_testset_16k.scp)
- [train/speech_enhancement/data/tr_demand_28_spks_16k.scp](train/speech_enhancement/data/tr_demand_28_spks_16k.scp)
- [train/speech_enhancement/dataloader/misc.py](train/speech_enhancement/dataloader/misc.py)
- [train/speech_enhancement/solver.py](train/speech_enhancement/solver.py)
- [train/speech_separation/solver.py](train/speech_separation/solver.py)

</details>



This document provides a comprehensive guide for training speech enhancement models in the ClearerVoice-Studio framework. It covers model architectures, training procedures, data preparation, and optimization strategies for improving speech quality in various acoustic environments.

For information about speech separation training, see [Speech Separation Training](#3.2). For target speaker extraction training, see [Target Speaker Extraction Training](#3.3).

## 1. Supported Speech Enhancement Models

ClearerVoice-Studio currently supports training and fine-tuning of three speech enhancement models:

| Model | Sampling Rate | Description |
|-------|---------------|-------------|
| FRCRN_SE_16K | 16kHz | Complex network for single-channel speech enhancement, implemented with a Convolutional Recurrent Encoder-Decoder (CRED) framework |
| MossFormerGAN_SE_16K | 16kHz | MossFormer2 backbone with GAN-based training approach, combining attention mechanisms with adversarial optimization |
| MossFormer2_SE_48K | 48kHz | Full-band speech enhancement using MossFormer2 blocks and Phase-Sensitive Mask (PSM) prediction |

### 1.1 Model Architectures

#### FRCRN Architecture

FRCRN (Frequency Recurrent Convolutional Neural Network) uses a novel complex-valued network architecture that processes both amplitude and phase information. It leverages a Convolutional Recurrent Encoder-Decoder (CRED) framework to build effective receptive fields and improve temporal modeling.

```mermaid
graph TD
    subgraph "FRCRN Model Architecture"
        input["Noisy Audio Input"] --> stft["STFT"]
        stft --> complex["Complex-valued Spectrogram"]
        complex --> encoder["Complex Encoder"]
        encoder --> frnn["Frequency Recurrent Layers"]
        frnn --> cfsmn["Complex FSMN Modules"]
        cfsmn --> decoder["Complex Decoder"]
        decoder --> mask["Complex Mask"]
        mask --> apply["Apply Mask"]
        apply --> istft["iSTFT"]
        istft --> output["Enhanced Audio Output"]
    end
```

Sources: [train/speech_enhancement/README.md:13-19]()

#### MossFormer2_SE_48K Architecture

MossFormer2_SE_48K is designed for full-band (48kHz) speech enhancement. It uses noisy fbank features as input to predict a Phase-Sensitive Mask, which is then applied to the noisy STFT spectrogram.

```mermaid
graph LR
    subgraph "MossFormer2_SE_48K Architecture"
        input["Noisy Audio"] --> fbank["FBANK Features"]
        input --> stft["STFT"]
        fbank --> backbone["MossFormer2 Backbone<br/>(24 Blocks)"]
        backbone --> psm["PSM Prediction"]
        stft --> spec["Noisy Spectrogram"]
        psm --> apply["Apply Mask"]
        spec --> apply
        apply --> istft["iSTFT"]
        istft --> output["Enhanced Audio"]
    end

    subgraph "MossFormer2 Block"
        mf["MossFormer Module"] --> recurrent["Recurrent Model"]
    end
```

Sources: [train/speech_enhancement/README.md:28-34]()

#### MossFormerGAN_SE_16K Architecture

MossFormerGAN combines the MossFormer2 backbone with a GAN (Generative Adversarial Network) training scheme. It uses a discriminator network to improve the perceptual quality of enhanced speech.

```mermaid
graph TD
    subgraph "MossFormerGAN_SE_16K Architecture"
        input["Noisy Audio Input"] --> stft["STFT"]
        stft --> spec["Noisy Spectrogram"]
        spec --> generator["Generator<br/>(MossFormer2 Backbone)"]
        generator --> enhanced["Enhanced Spectrogram"]
        enhanced --> istft["iSTFT"]
        istft --> output["Enhanced Audio"]
        
        enhanced --> discriminator["Discriminator"]
        clean["Clean Reference Audio"] --> discriminator
        discriminator --> feedback["Adversarial Feedback"]
        feedback --> generator
    end
```

Sources: [train/speech_enhancement/README.md:21-26]()

## 2. Training Process

### 2.1 Training Pipeline

The training process is managed by the `Solver` class, which handles model initialization, data loading, training loops, and checkpoint management. The training pipeline is configured through YAML files and executed via `train.sh`.

```mermaid
flowchart TB
    subgraph "Solver Class Training Pipeline"
        init["Solver.__init__()"] --> initMethod["Solver._init()"]
        initMethod --> trainMethod["Solver.train()"]
        trainMethod --> epochLoop["For each epoch"]
        epochLoop --> runEpoch["Solver._run_one_epoch()"]
        runEpoch --> validation["Validation Pass"]
        validation --> checkpoint["Solver.save_checkpoint()"]
        checkpoint --> |"Continue Training"| epochLoop
        checkpoint --> |"Early Stopping<br/>(val_no_impv >= 10)"| endTrain["End Training"]
    end

    subgraph "Model-Specific Epoch Methods"
        runEpoch --> frcrn["_run_one_epoch_frcrn_se_16k"]
        runEpoch --> mfgan["_run_one_epoch_mossformergan_se_16k"] 
        runEpoch --> mf2["_run_one_epoch_mossformer2_se_48k"]
    end

    subgraph "Training Configuration"
        yamlConfig["YAML Config Files"] --> trainSh["train.sh"]
        trainSh --> solverInit["Solver Initialization"]
        solverInit --> init
    end
```

The `Solver` class automatically selects the appropriate training method based on the `args.network` parameter:
- `FRCRN_SE_16K` → `_run_one_epoch_frcrn_se_16k()`
- `MossFormerGAN_SE_16K` → `_run_one_epoch_mossformergan_se_16k()`
- `MossFormer2_SE_48K` → `_run_one_epoch_mossformer2_se_48k()`

Sources: [train/speech_enhancement/solver.py:12-45](), [train/speech_enhancement/solver.py:185-252]()

### 2.2 Data Preparation

Training data is specified in `.scp` files that list pairs of noisy and clean audio file paths. The data loading pipeline varies by model type and is configured through YAML parameters.

```mermaid
flowchart LR
    subgraph "Data File Structure"
        trList["tr_list: 'data/tr_demand_28_spks_16k.scp'"] --> scpFormat["noisy_path clean_path"]
        cvList["cv_list: 'data/cv_demand_testset_16k.scp'"] --> scpFormat
    end

    subgraph "Data Processing Pipeline"
        scpFiles["SCP Files"] --> miscRead["read_and_config_file()"]
        miscRead --> audioDataset["AudioDataset Class"]
        audioDataset --> |"load_fbank=0"| waveProcessor["Wave Audio Processing"]
        audioDataset --> |"load_fbank=1<br/>(MossFormer2_SE_48K)"| fbankProcessor["FBANK Feature Extraction"]
        waveProcessor --> dataLoader["torch.utils.data.DataLoader"]
        fbankProcessor --> dataLoader
        dataLoader --> solverTrain["Solver.train()"]
    end
```

**SCP File Format**: Each line contains space-separated paths:
```
/path/to/noisy/audio.wav /path/to/clean/audio.wav
```

**Key Configuration Parameters**:
- `batch_size`: Number of audio pairs per batch
- `max_length`: Audio segment length in seconds (for training efficiency)
- `num_workers`: Number of parallel data loading processes
- `load_fbank`: Whether to extract FBANK features (required for MossFormer2_SE_48K)

Sources: [train/speech_enhancement/dataloader/misc.py:15-41](), [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:30-34]()

## 3. Model-Specific Training Procedures

Each model has its own training procedure implemented in the `Solver` class:

### 3.1 FRCRN_SE_16K Training

The `_run_one_epoch_frcrn_se_16k()` method implements FRCRN-specific training with complex mask and SI-SNR losses:

```mermaid
flowchart TD
    subgraph "_run_one_epoch_frcrn_se_16k Implementation"
        dataLoader["Data Loader<br/>(inputs, labels)"] --> deviceMove["inputs.to(device)<br/>labels.to(device)"]
        deviceMove --> modelForward["model(inputs)"]
        modelForward --> outList["Out_List"]
        outList --> lossFunc["loss_frcrn_se_16k()"]
        lossFunc --> lossComponents["loss, CMask_MSE_Loss, SiSNR_loss"]
        lossComponents --> nanCheck["torch.isnan(loss)"]
        nanCheck --> |"No NaN"| backward["loss.backward()"]
        nanCheck --> |"NaN detected"| skipBatch["Skip batch"]
        backward --> clipGrad["clip_grad_norm_()"]
        clipGrad --> optimStep["optimizer.step()"]
        optimStep --> zeroGrad["optimizer.zero_grad()"]
    end

    subgraph "Gradient Accumulation Support"
        accuGrad["args.accu_grad"] --> |"True"| scaledLoss["loss_scaled = loss / accu_ratio"]
        accuGrad --> |"False"| directBackward["Direct backward()"]
    end
```

**Key Training Features**:
- **Loss Function**: `loss_frcrn_se_16k()` combines Complex Mask MSE and SI-SNR losses
- **Gradient Clipping**: `clip_grad_norm` prevents gradient explosion
- **Gradient Accumulation**: Supports effective batch sizes larger than memory allows
- **NaN Handling**: Automatically skips batches with NaN losses

Sources: [train/speech_enhancement/solver.py:332-394]()

### 3.2 MossFormer2_SE_48K Training

The `_run_one_epoch_mossformer2_se_48k()` method implements training with FBANK feature input and mask-based loss:

```mermaid
flowchart TD
    subgraph "_run_one_epoch_mossformer2_se_48k Implementation"
        dataLoader["Data Loader<br/>(inputs, labels, fbanks)"] --> deviceMove["inputs.to(device)<br/>labels.to(device)<br/>fbanks.to(device)"]
        deviceMove --> modelForward["model(fbanks)"]
        modelForward --> outList["Out_List"]
        outList --> lossFunc["loss_mossformer2_se_48k()"]
        lossFunc --> maskLoss["Mask-based Loss"]
        maskLoss --> nanCheck["torch.isnan(loss)"]
        nanCheck --> |"No NaN"| backward["loss.backward()"]
        nanCheck --> |"NaN detected"| skipBatch["Skip batch"]
        backward --> clipGrad["clip_grad_norm_()"]
        clipGrad --> optimStep["optimizer.step()"]
    end

    subgraph "FBANK Feature Processing"
        loadFbank["load_fbank: 1<br/>(config parameter)"] --> fbankExtraction["FBANK Feature Extraction"]
        fbankExtraction --> fbankInput["fbanks input to model"]
    end
```

**Key Training Features**:
- **Input**: Uses FBANK features instead of raw audio waveforms
- **Loss Function**: `loss_mossformer2_se_48k()` implements mask-based training objective
- **Configuration**: Requires `load_fbank: 1` in YAML config
- **48kHz Support**: Designed for full-band speech enhancement

Sources: [train/speech_enhancement/solver.py:396-449](), [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:30]()

### 3.3 MossFormerGAN_SE_16K Training

The `_run_one_epoch_mossformergan_se_16k()` method implements adversarial training with separate generator and discriminator optimizers:

```mermaid
flowchart TD
    subgraph "_run_one_epoch_mossformergan_se_16k Implementation"
        dataLoader["Data Loader<br/>(inputs, labels)"] --> normalize["Normalize: c = sqrt(len/power)"]
        normalize --> stftTransform["stft(inputs) → inputs_spec"]
        stftTransform --> powerCompress["power_compress().permute()"]
        powerCompress --> modelForward["model(inputs_spec)"]
        modelForward --> outList["Out_List"]
        outList --> ganLoss["loss_mossformergan_se_16k()"]
        ganLoss --> lossComponents["loss_gen, loss_disc"]
        
        lossComponents --> genBackward["loss_gen.backward()"]
        lossComponents --> discBackward["loss_disc.backward()"]
        genBackward --> genClip["clip_grad_norm_(model.parameters())"]
        discBackward --> discClip["clip_grad_norm_(discriminator.parameters())"]
        genClip --> genOptim["optimizer.step()"]
        discClip --> discOptim["optimizer_disc.step()"]
    end

    subgraph "Dual Optimizer Management"
        solverInit["Solver.__init__()"] --> genOpt["self.optimizer"]
        solverInit --> discOpt["self.optimizer_disc"]
        genOpt --> genOptim
        discOpt --> discOptim
    end
```

**Key Training Features**:
- **Adversarial Loss**: `loss_mossformergan_se_16k()` returns separate generator and discriminator losses
- **Dual Optimizers**: Maintains separate optimizers for generator (`optimizer`) and discriminator (`optimizer_disc`)
- **Audio Normalization**: Applies power-based normalization before STFT processing
- **Power Compression**: Uses `power_compress()` for spectrogram preprocessing

Sources: [train/speech_enhancement/solver.py:254-329](), [train/speech_enhancement/solver.py:13-34]()

## 4. Checkpoint Management and Model Loading

The `Solver` class implements comprehensive checkpoint management through several methods:

```mermaid
flowchart TD
    subgraph "Checkpoint File Management"
        saveCheckpoint["save_checkpoint()"] --> modelFile["model.ckpt-{epoch}-{step}.pt"]
        saveCheckpoint --> |"If discriminator exists"| discFile["discriminator.ckpt-{epoch}-{step}.pt"]
        saveCheckpoint --> pointerFile["last_checkpoint or<br/>last_best_checkpoint"]
        pointerFile --> modelFilename["Contains: model.ckpt-X-Y.pt"]
        pointerFile --> |"GAN models"| discFilename["Contains: discriminator.ckpt-X-Y.pt"]
    end

    subgraph "Training Initialization Modes"
        solverInit["Solver._init()"] --> checkMode{"args.train_from_last_checkpoint?"}
        checkMode --> |"True"| loadModel["_load_model()"]
        checkMode --> |"False"| checkPretrained{"args.init_checkpoint_path != 'None'?"}
        checkPretrained --> |"True"| loadPretrained["_load_pretrained_model()"]
        checkPretrained --> |"False"| newTraining["Start new training"]
        
        loadModel --> |"Success"| continueTraining["Continue from checkpoint"]
        loadModel --> |"Failure"| fallbackPretrained["Fallback to _load_pretrained_model()"]
    end

    subgraph "Learning Rate Management"
        halving["self.halving = True<br/>(when val_no_impv == 5)"] --> reloadBest["_load_model('last_best_checkpoint')"]
        reloadBest --> lrReduce["lr *= 0.5"]
    end
```

**Checkpoint File Structure**:
- **Model Checkpoints**: `model.ckpt-{epoch}-{step}.pt` containing model state, optimizer state, epoch, and step
- **Discriminator Checkpoints**: `discriminator.ckpt-{epoch}-{step}.pt` for GAN models
- **Pointer Files**: `last_checkpoint` and `last_best_checkpoint` containing filename references

**Key Methods**:
- `save_checkpoint()`: Saves model state and updates pointer files
- `_load_model()`: Loads from checkpoint for training continuation
- `_load_pretrained_model()`: Loads pretrained weights for fine-tuning
- `load_checkpoint()`: Low-level checkpoint loading utility

Sources: [train/speech_enhancement/solver.py:164-183](), [train/speech_enhancement/solver.py:47-162](), [train/speech_enhancement/solver.py:74-112]()

## 5. Step-by-Step Training Guide

### 5.1 Environment Setup

Before starting training, set up the ClearerVoice-Studio environment:

```bash
git clone https://github.com/modelscope/ClearerVoice-Studio.git
cd ClearerVoice-Studio
conda create -n ClearerVoice-Studio python=3.8
conda activate ClearerVoice-Studio
pip install -r requirements.txt
```

Sources: [train/speech_enhancement/README.md:41-58]()

### 5.2 Data Preparation

Prepare your training data in the form of .scp files. Each line should contain the paths to noisy and clean audio pairs:

```
/path/to/noisy1.wav /path/to/clean1.wav
/path/to/noisy2.wav /path/to/clean2.wav
...
```

If you don't have your own dataset, you can use the VoiceBank-DEMAND dataset as recommended in the documentation.

Sources: [train/speech_enhancement/README.md:60-66]()

### 5.3 Start Training

Training is initiated through the `train.sh` script, which sets key parameters and launches the training process:

```bash
# Key train.sh parameters
network=MossFormer2_SE_48K            # Model selection: FRCRN_SE_16K, MossFormerGAN_SE_16K, MossFormer2_SE_48K
train_from_last_checkpoint=1          # Resume from last checkpoint if available
init_checkpoint_path=./               # Path for fine-tuning (set to 'None' for fresh training)

# Launch training
bash train.sh
```

**Configuration File Structure**:
```mermaid
flowchart LR
    subgraph "Training Configuration Files"
        trainSh["train.sh"] --> yamlConfig["config/train/{network}.yaml"]
        yamlConfig --> coreParams["Core Parameters"]
        coreParams --> trList["tr_list: training data SCP"]
        coreParams --> cvList["cv_list: validation data SCP"] 
        coreParams --> learningRate["init_learning_rate, finetune_learning_rate"]
        coreParams --> batchParams["batch_size, effec_batch_size, max_length"]
    end
```

**Example YAML Configuration** (MossFormer2_SE_48K):
- `tr_list: 'data/tr_demand_28_spks_16k.scp'`
- `cv_list: 'data/cv_demand_testset_16k.scp'`
- `init_learning_rate: 0.0005`
- `batch_size: 4`
- `max_epoch: 100`
- `load_fbank: 1` (MossFormer2_SE_48K specific)

Sources: [train/speech_enhancement/README.md:68-79](), [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:1-35]()

## 6. Inference with Trained Models

After training, you can use the trained model for inference on new noisy audio files:

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        input["Input Audio"] --> reader["DataReader"]
        reader --> model["Trained SE Model"]
        model --> decoder["Audio Decoder"]
        decoder --> output["Enhanced Audio"]
    end
```

The inference process is handled by the `inference.py` script, which supports:
1. Processing single audio files or directories
2. Batch processing through .scp files
3. Segmented processing for long audio files

Sources: [train/speech_enhancement/inference.py:17-41]()

To run inference, use a configuration file such as:

```bash
python inference.py --config config/inference/MossFormer2_SE_48K.yaml
```

Key configuration parameters include:
- `checkpoint_dir`: Directory containing the trained model
- `input_path`: Path to input audio (file, directory, or .scp file)
- `output_dir`: Directory to save enhanced audio
- `one_time_decode_length`: Maximum segment length for one-pass decoding

Sources: [train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml:1-22](), [train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml:1-20]()

## 7. Best Practices

1. **Data Preprocessing**:
   - For small datasets (<100 hours), crop utterances into smaller segments (4-5 seconds)
   - This increases effective data size and reduces loading time

2. **Model Selection**:
   - Use FRCRN_SE_16K for general 16kHz speech enhancement
   - Use MossFormerGAN_SE_16K for higher perceptual quality in 16kHz
   - Use MossFormer2_SE_48K for high-fidelity 48kHz speech

3. **Hyperparameter Tuning**:
   - Learning rate is a critical parameter, adjusted automatically during training
   - Batch size can be adjusted based on available GPU memory
   - For GAN-based models, balance generator and discriminator training

4. **Monitoring Training**:
   - Use TensorBoard for visualizing training progress
   - Early stopping is implemented based on validation performance
   - Learning rate halving occurs when validation doesn't improve

5. **Fine-tuning**:
   - For domain adaptation, fine-tune from a pre-trained model
   - Use a lower learning rate when fine-tuning
   - Initialize from the last best checkpoint for continued improvement

Sources: [train/speech_enhancement/README.md:66-68](), [train/speech_enhancement/solver.py:213-237]()

---

# Page: Speech Separation Training

# Speech Separation Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechscore/scores/lsd.py](speechscore/scores/lsd.py)
- [train/speech_separation/README.md](train/speech_separation/README.md)
- [train/speech_separation/config/train/MossFormer2_SS_8K.yaml](train/speech_separation/config/train/MossFormer2_SS_8K.yaml)
- [train/speech_separation/inference.py](train/speech_separation/inference.py)
- [train/speech_separation/train.py](train/speech_separation/train.py)

</details>



This document covers training speech separation models in ClearerVoice-Studio, which isolate individual speakers from mixed speech. The training system supports MossFormer2-based models that achieve state-of-the-art performance on benchmarks like WSJ0-2Mix and LibriMix.

The framework provides models for both 8kHz and 16kHz sampling rates, with flexible training configurations for different datasets and use cases.

## 1. Speech Separation Overview

Speech separation models take a mixed audio signal containing multiple speakers and output the isolated speech signals for each speaker. The ClearerVoice-Studio framework supports training state-of-the-art MossFormer2-based models for speech separation at both 8kHz and 16kHz sampling rates.

The training process uses the Scale-Invariant Signal-to-Noise Ratio (SI-SNR) loss with Permutation Invariant Training (PIT) to address the output permutation ambiguity inherent in speech separation tasks.

### Training Pipeline Diagram

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Training Data (.scp files)"]
        B["Validation Data (.scp files)"]
        C["Test Data (.scp files)"]
    end

    subgraph "Model Configuration"
        D["MossFormer2_SS_16K/8K Parameters"]
        E["Training Hyperparameters"]
    end

    subgraph "Training Process"
        F["DataLoader"]
        G["MossFormer2_SS Network"]
        H["SI-SNR Loss with PIT"]
        I["Optimizer (Adam)"]
        J["Checkpoint Management"]
    end

    A --> F
    B --> F
    D --> G
    E --> I
    F --> G
    G --> H
    H --> I
    I --> G
    I --> J
    J --> |"Checkpoint"| G
```

Sources: [train/speech_separation/train.py](), [train/speech_separation/dataloader/dataloader.py](), [train/speech_separation/losses/loss.py]()

## 2. Supported Models and Architecture

The ClearerVoice-Studio framework currently supports MossFormer2-based models for speech separation:

1. **MossFormer2_SS_16K**: Speech separation model for 16kHz audio
2. **MossFormer2_SS_8K**: Speech separation model for 8kHz audio

### Model Architecture

```mermaid
flowchart TD
    Input["Input Mixed Audio"] --> Encoder["Encoder (Conv1D)"]
    Encoder --> MaskNet["MossFormer MaskNet"]
    MaskNet --> Masks["Speaker Masks"]
    
    subgraph "MossFormer MaskNet"
        N1["Norm Layer"] --> C1["Conv1D Encoder"]
        C1 --> PE["Positional Encoding"]
        PE --> MB["MossFormer Blocks"]
        MB --> PRL["PReLU"]
        PRL --> CO["Conv1D Output"]
        CO --> OL["Gated Output Layer"]
        OL --> CD["Conv1D Decoder"]
        CD --> ACT["ReLU Activation"]
    end
    
    Encoder --> |"Features"| MM{{"Multiplication"}}
    Masks --> MM
    MM --> |"Masked Features"| Decoder["Decoder (ConvTranspose1D)"]
    Decoder --> Output["Separated Speaker Outputs"]
```

The MossFormer2 architecture comprises:

1. **Encoder**: Converts waveform to feature representation using convolutional layers
2. **MaskNet**: Core processing component consisting of:
   - Normalization layers
   - MossFormer blocks with self-attention and feed-forward networks
   - Positional encoding for sequence modeling
   - Gated output mechanisms
3. **Decoder**: Converts masked features back to waveform 

The model uses multiple MossFormer blocks to capture complex patterns in the speech mixtures.

Sources: [train/speech_separation/models/mossformer2/mossformer2.py:512-756](), [train/speech_separation/networks.py]()

## 3. Training Configuration

Training is configured through YAML files, which specify model parameters, data paths, and training hyperparameters.

### Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sampling_rate` | Audio sampling rate | 8000 or 16000 |
| `network` | Network type | "MossFormer2_SS_8K" or "MossFormer2_SS_16K" |
| `num_spks` | Number of speakers to separate | 2 |
| `encoder_kernel_size` | Kernel size for encoder | 16 |
| `encoder_embedding_dim` | Encoder output dimension | 512 |
| `mossformer_sequence_dim` | MossFormer block dimension | 512 |
| `num_mossformer_layer` | Number of MossFormer layers | 24 |
| `load_type` | Data loading format | "one_input_multi_outputs" |
| `tr_list` | Path to training data list | "data/tr_wsj0_2mix_16k.scp" |
| `cv_list` | Path to validation data list | "data/cv_wsj0_2mix_16k.scp" |
| `tt_list` | Path to test data list | Optional |
| `init_learning_rate` | Initial learning rate | 0.00015 |
| `batch_size` | Batch size per GPU | 1 |
| `accu_grad` | Whether to accumulate gradients | 1 |
| `effec_batch_size` | Effective batch size | 4 |
| `max_length` | Maximum segment length in seconds | 2 |
| `max_epoch` | Maximum training epochs | 120 |

Example configuration for MossFormer2_SS_8K:

```yaml
sampling_rate: 8000
network: "MossFormer2_SS_8K"
num_spks: 2 
encoder_kernel_size: 16
encoder_embedding_dim: 512
mossformer_sequence_dim: 512
num_mossformer_layer: 24
load_type: 'one_input_multi_outputs'
tr_list: 'data/tr_wsj0_2mix_16k.scp'
cv_list: 'data/cv_wsj0_2mix_16k.scp'
init_learning_rate: 0.00015
batch_size: 1
accu_grad: 1
effec_batch_size: 4
max_length: 2
max_epoch: 120
```

Sources: [train/speech_separation/config/train/MossFormer2_SS_8K.yaml](), [train/speech_separation/train.py:62-113]()

## 4. Data Preparation

Training data is specified through Script (SCP) files that list the paths to mixture audio files and their corresponding clean source files.

### Data Format

The training script supports two data loading formats:

1. **one_input_one_output**: For training scenarios with one mixture input and one target output
2. **one_input_multi_outputs**: For speech separation where one mixture input corresponds to multiple speaker outputs

The SCP file format for `one_input_multi_outputs` is:

```
mixture_path speaker1_path,speaker2_path
```

Example:
```
/path/to/mixture1.wav /path/to/speaker1_1.wav,/path/to/speaker1_2.wav
/path/to/mixture2.wav /path/to/speaker2_1.wav,/path/to/speaker2_2.wav
```

### Data Loading Process

The data loading process includes:

1. Reading the SCP files
2. Random segment extraction to create fixed-length training examples
3. Zero padding for segments shorter than the target length
4. Batching and loading to GPU

Sources: [train/speech_separation/dataloader/dataloader.py:153-194](), [train/speech_separation/dataloader/dataloader.py:269-294]()

## 5. Training Process

### Initialization

The training process starts by:

1. Setting random seeds for reproducibility
2. Initializing distributed training (if using multiple GPUs)
3. Creating the speech separation model
4. Setting up the optimizer (Adam)
5. Creating data loaders for training, validation, and optional test data
6. Initializing the Solver for managing the training process

```python
# Model initialization
model = network_wrapper(args).ss_network
model = model.to(device)

# Optimizer setup
optimizer = torch.optim.Adam(model.parameters(), lr=args.init_learning_rate)

# Data loader setup
train_sampler, train_generator = get_dataloader(args, 'train')
_, val_generator = get_dataloader(args, 'val')

# Solver initialization
solver = Solver(args=args,
              model=model,
              optimizer=optimizer,
              train_data=train_generator,
              validation_data=val_generator,
              test_data=test_generator)
```

### Loss Function

The training uses Scale-Invariant Signal-to-Noise Ratio (SI-SNR) with Permutation Invariant Training (PIT) as the loss function. PIT addresses the output permutation ambiguity in speech separation by finding the optimal permutation that minimizes the loss.

The SI-SNR loss is defined as:
```
SI-SNR = 10 * log10(||s_target||^2 / ||e_noise||^2)
```
where `s_target` is the projection of the estimated source onto the true source, and `e_noise` is the error orthogonal to the true source.

Sources: [train/speech_separation/losses/loss.py:19-22](), [train/speech_separation/losses/loss.py:684-709]()

### Training Execution

Training is executed using the `train.sh` script, which:

1. Sets visible GPUs and number of GPUs for training
2. Specifies the network architecture 
3. Configures checkpoint directory and configuration file
4. Sets training parameters (frequency of printing info, checkpoint saving)
5. Launches distributed training process

To start training:

```bash
./train.sh
```

The script configures:
- GPU visibility (`gpu_id`)
- Number of GPUs (`n_gpu`)
- Network type (`network`)
- Checkpoint directory (`checkpoint_dir`)
- Configuration file (`config_pth`)
- Whether to resume from a checkpoint (`train_from_last_checkpoint`)
- Initialization checkpoint path (`init_checkpoint_path`)
- Print frequency (`print_freq`)
- Checkpoint saving frequency (`checkpoint_save_freq`)

Sources: [train/speech_separation/train.sh](), [train/speech_separation/train.py:11-58]()

## 6. Inference with Trained Models

After training, the model can be used for speech separation on new mixtures using the `inference.py` script.

### Inference Configuration

Inference is configured through YAML files like `MossFormer2_SS_8K.yaml` in the `config/inference` directory:

```yaml
mode: 'inference'
use_cuda: 1
sampling_rate: 8000
network: "MossFormer2_SS_8K"
checkpoint_dir: "checkpoints/MossFormer2_SS_8K"
input_path: "data/tt_wsj0_2mix_16k.scp"
output_dir: "outputs/MossFormer2_SS_8K"
one_time_decode_length: 60
decode_window: 1
```

### Inference Process

The inference process:

1. Loads the trained model from a checkpoint
2. Reads input audio files
3. Processes each file to separate the speakers
4. Saves the separated outputs for each speaker

For long audio files (>60s), segmented decoding is applied using a sliding window approach to manage memory usage.

Sources: [train/speech_separation/inference.py](), [train/speech_separation/config/inference/MossFormer2_SS_8K.yaml]()

## 7. Model Evaluation

Trained models can be evaluated using the SpeechScore component (covered in [SpeechScore Evaluation Platform](#4)) which provides metrics for assessing separation quality.

Common evaluation metrics include:
- SI-SNR (Scale-Invariant Signal-to-Noise Ratio)
- SDR (Signal-to-Distortion Ratio)
- PESQ (Perceptual Evaluation of Speech Quality)
- STOI (Short-Time Objective Intelligibility)

Example metrics like LSD (Log Spectral Distance) are implemented in the SpeechScore module.

Sources: [speechscore/scores/lsd.py]()

## 8. Multi-GPU Training

ClearerVoice-Studio supports distributed training across multiple GPUs for faster model training:

```mermaid
flowchart LR
    A["Master Process"] --> |"Initialize"| B["DistributedDataParallel"]
    B --> |"Spawn"| C1["GPU 1 Process"]
    B --> |"Spawn"| C2["GPU 2 Process"]
    B --> |"Spawn"| C3["GPU N Process"]
    
    subgraph "Data Distribution"
        D["Training Data"] --> |"Split"| E1["Batch 1"]
        D --> |"Split"| E2["Batch 2"]
        D --> |"Split"| E3["Batch N"]
    end
    
    E1 --> C1
    E2 --> C2
    E3 --> C3
    
    C1 --> |"Gradients"| F["Gradient Synchronization"]
    C2 --> |"Gradients"| F
    C3 --> |"Gradients"| F
    
    F --> |"Update"| G["Model Parameters"]
    G --> C1
    G --> C2
    G --> C3
```

The distributed training process:
1. Initializes the distributed environment
2. Splits data across GPUs using `DistributedSampler`
3. Each GPU processes its batch and computes gradients
4. Gradients are synchronized across GPUs
5. Model parameters are updated consistently across all GPUs

To use distributed training, set the `gpu_id` and `n_gpu` parameters in the `train.sh` script.

Sources: [train/speech_separation/train.py:21-23](), [train/speech_separation/dataloader/dataloader.py:224-266](), [train/speech_separation/train.sh:3-4]()

## 9. Common Issues and Troubleshooting

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce `batch_size` or `max_length` |
| Training instability | Lower the `init_learning_rate` |
| Poor separation quality | Increase `num_mossformer_layer` or `encoder_embedding_dim` |
| Long training time | Increase number of GPUs (`n_gpu`) |
| Data loading errors | Verify SCP file format and paths |
| Checkpoint loading failures | Ensure model architecture matches checkpoint |

---

# Page: Speech Super-Resolution Training

# Speech Super-Resolution Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/speech_super_resolution/README.md](train/speech_super_resolution/README.md)

</details>



## Purpose and Scope

This document covers the training infrastructure and procedures for speech super-resolution models within ClearerVoice-Studio. Speech super-resolution training focuses on developing models that can upscale audio from lower sampling rates (≥16kHz) to higher sampling rates (48kHz), enhancing both audio quality and speech intelligibility.

The primary model architecture covered is `MossFormer2_SR_48K`, which uses a unified transformer-convolutional generator design. For information about using pre-trained super-resolution models for inference, see [ClearVoice Models and Capabilities](#3.2). For details about the underlying model architecture, see [Core Speech Processing Models](#6.1).

## Training Architecture

### Speech Super-Resolution Training System

```mermaid
graph TD
    subgraph "Training Infrastructure"
        CONFIG["config/train/*.yaml<br/>Training Configuration"]
        SOLVER["MossFormer2_SR_48K_Solver<br/>Training Management"]
        MODEL["MossFormer2_SR_48K<br/>Network Architecture"]
    end
    
    subgraph "Data Pipeline"
        SCP_TRAIN["data/train.scp<br/>Training File List"]
        SCP_CV["data/cv.scp<br/>Validation File List"]
        LOADER["DataLoader<br/>Batch Processing"]
        AUDIO["48kHz Clean Speech<br/>Ground Truth Data"]
    end
    
    subgraph "Training Process"
        DOWNSAMPLE["Downsampling<br/>Create Low-Res Input"]
        FORWARD["Forward Pass<br/>Transformer-Conv Generator"]
        LOSS["Loss Computation<br/>Reconstruction Loss"]
        BACKWARD["Backward Pass<br/>Gradient Update"]
    end
    
    subgraph "Output Management"
        CHECKPOINT["checkpoints/<br/>Model Saves"]
        TENSORBOARD["TensorBoard Logs<br/>Training Metrics"]
        PRETRAINED["HuggingFace Models<br/>Pre-trained Weights"]
    end
    
    CONFIG --> SOLVER
    SCP_TRAIN --> LOADER
    SCP_CV --> LOADER
    AUDIO --> LOADER
    
    SOLVER --> MODEL
    LOADER --> DOWNSAMPLE
    DOWNSAMPLE --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> SOLVER
    
    SOLVER --> CHECKPOINT
    SOLVER --> TENSORBOARD
    PRETRAINED --> SOLVER
    
    style SOLVER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MODEL fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [train/speech_super_resolution/README.md:1-70]()

### MossFormer2_SR_48K Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Low-Resolution Audio<br/>≥16kHz Sampling Rate"]
        PREP["Input Preprocessing<br/>Feature Extraction"]
    end
    
    subgraph "Unified Generator"
        TRANSFORMER["Transformer Network<br/>Latent Representation Prediction"]
        CONV["Convolutional Network<br/>Waveform Generation"]
        LATENT["Optimized Latent Space<br/>Beyond Mel-Spectrogram"]
    end
    
    subgraph "Output Processing"
        WAVEFORM["High-Resolution Waveform<br/>48kHz Output"]
        POST["Post-processing<br/>Quality Enhancement"]
    end
    
    INPUT --> PREP
    PREP --> TRANSFORMER
    TRANSFORMER --> LATENT
    LATENT --> CONV
    CONV --> WAVEFORM
    WAVEFORM --> POST
    
    style TRANSFORMER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CONV fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [train/speech_super_resolution/README.md:7-12]()

## Training Workflow

### Complete Training Pipeline

```mermaid
graph TD
    subgraph "Setup Phase"
        CLONE["git clone<br/>Repository Setup"]
        ENV["conda create<br/>Environment Setup"]
        DEPS["pip install<br/>Dependencies"]
    end
    
    subgraph "Data Preparation"
        DATASET["Download VCTK Corpus<br/>48kHz Clean Speech"]
        CREATE_SCP["Create SCP Files<br/>train.scp, cv.scp"]
        PLACE_DATA["Place to data/<br/>Directory Structure"]
    end
    
    subgraph "Configuration"
        MODIFY_CONFIG["Modify config/train/*.yaml<br/>Update SCP Paths"]
        SET_NETWORK["Set network=MossFormer2_SR_48K<br/>in train.sh"]
        CHECKPOINT_FLAG["Set train_from_last_checkpoint<br/>0 or 1"]
    end
    
    subgraph "Training Execution"
        RUN_SCRIPT["bash train.sh<br/>Start Training"]
        MONITOR["Monitor Progress<br/>TensorBoard/Logs"]
        SAVE_MODEL["Save Checkpoints<br/>./checkpoints/"]
    end
    
    CLONE --> ENV
    ENV --> DEPS
    DEPS --> DATASET
    DATASET --> CREATE_SCP
    CREATE_SCP --> PLACE_DATA
    PLACE_DATA --> MODIFY_CONFIG
    MODIFY_CONFIG --> SET_NETWORK
    SET_NETWORK --> CHECKPOINT_FLAG
    CHECKPOINT_FLAG --> RUN_SCRIPT
    RUN_SCRIPT --> MONITOR
    MONITOR --> SAVE_MODEL
    
    style RUN_SCRIPT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [train/speech_super_resolution/README.md:15-70]()

## Data Preparation Requirements

### Dataset Structure

The training system requires high-quality 48kHz audio data for supervision. The recommended dataset is the VCTK corpus, which provides clean speech recordings at the target sampling rate.

| Component | Description | Location |
|-----------|-------------|----------|
| `train.scp` | Training file paths | `data/train.scp` |
| `cv.scp` | Validation file paths | `data/cv.scp` |
| Audio Files | 48kHz clean speech | Various paths |

### SCP File Format

```
path_to_train_file1.wav
path_to_train_file2.wav
...
```

```
path_to_cv_file1.wav
path_to_cv_file2.wav
...
```

The SCP (Script) files contain absolute paths to audio files, one per line. These files serve as indices for the data loader during training.

Sources: [train/speech_super_resolution/README.md:36-55]()

## Configuration Management

### Training Configuration

Training parameters are managed through YAML configuration files located in `config/train/*.yaml`. Key configuration areas include:

| Configuration Area | Purpose | Example Parameters |
|-------------------|---------|-------------------|
| Data Paths | SCP file locations | `train_scp_path`, `cv_scp_path` |
| Model Architecture | Network parameters | `num_layers`, `hidden_dim` |
| Training Settings | Learning rates, batch sizes | `lr`, `batch_size`, `epochs` |
| Hardware Settings | GPU configuration | `num_gpus`, `device` |

### Training Script Configuration

The `train.sh` script contains key training parameters:

```bash
network=MossFormer2_SR_48K            # Model architecture
train_from_last_checkpoint=1          # Resume from checkpoint (1) or fresh start (0)
```

Sources: [train/speech_super_resolution/README.md:55-67]()

## Training Execution

### Starting Training

```bash
bash train.sh
```

The training process supports two modes:
- **Fresh Training**: `train_from_last_checkpoint=0`
- **Resume Training**: `train_from_last_checkpoint=1`

### Pre-trained Model Integration

Pre-trained model checkpoints are available from HuggingFace and should be placed in the `./checkpoints/` directory structure:

```
./checkpoints/
└── MossFormer2_SR_48K/
    ├── model_weights.pth
    ├── config.yaml
    └── training_state.json
```

### Training Monitoring

Training progress can be monitored through:
- TensorBoard logs for training metrics
- Checkpoint saves for model persistence
- Console output for real-time training status

Sources: [train/speech_super_resolution/README.md:57-70]()

## Model Capabilities

The `MossFormer2_SR_48K` model provides:
- **Input Support**: Multiple sampling rates ≥16kHz
- **Output Quality**: 48kHz high-resolution audio
- **Architecture**: Unified transformer-convolutional design
- **Optimization**: Latent space optimization beyond mel-spectrogram constraints
- **Performance**: Enhanced speech intelligibility and listening experience

The transformer-convolutional architecture allows for optimal alignment between latent representation prediction and waveform generation, resulting in superior super-resolution quality.

Sources: [train/speech_super_resolution/README.md:7-12]()

---

# Page: Target Speaker Extraction Training

# Target Speaker Extraction Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/target_speaker_extraction/README.md](train/target_speaker_extraction/README.md)
- [train/target_speaker_extraction/data/KUL/mixture_data_list_2mix.csv](train/target_speaker_extraction/data/KUL/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction/data/LRS2/mixture_data_list_2mix.csv](train/target_speaker_extraction/data/LRS2/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction/data/LRS2/mixture_data_list_3mix.csv](train/target_speaker_extraction/data/LRS2/mixture_data_list_3mix.csv)
- [train/target_speaker_extraction/data/VoxCeleb2/mixture_data_list_2mix.csv](train/target_speaker_extraction/data/VoxCeleb2/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction/data/VoxCeleb2/mixture_data_list_3mix.csv](train/target_speaker_extraction/data/VoxCeleb2/mixture_data_list_3mix.csv)
- [train/target_speaker_extraction/data/YGD/mixture_data_list_2mix.csv](train/target_speaker_extraction/data/YGD/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction/data/YGD/mixture_data_list_3mix.csv](train/target_speaker_extraction/data/YGD/mixture_data_list_3mix.csv)
- [train/target_speaker_extraction/data/wsj0_2mix/test/aux.scp](train/target_speaker_extraction/data/wsj0_2mix/test/aux.scp)
- [train/target_speaker_extraction/data/wsj0_2mix/test/mix.scp](train/target_speaker_extraction/data/wsj0_2mix/test/mix.scp)
- [train/target_speaker_extraction/data/wsj0_2mix/test/mix_with_length.scp](train/target_speaker_extraction/data/wsj0_2mix/test/mix_with_length.scp)
- [train/target_speaker_extraction/solver.py](train/target_speaker_extraction/solver.py)
- [train/target_speaker_extraction_online/README.md](train/target_speaker_extraction_online/README.md)
- [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml](train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml)
- [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv](train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/dataloader.py](train/target_speaker_extraction_online/dataloader/dataloader.py)
- [train/target_speaker_extraction_online/dataloader/dataset_lip.py](train/target_speaker_extraction_online/dataloader/dataset_lip.py)
- [train/target_speaker_extraction_online/dataloader/utils.py](train/target_speaker_extraction_online/dataloader/utils.py)
- [train/target_speaker_extraction_online/evaluate_only.sh](train/target_speaker_extraction_online/evaluate_only.sh)
- [train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc](train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc)

</details>



## Overview

This guide covers the training process for target speaker extraction models in ClearerVoice-Studio. Target speaker extraction isolates a specific speaker's voice from a mixture of audio sources based on a given reference (conditioning signal). The system supports both **offline (non-causal)** and **online (causal)** target speaker extraction training.

ClearerVoice-Studio provides two training frameworks:
- **Offline Training**: Located in `train/target_speaker_extraction/` for non-causal models
- **Online Training**: Located in `train/target_speaker_extraction_online/` for causal models

For inference with pre-trained target speaker extraction models, see [ClearVoice Inference Platform](#3).

Sources: [train/target_speaker_extraction/README.md:14-16](), [train/target_speaker_extraction_online/README.md:11-13]()

## Types of Target Speaker Extraction

ClearerVoice-Studio supports training for four distinct types of target speaker extraction, each using different conditioning signals:

```mermaid
flowchart TD
    subgraph "Target Speaker Extraction Models"
        A["Audio-only Speaker Extraction"] --> |"Uses"| Ref_Audio["Reference Speech"]
        AV_Lip["Audio-visual Speaker Extraction<br>(Face/Lip)"] --> |"Uses"| Ref_Lip["Facial Video"]
        AV_Gest["Audio-visual Speaker Extraction<br>(Gesture)"] --> |"Uses"| Ref_Gest["Body Gesture Video"]
        Neuro["Neuro-steered Speaker Extraction"] --> |"Uses"| Ref_EEG["EEG Signals"]
    end
    
    Mix["Mixed Audio<br>(Multiple Speakers)"] --> A
    Mix --> AV_Lip
    Mix --> AV_Gest
    Mix --> Neuro
    
    A --> Clean["Clean Target Speech"]
    AV_Lip --> Clean
    AV_Gest --> Clean
    Neuro --> Clean
```

**Diagram: Target Speaker Extraction Approaches**

Sources: [train/target_speaker_extraction/README.md:7-11](), [train/target_speaker_extraction/README.md:67-169]()

## Training Infrastructure

### Setup and Requirements

To train target speaker extraction models, you'll need to:

1. Clone the repository
2. Create a Conda environment and install dependencies
3. Download the appropriate dataset(s)
4. Configure training parameters
5. Run the training script

The training script supports both single-GPU and multi-GPU distributed training using PyTorch's `DistributedDataParallel`.

Sources: [train/target_speaker_extraction/README.md:20-63](), [train/target_speaker_extraction_online/README.md:16-60]()

### Core Training Components

```mermaid
flowchart TD
    subgraph "Training Framework"
        Solver["Solver Class<br/>train/target_speaker_extraction/solver.py"] --> TrainLoop["train() method"]
        TrainLoop --> RunEpoch["_run_one_epoch()"]
        RunEpoch --> LossCalc["loss_wrapper()"]
        LossCalc --> Optimizer["optimizer.step()"]
    end
    
    subgraph "Data Pipeline"
        DataLoader["dataloader_wrapper()"] --> Dataset["dataset_lip.py<br/>dataset_gesture.py<br/>dataset_eeg.py"]
        Dataset --> CustomCollate["custom_collate_fn()"]
        CustomCollate --> Sampler["DistributedSampler"]
    end
    
    subgraph "Model Management"
        SaveModel["_save_model()"] --> LoadModel["_load_model()"]
        LoadModel --> Checkpoint["Checkpoint Management"]
        Checkpoint --> BestModel["Best Model Selection"]
    end
    
    DataLoader --> Solver
    Solver --> SaveModel
```

The training infrastructure is built around the `Solver` class which manages the complete training lifecycle including data loading, model training, validation, and checkpointing.

Sources: [train/target_speaker_extraction/solver.py:14-272](), [train/target_speaker_extraction/dataloader/dataloader.py:3-8]()

### Training Pipeline Implementation

```mermaid
flowchart TD
    subgraph "Solver._run_one_epoch()"
        StartEpoch["for i, (a_mix, a_tgt, ref_tgt) in enumerate(data_loader)"] --> Forward["a_tgt_est = self.model(a_mix, ref_tgt)"]
        Forward --> LossComp["loss = self.loss(a_tgt, a_tgt_est)"]
        LossComp --> Backward["loss.backward()"]
        Backward --> ClipGrad["torch.nn.utils.clip_grad_norm_()"]
        ClipGrad --> OptStep["self.optimizer.step()"]
    end
    
    subgraph "loss_wrapper"
        LossType["self.loss_type"] --> SISDR["cal_SISNR()"]
        LossType --> SNR["cal_SDR()"]
        LossType --> Hybrid["stft_loss + class_loss"]
        LossType --> SpExPlus["spex_plus_loss()"]
    end
    
    subgraph "Evaluation Metrics"
        EvalLoop["evaluate()"] --> SISNRI["cal_SISNR(a_tgt, a_tgt_est) - cal_SISNR(a_tgt, a_mix)"]
        EvalLoop --> SDRI["SDR(a_tgt, a_tgt_est) - SDR(a_tgt, a_mix)"]
        EvalLoop --> PESQI["pesq(target) - pesq(mixture)"]
        EvalLoop --> STOII["stoi(target) - stoi(mixture)"]
    end
    
    LossComp --> LossType
    OptStep --> EvalLoop
```

The training pipeline is implemented in the `Solver` class with specific methods for loss calculation, gradient clipping, and metric evaluation.

Sources: [train/target_speaker_extraction/solver.py:180-213](), [train/target_speaker_extraction/solver.py:223-270](), [train/target_speaker_extraction/losses/loss_function.py:1-32]()

## Training Configuration

Training configurations are specified in YAML files, which define:

1. Dataset parameters (speaker count, audio directories, sampling rates)
2. Dataloader settings (batch size, worker count, maximum length)
3. Network architecture and parameters
4. Optimization settings (loss type, learning rate, training epochs)

Example of a configuration file for lip-based audio-visual speaker extraction using ConvTasNet:

```
# dataset
speaker_no: 2
mix_lst_path: ./data/LRS2/mixture_data_list_2mix.csv
audio_direc: /path/to/LRS2/audio_clean/
reference_direc: /path/to/LRS2/mvlrs_v1/
audio_sr: 16000
ref_sr: 25

# network settings
causal: 0
network_reference:
  cue: lip
  backbone: resnet18
  emb_size: 256
network_audio:
  backbone: av_convtasnet
  N: 256
  L: 16
  B: 256
  H: 512
  P: 3
  X: 8
  R: 4

# optimizer
loss_type: sisdr
init_learning_rate: 0.001
max_epoch: 150
```

Sources: [train/target_speaker_extraction/config/config_LRS2_lip_convtasnet_2spk.yaml:1-44](), [train/target_speaker_extraction/config/config_KUL_eeg_neuroheed_2spk.yaml:1-42]()

## Model Architecture Overview

### Reference Encoder Architecture

```mermaid
flowchart TD
    subgraph "Visual Frontend (network_reference.cue='lip')"
        VideoInput["Video Frames<br/>(B, T, H, W, C)"] --> Conv3D["frontend_3D<br/>Conv3d(3, 64, kernel_size=(5,7,7))"]
        Conv3D --> ResNet18["ResNet18<br/>models/visual_frontend/resnet18.py"]
        ResNet18 --> AvgPool["AdaptiveAvgPool2d((1,1))"]
        AvgPool --> VisualFeats["Visual Features<br/>(B, T, 512)"]
    end
    
    subgraph "Audio Separation Network"
        MixedAudio["Mixed Audio<br/>(B, T)"] --> AudioEncoder["Audio Encoder"]
        AudioEncoder --> SeparationModule["Separation Module"]
        VisualFeats --> VisualAdaptor["Visual Adaptor"]
        VisualAdaptor --> SeparationModule
        SeparationModule --> AudioDecoder["Audio Decoder"]
        AudioDecoder --> CleanSpeech["Target Speech<br/>(B, T)"]
    end
    
    subgraph "Configuration Parameters"
        ImageSize["image_size: 128"]
        EmbSize["img_emb_size: 224/320/512"]
        Backbone["backbone: resnet18/blazenet64"]
    end
```

### Supported Model Architectures

| Architecture | Backbone | Input Dims | Features | Implementation |
|---|---|---|---|---|
| **AV-ConvTasNet** | `av_convtasnet` | N=256, L=16 | Causal/Non-causal | `models/av_convtasnet.py` |
| **AV-DPRNN** | `av_dprnn` | input_dim=257 | LSTM-based | `models/av_dprnn.py` |
| **AV-TFGridNet** | `av_tfgridnet` | n_fft=512 | Time-Frequency | `models/av_tfgridnet.py` |
| **AV-Mossformer2** | `av_mossformer2` | input_dim=128 | Transformer | `models/av_mossformer2.py` |
| **AV-SkiM** | `av_skim` | segment_size=50 | Online/Autoregressive | `models/av_skim.py` |

Sources: [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-55](), [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml:28-40]()

## Data Loading and Processing

The dataset loading system uses task-specific dataset classes that handle different types of conditioning signals:

### Dataset Class Hierarchy

```mermaid
flowchart TD
    subgraph "dataloader_wrapper()"
        Args["args.network_reference.cue"] --> Lip["cue == 'lip'"]
        Args --> Speech["cue == 'speech'"]
        Args --> Gesture["cue == 'gesture'"]
        Args --> EEG["cue == 'EEG'"]
    end
    
    subgraph "Dataset Classes"
        Lip --> LipDataset["dataset_lip.py<br/>get_dataloader_lip()"]
        Speech --> SpeechDataset["dataset_speech.py<br/>get_dataloader_speech()"]
        Gesture --> GestureDataset["dataset_gesture.py<br/>get_dataloader_gesture()"]
        EEG --> EEGDataset["dataset_eeg.py<br/>get_dataloader_eeg()"]
    end
    
    subgraph "dataset_lip Implementation"
        LipDataset --> LoadVideo["_load_raw_video()<br/>cv.VideoCapture()"]
        LipDataset --> LoadAudio["_audioread()<br/>sf.read() + librosa.resample()"]
        LoadVideo --> ProcessVideo["roi = cv.resize(roi, image_size)<br/>visual = (visual - mean)/std"]
        LoadAudio --> ProcessAudio["SNR normalization<br/>Audio truncation"]
        ProcessVideo --> BatchCreation["custom_collate_fn()"]
        ProcessAudio --> BatchCreation
    end
```

### Audio-Visual Data Processing (Lip-based)

The `dataset_lip` class implements comprehensive audio-visual data processing:

| Processing Step | Implementation | Purpose |
|---|---|---|
| **Video Loading** | `cv.VideoCapture(visual_path)` | Load lip video frames |
| **Frame Processing** | `cv.resize(roi, (image_size, image_size))` | Standardize frame dimensions |
| **Normalization** | `(visual - 0.4161) / 0.1688` | Normalize pixel values |
| **Audio Processing** | `librosa.resample()` + SNR scaling | Match sampling rates and SNR levels |
| **Batch Creation** | `torch.tensor()` conversion | Convert to PyTorch tensors |

Sources: [train/target_speaker_extraction/dataloader/dataloader.py:3-8](), [train/target_speaker_extraction/dataloader/dataset_lip.py:68-107](), [train/target_speaker_extraction_online/dataloader/dataset_lip.py:32-37]()

## Training Specific Models

### Audio-only Speaker Extraction

Audio-only models use reference speech as conditioning signal. The `SpEx+` model extracts target speech by matching spectral characteristics.

| Model | Configuration | Dataset | Benchmark (SI-SDRi) |
|---|---|---|---|
| **SpEx+** | `config_wsj0-2mix_speech_SpEx-plus_2spk.yaml` | WSJ0-2mix | 17.1 dB |

**Training Command:**
```bash
# Configure paths in config file, then:
bash train.sh
```

### Audio-visual Speaker Extraction (Lip-based)

Lip-based models use facial video as conditioning. All models process lip movements through visual encoders.

#### Offline Models (`train/target_speaker_extraction/`)

| Model | VoxCeleb2 2-mix (SI-SDRi) | LRS2 2-mix (SI-SDRi) | Configuration |
|---|---|---|---|
| **AV-DPRNN** | 11.5 dB | 12.0 dB | `config_VoxCeleb2_lip_dprnn_2spk.yaml` |
| **AV-TFGridNet** | 13.7 dB | 15.1 dB | `config_VoxCeleb2_lip_tfgridnet_2spk.yaml` |
| **AV-TFGridNet-ISAM** | 14.5 dB | - | `config_VoxCeleb2_lip_tfgridnet-isam_2spk.yaml` |
| **AV-Mossformer2** | 14.6 dB | 15.5 dB | `config_VoxCeleb2_lip_mossformer2_2spk.yaml` |

#### Online Models (`train/target_speaker_extraction_online/`)

| Model | LRS3 2-mix (SI-SDRi) | Configuration |
|---|---|---|
| **AV-SkiM** | 9.7 dB | `config_LRS3_lip_SkiM_2spk.yaml` |
| **AV-SkiM-autoregressive** | 10.5 dB | `config_LRS3_lip_SkiM-ar_2spk.yaml` |

### Audio-visual Speaker Extraction (Gesture-based)

Gesture-based extraction uses body movement cues for speaker identification.

| Model | YGD 2-mix (SI-SDRi) | Configuration |
|---|---|---|
| **SEG** | 9.5 dB | `config_YGD_gesture_seg_2spk.yaml` |

### Neuro-steered Speaker Extraction

EEG-based extraction uses brain signals to determine attention focus.

| Model | KUL 2-mix (SI-SDRi) | Configuration |
|---|---|---|
| **NeuroHeed** | 13.4 dB | `config_KUL_eeg_neuroheed_2spk.yaml` |

Sources: [train/target_speaker_extraction/README.md:82-175](), [train/target_speaker_extraction_online/README.md:79-84]()

## Running Training

### Training Script Configuration

The `train.sh` script configures distributed training parameters:

```bash
# Key configuration variables in train.sh
gpu_id=0,1,2,3                    # Visible GPUs
n_gpu=4                           # Number of GPUs
config_pth=./config/config.yaml   # Model configuration
train_from_last_checkpoint=0      # Resume training flag
```

### Training Execution

```mermaid
flowchart TD
    subgraph "train.sh Script Flow"
        ConfigSet["Set GPU and config paths"] --> DirCreate["Create checkpoint directory"]
        DirCreate --> DistLaunch["torch.distributed.launch"]
        DistLaunch --> TrainPy["train.py execution"]
    end
    
    subgraph "train.py Implementation"
        TrainPy --> ArgParse["parse_args()"]
        ArgParse --> InitDist["init_distributed()"]
        InitDist --> DataLoad["get_dataloader()"]
        DataLoad --> ModelInit["model initialization"]
        ModelInit --> SolverCreate["Solver(args, model, optimizer, data)"]
        SolverCreate --> SolverTrain["solver.train()"]
    end
    
    subgraph "Solver Training Loop"
        SolverTrain --> EpochLoop["for epoch in range(max_epoch)"]
        EpochLoop --> TrainEpoch["_run_one_epoch(train_data)"]
        TrainEpoch --> ValEpoch["_run_one_epoch(val_data)"]
        ValEpoch --> TestEpoch["_run_one_epoch(test_data)"]
        TestEpoch --> CheckpointSave["_save_model()"]
    end
```

### Training Commands

**Start New Training:**
```bash
bash train.sh
```

**Resume from Checkpoint:**
```bash
# Modify train_from_last_checkpoint=1 in train.sh
bash train.sh
```

**Monitor Training:**
```bash
tensorboard --logdir ./checkpoints/
```

**Evaluation Only:**
```bash
bash evaluate_only.sh
```

Sources: [train/target_speaker_extraction/train.sh:1-36](), [train/target_speaker_extraction/train.py:1-150](), [train/target_speaker_extraction/solver.py:110-178]()

## Evaluation

After training, models can be evaluated using the `evaluate_only.sh` script:

```bash
# Modify the GPU ID and checkpoint directory, then run:
bash evaluate_only.sh
```

The script will compute SI-SDRi and SDRi metrics on the test set and output results to the evaluation.txt file in the checkpoint directory.

A comparison of benchmark results for different models can be found in the README file.

Sources: [train/target_speaker_extraction/evaluate_only.sh:1-27](), [train/target_speaker_extraction/README.md:58-62]()

## Data Format and Preparation

### CSV Mixture List Format

Training data is specified through CSV files with task-specific formats:

#### LRS2/VoxCeleb2 (Lip-based) Format
```
partition,dataset,speaker_id,video_id,snr1,dataset,speaker_id,video_id,snr2,duration
train,pretrain,6111703243931095806,00026,0,pretrain,6247060426754732637,00024,4.303787327,3.456
```

#### KUL (EEG-based) Format  
```
partition,subject,session,audio_file,start_time,snr1,audio_file,start_time,snr2,duration
test,2,6,part2_track2_dry.wav,153.81756253211483,0,part2_track1_dry.wav,153.81756253211483,0,2.373973614111898
```

#### WSJ0-2mix (Speech-based) Format
```
utterance_id audio_file_path duration
052a050b_0.60383_443c020a_-0.60383_052c010r wsj/wsj0_2mix/min/tt/mix/052a050b_0.60383_443c020a_-0.60383.wav 4.61625
```

### Dataset Directory Structure

```mermaid
flowchart TD
    subgraph "Dataset Configuration"
        MixList["mix_lst_path<br/>mixture_data_list_2mix.csv"] --> AudioDir["audio_direc<br/>Audio files directory"]
        MixList --> RefDir["reference_direc<br/>Visual/EEG/Speech reference"]
        MixList --> SampleRate["audio_sr: 16000<br/>ref_sr: 25 (visual)"]
    end
    
    subgraph "File Processing"
        AudioDir --> AudioRead["_audioread()<br/>sf.read() + librosa.resample()"]
        RefDir --> RefProcess["Reference processing<br/>_load_raw_video() | _load_eeg()"]
        AudioRead --> Normalization["SNR normalization<br/>max_val scaling"]
        RefProcess --> Normalization
    end
```

### Configuration Parameters

| Parameter | Description | Example Values |
|---|---|---|
| `mix_lst_path` | Path to CSV mixture list | `./data/LRS2/mixture_data_list_2mix.csv` |
| `audio_direc` | Directory containing audio files | `/path/to/LRS2/audio_clean/` |
| `reference_direc` | Directory for reference signals | `/path/to/LRS2/mvlrs_v1/` |
| `audio_sr` | Audio sampling rate | `16000` |
| `ref_sr` | Reference signal rate | `25` (for video) |
| `speaker_no` | Number of speakers in mixture | `2` or `3` |

Sources: [train/target_speaker_extraction/data/LRS2/mixture_data_list_2mix.csv:1-5](), [train/target_speaker_extraction/data/KUL/mixture_data_list_2mix.csv:1-5](), [train/target_speaker_extraction/dataloader/dataset_lip.py:40-65]()

## Reference Encoder Details

The visual frontend for lip-based models uses a ResNet18 architecture that processes video frames to extract visual features:

```mermaid
flowchart LR
    subgraph "Visual Frontend (ResNet18)"
        Input["Video Frames"] --> Conv3D["3D Convolution Block"]
        Conv3D --> ResNet["ResNet18 Layers"]
        ResNet --> AvgPool["Average Pooling"]
        AvgPool --> Features["Visual Features<br>(512 Dimensions)"]
        Features --> Adaptor["Visual Adaptor"]
    end
    
    subgraph "Speech Separation Network"
        Mixed["Mixed Audio"] --> Encoder["Audio Encoder"]
        Encoder --> Separator["Separation Module"]
        Adaptor --> Separator
        Separator --> Decoder["Audio Decoder"]
        Decoder --> Output["Clean Target Speech"]
    end
```

**Diagram: Visual Frontend for Lip-based Speaker Extraction**

Sources: [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-194]()

## Common Issues and Troubleshooting

When training target speaker extraction models, be aware of:

1. **GPU Memory Requirements**: Models like AV-Mossformer2 require significant GPU memory. Adjust batch size or use gradient accumulation if needed.
2. **Dataset Path Configuration**: Ensure paths in the configuration file point to the correct dataset locations.
3. **Pretrained Models**: Some components (like the ResNet18 visual frontend) will download pretrained weights from HuggingFace on first use.
4. **Distributed Training**: For multi-GPU training, ensure CUDA_VISIBLE_DEVICES and n_gpu settings are properly configured.

Sources: [train/target_speaker_extraction/train.sh:1-36](), [train/target_speaker_extraction/README.md:41-46]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/samples/test.wav](clearvoice/samples/test.wav)
- [train/speech_enhancement/solver.py](train/speech_enhancement/solver.py)
- [train/speech_separation/losses/loss.py](train/speech_separation/losses/loss.py)
- [train/speech_separation/solver.py](train/speech_separation/solver.py)
- [train/target_speaker_extraction/losses/loss_function.py](train/target_speaker_extraction/losses/loss_function.py)

</details>



## Purpose and Scope

This document covers the core training infrastructure that enables model development across all speech processing tasks in ClearerVoice-Studio. The training infrastructure provides unified abstractions for training management, loss computation, checkpointing, and distributed training across speech enhancement, speech separation, speech super-resolution, and target speaker extraction tasks.

For information about specific training procedures for individual tasks, see [Speech Enhancement Training](#4.1), [Speech Separation Training](#4.2), [Speech Super-Resolution Training](#4.3), and [Target Speaker Extraction Training](#4.4). For data generation utilities, see [Data Generation](#4.6).

## Training Architecture Overview

The training infrastructure is built around task-specific `Solver` classes that orchestrate the entire training process, from data loading to model checkpointing.

```mermaid
graph TD
    subgraph "Training Infrastructure Core"
        Solver["Solver Classes<br/>Task-specific Training Orchestration"]
        LossSystem["Loss Function System<br/>Task-specific Objectives"]
        CheckpointMgr["Checkpoint Management<br/>Model State Persistence"]
        DistTrain["Distributed Training<br/>Multi-GPU Support"]
    end
    
    subgraph "Task-Specific Solvers"
        SESolver["SE Solver<br/>train/speech_enhancement/solver.py"]
        SSSolver["SS Solver<br/>train/speech_separation/solver.py"]
        TSESolver["TSE Training<br/>Uses loss_wrapper"]
    end
    
    subgraph "Loss Functions"
        SELoss["SE Losses<br/>FRCRN, MossFormer2, MossFormerGAN"]
        SSLoss["SS Losses<br/>SI-SNR with PIT"]
        TSELoss["TSE Losses<br/>Hybrid, SI-SDR, SpEx-plus"]
    end
    
    subgraph "Training Components"
        TensorBoard["TensorBoard Logging<br/>Training Visualization"]
        EarlyStop["Early Stopping<br/>Validation-based"]
        LRSchedule["Learning Rate Scheduling<br/>Automatic Halving"]
    end
    
    Solver --> SESolver
    Solver --> SSSolver
    Solver --> TSESolver
    
    LossSystem --> SELoss
    LossSystem --> SSLoss
    LossSystem --> TSELoss
    
    SESolver --> SELoss
    SSSolver --> SSLoss
    TSESolver --> TSELoss
    
    Solver --> CheckpointMgr
    Solver --> DistTrain
    Solver --> TensorBoard
    Solver --> EarlyStop
    Solver --> LRSchedule
```

**Sources:** [train/speech_enhancement/solver.py:1-457](), [train/speech_separation/solver.py:1-302](), [train/target_speaker_extraction/losses/loss_function.py:1-59]()

## Solver Infrastructure

The `Solver` class serves as the central training orchestrator, handling model training, validation, and testing across different tasks.

### Core Solver Components

```mermaid
graph LR
    subgraph "Solver Initialization"
        SolverInit["Solver.__init__<br/>Model + Optimizer Setup"]
        TaskRoute["Task-specific Routing<br/>_run_one_epoch assignment"]
        DistSetup["Distributed Setup<br/>DDP + SyncBatchNorm"]
    end
    
    subgraph "Training Loop"
        TrainMethod["train() method<br/>Epoch iteration"]
        RunEpoch["_run_one_epoch_*<br/>Task-specific training"]
        Validation["Validation Loop<br/>Model evaluation"]
    end
    
    subgraph "State Management"
        LoadModel["_load_model<br/>Checkpoint loading"]
        SaveModel["save_checkpoint<br/>State persistence"]
        InitState["_init<br/>Training state setup"]
    end
    
    SolverInit --> TaskRoute
    SolverInit --> DistSetup
    SolverInit --> InitState
    
    TrainMethod --> RunEpoch
    TrainMethod --> Validation
    
    InitState --> LoadModel
    TrainMethod --> SaveModel
```

The speech enhancement solver supports three different model types through method dispatch:

```python
# Task-specific method assignment
if self.args.network == 'FRCRN_SE_16K':
    self._run_one_epoch = self._run_one_epoch_frcrn_se_16k
elif self.args.network == 'MossFormer2_SE_48K':
    self._run_one_epoch = self._run_one_epoch_mossformer2_se_48k
elif args.network=='MossFormerGAN_SE_16K':
    self._run_one_epoch = self._run_one_epoch_mossformergan_se_16k
```

**Sources:** [train/speech_enhancement/solver.py:37-44](), [train/speech_separation/solver.py:29-32]()

### Training State Management

The solver maintains comprehensive training state including epoch counters, step counters, best validation loss, and early stopping criteria:

| State Variable | Purpose | Location |
|---|---|---|
| `self.epoch` | Current training epoch | [train/speech_enhancement/solver.py:49]() |
| `self.step` | Current training step | [train/speech_enhancement/solver.py:50]() |
| `self.best_val_loss` | Best validation loss seen | [train/speech_enhancement/solver.py:51]() |
| `self.val_no_impv` | Epochs without improvement | [train/speech_enhancement/solver.py:52]() |
| `self.halving` | Learning rate halving flag | [train/speech_enhancement/solver.py:48]() |

**Sources:** [train/speech_enhancement/solver.py:47-52](), [train/speech_separation/solver.py:35-40]()

## Loss Function System

The training infrastructure provides a comprehensive loss function system with task-specific implementations and permutation invariant training support.

### Loss Function Architecture

```mermaid
graph TD
    subgraph "Speech Enhancement Losses"
        FRCRNLoss["loss_frcrn_se_16k<br/>Complex Mask + SI-SNR"]
        MossLoss["loss_mossformer2_se_48k<br/>Spectral Reconstruction"]
        GANLoss["loss_mossformergan_se_16k<br/>Adversarial Training"]
    end
    
    subgraph "Speech Separation Losses"
        PITWrapper["PitWrapper<br/>Permutation Invariant Training"]
        SISNRLoss["get_si_snr_with_pitwrapper<br/>SI-SNR with PIT"]
        BaseLoss["cal_si_snr<br/>Scale-Invariant SNR"]
    end
    
    subgraph "Target Speaker Extraction"
        LossWrapper["loss_wrapper<br/>Multi-objective Training"]
        HybridLoss["hybrid: SI-SNR + STFT"]
        SpexLoss["SpEx-plus: Multi-scale + Speaker ID"]
    end
    
    subgraph "Core Loss Components"
        TimedomainLoss["Time-domain Losses<br/>SI-SNR, SDR"]
        FreqdomainLoss["Frequency-domain Losses<br/>STFT, Complex Mask"]
        ClassificationLoss["Classification Losses<br/>Speaker Identity"]
    end
    
    FRCRNLoss --> TimedomainLoss
    FRCRNLoss --> FreqdomainLoss
    
    MossLoss --> FreqdomainLoss
    GANLoss --> FreqdomainLoss
    
    PITWrapper --> SISNRLoss
    SISNRLoss --> BaseLoss
    BaseLoss --> TimedomainLoss
    
    LossWrapper --> HybridLoss
    LossWrapper --> SpexLoss
    HybridLoss --> TimedomainLoss
    HybridLoss --> FreqdomainLoss
    SpexLoss --> ClassificationLoss
```

**Sources:** [train/speech_enhancement/solver.py:7](), [train/speech_separation/losses/loss.py:19-22](), [train/target_speaker_extraction/losses/loss_function.py:10-23]()

### Permutation Invariant Training (PIT)

The speech separation training uses sophisticated permutation invariant training to handle the label ambiguity problem:

```python
class PitWrapper(nn.Module):
    def __init__(self, base_loss):
        super(PitWrapper, self).__init__()
        self.base_loss = base_loss

    def _fast_pit(self, loss_mat):
        loss = None
        assigned_perm = None
        for p in permutations(range(loss_mat.shape[0])):
            c_loss = loss_mat[range(loss_mat.shape[0]), p].mean()
            if loss is None or loss > c_loss:
                loss = c_loss
                assigned_perm = p
        return loss, assigned_perm
```

**Sources:** [train/speech_separation/losses/loss.py:24-86]()

## Training Orchestration

### Training Loop Structure

The training orchestration follows a consistent pattern across all tasks with epoch-level train/validation/test cycles:

```mermaid
graph TD
    subgraph "Main Training Loop"
        StartEpoch["Epoch Start<br/>Distributed Sampler Setup"]
        TrainPhase["Training Phase<br/>model.train()"]
        ValPhase["Validation Phase<br/>model.eval() + no_grad"]
        TestPhase["Test Phase<br/>Optional evaluation"]
    end
    
    subgraph "Batch Processing"
        BatchLoop["Batch Iteration<br/>DataLoader enumeration"]
        ForwardPass["Forward Pass<br/>Model inference"]
        LossCompute["Loss Computation<br/>Task-specific loss"]
        BackwardPass["Backward Pass<br/>Gradient computation"]
    end
    
    subgraph "Optimization"
        GradClip["Gradient Clipping<br/>clip_grad_norm_"]
        AccuGrad["Gradient Accumulation<br/>effec_batch_size support"]
        OptimStep["Optimizer Step<br/>Parameter update"]
    end
    
    subgraph "Monitoring"
        LossTrack["Loss Tracking<br/>Running averages"]
        TBLog["TensorBoard Logging<br/>Metrics visualization"]
        PrintStats["Statistics Printing<br/>Progress monitoring"]
    end
    
    StartEpoch --> TrainPhase
    TrainPhase --> BatchLoop
    BatchLoop --> ForwardPass
    ForwardPass --> LossCompute
    LossCompute --> BackwardPass
    
    BackwardPass --> GradClip
    GradClip --> AccuGrad
    AccuGrad --> OptimStep
    
    OptimStep --> LossTrack
    LossTrack --> TBLog
    TBLog --> PrintStats
    
    TrainPhase --> ValPhase
    ValPhase --> TestPhase
```

**Sources:** [train/speech_enhancement/solver.py:185-252](), [train/speech_separation/solver.py:164-231]()

### Gradient Accumulation Support

The training infrastructure supports gradient accumulation to simulate larger batch sizes:

```python
if self.args.accu_grad:
    self.accu_count += 1
    loss_scaled = loss/(self.args.effec_batch_size / self.args.batch_size)
    loss_scaled.backward()
    torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.args.clip_grad_norm)
    if self.accu_count == (self.args.effec_batch_size / self.args.batch_size):
        self.optimizer.step()
        self.optimizer.zero_grad()
        self.accu_count = 0
```

**Sources:** [train/speech_enhancement/solver.py:354-361](), [train/speech_separation/solver.py:249-262]()

## Checkpoint Management

### Checkpoint Structure and Loading

The checkpoint management system handles both model state and training state persistence with support for resuming training and fine-tuning:

```mermaid
graph LR
    subgraph "Checkpoint Operations"
        SaveCkpt["save_checkpoint<br/>Model + Optimizer state"]
        LoadCkpt["_load_model<br/>Resume training"]
        LoadPretrained["_load_pretrained_model<br/>Fine-tuning setup"]
    end
    
    subgraph "Checkpoint Files"
        ModelCkpt["model.ckpt-{epoch}-{step}.pt<br/>Model weights + optimizer"]
        DiscCkpt["discriminator.ckpt-{epoch}-{step}.pt<br/>GAN discriminator"]
        LastCkpt["last_checkpoint<br/>Latest model reference"]
        BestCkpt["last_best_checkpoint<br/>Best validation model"]
    end
    
    subgraph "State Components"
        ModelState["model: state_dict"]
        OptimizerState["optimizer: state_dict"]
        TrainingState["epoch, step counters"]
        DiscState["discriminator: state_dict"]
    end
    
    SaveCkpt --> ModelCkpt
    SaveCkpt --> DiscCkpt
    SaveCkpt --> LastCkpt
    SaveCkpt --> BestCkpt
    
    LoadCkpt --> ModelCkpt
    LoadPretrained --> ModelCkpt
    
    ModelCkpt --> ModelState
    ModelCkpt --> OptimizerState
    ModelCkpt --> TrainingState
    DiscCkpt --> DiscState
```

The checkpoint saving process stores comprehensive training state:

```python
def save_checkpoint(self, mode='last_checkpoint'):
    checkpoint_path = os.path.join(
        self.args.checkpoint_dir, 'model.ckpt-{}-{}.pt'.format(self.epoch, self.step))
    torch.save({'model': self.model.state_dict(),
                'optimizer': self.optimizer.state_dict(),
                'epoch': self.epoch,
                'step': self.step}, checkpoint_path)
```

**Sources:** [train/speech_enhancement/solver.py:164-183](), [train/speech_separation/solver.py:152-162]()

### Fine-tuning Support

The pretrained model loading system supports flexible fine-tuning with partial weight loading and learning rate adjustment:

```python
def _load_pretrained_model(self, checkpoint_path, load_optimizer=False, load_training_stat=False):
    state = self.model.state_dict()
    for key in state.keys():
        if key in pretrained_model and state[key].shape == pretrained_model[key].shape:
             state[key] = pretrained_model[key]
        elif key.replace('module.', '') in pretrained_model:     
             state[key] = pretrained_model[key.replace('module.', '')]
        elif 'module.'+key in pretrained_model:
             state[key] = pretrained_model['module.'+key]
```

**Sources:** [train/speech_enhancement/solver.py:119-149](), [train/speech_separation/solver.py:109-151]()

## Distributed Training Support

### Multi-GPU Training Infrastructure

The training infrastructure provides comprehensive distributed training support using PyTorch's DistributedDataParallel:

```mermaid
graph TD
    subgraph "Distributed Setup"
        SyncBN["SyncBatchNorm.convert_sync_batchnorm<br/>Batch norm synchronization"]
        DDP["DistributedDataParallel<br/>Model parallelization"]
        LocalRank["local_rank assignment<br/>GPU device mapping"]
    end
    
    subgraph "Training Coordination"
        SamplerSync["train_sampler.set_epoch<br/>Data shuffling sync"]
        TensorReduce["_reduce_tensor<br/>Loss aggregation"]
        PrintCoord["Print coordination<br/>Rank 0 only logging"]
    end
    
    subgraph "Logging Control"
        TensorBoard["TensorBoard Writer<br/>Rank 0 initialization"]
        ProgressPrint["Progress Printing<br/>Conditional on rank"]
        CheckpointSave["Checkpoint Saving<br/>Rank 0 responsibility"]
    end
    
    SyncBN --> DDP
    DDP --> LocalRank
    
    LocalRank --> SamplerSync
    SamplerSync --> TensorReduce
    
    TensorReduce --> PrintCoord
    PrintCoord --> TensorBoard
    TensorBoard --> ProgressPrint
    ProgressPrint --> CheckpointSave
```

The distributed training setup converts models for multi-GPU training:

```python
if self.args.distributed:
    self.model = torch.nn.SyncBatchNorm.convert_sync_batchnorm(self.model)
    self.model = DDP(self.model, device_ids=[self.args.local_rank],find_unused_parameters=True)
    if self.discriminator is not None:
        self.discriminator = torch.nn.SyncBatchNorm.convert_sync_batchnorm(self.discriminator)
        self.discriminator = DDP(self.discriminator, device_ids=[self.args.local_rank])
```

**Sources:** [train/speech_enhancement/solver.py:29-34](), [train/speech_separation/solver.py:24-26]()

### Loss Reduction Across GPUs

The training infrastructure includes tensor reduction for aggregating losses across distributed processes:

```python
def _reduce_tensor(self, tensor):
    if not self.args.distributed: return tensor
    rt = tensor.clone()
    dist.all_reduce(rt, op=dist.ReduceOp.SUM)
    rt /= self.args.world_size
    return rt
```

**Sources:** [train/speech_enhancement/solver.py:451-456](), [train/speech_separation/solver.py:296-301]()

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/data_generation/speech_enhancement/generate_noisy_speech/README.md](train/data_generation/speech_enhancement/generate_noisy_speech/README.md)

</details>



## Purpose and Scope

This document covers the data generation tools and scripts within ClearerVoice-Studio's training platform. The data generation system is specifically designed to create training datasets for speech enhancement models by generating noisy-clean speech pairs through controlled mixing processes.

For information about using the generated data in actual model training, see [Speech Enhancement Training](#4.1). For details about the broader training infrastructure that consumes this data, see [Training Infrastructure](#4.5).

## Overview

The data generation system implements a data mixing pipeline that creates synthetic training datasets for speech enhancement tasks. The primary functionality centers around generating noisy-clean speech pairs by combining clean speech signals with additive background noise under controlled signal-to-noise ratio (SNR) conditions.

## Data Mixing Pipeline

### Core Process Architecture

The data mixing process follows a systematic approach to generate realistic noisy speech training data:

```mermaid
graph TD
    CleanSpeech["clean_speech_files"] --> SNRSelection["snr_selection"]
    NoiseFiles["noise_files"] --> NoiseSelection["noise_selection"]
    
    SNRSelection --> Mixing["data_mixing_process"]
    NoiseSelection --> Mixing
    
    Mixing --> LengthMatching["length_matching"]
    LengthMatching --> OutputGeneration["noisy_clean_pairs"]
    
    ConfigFile["para.cfg"] --> SNRSelection
    SpeechSCP["speech.scp"] --> CleanSpeech
    NoiseSCP["noise.scp"] --> NoiseFiles
    
    RunScript["run.sh"] --> Mixing
```

**Data Mixing Pipeline Components**

Sources: [train/data_generation/speech_enhancement/generate_noisy_speech/README.md:4-8]()

### Processing Steps

The data generation follows three primary stages:

| Stage | Process | Description |
|-------|---------|-------------|
| **SNR Selection** | Random SNR sampling | Selects signal-to-noise ratio within predefined range for each mixture |
| **Noise Sampling** | Random noise file selection | Chooses background noise file for each clean speech signal |
| **Length Matching** | Duration alignment | Concatenates noise segments to match clean speech duration when needed |

### Implementation Components

```mermaid
graph LR
    subgraph "Input Configuration"
        ParaCfg["para.cfg"]
        SpeechList["speech.scp"]
        NoiseList["noise.scp"]
    end
    
    subgraph "Generation Script"
        RunScript["run.sh"]
        GenerationLoop["run_num_iterations"]
    end
    
    subgraph "Output Data"
        NoisyClean["noisy_clean_pairs"]
        TrainingData["training_dataset"]
    end
    
    ParaCfg --> RunScript
    SpeechList --> RunScript
    NoiseList --> RunScript
    
    RunScript --> GenerationLoop
    GenerationLoop --> NoisyClean
    NoisyClean --> TrainingData
```

**Data Generation Implementation Flow**

Sources: [train/data_generation/speech_enhancement/generate_noisy_speech/README.md:9-13]()

## Configuration and Usage

### File List Requirements

The system requires two input file lists:

- **Clean Speech List**: `data/data_scp/speech.scp` - Contains paths to clean speech audio files
- **Noise List**: `data/data_scp/noise.scp` - Contains paths to background noise audio files

### Configuration Parameters

Primary configuration is managed through `config/para.cfg`, which contains:
- SNR range specifications
- Output directory settings  
- Processing parameters
- Quality control settings

### Execution Workflow

The generation process is controlled through the `run.sh` script:

1. **Parameter Setup**: Configure settings in `config/para.cfg`
2. **Demo Execution**: Run initial test with `bash run.sh`
3. **Loop Generation**: Set `run_num` parameter for multiple generation iterations
4. **Output Verification**: Validate generated noisy-clean speech pairs

## Integration with Training Pipeline

The data generation system integrates directly with the speech enhancement training workflow:

```mermaid
graph TB
    subgraph "Data Generation"
        DataGen["generate_noisy_speech"]
        ConfigFile["para.cfg"]
        FileList["speech.scp / noise.scp"]
    end
    
    subgraph "Training Pipeline"
        DataLoader["training_data_loader"]
        SETraining["speech_enhancement_training"]
        Models["FRCRN / MossFormer2 / MossFormerGAN"]
    end
    
    subgraph "Output Dataset"
        NoisyPairs["noisy_clean_pairs"]
        TrainingSet["training_dataset"]
    end
    
    ConfigFile --> DataGen
    FileList --> DataGen
    DataGen --> NoisyPairs
    NoisyPairs --> TrainingSet
    TrainingSet --> DataLoader
    DataLoader --> SETraining
    SETraining --> Models
```

**Data Generation to Training Integration**

Sources: [train/data_generation/speech_enhancement/generate_noisy_speech/README.md:1-2]()

## File Structure and Components

### Primary Components

| Component | Path | Purpose |
|-----------|------|---------|
| **Generation Script** | `train/data_generation/speech_enhancement/generate_noisy_speech/` | Core data mixing implementation |
| **Configuration** | `config/para.cfg` | Parameter settings for generation process |
| **Clean Speech List** | `data/data_scp/speech.scp` | Input clean speech file paths |
| **Noise List** | `data/data_scp/noise.scp` | Input noise file paths |
| **Execution Script** | `run.sh` | Main execution controller |

### Output Data Format

The generated dataset produces:
- **Noisy Speech Files**: Mixed audio containing speech + noise
- **Clean Speech References**: Original clean speech signals  
- **Metadata**: SNR values, noise types, and mixing parameters used

This structured approach ensures consistent, reproducible training data generation that supports robust speech enhancement model development across different acoustic conditions and noise environments.

Sources: [train/data_generation/speech_enhancement/generate_noisy_speech/README.md:1-13]()

---

# Page: SpeechScore Evaluation Platform

# SpeechScore Evaluation Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechscore/README.md](speechscore/README.md)

</details>



## Overview

SpeechScore is the speech quality assessment component of the ClearerVoice-Studio toolkit. It provides researchers and developers with a comprehensive set of speech quality metrics to evaluate and compare the performance of various speech processing algorithms and models. This wiki page documents the architecture, features, and usage of the SpeechScore platform.

For information about using pre-trained models for speech processing tasks, see [ClearVoice Inference Platform](#2).

Sources: [README.md:52-60]()

## Architecture

SpeechScore is designed as a modular evaluation platform that supports multiple speech quality metrics. The platform follows a simple yet flexible architecture that allows for easy extension with new metrics.

### System Architecture

```mermaid
graph TD
    subgraph "ClearerVoice-Studio"
        CV["ClearVoice"]
        TR["Train"]
        SS["SpeechScore"]
        
        CV --- TR
        CV --- SS
        TR --- SS
    end
    
    User(["User"]) --> SS
    
    subgraph "Inputs"
        Test["Test Audio"]
        Ref["Reference Audio"]
    end
    
    Test --> SS
    Ref --> SS
    
    subgraph "SpeechScore Components"
        SCore["SpeechScore Class"]
        SBase["ScoreBasis Class"]
        Metrics["Speech Quality Metrics"]
    end
    
    SCore --> SBase
    SBase --> Metrics
    
    SS --> Results["Evaluation Results"]
```

Sources: [README.md:52-60](), [speechscore/basis.py:1-42]()

### Core Components

The SpeechScore platform consists of three main components:

1. **SpeechScore Class**: The main interface that users interact with to evaluate speech quality metrics.
2. **ScoreBasis Class**: The base class for all speech quality metrics.
3. **Metric Implementations**: Individual implementations of speech quality metrics that inherit from ScoreBasis.

```mermaid
classDiagram
    class SpeechScore {
        +__init__(metrics_list)
        +__call__(test_path, reference_path, window, score_rate, return_mean)
    }
    
    class ScoreBasis {
        +score_rate: int
        +intrusive: bool
        +name: str
        +windowed_scoring(audios, score_rate)
        +scoring(data, window, score_rate)
    }
    
    class MetricImplementations {
        SNR
        PESQ
        STOI
        DNSMOS
        SISDR
        etc...
    }
    
    SpeechScore --> ScoreBasis: uses
    ScoreBasis <|-- MetricImplementations: implements
```

Sources: [speechscore/basis.py:1-42](), [speechscore/demo.py:1-38]()

## Supported Metrics

SpeechScore supports a comprehensive set of speech quality metrics, each designed to evaluate different aspects of speech quality. The supported metrics can be categorized as follows:

| Category | Metrics | Description |
|----------|---------|-------------|
| Signal Quality | SNR, SSNR | Signal-to-Noise Ratio metrics that measure the level of desired signal relative to background noise |
| Perceptual Quality | PESQ, NB_PESQ, DNSMOS | Metrics that correlate with human perception of speech quality |
| Intelligibility | STOI | Short-Time Objective Intelligibility measure |
| Source Separation | SISDR, BSSEval | Metrics for evaluating source separation performance |
| Spectral Distortion | LSD, MCD | Measures of spectral distance between reference and processed speech |
| Speech Quality | CSIG, CBAK, COVL | Composite measures of signal quality, background noise, and overall quality |
| Log-likelihood | LLR | Log-Likelihood Ratio measure |
| Reverb Quality | SRMR | Speech-to-Reverberation Modulation energy Ratio |
| Frame-wise | FWSEGSNR | Frame-wise Segmental Signal-to-Noise Ratio |

Sources: [README.md:52-60](), [speechscore/demo.py:10-15]()

## Usage Guide

### Basic Usage

Using SpeechScore involves two steps:
1. Initialize a SpeechScore object with the metrics you want to evaluate
2. Call the object with test and reference audio paths

Here's a simple example:

```python
from speechscore import SpeechScore

# Initialize SpeechScore with desired metrics
my_speech_score = SpeechScore([
    'PESQ', 'STOI', 'SNR', 'DNSMOS'
])

# Evaluate a single audio file
scores = my_speech_score(
    test_path='path/to/processed.wav', 
    reference_path='path/to/clean.wav'
)

# Print the results
print(scores)
```

This will output a dictionary containing the scores for each specified metric.

### Advanced Configuration

SpeechScore provides several advanced configuration options:

```mermaid
graph LR
    subgraph "SpeechScore Configuration"
        A["metrics_list"]
        B["test_path"]
        C["reference_path"]
        D["window"]
        E["score_rate"]
        F["return_mean"]
    end
    
    A --> SpeechScore["SpeechScore"]
    B --> SpeechScore
    C --> SpeechScore
    D --> SpeechScore
    E --> SpeechScore
    F --> SpeechScore
    
    SpeechScore --> Results["Evaluation Results"]
```

- **metrics_list**: List of metrics to evaluate (e.g., `['PESQ', 'STOI', 'SNR']`)
- **test_path**: Path to the processed audio file or directory
- **reference_path**: Path to the clean reference audio file or directory
- **window**: Time window in seconds for segmented evaluation (None for whole file)
- **score_rate**: Sample rate at which to compute the metrics
- **return_mean**: Whether to return the mean score across all files in a directory

Sources: [speechscore/demo.py:1-38]()

### Batch Processing

SpeechScore supports batch processing of multiple audio files by providing directories instead of single file paths:

```python
# Evaluate all audio files in directories
scores = my_speech_score(
    test_path='path/to/processed_files/', 
    reference_path='path/to/clean_files/',
    return_mean=True
)

# Print the mean scores
print(scores['Mean_Score'])
```

This will process all matching audio files in the directories and return the results. If `return_mean=True`, it will also include the mean scores across all files.

Sources: [speechscore/demo.py:30-37]()

## Implementation Details

### ScoreBasis Class

The `ScoreBasis` class serves as the foundation for all metric implementations. It provides common functionality such as resampling and windowing, and defines the interface that metric implementations must follow.

Key elements of the `ScoreBasis` class:

- **score_rate**: The sampling rate at which the metric operates
- **intrusive**: Boolean indicating whether the metric requires a reference signal
- **name**: Name of the metric
- **windowed_scoring()**: Abstract method to be implemented by metric subclasses
- **scoring()**: Method that handles resampling and windowing before calling `windowed_scoring()`

```mermaid
graph TD
    subgraph "ScoreBasis Processing Flow"
        Input["Input Audio Data"] --> Resampling["Resampling<br>(if needed)"]
        Resampling --> Windowing["Windowing<br>(if specified)"]
        Windowing --> MetricComputation["Metric Computation<br>(windowed_scoring)"]
        MetricComputation --> Results["Results"]
    end
```

Sources: [speechscore/basis.py:1-42]()

### Audio Format Support

SpeechScore works with audio files in WAV or FLAC format. When loaded, audio data is represented as a dictionary with the following structure:

```
{
    'audio': [array_of_test_audio, array_of_reference_audio],
    'rate': sample_rate
}
```

The `audio` field contains numpy arrays representing the audio samples, while the `rate` field indicates the sample rate of the audio.

Sources: [speechscore/basis.py:16-42]()

## Integration with ClearerVoice-Studio

SpeechScore is designed to work seamlessly with other components of ClearerVoice-Studio:

- **With ClearVoice**: Evaluate the quality of processed speech from pre-trained models
- **With Train**: Assess model performance during training and validation

This integration enables users to develop, train, and evaluate speech processing models in a unified framework.

```mermaid
graph TD
    subgraph "ClearerVoice-Studio Workflow"
        A["1. Train Models<br>(Train Platform)"] --> B["2. Process Speech<br>(ClearVoice)"]
        B --> C["3. Evaluate Results<br>(SpeechScore)"]
        C --> D["4. Refine Models<br>(Train Platform)"]
        D --> B
    end
```

Sources: [README.md:32-60]()

## Summary

The SpeechScore Evaluation Platform provides a comprehensive suite of speech quality metrics for evaluating speech processing algorithms and models. Its modular design allows for easy extension with new metrics, and its integration with other components of ClearerVoice-Studio enables a seamless workflow for speech processing research and development.

By using SpeechScore, researchers and developers can objectively compare the performance of different speech processing methods and make informed decisions about which approaches are most suitable for their applications.

Sources: [README.md:52-60](), [speechscore/demo.py:1-38](), [speechscore/basis.py:1-42]()

---

# Page: SpeechScore Architecture

# SpeechScore Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechscore/README.md](speechscore/README.md)
- [speechscore/basis.py](speechscore/basis.py)
- [speechscore/demo.py](speechscore/demo.py)
- [speechscore/scores/srmr/cal_srmr.py](speechscore/scores/srmr/cal_srmr.py)
- [speechscore/speechscore.py](speechscore/speechscore.py)

</details>



This document provides a comprehensive overview of the SpeechScore evaluation platform's internal architecture, including the factory pattern implementation, metric orchestration system, and audio processing pipeline. SpeechScore is a unified toolkit that supports 16+ speech quality metrics for both intrusive (reference-required) and non-intrusive (reference-free) evaluation scenarios.

For information about individual speech quality metrics and their usage, see [Speech Quality Metrics](#5.2). For general SpeechScore usage guidance, refer to the main SpeechScore documentation.

## Core Architecture Overview

SpeechScore follows a factory-based architecture that provides a unified interface for diverse speech quality assessment metrics. The system abstracts metric implementation details while maintaining flexibility for different evaluation scenarios.

**SpeechScore Factory Architecture**
```mermaid
graph TB
    subgraph "User Interface Layer"
        FACTORY["SpeechScore()"]
        DEMO["demo.py"]
    end
    
    subgraph "Orchestration Layer"
        SCORESLIST["ScoresList"]
        CALL["__call__()"]
        AUDIO_READER["audio_reader()"]
        MEAN_COMP["compute_mean_results()"]
    end
    
    subgraph "Metric Base Layer"
        SCOREBASIS["ScoreBasis"]
        SCORING["scoring()"]
        WINDOWED["windowed_scoring()"]
    end
    
    subgraph "Intrusive Metrics"
        PESQ["PESQ"]
        STOI["STOI"] 
        SISDR["SISDR"]
        BSSEVAL["BSSEval"]
        SNR["SNR"]
        SPECTRAL["LSD/MCD/LLR"]
        COMPOSITE["CSIG/CBAK/COVL"]
    end
    
    subgraph "Non-Intrusive Metrics"
        DNSMOS["DNSMOS"]
        SRMR["SRMR"]
        NISQA["NISQA"]
        DISTILL["DISTILL_MOS"]
    end
    
    FACTORY --> SCORESLIST
    DEMO --> FACTORY
    SCORESLIST --> CALL
    CALL --> AUDIO_READER
    CALL --> MEAN_COMP
    
    SCORESLIST --> SCOREBASIS
    SCOREBASIS --> SCORING
    SCORING --> WINDOWED
    
    SCOREBASIS --> PESQ
    SCOREBASIS --> STOI
    SCOREBASIS --> SISDR
    SCOREBASIS --> BSSEVAL
    SCOREBASIS --> SNR
    SCOREBASIS --> SPECTRAL
    SCOREBASIS --> COMPOSITE
    
    SCOREBASIS --> DNSMOS
    SCOREBASIS --> SRMR
    SCOREBASIS --> NISQA
    SCOREBASIS --> DISTILL
```

Sources: [speechscore/speechscore.py:156-217](), [speechscore/basis.py:1-45](), [speechscore/demo.py:1-42]()

## Class Hierarchy and Inheritance Model

The SpeechScore system implements a clean inheritance hierarchy with `ScoreBasis` as the abstract base class for all metrics.

**Class Hierarchy Structure**
```mermaid
graph TB
    subgraph "Core Classes"
        SCOREBASIS["ScoreBasis<br/>Abstract Base Class"]
        SCORESLIST["ScoresList<br/>Metric Orchestrator"]
    end
    
    subgraph "Metric Implementations"
        SRMR_IMPL["SRMR<br/>scores.srmr.srmr"]
        PESQ_IMPL["PESQ<br/>scores.pesq"] 
        STOI_IMPL["STOI<br/>scores.stoi"]
        DNSMOS_IMPL["DNSMOS<br/>scores.dnsmos.dnsmos"]
        NISQA_IMPL["NISQA<br/>scores.nisqa.nisqa"]
        OTHERS["... 11 more metrics"]
    end
    
    subgraph "Properties"
        INTRUSIVE["intrusive: bool"]
        SCORE_RATE["score_rate: int"]
        NAME["name: str"]
        MODEL["model: Any"]
        DEVICE["device: str"]
    end
    
    SCOREBASIS --> SRMR_IMPL
    SCOREBASIS --> PESQ_IMPL
    SCOREBASIS --> STOI_IMPL
    SCOREBASIS --> DNSMOS_IMPL
    SCOREBASIS --> NISQA_IMPL
    SCOREBASIS --> OTHERS
    
    SCOREBASIS --> INTRUSIVE
    SCOREBASIS --> SCORE_RATE
    SCOREBASIS --> NAME
    SCOREBASIS --> MODEL
    SCOREBASIS --> DEVICE
    
    SCORESLIST --> SCOREBASIS
```

The `ScoreBasis` class defines the essential interface that all metrics must implement:

| Property | Type | Purpose |
|----------|------|---------|
| `intrusive` | `bool` | Indicates if metric requires reference audio |
| `score_rate` | `int` | Sampling rate for metric computation |
| `name` | `str` | Metric identifier |
| `model` | `Any` | Loaded model for deep learning metrics |
| `device` | `str` | Computation device (cpu/gpu) |

Sources: [speechscore/basis.py:1-10](), [speechscore/speechscore.py:6-23]()

## Processing Pipeline Architecture

SpeechScore implements a comprehensive audio processing pipeline that handles file I/O, format normalization, resampling, windowing, and result aggregation.

**Audio Processing Pipeline Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        INPUT_PATH["test_path<br/>reference_path"]
        PATH_CHECK["Path Type Check<br/>File vs Directory"]
        AUDIO_LIST["get_audio_list()"]
    end
    
    subgraph "Audio Loading"
        AUDIO_READER["audio_reader()"]
        SF_READ["sf.read()"]
        CHANNEL_SELECT["Channel Selection<br/>Multi-channel → Mono"]
        RATE_ALIGN["Rate Alignment<br/>Test/Reference Sync"]
    end
    
    subgraph "Audio Normalization" 
        RESAMPLING["resampy.resample()"]
        PADDING["Zero Padding<br/>Length Alignment"]
        DATA_STRUCT["Data Structure<br/>{'audio': [...], 'rate': int}"]
    end
    
    subgraph "Metric Computation"
        SCORING_LOOP["For each ScoreBasis"]
        SCORE_RATE_CHECK["Score Rate Check"]
        WINDOWING["Window Processing<br/>Framing.nwin"]
        WINDOWED_SCORING["windowed_scoring()"]
    end
    
    subgraph "Result Processing"
        RESULT_COLLECT["Result Collection"]
        MEAN_COMPUTE["compute_mean_results()"]
        FINAL_OUTPUT["Final Output Dict"]
    end
    
    INPUT_PATH --> PATH_CHECK
    PATH_CHECK --> AUDIO_LIST
    AUDIO_LIST --> AUDIO_READER
    AUDIO_READER --> SF_READ
    SF_READ --> CHANNEL_SELECT
    CHANNEL_SELECT --> RATE_ALIGN
    RATE_ALIGN --> RESAMPLING
    RESAMPLING --> PADDING
    PADDING --> DATA_STRUCT
    
    DATA_STRUCT --> SCORING_LOOP
    SCORING_LOOP --> SCORE_RATE_CHECK
    SCORE_RATE_CHECK --> WINDOWING
    WINDOWING --> WINDOWED_SCORING
    
    WINDOWED_SCORING --> RESULT_COLLECT
    RESULT_COLLECT --> MEAN_COMPUTE
    MEAN_COMPUTE --> FINAL_OUTPUT
```

Sources: [speechscore/speechscore.py:51-86](), [speechscore/speechscore.py:113-154](), [speechscore/basis.py:14-44]()

## Metric Organization and Factory Implementation

The `SpeechScore()` factory function implements a straightforward mapping from metric names to metric instances, supporting both individual metric selection and batch processing.

**Factory Pattern Implementation**
```mermaid
graph TB
    subgraph "Factory Interface"
        SPEECHSCORE_FUNC["SpeechScore(scores)"]
        SCORE_CLS["score_cls = ScoresList()"]
    end
    
    subgraph "Metric Registration"
        IF_SRMR["if score.lower() == 'srmr'"]
        IF_PESQ["if score.lower() == 'pesq'"]
        IF_STOI["if score.lower() == 'stoi'"]
        IF_OTHERS["... 13 more conditions"]
    end
    
    subgraph "Metric Instantiation"
        ADD_SRMR["score_cls += SRMR()"]
        ADD_PESQ["score_cls += PESQ()"]
        ADD_STOI["score_cls += STOI()"]
        ADD_OTHERS["... other instantiations"]
    end
    
    subgraph "Supported Metrics"
        INTRUSIVE_LIST["Intrusive Metrics<br/>PESQ, NB_PESQ, STOI<br/>SISDR, BSSEval, SNR<br/>SSNR, FWSEGSNR, LSD<br/>MCD, LLR, CSIG<br/>CBAK, COVL"]
        NON_INTRUSIVE_LIST["Non-Intrusive Metrics<br/>DNSMOS, SRMR<br/>NISQA, DISTILL_MOS"]
    end
    
    SPEECHSCORE_FUNC --> SCORE_CLS
    SCORE_CLS --> IF_SRMR
    SCORE_CLS --> IF_PESQ
    SCORE_CLS --> IF_STOI
    SCORE_CLS --> IF_OTHERS
    
    IF_SRMR --> ADD_SRMR
    IF_PESQ --> ADD_PESQ
    IF_STOI --> ADD_STOI
    IF_OTHERS --> ADD_OTHERS
    
    ADD_SRMR --> INTRUSIVE_LIST
    ADD_PESQ --> INTRUSIVE_LIST
    ADD_STOI --> INTRUSIVE_LIST
    ADD_OTHERS --> NON_INTRUSIVE_LIST
```

### Metric Categories

| Category | Count | Metrics | Reference Required |
|----------|-------|---------|-------------------|
| **Intrusive** | 12 | PESQ, NB_PESQ, STOI, SISDR, BSSEval, SNR, SSNR, FWSEGSNR, LSD, MCD, LLR, CSIG, CBAK, COVL | Yes |
| **Non-Intrusive** | 4 | DNSMOS, SRMR, NISQA, DISTILL_MOS | No |

Sources: [speechscore/speechscore.py:176-216](), [speechscore/README.md:14-31]()

## Audio Data Management

SpeechScore implements robust audio handling capabilities supporting multiple input formats and processing scenarios.

**Audio Data Flow**
```mermaid
graph LR
    subgraph "Input Formats"
        WAV_FILES["WAV Files"]
        FLAC_FILES["FLAC Files"] 
        DIRECTORIES["Audio Directories"]
        NUMPY_ARRAYS["NumPy Arrays"]
    end
    
    subgraph "File Discovery"
        LIBROSA_FIND["librosa.util.find_files()"]
        EXT_WAV["ext='wav'"]
        EXT_FLAC["ext='flac'"]
        FILE_LIST["Audio File List"]
    end
    
    subgraph "Audio Loading"
        SOUNDFILE_READ["soundfile.read()"]
        ALWAYS_2D["always_2d=True"]
        CHANNEL_PROC["Channel Processing<br/>Multi → Mono"]
        RATE_PROC["Sample Rate Processing"]
    end
    
    subgraph "Synchronization"
        RATE_COMPARISON["Rate Comparison<br/>Test vs Reference"]
        MIN_RATE["rate = min(rate_test, rate_ref)"]
        RESAMPY_RESAMPLE["resampy.resample()"]
        LENGTH_ALIGN["Length Alignment<br/>Zero Padding"]
    end
    
    WAV_FILES --> LIBROSA_FIND
    FLAC_FILES --> LIBROSA_FIND
    DIRECTORIES --> LIBROSA_FIND
    
    LIBROSA_FIND --> EXT_WAV
    LIBROSA_FIND --> EXT_FLAC
    EXT_WAV --> FILE_LIST
    EXT_FLAC --> FILE_LIST
    
    FILE_LIST --> SOUNDFILE_READ
    SOUNDFILE_READ --> ALWAYS_2D
    ALWAYS_2D --> CHANNEL_PROC
    CHANNEL_PROC --> RATE_PROC
    
    RATE_PROC --> RATE_COMPARISON
    RATE_COMPARISON --> MIN_RATE
    MIN_RATE --> RESAMPY_RESAMPLE
    RESAMPY_RESAMPLE --> LENGTH_ALIGN
```

### Data Structure Format

The processed audio data follows a standardized format:

```python
data = {
    'audio': [audio_test, audio_ref],  # List of 1D numpy arrays
    'rate': int                        # Common sampling rate
}
```

Sources: [speechscore/speechscore.py:88-111](), [speechscore/speechscore.py:113-154]()

## Windowing and Temporal Processing

SpeechScore supports temporal windowing for long audio analysis, enabling frame-based metric computation with configurable window parameters.

**Windowing Implementation**
```mermaid
graph TB
    subgraph "Window Configuration"
        WINDOW_PARAM["window: float (seconds)"]
        SCORE_RATE_PARAM["score_rate: int"]
        WINDOW_SAMPLES["window * score_rate"]
    end
    
    subgraph "Framing Logic"
        FRAMING_CLASS["museval.metrics.Framing"]
        NWIN["framer.nwin"]
        FRAME_LOOP["for (t, win) in framer"]
    end
    
    subgraph "Per-Frame Processing"
        AUDIO_SLICE["audio[win] for audio in audios"]
        WINDOWED_SCORING_CALL["windowed_scoring()"]
        RESULT_T["result[t] = result_t"]
    end
    
    subgraph "Rate Processing"
        RATE_CHECK["score_rate != data['rate']"]
        RESAMPY_CALL["resampy.resample()"]
        AUDIO_UPDATE["audios[index] = audio"]
    end
    
    WINDOW_PARAM --> WINDOW_SAMPLES
    SCORE_RATE_PARAM --> WINDOW_SAMPLES
    WINDOW_SAMPLES --> FRAMING_CLASS
    FRAMING_CLASS --> NWIN
    NWIN --> FRAME_LOOP
    
    FRAME_LOOP --> AUDIO_SLICE
    AUDIO_SLICE --> WINDOWED_SCORING_CALL
    WINDOWED_SCORING_CALL --> RESULT_T
    
    SCORE_RATE_PARAM --> RATE_CHECK
    RATE_CHECK --> RESAMPY_CALL
    RESAMPY_CALL --> AUDIO_UPDATE
```

Sources: [speechscore/basis.py:14-44](), [speechscore/basis.py:35-43]()

## Result Aggregation System

The system implements a recursive mean computation algorithm for handling nested metric results and batch processing scenarios.

**Mean Computation Algorithm**
```mermaid
graph LR
    subgraph "Input Processing"
        RESULTS_INPUT["*results"]
        FIRST_DICT["results[0]"]
        KEY_ITERATION["for key in results[0]"]
    end
    
    subgraph "Type Detection"
        VALUE_CHECK["isinstance(results[0][key], dict)"]
        NESTED_BRANCH["Nested Dictionary"]
        SCALAR_BRANCH["Scalar Value"]
    end
    
    subgraph "Nested Processing"
        NESTED_RESULTS["nested_results = [d[key] for d in results]"]
        RECURSIVE_CALL["compute_mean_results(*nested_results)"]
    end
    
    subgraph "Scalar Processing"
        SUM_CALC["sum(d[key] for d in results)"]
        MEAN_CALC["sum / len(results)"]
    end
    
    subgraph "Output Assembly"
        MEAN_RESULT["mean_result[key]"]
        RETURN_DICT["return mean_result"]
    end
    
    RESULTS_INPUT --> FIRST_DICT
    FIRST_DICT --> KEY_ITERATION
    KEY_ITERATION --> VALUE_CHECK
    
    VALUE_CHECK --> NESTED_BRANCH
    VALUE_CHECK --> SCALAR_BRANCH
    
    NESTED_BRANCH --> NESTED_RESULTS
    NESTED_RESULTS --> RECURSIVE_CALL
    RECURSIVE_CALL --> MEAN_RESULT
    
    SCALAR_BRANCH --> SUM_CALC
    SUM_CALC --> MEAN_CALC
    MEAN_CALC --> MEAN_RESULT
    
    MEAN_RESULT --> RETURN_DICT
```

Sources: [speechscore/speechscore.py:25-38](), [speechscore/speechscore.py:82-84]()

---

# Page: Speech Quality Metrics

# Speech Quality Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/samples/path_to_input_wavs/speech2.pkf](clearvoice/samples/path_to_input_wavs/speech2.pkf)
- [speechscore/README.md](speechscore/README.md)
- [speechscore/scores/nisqa/NISQA_lib.py](speechscore/scores/nisqa/NISQA_lib.py)
- [speechscore/scores/nisqa/cal_nisqa.py](speechscore/scores/nisqa/cal_nisqa.py)
- [speechscore/scores/nisqa/nisqa.py](speechscore/scores/nisqa/nisqa.py)
- [speechscore/scores/nisqa/weights/LICENSE_model_weights](speechscore/scores/nisqa/weights/LICENSE_model_weights)
- [speechscore/scores/nisqa/weights/nisqa.tar](speechscore/scores/nisqa/weights/nisqa.tar)
- [speechscore/scores/nisqa/weights/nisqa_mos_only.tar](speechscore/scores/nisqa/weights/nisqa_mos_only.tar)
- [speechscore/scores/nisqa/weights/nisqa_tts.tar](speechscore/scores/nisqa/weights/nisqa_tts.tar)

</details>



This document covers the comprehensive collection of speech quality assessment metrics available in the SpeechScore evaluation platform. These metrics provide both intrusive (reference-required) and non-intrusive (reference-free) assessment capabilities for evaluating speech processing systems across multiple quality dimensions.

For information about the overall SpeechScore architecture and evaluation pipeline, see [SpeechScore Architecture](#5.1).

## Overview

The SpeechScore platform implements 16+ standardized speech quality metrics spanning traditional signal processing measures to modern deep learning-based assessments. These metrics are categorized into two primary types based on their evaluation methodology.

### Metric Categories

```mermaid
graph TD
    SpeechScore["SpeechScore Platform"]
    
    Intrusive["Intrusive Metrics<br/>(Reference Required)"]
    NonIntrusive["Non-Intrusive Metrics<br/>(No Reference Required)"]
    
    SpeechScore --> Intrusive
    SpeechScore --> NonIntrusive
    
    subgraph "Intrusive Implementations"
        PESQ["PESQ/NB_PESQ<br/>Perceptual Quality"]
        STOI["STOI<br/>Intelligibility"]
        SISDR["SI-SDR<br/>Signal Distortion"]
        BSSEval["BSSEval<br/>Source Separation"]
        SNR_Group["SNR/SSNR/FWSEGSNR<br/>Signal-to-Noise"]
        Spectral["LSD/MCD/LLR<br/>Spectral Distance"]
        Composite["CBAK/COVL/CSIG<br/>Composite Measures"]
    end
    
    subgraph "Non-Intrusive Implementations"
        DNSMOS["DNSMOS<br/>Deep Learning MOS"]
        SRMR["SRMR<br/>Reverberation Assessment"]
        NISQA["NISQA<br/>Multi-dimensional Quality"]
        DISTILL["DISTILL_MOS<br/>Wav2Vec2 Based"]
    end
    
    Intrusive --> PESQ
    Intrusive --> STOI
    Intrusive --> SISDR
    Intrusive --> BSSEval
    Intrusive --> SNR_Group
    Intrusive --> Spectral
    Intrusive --> Composite
    
    NonIntrusive --> DNSMOS
    NonIntrusive --> SRMR
    NonIntrusive --> NISQA
    NonIntrusive --> DISTILL
```

Sources: [speechscore/README.md:14-31]()

## Metric Implementation Architecture

The speech quality metrics follow a consistent implementation pattern built around the `ScoreBasis` abstract base class, ensuring uniform interfaces across all assessment methods.

### Base Class Structure

```mermaid
graph TB
    ScoreBasis["ScoreBasis<br/>Abstract Base Class"]
    
    subgraph "Core Properties"
        intrusive["intrusive: bool"]
        score_rate["score_rate: int"]
        name["name: str"]
    end
    
    subgraph "Core Methods"
        windowed_scoring["windowed_scoring()"]
        call_method["__call__()"]
    end
    
    ScoreBasis --> intrusive
    ScoreBasis --> score_rate
    ScoreBasis --> name
    ScoreBasis --> windowed_scoring
    ScoreBasis --> call_method
    
    subgraph "Concrete Implementations"
        NISQA_impl["NISQA"]
        PESQ_impl["PESQ"]
        STOI_impl["STOI"]
        DNSMOS_impl["DNSMOS"]
        Other_impl["..."]
    end
    
    ScoreBasis --> NISQA_impl
    ScoreBasis --> PESQ_impl
    ScoreBasis --> STOI_impl
    ScoreBasis --> DNSMOS_impl
    ScoreBasis --> Other_impl
```

Sources: [speechscore/scores/nisqa/nisqa.py:1-15]()

### NISQA Implementation Example

The NISQA metric demonstrates the typical implementation pattern for non-intrusive deep learning-based metrics:

```mermaid
graph LR
    subgraph "NISQA Module Structure"
        nisqa_py["scores/nisqa/nisqa.py<br/>NISQA Class"]
        cal_nisqa["scores/nisqa/cal_nisqa.py<br/>Calculation Functions"]
        NISQA_lib["scores/nisqa/NISQA_lib.py<br/>Model Definitions"]
        weights["scores/nisqa/weights/<br/>Model Weights"]
    end
    
    subgraph "Key Functions"
        load_nisqa_model["load_nisqa_model()"]
        cal_NISQA["cal_NISQA()"]
        NISQA_class["NISQA()"]
        NISQA_DIM["NISQA_DIM()"]
    end
    
    subgraph "Model Components"
        Framewise["Framewise CNN"]
        TimeDependency["TimeDependency Layers"]
        Pooling["Pooling Mechanisms"]
    end
    
    nisqa_py --> NISQA_class
    cal_nisqa --> load_nisqa_model
    cal_nisqa --> cal_NISQA
    NISQA_lib --> NISQA_DIM
    NISQA_lib --> Framewise
    NISQA_lib --> TimeDependency
    NISQA_lib --> Pooling
    
    weights --> load_nisqa_model
```

Sources: [speechscore/scores/nisqa/nisqa.py:4-15](), [speechscore/scores/nisqa/cal_nisqa.py:12-101](), [speechscore/scores/nisqa/NISQA_lib.py:29-143]()

## Intrusive Metrics

Intrusive metrics require both degraded and reference audio signals for quality assessment. These metrics compare the processed audio against a clean reference to quantify specific aspects of degradation.

### Signal-to-Noise Ratio Family

| Metric | Full Name | Purpose | Score Range |
|--------|-----------|---------|-------------|
| `SNR` | Signal-to-Noise Ratio | Basic signal clarity measurement | -∞ to +∞ dB |
| `SSNR` | Segmental Signal-to-Noise Ratio | Frame-based SNR analysis | -∞ to +∞ dB |
| `FWSEGSNR` | Frequency-Weighted Segmental SNR | Dereverberation evaluation | -∞ to +∞ dB |

### Perceptual Quality Metrics

| Metric | Full Name | Purpose | Score Range |
|--------|-----------|---------|-------------|
| `PESQ` | Perceptual Evaluation of Speech Quality | ITU-T P.862 standard quality | 1.0 to 4.5 |
| `NB_PESQ` | Narrowband PESQ | Narrowband codec evaluation | 1.0 to 4.5 |
| `STOI` | Short-Time Objective Intelligibility | Speech intelligibility prediction | 0.0 to 1.0 |

### Spectral Distance Metrics

| Metric | Full Name | Purpose | Score Range |
|--------|-----------|---------|-------------|
| `LSD` | Log-Spectral Distance | Spectral difference measurement | 0.0 to +∞ |
| `MCD` | Mel-Cepstral Distortion | Mel-cepstral coefficient differences | 0.0 to +∞ |
| `LLR` | Log Likelihood Ratio | Short-term spectral matching | 0.0 to +∞ |

### Source Separation Metrics

| Metric | Components | Purpose |
|--------|------------|---------|
| `BSSEval` | ISR, SAR, SDR | Source separation evaluation |
| `SISDR` | Scale-Invariant SDR | Scale-invariant distortion measurement |

Sources: [speechscore/README.md:16-30]()

## Non-Intrusive Metrics

Non-intrusive metrics evaluate speech quality without requiring reference audio, making them suitable for real-time applications and scenarios where clean references are unavailable.

### Deep Learning-Based Assessment

#### DNSMOS Metric
The DNSMOS (Deep Noise Suppression Mean Opinion Score) provides multi-dimensional quality assessment based on ITU-T Rec. P.808 standards:

- **SIG**: Speech signal quality
- **BAK**: Background noise quality  
- **OVRL**: Overall quality
- **P808_MOS**: Standard MOS prediction

#### NISQA Metric System
NISQA offers comprehensive quality assessment with multiple model variants:

```mermaid
graph TB
    subgraph "NISQA Model Variants"
        NISQA_base["NISQA<br/>Basic MOS Prediction"]
        NISQA_DIM["NISQA_DIM<br/>Multi-dimensional Assessment"]
        NISQA_TTS["NISQA_TTS<br/>Text-to-Speech Optimized"]
    end
    
    subgraph "NISQA Dimensions"
        mos_pred["mos_pred<br/>Overall Quality"]
        noi_pred["noi_pred<br/>Noisiness"]
        col_pred["col_pred<br/>Coloration"]
        dis_pred["dis_pred<br/>Discontinuity"]
        loud_pred["loud_pred<br/>Loudness"]
    end
    
    NISQA_DIM --> mos_pred
    NISQA_DIM --> noi_pred
    NISQA_DIM --> col_pred
    NISQA_DIM --> dis_pred
    NISQA_DIM --> loud_pred
```

#### DISTILL_MOS
A compact speech quality model derived from wav2vec2.0 XLS-R embeddings through knowledge distillation, providing efficient quality assessment.

### Traditional Signal Processing

#### SRMR (Speech-to-Reverberation Modulation Energy Ratio)
Evaluates reverberation impact on speech quality by analyzing modulation energy patterns, providing assessment without requiring clean references.

Sources: [speechscore/README.md:18-31](), [speechscore/scores/nisqa/cal_nisqa.py:155-158]()

## Usage Patterns and Integration

### Metric Selection Strategy

```mermaid
graph TD
    AudioInput["Audio Input"]
    
    HasReference{"Reference<br/>Available?"}
    AudioInput --> HasReference
    
    IntrusiveMetrics["Intrusive Metrics<br/>PESQ, STOI, SI-SDR<br/>BSSEval, Spectral"]
    NonIntrusiveMetrics["Non-Intrusive Metrics<br/>DNSMOS, NISQA<br/>SRMR, DISTILL_MOS"]
    
    HasReference -->|Yes| IntrusiveMetrics
    HasReference -->|No| NonIntrusiveMetrics
    
    TaskSpecific{"Task-Specific<br/>Requirements?"}
    IntrusiveMetrics --> TaskSpecific
    NonIntrusiveMetrics --> TaskSpecific
    
    Enhancement["Speech Enhancement<br/>PESQ, STOI, DNSMOS"]
    Separation["Source Separation<br/>BSSEval, SI-SDR"]
    TTS["Text-to-Speech<br/>NISQA_TTS, MCD"]
    General["General Quality<br/>NISQA, PESQ"]
    
    TaskSpecific --> Enhancement
    TaskSpecific --> Separation
    TaskSpecific --> TTS
    TaskSpecific --> General
```

### Implementation Interface

All metrics implement a consistent calling interface through the `SpeechScore` factory class:

```python
# Example usage pattern from README
mySpeechScore = SpeechScore([
    'SRMR', 'PESQ', 'NB_PESQ', 'STOI', 'SISDR', 
    'FWSEGSNR', 'LSD', 'BSSEval', 'DNSMOS', 
    'SNR', 'SSNR', 'LLR', 'CSIG', 'CBAK', 
    'COVL', 'MCD', 'NISQA', 'DISTILL_MOS'
])

scores = mySpeechScore(
    test_path='audio.wav', 
    reference_path='clean.wav',  # None for non-intrusive
    window=None, 
    score_rate=16000, 
    return_mean=False
)
```

Sources: [speechscore/README.md:74-91]()

### Windowing and Aggregation

The metrics support flexible windowing strategies for long audio analysis:

- **Windowed Processing**: Segments long audio into manageable chunks
- **Score Aggregation**: Combines per-segment scores into overall assessments  
- **Sampling Rate Handling**: Automatic resampling to metric-specific requirements
- **Batch Processing**: Efficient evaluation of multiple audio files

Sources: [speechscore/README.md:84-102]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/__init__.py](clearvoice/clearvoice/__init__.py)
- [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml](clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml)
- [clearvoice/clearvoice/models/frcrn_se/frcrn.py](clearvoice/clearvoice/models/frcrn_se/frcrn.py)
- [clearvoice/samples/speech2_short.wav](clearvoice/samples/speech2_short.wav)
- [train/target_speaker_extraction/networks.py](train/target_speaker_extraction/networks.py)

</details>



This document provides a comprehensive overview of the neural network architectures used throughout ClearerVoice-Studio. It covers the model families, their implementation patterns, and how they integrate into the unified inference and training platforms.

For detailed information about core speech processing models like FRCRN and MossFormer2, see [Core Speech Processing Models](#6.1). For specialized target speaker extraction architectures, see [Target Speaker Extraction Models](#6.2). For audio processing components like STFT implementations, see [Audio Processing Components](#6.3).

## Model Architecture Overview

ClearerVoice-Studio implements a hierarchical model architecture system supporting four main speech processing tasks: speech enhancement, speech separation, speech super-resolution, and target speaker extraction. The system uses a wrapper-based design pattern that allows unified access to diverse model architectures through common interfaces.

### Model Taxonomy

```mermaid
graph TB
    subgraph "ClearerVoice-Studio Model Architectures"
        CORE["Core Models"]
        TSE["Target Speaker Extraction"]
        AUDIO["Audio Processing"]
    end
    
    subgraph "Core Speech Models"
        FRCRN["FRCRN Family"]
        MOSS["MossFormer2 Family"]
        GAN["MossFormerGAN"]
    end
    
    subgraph "FRCRN Variants"
        FRCRN_16K["FRCRN_SE_16K"]
        DCCRN["DCCRN"]
        WRAPPER_SA["FRCRN_Wrapper_StandAlone"]
    end
    
    subgraph "MossFormer2 Variants"
        MOSS_SE["MossFormer2_SE_48K"]
        MOSS_SS["MossFormer2_SS_16K"]
        MOSS_SR["MossFormer2_SR_48K"]
    end
    
    subgraph "TSE Architectures"
        AV_MOSS["av_mossformer2"]
        AV_CONV["av_convtasnet"]
        AV_DPRNN["av_dprnn"]
        AV_GRID["av_tfgridnet"]
        SPEX["SpEx-plus"]
        SEG["seg"]
        NEURO["neuroheed"]
    end
    
    CORE --> FRCRN
    CORE --> MOSS
    CORE --> GAN
    
    FRCRN --> FRCRN_16K
    FRCRN --> DCCRN
    FRCRN --> WRAPPER_SA
    
    MOSS --> MOSS_SE
    MOSS --> MOSS_SS
    MOSS --> MOSS_SR
    
    TSE --> AV_MOSS
    TSE --> AV_CONV
    TSE --> AV_DPRNN
    TSE --> AV_GRID
    TSE --> SPEX
    TSE --> SEG
    TSE --> NEURO
```

**Sources:** [clearvoice/clearvoice/__init__.py:28-32](), [train/target_speaker_extraction/networks.py:14-44]()

## FRCRN Model Architecture

The FRCRN (Frequency Recurrent Convolutional Recurrent Network) family forms the foundation for 16kHz speech enhancement. Built upon the DCCRN architecture, FRCRN uses an enhanced UNet design with complex number processing.

### FRCRN Component Structure

```mermaid
graph TB
    subgraph "FRCRN_SE_16K"
        INPUT["Audio Input"]
        DCCRN_MODEL["DCCRN"]
        OUTPUT["Enhanced Audio"]
    end
    
    subgraph "DCCRN Architecture"
        STFT["ConvSTFT"]
        UNET1["UNet (Primary)"]
        UNET2["UNet (Secondary)"]
        ISTFT["ConviSTFT"]
        MASK["apply_mask"]
    end
    
    subgraph "Processing Flow"
        COMPLEX["Complex Spectrogram"]
        SPLIT["Real/Imaginary Split"]
        MASK1["cmp_mask1 (tanh)"]
        MASK2["cmp_mask2 (combined)"]
        APPLY["Mask Application"]
    end
    
    INPUT --> DCCRN_MODEL
    DCCRN_MODEL --> OUTPUT
    
    DCCRN_MODEL --> STFT
    STFT --> COMPLEX
    COMPLEX --> SPLIT
    SPLIT --> UNET1
    UNET1 --> MASK1
    MASK1 --> UNET2
    UNET2 --> MASK2
    MASK2 --> APPLY
    APPLY --> ISTFT
    ISTFT --> OUTPUT
```

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:88-289]()

The `DCCRN` class implements the core architecture with the following key components:

| Component | Class/Method | Purpose |
|-----------|--------------|---------|
| STFT Transform | `ConvSTFT` | Convert time-domain to frequency-domain |
| Primary UNet | `self.unet` | First-stage mask estimation |
| Secondary UNet | `self.unet2` | Refined mask estimation |
| Mask Application | `apply_mask()` | Complex multiplication for enhancement |
| Inverse STFT | `ConviSTFT` | Convert back to time-domain |

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:117-123](), [clearvoice/clearvoice/models/frcrn_se/frcrn.py:240-263]()

## Target Speaker Extraction Network Wrapper

The TSE system uses a sophisticated wrapper pattern that dynamically loads different backbone architectures based on configuration. The `network_wrapper` class serves as the central orchestrator for all TSE models.

### TSE Architecture Selection Pattern

```mermaid
graph TD
    subgraph "network_wrapper"
        INIT["__init__(args)"]
        BACKBONE["args.network_audio.backbone"]
        FORWARD["forward(mixture, ref)"]
    end
    
    subgraph "Audio-Only Models"
        SEG_MODEL["seg"]
        NEURO_MODEL["neuroheed"] 
        SPEX_MODEL["SpEx_plus"]
    end
    
    subgraph "Audio-Visual Models"
        AV_CONV["av_convtasnet"]
        AV_DPRNN["av_dprnn"]
        AV_GRID["av_tfgridnet"]
        AV_MOSS["av_mossformer2"]
        AV_ISAM["av_tfgridnet_isam"]
    end
    
    subgraph "Visual Frontend"
        REF_ENCODER["ref_encoder"]
        RESNET["resnet18"]
        BLAZE["blazenet64"]
    end
    
    INIT --> BACKBONE
    BACKBONE --> SEG_MODEL
    BACKBONE --> NEURO_MODEL  
    BACKBONE --> SPEX_MODEL
    BACKBONE --> AV_CONV
    BACKBONE --> AV_DPRNN
    BACKBONE --> AV_GRID
    BACKBONE --> AV_MOSS
    BACKBONE --> AV_ISAM
    
    AV_CONV --> REF_ENCODER
    AV_DPRNN --> REF_ENCODER
    AV_GRID --> REF_ENCODER
    AV_MOSS --> REF_ENCODER
    AV_ISAM --> REF_ENCODER
    
    REF_ENCODER --> RESNET
    REF_ENCODER --> BLAZE
```

**Sources:** [train/target_speaker_extraction/networks.py:8-57]()

The wrapper implements different forward pass logic based on the selected backbone:

| Backbone Type | Input Processing | Reference Encoding |
|---------------|------------------|-------------------|
| `seg`, `neuroheed` | Direct audio processing | Gesture/neural steering |
| `SpEx_plus` | Multi-output prediction | Speaker embedding |
| Audio-Visual models | Visual reference encoding | Lip feature extraction |

**Sources:** [train/target_speaker_extraction/networks.py:59-89]()

## Model Instantiation and Configuration

The system uses a unified configuration approach where model parameters are specified through YAML files and instantiated through wrapper classes. This design allows consistent parameter management across different model architectures.

### Configuration Structure Example

The `MossFormer2_SS_16K` configuration demonstrates the standard parameter structure:

```yaml
network: "MossFormer2_SS_16K"
sampling_rate: 16000
num_spks: 2
encoder_kernel_size: 16
encoder_embedding_dim: 512
mossformer_sequence_dim: 512
num_mossformer_layer: 24
```

**Sources:** [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml:6-21]()

### ClearVoice Model Loading Pattern

```mermaid
graph LR
    subgraph "ClearVoice Class"
        INIT["__init__(task, model_names)"]
        WRAPPER["network_wrapper()"]
        MODELS["self.models[]"]
    end
    
    subgraph "Supported Models"
        FRCRN_SE["FRCRN_SE_16K"]
        MOSS_SE["MossFormer2_SE_48K"] 
        MOSS_GAN["MossFormerGAN_SE_16K"]
        MOSS_SS["MossFormer2_SS_16K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Processing Modes"
        IO_MODE["call_io_mode()"]
        T2T_MODE["call_t2t_mode()"]
        DECODE["decode_data()"]
        PROCESS["process()"]
    end
    
    INIT --> WRAPPER
    WRAPPER --> FRCRN_SE
    WRAPPER --> MOSS_SE
    WRAPPER --> MOSS_GAN
    WRAPPER --> MOSS_SS
    WRAPPER --> AV_TSE
    
    MODELS --> IO_MODE
    MODELS --> T2T_MODE
    T2T_MODE --> DECODE
    IO_MODE --> PROCESS
```

**Sources:** [clearvoice/clearvoice/__init__.py:16-43](), [clearvoice/clearvoice/__init__.py:52-72]()

## Model Parameter Management

The FRCRN architecture demonstrates a sophisticated parameter management approach that separates weights and biases for different optimization strategies:

```python
def get_params(self, weight_decay=0.0):
    weights, biases = [], []
    for name, param in self.named_parameters():
        if 'bias' in name:
            biases += [param]
        else:
            weights += [param]
    return [{'params': weights, 'weight_decay': weight_decay},
            {'params': biases, 'weight_decay': 0.0}]
```

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:265-288]()

This pattern allows for differential regularization strategies where bias parameters are excluded from L2 regularization, which is a common practice in deep learning optimization.

The model architectures in ClearerVoice-Studio follow consistent design patterns that enable modular development, unified inference, and flexible configuration management across diverse speech processing tasks.

---

# Page: Core Speech Processing Models

# Core Speech Processing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/__init__.py](clearvoice/clearvoice/__init__.py)
- [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml](clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml)
- [clearvoice/clearvoice/models/frcrn_se/frcrn.py](clearvoice/clearvoice/models/frcrn_se/frcrn.py)
- [clearvoice/clearvoice/networks.py](clearvoice/clearvoice/networks.py)
- [clearvoice/clearvoice/utils/bandwidth_sub.py](clearvoice/clearvoice/utils/bandwidth_sub.py)
- [clearvoice/clearvoice/utils/decode_batch.py](clearvoice/clearvoice/utils/decode_batch.py)
- [clearvoice/demo_Numpy2Numpy.py](clearvoice/demo_Numpy2Numpy.py)
- [clearvoice/samples/speech2_short.wav](clearvoice/samples/speech2_short.wav)

</details>



This page documents the neural network architectures and model implementations that form the foundation of ClearerVoice-Studio's speech processing capabilities. These models handle the core computational tasks for speech enhancement, separation, super-resolution, and target speaker extraction.

For information about training these models, see [Training Platform](#4). For evaluation and quality metrics, see [SpeechScore Evaluation Platform](#5). For target speaker extraction specific architectures, see [Target Speaker Extraction Models](#6.2).

## Model Architecture Overview

ClearerVoice-Studio implements several core model families, each optimized for specific tasks and sampling rates:

```mermaid
graph TB
    subgraph "Core Model Families"
        FRCRN["FRCRN<br/>Frequency Recurrent CNN"]
        MOSS2["MossFormer2<br/>Transformer-based Architecture"]
        MOSSGAN["MossFormerGAN<br/>GAN-based Enhancement"]
        AVTSE["AV-MossFormer2<br/>Audio-Visual Processing"]
    end
    
    subgraph "Task Applications"
        SE16["Speech Enhancement<br/>16kHz"]
        SE48["Speech Enhancement<br/>48kHz"]
        SS16["Speech Separation<br/>16kHz"]
        SR48["Speech Super-Resolution<br/>48kHz"]
        TSE16["Target Speaker Extraction<br/>16kHz"]
    end
    
    subgraph "Model Instances"
        FRCRN_SE["FRCRN_SE_16K"]
        MOSS2_SE48["MossFormer2_SE_48K"]
        MOSSGAN_SE["MossFormerGAN_SE_16K"]
        MOSS2_SS["MossFormer2_SS_16K"]
        MOSS2_SR["MossFormer2_SR_48K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    FRCRN --> SE16
    MOSS2 --> SE48
    MOSS2 --> SS16
    MOSS2 --> SR48
    MOSSGAN --> SE16
    AVTSE --> TSE16
    
    SE16 --> FRCRN_SE
    SE16 --> MOSSGAN_SE
    SE48 --> MOSS2_SE48
    SS16 --> MOSS2_SS
    SR48 --> MOSS2_SR
    TSE16 --> AV_TSE
```

Sources: [clearvoice/demo_Numpy2Numpy.py:10-101](), [clearvoice/clearvoice/networks.py:453-641]()

## Model Wrapper Classes

The system uses a hierarchical class structure where each model is wrapped in a task-specific class that inherits from the base `SpeechModel` class:

```mermaid
graph TB
    BASE["SpeechModel<br/>Base Class"]
    
    subgraph "Speech Enhancement Models"
        FRCRN_CLS["CLS_FRCRN_SE_16K"]
        MOSS_SE_CLS["CLS_MossFormer2_SE_48K"]
        MOSSGAN_CLS["CLS_MossFormerGAN_SE_16K"]
    end
    
    subgraph "Speech Separation Models"
        MOSS_SS_CLS["CLS_MossFormer2_SS_16K"]
    end
    
    subgraph "Speech Super-Resolution Models"
        MOSS_SR_CLS["CLS_MossFormer2_SR_48K"]
    end
    
    subgraph "Target Speaker Extraction Models"
        AV_TSE_CLS["CLS_AV_MossFormer2_TSE_16K"]
    end
    
    BASE --> FRCRN_CLS
    BASE --> MOSS_SE_CLS
    BASE --> MOSSGAN_CLS
    BASE --> MOSS_SS_CLS
    BASE --> MOSS_SR_CLS
    BASE --> AV_TSE_CLS
    
    FRCRN_CLS --> FRCRN_IMPL["FRCRN_SE_16K"]
    MOSS_SE_CLS --> MOSS_SE_IMPL["MossFormer2_SE_48K"]
    MOSSGAN_CLS --> MOSSGAN_IMPL["MossFormerGAN_SE_16K"]
    MOSS_SS_CLS --> MOSS_SS_IMPL["MossFormer2_SS_16K"]
    MOSS_SR_CLS --> MOSS_SR_IMPL["MossFormer2_SR_48K + Vocoder"]
    AV_TSE_CLS --> AV_TSE_IMPL["AV_MossFormer2_TSE_16K"]
```

Sources: [clearvoice/clearvoice/networks.py:31-641]()

## Model Initialization and Loading

### Base SpeechModel Class

The `SpeechModel` class provides common functionality for device management, model loading, and checkpoint handling:

| Feature | Implementation | Location |
|---------|---------------|----------|
| Device Selection | Automatic GPU/CPU detection with memory optimization | [clearvoice/clearvoice/networks.py:55-82]() |
| Model Download | HuggingFace Hub integration for automatic model retrieval | [clearvoice/clearvoice/networks.py:112-123]() |
| Checkpoint Loading | Flexible state dict loading with key mapping | [clearvoice/clearvoice/networks.py:124-183]() |
| GPU Memory Management | Free GPU detection using nvidia-smi | [clearvoice/clearvoice/networks.py:83-110]() |

### Model-Specific Initialization

Each model wrapper follows a consistent initialization pattern:

1. **Import model architecture** from specific module
2. **Initialize model instance** with configuration parameters  
3. **Load pre-trained checkpoint** using inherited loading mechanism
4. **Move to appropriate device** (GPU/CPU)
5. **Set evaluation mode** for inference

Sources: [clearvoice/clearvoice/networks.py:453-641]()

## Inference Pipeline

The inference pipeline routes audio processing through model-specific decoders based on the network type:

```mermaid
graph LR
    INPUT["Audio Input<br/>torch.Tensor"]
    ROUTER["decode_one_audio_batch<br/>Network Router"]
    
    subgraph "Model-Specific Decoders"
        FRCRN_DEC["decode_one_audio_frcrn_se_16k"]
        MOSS_SE_DEC["decode_one_audio_mossformer2_se_48k"]
        MOSSGAN_DEC["decode_one_audio_mossformergan_se_16k"]
        MOSS_SS_DEC["decode_one_audio_mossformer2_ss_16k"]
        MOSS_SR_DEC["decode_one_audio_mossformer2_sr_48k"]
        AV_TSE_DEC["decode_one_audio_AV_MossFormer2_TSE_16K"]
    end
    
    OUTPUT["Processed Audio<br/>numpy.ndarray"]
    
    INPUT --> ROUTER
    ROUTER --> FRCRN_DEC
    ROUTER --> MOSS_SE_DEC
    ROUTER --> MOSSGAN_DEC
    ROUTER --> MOSS_SS_DEC
    ROUTER --> MOSS_SR_DEC
    ROUTER --> AV_TSE_DEC
    
    FRCRN_DEC --> OUTPUT
    MOSS_SE_DEC --> OUTPUT
    MOSSGAN_DEC --> OUTPUT
    MOSS_SS_DEC --> OUTPUT
    MOSS_SR_DEC --> OUTPUT
    AV_TSE_DEC --> OUTPUT
```

Sources: [clearvoice/clearvoice/utils/decode_batch.py:22-51]()

## FRCRN Architecture

### FRCRN_SE_16K Model

The FRCRN (Frequency Recurrent Convolutional Neural Network) model is built on the DCCRN architecture with enhancements:

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| **ConvSTFT/ConviSTFT** | Learnable STFT/iSTFT transforms | [clearvoice/clearvoice/models/frcrn_se/frcrn.py:118-119]() |
| **Dual UNet** | Complex mask estimation | [clearvoice/clearvoice/models/frcrn_se/frcrn.py:122-123]() |
| **Complex Processing** | Real/imaginary component handling | [clearvoice/clearvoice/models/frcrn_se/frcrn.py:141-147]() |
| **Mask Application** | Complex multiplication for spectral enhancement | [clearvoice/clearvoice/models/frcrn_se/frcrn.py:240-263]() |

### FRCRN Processing Flow

```mermaid
graph TB
    AUDIO["Input Audio<br/>Waveform"]
    STFT["ConvSTFT<br/>Complex Spectrogram"]
    SPLIT["Split Real/Imaginary<br/>Components"]
    UNET1["First UNet<br/>Initial Mask Estimation"]
    UNET2["Second UNet<br/>Refined Mask Estimation"]
    MASK["Complex Mask<br/>Application"]
    ISTFT["ConviSTFT<br/>Waveform Reconstruction"]
    OUTPUT["Enhanced Audio<br/>Waveform"]
    
    AUDIO --> STFT
    STFT --> SPLIT
    SPLIT --> UNET1
    UNET1 --> UNET2
    UNET2 --> MASK
    MASK --> ISTFT
    ISTFT --> OUTPUT
```

Sources: [clearvoice/clearvoice/models/frcrn_se/frcrn.py:125-200]()

## MossFormer2 Architecture Family

### MossFormer2_SE_48K Processing

The MossFormer2 speech enhancement model processes audio through filter bank features:

1. **Audio Normalization**: Scale to `MAX_WAV_VALUE` for processing
2. **Filter Bank Computation**: Extract mel-scale features using `compute_fbank`
3. **Delta Feature Calculation**: Compute first and second-order deltas
4. **Feature Concatenation**: Combine original + delta + delta-delta features
5. **Transformer Processing**: Apply MossFormer2 architecture
6. **Mask Prediction**: Generate spectral mask for enhancement
7. **Spectral Masking**: Apply mask to STFT representation
8. **Audio Reconstruction**: Convert back to time domain using iSTFT

Sources: [clearvoice/clearvoice/utils/decode_batch.py:315-479]()

### MossFormer2_SR_48K Two-Stage Architecture

The super-resolution model uses a two-stage approach:

| Stage | Component | Purpose |
|-------|-----------|---------|
| **Stage 1** | MossFormer2 Transformer | Feature enhancement and upsampling |
| **Stage 2** | HiFiGAN Vocoder | High-quality waveform generation |
| **Post-processing** | Bandwidth Substitution | Frequency range optimization |

The model processes mel spectrograms through the transformer, then uses a vocoder for final waveform generation, followed by bandwidth substitution to optimize frequency content.

Sources: [clearvoice/clearvoice/utils/decode_batch.py:488-594](), [clearvoice/clearvoice/utils/bandwidth_sub.py:85-94]()

## Segmented Processing

### Long Audio Handling

All models support segmented processing for long audio sequences to manage memory usage:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `one_time_decode_length` | 2-20 seconds | Maximum length for single-pass processing |
| `decode_window` | 2-4 seconds | Processing window size for segmentation |
| `stride` | 75% of window | Overlap between segments |
| `give_up_length` | 25% of stride | Edge artifact removal |

### Overlap-Add Processing

```mermaid
graph TB
    LONG_AUDIO["Long Audio Input<br/>>20 seconds"]
    CHECK["Length Check<br/>decode_do_segment"]
    SEGMENT["Segment Audio<br/>with Overlap"]
    
    subgraph "Sliding Window Processing"
        WIN1["Window 1<br/>0-4s"]
        WIN2["Window 2<br/>3-7s"]
        WIN3["Window 3<br/>6-10s"]
        WINN["Window N<br/>..."]
    end
    
    PROCESS["Model Processing<br/>Per Window"]
    OVERLAP_ADD["Overlap-Add<br/>Reconstruction"]
    OUTPUT_LONG["Processed Audio<br/>Full Length"]
    
    LONG_AUDIO --> CHECK
    CHECK --> SEGMENT
    SEGMENT --> WIN1
    SEGMENT --> WIN2
    SEGMENT --> WIN3
    SEGMENT --> WINN
    
    WIN1 --> PROCESS
    WIN2 --> PROCESS
    WIN3 --> PROCESS
    WINN --> PROCESS
    
    PROCESS --> OVERLAP_ADD
    OVERLAP_ADD --> OUTPUT_LONG
```

Sources: [clearvoice/clearvoice/utils/decode_batch.py:69-124](), [clearvoice/clearvoice/utils/decode_batch.py:172-192]()

## Model Configuration

### Network Configuration Mapping

The system uses YAML configuration files to specify model parameters:

| Model | Configuration File | Key Parameters |
|-------|-------------------|----------------|
| `MossFormer2_SS_16K` | [MossFormer2_SS_16K.yaml]() | `num_spks: 2`, `encoder_kernel_size: 16` |
| `FRCRN_SE_16K` | Built-in defaults | `win_len: 640`, `win_inc: 320`, `fft_len: 640` |
| `MossFormer2_SE_48K` | Runtime parameters | `sampling_rate: 48000`, filter bank settings |

### Runtime Parameter Access

Models access configuration through the `args` namespace object, which contains:
- Sampling rate specifications
- Window and FFT parameters  
- Model architecture dimensions
- Processing pipeline settings

Sources: [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml:1-22](), [clearvoice/clearvoice/models/frcrn_se/frcrn.py:62-72]()

---

# Page: Target Speaker Extraction Models

# Target Speaker Extraction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_2spk.yaml](train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_2spk.yaml)
- [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml](train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py)

</details>



This document covers the specialized neural network architectures used for target speaker extraction in ClearerVoice-Studio. Target speaker extraction models separate a specific target speaker from multi-speaker audio mixtures using various conditioning modalities including visual cues, reference speech, and neural embeddings.

For general speech processing model architectures, see [Core Speech Processing Models](#6.1). For training target speaker extraction models, see [Target Speaker Extraction Training](#4.4).

## Architecture Overview

The target speaker extraction system is built around the `av_TFGridNetV3_isam` architecture, which combines audio-visual processing with inter-speaker attention mechanisms for robust speaker separation.

### Core Model: av_TFGridNetV3_isam

```mermaid
graph TB
    subgraph "Input Processing"
        MIX["Mixed Audio Input<br/>[B, T]"]
        VIS["Visual Cues<br/>[B, frames, features]"]
    end
    
    subgraph "Audio Encoder"
        STFT["STFTEncoder<br/>n_fft=256, stride=128"]
        CONV2D["Conv2d<br/>2*n_imics -> emb_dim"]
        NORM["GroupNorm"]
    end
    
    subgraph "Visual Processing"
        RESNET["ResNet18 Backbone<br/>emb_size=256"]
        INTERP["F.interpolate<br/>match temporal dims"]
        REPEAT["repeat_interleave<br/>match frequency dims"]
    end
    
    subgraph "TFGridNetV3 Blocks"
        BLOCK1["GridNetV3Block[0]<br/>intra+inter RNN + self-attention"]
        BLOCK2["GridNetV3Block[1]<br/>+ ISAM module"]
        BLOCKN["GridNetV3Block[n_layers-1]<br/>+ speaker attention"]
    end
    
    subgraph "Audio-Visual Fusion"
        CONCAT["torch.cat<br/>(visual, batch)"]
        AVCONV["av_conv[i]<br/>Linear(emb_dim+256, emb_dim)"]
    end
    
    subgraph "Output Decoder"
        DECONV["ConvTranspose2d<br/>emb_dim -> n_srcs*2"]
        ISTFT["STFTDecoder<br/>complex -> waveform"]
    end
    
    MIX --> STFT
    STFT --> CONV2D
    CONV2D --> NORM
    
    VIS --> RESNET
    RESNET --> INTERP
    INTERP --> REPEAT
    
    NORM --> CONCAT
    REPEAT --> CONCAT
    CONCAT --> AVCONV
    
    AVCONV --> BLOCK1
    BLOCK1 --> BLOCK2
    BLOCK2 --> BLOCKN
    
    BLOCKN --> DECONV
    DECONV --> ISTFT
    
    style BLOCK2 fill:#e1f5fe
    style AVCONV fill:#fff3e0
```

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:36-210]()

### TFGridNetV3 Block Architecture

The core processing block `GridNetV3Block` implements a sophisticated time-frequency processing architecture:

```mermaid
graph TB
    subgraph "Input [B,C,T,F]"
        INPUT["Input Tensor<br/>emb_dim channels"]
    end
    
    subgraph "Intra-Frequency Processing"
        INTRA_NORM["LayerNorm<br/>intra_norm"]
        INTRA_UNFOLD["F.unfold<br/>emb_ks kernel"]
        INTRA_LSTM["Bidirectional LSTM<br/>hidden_channels"]
        INTRA_LINEAR["ConvTranspose1d<br/>or Linear"]
    end
    
    subgraph "Inter-Temporal Processing"
        INTER_NORM["LayerNorm<br/>inter_norm"]
        INTER_UNFOLD["F.unfold<br/>emb_ks kernel"]
        INTER_LSTM["Bidirectional LSTM<br/>hidden_channels"]
        INTER_LINEAR["ConvTranspose1d<br/>or Linear"]
    end
    
    subgraph "Self-Attention"
        CONV_Q["attn_conv_Q<br/>Conv2d(emb_dim, n_head*E)"]
        CONV_K["attn_conv_K<br/>Conv2d(emb_dim, n_head*E)"]
        CONV_V["attn_conv_V<br/>Conv2d(emb_dim, n_head*emb_dim//n_head)"]
        ATTN_MAT["torch.matmul(Q,K)<br/>+ softmax"]
        ATTN_OUT["torch.matmul(attn_mat,V)"]
        CONCAT_PROJ["attn_concat_proj<br/>Conv2d + activation"]
    end
    
    subgraph "ISAM Module"
        SPK_ATT["TransformerEncoder<br/>spk_att (d_model=emb_dim)"]
        SPK_NORM["GroupNorm<br/>spk_norm"]
        DROPOUT_CTRL["spk_att_dropout<br/>probability control"]
    end
    
    INPUT --> INTRA_NORM
    INTRA_NORM --> INTRA_UNFOLD
    INTRA_UNFOLD --> INTRA_LSTM
    INTRA_LSTM --> INTRA_LINEAR
    INTRA_LINEAR --> INTER_NORM
    
    INTER_NORM --> INTER_UNFOLD
    INTER_UNFOLD --> INTER_LSTM
    INTER_LSTM --> INTER_LINEAR
    
    INTER_LINEAR --> CONV_Q
    INTER_LINEAR --> CONV_K
    INTER_LINEAR --> CONV_V
    
    CONV_Q --> ATTN_MAT
    CONV_K --> ATTN_MAT
    ATTN_MAT --> ATTN_OUT
    CONV_V --> ATTN_OUT
    ATTN_OUT --> CONCAT_PROJ
    
    CONCAT_PROJ --> SPK_ATT
    SPK_ATT --> SPK_NORM
    DROPOUT_CTRL --> SPK_ATT
    
    style SPK_ATT fill:#e1f5fe
    style DROPOUT_CTRL fill:#fff3e0
```

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:212-484]()

## Inter-Speaker Attention Module (ISAM)

The ISAM module enables communication between different speaker streams during training and inference, implementing adaptive speaker-specific processing.

### ISAM Processing Logic

| Speaker Configuration | Dropout Probability | Processing Strategy |
|----------------------|---------------------|-------------------|
| 2 speakers | 50% | Full inter-speaker attention or skip |
| 3 speakers | 5% | Full 3-speaker attention |
| 3 speakers | 95% | Random 2-speaker subset attention |

### ISAM Implementation Details

```mermaid
graph LR
    subgraph "Input Reshaping"
        BATCH_IN["Input [B,N,K,S]"]
        RESHAPE1["view(B//spk_seq, spk_seq, N, K, S)"]
        PERMUTE1["permute(0,3,4,1,2)"]
        RESHAPE2["view(B//spk_seq*K*S, spk_seq, N)"]
    end
    
    subgraph "Attention Processing"
        CHUNK["chunk_size=40000<br/>memory optimization"]
        TRANSFORMER["TransformerEncoder<br/>d_model=emb_dim, nhead=1"]
        SUBSET["Random speaker subset<br/>for 3-speaker case"]
    end
    
    subgraph "Output Reconstruction"
        RESHAPE3["view(B//spk_seq, K, S, spk_seq, N)"]
        PERMUTE2["permute(0,3,4,1,2)"]
        RESHAPE4["view(B, N, K, S)"]
        RESIDUAL["out += inter_spk"]
    end
    
    BATCH_IN --> RESHAPE1
    RESHAPE1 --> PERMUTE1
    PERMUTE1 --> RESHAPE2
    
    RESHAPE2 --> CHUNK
    CHUNK --> TRANSFORMER
    TRANSFORMER --> SUBSET
    
    SUBSET --> RESHAPE3
    RESHAPE3 --> PERMUTE2
    PERMUTE2 --> RESHAPE4
    RESHAPE4 --> RESIDUAL
```

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:410-482]()

## Visual Conditioning

The model supports multiple visual conditioning modalities through configurable backbone networks.

### Supported Visual Backbones

| Backbone | Embedding Size | Use Case |
|----------|---------------|----------|
| `resnet18` | 256 | Lip reading, facial features |
| `shufflenetV2` | configurable | Lightweight mobile deployment |
| `blazenet64` | configurable | Real-time applications |

### Visual-Audio Fusion

The audio-visual fusion occurs at each TFGridNet block through concatenation and linear projection:

```python
# From av_tfgridnetv3_isam.py:181-182
batch = torch.cat((visual,batch), axis=1)
batch = self.av_conv[ii](batch.transpose(1,3)).transpose(1,3)
```

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:146-183]()

## Configuration Parameters

### Audio Processing Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `n_fft` | 256 | STFT window size |
| `stride` | 128 | STFT hop size |
| `window` | "hann" | STFT window function |
| `n_srcs` | 1 | Number of target sources |
| `n_imics` | 1 | Input microphone channels |
| `audio_sr` | 16000 | Audio sampling rate |

### Network Architecture Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `n_layers` | 6 | Number of TFGridNet blocks |
| `lstm_hidden_units` | 192 | LSTM hidden dimensions |
| `attn_n_head` | 4 | Self-attention heads |
| `attn_qk_output_channel` | 4 | Attention Q/K output channels |
| `emb_dim` | 48 | Feature embedding dimension |
| `emb_ks` | 4 | Embedding kernel size |
| `emb_hs` | 1 | Embedding hop size |
| `activation` | "prelu" | Activation function |

### ISAM Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `isam` | 1 | Enable ISAM module |
| `spk_att_dropout` | 1 | Enable attention dropout |

Sources: [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_2spk.yaml:22-48](), [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml:22-48]()

## Model Initialization and Forward Pass

### Initialization Process

The model initialization follows these steps:

1. **Encoder Setup**: `STFTEncoder` with specified STFT parameters
2. **Decoder Setup**: `STFTDecoder` for waveform reconstruction  
3. **Embedding Layers**: `Conv2d` and `GroupNorm` for initial feature extraction
4. **TFGridNet Blocks**: `n_layers` instances of `GridNetV3Block`
5. **Output Projection**: `ConvTranspose2d` for final separation mask
6. **Audio-Visual Fusion**: Linear layers `av_conv` for each block

### Forward Pass Pipeline

```mermaid
sequenceDiagram
    participant Input as "Mixed Audio + Visual"
    participant Enc as "STFTEncoder"
    participant Conv as "Initial Conv2d"
    participant Blocks as "TFGridNet Blocks"
    participant ISAM as "ISAM Module"
    participant Dec as "STFTDecoder"
    participant Output as "Separated Audio"
    
    Input->>Enc: "STFT transformation"
    Enc->>Conv: "Complex -> Real/Imag channels"
    Conv->>Blocks: "Initial feature embedding"
    
    loop "For each TFGridNet block"
        Blocks->>Blocks: "Intra-frequency RNN"
        Blocks->>Blocks: "Inter-temporal RNN" 
        Blocks->>Blocks: "Self-attention"
        Blocks->>ISAM: "Inter-speaker attention"
        ISAM->>Blocks: "Enhanced features"
    end
    
    Blocks->>Dec: "Separation masks"
    Dec->>Output: "ISTFT -> waveforms"
```

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:148-198]()

## Memory Optimization

The implementation includes several memory optimization strategies:

### Chunked Processing
For large sequences, the ISAM module processes attention in chunks of 40,000 elements to prevent memory overflow:

```python
# From av_tfgridnetv3_isam.py:422-424
chunk_size = 40000
for itr in range(0, inter_spk.shape[0]//chunk_size+1):
    inter_spk[chunk_size*itr:chunk_size*(itr+1),:,:] = self.spk_att(inter_spk[chunk_size*itr:chunk_size*(itr+1),:,:])
```

### Gradient Accumulation Support
The configuration supports gradient accumulation with `accu_grad` and `effec_batch_size` parameters for training with limited GPU memory.

Sources: [train/target_speaker_extraction/models/av_tfgridnetV3_isam/av_tfgridnetv3_isam.py:422-477](), [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_2spk.yaml:17-19]()

---

# Page: Audio Processing Components

# Audio Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_decoder.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_decoder.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_encoder.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_encoder.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_separator.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_separator.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/complex_utils.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/complex_utils.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/get_layer_from_string.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/get_layer_from_string.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/nets_utils.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/nets_utils.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py)
- [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py](train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py)

</details>



This document covers the core audio signal processing infrastructure used throughout ClearerVoice-Studio for converting between time-domain audio and frequency-domain spectrograms. These components provide the fundamental STFT (Short-Time Fourier Transform) operations, complex number handling, and streaming support that enable speech enhancement, separation, and super-resolution models.

For information about the specific neural network architectures that process these spectrograms, see [Core Speech Processing Models](#6.1). For details about target speaker extraction model architectures, see [Target Speaker Extraction Models](#6.2).

## STFT Processing Pipeline

The audio processing pipeline centers around the STFT transform for converting between time and frequency domains:

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["Audio Tensor<br/>(B, T)"]
        ILENS["Input Lengths<br/>(B,)"]
    end
    
    subgraph "STFT Forward Path"
        STFT_CLASS["Stft<br/>torch.nn.Module"]
        STFT_FORWARD["Stft.forward()<br/>Returns (B, Frames, Freq, 2)"]
        COMPLEX_CONV["to_complex()<br/>Convert to ComplexTensor"]
    end
    
    subgraph "Encoder Layer"
        STFT_ENCODER["STFTEncoder<br/>AbsEncoder"]
        SPEC_TRANSFORM["spec_transform_func()<br/>exponent/log/none"]
        COMPLEX_TENSOR["ComplexTensor<br/>(B, T, F)"]
    end
    
    subgraph "Decoder Layer" 
        STFT_DECODER["STFTDecoder<br/>AbsDecoder"]
        SPEC_BACK["spec_back()<br/>Inverse transform"]
        ISTFT["Stft.inverse()<br/>torch.functional.istft"]
    end
    
    subgraph "Output Processing"
        OUTPUT_AUDIO["Audio Tensor<br/>(B, T)"]
        OUTPUT_LENS["Output Lengths<br/>(B,)"]
    end
    
    AUDIO --> STFT_CLASS
    ILENS --> STFT_CLASS
    STFT_CLASS --> STFT_FORWARD
    STFT_FORWARD --> COMPLEX_CONV
    COMPLEX_CONV --> STFT_ENCODER
    STFT_ENCODER --> SPEC_TRANSFORM
    SPEC_TRANSFORM --> COMPLEX_TENSOR
    
    COMPLEX_TENSOR --> STFT_DECODER
    STFT_DECODER --> SPEC_BACK
    SPEC_BACK --> ISTFT
    ISTFT --> OUTPUT_AUDIO
    ISTFT --> OUTPUT_LENS
    
    style STFT_CLASS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style STFT_ENCODER fill:#f9f9f9,stroke:#333,stroke-width:2px  
    style STFT_DECODER fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py:28-224](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py:11-202](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py:13-253]()

## Core STFT Implementation

The `Stft` class provides the fundamental time-frequency transform operations:

### Key Parameters and Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_fft` | int | 512 | FFT size |
| `win_length` | int | None | Window length (defaults to n_fft) |
| `hop_length` | int | 128 | Hop size between frames |
| `window` | str | "hann" | Window function type |
| `center` | bool | True | Whether to center frames |
| `normalized` | bool | False | Whether to normalize STFT |
| `onesided` | bool | True | Whether to return one-sided FFT |

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py:28-53]()

### Forward Transform Process

The `Stft.forward()` method handles multiple input formats and provides compatibility across PyTorch versions:

1. **Input Processing**: Supports both single-channel `(B, T)` and multi-channel `(B, T, C)` audio
2. **Window Application**: Applies specified window function (`hann`, `hamming`, etc.)
3. **FFT Computation**: Uses `torch.stft()` when available, falls back to `librosa.stft()` for ARM devices
4. **Output Formatting**: Returns `(B, Frames, Freq, 2)` with real/imaginary components

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py:64-186]()

### Inverse Transform Process

The `Stft.inverse()` method reconstructs audio from spectrograms:

1. **Complex Conversion**: Uses `to_complex()` to handle different complex tensor formats
2. **iSTFT Application**: Calls `torch.functional.istft()` with matching parameters
3. **Length Preservation**: Maintains original audio lengths when specified

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft.py:188-224]()

## Encoder/Decoder Architecture

The encoder-decoder pattern abstracts STFT operations for different model architectures:

```mermaid
graph LR
    subgraph "Abstract Interfaces"
        ABS_ENC["AbsEncoder<br/>Abstract Base"]
        ABS_DEC["AbsDecoder<br/>Abstract Base"]
        ABS_SEP["AbsSeparator<br/>Abstract Base"]
    end
    
    subgraph "STFT Implementations"
        STFT_ENC["STFTEncoder"]
        STFT_DEC["STFTDecoder"]
    end
    
    subgraph "Core Methods"
        ENC_FORWARD["forward()<br/>audio → spectrum"]
        ENC_STREAM["forward_streaming()<br/>frame-level"]
        ENC_FRAME["streaming_frame()<br/>audio chunking"]
        
        DEC_FORWARD["forward()<br/>spectrum → audio"]
        DEC_STREAM["forward_streaming()<br/>frame-level"]
        DEC_MERGE["streaming_merge()<br/>chunk merging"]
    end
    
    subgraph "Transform Operations"
        SPEC_TRANS["spec_transform_func()<br/>exponent/log transforms"]
        SPEC_BACK["spec_back()<br/>inverse transforms"]
        FS_RECONFIG["_reconfig_for_fs()<br/>sample rate adaptation"]
    end
    
    ABS_ENC --> STFT_ENC
    ABS_DEC --> STFT_DEC
    
    STFT_ENC --> ENC_FORWARD
    STFT_ENC --> ENC_STREAM
    STFT_ENC --> ENC_FRAME
    
    STFT_DEC --> DEC_FORWARD
    STFT_DEC --> DEC_STREAM
    STFT_DEC --> DEC_MERGE
    
    STFT_ENC --> SPEC_TRANS
    STFT_DEC --> SPEC_BACK
    STFT_ENC --> FS_RECONFIG
    STFT_DEC --> FS_RECONFIG
    
    style ABS_ENC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ABS_DEC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style STFT_ENC fill:#e6f3ff,stroke:#333,stroke-width:2px
    style STFT_DEC fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_encoder.py:7-40](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/abs_decoder.py:7-36](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py:11-202](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py:13-253]()

### STFTEncoder Features

The `STFTEncoder` class extends the base STFT with additional processing capabilities:

- **Spectral Transforms**: Supports `exponent`, `log`, and `none` transform types for improved model training
- **Dynamic Sample Rates**: Reconfigures STFT parameters based on input sampling rate via `_reconfig_for_fs()`
- **Streaming Support**: Provides `forward_streaming()` and `streaming_frame()` methods for real-time processing
- **Half-Precision Support**: Handles `torch.float16` and `torch.bfloat16` inputs automatically

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py:14-202]()

### STFTDecoder Features

The `STFTDecoder` class provides inverse operations with matching capabilities:

- **Inverse Transforms**: Uses `spec_back()` to reverse spectral transformations applied during encoding
- **Streaming Reconstruction**: Implements `forward_streaming()` for frame-level audio generation
- **Overlap-Add Merging**: Provides `streaming_merge()` with proper windowing for seamless audio reconstruction
- **Multi-Channel Support**: Handles both single and multi-channel spectrograms

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py:13-253]()

## Complex Number Handling

The system provides robust support for complex tensors across different PyTorch versions:

### Complex Tensor Operations

```mermaid
graph TB
    subgraph "Complex Tensor Types"
        COMPLEX_TENSOR["ComplexTensor<br/>torch_complex.tensor"]
        TORCH_COMPLEX["torch.complex<br/>Native PyTorch"]
        REAL_IMAG["Real/Imag Tuple<br/>(real, imag)"]
    end
    
    subgraph "Conversion Functions"
        TO_COMPLEX["to_complex()<br/>Unify formats"]
        IS_COMPLEX["is_complex()<br/>Type checking"]
        IS_TORCH["is_torch_complex_tensor()<br/>Native check"]
        NEW_COMPLEX["new_complex_like()<br/>Create matching type"]
    end
    
    subgraph "Mathematical Operations"
        EINSUM["einsum()<br/>Complex-aware"]
        MATMUL["matmul()<br/>Complex multiplication"]
        NORM["complex_norm()<br/>Magnitude calculation"]
        INVERSE["inverse()<br/>Matrix inversion"]
        SOLVE["solve()<br/>Linear system solving"]
    end
    
    subgraph "Tensor Operations"
        CAT["cat()<br/>Concatenation"]
        STACK["stack()<br/>Stacking"]
        TRACE["trace()<br/>Matrix trace"]
        REVERSE["reverse()<br/>Dimension flip"]
    end
    
    COMPLEX_TENSOR --> TO_COMPLEX
    TORCH_COMPLEX --> TO_COMPLEX
    REAL_IMAG --> TO_COMPLEX
    
    TO_COMPLEX --> IS_COMPLEX
    IS_COMPLEX --> IS_TORCH
    IS_TORCH --> NEW_COMPLEX
    
    TO_COMPLEX --> EINSUM
    TO_COMPLEX --> MATMUL
    TO_COMPLEX --> NORM
    TO_COMPLEX --> INVERSE
    TO_COMPLEX --> SOLVE
    
    TO_COMPLEX --> CAT
    TO_COMPLEX --> STACK
    TO_COMPLEX --> TRACE
    TO_COMPLEX --> REVERSE
    
    style TO_COMPLEX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style IS_COMPLEX fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/complex_utils.py:1-196]()

### Key Complex Utilities

| Function | Purpose | Notes |
|----------|---------|-------|
| `to_complex()` | Convert various formats to torch native complex | Handles `ComplexTensor`, real/imag pairs |
| `is_complex()` | Check if tensor is complex | Works with both `ComplexTensor` and native types |
| `matmul()` | Complex matrix multiplication | Handles mixed real/complex operations |
| `einsum()` | Complex Einstein summation | Supports complex equations efficiently |
| `complex_norm()` | Calculate complex magnitude | Returns real-valued norms |

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/complex_utils.py:34-85](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/complex_utils.py:131-196]()

## Streaming Support

The system provides comprehensive streaming capabilities for real-time audio processing:

### Frame-Level Processing

1. **Audio Chunking**: `streaming_frame()` splits continuous audio into overlapping frames
2. **Frame Processing**: `forward_streaming()` processes individual frames
3. **Output Merging**: `streaming_merge()` reconstructs continuous audio with proper windowing

### Streaming Pipeline

The streaming process maintains state between frames while preserving audio quality:

- **Buffer Management**: Handles input audio buffering with configurable overlap
- **Window Compensation**: Applies proper windowing and overlap-add reconstruction
- **Length Preservation**: Maintains original audio lengths through padding management

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_encoder.py:142-202](), [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/stft_decoder.py:143-204]()

## Utility Components

### Padding and Masking

The `nets_utils.py` module provides essential tensor manipulation utilities:

| Function | Purpose | Usage |
|----------|---------|-------|
| `make_pad_mask()` | Create padding masks | Handles variable-length sequences |
| `make_non_pad_mask()` | Create non-padding masks | Inverse of padding masks |
| `pad_list()` | Pad tensor lists | Batch variable-length tensors |
| `mask_by_length()` | Apply length-based masking | Zero out padded regions |

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/nets_utils.py:64-382]()

### Dynamic Layer Access

The `get_layer_from_string()` utility enables dynamic layer instantiation:

- **Case-Insensitive Lookup**: Finds PyTorch layers by string name
- **Error Handling**: Provides helpful suggestions for misspelled layer names
- **Library Support**: Works with any module containing layer classes

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/get_layer_from_string.py:6-44]()

### Device and Type Utilities

Additional utilities support tensor operations across devices and types:

- **Device Matching**: `to_device()` moves tensors to match module device
- **Type Conversion**: `to_torch_tensor()` converts NumPy arrays to PyTorch tensors
- **Precision Handling**: Support for mixed-precision training with automatic type conversion

**Sources:** [train/target_speaker_extraction/models/av_tfgridnetV3_isam/espnet2/nets_utils.py:12-473]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [train/target_speaker_extraction/dataloader/dataset_lip.py](train/target_speaker_extraction/dataloader/dataset_lip.py)
- [train/target_speaker_extraction/evaluate_only.sh](train/target_speaker_extraction/evaluate_only.sh)
- [train/target_speaker_extraction/train.sh](train/target_speaker_extraction/train.sh)
- [train/target_speaker_extraction_online/README.md](train/target_speaker_extraction_online/README.md)
- [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml](train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml)
- [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv](train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/dataloader.py](train/target_speaker_extraction_online/dataloader/dataloader.py)
- [train/target_speaker_extraction_online/dataloader/dataset_lip.py](train/target_speaker_extraction_online/dataloader/dataset_lip.py)
- [train/target_speaker_extraction_online/dataloader/utils.py](train/target_speaker_extraction_online/dataloader/utils.py)
- [train/target_speaker_extraction_online/evaluate_only.sh](train/target_speaker_extraction_online/evaluate_only.sh)
- [train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc](train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc)

</details>



This document covers the data management infrastructure in ClearerVoice-Studio, focusing on dataset loading, preprocessing, and the data pipeline architecture used across training and inference workflows. The data management system primarily handles multi-modal audio-visual datasets for target speaker extraction tasks.

For information about model training workflows, see [Training Platform](#4). For details about specific model architectures, see [Model Architectures](#6).

## Overview

The ClearerVoice-Studio data management system is designed around multi-modal speech processing tasks, with primary support for audio-visual target speaker extraction. The system handles:

- Audio data loading and preprocessing with configurable sample rates
- Visual data (lip/face video) extraction and normalization  
- Multi-speaker mixture generation for training
- Distributed data loading for multi-GPU training
- Flexible configuration management for dataset paths and parameters

## Dataset Architecture

The core data management is built around a modular dataset architecture that supports different modalities and training scenarios.

```mermaid
graph TB
    subgraph "Dataset Classes"
        DL["dataloader_wrapper()"]
        DSL["dataset_lip"]
        CC["custom_collate_fn()"]
    end
    
    subgraph "Data Loading Infrastructure"
        DS["DistributedSampler"]
        TDL["torch.utils.data.DataLoader"]
        DDL["get_dataloader_lip()"]
    end
    
    subgraph "Data Processing"
        AR["_audioread()"]
        VL["_load_raw_video()"]
        MIX["Audio Mixing Logic"]
        NORM["Normalization"]
    end
    
    subgraph "External Data Sources"
        CSV["mixture_data_list_2mix.csv"]
        AUDIO["Audio Files (.wav)"]
        VIDEO["Video Files (.mp4)"]
    end
    
    DL --> DSL
    DSL --> DDL
    DDL --> DS
    DDL --> TDL
    TDL --> CC
    
    DSL --> AR
    DSL --> VL
    DSL --> MIX
    DSL --> NORM
    
    CSV --> DSL
    AUDIO --> AR
    VIDEO --> VL
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:39-223](), [train/target_speaker_extraction_online/dataloader/dataloader.py:3-8](), [train/target_speaker_extraction_online/dataloader/utils.py:9-54]()

### Core Dataset Components

The primary dataset implementation is the `dataset_lip` class, which handles audio-visual data for target speaker extraction:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `dataset_lip` | [train/target_speaker_extraction/dataloader/dataset_lip.py:39]() | Main dataset class for audio-visual data |
| `get_dataloader_lip()` | [train/target_speaker_extraction/dataloader/dataset_lip.py:13]() | Factory function for creating data loaders |
| `DistributedSampler` | [train/target_speaker_extraction_online/dataloader/utils.py:9]() | Custom sampler for distributed training |
| `dataloader_wrapper()` | [train/target_speaker_extraction_online/dataloader/dataloader.py:3]() | Router for different dataset types |

## Audio Data Processing

The audio data processing pipeline handles loading, resampling, and mixing of speech signals for training multi-speaker extraction models.

```mermaid
graph LR
    subgraph "Audio Loading Pipeline"
        WAV["Audio Files<br/>(.wav format)"]
        AR["_audioread()"]
        RS["librosa.resample()"]
        PAD["Zero Padding"]
        MIX["Multi-speaker<br/>Mixing"]
        NORM["Amplitude<br/>Normalization"]
        TENSOR["torch.tensor()"]
    end
    
    WAV --> AR
    AR --> RS
    RS --> PAD
    PAD --> MIX
    MIX --> NORM
    NORM --> TENSOR
    
    subgraph "Configuration"
        SR["audio_sr: 16000"]
        ML["max_length: 6s"]
        SNR["SNR ratios"]
    end
    
    SR --> RS
    ML --> PAD
    SNR --> MIX
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:94-107](), [train/target_speaker_extraction/dataloader/dataset_lip.py:146-177]()

### Audio Processing Methods

The `dataset_lip` class implements several key methods for audio handling:

- **`_audioread()`** [train/target_speaker_extraction/dataloader/dataset_lip.py:94](): Loads audio files using `soundfile`, handles resampling with `librosa.resample()`, and applies zero-padding for length normalization
- **Audio mixing logic** [train/target_speaker_extraction/dataloader/dataset_lip.py:146-177](): Creates multi-speaker mixtures with configurable SNR ratios, supports 2-speaker and 3-speaker scenarios
- **Normalization** [train/target_speaker_extraction/dataloader/dataset_lip.py:195-205](): Applies amplitude normalization to prevent clipping

## Visual Data Processing

Visual data processing extracts and preprocesses video frames for lip-reading and face-based target speaker extraction.

```mermaid
graph LR
    subgraph "Visual Processing Pipeline"
        MP4["Video Files<br/>(.mp4 format)"]
        CAP["cv.VideoCapture()"]
        BGR["cv.COLOR_BGR2RGB"]
        RES["cv.resize()"]
        NORM["Normalization<br/>(mean=0.4161, std=0.1688)"]
        PAD["Frame Padding"]
        ARRAY["numpy.asarray()"]
    end
    
    MP4 --> CAP
    CAP --> BGR
    BGR --> RES
    RES --> NORM
    NORM --> PAD
    PAD --> ARRAY
    
    subgraph "Configuration"
        SIZE["image_size: 128"]
        FPS["ref_sr: 25"]
        LEN["max_length"]
    end
    
    SIZE --> RES
    FPS --> CAP
    LEN --> PAD
```

Sources: [train/target_speaker_extraction_online/dataloader/dataset_lip.py:68-94](), [train/target_speaker_extraction/dataloader/dataset_lip.py:68-91]()

### Visual Processing Implementation

The `_load_raw_video()` method handles video preprocessing:

- **Frame extraction**: Uses OpenCV's `VideoCapture` to read video frames sequentially
- **Color space conversion**: Converts from BGR to RGB color space [train/target_speaker_extraction_online/dataloader/dataset_lip.py:77]()
- **Resizing**: Resizes frames to configurable dimensions (typically 128x128) [train/target_speaker_extraction_online/dataloader/dataset_lip.py:78]()
- **Normalization**: Applies standard normalization with fixed mean (0.4161) and std (0.1688) values [train/target_speaker_extraction_online/dataloader/dataset_lip.py:89]()

## Data Loading and Batching

The data loading system supports both single-GPU and distributed multi-GPU training scenarios with custom batching logic.

```mermaid
graph TB
    subgraph "Data Loading Architecture"
        ARGS["Training Arguments"]
        WRAPPER["dataloader_wrapper()"]
        FACTORY["get_dataloader_lip()"]
        DATASET["dataset_lip instance"]
        SAMPLER["DistributedSampler"]
        LOADER["torch.utils.data.DataLoader"]
        COLLATE["custom_collate_fn()"]
    end
    
    subgraph "Batch Processing"
        MINIBATCH["Minibatch Creation"]
        SORT["Sort by Duration"]
        TRUNCATE["Truncate to Shortest"]
        RANDOM["Random Start Point"]
        MIX["Audio Mixing"]
        CONVERT["Tensor Conversion"]
    end
    
    ARGS --> WRAPPER
    WRAPPER --> FACTORY
    FACTORY --> DATASET
    FACTORY --> SAMPLER
    FACTORY --> LOADER
    LOADER --> COLLATE
    
    DATASET --> MINIBATCH
    MINIBATCH --> SORT
    SORT --> TRUNCATE
    TRUNCATE --> RANDOM
    RANDOM --> MIX
    MIX --> CONVERT
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:13-30](), [train/target_speaker_extraction/dataloader/dataset_lip.py:32-37](), [train/target_speaker_extraction/dataloader/dataset_lip.py:58-64]()

### Batching Strategy

The dataset implements a sophisticated batching strategy:

1. **Minibatch creation** [train/target_speaker_extraction/dataloader/dataset_lip.py:58-64](): Groups samples by batch size and sorts by duration
2. **Length-based truncation** [train/target_speaker_extraction/dataloader/dataset_lip.py:113-118](): All samples in a batch are truncated to the shortest utterance length
3. **Random temporal crops** [train/target_speaker_extraction/dataloader/dataset_lip.py:181-195](): Applies random start points for data augmentation when samples exceed maximum length

## Distributed Data Handling

The system includes custom distributed sampling for multi-GPU training environments.

### DistributedSampler Implementation

The `DistributedSampler` class [train/target_speaker_extraction_online/dataloader/utils.py:9-54]() provides:

- **Deterministic shuffling**: Based on epoch and seed for reproducible training
- **Even data distribution**: Ensures equal data distribution across GPUs
- **Custom indexing logic**: Specialized indexing for the minibatch-based dataset structure [train/target_speaker_extraction_online/dataloader/utils.py:34-37]()

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `num_replicas` | Number of distributed processes | `dist.get_world_size()` |
| `rank` | Process rank | `dist.get_rank()` |
| `shuffle` | Enable deterministic shuffling | `True` |
| `seed` | Random seed for shuffling | `0` |

Sources: [train/target_speaker_extraction_online/dataloader/utils.py:10-26]()

## Configuration Management

Dataset configuration is managed through YAML files that specify paths, parameters, and processing options.

```mermaid
graph LR
    subgraph "Configuration Structure"
        YAML["config.yaml"]
        DATASET["Dataset Settings"]
        PATHS["Data Paths"]
        PROC["Processing Params"]
        LOADER["Dataloader Settings"]
    end
    
    subgraph "Dataset Configuration"
        SPEAKERS["speaker_no: 2/3"]
        CSV_PATH["mix_lst_path"]
        AUDIO_DIR["audio_direc"]
        VIS_DIR["reference_direc"]
    end
    
    subgraph "Processing Configuration"
        AUDIO_SR["audio_sr: 16000"]
        REF_SR["ref_sr: 25"]
        MAX_LEN["max_length: 6"]
        IMG_SIZE["image_size: 128"]
    end
    
    YAML --> DATASET
    YAML --> PATHS
    YAML --> PROC
    YAML --> LOADER
    
    DATASET --> SPEAKERS
    PATHS --> CSV_PATH
    PATHS --> AUDIO_DIR
    PATHS --> VIS_DIR
    
    PROC --> AUDIO_SR
    PROC --> REF_SR
    PROC --> MAX_LEN
    PROC --> IMG_SIZE
```

Sources: [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml:7-20]()

### Key Configuration Parameters

| Category | Parameter | Purpose | Example Value |
|----------|-----------|---------|---------------|
| Dataset | `speaker_no` | Number of speakers in mixtures | `2` or `3` |
| Dataset | `mix_lst_path` | Path to mixture list CSV | `./data/LRS3/mixture_data_list_2mix.csv` |
| Paths | `audio_direc` | Directory containing audio files | `/path/to/audio_clean/` |
| Paths | `reference_direc` | Directory containing video files | `/path/to/orig/` |
| Audio | `audio_sr` | Audio sampling rate | `16000` |
| Visual | `ref_sr` | Visual frame rate | `25` |
| Processing | `max_length` | Maximum utterance length (seconds) | `6` |

## Data Formats and File Organization

The system expects a specific file organization structure for training data.

### File Structure

```
dataset_root/
├── audio_clean/
│   └── speaker_id/
│       └── session_id/
│           └── utterance_id.wav
├── orig/
│   └── speaker_id/
│       └── session_id/
│           └── utterance_id.mp4
└── mixture_data_list_2mix.csv
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:125-129](), [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv:1-10]()

### Mixture List Format

The CSV file format for mixture specifications [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv]():

```
partition,partition,speaker1_id,session1_id,utterance1_id,snr1,speaker2_id,session2_id,utterance2_id,snr2,duration
test,test,GMynksvCcUI,00008,0,test,GSf6nijSSdA,00004,4.890266841201079,2.752
```

Each row specifies:
- Data partition (train/test/val)
- Speaker and utterance identifiers for each source
- SNR values for mixing
- Utterance duration for batching

Sources: [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv:1-5]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth](clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth)
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py](clearvoice/clearvoice/models/mossformer2_sr/__init__.py)
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py](clearvoice/clearvoice/models/mossformer2_ss/__init__.py)
- [clearvoice/pyproject.toml](clearvoice/pyproject.toml)
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py](train/target_speaker_extraction/models/visual_frontend/resnet18.py)
- [train/target_speaker_extraction/requirements.txt](train/target_speaker_extraction/requirements.txt)

</details>



This guide provides technical information for developers who want to contribute to or extend the ClearerVoice-Studio framework. It covers the system architecture, development workflow, and guidelines for adding new models and features. For information about using ClearerVoice models, see [ClearVoice Usage Guide](#2.3). For details on training models, see [Train Platform](#3).

## System Architecture

ClearerVoice-Studio consists of three main components, each serving a distinct purpose within the speech processing pipeline.

```mermaid
graph TD
    subgraph "ClearerVoice-Studio Framework"
        CV["ClearVoice<br>Inference Platform"]
        TR["Train<br>Training Platform"]
        SS["SpeechScore<br>Evaluation Platform"]
        
        CV <--> TR
        CV <--> SS
        TR <--> SS
    end
    
    subgraph "Developer Extensions"
        NM["New Models"]
        NF["New Features"]
        CT["Custom Training"]
        EM["Evaluation Metrics"]
    end
    
    NM --> CV
    NF --> CV
    CT --> TR
    EM --> SS
    
    subgraph "Core Components"
        SpeechModel["SpeechModel<br>Base Class"]
        NetworkWrapper["network_wrapper<br>Model Loader"]
        Decoder["decode.py<br>Audio Processing"]
        DataReader["DataReader<br>Input Processing"]
    end
    
    SpeechModel --> CV
    NetworkWrapper --> CV
    Decoder --> CV
    DataReader --> CV
```

Sources:
- [clearvoice/networks.py:30-135]()
- [clearvoice/network_wrapper.py:6-229]()
- [clearvoice/utils/decode.py:22-536]()
- [README.md:1-107]()

## Development Environment Setup

### Requirements

ClearerVoice-Studio requires several core dependencies as specified in the `pyproject.toml` configuration:

**Core Dependencies:**
- `torch>=2.0.1`
- `torchaudio>=2.0.2` 
- `librosa==0.10.2.post1`
- `numpy>=1.24.3,<2.0`
- `huggingface-hub>=0.26.2`
- `opencv-python==4.10.0.84` (for visual processing)
- `soundfile==0.12.1`
- `scipy>=1.10.1`

**Additional Dependencies:**
- `einops` - for tensor operations
- `rotary_embedding_torch==0.8.3` - for transformer models
- `python_speech_features==0.6` - for audio feature extraction
- `yamlargparse` - for configuration management

### Installation

```bash
# Clone the repository
git clone https://github.com/modelscope/ClearerVoice-Studio.git
cd ClearerVoice-Studio

# Install the ClearVoice package
cd clearvoice
pip install -e .

# For training components
cd ../train/target_speaker_extraction
pip install -r requirements.txt
```

**Package Structure:**
```
ClearerVoice-Studio/
├── clearvoice/           # Main inference package
│   ├── pyproject.toml   # Package configuration
│   ├── clearvoice/      # Core modules
│   │   ├── models/      # Model implementations
│   │   └── config/      # Configuration files
├── train/               # Training platform
├── speechscore/         # Evaluation platform
```

Sources:
- [clearvoice/pyproject.toml:8-57]()
- [train/target_speaker_extraction/requirements.txt:1-18]()

## Core Components

The framework is built around several key components that handle different aspects of the speech processing pipeline.

### Model Architecture Components

**Core Model Classes:**
The framework supports multiple model architectures for different speech processing tasks:

```mermaid
classDiagram
    class ClearVoice {
        +task: str
        +model_names: list
        +__call__(input_path, online_write)
        +write(output_path)
    }
    
    class SpeechModel {
        +device: torch.device
        +model: nn.Module
        +name: str
        +load_model()
        +decode()
        +process()
    }
    
    class Visual_encoder {
        +v_frontend: VisualFrontend
        +v_ds: Conv1d
        +visual_conv: Sequential
        +forward(visual)
    }
    
    class VisualFrontend {
        +frontend3D: Sequential
        +resnet: ResNet
        +forward(batch)
    }
    
    class ResNet {
        +layer1: ResNetLayer
        +layer2: ResNetLayer
        +layer3: ResNetLayer
        +layer4: ResNetLayer
        +forward(inputBatch)
    }
    
    ClearVoice --> SpeechModel
    SpeechModel --> Visual_encoder
    Visual_encoder --> VisualFrontend
    VisualFrontend --> ResNet
```

**Key Components:**

1. **Model Packages**: Each task has dedicated model implementations
   - `clearvoice.models.mossformer2_ss` - Speech separation
   - `clearvoice.models.mossformer2_sr` - Speech super-resolution
   - `clearvoice.models.av_mossformer2_tse` - Audio-visual target speaker extraction

2. **Visual Processing**: For audio-visual models, sophisticated visual frontends process lip-reading data
   - `Visual_encoder` class handles visual feature extraction
   - `VisualFrontend` uses 3D convolutions and ResNet18 architecture
   - Pre-trained ResNet18 weights loaded from HuggingFace

3. **Configuration Management**: YAML-based configuration files stored in package data
   - Task-specific parameter files
   - Model checkpoint paths
   - Processing parameters

Sources:
- [clearvoice/pyproject.toml:48-57]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-198]()
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py:1]()
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py:1]()

### Model Loading and Management

**Configuration System:**
The framework uses a hierarchical configuration system with YAML files for different tasks and models:

```mermaid
flowchart TD
    UserAPI["ClearVoice API"] --> TaskConfig["Task Configuration"]
    TaskConfig --> ModelConfig["Model-Specific Config"]
    ModelConfig --> ModelLoader["Model Loader"]
    ModelLoader --> HuggingFace["HuggingFace Hub"]
    ModelLoader --> LocalModel["Local Model Files"]
    
    subgraph "Configuration Files"
        SEConfig["speech_enhancement.yaml"]
        SSConfig["speech_separation.yaml"] 
        SRConfig["speech_super_resolution.yaml"]
        TSEConfig["target_speaker_extraction.yaml"]
    end
    
    TaskConfig --> SEConfig
    TaskConfig --> SSConfig
    TaskConfig --> SRConfig
    TaskConfig --> TSEConfig
    
    subgraph "Model Weights"
        Checkpoints["Model Checkpoints"]
        PretrainedWeights["Pre-trained Weights"]
    end
    
    HuggingFace --> Checkpoints
    LocalModel --> PretrainedWeights
```

**Model Initialization Process:**
1. **Configuration Loading**: YAML files specify model parameters, checkpoint paths, and processing settings
2. **Model Instantiation**: Factory pattern creates appropriate model class based on task and model name
3. **Weight Loading**: Automatic download from HuggingFace Hub or loading from local files
4. **Device Management**: Automatic GPU detection and model placement

**Visual Model Components:**
For audio-visual target speaker extraction, the framework includes sophisticated visual processing:
- Pre-trained ResNet18 for lip-reading feature extraction
- Automatic download of visual model weights from HuggingFace
- Causal and non-causal processing modes

Sources:
- [clearvoice/pyproject.toml:48-49]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:22-30]()

### Audio Processing Pipeline

**Audio Processing Flow:**
The framework implements a sophisticated audio processing pipeline that handles various input formats and processing requirements:

```mermaid
flowchart TD
    subgraph "Input Handling"
        AudioFile["Audio Files<br>(wav, mp3, flac)"]
        VideoFile["Video Files<br>(mp4, avi, mov)"]
        NumpyArray["NumPy Arrays"]
    end
    
    subgraph "Preprocessing"
        AudioReader["Audio Reader<br>librosa/soundfile"]
        VideoProcessor["Video Processor<br>opencv-python"]
        Resampler["Resampling<br>scipy"]
        FeatureExtractor["Feature Extraction<br>python_speech_features"]
    end
    
    subgraph "Model Processing"
        MossFormer2SS["MossFormer2 SS<br>Speech Separation"]
        MossFormer2SR["MossFormer2 SR<br>Super-Resolution"]
        AVMossFormer2TSE["AV-MossFormer2 TSE<br>Target Speaker Extraction"]
        VisualFrontend["Visual Frontend<br>ResNet18 + 3D Conv"]
    end
    
    subgraph "Output Generation"
        AudioWriter["Audio Writer<br>soundfile"]
        FormatConverter["Format Converter<br>pydub"]
    end
    
    AudioFile --> AudioReader
    VideoFile --> VideoProcessor
    NumpyArray --> FeatureExtractor
    
    AudioReader --> Resampler
    VideoProcessor --> VisualFrontend
    
    Resampler --> MossFormer2SS
    Resampler --> MossFormer2SR
    Resampler --> AVMossFormer2TSE
    VisualFrontend --> AVMossFormer2TSE
    
    MossFormer2SS --> AudioWriter
    MossFormer2SR --> AudioWriter
    AVMossFormer2TSE --> AudioWriter
    
    AudioWriter --> FormatConverter
```

**Key Processing Components:**
- **Audio I/O**: Uses `soundfile` and `librosa` for high-quality audio reading/writing
- **Video Processing**: `opencv-python` handles video input for visual components
- **Feature Extraction**: `python_speech_features` provides spectral features
- **Format Support**: `pydub` enables output in multiple audio formats

Sources:
- [clearvoice/pyproject.toml:21-42]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:136-161]()
- [train/target_speaker_extraction/requirements.txt:1-18]()

## Development Workflow

### Adding a New Model to ClearVoice

To add a new model to ClearerVoice-Studio, follow these steps:

1. **Create model implementation**
   - Implement your model in a new directory under `models/`
   - Follow the existing pattern for model organization

2. **Create model wrapper class**
   - Add a new class in `networks.py` that inherits from `SpeechModel`
   - Implement `__init__` method to initialize your model

3. **Add decoder function**
   - Create a decoder function in `utils/decode.py`
   - Update `decode_one_audio()` to use your decoder

4. **Create configuration file**
   - Add a YAML configuration file in `config/inference/`
   - Specify all required parameters for your model

5. **Register the model**
   - Update `network_wrapper.py` to load your model
   - Add appropriate argument loading method if needed

```mermaid
flowchart TD
    Start["Start"] --> ModelImpl["1. Implement Model Architecture<br>in models/your_model/"]
    ModelImpl --> WrapperClass["2. Create Model Wrapper Class<br>in networks.py"]
    WrapperClass --> DecoderFunc["3. Add Decoder Function<br>in utils/decode.py"]
    DecoderFunc --> ConfigFile["4. Create Configuration File<br>in config/inference/"]
    ConfigFile --> RegisterModel["5. Register Model<br>in network_wrapper.py"]
    RegisterModel --> Test["6. Test Your Model<br>with demo.py"]
    Test --> End["End"]
```

Sources:
- [clearvoice/networks.py:431-617]()
- [clearvoice/network_wrapper.py:169-228]()
- [clearvoice/utils/decode.py:22-50]()

### Example: Adding a New Model

Here's a step-by-step example of adding a new model to the ClearVoice framework:

**Step 1: Create Model Package Structure**
```bash
# Create new model directory
mkdir -p clearvoice/clearvoice/models/your_new_model
touch clearvoice/clearvoice/models/your_new_model/__init__.py
```

**Step 2: Implement Model Architecture**
```python
# clearvoice/clearvoice/models/your_new_model/model.py
import torch
import torch.nn as nn

class YourNewModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(YourNewModel, self).__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim)
        )
    
    def forward(self, x):
        return self.layers(x)
```

**Step 3: Create Configuration File**
```yaml
# clearvoice/clearvoice/config/your_new_model.yaml
model_name: "YourNewModel"
task: "speech_enhancement"
sampling_rate: 16000
input_dim: 512
hidden_dim: 1024
output_dim: 512
checkpoint_url: "your-hf-repo/your-model"
```

**Step 4: Add Model to Package Configuration**
Update `pyproject.toml` to include new configuration files:
```toml
[tool.setuptools.package-data]
"clearvoice" = [
    "config/**/*.yaml", 
    "config/**/*.json",
    "config/your_new_model.yaml"  # Add your config
]
```

**Step 5: Implement Model Loading**
```python
# Add to your model's __init__.py
from .model import YourNewModel

def load_model(config_path, checkpoint_path=None):
    # Load configuration
    # Initialize model
    # Load weights if available
    pass
```

**Step 6: Test Integration**
```python
# test_new_model.py
from clearvoice import ClearVoice

# Test your new model
clearvoice_instance = ClearVoice(
    task='speech_enhancement', 
    model_names=['YourNewModel']
)

# Process test audio
result = clearvoice_instance('test_audio.wav', online_write=False)
```

**Step 7: Add Visual Components (if needed)**
For audio-visual models, extend the visual frontend:
```python
# Extend Visual_encoder for custom visual processing
class YourVisualEncoder(Visual_encoder):
    def __init__(self, args):
        super().__init__(args)
        # Add custom visual processing layers
        self.custom_layers = nn.Sequential(...)
```

Sources:
- [clearvoice/pyproject.toml:48-49]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:12-46]()
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py:1]()

## Data Processing Pipeline

Understanding the data flow is crucial for extending the system. Here's how audio data flows through ClearVoice:

```mermaid
flowchart LR
    subgraph "Input Sources"
        File["Single Audio File"]
        Dir["Directory of Files"]
        SCP["Script File (.scp)"]
    end
    
    subgraph "Processing Pipeline"
        DataReader["DataReader<br>Load & Parse Input"]
        Preprocess["Preprocessing<br>Resample, Normalize"]
        ModelInference["Model Inference<br>Apply Model"]
        Postprocess["Postprocessing<br>Format, Scale"]
    end
    
    subgraph "Output Options"
        Write["Write to Disk"]
        Return["Return as Array"]
    end
    
    File --> DataReader
    Dir --> DataReader
    SCP --> DataReader
    
    DataReader --> Preprocess
    Preprocess --> ModelInference
    ModelInference --> Postprocess
    
    Postprocess -->|online_write=True| Write
    Postprocess -->|online_write=False| Return
```

Key components in the pipeline:
- **DataReader**: Loads audio files from various sources
- **SpeechModel.process()**: Coordinates the processing pipeline
- **SpeechModel.decode()**: Applies the model to the input audio
- **SpeechModel.write_audio()**: Handles output format conversion and file writing

Sources:
- [clearvoice/networks.py:221-306]()
- [clearvoice/networks.py:307-370]()
- [clearvoice/utils/decode.py:22-50]()

## Contributing Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use descriptive variable and function names
- Add docstrings to classes and functions following Google style
- Keep lines under 100 characters
- Use 4 spaces for indentation (no tabs)

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes, following the code style guidelines
3. Test your changes thoroughly
4. Submit a pull request with a clear description
5. Address any review comments

### Testing

- Test your code on both CPU and GPU environments
- Verify with different audio formats and sample rates
- Include examples that demonstrate the new functionality
- Ensure backward compatibility with existing code

## Troubleshooting

### Common Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Model loading fails | Missing checkpoint, incorrect model name | Check path in `last_best_checkpoint`, verify model name matches configuration |
| CUDA out of memory | Large audio file, insufficient GPU memory | Reduce `one_time_decode_length` in config, use CPU with `use_cuda=0` |
| Audio quality issues | Incorrect sample rate, preprocessing problems | Check `sampling_rate` in config, verify audio format compatibility |
| Missing dependencies | Incomplete installation | Run `pip install -r requirements.txt` to install all dependencies |
| Slow processing | Inefficient chunk size, CPU-only mode | Adjust `decode_window` parameter, use GPU if available |

### Debugging Tips

- Enable verbose logging to trace the execution flow
- Use smaller test files during development
- Validate intermediate results at each processing stage
- Compare your implementation with existing models
- Use PyTorch's profiling tools to identify performance bottlenecks

Sources:
- [clearvoice/networks.py:83-109]()
- [clearvoice/networks.py:111-134]()
- [clearvoice/utils/misc.py:1-134]()

## Advanced Topics

### Multi-Modal Processing

**Audio-Visual Integration:**
For target speaker extraction tasks, the framework supports sophisticated audio-visual processing:

```mermaid
flowchart LR
    subgraph "Input Modalities"
        Audio["Audio Stream<br>16kHz/48kHz"]
        Video["Video Stream<br>Face Detection"]
    end
    
    subgraph "Visual Processing"
        FaceDetector["S3FD Face Detector"]
        VisualFrontend["VisualFrontend<br>3D Conv + ResNet18"]
        VisualConv1D["VisualConv1D Layers"]
    end
    
    subgraph "Audio Processing" 
        AudioEncoder["Audio Encoder"]
        MossFormer["MossFormer2 Backbone"]
    end
    
    subgraph "Fusion"
        CrossAttention["Cross-Modal Attention"]
        OutputDecoder["Output Decoder"]
    end
    
    Video --> FaceDetector
    FaceDetector --> VisualFrontend
    VisualFrontend --> VisualConv1D
    
    Audio --> AudioEncoder
    AudioEncoder --> MossFormer
    
    VisualConv1D --> CrossAttention
    MossFormer --> CrossAttention
    CrossAttention --> OutputDecoder
```

**Key Features:**
- **Pre-trained Visual Models**: Automatic download of ResNet18 weights from HuggingFace
- **Causal Processing**: Support for both causal and non-causal visual processing modes
- **Face Detection**: Integration with S3FD face detector for robust face tracking

### Custom Model Architectures

**Memory Management:**
- Use `torch.jit.script` for model optimization
- Implement gradient checkpointing for large models
- Consider mixed precision training with `torch.cuda.amp`

**Real-time Processing:**
- Implement streaming interfaces for continuous audio processing
- Use chunked processing with overlap-and-add methods
- Optimize model inference with TensorRT or ONNX conversion

**Device Management:**
- Automatic GPU detection and utilization
- Fallback to CPU processing when GPU memory is insufficient
- Support for distributed processing across multiple devices

### Extending Visual Processing

**Custom Visual Frontends:**
```python
class CustomVisualFrontend(VisualFrontend):
    def __init__(self, args):
        super().__init__(args)
        # Add custom layers
        self.custom_processing = nn.Sequential(...)
    
    def forward(self, batch):
        # Custom preprocessing
        features = super().forward(batch)
        # Custom postprocessing
        return self.custom_processing(features)
```

**Visual Model Integration:**
- Load pre-trained weights with `huggingface_hub.hf_hub_download`
- Handle different input resolutions and frame rates
- Implement temporal consistency constraints

Sources:
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:22-30]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:121-161]()
- [train/target_speaker_extraction/models/visual_frontend/resnet18.py:166-198]()
- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth:1-20]()

This development guide provides a foundation for contributing to and extending ClearerVoice-Studio. For more specific details on adding new models, see [Adding New Models](#5.1), and for deployment information, see [Model Deployment](#5.2).

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/networks.py](clearvoice/clearvoice/networks.py)
- [clearvoice/clearvoice/utils/bandwidth_sub.py](clearvoice/clearvoice/utils/bandwidth_sub.py)
- [clearvoice/clearvoice/utils/decode_batch.py](clearvoice/clearvoice/utils/decode_batch.py)
- [clearvoice/demo_Numpy2Numpy.py](clearvoice/demo_Numpy2Numpy.py)
- [train/target_speaker_extraction/networks.py](train/target_speaker_extraction/networks.py)

</details>



This page provides a comprehensive guide to adding new speech processing models to the ClearerVoice-Studio framework. We cover the process for integrating new models into both the inference platform (ClearVoice) and the training platform (Train).

For information about deploying models that have already been implemented, please see [Model Deployment](#5.2).

## Model Integration Architecture

The ClearerVoice-Studio system follows a well-structured architecture for incorporating new speech processing models. Understanding this architecture is essential before adding your own models.

```mermaid
graph TD
    subgraph "Model Implementation"
        ModelArch["Neural Network Architecture"]
        LossFn["Loss Functions"]
        TrainingProc["Training Procedures"]
    end
    
    subgraph "ClearVoice Integration"
        ModelWrapper["Model Wrapper Class 
        Subclasses SpeechModel"]
        NetworkWrapper["NetworkWrapper Class
        Handles Model Loading"]
        DecodeFn["Decode Functions
        For Inference"]
    end
    
    subgraph "Train Integration"
        SolverClass["Solver Class
        Manages Training"]
        RunOneEpoch["_run_one_epoch Methods
        For Specific Models"]
        Config["Configuration Files"]
    end
    
    ModelArch --> ModelWrapper
    ModelArch --> DecodeFn
    ModelArch --> RunOneEpoch
    LossFn --> SolverClass
    TrainingProc --> SolverClass
    ModelWrapper --> NetworkWrapper
    DecodeFn --> ModelWrapper
    RunOneEpoch --> SolverClass
    Config --> NetworkWrapper
    Config --> SolverClass
```

Sources: [clearvoice/clearvoice/networks.py:31-80](), [train/target_speaker_extraction/networks.py:8-44]()

## Step-by-Step Integration Process

### 1. Implement the Model Architecture

First, create the neural network architecture for your model in the appropriate directory structure:

```mermaid
graph TD
    models --> task_folder["Task Folder (e.g., speech_enhancement)"]
    task_folder --> model_folder["Model Folder (e.g., new_model)"]
    model_folder --> archFile["architecture.py
    Main Model Implementation"]
    model_folder --> wrapperFile["wrapper.py
    Model Initialization"]
```

Your architecture should be implemented in PyTorch and include:
- Neural network architecture definition
- Forward pass implementation
- Any preprocessing/postprocessing methods

Sources: [clearvoice/clearvoice/networks.py:453-481]()

### 2. Create a Model Wrapper Class

Add a new wrapper class in `clearvoice/clearvoice/networks.py` that inherits from the `SpeechModel` base class:

```mermaid
classDiagram
    class SpeechModel {
        <<base class>>
        +__init__(args)
        +get_free_gpu()
        +download_model(model_name)
        +load_model()
        +decode()
        +decode_data(input_data)
        +process(input_path, online_write, output_path)
        +write_audio(output_path, key, spk, audio)
    }
    
    class CLS_NEW_MODEL {
        +__init__(args)
        +model: NEW_MODEL_Implementation
        +name: "NEW_MODEL_NAME"
        +device: torch.device
    }
    
    SpeechModel <|-- CLS_NEW_MODEL
```

The wrapper class should:
1. Import the model implementation
2. Initialize the model
3. Set the model name
4. Load pre-trained weights
5. Move the model to the appropriate device
6. Set the model to evaluation mode

Example code pattern for a new speech enhancement model:

```python
class CLS_NewModel_SE_16K(SpeechModel):
    def __init__(self, args):
        super(CLS_NewModel_SE_16K, self).__init__(args)
        
        # Import model implementation
        from .models.new_model.wrapper import NewModel_SE_16K
        
        # Initialize model
        self.model = NewModel_SE_16K(args).model
        self.name = 'NewModel_SE_16K'
        
        # Load pre-trained weights
        self.load_model()
        
        # Move to device and set evaluation mode
        if args.use_cuda == 1:
            self.model.to(self.device)
        self.model.eval()
```

Sources: [clearvoice/clearvoice/networks.py:453-481](), [clearvoice/clearvoice/networks.py:483-511]()

### 3. Update the ClearVoice Initialization

The ClearVoice class in the main package handles model selection and initialization. For the inference platform, you need to update the model selection logic in the ClearVoice constructor to recognize your new model.

```mermaid
flowchart TD
    subgraph "ClearVoice Initialization"
        init["ClearVoice.__init__(task, model_names)"]
        checkTask["Check task type"]
        loadConfig["Load model configuration"]
        initModel["Initialize model wrapper"]
    end
    
    init --> checkTask
    checkTask -->|"task='speech_enhancement'"| loadConfig
    loadConfig --> initModel
    initModel --> wrapper["CLS_NewModel_SE_16K(args)"]
    wrapper --> device["Move to device and set eval mode"]
```

For training, you'll need to update the training network wrapper in `train/target_speaker_extraction/networks.py` or create a similar wrapper for your task:

```mermaid
flowchart TD
    subgraph "Training Network Wrapper"
        networkWrapper["network_wrapper.__init__(args)"]
        checkBackbone["Check args.network_audio.backbone"]
        importModel["Import model from models.*"]
        initSepNetwork["self.sep_network = ModelClass(args)"]
    end
    
    networkWrapper --> checkBackbone
    checkBackbone -->|"backbone == 'new_model'"| importModel
    importModel --> initSepNetwork
```

Sources: [clearvoice/demo_Numpy2Numpy.py:11-26](), [train/target_speaker_extraction/networks.py:14-44]()

### 4. Implement a Decoding Function

In `clearvoice/clearvoice/utils/decode_batch.py`:

1. Add a model-specific decoding function
2. Update the main `decode_one_audio_batch` function to call your function

```mermaid
flowchart TD
    decode_one_audio_batch["decode_one_audio_batch(model, device, inputs, args)"] 
    -->|"args.network == 'NewModel_SE_16K'"| your_decode_fn["decode_one_audio_newmodel_se_16k(model, device, inputs, args)"]
    
    subgraph "Your Decode Function Implementation"
        checkSegment["Check if segmentation needed
        input_len > args.one_time_decode_length"]
        padInputs["Pad inputs to window/stride requirements"]
        processSegments["Process in segments if needed
        with overlap handling"]
        runInference["Run model inference
        model(inputs) or model.inference()"]
        normalize["Normalize output amplitude"]
    end
    
    your_decode_fn --> checkSegment
    checkSegment --> padInputs
    padInputs --> processSegments
    processSegments --> runInference
    runInference --> normalize
    normalize --> returnArray["Return numpy.ndarray"]
```

The decode function should handle:
- Input padding for window requirements
- Segmented processing for long audio
- Overlap-add for seamless output
- Amplitude normalization

Sources: [clearvoice/clearvoice/utils/decode_batch.py:22-50](), [clearvoice/clearvoice/utils/decode_batch.py:126-193]()

### 5. Implement Training Procedures

For training integration, you need to create or update the network wrapper and solver classes:

```mermaid
flowchart TD
    subgraph "Training Integration"
        networkWrapper["network_wrapper class"]
        solverClass["Solver class"]
        lossFunction["Loss function implementation"]
        configFiles["YAML configuration files"]
    end
    
    subgraph "Network Wrapper Updates"
        checkBackbone["Check args.network_audio.backbone"]
        importModel["from models.new_model.new_model import NewModel"]
        initNetwork["self.sep_network = NewModel(args)"]
    end
    
    subgraph "Training Flow"
        forward["forward(mixture, ref=None)"]
        processInputs["Process inputs based on task"]
        runSepNetwork["return self.sep_network(mixture, ref)"]
    end
    
    networkWrapper --> checkBackbone
    checkBackbone --> importModel
    importModel --> initNetwork
    
    forward --> processInputs
    processInputs --> runSepNetwork
```

For target speaker extraction models, update `train/target_speaker_extraction/networks.py`:

```python
elif args.network_audio.backbone == 'new_model':
    from models.new_model.new_model import NewModel
    self.sep_network = NewModel(args)
```

You'll also need to:
1. Implement loss functions specific to your model
2. Create training configuration files
3. Ensure proper data loading for your model's requirements

Sources: [train/target_speaker_extraction/networks.py:14-44](), [train/target_speaker_extraction/networks.py:59-89]()

### 6. Create Configuration Files

Create YAML configuration files for your model. The system loads configuration files that contain all necessary parameters.

Key configuration parameters to include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `network` | Model identifier | `NewModel_SE_16K` |
| `sampling_rate` | Audio sampling rate | `16000` |
| `win_len` | Window length for STFT | `400` |
| `win_inc` | Window increment/hop size | `100` |
| `fft_len` | FFT length | `512` |
| `decode_window` | Decoding window in seconds | `4` |
| `one_time_decode_length` | Max length for non-segmented processing | `20` |

```yaml
# Example configuration structure
network: NewModel_SE_16K
sampling_rate: 16000
win_len: 400
win_inc: 100
fft_len: 512
decode_window: 4
one_time_decode_length: 20
checkpoint_dir: "checkpoints/NewModel_SE_16K"
```

These parameters are used throughout the inference pipeline for audio processing and model configuration.

Sources: [clearvoice/clearvoice/utils/decode_batch.py:70-78](), [clearvoice/clearvoice/networks.py:113-147]()

## Model Loading and Inference Pathway

This diagram shows how model loading and inference work in ClearerVoice-Studio:

```mermaid
sequenceDiagram
    participant Client
    participant NetworkWrapper as "network_wrapper"
    participant SpeechModel as "CLS_YourModel"
    participant DecoderFn as "decode_one_audio()"
    participant ModelImpl as "Your Model Implementation"
    
    Client->>NetworkWrapper: __call__("speech_enhancement", "YourModel_SE_16K")
    Note over NetworkWrapper: Loads YAML config
    NetworkWrapper->>SpeechModel: Initialize(args)
    SpeechModel->>SpeechModel: load_model()
    Note over SpeechModel: Downloads checkpoint if needed
    NetworkWrapper-->>Client: Return initialized model
    
    Client->>SpeechModel: process(input_path)
    SpeechModel->>SpeechModel: Load audio data
    SpeechModel->>DecoderFn: decode_one_audio(model, device, data, args)
    DecoderFn->>DecoderFn: Select decode function based on args.network
    DecoderFn->>ModelImpl: Run inference
    ModelImpl-->>DecoderFn: Return processed audio
    DecoderFn-->>SpeechModel: Return decoded audio
    SpeechModel-->>Client: Return or save processed audio
```

Sources: [clearvoice/networks.py:221-306](), [clearvoice/utils/decode.py:22-50]()

## Example: Adding a Speech Enhancement Model

Let's walk through adding a new speech enhancement model called "NewEnhancer_SE_16K".

### 1. Model Implementation Structure

Create the following structure:
```
models/
  new_enhancer/
    new_enhancer.py     # Model architecture
    new_enhancer_wrapper.py  # Model wrapper
```

### 2. Create the Model Wrapper Class

In `clearvoice/networks.py`, add:

```python
class CLS_NewEnhancer_SE_16K(SpeechModel):
    def __init__(self, args):
        super(CLS_NewEnhancer_SE_16K, self).__init__(args)
        
        # Import the model implementation
        from .models.new_enhancer.new_enhancer_wrapper import NewEnhancer_SE_16K
        
        # Initialize the model
        self.model = NewEnhancer_SE_16K(args).model
        self.name = 'NewEnhancer_SE_16K'
        
        # Load pre-trained model checkpoint
        self.load_model()
        
        # Move model to the appropriate device (GPU/CPU)
        if args.use_cuda == 1:
            self.model.to(self.device)
        
        # Set the model to evaluation mode
        self.model.eval()
```

Sources: [clearvoice/clearvoice/networks.py:453-481]()

### 3. Update Network Wrapper

In the ClearVoice initialization system, add your model to the model registry. The exact implementation depends on your model type, but you'll need to ensure the model name is recognized and the appropriate wrapper class is instantiated:

```python
# In the appropriate model initialization logic
elif model_name == 'NewEnhancer_SE_16K':
    from .networks import CLS_NewEnhancer_SE_16K
    model = CLS_NewEnhancer_SE_16K(args)
```

Sources: [clearvoice/demo_Numpy2Numpy.py:11-26](), [clearvoice/clearvoice/networks.py:453-481]()

### 4. Implement Decoding Functions

In `clearvoice/clearvoice/utils/decode_batch.py`, add:

```python
def decode_one_audio_batch(model, device, inputs, args):
    # ... existing code ...
    elif args.network == 'NewEnhancer_SE_16K':
        return decode_one_audio_new_enhancer_se_16k(model, device, inputs, args)
    else:
        print("No network found!")
        return

def decode_one_audio_new_enhancer_se_16k(model, device, inputs, args):
    """Decodes audio using NewEnhancer model for speech enhancement at 16kHz."""
    decode_do_segment = False
    input_len = inputs.shape[-1]
    window = int(args.sampling_rate * args.decode_window)
    stride = int(window * 0.75)
    b, t = inputs.shape
    
    # Check if segmentation is needed
    if t > args.sampling_rate * args.one_time_decode_length:
        decode_do_segment = True
    
    # Pad inputs as needed
    # Convert to tensor and move to device
    inputs = torch.from_numpy(np.float32(inputs)).to(device)
    
    if decode_do_segment:
        # Implement segmented processing with overlap handling
        # Similar to existing decode functions
        pass
    else:
        # Process entire input at once
        outputs = model(inputs).detach().cpu().numpy()
    
    return outputs[:, :input_len]
```

Sources: [clearvoice/clearvoice/utils/decode_batch.py:38-50](), [clearvoice/clearvoice/utils/decode_batch.py:126-193]()

### 5. Implement Training Procedures

For training integration, you primarily work with the network wrapper pattern. In `train/target_speaker_extraction/networks.py` for TSE models, or create similar patterns for other tasks:

```python
def __init__(self, args):
    super(network_wrapper, self).__init__()
    self.args = args

    # Add your model to the backbone selection
    if args.network_audio.backbone == 'new_enhancer':
        from models.new_enhancer.new_enhancer import NewEnhancer
        self.sep_network = NewEnhancer(args)
    # ... other models ...
    else:
        raise NameError('Wrong network selection')

def forward(self, mixture, ref=None):
    if self.args.network_audio.backbone == 'new_enhancer':
        return self.sep_network(mixture, ref)
    # ... handle other models ...
```

The training is handled by the solver classes which use the network wrapper, so you don't typically need to modify solver code directly for new models.

Sources: [train/target_speaker_extraction/networks.py:8-44](), [train/target_speaker_extraction/networks.py:59-89]()

### 6. Create Configuration Files

Create configuration files with parameters required by your model:

```yaml
# Essential parameters for inference
network: NewEnhancer_SE_16K
sampling_rate: 16000
win_len: 400
win_inc: 100
fft_len: 512
decode_window: 4
one_time_decode_length: 20
checkpoint_dir: "checkpoints/NewEnhancer_SE_16K"

# Model-specific parameters
# Add any architecture-specific configuration here
```

The configuration system automatically loads these parameters and makes them available to your model through the `args` object.

Sources: [clearvoice/clearvoice/utils/decode_batch.py:70-78](), [clearvoice/clearvoice/networks.py:141-147]()

## Checklist for Adding a New Model

Use this checklist to ensure you've completed all necessary steps:

| Step | Task | File(s) |
|------|------|---------|
| 1 | Implement model architecture | `clearvoice/clearvoice/models/<model>/*.py` |
| 2 | Create model wrapper class | `clearvoice/clearvoice/networks.py` |
| 3 | Update model initialization | ClearVoice class initialization logic |
| 4 | Implement decoding function | `clearvoice/clearvoice/utils/decode_batch.py` |
| 5 | Add to training network wrapper | `train/<task>/networks.py` |
| 6 | Implement loss function | `train/<task>/losses/loss.py` |
| 7 | Create configuration files | YAML config files |
| 8a | Test training | Training scripts |
| 8b | Test inference | `clearvoice.demo_Numpy2Numpy.py` pattern |

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Model checkpoint can't be found | Ensure the model name in `networks.py` matches the checkpoint folder name |
| Model fails to load | Check if checkpoint paths are correct; verify model structure matches saved weights |
| Training fails | Verify data loading, loss function implementation, and model architecture |
| CUDA out of memory | Reduce batch size or implement chunked processing for large inputs |
| Inconsistent results | Ensure random seeds are set; check normalization consistency |
| Poor model performance | Review loss function; test with simplified test cases; check data processing |

## Conclusion

Adding new models to ClearerVoice-Studio requires understanding the system's architecture and following a structured approach. By implementing the necessary components and ensuring proper integration with the existing framework, you can extend the system with new speech processing capabilities.

For model deployment instructions, see [Model Deployment](#5.2).

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/speech_enhancement/README.md](train/speech_enhancement/README.md)
- [train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml](train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml)
- [train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml](train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml)
- [train/speech_enhancement/config/inference/MossFormerGAN_SE_16K.yaml](train/speech_enhancement/config/inference/MossFormerGAN_SE_16K.yaml)
- [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml](train/speech_enhancement/config/train/FRCRN_SE_16K.yaml)
- [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml](train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml)
- [train/speech_enhancement/config/train/MossFormerGAN_SE_16K.yaml](train/speech_enhancement/config/train/MossFormerGAN_SE_16K.yaml)
- [train/speech_enhancement/data/cv_demand_testset_16k.scp](train/speech_enhancement/data/cv_demand_testset_16k.scp)
- [train/speech_enhancement/data/tr_demand_28_spks_16k.scp](train/speech_enhancement/data/tr_demand_28_spks_16k.scp)
- [train/speech_enhancement/dataloader/misc.py](train/speech_enhancement/dataloader/misc.py)
- [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml](train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml)

</details>



This document provides best practices and guidelines for managing YAML configurations and training parameters within ClearerVoice-Studio. Configuration management is critical for reproducible training, systematic experimentation, and maintaining consistency across different speech processing tasks.

For information about adding new models that require custom configurations, see [Adding New Models](#8.1). For deployment-specific configuration considerations, see [Model Deployment](#8.3).

## Configuration Architecture

ClearerVoice-Studio uses a hierarchical YAML-based configuration system that separates concerns between training, inference, and task-specific parameters. The configuration architecture supports multiple speech processing tasks while maintaining consistency in parameter naming and structure.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        ROOT["config/"]
        TRAIN["train/"]
        INFERENCE["inference/"]
        TSE["target_speaker_extraction/config/"]
    end
    
    subgraph "Training Configs"
        FRCRN_T["FRCRN_SE_16K.yaml"]
        MOSS_GAN_T["MossFormerGAN_SE_16K.yaml"]
        MOSS_48K_T["MossFormer2_SE_48K.yaml"]
    end
    
    subgraph "Inference Configs"
        FRCRN_I["FRCRN_SE_16K.yaml"]
        MOSS_GAN_I["MossFormerGAN_SE_16K.yaml"]
        MOSS_48K_I["MossFormer2_SE_48K.yaml"]
    end
    
    subgraph "TSE Configs"
        TSE_CONFIG["config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml"]
    end
    
    ROOT --> TRAIN
    ROOT --> INFERENCE
    ROOT --> TSE
    
    TRAIN --> FRCRN_T
    TRAIN --> MOSS_GAN_T
    TRAIN --> MOSS_48K_T
    
    INFERENCE --> FRCRN_I
    INFERENCE --> MOSS_GAN_I
    INFERENCE --> MOSS_48K_I
    
    TSE --> TSE_CONFIG
```

**Sources:** [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml:1-33](), [train/speech_enhancement/config/inference/FRCRN_SE_16K.yaml:1-21](), [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml:1-55]()

## Core Configuration Patterns

### Standard Configuration Structure

All configuration files in ClearerVoice-Studio follow a consistent structure with standardized parameter groups:

| Parameter Group | Purpose | Required Fields |
|-----------------|---------|----------------|
| Mode & Network | Task identification | `mode`, `network` |
| Signal Processing | FFT and audio parameters | `sampling_rate`, `win_type`, `win_len`, `win_inc`, `fft_len` |
| Training | Optimization parameters | `init_learning_rate`, `max_epoch`, `batch_size` |
| Data | Dataset and loading | `tr_list`, `cv_list`, `num_workers` |
| Hardware | Compute configuration | `use_cuda`, `num_gpu` |
| Logging | Reproducibility | `seed`, `checkpoint_dir` |

### Configuration Loading Mechanism

The configuration system uses a centralized loading mechanism through the `read_and_config_file` function:

```mermaid
graph LR
    subgraph "Configuration Loading"
        CONFIG_FILE["YAML Config File"]
        READER["read_and_config_file()"]
        DATA_LISTS["Data Lists (.scp)"]
        PROCESSED["Processed Config"]
    end
    
    subgraph "Data Processing"
        SCP_PARSER["SCP File Parser"]
        PATH_VALIDATION["Path Validation"]
        SAMPLE_DICT["Sample Dictionary"]
    end
    
    CONFIG_FILE --> READER
    DATA_LISTS --> SCP_PARSER
    READER --> PROCESSED
    SCP_PARSER --> PATH_VALIDATION
    PATH_VALIDATION --> SAMPLE_DICT
    SAMPLE_DICT --> PROCESSED
```

**Sources:** [train/speech_enhancement/dataloader/misc.py:15-41]()

## Task-Specific Configuration Management

### Speech Enhancement Configuration

Speech enhancement models use a standardized parameter set optimized for different sampling rates and architectures:

**16kHz Models:**
- `FRCRN_SE_16K`: Uses Hanning window with 640-point FFT [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml:8-11]()
- `MossFormerGAN_SE_16K`: Uses Hamming window with 400-point FFT [train/speech_enhancement/config/train/MossFormerGAN_SE_16K.yaml:8-11]()

**48kHz Models:**
- `MossFormer2_SE_48K`: Uses Hamming window with 1920-point FFT and mel-spectrogram features [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:8-12]()

### Target Speaker Extraction Configuration

TSE configurations introduce additional complexity with nested parameter structures:

```mermaid
graph TB
    subgraph "TSE Configuration Structure"
        ROOT_TSE["Root Parameters"]
        NET_REF["network_reference"]
        NET_AUDIO["network_audio"]
    end
    
    subgraph "Reference Network"
        CUE["cue: lip/speech/gesture/EEG"]
        BACKBONE_REF["backbone: resnet18/shufflenetV2"]
        EMB_SIZE["emb_size: 256"]
    end
    
    subgraph "Audio Network"
        BACKBONE_AUDIO["backbone: av_tfgridnet_isam"]
        LAYERS["n_layers: 6"]
        LSTM["lstm_hidden_units: 192"]
        ATTN["attn_n_head: 4"]
        ISAM["isam: 1"]
    end
    
    ROOT_TSE --> NET_REF
    ROOT_TSE --> NET_AUDIO
    
    NET_REF --> CUE
    NET_REF --> BACKBONE_REF
    NET_REF --> EMB_SIZE
    
    NET_AUDIO --> BACKBONE_AUDIO
    NET_AUDIO --> LAYERS
    NET_AUDIO --> LSTM
    NET_AUDIO --> ATTN
    NET_AUDIO --> ISAM
```

**Sources:** [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml:25-47]()

## Data Configuration Management

### SCP File Format

Data configuration uses Script (SCP) files that define input-output pairs for training and validation:

**Training Data Format:**
```
/path/to/noisy/audio.wav /path/to/clean/audio.wav [duration]
```

**Validation Data Format:**
```
/path/to/test/noisy.wav /path/to/test/clean.wav
```

The `read_and_config_file` function processes these formats automatically, supporting both 2-column and 3-column formats [train/speech_enhancement/dataloader/misc.py:36-40]().

### Data Path Management

Best practices for data path configuration:

1. **Absolute Paths**: Use absolute paths in SCP files for consistency across environments
2. **Path Validation**: The system validates file existence during loading
3. **Format Support**: Supports WAV and FLAC formats with automatic detection

**Sources:** [train/speech_enhancement/data/tr_demand_28_spks_16k.scp:1-10](), [train/speech_enhancement/data/cv_demand_testset_16k.scp:1-10]()

## Configuration Best Practices

### Parameter Naming Conventions

| Convention | Example | Usage |
|------------|---------|-------|
| Snake case | `init_learning_rate` | All parameter names |
| Descriptive names | `one_time_decode_length` | Self-documenting parameters |
| Hierarchical grouping | `network_reference.cue` | Nested configurations |
| Boolean integers | `use_cuda: 1` | Binary flags (1/0 instead of true/false) |

### Configuration Validation

Essential validation patterns:

1. **Required Fields**: Ensure all mandatory parameters are present
2. **Type Checking**: Validate parameter types (int, float, string)
3. **Range Validation**: Check parameter ranges (e.g., `batch_size > 0`)
4. **Path Validation**: Verify file and directory paths exist
5. **Model Compatibility**: Ensure parameters match model requirements

### Environment-Specific Configuration

```mermaid
graph LR
    subgraph "Configuration Management Strategy"
        BASE["Base Config"]
        ENV_DEV["Development Override"]
        ENV_PROD["Production Override"]
        FINAL["Final Config"]
    end
    
    subgraph "Override Parameters"
        PATHS["Data Paths"]
        RESOURCES["Compute Resources"]
        LOGGING["Logging Levels"]
        CHECKPOINTS["Checkpoint Directories"]
    end
    
    BASE --> ENV_DEV
    BASE --> ENV_PROD
    ENV_DEV --> FINAL
    ENV_PROD --> FINAL
    
    FINAL --> PATHS
    FINAL --> RESOURCES
    FINAL --> LOGGING
    FINAL --> CHECKPOINTS
```

### Reproducibility Guidelines

1. **Seed Management**: Always set `seed` parameter for reproducible results [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml:24]()
2. **Version Control**: Track configuration files in version control
3. **Parameter Documentation**: Comment complex parameter choices
4. **Checkpoint Naming**: Use descriptive checkpoint directory names [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:4]()

### Performance Optimization

Critical parameters for performance tuning:

| Parameter | Impact | Recommended Values |
|-----------|--------|-------------------|
| `batch_size` | Memory usage and convergence | 1-8 depending on GPU memory |
| `num_workers` | Data loading speed | 2-8 based on CPU cores |
| `accu_grad` | Effective batch size | 1 for standard training |
| `max_length` | Memory efficiency | 1-4 seconds for speech tasks |

**Sources:** [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml:27-31](), [train/speech_enhancement/config/train/MossFormer2_SE_48K.yaml:30-34]()

## Configuration Maintenance

### Regular Maintenance Tasks

1. **Parameter Auditing**: Regularly review and clean unused parameters
2. **Path Updates**: Update dataset paths when data locations change
3. **Performance Monitoring**: Track training performance with different configurations
4. **Documentation Updates**: Keep parameter documentation current

### Migration Strategies

When updating configurations:

1. **Backward Compatibility**: Maintain support for existing parameter names
2. **Deprecation Warnings**: Provide warnings for deprecated parameters
3. **Validation Scripts**: Create scripts to validate configuration integrity
4. **Testing**: Test configurations with small datasets before full training runs

**Sources:** [train/speech_enhancement/config/train/FRCRN_SE_16K.yaml:1-33](), [train/speech_enhancement/config/inference/MossFormer2_SE_48K.yaml:1-23](), [train/target_speaker_extraction/config/config_VoxCeleb2_lip_tfgridnet-isam_3spk.yaml:1-55]()

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asset/dingtalk.png](asset/dingtalk.png)
- [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth](clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth)
- [clearvoice/clearvoice/models/mossformer2_sr/__init__.py](clearvoice/clearvoice/models/mossformer2_sr/__init__.py)
- [clearvoice/clearvoice/models/mossformer2_ss/__init__.py](clearvoice/clearvoice/models/mossformer2_ss/__init__.py)
- [clearvoice/pyproject.toml](clearvoice/pyproject.toml)

</details>



This document provides guidelines for deploying ClearerVoice-Studio models to production environments. It covers package distribution, model loading strategies, configuration management, and integration patterns for the ClearVoice unified inference platform.

For information about model architectures and training, see [Model Architectures](#6). For development setup and configuration management, see [Configuration Management](#8.2).

## Package Distribution

ClearerVoice-Studio models are distributed through the `clearvoice` Python package, which provides a unified interface for speech processing tasks. The package follows standard Python packaging conventions for easy deployment.

### PyPI Distribution

The main distribution mechanism uses Python's packaging infrastructure defined in `pyproject.toml`. The package includes all necessary dependencies and configuration files for model deployment.

```mermaid
graph TB
    subgraph "Distribution Sources"
        PYPI["PyPI Package<br/>clearvoice==0.1.2"]
        GITHUB["GitHub Repository<br/>modelscope/ClearerVoice-Studio"]
    end
    
    subgraph "Installation Methods"
        PIP["pip install clearvoice"]
        DEV["pip install -e ."]
    end
    
    subgraph "Package Contents"
        CORE["clearvoice.ClearVoice<br/>Main Interface"]
        MODELS["clearvoice.models.*<br/>Model Implementations"]
        CONFIG["clearvoice.config/**/*.yaml<br/>Configuration Files"]
        ASSETS["Model Weights<br/>.pth files"]
    end
    
    PYPI --> PIP
    GITHUB --> DEV
    PIP --> CORE
    PIP --> MODELS
    PIP --> CONFIG
    PIP --> ASSETS
    DEV --> CORE
    DEV --> MODELS
    DEV --> CONFIG
    DEV --> ASSETS
```

**Sources:** [clearvoice/pyproject.toml:1-57]()

### Dependency Management

The package includes comprehensive dependency specifications for production deployment, including specific version constraints for critical components like `torch`, `librosa`, and `numpy`.

| Dependency Category | Key Packages | Version Constraints |
|-------------------|--------------|-------------------|
| Deep Learning | `torch>=2.0.1`, `torchaudio>=2.0.2` | Fixed minimum versions |
| Audio Processing | `librosa==0.10.2.post1`, `soundfile==0.12.1` | Exact versions |
| Computer Vision | `opencv-python==4.10.0.84`, `torchvision` | Specific versions |
| Model Hosting | `huggingface-hub>=0.26.2` | Minimum version |

**Sources:** [clearvoice/pyproject.toml:21-43]()

## Model Storage and Loading

ClearerVoice-Studio supports multiple model storage backends and provides automated model downloading and caching mechanisms for production deployments.

### Model Storage Architecture

```mermaid
graph LR
    subgraph "Remote Storage"
        HF["HuggingFace Hub<br/>huggingface.co/models"]
        MS["ModelScope<br/>modelscope.cn/models"]
        CUSTOM["Custom URLs<br/>Direct Downloads"]
    end
    
    subgraph "Local Cache"
        CACHE["~/.cache/clearvoice/<br/>Downloaded Models"]
        LOCAL["Local Model Files<br/>.pth, .yaml"]
    end
    
    subgraph "ClearVoice Loader"
        DOWNLOAD["gdown, huggingface-hub<br/>Download Managers"]
        VALIDATOR["Model Validation<br/>Checksum Verification"]
        LOADER["torch.load()<br/>Model Instantiation"]
    end
    
    HF --> DOWNLOAD
    MS --> DOWNLOAD
    CUSTOM --> DOWNLOAD
    DOWNLOAD --> CACHE
    CACHE --> VALIDATOR
    LOCAL --> VALIDATOR
    VALIDATOR --> LOADER
    LOADER --> CVCLASS["ClearVoice Instance"]
```

**Sources:** [clearvoice/pyproject.toml:23-24](), [clearvoice/clearvoice/models/av_mossformer2_tse/faceDetector/s3fd/sfd_face.pth:1-10]()

### Model Loading Strategies

The deployment system supports different model loading strategies based on the deployment environment and performance requirements:

1. **Lazy Loading**: Models are loaded on first use to minimize startup time
2. **Preloading**: All required models are loaded during initialization
3. **Dynamic Loading**: Models are loaded based on runtime task requirements
4. **Cached Loading**: Previously loaded models are reused across requests

## Configuration Management

Model deployment configurations are managed through YAML files that specify model parameters, hardware settings, and deployment-specific options.

### Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        TASK_CONFIG["Task Configs<br/>config/**/*.yaml"]
        MODEL_CONFIG["Model Configs<br/>Model-specific parameters"]
        DEPLOY_CONFIG["Deployment Configs<br/>Hardware, batch sizes"]
    end
    
    subgraph "Configuration Loading"
        YAML_PARSER["yamlargparse<br/>Configuration Parser"]
        ENV_OVERRIDE["Environment Variables<br/>Runtime Overrides"]
        CLI_ARGS["Command Line Arguments<br/>Dynamic Parameters"]
    end
    
    subgraph "Configuration Application"
        MODEL_INIT["Model Initialization<br/>Architecture parameters"]
        RUNTIME_PARAMS["Runtime Parameters<br/>Batch size, device"]
        INFERENCE_CONFIG["Inference Settings<br/>Processing options"]
    end
    
    TASK_CONFIG --> YAML_PARSER
    MODEL_CONFIG --> YAML_PARSER
    DEPLOY_CONFIG --> YAML_PARSER
    YAML_PARSER --> MODEL_INIT
    ENV_OVERRIDE --> RUNTIME_PARAMS
    CLI_ARGS --> INFERENCE_CONFIG
```

**Sources:** [clearvoice/pyproject.toml:42](), [clearvoice/pyproject.toml:49]()

## Deployment Architectures

ClearerVoice-Studio supports multiple deployment patterns to accommodate different production requirements and infrastructure constraints.

### Standalone Deployment

```mermaid
graph TB
    subgraph "Application Layer"
        CLIENT["Client Application"]
        API["REST API / CLI"]
    end
    
    subgraph "ClearVoice Instance"
        CV_CORE["ClearVoice.__init__()<br/>Model Loading"]
        CV_CALL["ClearVoice.__call__()<br/>Inference Pipeline"]
        CV_WRITE["ClearVoice.write()<br/>Output Generation"]
    end
    
    subgraph "Model Layer"
        FRCRN["FRCRN_SE_16K<br/>Enhancement Model"]
        MOSS_SE["MossFormer2_SE_48K<br/>Enhancement Model"]
        MOSS_SS["MossFormer2_SS_16K<br/>Separation Model"]
        AV_TSE["AV_MossFormer2_TSE_16K<br/>Extraction Model"]
    end
    
    subgraph "Hardware Resources"
        GPU["CUDA GPU<br/>torch.cuda.is_available()"]
        CPU["CPU Fallback<br/>torch.device('cpu')"]
        MEMORY["System Memory<br/>Model Caching"]
    end
    
    CLIENT --> API
    API --> CV_CORE
    CV_CORE --> CV_CALL
    CV_CALL --> CV_WRITE
    CV_CALL --> FRCRN
    CV_CALL --> MOSS_SE
    CV_CALL --> MOSS_SS
    CV_CALL --> AV_TSE
    FRCRN --> GPU
    MOSS_SE --> GPU
    MOSS_SS --> CPU
    AV_TSE --> MEMORY
```

**Sources:** [clearvoice/pyproject.toml:8-11]()

### Microservice Deployment

For scalable production deployments, ClearVoice can be deployed as microservices with dedicated model servers:

| Deployment Pattern | Use Case | Benefits | Considerations |
|-------------------|----------|----------|---------------|
| Single Instance | Development, Small Scale | Simple setup, Low overhead | Limited concurrency |
| Model-per-Service | High Throughput | Specialized resources, Horizontal scaling | Complex orchestration |
| Shared Model Pool | Balanced Workload | Resource efficiency, Load balancing | Memory management |
| Edge Deployment | Low Latency | Reduced network overhead | Limited model capacity |

## Integration Points

The deployment system provides multiple integration points for embedding ClearVoice into different application architectures.

### API Integration

```mermaid
graph LR
    subgraph "External Systems"
        WEB_APP["Web Applications"]
        MOBILE["Mobile Apps"]
        IOT["IoT Devices"]
        BATCH["Batch Processing"]
    end
    
    subgraph "Integration Layer"
        REST_API["REST API<br/>HTTP/JSON"]
        GRPC["gRPC Service<br/>Protocol Buffers"]
        PYTHON_API["Python API<br/>Direct Import"]
        CLI["Command Line<br/>Shell Integration"]
    end
    
    subgraph "ClearVoice Core"
        TASK_ROUTER["Task Router<br/>task parameter"]
        MODEL_SELECTOR["Model Selector<br/>model_names parameter"]
        PROCESSOR["Audio Processor<br/>decode_one_audio_batch()"]
    end
    
    WEB_APP --> REST_API
    MOBILE --> GRPC
    IOT --> CLI
    BATCH --> PYTHON_API
    
    REST_API --> TASK_ROUTER
    GRPC --> TASK_ROUTER
    PYTHON_API --> TASK_ROUTER
    CLI --> TASK_ROUTER
    
    TASK_ROUTER --> MODEL_SELECTOR
    MODEL_SELECTOR --> PROCESSOR
```

**Sources:** [clearvoice/pyproject.toml:11]()

### Input/Output Formats

The deployment system supports multiple input and output formats for flexible integration:

| Format Category | Supported Types | Use Cases |
|----------------|----------------|-----------|
| Audio Input | WAV, MP3, FLAC, M4A | Direct audio processing |
| Video Input | AVI, MP4, MOV, WEBM | Audio-visual tasks |
| Programmatic | NumPy arrays, Tensors | Embedded applications |
| Streaming | Real-time buffers | Live processing |

## Hardware Considerations

Model deployment requires careful consideration of hardware resources and performance optimization strategies.

### Resource Requirements

```mermaid
graph TB
    subgraph "Compute Resources"
        GPU_MEM["GPU Memory<br/>Model weights + activations"]
        CPU_CORES["CPU Cores<br/>Preprocessing + fallback"]
        SYSTEM_RAM["System RAM<br/>Audio buffers + caching"]
    end
    
    subgraph "Model Categories"
        SE_16K["Speech Enhancement 16kHz<br/>~100MB GPU memory"]
        SE_48K["Speech Enhancement 48kHz<br/>~500MB GPU memory"]
        SS_MODELS["Speech Separation<br/>~300MB GPU memory"]
        TSE_MODELS["Target Speaker Extraction<br/>~800MB GPU memory"]
    end
    
    subgraph "Optimization Strategies"
        QUANTIZATION["Model Quantization<br/>INT8, FP16 precision"]
        BATCHING["Dynamic Batching<br/>Multiple inputs"]
        CACHING["Model Caching<br/>Persistent loading"]
    end
    
    GPU_MEM --> SE_16K
    GPU_MEM --> SE_48K
    GPU_MEM --> SS_MODELS
    GPU_MEM --> TSE_MODELS
    
    SE_16K --> QUANTIZATION
    SE_48K --> BATCHING
    SS_MODELS --> CACHING
    TSE_MODELS --> QUANTIZATION
```

**Sources:** [clearvoice/pyproject.toml:37-40]()

### Device Management

The deployment system automatically detects and utilizes available hardware resources:

1. **GPU Detection**: Uses `torch.cuda.is_available()` for CUDA availability
2. **CPU Fallback**: Automatically falls back to CPU when GPU is unavailable
3. **Memory Management**: Implements model caching and cleanup strategies
4. **Multi-GPU Support**: Can distribute models across multiple GPUs

**Sources:** [clearvoice/pyproject.toml:37-40]()