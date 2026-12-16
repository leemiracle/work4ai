<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- requirements.txt

</details>



This document provides comprehensive instructions for installing and setting up EchoMimicV2, an audio-driven animation system designed to generate semi-body human animations from audio input. It covers system requirements, installation methods, model setup, and verification procedures to ensure a successful deployment.

For information about using the system after installation, see [Usage Guide](#4).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (Tested on Centos 7.2/Ubuntu 22.04) |
| CUDA | Version ≥ 11.7 |
| Python | Version 3.8 / 3.10 / 3.11 (3.10 recommended) |
| GPU | A100(80G) / RTX4090D (24G) / V100(16G) or equivalent |
| Storage | ~10GB for code and pretrained models |

Sources: [README.md:162-164]()

## Installation Methods

EchoMimicV2 offers two installation methods: automatic installation using a provided script, and manual installation for users who prefer more control over the setup process.

```mermaid
flowchart TD
    A["Select Installation Method"]
    A --> B["Automatic Installation"]
    A --> C["Manual Installation"]
    
    B --> D["Run linux_setup.sh"]
    
    C --> E["Clone Repository"]
    E --> F["Create Python Environment"]
    F --> G["Install Dependencies"]
    G --> H["Download Models"]
    
    D --> I["Verify Installation"]
    H --> I
```

Sources: [README.md:140-152]()

### Automatic Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/antgroup/echomimic_v2
   cd echomimic_v2
   ```

2. Run the automatic setup script:
   ```bash
   sh linux_setup.sh
   ```

Sources: [README.md:140-152]()

### Manual Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/antgroup/echomimic_v2
   cd echomimic_v2
   ```

2. Create and activate a conda environment (recommended):
   ```bash
   conda create -n echomimic python=3.10
   conda activate echomimic
   ```

3. Install required packages:
   ```bash
   pip install pip -U
   pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 xformers==0.0.28.post3 --index-url https://download.pytorch.org/whl/cu124
   pip install torchao --index-url https://download.pytorch.org/whl/nightly/cu124
   pip install -r requirements.txt
   pip install --no-deps facenet_pytorch==2.6.0
   ```

4. Download and set up ffmpeg-static:
   ```bash
   # Download and decompress ffmpeg-static from https://www.johnvansickle.com/ffmpeg/old-releases/ffmpeg-4.4-amd64-static.tar.xz
   export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
   ```

Sources: [README.md:154-186](), [requirements.txt:1-37]()

## Downloading Pretrained Models

EchoMimicV2 requires several pretrained models to function properly. These models can be downloaded from Hugging Face using Git LFS.

```mermaid
flowchart TD
    A["Pretrained Models Setup"]
    A --> B["Install Git LFS"]
    B --> C["Clone Model Repository"]
    
    C --> D["pretrained_weights/"]
    
    D --> E["denoising_unet.pth"]
    D --> F["reference_unet.pth"]
    D --> G["motion_module.pth"]
    D --> H["pose_encoder.pth"]
    
    D --> I["sd-vae-ft-mse/"]
    D --> J["audio_processor/"]
    
    J --> K["tiny.pt (Whisper)"]
```

Follow these steps to download the pretrained models:

1. Install Git LFS if not already installed:
   ```bash
   git lfs install
   ```

2. Clone the model repository:
   ```bash
   git clone https://huggingface.co/BadToBest/EchoMimicV2 pretrained_weights
   ```

The downloaded models will be organized in the following directory structure:

```
./pretrained_weights/
├── denoising_unet.pth         # Main EchoMimicV2 checkpoint
├── reference_unet.pth         # Main EchoMimicV2 checkpoint
├── motion_module.pth          # Main EchoMimicV2 checkpoint
├── pose_encoder.pth           # Main EchoMimicV2 checkpoint
├── sd-vae-ft-mse              # VAE model directory
│   └── ...
└── audio_processor            # Audio processing models
    └── tiny.pt                # Whisper model
```

Sources: [README.md:188-212](), [configs/prompts/infer_acc.yaml:1-14]()

## Verifying the Installation

After completing the installation and model setup, you can verify that everything is working correctly by running one of the provided inference scripts.

### Using the Gradio UI

The Gradio user interface provides a convenient way to interact with EchoMimicV2:

```bash
python app.py
```

### Running Standard Inference

To run the standard inference pipeline:

```bash
python infer.py --config='./configs/prompts/infer.yaml'
```

### Running Accelerated Inference

For faster inference (approximately 9x speedup):

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
```

The accelerated version can generate 120 frames in approximately 50 seconds on an A100 GPU, compared to 7 minutes with the standard version.

Sources: [README.md:213-226](), [configs/prompts/infer_acc.yaml:1-41]()

## Environment Variables and Configurations

EchoMimicV2 uses several environment variables and configuration files that should be properly set up.

### Environment Variables

- `FFMPEG_PATH`: Path to the ffmpeg-static directory
  ```bash
  export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
  ```

### Configuration Files

The main configuration files are located in the `configs/` directory:

- `configs/prompts/infer.yaml`: Configuration for standard inference
- `configs/prompts/infer_acc.yaml`: Configuration for accelerated inference
- `configs/inference/inference_v2.yaml`: General inference parameters

The inference configuration file specifies model paths and test cases:

```yaml
pretrained_base_model_path: "./pretrained_weights/sd-image-variations-diffusers"
pretrained_vae_path: "./pretrained_weights/sd-vae-ft-mse"

denoising_unet_path: './pretrained_weights/denoising_unet_acc.pth'
reference_unet_path: "./pretrained_weights/reference_unet.pth"
pose_encoder_path: "./pretrained_weights/pose_encoder.pth"
motion_module_path: './pretrained_weights/motion_module_acc.pth'

audio_model_path: "./pretrained_weights/audio_processor/tiny.pt"
inference_config: "./configs/inference/inference_v2.yaml"
weight_dtype: 'fp16'
```

Sources: [configs/prompts/infer_acc.yaml:1-14]()

## Dependency Structure

EchoMimicV2 has multiple dependencies that work together during installation. The following diagram illustrates the key dependencies and their relationships:

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["PyTorch (2.5.1)"]
        B["Diffusers (0.31.0)"]
        C["Transformers (>=4.46.3)"]
        D["Xformers (0.0.28.post3)"]
        E["TorchAO"]
        F["ONNX Runtime (1.20.1)"]
    end
    
    subgraph "Audio Processing"
        G["Whisper (tiny.pt)"]
        H["SoundFile"]
        I["ffmpeg-python"]
    end
    
    subgraph "Image Processing"
        J["OpenCV (4.10.0.84)"]
        K["Pillow (10.2.x)"]
        L["Scikit-image (0.24.0)"]
    end
    
    subgraph "Animation Components"
        M["Motion Module"]
        N["Pose Encoder"]
        O["Denoising UNet"]
        P["Reference UNet"]
        Q["VAE"]
    end
    
    subgraph "UI Components"
        R["Gradio (app.py)"]
        S["Gradio Client (1.4.3)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    C --> G
    
    B --> O
    B --> P
    B --> Q
    
    F --> N
    H --> G
    I --> R
    
    J --> L
    K --> L
    
    O --> M
```

Sources: [requirements.txt:1-37](), [configs/prompts/infer_acc.yaml:1-14]()

## Troubleshooting

Here are solutions to common installation issues:

### Git LFS Issues

If you encounter problems with Git LFS when downloading models:

1. Ensure Git LFS is installed:
   ```bash
   git lfs install
   ```

2. If downloading fails with Git LFS errors, you can try downloading directly from the Hugging Face web interface.

### CUDA Compatibility Issues

If you encounter CUDA-related errors:

1. Verify your CUDA version:
   ```bash
   nvcc --version
   ```

2. Make sure you're installing PyTorch with the correct CUDA version:
   ```bash
   pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu<your-cuda-version>
   ```

### Out of Memory Errors

If you encounter GPU out of memory errors:

1. Try using the accelerated inference version which is more memory-efficient:
   ```bash
   python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
   ```

2. Adjust the batch size or model precision in the configuration files.

For more troubleshooting information, refer to the discussions section on GitHub:
- English: https://github.com/antgroup/echomimic_v2/discussions/53
- Chinese: https://github.com/antgroup/echomimic_v2/discussions/40

Sources: [README.md:24-26]()

## Next Steps

After completing the installation, you may want to:

1. Generate your first animation using the [Usage Guide](#4)
2. Learn about the [System Architecture](#3) to understand how EchoMimicV2 works
3. Prepare your own reference images and audio using the [Data Preparation](#5) guide

Sources: [README.md:213-226]()

---

