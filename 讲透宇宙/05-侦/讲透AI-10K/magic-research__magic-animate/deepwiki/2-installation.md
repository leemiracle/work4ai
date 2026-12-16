<!-- source: DeepWiki mcp.deepwiki.com · repo magic-research/magic-animate · page 2 Installation · fetched 2026-11-19 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [environment.yaml](environment.yaml)

</details>



This page documents the complete installation process for MagicAnimate, including environment setup, dependencies, and model preparation. For information about using the system after installation, see [Usage](#3).

## System Requirements

Before installing MagicAnimate, ensure your system meets these prerequisites:

| Requirement | Minimum Specification |
|-------------|------------------------|
| Python      | 3.8 or higher          |
| CUDA        | 11.3 or higher         |
| GPU         | NVIDIA GPU with sufficient VRAM (8GB+ recommended) |
| Other       | ffmpeg (for video processing) |

Sources: [README.md:84-84]()

## Installation Process Diagram

The following diagram illustrates the MagicAnimate installation workflow:

```mermaid
flowchart TD
    CheckPrereq["Check Prerequisites"] --> CloneRepo["Clone Repository"]
    CloneRepo --> ChooseMethod{"Choose Installation Method"}
    ChooseMethod -->|"Using environment.yaml"| CondaInstall["Create Conda Environment"]
    ChooseMethod -->|"Using requirements.txt"| PipInstall["Install with pip"]
    CondaInstall --> ActivateEnv["Activate manimate Environment"]
    PipInstall --> DownloadModels["Download Pretrained Models"]
    ActivateEnv --> DownloadModels
    DownloadModels --> PlaceModels["Organize Model Files"]
    PlaceModels --> VerifyInstall["Verify Installation with animate.sh"]
    VerifyInstall --> ReadyToUse["Ready to Use MagicAnimate"]
```

Sources: [README.md:82-104]()

## Installation Methods

MagicAnimate provides two installation methods:

### Method 1: Using Conda (Recommended)

Clone the repository and create a conda environment:

```bash
git clone https://github.com/magic-research/magic-animate.git
cd magic-animate
conda env create -f environment.yaml
conda activate manimate
```

### Method 2: Using pip

Clone the repository and install dependencies with pip:

```bash
git clone https://github.com/magic-research/magic-animate.git
cd magic-animate
pip3 install -r requirements.txt
```

Sources: [README.md:86-94]()

## Model Setup

### Required Pretrained Models

MagicAnimate requires several pretrained models:

1. **Base Models**:
   - StableDiffusion v1.5
   - MSE-finetuned VAE

2. **MagicAnimate-specific Models**:
   - Appearance encoder
   - DensePose controlnet
   - Temporal attention module

Sources: [README.md:47-49]()

### Downloading Models

Download models from Hugging Face using git lfs:

```bash
# Install git-lfs if not already installed
git lfs install

# Download models
git clone https://huggingface.co/runwayml/stable-diffusion-v1-5
git clone https://huggingface.co/stabilityai/sd-vae-ft-mse
git clone https://huggingface.co/zcxu-eric/MagicAnimate
```

Sources: [README.md:51-51]()

### Model Directory Structure

The following diagram shows the required directory structure for all pretrained models:

```mermaid
flowchart TD
    Root["magic-animate"] --> PretrainedDir["pretrained_models/"]
    
    PretrainedDir --> MADir["MagicAnimate/"]
    PretrainedDir --> VAEDir["sd-vae-ft-mse/"]
    PretrainedDir --> SDDir["stable-diffusion-v1-5/"]
    
    MADir --> AEDir["appearance_encoder/"]
    MADir --> DPDir["densepose_controlnet/"]
    MADir --> TADir["temporal_attention/"]
    
    AEDir --> AEModel["diffusion_pytorch_model.safetensors"]
    AEDir --> AEConfig["config.json"]
    
    DPDir --> DPModel["diffusion_pytorch_model.safetensors"]
    DPDir --> DPConfig["config.json"]
    
    TADir --> TAModel["temporal_attention.ckpt"]
    
    VAEDir --> VAEConfig["config.json"]
    VAEDir --> VAEModel["diffusion_pytorch_model.safetensors"]
    
    SDDir --> SchedulerDir["scheduler/"]
    SDDir --> TextEncoderDir["text_encoder/"]
    SDDir --> TokenizerDir["tokenizer/"]
    SDDir --> UnetDir["unet/"]
    SDDir --> SDCheckpoint["v1-5-pruned-emaonly.safetensors"]
    
    SchedulerDir --> SCConfig["scheduler_config.json"]
    TextEncoderDir --> TEConfig["config.json"]
    TextEncoderDir --> TEModel["pytorch_model.bin"]
    UnetDir --> UnetModel["diffusion_pytorch_model.bin"]
    UnetDir --> UnetConfig["config.json"]
```

Sources: [README.md:53-81]()

## System Components and Dependencies

The diagram below shows how the installed components relate to MagicAnimate's functional modules:

```mermaid
flowchart TD
    Source["Source Image"] --> AEncoder["Appearance Encoder
    (pretrained_models/MagicAnimate/appearance_encoder)"]
    
    Motion["DensePose Motion"] --> DPControl["DensePose ControlNet
    (pretrained_models/MagicAnimate/densepose_controlnet)"]
    
    AEncoder --> DiffusionModel["Diffusion Model
    (pretrained_models/stable-diffusion-v1-5)"]
    
    DPControl --> DiffusionModel
    
    TempModule["Temporal Attention Module
    (pretrained_models/MagicAnimate/temporal_attention)"] --> DiffusionModel
    
    DiffusionModel --> VAEDecoder["VAE Decoder
    (pretrained_models/sd-vae-ft-mse)"]
    
    VAEDecoder --> Output["Animation Output"]
```

Sources: [README.md:53-81]()

## Key Dependencies

MagicAnimate's core dependencies include:

| Category | Key Dependencies |
|----------|------------------|
| ML Framework | PyTorch (2.0.1), torchvision (0.15.2) |
| Diffusion | diffusers (0.21.4), transformers |
| Acceleration | xformers (0.0.22), CUDA (≥11.3) |
| Media Processing | ffmpeg, opencv-python, imageio, decord |
| User Interface | gradio (for web demo) |

Sources: [environment.yaml:1-189](), [README.md:84-84]()

## Verification

To verify your installation:

1. Ensure all models are correctly placed in the directory structure
2. Run the provided test script:

```bash
bash scripts/animate.sh
```

For single-GPU systems, you can also verify by running the Gradio demo:

```bash
python3 -m demo.gradio_animate
```

Sources: [README.md:96-119]()

## Troubleshooting

Common issues during installation:

- **Missing models**: Ensure all models are downloaded and placed in the correct directories
- **CUDA errors**: Verify your CUDA version is compatible (≥11.3)
- **Memory errors**: MagicAnimate requires significant GPU memory; try reducing batch sizes
- **ffmpeg issues**: Ensure ffmpeg is installed and accessible in your PATH

Sources: [README.md:84-94]()

## Next Steps

After successful installation, see [Usage](#3) for information on running the system, [Model Setup](#2.2) for details about the models, and [Input Data](#4) for preparing source images and motion sequences.

---

