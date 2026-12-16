<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the initial setup and installation process for EchoMimicV3, a 1.3B parameter multi-modal human animation generation system. It provides step-by-step instructions for environment preparation, model downloads, and running your first inference.

For detailed system architecture information, see [System Architecture](#3). For comprehensive usage and parameter tuning, see [Inference and Usage](#4). For distributed training setup, see [Distributed Training](#5).

## System Requirements

EchoMimicV3 requires specific hardware and software configurations for optimal performance. The system has been tested across multiple environments to ensure compatibility.

### Hardware Requirements

| Component | Specification | Notes |
|-----------|---------------|--------|
| **GPU** | A100 (80GB) / RTX4090D (24GB) / V100 (16GB) | Minimum 16GB VRAM recommended |
| **CUDA** | Version ≥ 12.1 | Required for PyTorch GPU acceleration |
| **RAM** | 32GB+ | For loading 1.3B parameter models |
| **Storage** | 50GB+ free space | For models, datasets, and output videos |

### Software Environment

| Component | Version | Purpose |
|-----------|---------|---------|
| **Operating System** | CentOS 7.2 / Ubuntu 22.04 | Tested distributions |
| **Python** | 3.10 / 3.11 | Core runtime environment |
| **Conda** | Latest | Environment management |

Sources: [README.md:77-79]()

## Installation Workflow

The installation process involves creating an isolated environment, installing dependencies, and preparing the model weights. This workflow ensures reproducible deployments across different systems.

### Installation Process Flow

```mermaid
graph TD
    START["Start Installation"]
    ENV["conda create -n echomimic_v3 python=3.10"]
    ACTIVATE["conda activate echomimic_v3"]
    DEPS["pip install -r requirements.txt"]
    MODELS["Download Model Weights"]
    VERIFY["python infer.py"]
    END["Ready for Inference"]
    
    START --> ENV
    ENV --> ACTIVATE
    ACTIVATE --> DEPS
    DEPS --> MODELS
    MODELS --> VERIFY
    VERIFY --> END
    
    ENV -.-> ERR1["Environment Creation Failed"]
    DEPS -.-> ERR2["Dependency Installation Failed"]
    MODELS -.-> ERR3["Model Download Failed"]
    VERIFY -.-> ERR4["Inference Test Failed"]
```

### Step-by-Step Installation

**1. Create Conda Environment**

```bash
conda create -n echomimic_v3 python=3.10
conda activate echomimic_v3
```

**2. Install Dependencies**

The `requirements.txt` file contains all necessary Python packages with specific version constraints:

```bash
pip install -r requirements.txt
```

### Key Dependencies

The system relies on several critical libraries for different functionalities:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Deep Learning** | `torch>=2.1.2`, `diffusers>=0.30.1`, `transformers>=4.46.2` | Core ML framework and model components |
| **Computer Vision** | `opencv-python`, `Pillow`, `scikit-image`, `decord` | Image and video processing |
| **Audio Processing** | `librosa`, `SentencePiece` | Audio feature extraction |
| **Web Interface** | `gradio>=3.41.2` | Interactive demo interface |
| **Optimization** | `accelerate>=0.25.0`, `einops`, `tomesd` | Performance acceleration |

Sources: [README.md:82-91](), [requirements.txt:1-31]()

## Model Preparation

EchoMimicV3 requires three separate model components that must be downloaded from Hugging Face and organized in a specific directory structure.

### Model Architecture and File Organization

```mermaid
graph TD
    subgraph MODELS["./models/ Directory"]
        subgraph WAN["Wan2.1-Fun-1.3B-InP/"]
            WAN_CONFIG["config.json"]
            WAN_WEIGHTS["diffusion_pytorch_model.safetensors"]
            WAN_OTHER["tokenizer files, scheduler configs"]
        end
        
        subgraph WAV2VEC["wav2vec2-base-960h/"]
            W2V_CONFIG["config.json"]
            W2V_WEIGHTS["pytorch_model.bin"]
            W2V_TOKENIZER["tokenizer files"]
        end
        
        subgraph TRANSFORMER["transformer/"]
            TRANS_WEIGHTS["diffusion_pytorch_model.safetensors"]
        end
    end
    
    subgraph HF["Hugging Face Downloads"]
        HF_WAN["alibaba-pai/Wan2.1-Fun-1.3B-InP"]
        HF_WAV["facebook/wav2vec2-base-960h"] 
        HF_ECHO["BadToBest/EchoMimicV3"]
    end
    
    HF_WAN --> WAN
    HF_WAV --> WAV2VEC
    HF_ECHO --> TRANS_WEIGHTS
```

### Required Model Downloads

| Model Component | Repository | Local Path | Purpose |
|-----------------|------------|------------|---------|
| **Wan2.1-Fun-1.3B-InP** | [alibaba-pai/Wan2.1-Fun-1.3B-InP](https://huggingface.co/alibaba-pai/Wan2.1-Fun-1.3B-InP) | `./models/Wan2.1-Fun-1.3B-InP/` | Base diffusion model (1.3B parameters) |
| **wav2vec2-base** | [facebook/wav2vec2-base-960h](https://huggingface.co/facebook/wav2vec2-base-960h) | `./models/wav2vec2-base-960h/` | Audio feature encoder |
| **EchoMimicV3-preview** | [BadToBest/EchoMimicV3](https://huggingface.co/BadToBest/EchoMimicV3) | `./models/transformer/` | Fine-tuned transformer weights |

### Directory Structure Verification

After downloading, verify your model directory matches this structure:

```
./models/
├── Wan2.1-Fun-1.3B-InP/
│   ├── config.json
│   ├── diffusion_pytorch_model.safetensors
│   └── [additional model files]
├── wav2vec2-base-960h/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── [additional model files]
└── transformer/
    └── diffusion_pytorch_model.safetensors
```

Sources: [README.md:94-108]()

## Quick Inference Execution

Once the environment and models are prepared, you can run inference using the main entry point script. The system provides multiple configuration options for different use cases.

### Inference Execution Flow

```mermaid
graph LR
    subgraph INPUT["Input Sources"]
        AUDIO_FILE["audio.wav"]
        REF_IMAGE["reference.jpg"]
        PROMPT["text prompt"]
        MASK_DATA["face_mask.npy"]
    end
    
    subgraph SCRIPT["infer.py"]
        LOAD_MODELS["Load Models"]
        PROCESS_INPUTS["Process Inputs"]
        GENERATE["Generate Animation"]
        SAVE_OUTPUT["Save Video"]
    end
    
    subgraph MODELS["Model Components"]
        WAN_MODEL["WanTransformer3D"]
        WAV2VEC["Wav2Vec2Model"]
        VAE["AutoencoderKLWan"]
        CLIP["CLIPModel"]
    end
    
    subgraph OUTPUT["Generated Output"]
        VIDEO_FILE["output_video.mp4"]
    end
    
    INPUT --> SCRIPT
    SCRIPT --> MODELS
    MODELS --> OUTPUT
    
    LOAD_MODELS --> WAN_MODEL
    LOAD_MODELS --> WAV2VEC
    LOAD_MODELS --> VAE
    LOAD_MODELS --> CLIP
```

### Basic Inference Command

```bash
python infer.py
```

This command runs inference with default parameters using the demo datasets provided in the repository.

### Key Configuration Parameters

The inference script accepts several important parameters that control generation quality and performance:

| Parameter | Optimal Range | Effect | Usage |
|-----------|---------------|--------|--------|
| **Audio CFG** | 2-3 | Controls lip synchronization vs visual quality | Higher = better sync, lower = better visuals |
| **Text CFG** | 4-6 | Controls prompt following vs visual quality | Higher = better prompt adherence |
| **TeaCache Threshold** | 0-0.1 | Performance optimization | Caches computations for speed |
| **Sampling Steps** | 5 (head) / 15-25 (body) | Quality vs speed tradeoff | More steps = higher quality |
| **Long Video CFG** | Special mode | For videos >138 frames | Extended generation capability |

Sources: [README.md:110-119]()

## Verification and Next Steps

### Testing Installation

After installation, verify everything works correctly by running the default inference:

```bash
python infer.py
```

This should complete without errors and generate a test video using the provided demo data.

### Troubleshooting Common Issues

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| CUDA out of memory | Insufficient GPU VRAM | Use smaller batch size or lower resolution |
| Model loading failed | Incorrect directory structure | Verify model paths match expected structure |
| Import errors | Missing dependencies | Reinstall requirements.txt |
| Slow inference | Not using GPU acceleration | Check CUDA installation and GPU availability |

### What's Next

Once you have EchoMimicV3 running, explore these areas:

- **[Demo Datasets](#4.2)** - Learn about the provided sample data and how to use your own inputs
- **[Configuration Options](#4.1)** - Deep dive into parameter tuning for optimal results  
- **[System Architecture](#3)** - Understand the technical components and model pipeline
- **[Distributed Training](#5)** - Scale up for multi-GPU processing and optimization

Sources: [README.md:75-119]()

---

