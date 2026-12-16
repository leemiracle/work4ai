<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- download_weights.bat
- download_weights.sh
- requirements.txt

</details>



This page provides instructions for setting up and installing the MuseTalk system, a real-time high-fidelity video dubbing solution. This guide covers environment preparation, dependency installation, model weights download, and verification of the installation. For information on using the system after installation, please refer to [Inference Modes](#4) and [User Interfaces](#5).

## System Requirements

Before beginning the installation, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python | 3.10 (recommended) |
| CUDA | 11.7+ |
| GPU | NVIDIA GPU with at least 4GB VRAM (8GB+ recommended) |
| Storage | At least 10GB free space for models and dependencies |
| OS | Linux or Windows |

Sources: [README.md:151-156]()

## Installation Workflow

```mermaid
flowchart TB
    Start["Begin Installation"] --> CondaEnv["Create Conda Environment"]
    CondaEnv --> PyTorch["Install PyTorch 2.0.1"]
    PyTorch --> Dependencies["Install Python Dependencies"]
    Dependencies --> MMLabPackages["Install MMLab Packages"]
    MMLabPackages --> FFmpeg["Set Up FFmpeg"]
    FFmpeg --> DownloadWeights["Download Model Weights"]
    DownloadWeights --> Verify["Verify Installation"]
    Verify --> End["Installation Complete"]
    
    subgraph "Weight Download Options"
        DownloadScripts["Use Download Scripts\n(download_weights.sh/.bat)"]
        ManualDownload["Download Manually\nfrom HuggingFace"]
    end
    
    DownloadWeights --- DownloadScripts
    DownloadWeights --- ManualDownload
```

This diagram shows the complete installation process from environment setup to model weights download.

Sources: [README.md:147-229]()

## Environment Setup

### Python Environment

Create and activate a conda environment for MuseTalk:

```bash
conda create -n MuseTalk python==3.10
conda activate MuseTalk
```

### PyTorch Installation

Install PyTorch 2.0.1 using one of the following methods:

| Method | Command |
|--------|---------|
| pip | `pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118` |
| conda | `conda install pytorch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 pytorch-cuda=11.8 -c pytorch -c nvidia` |

Sources: [README.md:153-167]()

### Python Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes the following key dependencies:

- diffusers (v0.30.2)
- accelerate (v0.28.0)
- numpy (v1.23.5)
- tensorflow (v2.12.0)
- opencv-python (v4.9.0.80)
- transformers (v4.39.2)
- librosa (v0.11.0)
- gradio (v5.24.0)
- ffmpeg-python and moviepy

Sources: [README.md:169-174](), [requirements.txt:1-21]()

### MMLab Packages Installation

Install the MMLab ecosystem packages required for face detection and pose estimation:

```bash
pip install --no-cache-dir -U openmim
mim install mmengine
mim install "mmcv==2.0.1"
mim install "mmdet==3.1.0"
mim install "mmpose==1.1.0"
```

Sources: [README.md:176-185]()

### FFmpeg Setup

FFmpeg is required for video processing. Set up FFmpeg based on your operating system:

#### For Linux:

1. Download FFmpeg from the [official releases](https://github.com/BtbN/FFmpeg-Builds/releases)
2. Configure the path to FFmpeg:

```bash
export FFMPEG_PATH=/path/to/ffmpeg
# Example:
export FFMPEG_PATH=/musetalk/ffmpeg-4.4-amd64-static
```

#### For Windows:

1. Download FFmpeg from the [official releases](https://github.com/BtbN/FFmpeg-Builds/releases)
2. Add the `ffmpeg-xxx\bin` directory to your system's PATH environment variable
3. Verify the installation by running:

```bash
ffmpeg -version
```

Sources: [README.md:187-200]()

## Model Weights

MuseTalk requires several pretrained model weights to function correctly. The system uses a combination of proprietary models and third-party open-source models.

### Model Components and Relationships

```mermaid
graph TD
    subgraph "MuseTalk System"
        VAE["sd-vae-ft-mse\n(Image Encoding/Decoding)"]
        UNetv1["MuseTalk 1.0\n(pytorch_model.bin)"]
        UNetv15["MuseTalk 1.5\n(unet.pth)"]
        Whisper["whisper-tiny\n(Audio Feature Extraction)"]
        SyncNet["latentsync_syncnet.pt\n(Sync Evaluation)"]
        DWPose["dw-ll_ucoco_384.pth\n(Pose Detection)"]
        FaceParse["79999_iter.pth\n(Face Parsing)"]
        ResNet["resnet18-5c106cde.pth\n(Feature Extraction)"]
    end
    
    UNetv1 --> VAE
    UNetv15 --> VAE
    UNetv1 --> Whisper
    UNetv15 --> Whisper
    FaceParse --> ResNet
    
    subgraph "External APIs"
        FFmpegAPI["FFmpeg\n(Video Processing)"]
    end
    
    FFmpegAPI -.-> "MuseTalk System"
```

This diagram shows the relationship between different model components in the MuseTalk system.

Sources: [README.md:221-255]()

### Downloading Model Weights

You can download weights in two ways:

#### Option 1: Using Automated Download Scripts

For Linux:
```bash
sh ./download_weights.sh
```

For Windows:
```batch
download_weights.bat
```

The scripts will automatically download all required model weights from their respective sources and place them in the correct directory structure.

Sources: [download_weights.sh:1-37](), [download_weights.bat:1-45](), [README.md:202-218]()

#### Option 2: Manual Download

You can also download the weights manually from the following sources:

1. MuseTalk models: [HuggingFace Repository](https://huggingface.co/TMElyralab/MuseTalk/tree/main)
2. Third-party models:
   - SD VAE: [stabilityai/sd-vae-ft-mse](https://huggingface.co/stabilityai/sd-vae-ft-mse/tree/main)
   - Whisper: [openai/whisper-tiny](https://huggingface.co/openai/whisper-tiny/tree/main)
   - DWPose: [yzd-v/DWPose](https://huggingface.co/yzd-v/DWPose/tree/main)
   - SyncNet: [ByteDance/LatentSync](https://huggingface.co/ByteDance/LatentSync/tree/main)
   - Face-Parse-Bisent: [Google Drive](https://drive.google.com/file/d/154JgKpzCPW82qINcVieuPH3fZ2e0P812/view)
   - ResNet18: [PyTorch Models](https://download.pytorch.org/models/resnet18-5c106cde.pth)

Sources: [README.md:220-229]()

### Model Directory Structure

After downloading all the required weights, your `models` directory should have the following structure:

```
./models/
├── musetalk                  # MuseTalk 1.0
│   ├── musetalk.json
│   └── pytorch_model.bin
├── musetalkV15               # MuseTalk 1.5
│   ├── musetalk.json
│   └── unet.pth
├── syncnet
│   └── latentsync_syncnet.pt
├── dwpose
│   └── dw-ll_ucoco_384.pth
├── face-parse-bisent
│   ├── 79999_iter.pth
│   └── resnet18-5c106cde.pth
├── sd-vae-ft-mse
│   ├── config.json
│   └── diffusion_pytorch_model.bin
└── whisper
    ├── config.json
    ├── pytorch_model.bin
    └── preprocessor_config.json
```

Sources: [README.md:232-254]()

## Verifying the Installation

To verify that the installation was successful, you can run a basic inference test:

### For Linux:

```bash
# For MuseTalk 1.5
sh inference.sh v1.5 normal
```

### For Windows:

```bash
# For MuseTalk 1.5
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path <path_to_ffmpeg>\bin
```

If the inference process runs without errors and generates an output video, your installation is successful.

Sources: [README.md:274-294]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Ensure the `ffmpeg_path` is correctly set and the binary is executable |
| CUDA out of memory | Try enabling `--use_float16` flag for reduced VRAM usage |
| Model file not found | Check that all models are downloaded and placed in the correct directories |
| ImportError for a Python package | Verify all dependencies are installed with `pip install -r requirements.txt` |
| Low fps in real-time inference | Ensure you have a powerful enough GPU (NVIDIA V100 or better recommended for 30+ fps) |

## Next Steps

After completing the installation, you can:

1. Explore [Normal Inference](#4.1) for batch processing videos
2. Try [Real-time Inference](#4.2) for streaming applications
3. Use the [Gradio Web Interface](#5.2) for an interactive experience

For training your own MuseTalk model, see the [Training](#6) section.

Sources: [README.md:256-343]()

---

