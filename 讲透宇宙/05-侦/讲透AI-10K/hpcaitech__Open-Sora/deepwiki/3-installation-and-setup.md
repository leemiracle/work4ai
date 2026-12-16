<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 3 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)
- [opensora/__init__.py](opensora/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up the Open-Sora video generation system. It covers environment preparation, package installation, optional optimizations, and verification steps to ensure the system is correctly configured. For information about using Open-Sora once installed, see [Using Open-Sora](#4).

## System Requirements

Before installation, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Python    | 3.10                | 3.10        |
| CUDA      | 11.8                | 12.1        |
| GPU       | NVIDIA GPU with 24GB VRAM | NVIDIA GPU with 80GB VRAM (A100/H100) |
| Storage   | 10GB for code and models | 50GB+ for models and generated content |

For high-resolution video generation (720p or higher), multiple GPUs or high-memory GPUs are recommended.

## Basic Installation

### 1. Setting up Python Environment

It's recommended to use a dedicated virtual environment for Open-Sora:

```bash
# Create a virtual environment with conda
conda create -n opensora python=3.10
conda activate opensora

# Alternatively, use venv
python3.10 -m venv opensora
source opensora/bin/activate  # Linux/macOS
```

### 2. Installing Open-Sora

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Package"]
    B --> C["Install Core Dependencies"]
    C --> D["Install Optional Dependencies"]
    
    subgraph "Core Installation"
        A
        B
        C
    end
    
    subgraph "Optional Performance Optimizations"
        D --> E["Flash Attention"]
        D --> F["xformers"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Clone the repository and install the package:

```bash
# Clone the repository
git clone https://github.com/hpcaitech/Open-Sora
cd Open-Sora

# Install the package
pip install -v .  # For normal installation
# or
pip install -v -e .  # For development mode

# Install xformers (adjust CUDA version as needed)
pip install xformers==0.0.27.post2 --index-url https://download.pytorch.org/whl/cu121

# Install flash-attn
pip install flash-attn --no-build-isolation
```

Sources: [README.md:144-157]()

### 3. Core Dependencies

The main dependencies are specified in `requirements.txt` and are automatically installed when running `pip install -v .`. Key dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch      | 2.4.0   | PyTorch deep learning framework |
| torchvision | 0.19.0 | Computer vision utilities for PyTorch |
| colossalai | ≥0.4.4  | Distributed training and optimization |
| mmengine   | ≥0.10.3 | Training pipeline and configuration |
| ftfy       | ≥6.2.0  | Text preprocessing for T5 encoder |
| av         | 13.1.0  | Video loading and processing |
| openai     | ≥1.52.2 | Optional for prompt refinement |

Sources: [requirements.txt:1-16]()

## Optional Performance Optimizations

For improved performance, especially for high-resolution video generation, additional optimizations can be installed:

### 1. Flash Attention 3

Flash Attention provides significant speedups for attention computation:

```bash
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention/hopper
python setup.py install
```

Sources: [README.md:159-165]()

### 2. Automatic Mixed Precision

Open-Sora supports torch bfloat16 for training and inference. This is enabled by default in the configuration files.

## Model Weights Download

```mermaid
flowchart LR
    A["Download Model Weights"] --> B["HuggingFace"]
    A --> C["ModelScope"]
    
    B --> D["huggingface-cli download"]
    C --> E["modelscope download"]
    
    D --> F["./ckpts"]
    E --> F
    
    F --> G["T5 Text Encoder"]
    F --> H["STDiT Diffusion Model"]
    F --> I["VAE Compression Network"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
```

To download the pre-trained models, use one of the following methods:

### From HuggingFace:

```bash
pip install "huggingface_hub[cli]"
huggingface-cli download hpcai-tech/Open-Sora-v2 --local-dir ./ckpts
```

### From ModelScope:

```bash
pip install modelscope
modelscope download hpcai-tech/Open-Sora-v2 --local_dir ./ckpts
```

Sources: [README.md:169-183]()

## Verification

After installation, verify that Open-Sora is correctly installed by running a simple text-to-video generation:

```bash
# Verify with a small resolution test
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --sampling_option.seed 42
```

If the installation is successful, this will generate a video in the `samples` directory.

Sources: [README.md:189-191]()

## Running the Gradio Web Interface

```mermaid
flowchart TD
    A["Launch Gradio App"] --> B["app.py"]
    
    B --> C["Model Initialization"]
    C --> D["Text Encoder"]
    C --> E["ST-DiT Model"]
    C --> F["VAE Model"]
    
    B --> G["Web Interface"]
    G --> H["Text Input"]
    G --> I["Resolution/Aspect Settings"]
    G --> J["Generation Parameters"]
    G --> K["Reference Image (optional)"]
    
    G --> L["Generate Video"]
    L --> M["Output Video"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
    style K fill:#f9f9f9,stroke:#333,stroke-width:1px
    style L fill:#f9f9f9,stroke:#333,stroke-width:1px
    style M fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For a user-friendly interface, Open-Sora provides a Gradio web application:

```bash
python gradio/app.py
```

The Gradio interface provides options for:
- Text-to-Video generation
- Image-to-Video generation
- Controlling resolution and aspect ratio
- Adjusting generation parameters
- Using reference images

Available command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model-type` | Model version | `v1.3` |
| `--output` | Output directory | `./outputs` |
| `--port` | Server port | Auto-selected |
| `--host` | Server host | `0.0.0.0` |
| `--share` | Create public URL | `False` |
| `--enable-optimization` | Enable performance optimizations | `False` |

Sources: [gradio/app.py:144-161](), [gradio/app.py:593-754]()

## Multi-GPU Setup

For high-resolution video generation, you can use multiple GPUs with ColossalAI's sequence parallelism:

```bash
# Running with multiple GPUs
torchrun --nproc_per_node 8 --standalone scripts/diffusion/inference.py configs/diffusion/inference/768px.py --prompt "raining, sea"
```

The system will automatically distribute the workload across the available GPUs.

Sources: [README.md:203-208]()

## Common Issues and Solutions

### 1. CUDA Out of Memory

If you encounter CUDA out of memory errors:

- Enable memory offloading: `--offload True`
- Use multiple GPUs with sequence parallelism
- Reduce resolution or video length
- Reduce batch size

Example with offloading:
```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --offload True
```

### 2. Missing Dependencies

If you encounter missing dependency errors, ensure all required packages are installed:

```bash
pip install -v -e .  # Reinstall package with dependencies
```

### 3. Model Loading Failures

If the model fails to load, check that you've downloaded the correct model weights and that the path in the configuration is correct.

## Environment Variables

Some features of Open-Sora require setting environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | Required for prompt refinement and dynamic motion score | `export OPENAI_API_KEY=sk-xxxx` |

If you're using prompt refinement:

```bash
export OPENAI_API_KEY=sk-xxxx
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --refine-prompt True
```

Sources: [README.md:260-263]()

## System Architecture Overview

The following diagram shows how the installation and setup components fit into the overall Open-Sora architecture:

```mermaid
flowchart TD
    subgraph "Installation Components"
        EnvironmentSetup["Python Environment Setup"]
        Dependencies["Core Dependencies"]
        ModelWeights["Model Weights Download"]
        OptionalModules["Performance Optimizations"]
    end
    
    subgraph "Core Generation Pipeline"
        TextEncoder["T5 Text Encoder"]
        STDiT["ST-DiT Diffusion Model"]
        VAE["Video Compression Network"]
    end
    
    subgraph "Interface Options"
        GradioUI["Gradio Web Interface"]
        CommandLine["Command Line Interface"]
    end
    
    EnvironmentSetup --> Dependencies
    Dependencies --> OptionalModules
    Dependencies --> ModelWeights
    
    ModelWeights --> TextEncoder
    ModelWeights --> STDiT
    ModelWeights --> VAE
    
    TextEncoder --> GradioUI
    STDiT --> GradioUI
    VAE --> GradioUI
    
    TextEncoder --> CommandLine
    STDiT --> CommandLine
    VAE --> CommandLine
    
    style EnvironmentSetup fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Dependencies fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ModelWeights fill:#f9f9f9,stroke:#333,stroke-width:1px
    style OptionalModules fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TextEncoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style STDiT fill:#f9f9f9,stroke:#333,stroke-width:1px
    style VAE fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GradioUI fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CommandLine fill:#f9f9f9,stroke:#333,stroke-width:1px
```

This completes the installation and setup process for Open-Sora. After following these steps, you should have a fully functional system ready for video generation. For information on using Open-Sora, refer to the [Using Open-Sora](#4) guide.

---

