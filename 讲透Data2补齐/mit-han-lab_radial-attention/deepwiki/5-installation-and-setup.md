<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 5 Installation and Setup · fetched 2026-11-22 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a complete guide for setting up the Radial Attention development environment, installing all required dependencies, and configuring the system for video diffusion model inference. The installation process involves setting up Python environments, installing deep learning frameworks, and configuring specialized sparse attention libraries.

For information about using the system after installation, see [Usage and Inference](#4). For detailed dependency requirements and version specifications, see [Dependencies and Requirements](#5.1). For development tool configuration including pre-commit hooks and code formatting, see [Development Configuration](#5.2).

## Prerequisites and System Requirements

The Radial Attention system requires specific hardware and software configurations to function optimally. The system is designed for GPU-accelerated inference with CUDA support.

### Hardware Requirements

- **GPU**: NVIDIA GPU with CUDA Compute Capability 7.0 or higher
- **Memory**: Minimum 16GB GPU memory recommended for standard inference
- **Storage**: At least 50GB free disk space for models and dependencies

### Software Requirements

- **Operating System**: Linux (Ubuntu 18.04+ recommended) or macOS
- **CUDA**: Version 12.4 (recommended) or compatible versions
- **Python**: Version 3.12 (required)
- **Git**: For repository cloning with submodule support

**Installation Flow Overview**

```mermaid
graph TD
    A["clone_repository"] --> B["setup_conda_env"]
    B --> C["install_pytorch"]
    C --> D["install_requirements"]
    D --> E["install_flash_attn"]
    E --> F["install_flashinfer"]
    F --> G["verify_installation"]
    
    subgraph "Repository Setup"
        A
        H["git_submodules"] --> A
    end
    
    subgraph "Environment Setup"
        B
        I["python_3_12"] --> B
        J["conda_activate"] --> B
    end
    
    subgraph "Core Dependencies"
        C
        D
        K["torch_2_5_1"] --> C
        L["requirements_txt"] --> D
    end
    
    subgraph "Specialized Libraries"
        E
        F
        M["flash_attn_build"] --> E
        N["flashinfer_whl"] --> F
    end
```

Sources: [README.md:50-75]()

## Repository Setup

### Cloning the Repository

The repository must be cloned with the `--recursive` flag to properly initialize the FlashInfer submodule dependency.

```bash
git clone git@github.com:mit-han-lab/radial-attention --recursive
cd radial-attention
```

The `--recursive` flag is essential because the system depends on the FlashInfer library, which is included as a Git submodule. The submodule configuration is defined in [.gitmodules:1-4](), which specifies the FlashInfer repository location.

**Repository Structure After Cloning**

```mermaid
graph TB
    A["radial-attention/"] --> B["radial_attn/"]
    A --> C["scripts/"]
    A --> D["examples/"]
    A --> E["flashinfer/"]
    A --> F["requirements.txt"]
    A --> G["README.md"]
    
    B --> B1["attn_mask.py"]
    B --> B2["utils.py"]
    B --> B3["__init__.py"]
    
    C --> C1["hunyuan_t2v_inference.sh"]
    C --> C2["wan_t2v_inference.sh"]
    
    E --> E1["flashinfer_submodule"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [README.md:54-56](), [.gitmodules:1-4]()

## Environment Configuration

### Conda Environment Setup

Create and activate a dedicated conda environment with Python 3.12:

```bash
conda create -n radial python==3.12 -y
conda activate radial
```

Python 3.12 is specifically required for compatibility with the deep learning frameworks and sparse attention libraries used in the system.

### CUDA and PyTorch Installation

Install PyTorch 2.5.1 with CUDA 12.4 support:

```bash
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu124
```

The specific version requirements are critical for compatibility with FlashInfer and the sparse attention implementations. The CUDA 12.4 version provides optimal performance for the block-sparse attention operations.

Sources: [README.md:62-67]()

## Dependency Installation

### Core Dependencies

Install the core Python dependencies from the requirements file:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file contains over 100 dependencies including:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Deep Learning | `torch==2.5.1+cu124`, `torchvision==0.20.1+cu124` | Core ML framework |
| Transformers | `transformers==4.46.3`, `diffusers` (from git) | Model architectures |
| Acceleration | `accelerate==1.1.1`, `triton==3.1.0` | Training/inference optimization |
| Computer Vision | `opencv-python==4.9.0.80`, `pillow==10.2.0` | Image/video processing |
| Scientific Computing | `numpy==1.26.4`, `scipy==1.15.1` | Numerical operations |

**Dependency Architecture**

```mermaid
graph TB
    subgraph "Core Framework"
        A["torch==2.5.1"]
        B["transformers==4.46.3"]
        C["diffusers_git"]
    end
    
    subgraph "Acceleration Libraries"
        D["accelerate==1.1.1"]
        E["triton==3.1.0"]
        F["flash-attn"]
        G["flashinfer-python"]
    end
    
    subgraph "Model Support"
        H["peft==0.15.2"]
        I["safetensors==0.4.3"]
        J["huggingface-hub==0.27.1"]
    end
    
    subgraph "Utilities"
        K["einops==0.7.0"]
        L["opencv-python==4.9.0.80"]
        M["tqdm==4.66.2"]
    end
    
    A --> D
    A --> E
    B --> C
    C --> H
    D --> F
    E --> G
    
    F --> A
    G --> A
```

Sources: [requirements.txt:1-104]()

### Flash Attention Installation

Install Flash Attention for optimized attention computation:

```bash
pip install flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is required to ensure proper compilation with the existing CUDA environment.

### FlashInfer Installation

Install FlashInfer for block-sparse attention operations:

```bash
pip install flashinfer-python -i https://flashinfer.ai/whl/cu124/torch2.5/
```

FlashInfer provides the core block-sparse attention functionality that enables the O(n log n) complexity of radial attention. The specific index URL ensures compatibility with CUDA 12.4 and PyTorch 2.5.

Sources: [README.md:69-75]()

## Installation Verification

### Basic Import Test

Verify the installation by testing core imports:

```python
import torch
import radial_attn
from radial_attn.attn_mask import RadialAttention, MaskMap
import flashinfer
```

### GPU Availability Check

Verify CUDA and GPU availability:

```python
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU count: {torch.cuda.device_count()}")
```

### Quick Functionality Test

Test basic radial attention mask generation:

```python
from radial_attn.attn_mask import RadialAttention

# Test mask generation
mask_fn = RadialAttention(
    num_frames=16,
    height=32,
    width=32,
    decay_factor=0.5,
    dense_layers=0,
    dense_timesteps=0
)

# Generate test mask
block_indices, block_offset = mask_fn()
print(f"Generated mask with {len(block_indices)} blocks")
```

## Common Installation Issues

### CUDA Version Mismatch

If you encounter CUDA version conflicts:

1. Verify your system CUDA version: `nvidia-smi`
2. Ensure PyTorch CUDA version matches: `torch.version.cuda`
3. Reinstall PyTorch with the correct CUDA version

### FlashInfer Compilation Issues

If FlashInfer installation fails:

1. Ensure CUDA development tools are installed
2. Verify `nvcc` is available in PATH
3. Try installing from source if wheel installation fails

### Memory Issues During Installation

For systems with limited memory:

1. Use `pip install --no-cache-dir` to avoid caching large packages
2. Install dependencies in smaller batches
3. Close other applications during installation

**Installation Troubleshooting Flow**

```mermaid
graph TD
    A["installation_error"] --> B{"cuda_error?"}
    B -->|Yes| C["check_nvidia_smi"]
    B -->|No| D{"flashinfer_error?"}
    
    C --> E["reinstall_pytorch_cuda"]
    D -->|Yes| F["install_cuda_dev_tools"]
    D -->|No| G{"memory_error?"}
    
    F --> H["rebuild_flashinfer"]
    G -->|Yes| I["use_no_cache_dir"]
    G -->|No| J["check_python_version"]
    
    E --> K["verify_installation"]
    H --> K
    I --> K
    J --> K
```

Sources: [README.md:59-75]()

## Next Steps

After successful installation, you can:

1. Run inference examples using the shell scripts in [Usage and Inference](#4)
2. Configure development tools as described in [Development Configuration](#5.2)
3. Explore model-specific integrations in [Model Integrations](#3)

The installation provides all necessary components for running radial attention with HunyuanVideo and WAN models, including the sparse attention processors, mask generation utilities, and inference scripts.

Sources: [README.md:50-101]()

---

