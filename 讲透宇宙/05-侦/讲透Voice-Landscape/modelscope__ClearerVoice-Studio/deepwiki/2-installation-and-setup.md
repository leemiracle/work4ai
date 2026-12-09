<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 2 Installation and Setup · fetched 2026-12-09 -->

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

