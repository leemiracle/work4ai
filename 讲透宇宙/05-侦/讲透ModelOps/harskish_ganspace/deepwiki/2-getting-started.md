<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SETUP.md](SETUP.md)

</details>



This document covers the initial setup, installation, and basic usage of GANSpace to help you begin analyzing and manipulating GAN latent spaces. GANSpace discovers interpretable controls in generative models through Principal Component Analysis applied to activation spaces.

For detailed configuration options, see [Configuration System](#3.2). For comprehensive usage examples, see [Examples and Tutorials](#5). For information about the underlying PCA analysis engine, see [PCA Analysis Engine](#4.2).

## Prerequisites

GANSpace requires specific system dependencies and hardware capabilities for optimal performance.

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|--------|
| Python | 3.7 | Specified in conda environment |
| PyTorch | 1.3+ | GPU support recommended |
| CUDA | 10.0+ | Required for interactive viewer |
| GPU Memory | 4GB+ | Minimum for most models |
| RAM | 16GB+ | For large-scale PCA computations |

### Hardware Dependencies

For the interactive viewer (`interactive.py`) functionality:
- NVIDIA GPU with CUDA support
- OpenGL compatibility
- PyCUDA with OpenGL support
- Sufficient VRAM for model inference

**Sources:** [SETUP.md:1-36](), [README.md:2-3]()

## Installation Process

### Environment Setup Workflow

```mermaid
flowchart TD
    A["Install anaconda/miniconda"] --> B["Clone repository"]
    B --> C["Create conda environment"]
    C --> D["Activate environment"]
    D --> E["Install dependencies"]
    E --> F["Setup submodules"]
    F --> G["Download NLTK data"]
    G --> H{"Interactive viewer needed?"}
    H -->|Yes| I["Install PyCUDA + Glumpy"]
    H -->|No| J["Setup complete"]
    I --> K{"StyleGAN2 optimization?"}
    K -->|Yes| L["Compile CUDA kernels"]
    K -->|No| J
    L --> J
```

**Sources:** [SETUP.md:1-36]()

### Core Installation Steps

1. **Repository Setup**
   ```bash
   git clone https://github.com/harskish/ganspace/
   cd ganspace
   ```

2. **Environment Creation**
   ```bash
   conda create -n ganspace python=3.7
   conda activate ganspace
   ```

3. **Dependency Installation**
   ```bash
   conda env update -f environment.yml --prune
   git submodule update --init --recursive
   python -c "import nltk; nltk.download('wordnet')"
   ```

**Sources:** [SETUP.md:2-8]()

### Platform-Specific Setup

#### Windows Interactive Viewer Setup
```bash
pip install deps/windows/*
```

#### Linux Interactive Viewer Setup
```bash
# Install CUDA toolkit matching environment.yml version
tar -xzf pycuda-VERSION.tar.gz
cd pycuda-VERSION
python configure.py --cuda-enable-gl --cuda-root=/path/to/cuda
make install
pip install setuptools cython glumpy
```

**Sources:** [SETUP.md:15-25]()

## Entry Points and Command Structure

### Command-Line Interface Architecture

```mermaid
graph TB
    subgraph "User Entry Points"
        CLI_INT["interactive.py"]
        CLI_VIZ["visualize.py"]
        NOTEBOOKS["Jupyter Notebooks"]
    end
    
    subgraph "Core Parameters"
        MODEL["--model"]
        CLASS["--class"]
        LAYER["--layer"]
        SAMPLES["-n samples"]
        COMPONENTS["-c components"]
    end
    
    subgraph "Model Options"
        BIGGAN512["BigGAN-512"]
        BIGGAN256["BigGAN-256"]
        STYLEGAN["StyleGAN"]
        STYLEGAN2["StyleGAN2"]
        PROGAN["ProGAN"]
    end
    
    subgraph "Processing Pipeline"
        CONFIG["config.py"]
        DECOMP["decomposition.py"]
        WRAPPERS["models/wrappers.py"]
        CACHE["cache/components/"]
    end
    
    CLI_INT --> MODEL
    CLI_VIZ --> MODEL
    MODEL --> BIGGAN512
    MODEL --> STYLEGAN2
    MODEL --> STYLEGAN
    
    CLI_INT --> CONFIG
    CLI_VIZ --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> WRAPPERS
    DECOMP --> CACHE
```

**Sources:** [README.md:24-61](), [interactive.py](), [visualize.py]()

### Basic Usage Commands

#### Interactive Model Exploration

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `python interactive.py --model=BigGAN-512 --class=husky --layer=generator.gen_z -n=1_000_000` | Explore BigGAN latent space | `generator.gen_z` layer |
| `python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000` | Explore StyleGAN2 W space | `--use_w` flag |
| `python interactive.py --model=StyleGAN2 --class=car --layer=style -n=1_000_000` | Explore StyleGAN2 Z space | Default Z space |

#### Principal Component Visualization

| Command | Purpose | Output Location |
|---------|---------|-----------------|
| `python visualize.py --model=StyleGAN2 --class=ffhq --use_w --layer=style` | Generate component visualizations | Console output |
| `python visualize.py --model=StyleGAN --class=wikiart --batch --video` | Create component videos | `./out` directory |

**Sources:** [README.md:24-47]()

## Parameter Configuration

### Core Command Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--model` | `[ProGAN, BigGAN-512, BigGAN-256, BigGAN-128, StyleGAN, StyleGAN2]` | GAN architecture |
| `--class` | Model-specific | Dataset class (empty to list options) |
| `--layer` | Model-specific | Target layer (empty to list options) |
| `--use_w` | Flag | Use W space for StyleGAN models |
| `--inputs` | Directory path | Load saved edits from directory |
| `-n` | Integer | Number of PCA samples |
| `-b` | Integer | Override minibatch size |
| `-c` | Integer | Number of components to keep |

**Sources:** [README.md:50-61]()

## First Steps Workflow

### Quick Start for Different Use Cases

```mermaid
flowchart TD
    START["Getting Started"] --> PURPOSE{"What's your goal?"}
    
    PURPOSE -->|"Interactive Exploration"| INTERACTIVE["Use interactive.py"]
    PURPOSE -->|"Batch Analysis"| BATCH["Use visualize.py"]
    PURPOSE -->|"Research/Demo"| NOTEBOOKS["Use Jupyter notebooks"]
    
    INTERACTIVE --> MODEL_SELECT["Select model and class"]
    BATCH --> MODEL_SELECT
    NOTEBOOKS --> COLAB["Try Ganspace_colab.ipynb"]
    
    MODEL_SELECT --> LAYER_SELECT["Choose analysis layer"]
    LAYER_SELECT --> SAMPLE_SIZE["Set sample size (-n)"]
    SAMPLE_SIZE --> RUN["Execute command"]
    
    RUN --> CACHE_CHECK{"Components cached?"}
    CACHE_CHECK -->|"No"| COMPUTE["Compute PCA (may take time)"]
    CACHE_CHECK -->|"Yes"| LOAD_FAST["Load from cache"]
    
    COMPUTE --> SAVE_CACHE["Save to cache/components/"]
    SAVE_CACHE --> RESULTS["View results"]
    LOAD_FAST --> RESULTS
    
    COLAB --> RESULTS
```

**Sources:** [README.md:18-70](), [notebooks/Ganspace_colab.ipynb]()

### Recommended First Commands

1. **List Available Options**
   ```bash
   python interactive.py --model=StyleGAN2 --class=  # Lists available classes
   python interactive.py --model=StyleGAN2 --class=ffhq --layer=  # Lists layers
   ```

2. **Quick Test Run**
   ```bash
   python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=10_000
   ```

3. **Full Analysis**
   ```bash
   python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000
   ```

**Sources:** [README.md:29-33]()

## Common Issues and Solutions

### Known Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| Interactive viewer freezes on startup | Ubuntu 18.04 | Click terminal window, press Ctrl key |
| CUDA compilation errors | Linux | Ensure CUDA toolkit version matches `environment.yml` |
| PyCUDA installation fails | Linux | Use `--cuda-enable-gl` flag during configuration |
| Out of memory errors | All | Reduce batch size with `-b` parameter |

### Troubleshooting Steps

1. **Verify Installation**
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   python -c "import nltk; print('NLTK OK')"
   ```

2. **Test StyleGAN2 CUDA Kernels** (if installed)
   ```bash
   python -c "import torch; import upfirdn2d_op; import fused; print('OK')"
   ```

3. **Check Available Models**
   ```bash
   python -c "from models.wrappers import get_model; print('Models OK')"
   ```

**Sources:** [README.md:73-74](), [SETUP.md:27-35]()

## Next Steps

After successful installation:

1. **Explore Interactive Mode**: Start with `interactive.py` for real-time manipulation
2. **Try Visualization**: Use `visualize.py` for batch analysis and image strips  
3. **Experiment with Notebooks**: Open `notebooks/Ganspace_colab.ipynb` for guided examples
4. **Understand Configuration**: Review available parameters in [Configuration System](#3.2)
5. **Learn Architecture**: Study the [Core Architecture](#4) for deeper understanding

**Sources:** [README.md:63-70]()

---

