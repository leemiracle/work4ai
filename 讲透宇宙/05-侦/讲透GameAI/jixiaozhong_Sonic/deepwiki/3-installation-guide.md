<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 3 Installation Guide · fetched 2026-11-12 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt
- src/utils/util.py

</details>



This guide provides step-by-step instructions for installing Sonic, an audio-driven portrait animation system. For specific details about model files, see [Model Downloads](#3.1). For detailed environment configuration, see [Environment Setup](#3.2).

## System Requirements

Before installing Sonic, ensure your system meets these requirements:

```mermaid
graph TD
    req["System Requirements"] --> hw["Hardware Requirements"]
    req --> sw["Software Requirements"]
    hw --> gpu["NVIDIA GPU with CUDA support"]
    hw --> mem["32GB GPU memory (recommended)"]
    hw --> disk["~10GB disk space for models"]
    sw --> os["Linux OS (tested)"]
    sw --> py["Python 3.8+"]
    sw --> cuda["CUDA Toolkit compatible with PyTorch 2.2.1"]
```

**Hardware Requirements:**
- NVIDIA GPU with CUDA support
- 32GB GPU memory recommended (as tested in official implementation)
- Approximately 10GB disk space for model storage

**Software Requirements:**
- Linux operating system (officially tested)
- Python 3.8 or higher
- CUDA Toolkit compatible with PyTorch 2.2.1

Sources: [README.md:57-60]()

## Installation Process Overview

The complete installation process consists of these key steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Model Checkpoints"]
    D --> E["Verify Installation with demo.py"]
```

## Step 1: Clone the Repository

Begin by cloning the Sonic repository from GitHub:

```bash
git clone https://github.com/jixiaozhong/Sonic.git
cd Sonic
```

## Step 2: Install Dependencies

Sonic requires specific Python packages listed in `requirements.txt`. Install them using pip:

```bash
pip install -r requirements.txt
```

Key dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| diffusers | 0.29.0 | Diffusion models for image generation |
| torch | 2.2.1 | PyTorch deep learning framework |
| torchaudio | 2.2.1 | Audio processing for PyTorch |
| torchvision | 0.17.1 | Computer vision utilities |
| transformers | 4.43.2 | Hugging Face Transformers library |
| imageio | 2.31.1 | Image I/O operations |
| gradio | 3.50.0 | Web interface framework |
| omegaconf | 2.3.0 | Configuration management |
| librosa | 0.10.2.post1 | Audio analysis |
| einops | 0.7.0 | Tensor manipulation |

Sources: [requirements.txt:1-12](), [README.md:66-69]()

## Step 3: Download Model Checkpoints

Sonic uses multiple model checkpoints that must be organized in a specific directory structure:

```mermaid
graph TD
    sonic["Sonic Repository"] --> checkpoints["checkpoints/"]
    checkpoints --> sonic_models["Sonic/"]
    sonic_models --> a2b["audio2bucket.pth"]
    sonic_models --> a2t["audio2token.pth"]
    sonic_models --> unet["unet.pth"]
    checkpoints --> svd["stable-video-diffusion-img2vid-xt/"]
    checkpoints --> whisper["whisper-tiny/"]
    checkpoints --> rife["RIFE/"]
    rife --> flownet["flownet.pkl"]
    checkpoints --> yolo["yoloface_v5m.pt"]
```

Download the models using the Hugging Face CLI:

```bash
# Install Hugging Face CLI
python -m pip install "huggingface_hub[cli]"

# Download models
huggingface-cli download LeonJoe13/Sonic --local-dir checkpoints
huggingface-cli download stabilityai/stable-video-diffusion-img2vid-xt --local-dir checkpoints/stable-video-diffusion-img2vid-xt
huggingface-cli download openai/whisper-tiny --local-dir checkpoints/whisper-tiny
```

Alternatively, you can manually download the models from:
- Sonic pretrained models (Google Drive link in README)
- Stable Video Diffusion (SVD-XT) from Hugging Face
- Whisper Tiny from Hugging Face

Sources: [README.md:70-95]()

## Step 4: Verify Installation

After completing the installation, verify that Sonic is functioning correctly by running the demonstration script:

```bash
python demo.py '/path/to/input_image' '/path/to/input_audio' '/path/to/output_video'
```

For example:
```bash
python demo.py examples/image/anime1.png examples/audio/sample.wav output/animated_portrait.mp4
```

If successful, this will generate an animated portrait video in the specified output location.

Sources: [README.md:98-104]()

## Model Components and Their Roles

The following diagram illustrates how the downloaded models relate to the functional components of the Sonic system:

```mermaid
graph TD
    subgraph "Audio Processing"
        audio["Input Audio"] --> a2b_model["audio2bucket.pth 
        (Audio Feature Extraction)"]
        audio --> a2t_model["audio2token.pth
        (Audio Tokenization)"]
        audio --> whisper_model["whisper-tiny/
        (Speech Recognition)"]
    end
    
    subgraph "Image Processing"
        image["Input Image"] --> yolo["yoloface_v5m.pt
        (Face Detection)"]
        yolo --> unet_model["unet.pth
        (Frame Generation)"]
    end
    
    subgraph "Video Generation"
        a2b_model --> unet_model
        a2t_model --> unet_model
        whisper_model --> unet_model
        unet_model --> svd_model["stable-video-diffusion-img2vid-xt/
        (Video Enhancement)"]
        svd_model --> rife_model["flownet.pkl
        (Frame Interpolation)"]
        rife_model --> output["Animated Portrait Video"]
    end
```

This diagram shows how each model contributes to the Sonic pipeline, from processing audio and image inputs to generating the final animated portrait video.

Sources: [README.md:70-86]()

## Troubleshooting Common Installation Issues

| Issue | Possible Solution |
|-------|------------------|
| CUDA not found | Verify NVIDIA drivers are installed and CUDA is compatible with PyTorch 2.2.1 |
| Out of memory errors | Use a GPU with more memory or adjust batch sizes in configuration |
| Missing model files | Ensure all models are downloaded to the correct locations in the directory structure |
| Import errors | Verify all dependencies are installed correctly with the specified versions |

## Next Steps

Once installation is complete, you can:
- Learn how to use Sonic through the [Usage Guide](#4)
- Configure system parameters via [Configuration Options](#5)
- Explore example animations in the [Example Gallery](#6)

Sources: [README.md:57-104](), [src/utils/util.py:1-67]()

---

