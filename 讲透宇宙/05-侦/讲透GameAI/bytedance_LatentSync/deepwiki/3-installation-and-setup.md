<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 3 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- setup_env.sh

</details>



This page provides comprehensive instructions for installing and configuring the LatentSync environment. LatentSync is an end-to-end lip-sync method based on audio-conditioned latent diffusion models. This guide covers the required dependencies, environment setup, and checkpoint configurations needed to run both inference and training workflows.

For information about using the system after installation, see [Inference](#6), and for training your own models, see [Training](#5).

## System Requirements

Before installing LatentSync, ensure your system meets the following requirements:

### Hardware Requirements

| Component | Minimum Requirement | Recommended Specification |
|-----------|---------------------|---------------------------|
| GPU | NVIDIA GPU with 8GB VRAM | NVIDIA GPU with 20GB+ VRAM (for training) |
| RAM | 16GB | 32GB |
| Storage | 10GB free space | 100GB+ free space (for datasets) |
| CPU | 4+ cores | 8+ cores |

### Software Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| CUDA | 12.1 | GPU acceleration |
| Python | 3.10.13 | Runtime environment |
| ffmpeg | Latest | Video processing |

Sources: [README.md:85-103](), [requirements.txt]()

## Installation Process Overview

**Setup Script Execution Flow**

```mermaid
flowchart TD
    start["setup_env.sh"] --> conda_env["conda create -y -n latentsync python=3.10.13"]
    conda_env --> activate["conda activate latentsync"]
    activate --> ffmpeg_install["conda install -y -c conda-forge ffmpeg"]
    ffmpeg_install --> pip_install["pip install -r requirements.txt"]
    pip_install --> opencv_deps["sudo apt -y install libgl1"]
    opencv_deps --> hf_download1["huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt"]
    hf_download1 --> hf_download2["huggingface-cli download ByteDance/LatentSync-1.6 latentsync_unet.pt"]
    
    subgraph "File System Setup"
        hf_download2 --> checkpoints_dir["./checkpoints/"]
        checkpoints_dir --> whisper_dir["./checkpoints/whisper/"]
        whisper_dir --> model_files["latentsync_unet.pt, whisper/tiny.pt"]
    end
    
    subgraph "Verification Targets"
        model_files --> gradio_app["gradio_app.py"]
        model_files --> inference_sh["inference.sh"]
        model_files --> LipsyncPipeline["LipsyncPipeline class"]
    end
```

**Critical Installation Components**

| Setup Stage | File/Command | Code Entity | Purpose |
|-------------|--------------|-------------|---------|
| Environment | `conda create -n latentsync` | Python 3.10.13 | Runtime environment |
| Dependencies | `pip install -r requirements.txt` | All package imports | Package installation |
| Models | `huggingface-cli download` | `checkpoints/latentsync_unet.pt` | UNet3D weights |
| Models | `huggingface-cli download` | `checkpoints/whisper/tiny.pt` | Audio encoder weights |

Sources: [setup_env.sh:1-18]()

## Setting Up the Environment

LatentSync provides two methods for environment setup: an automated script for convenience or manual installation for more control.

### Method 1: Using the Setup Script (Recommended)

The repository includes a setup script that automates the entire installation process:

1. Clone the repository (if you haven't already):
   ```bash
   git clone https://github.com/bytedance/LatentSync.git
   cd LatentSync
   ```

2. Run the setup script:
   ```bash
   source setup_env.sh
   ```

This script will:
- Create a new conda environment named `latentsync` with Python 3.10.13
- Install ffmpeg via conda
- Install all required Python dependencies from `requirements.txt`
- Install system dependencies for OpenCV
- Download the required model checkpoints from HuggingFace

Sources: [setup_env.sh:1-18](), [README.md:87-91]()

### Method 2: Manual Installation

If you prefer to install components manually or encounter issues with the setup script:

1. Create and activate a conda environment:
   ```bash
   conda create -y -n latentsync python=3.10.13
   conda activate latentsync
   ```

2. Install ffmpeg:
   ```bash
   conda install -y -c conda-forge ffmpeg
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install OpenCV system dependencies (if on Ubuntu/Debian):
   ```bash
   sudo apt -y install libgl1
   ```

Sources: [setup_env.sh:3-14](), [requirements.txt:1-25]()

## Python Dependencies

**Dependency Installation Flow with Code Entities**

```mermaid
graph TD
    subgraph "Core ML Framework"
        torch["torch==2.5.1"] --> UNet3DConditionModel["UNet3DConditionModel"]
        torchvision["torchvision==0.20.1"] --> image_transforms["Image Transforms"]
        diffusers["diffusers==0.32.2"] --> DDIMScheduler["DDIMScheduler"]
        diffusers --> AutoencoderKL["AutoencoderKL"]
        transformers["transformers==4.48.0"] --> WhisperModel["WhisperModel"]
    end
    
    subgraph "Video Processing Pipeline"
        decord["decord==0.6.0"] --> video_loading["Video Loading in preprocess/"]
        opencv_python["opencv-python==4.9.0.80"] --> face_alignment["Face Alignment Utils"]
        ffmpeg_python["ffmpeg-python==0.2.0"] --> video_conversion["Video Format Conversion"]
        scenedetect["scenedetect==0.6.1"] --> scene_segmentation["Scene Segmentation"]
    end
    
    subgraph "Audio Processing"
        librosa["librosa==0.10.1"] --> audio_features["Audio Feature Extraction"]
        python_speech_features["python_speech_features==0.6"] --> Audio2Feature["Audio2Feature Class"]
        transformers --> whisper_encoder["Whisper Audio Encoder"]
    end
    
    subgraph "Face Processing Stack"
        face_alignment["face-alignment==1.4.1"] --> landmark_detection["Landmark Detection"]
        mediapipe["mediapipe==0.10.11"] --> face_detection["Face Detection"]
        insightface["insightface==0.7.3"] --> face_recognition["Face Recognition Models"]
        onnxruntime_gpu["onnxruntime-gpu==1.21.0"] --> onnx_inference["ONNX Model Inference"]
    end
    
    subgraph "User Interfaces"
        gradio["gradio==5.24.0"] --> gradio_app["gradio_app.py"]
        huggingface_hub["huggingface-hub==0.30.2"] --> model_download["Model Checkpoint Download"]
    end
    
    subgraph "Training & Optimization"
        accelerate["accelerate==0.26.1"] --> distributed_training["Distributed Training"]
        lpips["lpips==0.1.4"] --> perceptual_loss["Perceptual Loss Computation"]
        kornia["kornia==0.8.0"] --> image_augmentation["Image Augmentation"]
        DeepCache["DeepCache==0.1.1"] --> inference_speedup["Inference Speedup"]
    end
```

**Key Dependencies and Their Code Integration**

| Package | Version | Primary Code Integration | Purpose |
|---------|---------|--------------------------|---------|
| `torch` | 2.5.1 | `UNet3DConditionModel`, `AutoencoderKL` | Core PyTorch models |
| `diffusers` | 0.32.2 | `DDIMScheduler`, `LipsyncPipeline` | Diffusion framework |
| `transformers` | 4.48.0 | `WhisperModel`, `Audio2Feature` | Audio processing |
| `decord` | 0.6.0 | Video loading in `preprocess/` | Fast video decoding |
| `opencv-python` | 4.9.0.80 | Face alignment utilities | Computer vision |
| `gradio` | 5.24.0 | `gradio_app.py` | Web interface |
| `insightface` | 0.7.3 | Face recognition models | Face processing |
| `accelerate` | 0.26.1 | Training scripts | Distributed training |

Sources: [requirements.txt:1-26]()

## Downloading Model Checkpoints

LatentSync requires pre-trained model checkpoints to function. The setup script automatically downloads these, but you can also download them manually.

### Automatic Download (via setup script)

The `setup_env.sh` script downloads the required checkpoints automatically:
```bash
huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt --local-dir checkpoints
huggingface-cli download ByteDance/LatentSync-1.6 latentsync_unet.pt --local-dir checkpoints
```

### Manual Download

You can manually download the checkpoints from the HuggingFace repository:

1. Visit the [ByteDance/LatentSync-1.6](https://huggingface.co/ByteDance/LatentSync-1.6) repository
2. Download `latentsync_unet.pt` and `whisper/tiny.pt`
3. Place them in the `checkpoints` directory with the following structure:
   ```
   ./checkpoints/
   |-- latentsync_unet.pt
   |-- whisper
   |   `-- tiny.pt
   ```

For training, you may also need the SyncNet checkpoint:
```bash
huggingface-cli download ByteDance/LatentSync-1.6 stable_syncnet.pt --local-dir checkpoints
```

Sources: [setup_env.sh:17-18]()

## Directory Structure After Setup

**Post-Installation Directory Layout with Code Entities**

```
LatentSync/
├── checkpoints/                    # Model weights directory
│   ├── latentsync_unet.pt          # UNet3DConditionModel weights
│   ├── stable_syncnet.pt           # StableSyncNet weights (optional)
│   └── whisper/
│       └── tiny.pt                 # WhisperModel weights
├── configs/                        # YAML configuration files
│   └── unet/                       # UNet training configs
│       ├── stage1.yaml             # Stage 1 training config
│       ├── stage2.yaml             # Stage 2 training config
│       └── stage2_efficient.yaml   # Memory-efficient config
├── latentsync/                     # Core source code
│   ├── models/                     # Model implementations
│   │   ├── unet.py                 # UNet3DConditionModel
│   │   └── syncnet.py              # StableSyncNet
│   ├── pipelines/                  # Inference pipelines
│   │   └── lipsync.py              # LipsyncPipeline
│   └── utils/                      # Utility functions
├── preprocess/                     # Data preprocessing
├── scripts/                        # Training and inference scripts
│   ├── train_unet.py               # UNet training script
│   └── inference.py                # Inference script
├── requirements.txt                # Python dependencies
├── setup_env.sh                    # Automated setup script
├── inference.sh                    # CLI inference wrapper
└── gradio_app.py                   # Gradio web interface
```

**Key Code Entity Locations**

| Directory | Primary Classes/Functions | Purpose |
|-----------|---------------------------|---------|
| `latentsync/models/` | `UNet3DConditionModel`, `StableSyncNet` | Model definitions |
| `latentsync/pipelines/` | `LipsyncPipeline` | Inference pipeline |
| `scripts/` | `train_unet.py`, `inference.py` | Main execution scripts |
| `checkpoints/` | Model weights files | Pre-trained parameters |
| `configs/unet/` | YAML configuration files | Training hyperparameters |

Sources: [setup_env.sh:17-18]()

## Verifying Installation

To verify that your installation was successful, you can run a simple inference test:

### Option 1: Using the Gradio Web Interface

```bash
python gradio_app.py
```

This should start a web server without errors and open a browser window with the LatentSync interface.

### Option 2: Using the Command Line

```bash
./inference.sh
```

This script runs the inference pipeline on a sample video.

If either of these commands runs without errors, your installation is working correctly.

Sources: [README.md:108-122]()

## Hardware-Specific Configurations

LatentSync has different resource requirements depending on your use case:

| Operation | VRAM Requirement | Configuration |
|-----------|------------------|---------------|
| Inference | 7.8 GB | Default |
| Training (Stage 1) | 23 GB | configs/unet/stage1.yaml |
| Training (Stage 2) | 30 GB | configs/unet/stage2.yaml |
| Training (Stage 2 Efficient) | 20 GB | configs/unet/stage2_efficient.yaml |

For users with consumer-grade GPUs like RTX 3090 (24GB VRAM), the efficient training configuration is recommended.

Sources: [README.md:106](), [README.md:164-168]()

## Troubleshooting Common Issues

### CUDA Version Mismatch

**Symptom**: Error messages about CUDA version incompatibility  
**Solution**: Ensure you have CUDA 12.1 installed, or modify the PyTorch installation in [requirements.txt:1-3]() to match your CUDA version.

### Missing System Libraries

**Symptom**: `ImportError` when importing OpenCV  
**Solution**: Install missing system libraries:
```bash
sudo apt install libgl1-mesa-glx
```

### Checkpoint Download Issues

**Symptom**: "Unable to download model" errors  
**Solution**: 
- Ensure you have a stable internet connection
- Install or update huggingface-cli: `pip install -U huggingface_hub`
- Try manual download from the HuggingFace website

### Out of Memory Errors During Training

**Symptom**: CUDA out of memory errors when training  
**Solution**: 
- Use the efficient configuration: `configs/unet/stage2_efficient.yaml`
- Reduce batch size in the configuration file
- Use gradient accumulation by increasing `gradient_accumulation_steps`

Sources: [README.md:164-168](), [requirements.txt:1-3]()

## Next Steps

After successful installation, you can:

1. Run inference on your videos - see [Inference](#6)
2. Process your own dataset for training - see [Data Preprocessing Pipeline](#4)
3. Train your own models - see [Training](#5)

Sources: [README.md:104-198]()

---

