<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 6 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [requirements.txt](requirements.txt)

</details>



This page provides instructions for installing and setting up the MAGVIT (Masked Generative Video Transformer) environment. For information about using the pre-trained models after installation, see [Pretrained Models](#7).

## Prerequisites

Before installing MAGVIT, ensure your system meets the following requirements:

- CUDA 11
- CuDNN 8.6 (required for JAX)
- Python 3.10 (recommended)

A specific VM image has been tested with the MAGVIT codebase: [NVIDIA GPU-Optimized VM Image](https://console.cloud.google.com/marketplace/product/nvidia-ngc-public/nvidia-gpu-optimized-vmi).

Sources: [README.md:51-53]()

## Installation Methods

MAGVIT offers two installation methods: using Conda or using pip directly.

### Installation Process Flow

**Installation Process Overview**
```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"Conda"| C["Install Conda<br>(if not installed)"]
    B -->|"Pip"| D["Ensure Python 3.10<br>is installed"]
    
    C --> E["Clone MAGVIT<br>Repository"]
    D --> F["Clone MAGVIT<br>Repository"]
    
    E --> G["Run:<br>conda env create -f environment.yaml"]
    F --> H["Run:<br>pip install -r requirements.txt"]
    
    G --> I["Activate Environment:<br>conda activate magvit"]
    H --> J["Installation Complete"]
    
    I --> J
```

Sources: [README.md:49-64]()

### Using Conda (Recommended)

Conda is the recommended installation method as it creates an isolated environment with all required dependencies:

1. Ensure you have Conda installed on your system
2. Clone the MAGVIT repository:
   ```
   git clone https://github.com/google-research/magvit.git
   cd magvit
   ```
3. Create and activate the Conda environment:
   ```
   conda env create -f environment.yaml
   conda activate magvit
   ```

The `environment.yaml` file creates a Python 3.10 environment and installs all dependencies listed in `requirements.txt`.

Sources: [README.md:55-58](), [environment.yaml]()

### Using Pip

Alternatively, you can install dependencies directly using pip:

```
pip install -r requirements.txt
```

This method is useful if you prefer not to use Conda or want to install dependencies in an existing Python environment.

Sources: [README.md:62-64](), [requirements.txt]()

## System Dependencies

MAGVIT relies on several key libraries and frameworks, particularly JAX with CUDA support for GPU acceleration.

**Configuration Files and Dependencies Mapping**
```mermaid
graph TD
    A["Installation Configuration Files"] --> B["environment.yaml"]
    A --> C["requirements.txt"]
    
    B --> D["Python 3.10"]
    B --> C
    
    C --> E["jax[cuda11_pip]"]
    C --> F["einops"]
    C --> G["mediapy"]
    C --> H["tensorflow-gan"]
    C --> I["scenic (GitHub repo)"]
    C --> J["dmvr (GitHub repo)"]
    C --> K["JAX CUDA releases URL"]
    
    subgraph "Core Configuration Files"
    B
    C
    end
    
    subgraph "Required Dependencies"
    D
    E
    F
    G
    H
    I
    J
    K
    end
```

Sources: [environment.yaml](), [requirements.txt]()

### Key Dependencies

The following table details MAGVIT's primary dependencies:

| Dependency | Purpose |
|------------|---------|
| JAX with CUDA | Core ML framework for GPU-accelerated computation |
| einops | Tensor operations library for readable tensor manipulation |
| mediapy | Media processing library for handling video data |
| tensorflow-gan | GAN-related utilities |
| scenic | Google Research computer vision library (GitHub) |
| dmvr | DeepMind Video Reader library (GitHub) |

**Dependency Code Mapping**
```mermaid
graph TD
    A["MAGVIT System"] --> B["JAX (CUDA 11)"]
    A --> C["einops"]
    A --> D["mediapy"]
    A --> E["tensorflow-gan"]
    A --> F["scenic"]
    A --> G["dmvr"]
    
    B --> H["requirements.txt:1"]
    C --> I["requirements.txt:2"]
    D --> J["requirements.txt:3"]
    E --> K["requirements.txt:4"]
    F --> L["requirements.txt:5"]
    G --> M["requirements.txt:6"]
    
    subgraph "Core ML Components"
    B["JAX (CUDA 11)"]
    end
    
    subgraph "External GitHub Repositories"
    F["scenic"]
    G["dmvr"]
    end
```

Sources: [requirements.txt:1-7]()

## System Requirements and CUDA Configuration

MAGVIT requires specific CUDA configurations to function properly with JAX:

**CUDA Configuration Dependencies**
```mermaid
graph TD
    A["System Requirements"] --> B["CUDA 11"]
    A --> C["CuDNN 8.6"]
    
    B --> D["JAX CUDA Support"]
    C --> D
    
    D --> E["JAX CUDA Releases URL"]
    E --> F["requirements.txt:7"]
    
    subgraph "Hardware Requirements"
    G["NVIDIA GPU"]
    end
    
    G --> B
```

Sources: [README.md:51-53](), [requirements.txt:1-7]()

## Troubleshooting

### Common Issues

1. **JAX CUDA Compatibility**
   - If you encounter JAX-CUDA compatibility issues, verify you have the correct CUDA version (11) installed
   - JAX CUDA dependencies are fetched from a specific URL defined in [requirements.txt:7]()

2. **GitHub Repository Dependencies**
   - The installation depends on repositories (Scenic, DMVR) fetched directly from GitHub
   - If these repositories change or become unavailable, installation might fail

3. **CUDA Configuration**
   - Ensure CUDA paths are properly configured in your environment
   - JAX GPU functionality requires proper configuration to detect your GPU

Sources: [requirements.txt:1-7](), [README.md:51-53]()

## Next Steps

After installation, you can proceed to using the pretrained models. See [Pretrained Models](#7) for more information about the available models and how to use them.

---

