<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- requirements.txt

</details>



This page provides a practical guide to installing LongCat-Video and running your first inference. It covers the essential steps to set up your environment, download model weights, and execute basic generation tasks across the supported modes: Text-to-Video, Image-to-Video, Video-Continuation, and the LongCat-Video-Avatar extension.

For detailed information about specific dependencies and version requirements, see [Installation & Dependencies](#2.1). For comprehensive documentation of all inference options and command-line arguments, see [Running Demos](#2.3). For architectural details about how the system works, see [Core Architecture](#3).

---

## Prerequisites

Before installing LongCat-Video, ensure your system meets the following requirements:

| Requirement | Specification |
|------------|---------------|
| **Operating System** | Linux (Ubuntu 20.04+ recommended) |
| **Python Version** | 3.10 [README.md:70]() |
| **CUDA Version** | 12.4 or compatible [README.md:74]() |
| **GPU Memory** | Minimum 24GB VRAM (e.g., NVIDIA RTX 3090, A5000, or better) |
| **Disk Space** | ~30GB for model weights and dependencies |

**Multi-GPU Support**: For distributed inference using context parallelism, you need multiple GPUs with NVLink or similar high-bandwidth interconnects [README.md:118-123]().

Sources: [README.md:54-74]()

---

## Installation Workflow

The following diagram illustrates the installation process and component dependencies:

**Installation Flow with Code Entities**

```mermaid
graph TB
    START["Start Installation"]
    
    subgraph "Environment Setup"
        CLONE["git clone<br/>LongCat-Video repo"]
        CONDA["conda create -n longcat-video<br/>python=3.10"]
        ACTIVATE["conda activate<br/>longcat-video"]
    end
    
    subgraph "Core Dependencies"
        TORCH["pip install torch==2.6.0<br/>torchvision==0.21.0<br/>torchaudio==2.6.0"]
        FLASH_DEPS["pip install ninja<br/>psutil packaging"]
        FLASH["pip install<br/>flash_attn==2.7.4.post1"]
    end
    
    subgraph "Additional Requirements"
        REQ["pip install -r requirements.txt"]
        AVATAR_REQ["pip install -r requirements_avatar.txt<br/>conda install librosa ffmpeg"]
        
        TRANS["transformers==4.41.0"]
        DIFF["diffusers==0.35.1"]
        EINOPS["einops==0.8.0"]
        AV["av==12.0.0"]
        CV["opencv-python==4.9.0.80"]
    end
    
    subgraph "Model Weights"
        HF_CLI["pip install huggingface_hub[cli]"]
        DOWNLOAD["huggingface-cli download<br/>meituan-longcat/LongCat-Video"]
    end
    
    READY["Ready for Inference"]
    
    START --> CLONE
    CLONE --> CONDA
    CONDA --> ACTIVATE
    ACTIVATE --> TORCH
    TORCH --> FLASH_DEPS
    FLASH_DEPS --> FLASH
    FLASH --> REQ
    REQ --> AVATAR_REQ
    
    AVATAR_REQ --> TRANS
    AVATAR_REQ --> DIFF
    AVATAR_REQ --> EINOPS
    AVATAR_REQ --> AV
    AVATAR_REQ --> CV
    
    TRANS --> HF_CLI
    HF_CLI --> DOWNLOAD
    DOWNLOAD --> READY
```

Sources: [README.md:59-108](), [requirements.txt:1-15]()

---

## Step-by-Step Installation

For a detailed breakdown of the installation process, including environment configuration and backend selection, see [Installation & Dependencies](#2.1).

### 1. Repository and Environment
Clone the repository and create a Python 3.10 environment [README.md:59-71]().

### 2. Core Libraries
Install PyTorch 2.6.0 with CUDA 12.4 support [README.md:74](). FlashAttention-2 is required for optimal performance and is enabled by default [README.md:80,92]().

### 3. Dependency Lists
Install standard generation requirements via `requirements.txt` [README.md:83](). If using Avatar features, additional packages like `librosa` and `ffmpeg` are required via `requirements_avatar.txt` [README.md:86-88]().

Sources: [README.md:59-92](), [requirements.txt:1-15]()

---

## Model Download

LongCat-Video requires downloading specific model checkpoints from HuggingFace. For detailed instructions and direct links, see [Model Download](#2.2).

The primary checkpoints available are:
*   **LongCat-Video**: Foundational model for T2V, I2V, and VC [README.md:98]().
*   **LongCat-Video-Avatar-1.5**: Upgraded audio-driven generation model using Whisper-large-v3 [README.md:100]().

Weights should be downloaded using `huggingface-cli` and placed in the `./weights/` directory [README.md:102-108]().

Sources: [README.md:94-108]()

---

## Running Your First Inference

Once installation is complete, you can generate video using single-GPU or multi-GPU configurations. For a full list of demo scripts and commands, see [Running Demos](#2.3).

### Quick Start: Text-to-Video
```bash
torchrun run_demo_text_to_video.py \
    --checkpoint_dir=./weights/LongCat-Video \
    --enable_compile
```
This command initializes the pipeline and generates a 720p video at 30fps [README.md:111-114]().

### Multi-GPU with Context Parallelism
For faster inference on multiple GPUs, use the `--context_parallel_size` flag [README.md:122]():
```bash
torchrun --nproc_per_node=2 run_demo_text_to_video.py \
    --context_parallel_size=2 \
    --checkpoint_dir=./weights/LongCat-Video
```

**Execution Flow with Code Entities**

```mermaid
graph LR
    subgraph "Entry Points"
        T2V["run_demo_text_to_video.py"]
        I2V["run_demo_image_to_video.py"]
        VC["run_demo_video_continuation.py"]
        AVATAR["run_demo_avatar.py"]
        STREAM["run_streamlit.py"]
    end
    
    subgraph "Core Pipeline"
        PIPE["LongCatVideoPipeline"]
        
        T2V_FUNC["generate_t2v()"]
        I2V_FUNC["generate_i2v()"]
        VC_FUNC["generate_vc()"]
    end
    
    subgraph "Core Models"
        DIT["LongCatVideoTransformer3DModel"]
        VAE["AutoencoderKLWan"]
        TEXT["UMT5EncoderModel"]
        SCHED["FlowMatchEulerDiscreteScheduler"]
    end
    
    T2V --> PIPE
    I2V --> PIPE
    VC --> PIPE
    AVATAR --> PIPE
    STREAM --> PIPE
    
    PIPE --> T2V_FUNC
    PIPE --> I2V_FUNC
    PIPE --> VC_FUNC
    
    T2V_FUNC --> DIT
    I2V_FUNC --> DIT
    VC_FUNC --> DIT
    
    PIPE --> TEXT
    PIPE --> VAE
    PIPE --> SCHED
```

Sources: [README.md:111-131]()

---

## Next Steps

Now that you have LongCat-Video installed and running, explore:

- **[Installation & Dependencies](#2.1)**: Detailed breakdown of each dependency and backend configuration.
- **[Model Download](#2.2)**: Specific HuggingFace repository IDs and checkpoint structures.
- **[Running Demos](#2.3)**: Comprehensive guide to all demo scripts including Avatar and long video generation.
- **[Core Architecture](#3)**: Understand the unified framework and the role of the 13.6B parameter DiT.
- **[LongCat-Video-Avatar](#5)**: Learn about expressive audio-driven character animation.

Sources: [README.md:31-51]()

---

