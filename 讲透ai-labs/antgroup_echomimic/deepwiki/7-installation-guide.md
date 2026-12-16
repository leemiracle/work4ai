<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 7 Installation Guide · fetched 2026-11-19 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/models/whisper/audio2feature.py](src/models/whisper/audio2feature.py)

</details>



This document provides detailed instructions for installing EchoMimic, an audio-driven portrait animation system. This guide covers environment setup, dependency installation, and model weight configuration required before running the system. For usage examples after installation, see [Usage Examples](#8).

## System Requirements

EchoMimic has been tested on the following configurations:

| Component | Minimum Requirements |
| --- | --- |
| Operating System | Centos 7.2 / Ubuntu 22.04 |
| CUDA | 11.7+ |
| GPU | NVIDIA V100 (16GB), RTX4090D (24GB), or A100 (80GB) |
| Python | 3.8 / 3.10 / 3.11 |
| Disk Space | ~10GB (including pretrained models) |

Sources: [README.md:150-152]()

## Installation Process Overview

```mermaid
flowchart TD
    A["Download Code Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download ffmpeg"]
    D --> E["Download Pretrained Weights"]
    E --> F["Verify Installation"]
    
    subgraph "Optional Components"
        G["Set Up Web UI"]
    end
    
    F --> G
```

## 1. Download Code Repository

Clone the EchoMimic repository from GitHub:

```bash
git clone https://github.com/antgroup/echomimic
cd echomimic
```

Sources: [README.md:143-146]()

## 2. Python Environment Setup

It's recommended to use a dedicated conda environment:

```bash
conda create -n echomimic python=3.8
conda activate echomimic
```

Sources: [README.md:157-159]()

## 3. Install Dependencies

Install required Python packages using pip:

```bash
pip install -r requirements.txt
```

The key dependencies include:

| Package | Version | Purpose |
| --- | --- | --- |
| torch | >=2.0.1,<=2.2.2 | Deep learning framework |
| torchvision | >=0.15.2,<=0.17.2 | Computer vision utilities |
| torchaudio | >=2.0.2,<=2.2.2 | Audio processing |
| transformers | >=4.38.2 | Base models and tokenizers |
| diffusers | ==0.24.0 | Diffusion model implementations |
| mediapipe | - | Face detection and tracking |
| facenet_pytorch | ==2.5.0 | Face detection |
| ffmpeg-python | ==0.2.0 | Video processing |
| moviepy | ==1.0.3 | Video manipulation |
| einops | ==0.4.1 | Tensor operations |
| omegaconf | ==2.3.0 | Configuration management |
| opencv-python | - | Computer vision utilities |
| gradio | - | Web UI interface |

Sources: [requirements.txt:1-17](), [README.md:162-164]()

## 4. Download ffmpeg

EchoMimic requires ffmpeg for video processing. Download and set up ffmpeg:

1. Download and decompress ffmpeg-static from: https://www.johnvansickle.com/ffmpeg/old-releases/ffmpeg-4.4-amd64-static.tar.xz
2. Set the environment variable to point to the ffmpeg path:

```bash
export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
```

Sources: [README.md:166-170]()

## 5. Download Pretrained Weights

EchoMimic requires several pretrained models that can be downloaded from Hugging Face:

```bash
git lfs install
git clone https://huggingface.co/BadToBest/EchoMimic pretrained_weights
```

The downloaded model weights should be organized as follows:

```mermaid
flowchart TD
    A["pretrained_weights/"] --> B["denoising_unet.pth"]
    A --> C["reference_unet.pth"]
    A --> D["motion_module.pth"]
    A --> E["face_locator.pth"]
    A --> F["sd-vae-ft-mse/"]
    A --> G["sd-image-variations-diffusers/"]
    A --> H["audio_processor/whisper_tiny.pt"]
```

Sources: [README.md:172-198]()

## 6. Model Components and Structure

The EchoMimic system requires several model components that work together:

```mermaid
flowchart TD
    subgraph "EchoMimic Core Models"
        A["denoising_unet.pth"] 
        B["reference_unet.pth"]
        C["motion_module.pth"]
        D["face_locator.pth"]
    end
    
    subgraph "External Models"
        E["sd-vae-ft-mse/"]
        F["sd-image-variations-diffusers/"]
        G["audio_processor/whisper_tiny.pt"]
    end
    
    H["Audio2Feature"] --> G
    
    I["Audio2VideoPipeline"] --> A
    I --> B
    I --> C
    I --> D
    I --> E
    I --> F
    I --> H
    
    J["AudioPose2VideoPipeline"] --> A
    J --> B
    J --> C
    J --> D
    J --> E
    J --> F
    J --> H
```

The models serve the following purposes:

| Model | Purpose |
| --- | --- |
| denoising_unet.pth | Core UNet model for the diffusion denoising process |
| reference_unet.pth | UNet model for processing the reference image |
| motion_module.pth | Module for generating realistic motion between frames |
| face_locator.pth | Model for detecting and tracking faces |
| sd-vae-ft-mse | Variational autoencoder for encoding/decoding images |
| sd-image-variations-diffusers | Base model for image generation |
| whisper_tiny.pt | Audio feature extraction model |

Sources: [README.md:182-198](), [src/models/whisper/audio2feature.py:98-111]()

## 7. Verification

To verify your installation, run one of the inference scripts:

```bash
python -u infer_audio2vid.py
```

This will process the default test cases specified in `./configs/prompts/animation.yaml`.

Sources: [README.md:203-206]()

## 8. Setting Up Web UI (Optional)

EchoMimic provides a web-based graphical interface using Gradio:

```bash
python -u webgui.py --server_port=3000
```

The web UI provides an easy-to-use interface for generating animations without using the command line.

Sources: [README.md:248-252]()

## 9. Troubleshooting Common Issues

### GPU Memory Issues

If you encounter out-of-memory errors on GPUs with less VRAM:
- Try reducing the batch size in configuration files
- Use the accelerated versions of inference scripts:
  ```bash
  python -u infer_audio2vid_acc.py
  ```

### Missing Model Files

If you encounter errors about missing model files:
- Ensure all models are downloaded to the correct location
- Check that the model paths in configuration files match your setup

### Audio Processing Issues

If the system has trouble processing your audio files:
- Ensure audio files are in a supported format (MP3, WAV)
- Check that ffmpeg is properly installed and the path is set correctly

Sources: [README.md:34-35](), [README.md:150-152]()

---

