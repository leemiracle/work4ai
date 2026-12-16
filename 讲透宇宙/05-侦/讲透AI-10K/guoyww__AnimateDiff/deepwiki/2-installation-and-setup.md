<!-- source: DeepWiki mcp.deepwiki.com · repo guoyww/AnimateDiff · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt](models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt)
- [models/Motion_Module/Put motion module checkpoints here.txt](models/Motion_Module/Put motion module checkpoints here.txt)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide on how to install and set up AnimateDiff, a plug-and-play module that turns text-to-image diffusion models into animation generators. This guide covers environment setup, dependency installation, model checkpoint management, and initial configuration.

## 1. System Requirements

AnimateDiff requires a system with CUDA-capable GPU. The minimum recommended specifications are:

- NVIDIA GPU with at least 12GB VRAM for inference
- CUDA Toolkit 11.8 or higher
- Python 3.8 or higher
- Approximately 20GB of disk space for models and dependencies

```mermaid
graph LR
    subgraph "Hardware Requirements"
        GPU["NVIDIA GPU (12GB+ VRAM)"]
        DISK["Disk Space (20GB+)"]
        RAM["System RAM (16GB+)"]
    end
    
    subgraph "Software Requirements"
        PYTHON["Python 3.8+"]
        CUDA["CUDA Toolkit 11.8+"]
        REQUIREMENTS["Python Dependencies"]
    end
    
    GPU --> CUDA
    PYTHON --> REQUIREMENTS
```

Sources: [README.md:51-65]()

## 2. Repository Setup

### 2.1 Cloning the Repository

First, clone the AnimateDiff repository from GitHub:

```
git clone https://github.com/guoyww/AnimateDiff.git
cd AnimateDiff
```

### 2.2 Installing Dependencies

Install the required dependencies using pip:

```
pip install -r requirements.txt
```

The main dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | 2.3.1 | PyTorch deep learning framework |
| diffusers | 0.11.1 | Diffusion models implementation |
| transformers | 4.25.1 | Transformer models and utilities |
| xformers | 0.0.27 | Memory-efficient attention mechanisms |
| gradio | 3.36.1 | Web UI interface |
| imageio | 2.27.0 | Image I/O operations |
| imageio-ffmpeg | 0.4.9 | Video encoding/decoding |
| omegaconf | 2.3.0 | Configuration system |

```mermaid
flowchart TB
    subgraph "Installation Process"
        CLONE["Clone Repository"]
        INSTALL["Install Requirements"]
        SETUP["Setup Complete"]
    end
    
    subgraph "Core Dependencies"
        TORCH["torch 2.3.1"]
        DIFFUSERS["diffusers 0.11.1"]
        TRANSFORMERS["transformers 4.25.1"]
        XFORMERS["xformers 0.0.27"]
        GRADIO["gradio 3.36.1"]
        IMAGEIO["imageio 2.27.0"]
        FFMPEG["imageio-ffmpeg 0.4.9"]
        OMEGACONF["omegaconf 2.3.0"]
    end
    
    CLONE --> INSTALL
    INSTALL --> TORCH & DIFFUSERS & TRANSFORMERS & XFORMERS & GRADIO & IMAGEIO & FFMPEG & OMEGACONF
    TORCH & DIFFUSERS & TRANSFORMERS & XFORMERS & GRADIO & IMAGEIO & FFMPEG & OMEGACONF --> SETUP
```

Sources: [README.md:61-65](), [requirements.txt:1-14]()

## 3. Model Checkpoints

AnimateDiff utilizes several checkpoint files that will be automatically downloaded when running the system for the first time. The main checkpoints include:

### 3.1 Motion Modules

Motion modules are the core components that add temporal coherence to static image diffusion models. They should be placed in the `models/Motion_Module/` directory.

Available motion modules:
- v3_sd15_mm.ckpt - Latest motion module for SD 1.5
- v2_lora_ZoomIn.ckpt - MotionLoRA for zoom-in effect
- v2_lora_ZoomOut.ckpt - MotionLoRA for zoom-out effect
- v2_lora_PanLeft.ckpt - MotionLoRA for pan-left effect
- v2_lora_PanRight.ckpt - MotionLoRA for pan-right effect
- v2_lora_TiltUp.ckpt - MotionLoRA for tilt-up effect
- v2_lora_TiltDown.ckpt - MotionLoRA for tilt-down effect
- v2_lora_RollingClockwise.ckpt - MotionLoRA for clockwise rolling
- v2_lora_RollingAnticlockwise.ckpt - MotionLoRA for anti-clockwise rolling

### 3.2 DreamBooth and LoRA Models

Personalized models (DreamBooth, LoRA) should be placed in the `models/DreamBooth_LoRA/` directory.

```mermaid
graph TD
    subgraph "Model Directory Structure"
        ROOT["AnimateDiff/"]
        MODELS["models/"]
        MM["Motion_Module/"]
        PERSONAL["DreamBooth_LoRA/"]
        
        V3["v3_sd15_mm.ckpt"]
        LORA1["v2_lora_ZoomIn.ckpt"]
        LORA2["v2_lora_ZoomOut.ckpt"]
        LORA3["v2_lora_PanLeft.ckpt"]
        LORA4["...other MotionLoRA models"]
        
        DB1["community_model1.safetensors"]
        DB2["lora_model1.safetensors"]
        DB3["...other personalized models"]
    end
    
    ROOT --> MODELS
    MODELS --> MM
    MODELS --> PERSONAL
    
    MM --> V3
    MM --> LORA1
    MM --> LORA2
    MM --> LORA3
    MM --> LORA4
    
    PERSONAL --> DB1
    PERSONAL --> DB2
    PERSONAL --> DB3
```

Sources: [README.md:67-79](), [models/Motion_Module/Put motion module checkpoints here.txt](), [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt]()

## 4. Automatic Checkpoint Downloading

The AnimateDiff system will automatically handle checkpoint downloading. When running the scripts for the first time, it will download the necessary model files, which may take some time depending on your internet connection.

```mermaid
sequenceDiagram
    participant User
    participant Script as AnimateDiff Script
    participant Internet
    participant Local as Local Storage
    
    User->>Script: Run for first time
    Script->>Local: Check for required models
    Local-->>Script: Models not found
    Script->>Internet: Request models
    Internet-->>Script: Download models
    Script->>Local: Save models
    Script-->>User: Proceed with execution
    
    User->>Script: Run again later
    Script->>Local: Check for required models
    Local-->>Script: Models found
    Script-->>User: Proceed with execution
```

Sources: [README.md:56-57]()

## 5. Running AnimateDiff

There are two main ways to use AnimateDiff:

### 5.1 Command Line Interface

You can generate animations using the command line interface with pre-configured prompts:

```
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

Available configuration files include:
- configs/prompts/1_animate/ - For basic animation generation
- configs/prompts/2_motionlora/ - For animations with MotionLoRA control
- configs/prompts/3_sparsectrl/ - For more control with SparseCtrl RGB and sketch

### 5.2 Web UI (Gradio App)

For a more user-friendly interface, you can use the Gradio web app:

```
python -u app.py
```

This will start a web server at `localhost:7860` with an interactive interface for generating animations.

```mermaid
graph TD
    subgraph "AnimateDiff Usage Methods"
        CLI["Command Line Interface"]
        UI["Web UI (Gradio App)"]
        
        CLI_CONFIG["scripts/animate.py"]
        CONFIG_FILES["Configuration Files"]
        GRADIO["app.py"]
        
        ANIMATION["Generated Animation"]
    end
    
    CLI --> CLI_CONFIG
    CLI_CONFIG --> CONFIG_FILES
    CONFIG_FILES --> ANIMATION
    
    UI --> GRADIO
    GRADIO --> ANIMATION
```

Sources: [README.md:67-99]()

## 6. Configuration System

AnimateDiff uses YAML configuration files to define generation parameters. These files are located in the `configs/` directory and are organized by different use cases.

### 6.1 Configuration Structure

A typical configuration file includes:

```yaml
path_params:
  model_path: "models/Stable_Diffusion/..."  # Path to base model
  motion_module_path: "models/Motion_Module/v3_sd15_mm.ckpt"  # Path to motion module
  
inference_params:
  prompt: "a beautiful woman, smiling, ..."  # Text prompt
  n_prompt: "bad quality, worse quality, ..."  # Negative prompt
  guidance_scale: 7.5  # Classifier-free guidance scale
  steps: 25  # Number of denoising steps
  width: 512  # Output width
  height: 512  # Output height
  num_frames: 16  # Number of frames to generate
```

### 6.2 Customizing Configurations

To create a custom configuration, you can copy an existing file from `configs/prompts/` and modify the parameters to suit your needs.

```mermaid
graph LR
    subgraph "Configuration System"
        CONFIG["configs/"]
        PROMPTS["prompts/"]
        ANIMATE["1_animate/"]
        MOTIONLORA["2_motionlora/"]
        SPARSECTRL["3_sparsectrl/"]
        
        CONFIG_FILE1["1_1_animate_RealisticVision.yaml"]
        CONFIG_FILE2["1_2_animate_FilmVelvia.yaml"]
        CONFIG_FILE3["2_motionlora_RealisticVision.yaml"]
        CONFIG_FILE4["3_1_sparsectrl_i2v.yaml"]
        CONFIG_FILE5["3_2_sparsectrl_rgb_RealisticVision.yaml"]
    end
    
    CONFIG --> PROMPTS
    PROMPTS --> ANIMATE
    PROMPTS --> MOTIONLORA
    PROMPTS --> SPARSECTRL
    
    ANIMATE --> CONFIG_FILE1
    ANIMATE --> CONFIG_FILE2
    MOTIONLORA --> CONFIG_FILE3
    SPARSECTRL --> CONFIG_FILE4
    SPARSECTRL --> CONFIG_FILE5
    
    CONFIG_FILE1 -.-> |"Used by"| SCRIPT["scripts/animate.py"]
    SCRIPT -.-> |"Generates"| OUTPUT["Generated Animation"]
```

Sources: [README.md:71-90]()

## 7. System Architecture During Execution

When AnimateDiff runs, it orchestrates several components to generate animations. The core execution flow is illustrated below:

```mermaid
graph TD
    subgraph "AnimateDiff Execution Flow"
        SCRIPT["scripts/animate.py"]
        CONFIG["Configuration File"]
        
        PIPELINE["Animation Pipeline"]
        UNET["UNet3DConditionModel"]
        MOTION_MODULE["Motion Module"]
        TEXT_ENC["Text Encoder"]
        VAE["VAE"]
        CONTROLNET["SparseControlNet (optional)"]
        
        OUTPUT["Generated Animation (samples/)"]
    end
    
    SCRIPT --> CONFIG
    CONFIG --> PIPELINE
    
    PIPELINE --> TEXT_ENC
    PIPELINE --> UNET
    PIPELINE --> VAE
    PIPELINE --> CONTROLNET
    
    UNET --> MOTION_MODULE
    
    TEXT_ENC & UNET & VAE & CONTROLNET --> OUTPUT
```

Sources: [README.md:102-137]()

## 8. Training Setup (Optional)

If you want to train your own motion modules, you'll need to set up the training environment.

### 8.1 Dataset Preparation

1. Download the WebVid10M dataset.
2. Update the data paths in the configuration files located in `configs/training/`.

### 8.2 Training Configuration

Edit the configuration file for training:

```yaml
train_data:
  csv_path: "/path/to/webvid/annotation.csv"  # Path to annotation file
  video_folder: "/path/to/webvid/videos/"  # Path to video folder
  sample_size: 256  # Sample size for training
```

### 8.3 Running Training

To finetune the UNet's image layers:

```
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/image_finetune.yaml
```

To train motion modules:

```
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/training.yaml
```

```mermaid
flowchart TB
    subgraph "Training Process"
        DATA["WebVid10M Dataset"]
        CONFIG["Training Configuration"]
        TRAIN["train.py"]
        CHECKPOINT["Generated Checkpoint"]
    end
    
    DATA --> CONFIG
    CONFIG --> TRAIN
    TRAIN --> CHECKPOINT
    
    subgraph "Training Options"
        FINETUNE["Image Layer Finetuning"]
        MOTION["Motion Module Training"]
    end
    
    TRAIN --> FINETUNE
    TRAIN --> MOTION
```

Sources: [__assets__/docs/animatediff.md:1-26]()

## 9. Troubleshooting Common Issues

Here are some common issues you might encounter during setup and their solutions:

1. **CUDA Out of Memory (OOM) errors**: Reduce the resolution (width/height) or number of frames in your configuration file.

2. **Missing model files**: If automatic downloading fails, manually download the required checkpoints from the official repository and place them in the appropriate directories.

3. **Dependencies conflicts**: Create a fresh virtual environment before installing the requirements.

4. **Slow generation**: Enable xformers memory-efficient attention if supported by your GPU.

5. **Unsupported diffusers version**: The repository is designed to work with specific versions. Stick to the versions in the requirements.txt file.

## 10. Next Steps

After completing the installation and setup, you can proceed to:

- For basic usage instructions, see [Using AnimateDiff](#4)
- For advanced features and customization, see [Advanced Usage](#5)
- To understand the core components in more detail, see [Core Components](#3)

Sources: [README.md:51-99]()

---

