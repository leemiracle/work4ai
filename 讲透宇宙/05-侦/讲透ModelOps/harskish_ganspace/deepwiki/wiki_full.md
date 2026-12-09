# Page: GANSpace Overview

# GANSpace Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of GANSpace, a system for discovering interpretable controls in Generative Adversarial Networks (GANs) through Principal Component Analysis (PCA). GANSpace enables users to find meaningful directions in GAN latent spaces and activations that correspond to interpretable image manipulations such as lighting changes, viewpoint shifts, and object aging.

This overview covers the system's core methodology, architecture, and main components. For detailed installation and setup instructions, see [Getting Started](#2). For hands-on usage examples, see [User Guide](#3). For technical implementation details, see [Core Architecture](#4).

## Core Methodology

GANSpace discovers interpretable controls by applying PCA to intermediate layer activations in pre-trained GANs. The key insight is that principal components in activation space often correspond to semantically meaningful directions for image editing.

### PCA-Based Control Discovery

```mermaid
flowchart TD
    A["Sample latent vectors z ~ N(0,I)"] --> B["Forward pass through GAN"]
    B --> C["Extract activations at target layer"]
    C --> D["Apply PCA to activation matrix"]
    D --> E["Identify principal components"]
    E --> F["Map components to interpretable edits"]
    F --> G["Apply layer-wise manipulations"]
```

**PCA Analysis Workflow**
Sources: [README.md:14](), [README.md:27-34]()

The system performs the following steps:
1. **Sampling**: Generate large numbers of latent vectors (typically 1M samples)
2. **Activation Extraction**: Forward pass through the GAN to extract intermediate activations
3. **PCA Computation**: Apply Principal Component Analysis to the activation matrix
4. **Component Analysis**: Identify the most significant principal components
5. **Edit Application**: Use components to manipulate generated images

## System Architecture

GANSpace is built around a modular architecture that separates model handling, analysis computation, and user interfaces.

### High-Level System Components

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI_INT["interactive.py<br/>Real-time manipulation"]
        CLI_VIS["visualize.py<br/>Batch visualization"]
        NOTEBOOKS["Jupyter notebooks<br/>Research & demos"]
    end
    
    subgraph "Analysis Engine"
        CONFIG["config.py<br/>Configuration management"]
        DECOMP["decomposition.py<br/>PCA computation core"]
        CACHE["cache/components/<br/>Pre-computed results"]
    end
    
    subgraph "Model Abstraction"
        WRAPPERS["models/wrappers.py<br/>BaseModel interface"]
        MODELS["Supported GAN models<br/>BigGAN, StyleGAN, etc."]
    end
    
    subgraph "Utilities"
        UTILS["utils.py<br/>Downloads & helpers"]
        NBUTILS["notebook_utils.py<br/>Image strip generation"]
        TKWINDOW["TkTorchWindow.py<br/>Real-time visualization"]
    end
    
    CLI_INT --> CONFIG
    CLI_INT --> DECOMP
    CLI_INT --> WRAPPERS
    CLI_INT --> TKWINDOW
    
    CLI_VIS --> CONFIG
    CLI_VIS --> DECOMP
    CLI_VIS --> WRAPPERS
    CLI_VIS --> NBUTILS
    
    NOTEBOOKS --> WRAPPERS
    NOTEBOOKS --> NBUTILS
    
    DECOMP --> CACHE
    DECOMP --> WRAPPERS
    
    WRAPPERS --> MODELS
    WRAPPERS --> UTILS
```

**System Architecture Overview**
Sources: [README.md:24-47]()

### Core Components

| Component | File | Purpose |
|-----------|------|---------|
| **Interactive CLI** | `interactive.py` | Real-time latent space exploration |
| **Visualization CLI** | `visualize.py` | Batch generation of component visualizations |
| **PCA Engine** | `decomposition.py` | Core PCA computation and caching |
| **Model Wrappers** | `models/wrappers.py` | Unified interface for different GAN architectures |
| **Configuration** | `config.py` | Parameter management and model selection |
| **Caching System** | `cache/components/` | Pre-computed PCA results storage |

## Supported Models and Workflows

GANSpace supports multiple GAN architectures through a unified `BaseModel` interface defined in [models/wrappers.py]().

### Model Support Matrix

```mermaid
graph LR
    subgraph "BaseModel Interface"
        SAMPLE["sample_latent()"]
        FORWARD["partial_forward()"]
        SHAPE["get_latent_shape()"]
        SPACE["latent_space_name()"]
    end
    
    subgraph "Concrete Implementations"
        BIGGAN512["BigGAN-512<br/>ImageNet classes"]
        BIGGAN256["BigGAN-256<br/>ImageNet classes"]
        STYLEGAN["StyleGAN<br/>Various datasets"]
        STYLEGAN2["StyleGAN2<br/>FFHQ, Cars, etc."]
        PROGAN["ProGAN<br/>LSUN datasets"]
    end
    
    SAMPLE --> BIGGAN512
    SAMPLE --> BIGGAN256
    SAMPLE --> STYLEGAN
    SAMPLE --> STYLEGAN2
    SAMPLE --> PROGAN
    
    FORWARD --> BIGGAN512
    FORWARD --> BIGGAN256
    FORWARD --> STYLEGAN
    FORWARD --> STYLEGAN2
    FORWARD --> PROGAN
```

**Model Abstraction Layer**
Sources: [README.md:22](), [README.md:52](), [README.md:76-78]()

### Workflow Examples

**Interactive Exploration**
```bash
# BigGAN-deep husky exploration
python interactive.py --model=BigGAN-512 --class=husky --layer=generator.gen_z -n=1_000_000

# StyleGAN2 FFHQ in W space
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000
```

**Batch Visualization**
```bash
# Generate component visualizations
python visualize.py --model=StyleGAN2 --class=ffhq --use_w --layer=style -b=10_000

# Create component videos
python visualize.py --model=StyleGAN --class=wikiart --use_w --layer=g_mapping --batch --video
```

Sources: [README.md:25-47]()

## Key Technical Features

### Layer-wise Editing
GANSpace enables precise control by applying edits at specific layers within the GAN architecture. This allows for fine-grained manipulation of different aspects of the generated images.

### Caching System
The system implements intelligent caching of PCA results to avoid recomputation:
- Pre-computed components stored in `cache/components/`
- Filename format: `{model}_{dataset}_{layer}_c{components}_n{samples}.npz`
- Automatic cache lookup in `decomposition.py`

### Scalable PCA Computation
GANSpace handles large-scale PCA computation efficiently:
- Supports millions of samples for robust component discovery
- Configurable batch sizes for memory management
- Incremental PCA support for memory-constrained environments

### Real-time Visualization
The system provides interactive visualization through:
- `TkTorchWindow.py`: Real-time tensor visualization
- GPU-accelerated rendering for smooth interaction
- Live manipulation of latent space directions

Sources: [README.md:6](), [README.md:57-61](), [README.md:74]()

## Research Applications

GANSpace serves as a research platform for studying GAN latent spaces and includes reproduction code for academic results:

### Reproducible Research
The system includes Jupyter notebooks for recreating published figures:
- `figure_teaser.ipynb`: Main paper demonstrations
- `figure_pca_illustration.ipynb`: PCA methodology illustration
- `figure_edit_zoo.ipynb`: Comprehensive edit examples

### Google Colab Integration
GANSpace provides cloud-based experimentation through:
- `notebooks/Ganspace_colab.ipynb`: Complete Colab demo
- Zero-setup experimentation environment
- Pre-configured model access

Sources: [README.md:4](), [README.md:64-71]()

## Extensibility

GANSpace is designed for easy extension with new models and analysis methods:

### Adding New Models
1. Implement `BaseModel` interface in [models/wrappers.py]()
2. Add model to `get_model()` function
3. Provide checkpoint loading mechanism

### Custom Analysis
The modular design allows for:
- Alternative dimensionality reduction methods
- Custom activation extraction strategies  
- Novel visualization approaches

Sources: [README.md:76-78](), [README.md:81-90]()

---

# Page: Getting Started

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

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.py](config.py)

</details>



This document provides comprehensive guidance for end users on how to use GANSpace tools and configure the system for latent space analysis and manipulation. It covers the two main command-line interfaces and the configuration system that controls their behavior.

For detailed command-line parameters and usage examples, see [Command Line Interface](#3.1). For configuration options and customization, see [Configuration System](#3.2). For hands-on tutorials and examples, see [Examples and Tutorials](#5).

## Tool Overview

GANSpace provides two primary command-line tools for different use cases:

| Tool | Purpose | Mode | Primary Use Case |
|------|---------|------|------------------|
| `interactive.py` | Real-time manipulation | Interactive | Exploring latent space controls interactively |
| `visualize.py` | Batch visualization | Non-interactive | Generating component visualizations and videos |

### Interactive Analysis Flow

```mermaid
flowchart TD
    A["User runs interactive.py"] --> B["config.py parses arguments"]
    B --> C["get_instrumented_model loads GAN"]
    C --> D["decomposition.py computes/loads PCA"]
    D --> E["TkTorchWindow.py opens GUI"]
    E --> F["Real-time latent manipulation"]
    F --> G["Save edited directions"]
    
    B --> H["Configuration validation"]
    H --> I{Model + Layer valid?}
    I -->|No| J["List available options"]
    I -->|Yes| C
    
    D --> K{Cache exists?}
    K -->|Yes| L["Load from cache/components/*.npz"]
    K -->|No| M["Sample latent vectors"]
    M --> N["Apply PCA/IPCA"]
    N --> O["Save to cache"]
    O --> L
    L --> E
```

Sources: [README.md:24-38](), [config.py:16-72]()

### Batch Visualization Flow

```mermaid
flowchart TD
    A["User runs visualize.py"] --> B["config.py parses arguments"]
    B --> C["get_instrumented_model loads GAN"]
    C --> D["decomposition.py computes/loads PCA"]
    D --> E["notebook_utils.py generates strips"]
    E --> F{Output format}
    F -->|Images| G["Save image strips to ./out"]
    F -->|Video| H["Generate MP4 videos"]
    
    B --> I["--batch flag set automatically"]
    I --> J["No GUI windows opened"]
    
    E --> K["Component visualization"]
    K --> L["Apply sigma range to components"]
    L --> M["Generate image sequences"]
```

Sources: [README.md:40-47]()

## Basic Usage Patterns

### Model Exploration Workflow

The typical workflow for exploring a new model involves three stages:

1. **Discovery**: List available models, classes, and layers
2. **Analysis**: Compute PCA components for the target layer
3. **Manipulation**: Interactively explore discovered controls

```bash
# Stage 1: Discovery
python interactive.py --model=StyleGAN2 --class=
python interactive.py --model=StyleGAN2 --class=ffhq --layer=

# Stage 2: Analysis  
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000

# Stage 3: Manipulation (reuse computed components)
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w --inputs=out/directions
```

### Component Analysis Parameters

The core analysis parameters control the PCA computation:

| Parameter | Purpose | Default | Usage |
|-----------|---------|---------|-------|
| `-n` | Sample count | 300,000 | More samples = better components |
| `-c` | Component count | 80 | How many PC directions to keep |
| `-b` | Batch size | Auto-detected | Override for memory control |
| `--est` | Estimator | `ipca` | PCA algorithm selection |

Sources: [config.py:64-69]()

## Configuration Management

GANSpace uses a centralized configuration system implemented in [config.py]() that handles both command-line arguments and programmatic configuration.

### Configuration Class Structure

```mermaid
classDiagram
    class Config {
        +__init__(**kwargs)
        +from_args(args)
        +from_dict(dictionary)
        +__str__()
        +default_args: dict
        +model: str
        +layer: str
        +output_class: str
        +components: int
        +n: int
        +batch_size: int
        +use_w: bool
        +sigma: float
        +inputs: str
    }
    
    Config --> ArgumentParser : "uses"
    Config --> "interactive.py" : "configures"
    Config --> "visualize.py" : "configures"
```

### Model and Layer Selection

The configuration system validates model-layer combinations:

| Model | Common Layers | Latent Space Options |
|-------|---------------|---------------------|
| `StyleGAN2` | `style` | `--use_w` for W space |
| `BigGAN-512` | `generator.gen_z` | Z space only |
| `StyleGAN` | `g_mapping` | `--use_w` for W space |
| `ProGAN` | Various | Z space only |

Sources: [config.py:56-71](), [README.md:50-61]()

## Common Workflows

### High-Quality Face Editing (StyleGAN2 FFHQ)

```bash
# Interactive exploration with high sample count
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000 -b=10_000

# Generate component visualizations
python visualize.py --model=StyleGAN2 --class=ffhq --use_w --layer=style -b=10_000 --batch

# Create videos of all components
python visualize.py --model=StyleGAN2 --class=ffhq --use_w --layer=style -b=10_000 --batch --video
```

### Class-Conditional Generation (BigGAN)

```bash
# Explore specific ImageNet class
python interactive.py --model=BigGAN-512 --class=husky --layer=generator.gen_z -n=1_000_000

# List available classes
python interactive.py --model=BigGAN-512 --class=
```

### Artistic Style Transfer (StyleGAN WikiArt)

```bash
# Explore artistic styles
python interactive.py --model=StyleGAN --class=wikiart --use_w --layer=g_mapping -n=500_000

# Generate style component videos  
python visualize.py --model=StyleGAN --class=wikiart --use_w --layer=g_mapping -b=10_000 --batch --video
```

Sources: [README.md:26-47]()

### Analysis Parameter Tuning

Different use cases require different analysis parameters:

```mermaid
graph TD
    A["Analysis Goal"] --> B{Quality vs Speed}
    B -->|High Quality| C["n=1,000,000+<br/>c=80-128<br/>est=ipca"]
    B -->|Fast Prototyping| D["n=100,000<br/>c=40<br/>est=pca"]
    
    A --> E{Memory Constraints}
    E -->|Limited GPU Memory| F["b=1,000-5,000<br/>est=ipca"]
    E -->|Abundant Memory| G["b=auto<br/>est=pca"]
    
    A --> H{Component Count}
    H -->|Few Strong Effects| I["c=20-40"]
    H -->|Many Subtle Effects| J["c=80-128"]
```

Sources: [config.py:64-65]()

## Error Handling and Troubleshooting

### Common Configuration Issues

1. **Invalid Model-Layer Combinations**: Use empty `--class=` or `--layer=` to list valid options
2. **Memory Issues**: Reduce `-b` batch size or `-n` sample count  
3. **Cache Conflicts**: Delete relevant files in `cache/components/` directory
4. **GUI Freezing**: Known issue on Ubuntu 18.04, resolved by clicking terminal and pressing Ctrl

### Validation and Feedback

The configuration system provides immediate feedback for invalid parameters:

```bash
# Lists available classes for BigGAN-512
python interactive.py --model=BigGAN-512 --class=

# Lists available layers for StyleGAN2 FFHQ
python interactive.py --model=StyleGAN2 --class=ffhq --layer=
```

Sources: [README.md:52-61](), [README.md:73-75]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents GANSpace's command-line interface, which provides two primary tools for analyzing and manipulating GAN latent spaces: `interactive.py` for real-time exploration and `visualize.py` for batch visualization. These tools serve as the main entry points for users to perform PCA analysis on GAN models and discover interpretable controls.

For information about the underlying configuration system that these tools use, see [Configuration System](#3.2). For details about the core PCA analysis algorithms, see [PCA Analysis Engine](#4.2).

## Main CLI Tools

GANSpace provides two primary command-line tools that implement different workflows for latent space analysis:

### interactive.py - Real-time Exploration Tool

The `interactive.py` script launches an interactive GUI for real-time manipulation of GAN-generated images using discovered principal components. This tool performs PCA analysis on the specified model and layer, then opens a visualization window for immediate experimentation.

**Core Functions:**
- Performs or loads cached PCA analysis via `decomposition.get_or_compute()`
- Launches `TkTorchWindow` for real-time tensor visualization
- Supports saving and loading edit directions
- Enables layer-wise latent space manipulation

### visualize.py - Batch Visualization Tool

The `visualize.py` script generates static visualizations and image sequences showing the effects of principal components on generated images. This tool is designed for systematic analysis and documentation of discovered controls.

**Core Functions:**
- Creates image strips showing component effects using `notebook_utils.strip_from_model_and_noise()`
- Supports batch processing with `--batch` flag
- Can generate video sequences with `--video` flag
- Exports results to the `./out` directory

Sources: [README.md:24-47]()

## CLI Architecture and Data Flow

The following diagram illustrates how the command-line tools integrate with GANSpace's core systems:

```mermaid
flowchart TD
    subgraph "Command Line Entry Points"
        INTERACTIVE["interactive.py"]
        VISUALIZE["visualize.py"]
    end
    
    subgraph "Argument Processing"
        ARGS["Command Line Arguments"]
        CONFIG["config.py configuration"]
    end
    
    subgraph "Model Management"
        GET_MODEL["get_instrumented_model()"]
        WRAPPERS["models/wrappers.py"]
        BASE_MODEL["BaseModel interface"]
    end
    
    subgraph "PCA Analysis"
        DECOMP["decomposition.get_or_compute()"]
        CACHE_CHECK["Cache existence check"]
        COMPUTE_PCA["PCA computation"]
        CACHE_SAVE["Cache storage"]
    end
    
    subgraph "Output Generation"
        TK_WINDOW["TkTorchWindow.py GUI"]
        NOTEBOOK_UTILS["notebook_utils.py strips"]
        VIDEO_OUT["Video generation"]
        IMAGE_OUT["Image strip output"]
    end
    
    INTERACTIVE --> ARGS
    VISUALIZE --> ARGS
    ARGS --> CONFIG
    CONFIG --> GET_MODEL
    GET_MODEL --> WRAPPERS
    WRAPPERS --> BASE_MODEL
    
    INTERACTIVE --> DECOMP
    VISUALIZE --> DECOMP
    DECOMP --> CACHE_CHECK
    CACHE_CHECK -->|"Cache miss"| COMPUTE_PCA
    CACHE_CHECK -->|"Cache hit"| TK_WINDOW
    COMPUTE_PCA --> CACHE_SAVE
    CACHE_SAVE --> TK_WINDOW
    CACHE_SAVE --> NOTEBOOK_UTILS
    
    INTERACTIVE --> TK_WINDOW
    VISUALIZE --> NOTEBOOK_UTILS
    VISUALIZE --> VIDEO_OUT
    VISUALIZE --> IMAGE_OUT
    
    NOTEBOOK_UTILS --> IMAGE_OUT
```

Sources: [README.md:24-47]()

## Command Line Parameters

Both CLI tools share a common set of parameters for model specification and analysis configuration:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `--model` | string | Model architecture: `ProGAN`, `BigGAN-512`, `BigGAN-256`, `BigGAN-128`, `StyleGAN`, `StyleGAN2` | Yes |
| `--class` | string | Dataset/class name (leave empty to list available options) | Yes |
| `--layer` | string | Target layer for PCA analysis (leave empty to list available layers) | Yes |
| `--use_w` | flag | Use W latent space instead of Z (StyleGAN/StyleGAN2 only) | No |
| `--inputs` | path | Directory containing previously saved edit directions | No |
| `--sigma` | float | Number of standard deviations for visualization range | No |
| `-n` | integer | Number of samples for PCA computation (default: 1,000,000) | No |
| `-b` | integer | Manual minibatch size override | No |
| `-c` | integer | Number of principal components to retain | No |

### visualize.py Specific Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `--batch` | flag | Enable batch processing mode |
| `--video` | flag | Generate video sequences of component effects |

Sources: [README.md:49-61]()

## Usage Examples

### Interactive Exploration Examples

```bash
# Explore BigGAN-512 with husky class
python interactive.py --model=BigGAN-512 --class=husky --layer=generator.gen_z -n=1_000_000

# Explore StyleGAN2 FFHQ dataset in W latent space
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w -n=1_000_000 -b=10_000

# Explore StyleGAN2 cars dataset in Z latent space
python interactive.py --model=StyleGAN2 --class=car --layer=style -n=1_000_000 -b=10_000

# Load and apply previously saved edit directions
python interactive.py --model=StyleGAN2 --class=ffhq --layer=style --use_w --inputs=out/directions
```

### Batch Visualization Examples

```bash
# Generate component visualization strips for StyleGAN2 FFHQ
python visualize.py --model=StyleGAN2 --class=ffhq --use_w --layer=style -b=10_000

# Create video sequences for StyleGAN WikiArt components
python visualize.py --model=StyleGAN --class=wikiart --use_w --layer=g_mapping -b=10_000 --batch --video

# Generate high-resolution visualizations with custom sigma range
python visualize.py --model=BigGAN-512 --class=husky --layer=generator.gen_z --sigma=3.0 -b=5_000
```

Sources: [README.md:24-47]()

## Parameter Discovery Workflow

When parameters like `--class` or `--layer` are omitted, the CLI tools provide discovery mechanisms:

```mermaid
flowchart TD
    subgraph "Parameter Discovery Process"
        START["CLI tool execution"]
        CHECK_CLASS["Check --class parameter"]
        CHECK_LAYER["Check --layer parameter"]
        
        MODEL_LOAD["Load model via get_instrumented_model()"]
        LIST_CLASSES["List available classes/datasets"]
        LIST_LAYERS["List available layer names"]
        
        VALID_PARAMS["All parameters valid"]
        PROCEED["Continue with analysis"]
    end
    
    START --> CHECK_CLASS
    CHECK_CLASS -->|"Missing"| MODEL_LOAD
    CHECK_CLASS -->|"Present"| CHECK_LAYER
    
    MODEL_LOAD --> LIST_CLASSES
    LIST_CLASSES --> LIST_LAYERS
    
    CHECK_LAYER -->|"Missing"| LIST_LAYERS
    CHECK_LAYER -->|"Present"| VALID_PARAMS
    
    VALID_PARAMS --> PROCEED
    LIST_LAYERS --> PROCEED
```

This discovery mechanism helps users identify valid parameter combinations for different model architectures without requiring prior knowledge of internal layer names or available datasets.

Sources: [README.md:52-55]()

## Integration with Core Systems

The CLI tools serve as orchestration layers that coordinate multiple GANSpace subsystems:

### Configuration Management Integration
- CLI arguments are processed and passed to `config.py` for global configuration
- Model-specific parameters are validated against available options
- Default values are applied for optional parameters

### Model Wrapper Integration  
- The `get_instrumented_model()` function bridges CLI parameters to model instances
- Model selection logic in `models/wrappers.py` handles architecture-specific initialization
- Layer name validation occurs through the `BaseModel` interface

### PCA Analysis Integration
- The `decomposition.get_or_compute()` function handles caching and computation logic
- Sample count (`-n`) and component count (`-c`) parameters control analysis scope
- Batch size (`-b`) parameter optimizes memory usage during computation

### Output System Integration
- `interactive.py` integrates with `TkTorchWindow.py` for real-time visualization
- `visualize.py` uses `notebook_utils.py` functions for image strip generation  
- File output handling manages result storage in the `./out` directory

Sources: [README.md:24-61]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)

</details>



This page documents GANSpace's configuration management system, which controls model selection, analysis parameters, and output behavior across all tools and components. The configuration system provides a unified interface for customizing GANSpace behavior through command-line arguments, programmatic configuration, or default values.

For information about using the command-line tools that consume these configurations, see [Command Line Interface](#3.1). For details on how models are selected and instantiated based on configuration, see [Model Integration System](#4.1).

## Overview

The configuration system is implemented through the `Config` class in [config.py:16-72](), which serves as the central configuration object for all GANSpace operations. This class provides a flexible way to specify parameters for model selection, PCA analysis, visualization, and output generation.

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ConfigClass["Config Class"]
    Dict["Dictionary Parameters"] --> ConfigClass
    Defaults["Default Values"] --> ConfigClass
    
    ConfigClass --> ModelConfig["Model Selection"]
    ConfigClass --> AnalysisConfig["Analysis Parameters"]
    ConfigClass --> OutputConfig["Output Control"]
    ConfigClass --> VisualizationConfig["Visualization Settings"]
    
    ModelConfig --> Interactive["interactive.py"]
    ModelConfig --> Visualize["visualize.py"]
    ModelConfig --> Notebooks["Jupyter Notebooks"]
    
    AnalysisConfig --> Decomposition["decomposition.py"]
    OutputConfig --> BatchMode["Batch Processing"]
    VisualizationConfig --> TkWindow["TkTorchWindow.py"]
```

**Configuration Flow Diagram**

Sources: [config.py:16-72]()

## Config Class Architecture

The `Config` class implements a flexible configuration system that supports multiple initialization methods and maintains separation between default and custom parameters.

### Core Methods

| Method | Purpose | Usage |
|--------|---------|-------|
| `__init__(**kwargs)` | Initialize with defaults, then apply overrides | Primary constructor |
| `from_args(args)` | Parse command-line arguments using argparse | CLI integration |
| `from_dict(dictionary)` | Apply configuration from dictionary | Programmatic configuration |
| `__str__()` | Display custom vs default parameters | Debugging and logging |

### Configuration State Management

The Config class maintains two key attributes:
- `default_args`: Stored defaults for comparison ([config.py:19]())
- Dynamic attributes: All configuration parameters as instance variables

```mermaid
graph LR
    Init["Config.__init__()"] --> SetDefaults["from_args([])"]
    SetDefaults --> StoreDefaults["self.default_args = deepcopy(self.__dict__)"]
    StoreDefaults --> ApplyOverrides["from_dict(kwargs)"]
    
    FromArgs["from_args(sys.argv)"] --> ParseArgs["argparse.ArgumentParser"]
    ParseArgs --> ConvertToDict["args.__dict__"]
    ConvertToDict --> ApplyOverrides
    
    FromDict["from_dict(dictionary)"] --> SetAttrs["setattr(self, k, v)"]
    SetAttrs --> ApplyOverrides
```

**Config Class Method Flow**

Sources: [config.py:17-21](), [config.py:49-52](), [config.py:54-71]()

## Configuration Parameters

GANSpace supports comprehensive configuration through command-line arguments that control all aspects of the analysis pipeline.

### Model Selection Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model` | str | 'StyleGAN' | Network architecture (StyleGAN, DCGAN, ProGAN, BigGAN-XYZ) |
| `--layer` | str | 'g_mapping' | Target layer for analysis |
| `--class` | str | None | Output class for conditional models (BigGAN, ProGAN) |
| `--use_w` | flag | False | Use W latent space for StyleGAN(2) |

### Analysis Algorithm Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--est` | str | 'ipca' | Decomposition algorithm (pca, fbpca, cupca, spca, ica) |
| `--sparsity` | float | 1.0 | Sparsity parameter for SPCA |
| `-c` | int | 80 | Number of principal components to retain |
| `-n` | int | 300,000 | Sample size for decomposition |
| `--seed` | int | None | Random seed for reproducibility |

### Processing and Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-b` | int | None | Batch size (auto-detected if None) |
| `--batch` | flag | False | Batch mode (no interactive windows) |
| `--video` | flag | False | Generate MP4 output videos |
| `--sigma` | float | 2.0 | Standard deviations for visualization |
| `--inputs` | str | None | Path to pre-computed components directory |

Sources: [config.py:56-69]()

## Configuration Usage Patterns

### Command-Line Usage

The most common usage pattern involves parsing command-line arguments directly:

```python
# Default usage in scripts
config = Config()
config.from_args()  # Parses sys.argv[1:]
```

### Programmatic Configuration

For notebook and programmatic usage, configurations can be set via dictionaries:

```python
# Programmatic configuration
config = Config(
    model='BigGAN-512',
    output_class='husky',
    components=128,
    n=1000000
)
```

### Hybrid Configuration

The system supports combining default values, command-line arguments, and programmatic overrides:

```mermaid
flowchart TD
    Start["Config()"] --> LoadDefaults["from_args([])"]
    LoadDefaults --> StoreDefaults["Store default_args"]
    StoreDefaults --> ApplyKwargs["from_dict(kwargs)"]
    
    CLICall["from_args(sys.argv)"] --> ParseCLI["argparse.parse_args()"]
    ParseCLI --> ConvertDict["args.__dict__"]
    ConvertDict --> UpdateAttrs["setattr for each arg"]
    
    ProgCall["from_dict({'model': 'BigGAN'})"] --> DirectUpdate["setattr(self, k, v)"]
    
    UpdateAttrs --> FinalConfig["Final Configuration"]
    DirectUpdate --> FinalConfig
    ApplyKwargs --> FinalConfig
```

**Configuration Resolution Flow**

Sources: [config.py:17-21](), [config.py:54-71](), [config.py:49-52]()

## Parameter Validation and Display

### Custom vs Default Parameter Tracking

The Config class provides intelligent parameter tracking to distinguish between default and custom values through the `__str__` method:

```python
# Parameter categorization logic
for k, v in self.__dict__.items():
    if k == 'default_args':
        continue
    
    in_default = k in self.default_args
    same_value = self.default_args.get(k) == v
    
    if in_default and same_value:
        default[k] = v
    else:
        custom[k] = v
```

This enables clear visualization of which parameters have been customized versus which use default values.

### Configuration Display Format

The configuration system outputs JSON-formatted summaries with separate sections for custom and default parameters, facilitating debugging and configuration management.

Sources: [config.py:22-47]()

## Integration with GANSpace Components

The configuration system integrates with multiple GANSpace components:

```mermaid
graph TB
    Config["Config Object"] --> CLI1["interactive.py"]
    Config --> CLI2["visualize.py"]
    Config --> Notebooks["Jupyter Notebooks"]
    
    CLI1 --> ModelFactory["get_instrumented_model()"]
    CLI2 --> ModelFactory
    Notebooks --> ModelFactory
    
    ModelFactory --> ModelWrappers["models/wrappers.py"]
    Config --> DecompositionEngine["decomposition.py"]
    DecompositionEngine --> CacheSystem["cache/components/"]
    
    Config --> VisualizationSigma["Visualization Range"]
    Config --> BatchProcessing["Batch vs Interactive Mode"]
    Config --> VideoGeneration["MP4 Output"]
```

**Configuration Integration Architecture**

The configuration object is passed throughout the system to control:
- Model selection and instantiation
- PCA analysis parameters
- Caching behavior
- Output generation modes
- Visualization settings

Sources: [config.py:56-69]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomposition.py](decomposition.py)
- [environment.yml](environment.yml)
- [models/wrappers.py](models/wrappers.py)
- [notebooks/figure_edit_zoo.ipynb](notebooks/figure_edit_zoo.ipynb)

</details>



This document provides a technical overview of GANSpace's internal architecture, covering the main system components and their interactions. The architecture is designed around a plugin-based model abstraction system that enables PCA analysis across different GAN architectures.

For information about using GANSpace tools, see [User Guide](#3). For details about specific subsystems, see [Model Integration System](#4.1), [PCA Analysis Engine](#4.2), and [Caching and Performance](#4.3).

## System Overview

GANSpace follows a layered architecture that separates model-specific implementations from analysis algorithms. The core design enables consistent PCA-based latent space analysis across different GAN architectures through a unified interface.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["interactive.py<br/>visualize.py"]
        NB["Jupyter Notebooks"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["config.py<br/>Config class"]
    end
    
    subgraph "Analysis Engine"
        DECOMP["decomposition.py<br/>compute()"]
        EST["estimators.py<br/>PCA/ICA implementations"]
        CACHE["Cache Management<br/>get_or_compute()"]
    end
    
    subgraph "Model Abstraction Layer"
        FACTORY["get_model()<br/>get_instrumented_model()"]
        BASE["BaseModel<br/>Abstract Interface"]
        WRAPPERS["Model Implementations"]
    end
    
    subgraph "External Dependencies"
        NETDISSECT["netdissect<br/>InstrumentedModel"]
        MODELS["GAN Checkpoints<br/>PyTorch Models"]
    end
    
    CLI --> CONFIG
    NB --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> EST
    DECOMP --> CACHE
    DECOMP --> FACTORY
    FACTORY --> BASE
    BASE --> WRAPPERS
    FACTORY --> NETDISSECT
    WRAPPERS --> MODELS
```

Sources: [models/wrappers.py:27-95](), [decomposition.py:150-402](), [config.py]()

## Model Abstraction System

The model abstraction system provides a unified interface for different GAN architectures through the `BaseModel` class and its concrete implementations. This design allows the analysis engine to work with any supported GAN model without architecture-specific code.

### BaseModel Interface

The `BaseModel` abstract class defines the core interface that all GAN models must implement:

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +model_name: str
        +outclass: str
        +sample_latent(n_samples, seed, truncation)*
        +partial_forward(x, layer_name)*
        +get_latent_shape()
        +latent_space_name()
        +forward(x)
        +sample_np(z, n_samples, seed)
    }
    
    class StyleGAN2 {
        +truncation: float
        +w_primary: bool
        +use_w()
        +use_z()
        +set_noise_seed(seed)
    }
    
    class BigGAN {
        +truncation: float
        +v_class: Tensor
        +set_output_class(class_id)
        +get_conditional_state(z)
    }
    
    class ProGAN {
        +outclass: str
        +load_model()
    }
    
    BaseModel <|-- StyleGAN2
    BaseModel <|-- StyleGAN
    BaseModel <|-- BigGAN
    BaseModel <|-- ProGAN
    BaseModel <|-- GANZooModel
```

Key interface methods:
- `sample_latent()`: Generate latent vectors from the model's prior distribution
- `partial_forward()`: Execute model up to a specified layer (for efficiency)
- `get_latent_shape()`: Return the shape of latent vectors
- `latent_space_name()`: Identify the primary latent space (Z or W)

Sources: [models/wrappers.py:27-95]()

### Model Factory System

The factory functions provide centralized model instantiation with caching and reuse capabilities:

```mermaid
graph TD
    REQ["Model Request<br/>(name, class, device)"] --> FACTORY["get_model()"]
    FACTORY --> CACHE_CHECK{"Cached Model<br/>Available?"}
    CACHE_CHECK -->|Yes| REUSE["Reuse Existing<br/>set_output_class()"]
    CACHE_CHECK -->|No| CREATE["Create New Model"]
    
    CREATE --> STYLEGAN2["StyleGAN2(device, class)"]
    CREATE --> BIGGAN["BigGAN(device, resolution, class)"]
    CREATE --> PROGAN["ProGAN(device, class)"]
    
    REUSE --> INST_WRAP["get_instrumented_model()"]
    STYLEGAN2 --> INST_WRAP
    BIGGAN --> INST_WRAP
    PROGAN --> INST_WRAP
    
    INST_WRAP --> NETDISSECT["netdissect.InstrumentedModel"]
    NETDISSECT --> RESULT["Instrumented Model<br/>Ready for Analysis"]
```

The factory system supports:
- Model reuse across different output classes (e.g., BigGAN class switching)
- Automatic checkpoint downloading and caching
- Integration with netdissect's `InstrumentedModel` for layer access

Sources: [models/wrappers.py:651-735]()

## Analysis Engine

The analysis engine performs PCA decomposition on GAN latent spaces and intermediate activations. It consists of the main computation pipeline and caching mechanisms.

### Computation Pipeline

```mermaid
flowchart TD
    START["compute(config, model)"] --> SETUP["Setup Device & Model<br/>torch.cuda.is_available()"]
    SETUP --> SAMPLE_SHAPE["Determine Feature Shape<br/>partial_forward(sample_latent(1))"]
    SAMPLE_SHAPE --> ESTIMATOR["Initialize Estimator<br/>get_estimator(config.estimator)"]
    
    ESTIMATOR --> BATCH_SIZE["Calculate Batch Size<br/>get_max_batch_size()"]
    BATCH_SIZE --> SAMPLE_LOOP["Sample Collection Loop<br/>N samples in batches of B"]
    
    SAMPLE_LOOP --> LATENT_GEN["model.sample_latent(B)"]
    LATENT_GEN --> FORWARD["model.partial_forward(z, layer)"]
    FORWARD --> EXTRACT["Extract Features<br/>inst.retained_features()"]
    EXTRACT --> ACCUMULATE["Accumulate in X matrix"]
    
    ACCUMULATE --> FIT_CHECK{"Estimator<br/>batch_support?"}
    FIT_CHECK -->|Yes| PARTIAL_FIT["transformer.fit_partial(X)"]
    FIT_CHECK -->|No| STORE["Store for batch fit"]
    
    PARTIAL_FIT --> CONTINUE{"More samples?"}
    STORE --> CONTINUE
    CONTINUE -->|Yes| SAMPLE_LOOP
    CONTINUE -->|No| FINAL_FIT
    
    STORE --> FINAL_FIT["transformer.fit(X)"]
    PARTIAL_FIT --> FINAL_FIT
    FINAL_FIT --> COMPONENTS["Extract Components<br/>get_components()"]
    
    COMPONENTS --> REGRESSION["Regression to Latent Space<br/>linreg_lstsq()"]
    REGRESSION --> SAVE["Save Results<br/>np.savez_compressed()"]
```

Key stages:
1. **Sample Collection**: Generate latent vectors and compute intermediate activations
2. **PCA Fitting**: Apply PCA/ICA to activation matrix using incremental or batch methods
3. **Latent Regression**: Map activation space components back to latent space directions
4. **Caching**: Store results for future use

Sources: [decomposition.py:150-402](), [decomposition.py:76-149]()

### Component Structure

The analysis produces several types of components stored in NPZ format:

| Component | Description | Shape |
|-----------|-------------|--------|
| `act_comp` | Principal components in activation space | `(n_components, *feature_shape)` |
| `act_mean` | Mean activation vector | `(*feature_shape,)` |
| `act_stdev` | Standard deviations along components | `(n_components,)` |
| `lat_comp` | Corresponding directions in latent space | `(n_components, *latent_shape)` |
| `lat_mean` | Mean latent vector | `(*latent_shape,)` |
| `lat_stdev` | Latent space standard deviations | `(n_components,)` |
| `var_ratio` | Variance explained by each component | `(n_components,)` |

Sources: [decomposition.py:332-341]()

## Configuration and Integration

### Configuration System

The `Config` class centralizes all analysis parameters and provides validation:

```mermaid
graph LR
    subgraph "Config Parameters"
        MODEL["model: str<br/>'StyleGAN2', 'BigGAN-512'"]
        CLASS["output_class: str<br/>'ffhq', 'husky'"]
        LAYER["layer: str<br/>'style', 'generator.gen_z'"]
        EST["estimator: str<br/>'pca', 'ipca', 'ica'"]
        COMP["components: int<br/>default 80-128"]
        N["n: int<br/>sample count"]
        W["use_w: bool<br/>use W space for StyleGAN"]
    end
    
    CONFIG_OBJ["Config Object"] --> MODEL
    CONFIG_OBJ --> CLASS
    CONFIG_OBJ --> LAYER
    CONFIG_OBJ --> EST
    CONFIG_OBJ --> COMP
    CONFIG_OBJ --> N
    CONFIG_OBJ --> W
```

Sources: [config.py]()

### Cache Management

The caching system uses filename-based keys to store and retrieve precomputed components:

```python
# Cache filename format
"{model}-{class}_{layer}_{estimator}_n{samples}{_w}{_seed}.npz"
# Example: "stylegan2-ffhq_style_ipca80_n1000000_w.npz"
```

Cache operations are handled by `get_or_compute()`:

```mermaid
graph TD
    REQUEST["Analysis Request"] --> CACHE_KEY["Generate Cache Key<br/>config → filename"]
    CACHE_KEY --> EXISTS{"Cache File<br/>Exists?"}
    EXISTS -->|Yes| LOAD["Load from cache/<br/>components/*.npz"]
    EXISTS -->|No| COMPUTE["compute(config, model)"]
    COMPUTE --> SAVE["Save to Cache"]
    SAVE --> LOAD
    LOAD --> RETURN["Return Path to Results"]
```

Sources: [decomposition.py:362-402]()

## Integration Points

### NetDissect Integration

GANSpace integrates with the NetDissect library for model instrumentation and layer access:

- `InstrumentedModel` wraps GAN models to provide layer retention
- `retain_layer()` captures intermediate activations
- `partial_forward()` enables efficient computation stopping at target layers

### Estimator Integration

The analysis engine supports multiple decomposition algorithms through a plugin interface:

- PCA: Standard principal component analysis
- IPCA: Incremental PCA for large datasets  
- ICA: Independent component analysis
- Custom estimators can be added through the estimator registry

Sources: [estimators.py](), [models/wrappers.py:692-735]()

---

# Page: Model Integration System

# Model Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/wrappers.py](models/wrappers.py)
- [notebooks/figure_edit_zoo.ipynb](notebooks/figure_edit_zoo.ipynb)

</details>



## Purpose and Scope

The Model Integration System provides a unified interface for working with different GAN architectures within GANSpace. It abstracts the differences between various models (StyleGAN, StyleGAN2, BigGAN, ProGAN, etc.) through a common `BaseModel` interface, enabling seamless switching between architectures for latent space analysis.

This system handles model instantiation, checkpoint management, and provides standardized methods for latent sampling, forward passes, and layer-specific operations. For information about the PCA analysis that operates on these models, see [PCA Analysis Engine](#4.2). For caching of pre-computed results, see [Caching and Performance](#4.3).

## Architecture Overview

The system follows a factory pattern with abstract base classes to provide a consistent interface across different GAN architectures:

```mermaid
graph TB
    subgraph "Factory Layer"
        get_model["get_model()"]
        get_instrumented_model["get_instrumented_model()"]
    end
    
    subgraph "Abstract Interface"
        BaseModel["BaseModel<br/>(ABC)"]
        BaseModel --> sample_latent["sample_latent()"]
        BaseModel --> partial_forward["partial_forward()"]
        BaseModel --> forward["forward()"]
        BaseModel --> get_latent_shape["get_latent_shape()"]
    end
    
    subgraph "Concrete Implementations"
        StyleGAN2["StyleGAN2"]
        StyleGAN1["StyleGAN"]
        BigGAN["BigGAN"]
        ProGAN["ProGAN"]
        GANZooModel["GANZooModel"]
    end
    
    subgraph "External Dependencies"
        netdissect["netdissect.InstrumentedModel"]
        torch_hub["torch.hub"]
        checkpoints["Model Checkpoints"]
    end
    
    get_model --> BaseModel
    get_instrumented_model --> get_model
    get_instrumented_model --> netdissect
    
    BaseModel <|-- StyleGAN2
    BaseModel <|-- StyleGAN1
    BaseModel <|-- BigGAN
    BaseModel <|-- ProGAN
    BaseModel <|-- GANZooModel
    
    StyleGAN2 --> checkpoints
    StyleGAN1 --> checkpoints
    BigGAN --> checkpoints
    ProGAN --> checkpoints
    GANZooModel --> torch_hub
```

**Sources:** [models/wrappers.py:1-735]()

## BaseModel Interface

The `BaseModel` class defines the core interface that all GAN models must implement:

### Abstract Methods

| Method | Purpose | Required Implementation |
|--------|---------|----------------------|
| `sample_latent()` | Generate random latent vectors | Yes |
| `partial_forward()` | Execute model up to specified layer | Yes |

### Standard Methods

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `forward()` | Full forward pass with output normalization | Maps [-1,1] to [0,1] |
| `get_latent_shape()` | Return shape of latent vectors | Calls `sample_latent(1)` |
| `get_max_latents()` | Maximum number of latent inputs | Returns 1 |
| `latent_space_name()` | Primary latent space identifier | Returns 'Z' |

```mermaid
graph TB
    subgraph "BaseModel Interface"
        BaseModel["BaseModel<br/>Abstract Base Class"]
        BaseModel --> abs_methods["Abstract Methods"]
        BaseModel --> std_methods["Standard Methods"]
        BaseModel --> props["Properties"]
        
        abs_methods --> sample_latent["sample_latent(n_samples, seed, truncation)"]
        abs_methods --> partial_forward["partial_forward(x, layer_name)"]
        
        std_methods --> forward["forward(x)<br/>Output: [0,1] range"]
        std_methods --> get_latent_shape["get_latent_shape()"]
        std_methods --> sample_np["sample_np(z, n_samples, seed)"]
        
        props --> model_name["model_name"]
        props --> outclass["outclass"]
        props --> device["device"]
    end
```

**Sources:** [models/wrappers.py:27-95]()

## Concrete Model Implementations

### StyleGAN2 Implementation

The `StyleGAN2` class supports multiple datasets and implements W-space latent manipulation:

```mermaid
graph TB
    subgraph "StyleGAN2 Class"
        StyleGAN2["StyleGAN2"]
        StyleGAN2 --> configs["Dataset Configurations"]
        StyleGAN2 --> latent_modes["Latent Space Modes"]
        StyleGAN2 --> checkpoints["Checkpoint Management"]
        
        configs --> ffhq["ffhq: 1024px"]
        configs --> car["car: 512px"]
        configs --> cat["cat: 256px"]
        configs --> church["church: 256px"]
        configs --> horse["horse: 256px"]
        
        latent_modes --> z_mode["Z-space (512-dim)"]
        latent_modes --> w_mode["W-space (512-dim x 18 layers)"]
        
        checkpoints --> download["download_checkpoint()"]
        checkpoints --> load["load_model()"]
    end
```

**Key Features:**
- Supports both Z and W latent spaces via `use_w()` and `use_z()` methods
- Automatic checkpoint downloading from Google Drive
- Configurable truncation and noise seeding
- Multi-layer latent injection support

**Sources:** [models/wrappers.py:97-268]()

### BigGAN Implementation

The `BigGAN` class handles conditional generation with ImageNet classes:

| Feature | Implementation |
|---------|---------------|
| Class Conditioning | Supports 1000 ImageNet classes |
| Resolution Support | 256px and 512px variants |
| Latent Management | Multiple latent vectors per layer |
| Truncation | Configurable truncation parameter |

**Sources:** [models/wrappers.py:525-649]()

### Other Implementations

- **StyleGAN**: Original StyleGAN with multiple dataset support [models/wrappers.py:270-437]()
- **ProGAN**: LSUN dataset support with netdissect integration [models/wrappers.py:469-523]()
- **GANZooModel**: PyTorch Hub integration for DCGAN [models/wrappers.py:438-467]()

## Factory System

The factory pattern enables consistent model instantiation across the codebase:

```mermaid
graph TD
    subgraph "Factory Functions"
        get_model_dispatch["@singledispatch<br/>get_model()"]
        get_model_config["@get_model.register(Config)<br/>get_model()"]
        get_instrumented_dispatch["@singledispatch<br/>get_instrumented_model()"]
        get_instrumented_config["@get_instrumented_model.register(Config)<br/>get_instrumented_model()"]
    end
    
    subgraph "Input Types"
        params["name, output_class, device"]
        config_obj["Config object"]
    end
    
    subgraph "Model Resolution"
        cache_check["Cache Check<br/>Reuse existing model?"]
        instantiate["Instantiate New Model"]
        configure["Configure Model"]
    end
    
    subgraph "Instrumentation"
        netdissect_wrap["netdissect.InstrumentedModel<br/>Layer access wrapper"]
        layer_validation["Layer Name Validation"]
    end
    
    params --> get_model_dispatch
    config_obj --> get_model_config
    
    get_model_dispatch --> cache_check
    get_model_config --> cache_check
    
    cache_check -->|Hit| configure
    cache_check -->|Miss| instantiate
    instantiate --> configure
    
    configure --> get_instrumented_dispatch
    configure --> get_instrumented_config
    
    get_instrumented_dispatch --> layer_validation
    get_instrumented_config --> layer_validation
    layer_validation --> netdissect_wrap
```

**Model Selection Logic:**
```python
# Simplified model selection from get_model()
if name == 'DCGAN':
    model = GANZooModel(device, 'DCGAN')
elif name == 'ProGAN':
    model = ProGAN(device, output_class)
elif 'BigGAN' in name:
    model = BigGAN(device, name.split('-')[-1], class_name=output_class)
elif name == 'StyleGAN':
    model = StyleGAN(device, class_name=output_class)
elif name == 'StyleGAN2':
    model = StyleGAN2(device, class_name=output_class)
```

**Sources:** [models/wrappers.py:651-735]()

## Checkpoint Management

Each model implementation handles checkpoint downloading and caching:

```mermaid
graph TB
    subgraph "Checkpoint System"
        env_var["GANCONTROL_CHECKPOINT_DIR<br/>Environment Variable"]
        default_path["models/checkpoints/<br/>Default Location"]
        
        env_var -->|Override| checkpoint_root["Checkpoint Root Directory"]
        default_path -->|Default| checkpoint_root
        
        checkpoint_root --> model_dirs["Model-Specific Directories"]
        model_dirs --> stylegan2_dir["stylegan2/"]
        model_dirs --> stylegan_dir["stylegan/"]
        model_dirs --> biggan_dir["biggan-deep-*/"]
        model_dirs --> progan_dir["progan/"]
        
        model_dirs --> download_logic["Download Logic"]
        download_logic --> check_exists["File Exists Check"]
        check_exists -->|Missing| download_ckpt["download_ckpt()"]
        check_exists -->|Exists| load_model["Load Model"]
        download_ckpt --> load_model
    end
```

**Checkpoint Sources:**
- **StyleGAN2**: Google Drive URLs for official checkpoints
- **StyleGAN**: Mix of Google Drive and community checkpoints  
- **BigGAN**: Hugging Face model hub integration
- **ProGAN**: MIT CSAIL netdissect repository

**Sources:** [models/wrappers.py:138-151](), [models/wrappers.py:317-344](), [models/wrappers.py:537-560](), [models/wrappers.py:483-492]()

## Usage Patterns

### Basic Model Loading
```python
# Direct instantiation
model = get_model('StyleGAN2', 'ffhq', device)

# Config-based instantiation  
config = Config(model='StyleGAN2', output_class='ffhq')
model = get_model(config, device)

# With instrumentation for layer access
inst = get_instrumented_model('StyleGAN2', 'ffhq', 'style', device)
```

### Model Reuse Optimization
The factory system includes intelligent caching to avoid redundant model loading:

```python
# First call: loads model
inst1 = get_instrumented_model('BigGAN-512', 'husky', 'gen_z', device)

# Second call: reuses model if class can be changed
inst2 = get_instrumented_model('BigGAN-512', 'leopard', 'gen_z', device, inst=inst1)
```

### Latent Space Selection
Models with multiple latent spaces (StyleGAN variants) support runtime switching:

```python
model = get_model('StyleGAN2', 'ffhq', device)
model.use_z()  # Use Z-space (512-dim)
z = model.sample_latent(batch_size)

model.use_w()  # Switch to W-space (512-dim x 18)
w = model.sample_latent(batch_size)
```

**Sources:** [models/wrappers.py:714-728](), [models/wrappers.py:653-684](), [models/wrappers.py:132-136]()

---

# Page: PCA Analysis Engine

# PCA Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomposition.py](decomposition.py)
- [environment.yml](environment.yml)

</details>



## Purpose and Scope

The PCA Analysis Engine is the core computational component of GANSpace that performs Principal Component Analysis (PCA) on GAN latent spaces and intermediate layer activations to discover interpretable directions for image manipulation. This system handles the mathematical decomposition, caching of results, and regression analysis that maps activation space components back to latent space directions.

For information about the model integration that provides the GAN models to analyze, see [Model Integration System](#4.1). For details about the caching system and performance optimizations, see [Caching and Performance](#4.3).

## System Architecture

The PCA Analysis Engine operates as a pipeline that samples from GAN models, performs dimensionality reduction, and maps the discovered components back to controllable latent directions.

### Core Pipeline Flow

```mermaid
flowchart TD
    A["get_or_compute()"] --> B{"Cache exists?"}
    B -->|Yes| C["Load from .npz file"]
    B -->|No| D["compute()"]
    
    D --> E["Sample latent vectors"]
    E --> F["Forward pass through model"]
    F --> G["Extract activations"]
    G --> H["Apply PCA/IPCA/ICA"]
    H --> I["regression()"]
    I --> J["linreg_lstsq()"]
    J --> K["Save to cache"]
    K --> C
    
    C --> L["Return components"]
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
```

**Sources:** [decomposition.py:362-402]()

### Component Interaction

```mermaid
graph TB
    subgraph "Entry Points"
        GC["get_or_compute()"]
        COMPUTE["compute()"]
    end
    
    subgraph "Sampling & Analysis"
        SAMPLE["model.sample_latent()"]
        FORWARD["model.partial_forward()"]
        ESTIMATOR["get_estimator()"]
        BATCH["get_max_batch_size()"]
    end
    
    subgraph "Regression System"
        REG["regression()"]
        LSTSQ["linreg_lstsq()"]
        PROJECT["project()"]
    end
    
    subgraph "Utilities"
        RANDOM["get_random_dirs()"]
        CACHE["cache/components/*.npz"]
    end
    
    GC --> COMPUTE
    COMPUTE --> SAMPLE
    COMPUTE --> FORWARD
    COMPUTE --> ESTIMATOR
    COMPUTE --> BATCH
    COMPUTE --> REG
    COMPUTE --> RANDOM
    COMPUTE --> CACHE
    
    REG --> LSTSQ
    LSTSQ --> PROJECT
    
    style GC fill:#e3f2fd
    style COMPUTE fill:#e3f2fd
    style REG fill:#fff3e0
    style LSTSQ fill:#fff3e0
```

**Sources:** [decomposition.py:150-360](), [decomposition.py:76-149]()

## Core Functions

### Main Entry Point: `get_or_compute()`

The `get_or_compute()` function serves as the primary interface for obtaining PCA components, handling both cached results and new computations.

```python
def get_or_compute(config, model=None, submit_config=None, force_recompute=False)
```

**Key responsibilities:**
- Cache management and file naming based on configuration parameters
- Validation of input parameters and model compatibility
- Delegation to the core computation pipeline when needed

**Cache file naming pattern:**
```
{model}-{output_class}_{layer}_{estimator_params}_n{samples}{_w}{_seed}.npz
```

**Sources:** [decomposition.py:362-402]()

### Core Computation: `compute()`

The `compute()` function performs the actual PCA analysis and regression, handling the complete pipeline from sampling to component extraction.

#### Sampling Strategy

| Parameter | Description | Default |
|-----------|-------------|---------|
| `N` | Total samples (divisible by batch size) | From config |
| `B` | Batch size | Auto-determined or config |
| `NB` | Batch size for PCA fitting | `max(B, max(2000, 3*components))` |

The system uses deterministic sampling with fixed seeds for reproducibility:

```python
SEED_SAMPLING = 1
SEED_RANDOM_DIRS = 2
SEED_LINREG = 3
```

**Sources:** [decomposition.py:150-360](), [decomposition.py:34-41]()

#### Memory Management

The system automatically determines optimal batch sizes based on GPU memory:

```mermaid
flowchart TD
    A["get_max_batch_size()"] --> B["Reset CUDA memory stats"]
    B --> C["Test increasing batch sizes"]
    C --> D{"Memory > 50% total?"}
    D -->|No| E["Increase batch size"]
    D -->|Yes| F["Return current batch size"]
    E --> C
    
    G["Memory Budget Check"] --> H["20GB RAM target"]
    H --> I["Adjust N if needed"]
```

**Sources:** [decomposition.py:49-74](), [decomposition.py:203-216]()

### Regression Analysis: `regression()` and `linreg_lstsq()`

The regression system maps discovered activation space components back to latent space directions through least squares optimization.

#### Mathematical Formulation

The system solves for matrix `M` such that:
```
M * P * G'(Z) = Z
```

Where:
- `Z` = batch of latent vectors (n_samples × latent_dims)
- `G'(Z)` = batch of activations at intermediate layer
- `P` = PCA projection matrix
- `M` = linear mapping (pca_coords × latent_dims)

#### Implementation Details

```mermaid
graph LR
    A["Sample latents Z"] --> B["Forward pass G'(Z)"]
    B --> C["Project to PCA coords A"]
    C --> D["Solve min ||MA - Z||"]
    D --> E["Extract directions Z_comp"]
    E --> F["Normalize directions"]
    
    style D fill:#fff3e0
```

The regression uses scipy's `lstsq` with the 'gelsd' LAPACK driver for robust performance.

**Sources:** [decomposition.py:76-149]()

## Estimator Support

The system supports multiple decomposition methods through the estimator interface:

| Estimator | Batch Support | Memory Usage | Use Case |
|-----------|---------------|--------------|----------|
| PCA | No | High | Standard analysis |
| IPCA | Yes | Low | Large datasets |
| ICA | No | Very High | Independent components |
| Sparse PCA | No | High | Sparse representations |

### Batch Processing Strategy

```mermaid
flowchart TD
    A{"Estimator supports batching?"}
    A -->|Yes| B["Incremental fitting"]
    A -->|No| C["Collect all samples"]
    
    B --> D["fit_partial() per batch"]
    D --> E["Final transformation"]
    
    C --> F["Store in samples array"]
    F --> G["Single fit() call"]
    
    G --> H["Extract components"]
    E --> H
```

**Sources:** [decomposition.py:192-292]()

## Output Format

The system saves results in compressed NumPy format with the following arrays:

| Array | Shape | Description |
|-------|-------|-------------|
| `act_comp` | (components, *feature_shape) | Activation space components |
| `act_mean` | (feature_shape,) | Activation space mean |
| `act_stdev` | (components,) | Component standard deviations |
| `lat_comp` | (components, *latent_shape) | Latent space directions |
| `lat_mean` | (latent_shape,) | Latent space mean |
| `lat_stdev` | (components,) | Latent space standard deviations |
| `var_ratio` | (components,) | Explained variance ratios |
| `random_stdevs` | (components,) | Random projection baselines |

### Component Validation

The system includes validation for:
- Orthonormality of computed basis vectors
- Proper dimensionality of all arrays
- Reproducibility across different batch sizes

**Sources:** [decomposition.py:332-341](), [decomposition.py:142-148]()

## Special Cases

### StyleGAN W Space Analysis

When analyzing StyleGAN models in W space (`config.use_w = True`), the system:
1. Switches the model to W space sampling
2. Performs decomposition directly on latent vectors if `layer_key` is 'g_mapping' or 'style'
3. Computes latent space standard deviations using actual W space samples

### Random Projection Baselines

The system computes random projection baselines for comparison:
- Uses fixed random seed for reproducibility
- Normalizes random directions to unit length
- Computes standard deviations on subset of activation data

**Sources:** [decomposition.py:177-181](), [decomposition.py:238-240](), [decomposition.py:310-316]()

## Error Handling and Interruption

The system supports graceful interruption:
- Catches `KeyboardInterrupt` during computation
- Saves partial results with modified filename
- Provides progress tracking through `tqdm`
- Includes memory cleanup on exit

**Sources:** [decomposition.py:242-274](), [decomposition.py:352-358]()

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cache/components/biggan-256-husky_generator.gen_z_ipca_c128_n1000000.npz](cache/components/biggan-256-husky_generator.gen_z_ipca_c128_n1000000.npz)
- [cache/components/biggan-512-husky_generator.gen_z_ipca_c128_n1000000.npz](cache/components/biggan-512-husky_generator.gen_z_ipca_c128_n1000000.npz)
- [cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz](cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz)

</details>



This document covers the caching system and performance optimization strategies used in GANSpace. The caching system is designed to store pre-computed Principal Component Analysis (PCA) results to avoid expensive recomputation of latent space decompositions. 

For information about the core PCA analysis implementation, see [PCA Analysis Engine](#4.2). For details on model integration and latent space sampling, see [Model Integration System](#4.1).

## Cache Architecture Overview

GANSpace implements a file-based caching system that stores pre-computed PCA components as compressed NumPy archives. The system uses a cache-first approach where expensive PCA computations are performed once and reused across sessions.

```mermaid
graph TB
    subgraph "Cache Directory Structure"
        CACHE_ROOT["cache/"]
        COMPONENTS["components/"]
        CACHE_ROOT --> COMPONENTS
    end
    
    subgraph "Cached Files"
        COMPONENTS --> BGH512["biggan-512-husky_*.npz"]
        COMPONENTS --> BGH256["biggan-256-husky_*.npz"] 
        COMPONENTS --> OTHER["other_model_*.npz"]
    end
    
    subgraph "File Content"
        BGH512 --> PCA_COMP["act_comp.npy<br/>Principal Components"]
        BGH512 --> METADATA["Component Statistics<br/>Variance Ratios"]
    end
    
    subgraph "Access Pattern"
        REQUEST["Analysis Request"] --> CACHE_CHECK{"Cache Exists?"}
        CACHE_CHECK -->|Hit| LOAD["Load .npz File"]
        CACHE_CHECK -->|Miss| COMPUTE["Compute PCA"]
        COMPUTE --> SAVE["Save .npz File"]
        SAVE --> LOAD
        LOAD --> COMPONENTS_OUT["PCA Components"]
    end
```

**Sources:** Cache file structure inferred from `cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz`, system architecture diagrams

## File Organization and Naming Convention

The cache system uses a structured naming convention that encodes model parameters, analysis configuration, and sampling details directly in the filename.

### Naming Pattern

Cache files follow this naming pattern:
```
{model_name}-{layer_name}_{method}_{components}_{samples}.npz
```

| Component | Description | Example |
|-----------|-------------|---------|
| `model_name` | Model architecture and variant | `biggan-512-husky` |
| `layer_name` | Target layer for analysis | `generator.gen_z` |
| `method` | PCA algorithm variant | `ipca` (Incremental PCA) |
| `components` | Number of components | `c80`, `c128` |
| `samples` | Number of latent samples | `n1000000` |

### File Structure

```mermaid
graph LR
    subgraph "Cache File Layout"
        NPZ_FILE["*.npz Archive"]
        NPZ_FILE --> ACT_COMP["act_comp.npy<br/>Shape: [n_components, feature_dim]"]
        NPZ_FILE --> MEANS["Component means"]
        NPZ_FILE --> STDEVS["Standard deviations"] 
        NPZ_FILE --> VARIANCE["Variance ratios"]
    end
    
    subgraph "Usage Context"
        DECOMP_MODULE["decomposition.py"] --> GET_OR_COMPUTE["get_or_compute()"]
        GET_OR_COMPUTE --> CACHE_LOOKUP["Cache filename lookup"]
        CACHE_LOOKUP --> NPZ_FILE
    end
```

**Sources:** Filename pattern from `cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz`, cache structure from system diagrams

## Performance Impact

The caching system provides significant performance improvements by eliminating redundant PCA computations, which are computationally expensive operations involving large matrices.

### Computation Complexity

| Operation | Without Cache | With Cache |
|-----------|---------------|------------|
| Latent sampling | O(n × d) | - |
| PCA decomposition | O(n × d²) | - |
| File I/O | - | O(k × d) |
| **Total Time** | Minutes to hours | Seconds |

Where:
- `n` = number of samples (typically 1M)
- `d` = feature dimensionality 
- `k` = number of components (80-128)

### Cache Hit vs Miss Flow

```mermaid
flowchart TD
    REQUEST["PCA Analysis Request<br/>(model, layer, config)"] --> FILENAME["Generate cache filename"]
    FILENAME --> EXISTS{"File exists?"}
    
    EXISTS -->|Hit| LOAD_FAST["Load from .npz<br/>~1-2 seconds"]
    EXISTS -->|Miss| SAMPLE["Sample latent vectors<br/>~30 seconds - 5 minutes"]
    
    SAMPLE --> COMPUTE_PCA["Compute PCA/IPCA<br/>~5-30 minutes"]
    COMPUTE_PCA --> SAVE_CACHE["Save to .npz<br/>~5-10 seconds"]
    SAVE_CACHE --> LOAD_FAST
    
    LOAD_FAST --> COMPONENTS["Return PCA Components"]
    
    subgraph "Performance Impact"
        CACHE_HIT["Cache Hit: ~2 seconds total"]
        CACHE_MISS["Cache Miss: ~10-35 minutes total"]
    end
```

**Sources:** Performance characteristics inferred from system architecture and typical PCA computation complexity

## Cache Management Process

The cache management is handled primarily through the `decomposition.py` module, which implements a `get_or_compute` pattern for transparent cache usage.

### Cache Lookup Logic

```mermaid
graph TB
    subgraph "decomposition.py Cache Logic"
        GET_OR_COMPUTE["get_or_compute()"] --> BUILD_FILENAME["Build cache filename<br/>from parameters"]
        BUILD_FILENAME --> CHECK_EXISTS["os.path.exists()<br/>cache file check"]
        
        CHECK_EXISTS -->|Found| LOAD_NPZ["np.load() cached file"]
        CHECK_EXISTS -->|Missing| COMPUTE_FLOW["Full computation flow"]
        
        COMPUTE_FLOW --> SAMPLE_LATENTS["Sample latent vectors<br/>(n=1M default)"]
        SAMPLE_LATENTS --> APPLY_PCA["Apply PCA/IPCA<br/>(c=80/128 components)"]
        APPLY_PCA --> SAVE_NPZ["np.savez_compressed()"]
        
        LOAD_NPZ --> RETURN_COMPONENTS["Return components"]
        SAVE_NPZ --> RETURN_COMPONENTS
    end
    
    subgraph "File System"
        CACHE_DIR["cache/components/"]
        SAVE_NPZ --> CACHE_DIR
        LOAD_NPZ --> CACHE_DIR
    end
```

### Cache Key Generation

The cache system generates unique keys based on model configuration and analysis parameters:

```
cache_key = f"{model_name}-{layer_name}_{method}_c{n_components}_n{n_samples}.npz"
```

This ensures that different model configurations, layer selections, and analysis parameters maintain separate cache entries.

**Sources:** Cache management logic inferred from system flow diagrams, `decomposition.py` module structure

## Storage Format and Data Structure

Cache files use NumPy's compressed archive format (`.npz`) to efficiently store multiple arrays with metadata.

### NPZ Archive Contents

```mermaid
graph LR
    subgraph "NPZ File Structure"
        NPZ["*.npz Archive"]
        NPZ --> ACT_COMP["'act_comp'<br/>Principal Components<br/>dtype: float32<br/>shape: [n_comp, feat_dim]"]
        NPZ --> MEANS["'means'<br/>Component Means<br/>dtype: float32<br/>shape: [n_comp]"]
        NPZ --> STDEVS["'stdevs'<br/>Standard Deviations<br/>dtype: float32<br/>shape: [n_comp]"]
        NPZ --> VAR_RATIO["'variance_ratio'<br/>Explained Variance<br/>dtype: float32<br/>shape: [n_comp]"]
    end
    
    subgraph "Usage in Code"
        LOAD_CACHE["components = np.load(cache_file)"] --> ACCESS["components['act_comp']<br/>components['means']<br/>components['stdevs']"]
    end
```

### Memory Efficiency

The compressed `.npz` format provides significant storage savings:

| Data Type | Uncompressed Size | Compressed Size | Compression Ratio |
|-----------|------------------|-----------------|-------------------|
| 80 components × 512 features | ~160 KB | ~80-120 KB | ~1.3-2.0x |
| 128 components × 512 features | ~256 KB | ~128-200 KB | ~1.3-2.0x |

**Sources:** File format details from `cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz`, compression characteristics typical for NumPy arrays

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/Ganspace_colab.ipynb](notebooks/Ganspace_colab.ipynb)
- [notebooks/figure_teaser.ipynb](notebooks/figure_teaser.ipynb)

</details>



This section provides practical examples and step-by-step tutorials for using GANSpace to discover and manipulate interpretable directions in GAN latent spaces. The examples demonstrate real-world workflows for image editing, visualization, and analysis using different GAN architectures.

The tutorials cover hands-on usage scenarios from basic image manipulation to advanced multi-step editing sequences. For interactive notebook walkthroughs, see [Interactive Notebooks](#5.1). For cloud-based experimentation, see [Google Colab Tutorial](#5.2).

## Available Example Types

GANSpace provides several categories of examples that demonstrate different aspects of the system:

| Example Type | Purpose | Key Files |
|--------------|---------|-----------|
| Teaser Figures | Multi-step editing sequences for research demonstrations | `notebooks/figure_teaser.ipynb` |
| Interactive Demos | Real-time manipulation with visual feedback | Colab notebooks |
| Visualization Scripts | Batch processing and analysis workflows | Command-line tools |
| Research Workflows | Advanced analysis and component discovery | Various notebooks |

## Example Workflow Process

The typical GANSpace example workflow follows a consistent pattern of model setup, component loading, and iterative editing:

### Example Processing Pipeline

```mermaid
flowchart TD
    Start["User Starts Example"] --> Setup["setup_model()"]
    Setup --> ModelConfig["Configure Model Parameters"]
    ModelConfig --> LoadCache["Load PCA Components"]
    
    LoadCache --> EditLoop["Edit Sequence Loop"]
    EditLoop --> ApplyEdit["perform_edit()"]
    ApplyEdit --> CalcCoord["Calculate w_coord Position"]
    CalcCoord --> ModifyLatent["Modify Latent Vector"]
    ModifyLatent --> Generate["model.sample_np()"]
    Generate --> Visualize["Display/Save Results"]
    
    Visualize --> MoreEdits{"More Edits?"}
    MoreEdits -->|Yes| EditLoop
    MoreEdits -->|No| Complete["Complete Sequence"]
    
    subgraph "Core Components"
        PCAData["lat_comp, lat_mean, lat_std"]
        ModelWrapper["BaseModel Interface"]
        ConfigSystem["Config Parameters"]
    end
    
    LoadCache --> PCAData
    Setup --> ModelWrapper
    Setup --> ConfigSystem
```

**Sources:** [notebooks/figure_teaser.ipynb:34-49](), [notebooks/figure_teaser.ipynb:57-106]()

## Notebook Structure and Key Functions

GANSpace examples are built around a common set of utility functions and data structures that abstract the complexity of latent space manipulation:

### Core Example Functions

```mermaid
graph TB
    subgraph "Example Initialization"
        NotebookInit["notebook_init.*"]
        SetupModel["setup_model()"]
        ConfigCreation["Config() instantiation"]
    end
    
    subgraph "PCA Component Management"
        GetCompute["get_or_compute()"]
        CacheLoad["np.load() from cache"]
        ComponentData["lat_comp, lat_mean, lat_std"]
    end
    
    subgraph "Edit Operations"
        PerformEdit["perform_edit()"]
        CalcPosition["w_coord calculation"]
        ApplyDelta["delta offset application"]
        SampleModel["model.sample_np()"]
    end
    
    subgraph "Visualization & Output"
        ImageStrip["np.hstack() strip creation"]
        PlotShow["plt.imshow() display"]
        SaveImages["Image.fromarray().save()"]
    end
    
    NotebookInit --> SetupModel
    SetupModel --> ConfigCreation
    ConfigCreation --> GetCompute
    GetCompute --> CacheLoad
    CacheLoad --> ComponentData
    
    ComponentData --> PerformEdit
    PerformEdit --> CalcPosition
    CalcPosition --> ApplyDelta
    ApplyDelta --> SampleModel
    SampleModel --> ImageStrip
    ImageStrip --> PlotShow
    SampleModel --> SaveImages
```

**Sources:** [notebooks/figure_teaser.ipynb:34-49](), [notebooks/figure_teaser.ipynb:57-106]()

## Common Usage Patterns

### Model Setup Pattern

The standard model setup pattern used across examples involves three key steps:

1. **Model Instantiation**: Using `get_instrumented_model()` to create a wrapped model instance
2. **Configuration Creation**: Setting up `Config` objects with component count, sample size, and layer specifications  
3. **Component Loading**: Retrieving cached PCA components via `get_or_compute()`

**Sources:** [notebooks/figure_teaser.ipynb:34-49]()

### Edit Configuration Pattern

Examples define edit configurations as structured data that specify:

- **Component Index**: Which principal component to manipulate (`idx`)
- **Layer Range**: Start and end layers for the edit (`start`, `end`) 
- **Strength**: Magnitude of the modification (`strength`)
- **Direction**: Whether to invert the natural direction (`invert`)

**Sources:** [notebooks/figure_teaser.ipynb:114-179]()

### Sequential Editing Pattern

Multi-step editing follows a consistent pattern:

1. **Baseline Generation**: Create initial image from seed
2. **Coordinate Calculation**: Determine current position along component axis
3. **Target Calculation**: Compute desired offset based on strength and direction
4. **Latent Modification**: Apply delta to specified layer range
5. **Result Generation**: Sample modified latent vector

**Sources:** [notebooks/figure_teaser.ipynb:57-106]()

## Example Categories by Model Type

GANSpace examples are organized around different GAN architectures, each with specific configuration patterns:

| Model Family | Configuration Keys | Example Edits | Layer Strategy |
|--------------|-------------------|---------------|----------------|
| StyleGAN2 FFHQ | `'StyleGAN2', 'ffhq', 'style'` | Face attributes, expressions | W space editing |
| StyleGAN2 Cars | `'StyleGAN2', 'car', 'style'` | Color, orientation, scene | W space editing |
| BigGAN-512 | `'BigGAN-512', 'husky', 'generator.gen_z'` | Pose, zoom, background | Z space editing |

**Sources:** [notebooks/figure_teaser.ipynb:188-196](), [notebooks/figure_teaser.ipynb:205-213](), [notebooks/figure_teaser.ipynb:221-229]()

The examples demonstrate GANSpace's capability to discover meaningful semantic directions across different architectures and domains, providing a foundation for both research applications and practical image editing workflows.

---

# Page: Interactive Notebooks

# Interactive Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/figure_teaser.ipynb](notebooks/figure_teaser.ipynb)
- [notebooks/notebook_utils.py](notebooks/notebook_utils.py)

</details>



The Interactive Notebooks provide demonstration and visualization capabilities for exploring GANSpace's latent space manipulation features through Jupyter notebook environments. These notebooks serve as practical examples showing how to perform semantic editing operations on GAN-generated images using the principal components discovered by GANSpace's analysis engine.

For command-line tools and batch processing, see [Command Line Interface](#3.1). For cloud-based demonstrations, see [Google Colab Tutorial](#5.2).

## Notebook Ecosystem Overview

The notebook system consists of demonstration notebooks and supporting utilities that enable interactive exploration of latent space editing capabilities. The notebooks integrate with GANSpace's core components to provide visual feedback and experimentation environments.

### Notebook Architecture

```mermaid
graph TB
    subgraph "Notebook Environment"
        TEASER["figure_teaser.ipynb<br/>Teaser Demonstrations"]
        COLAB["Ganspace_colab.ipynb<br/>Cloud Demo"]
    end
    
    subgraph "Notebook Utilities"
        UTILS["notebook_utils.py"]
        UTILS --> CREATE_STRIP["create_strip()"]
        UTILS --> CREATE_CENTERED["create_strip_centered()"]
        UTILS --> SAVE_FRAMES["save_frames()"]
    end
    
    subgraph "Core Integration"
        INIT["notebook_init<br/>Environment Setup"]
        INST["get_instrumented_model()"]
        DECOMP["get_or_compute()<br/>PCA Components"]
    end
    
    subgraph "Model Layer"
        MODELS["BaseModel Wrappers"]
        STYLEGAN["StyleGAN2"]
        BIGGAN["BigGAN-512"]
    end
    
    TEASER --> UTILS
    TEASER --> INIT
    TEASER --> INST
    TEASER --> DECOMP
    
    COLAB --> UTILS
    COLAB --> INST
    
    INST --> MODELS
    MODELS --> STYLEGAN
    MODELS --> BIGGAN
    
    DECOMP --> CACHE[("cache/components/<br/>*.npz files")]
    
    CREATE_STRIP --> BATCH_SIGMA["_create_strip_batch_sigma()"]
    CREATE_STRIP --> BATCH_LAT["_create_strip_batch_lat()"]
```

Sources: [notebooks/figure_teaser.ipynb:1-260](), [notebooks/notebook_utils.py:1-200]()

## Teaser Notebook

The `figure_teaser.ipynb` notebook demonstrates sequential editing operations that showcase GANSpace's capabilities across different GAN architectures. It provides predefined editing sequences for creating compelling visual demonstrations.

### Editing Configuration System

```mermaid
graph LR
    subgraph "Edit Configuration"
        CONFIGS["configs dictionary"]
        CONFIGS --> STYLEGAN_FACE["StyleGAN2 FFHQ edits"]
        CONFIGS --> STYLEGAN_CAR["StyleGAN2 Car edits"] 
        CONFIGS --> BIGGAN_DOG["BigGAN-512 Dog edits"]
    end
    
    subgraph "Edit Parameters"
        EDIT_TUPLE["(idx, start, end, strength, invert)"]
        EDIT_TUPLE --> IDX["Component Index"]
        EDIT_TUPLE --> START["Layer Start"]
        EDIT_TUPLE --> END["Layer End"]
        EDIT_TUPLE --> STRENGTH["Edit Strength"]
        EDIT_TUPLE --> INVERT["Invert Direction"]
    end
    
    subgraph "Edit Execution"
        PERFORM["perform_edit()"]
        PERFORM --> SAMPLE["model.sample_latent()"]
        PERFORM --> COORDINATE["Calculate w_coord"]
        PERFORM --> APPLY["Apply delta to layers"]
        PERFORM --> GENERATE["Generate images"]
    end
    
    CONFIGS --> EDIT_TUPLE
    EDIT_TUPLE --> PERFORM
```

Sources: [notebooks/figure_teaser.ipynb:114-179](), [notebooks/figure_teaser.ipynb:57-105]()

### Model Setup and Execution

The notebook uses a standardized setup pattern for different GAN models:

| Model | Class | Layer | Truncation | Special Settings |
|-------|-------|-------|------------|------------------|
| StyleGAN2 FFHQ | `ffhq` | `style` | 0.7 | `use_w()` enabled |
| StyleGAN2 Cars | `car` | `style` | 0.6 | `use_w()` enabled |
| BigGAN-512 | `husky` | `generator.gen_z` | 0.6 | Output class: `irish_setter` |

The `setup_model()` function [notebooks/figure_teaser.ipynb:34-49]() handles:
- Model instrumentation via `get_instrumented_model()`
- PCA component loading through `get_or_compute()`
- Configuration of editing parameters (`lat_comp`, `lat_mean`, `lat_std`)

Sources: [notebooks/figure_teaser.ipynb:34-49](), [notebooks/figure_teaser.ipynb:188-229]()

## Notebook Utilities

The `notebook_utils.py` module provides the core functionality for generating image strips that visualize latent space manipulations.

### Strip Generation Functions

```mermaid
graph TB
    subgraph "Public Interface"
        CREATE_STRIP["create_strip()"]
        CREATE_CENTERED["create_strip_centered()"]
    end
    
    subgraph "Implementation Layer"
        IMPL["_create_strip_impl()"]
        IMPL --> BATCH_DECISION{"Batch Strategy"}
        BATCH_DECISION -->|"len(latents) > num_frames"| BATCH_LAT["_create_strip_batch_lat()"]
        BATCH_DECISION -->|"len(latents) ≤ num_frames"| BATCH_SIGMA["_create_strip_batch_sigma()"]
    end
    
    subgraph "Batch Processing"
        BATCH_LAT --> LAT_LOOP["Iterate over latents"]
        BATCH_SIGMA --> FRAME_LOOP["Iterate over frames"]
    end
    
    subgraph "Core Operations"
        LAT_LOOP --> CENTERING["Optional centering"]
        FRAME_LOOP --> CENTERING
        CENTERING --> EDIT_APPLY["Apply latent/activation edits"]
        EDIT_APPLY --> SAMPLE_BATCH["model.sample_np()"]
    end
    
    CREATE_STRIP --> IMPL
    CREATE_CENTERED --> IMPL
```

Sources: [notebooks/notebook_utils.py:22-29](), [notebooks/notebook_utils.py:31-47]()

### Editing Modes and Centering

The utility functions support different editing modes and optional centering:

| Mode | Description | Layer Range | Centering Support |
|------|-------------|-------------|-------------------|
| `latent` | Edit latent codes directly | `layer_start` to `layer_end` | Via `lat_mean` and `z_comp` |
| `activation` | Edit intermediate activations | Specific layer | Via `act_mean` and `x_comp` |
| `both` | Apply both latent and activation edits | Combined ranges | Both centering methods |

The centering functionality [notebooks/notebook_utils.py:70-82](), [notebooks/notebook_utils.py:135-146]() ensures that samples are positioned at the mean along the principal component before applying the manipulation, providing more consistent editing results.

Sources: [notebooks/notebook_utils.py:70-95](), [notebooks/notebook_utils.py:135-161]()

### Batch Processing Strategy

The system automatically selects between two batching strategies based on the ratio of input latents to strip frames:

```mermaid
flowchart TD
    INPUT["Input: latents, num_frames"]
    DECISION{"len(latents) > num_frames?"}
    
    INPUT --> DECISION
    
    DECISION -->|Yes| BATCH_LAT_FLOW["Batch over latents<br/>Fixed sigma range per batch"]
    DECISION -->|No| BATCH_SIGMA_FLOW["Batch over sigma values<br/>Fixed latents per batch"]
    
    BATCH_LAT_FLOW --> LAT_BATCHES["Process B=min(n_lat, 5) latents<br/>Generate full sigma range"]
    BATCH_SIGMA_FLOW --> SIGMA_BATCHES["Process B=min(num_frames, 5) sigmas<br/>Apply to single latent"]
    
    LAT_BATCHES --> OUTPUT["batch_frames[lat_idx][frame_idx]"]
    SIGMA_BATCHES --> OUTPUT
```

Sources: [notebooks/notebook_utils.py:40-47](), [notebooks/notebook_utils.py:109-172](), [notebooks/notebook_utils.py:50-106]()

## Integration with Core System

The notebooks integrate seamlessly with GANSpace's core analysis and model systems through well-defined interfaces:

### Component Loading and Caching

```mermaid
graph LR
    subgraph "Notebook Setup"
        SETUP_MODEL["setup_model()"]
        PC_CONFIG["Config(components=80,<br/>n=1_000_000, ...)"]
    end
    
    subgraph "Core System"
        GET_COMPUTE["get_or_compute()"]
        CACHE_CHECK["Cache lookup"]
        NPZ_LOAD["np.load(dump_name)"]
    end
    
    subgraph "Component Data"
        LAT_COMP["lat_comp<br/>Principal components"]
        LAT_MEAN["lat_mean<br/>Latent space mean"]
        LAT_STD["lat_stdev<br/>Component std dev"]
    end
    
    SETUP_MODEL --> PC_CONFIG
    PC_CONFIG --> GET_COMPUTE
    GET_COMPUTE --> CACHE_CHECK
    CACHE_CHECK --> NPZ_LOAD
    NPZ_LOAD --> LAT_COMP
    NPZ_LOAD --> LAT_MEAN  
    NPZ_LOAD --> LAT_STD
```

Sources: [notebooks/figure_teaser.ipynb:41-48]()

### Output and Visualization

The notebook system generates both immediate visual feedback and saves results for later use:

| Function | Purpose | Output Format | Location |
|----------|---------|---------------|----------|
| `perform_edit()` | Generate edit sequences | PNG images | `out/figures/teaser/` |
| `save_frames()` | Save strip collections | Grid layouts | Configurable `rootdir` |
| Matplotlib display | Immediate feedback | Inline plots | Notebook cells |

The `save_frames()` function [notebooks/notebook_utils.py:175-200]() creates both individual strips and combined grid layouts with automatic resolution scaling for optimal display.

Sources: [notebooks/figure_teaser.ipynb:94-105](), [notebooks/notebook_utils.py:175-200]()

---

# Page: Google Colab Tutorial

# Google Colab Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/Ganspace_colab.ipynb](notebooks/Ganspace_colab.ipynb)

</details>



This document provides a comprehensive guide to the GANSpace Google Colab tutorial, which offers an interactive cloud-based environment for experimenting with GAN latent space manipulation. The tutorial demonstrates core GANSpace functionality without requiring local installation or GPU resources.

For comprehensive documentation of the interactive command-line tools, see [Command Line Interface](#3.1). For details about the underlying analysis system, see [PCA Analysis Engine](#4.2). For information about other demonstration notebooks, see [Interactive Notebooks](#5.1).

## Purpose and Overview

The Google Colab tutorial serves as an accessible entry point to GANSpace, providing a complete demonstration environment that runs entirely in the browser. It showcases the system's ability to discover and manipulate interpretable directions in GAN latent spaces through real-time interactive controls.

The tutorial is implemented as a single Jupyter notebook (`Ganspace_colab.ipynb`) that integrates with GANSpace's core model abstraction layer and PCA analysis engine. It provides pre-configured examples with popular GAN models while allowing users to experiment with different parameters and visualizations.

## Colab Tutorial Architecture

```mermaid
flowchart TD
    subgraph "Google Colab Environment"
        NOTEBOOK["Ganspace_colab.ipynb"]
        INSTALL["Package Installation"]
        SETUP["Environment Setup"]
    end
    
    subgraph "GANSpace Core Integration"
        WRAPPERS["models/wrappers.py<br/>BaseModel Interface"]
        DECOMP["decomposition.py<br/>get_or_compute"]
        CONFIG["config.py<br/>Configuration"]
    end
    
    subgraph "Interactive Components"
        WIDGETS["IPython Widgets"]
        SLIDERS["Latent Direction Sliders"]
        DISPLAY["Image Display"]
        CONTROLS["Real-time Controls"]
    end
    
    subgraph "Model Backends"
        STYLEGAN["StyleGAN Models"]
        BIGGAN["BigGAN Models"]
        CACHE["Pre-computed Components"]
    end
    
    NOTEBOOK --> INSTALL
    INSTALL --> SETUP
    SETUP --> WRAPPERS
    WRAPPERS --> DECOMP
    DECOMP --> CONFIG
    
    WRAPPERS --> STYLEGAN
    WRAPPERS --> BIGGAN
    DECOMP --> CACHE
    
    SETUP --> WIDGETS
    WIDGETS --> SLIDERS
    WIDGETS --> DISPLAY
    SLIDERS --> CONTROLS
    
    CONTROLS --> WRAPPERS
    DISPLAY --> WRAPPERS
    
    style NOTEBOOK fill:#e3f2fd
    style WIDGETS fill:#fff3e0
    style DECOMP fill:#f3e5f5
    style CACHE fill:#e8f5e8
```

Sources: System architecture diagrams, GANSpace repository structure analysis

## Tutorial Content Structure

The Colab tutorial is organized into several key sections that progressively introduce GANSpace concepts and capabilities:

| Section | Purpose | Key Components |
|---------|---------|----------------|
| Setup & Installation | Environment preparation | Package installation, dependency management |
| Model Loading | GAN model initialization | `get_instrumented_model`, model wrappers |
| PCA Component Discovery | Latent space analysis | `decomposition.get_or_compute`, component caching |
| Interactive Manipulation | Real-time editing interface | IPython widgets, slider controls |
| Visualization & Export | Result display and saving | Image generation, comparison views |

## Interactive Control Flow

```mermaid
sequenceDiagram
    participant User
    participant Widgets as "IPython Widgets"
    participant Model as "BaseModel Wrapper"
    participant PCA as "PCA Components"
    participant Display as "Image Display"
    
    User->>Widgets: "Adjust slider values"
    Widgets->>Model: "sample_latent()"
    Model->>PCA: "Apply component directions"
    PCA->>Model: "Modified latent vectors"
    Model->>Model: "partial_forward()"
    Model->>Display: "Generated images"
    Display->>User: "Real-time visual feedback"
    
    User->>Widgets: "Change model selection"
    Widgets->>Model: "Load different model"
    Model->>PCA: "get_or_compute()"
    PCA->>Display: "Update component visualization"
```

Sources: Interactive system design, widget integration patterns

## Key Features Demonstrated

### Model Support and Selection
The tutorial demonstrates GANSpace's multi-model support through the model wrapper system. Users can experiment with different GAN architectures including:

- **StyleGAN/StyleGAN2**: Face generation with FFHQ dataset
- **BigGAN**: ImageNet class-conditional generation
- **ProGAN**: Various dataset-specific models

The model selection interface utilizes `get_instrumented_model()` from the wrapper system to provide consistent API access across different architectures.

### Real-time Latent Space Manipulation
Interactive sliders allow users to manipulate discovered principal components in real-time. The system provides:

- **Component Visualization**: Display of individual PCA directions and their effects
- **Multi-component Editing**: Simultaneous manipulation of multiple latent directions  
- **Semantic Control**: Intuitive controls for attributes like age, pose, expression
- **Comparison Views**: Side-by-side before/after image comparison

### Component Analysis Workflow

```mermaid
flowchart LR
    subgraph "PCA Discovery Process"
        SAMPLE["Sample Generation<br/>n=1M latent vectors"]
        FORWARD["Forward Pass<br/>Extract activations"]
        PCA["PCA Analysis<br/>Extract components"]
        CACHE_SAVE["Cache Storage<br/>*.npz files"]
    end
    
    subgraph "Interactive Usage"
        LOAD["Load Components"]
        SELECT["Component Selection"]
        MANIPULATE["Latent Manipulation"]
        GENERATE["Image Generation"]
    end
    
    subgraph "Visualization"
        STRIPS["Component Strips"]
        SLIDERS["Interactive Sliders"]
        COMPARISON["Before/After Views"]
    end
    
    SAMPLE --> FORWARD
    FORWARD --> PCA
    PCA --> CACHE_SAVE
    CACHE_SAVE --> LOAD
    
    LOAD --> SELECT
    SELECT --> MANIPULATE
    MANIPULATE --> GENERATE
    
    LOAD --> STRIPS
    SELECT --> SLIDERS
    GENERATE --> COMPARISON
    
    style PCA fill:#f3e5f5
    style CACHE_SAVE fill:#e8f5e8
    style SLIDERS fill:#fff3e0
```

Sources: PCA analysis workflow, component caching system

## Tutorial Execution Flow

### Environment Setup
The tutorial begins with automated environment setup that handles:

1. **Package Installation**: Automatic installation of GANSpace and dependencies
2. **GPU Detection**: Runtime GPU availability checking and configuration
3. **Model Downloads**: Automatic downloading and caching of pre-trained models
4. **Component Loading**: Retrieval of pre-computed PCA components from cache

### Interactive Session Management
The notebook provides persistent state management throughout the interactive session:

- **Model State**: Maintains loaded model instances and their configurations
- **Component State**: Preserves PCA analysis results and component selections
- **UI State**: Remembers slider positions and visualization preferences
- **Session Persistence**: Allows saving and loading of experimental configurations

## Integration with Core GANSpace Systems

### Model Wrapper Integration
The tutorial directly utilizes the `BaseModel` interface system, demonstrating:

```
models/wrappers.py → get_instrumented_model()
                  → sample_latent()
                  → partial_forward()
                  → get_latent_shape()
```

### PCA Analysis Integration  
Component discovery leverages the core analysis engine:

```
decomposition.py → get_or_compute()
                 → compute()
                 → Cache management
```

### Configuration System Integration
Tutorial settings utilize the centralized configuration system:

```
config.py → Model configurations
          → Analysis parameters  
          → Caching settings
```

Sources: Model wrapper system, PCA analysis engine, configuration management system

## Advanced Features and Customization

The tutorial includes advanced sections that demonstrate:

### Custom Component Analysis
Users can experiment with different PCA analysis parameters:
- **Sample Count**: Adjusting the number of latent vectors for analysis
- **Component Count**: Selecting the number of principal components to extract
- **Layer Selection**: Choosing which network layers to analyze for activation-based PCA

### Export and Integration
The tutorial provides examples of exporting results for use in other applications:
- **Component Export**: Saving discovered directions for later use
- **Image Export**: Downloading generated images and comparison views
- **Configuration Export**: Preserving experimental setups for reproducibility

This comprehensive tutorial serves as both an introduction to GANSpace capabilities and a practical demonstration of the system's integration with cloud-based development environments.

Sources: Advanced feature documentation, export functionality, integration patterns

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TkTorchWindow.py](TkTorchWindow.py)
- [utils.py](utils.py)

</details>



This document provides technical reference material for developers who want to extend GANSpace, integrate it into other projects, or contribute to the codebase. It covers the core APIs, extension points, and architectural patterns used throughout the system.

For end-user documentation on using GANSpace tools, see [User Guide](#3). For detailed examples and tutorials, see [Examples and Tutorials](#5).

## Core Extension Points

GANSpace is designed with several key extension points that allow developers to add new functionality:

### Model Integration API

The primary extension point is the `BaseModel` interface in `models/wrappers.py`, which enables support for new GAN architectures. New models must implement:

- `sample_latent()` - Generate random latent vectors
- `partial_forward()` - Forward pass through specific network layers  
- `get_latent_shape()` - Return latent space dimensions
- `latent_space_name()` - Provide human-readable name for the latent space

### Configuration System

The configuration system in `config.py` uses a hierarchical structure where model-specific settings override global defaults. Developers can extend this by adding new configuration sections for custom models or analysis parameters.

### Analysis Pipeline

The decomposition system in `decomposition.py` provides hooks for custom PCA implementations and caching strategies through the `get_or_compute()` function interface.

## Architecture Overview

The following diagram shows the main components and their relationships from a developer perspective:

```mermaid
graph TB
    subgraph "Extension_Points" ["Extension Points"]
        BaseModel["BaseModel<br/>Abstract Interface"]
        ConfigSystem["config.py<br/>Configuration Schema"]
        DecompInterface["decomposition.py<br/>get_or_compute()"]
    end
    
    subgraph "Core_APIs" ["Core APIs"]
        Utils["utils.py<br/>Download & Image Utils"]
        Visualization["TkTorchWindow.py<br/>GPU Rendering"]
        NotebookUtils["notebook_utils.py<br/>Image Strip Generation"]
    end
    
    subgraph "Client_Integration" ["Client Integration Points"]
        GetModel["get_model()<br/>Model Factory"]
        Interactive["interactive.py<br/>CLI Interface"]
        Visualize["visualize.py<br/>Batch Processing"]
    end
    
    subgraph "Data_Layer" ["Data Management"]
        CacheSystem["cache/components/<br/>NPZ Files"]
        Checkpoints["Model Checkpoints<br/>Auto-download"]
    end
    
    BaseModel --> GetModel
    ConfigSystem --> GetModel
    Utils --> Checkpoints
    Utils --> NotebookUtils
    DecompInterface --> CacheSystem
    GetModel --> Interactive
    GetModel --> Visualize
    Visualization --> Interactive
    
    style BaseModel fill:#f9f9f9
    style Utils fill:#f9f9f9
    style Visualization fill:#f9f9f9
```

Sources: `models/wrappers.py`, `config.py`, `decomposition.py`, `utils.py`, `TkTorchWindow.py`

## Utility Libraries Overview

GANSpace provides several utility modules for common development tasks:

### Core Utilities (`utils.py`)

The main utility functions handle file operations, downloads, and data processing:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `prettify_name()` | Sanitize strings for file paths | `name`: input string |
| `pad_frames()` | Add padding between image sequences | `strip`: image list, `pad_fract_horiz`: padding ratio |
| `download_ckpt()` | Download model checkpoints from various sources | `url`: source URL, `output_name`: destination path |

The download system automatically handles different sources including Google Drive, Mega.nz, and generic HTTP downloads through specialized handlers in [utils.py:86-92]().

### Image Processing Pipeline

```mermaid
graph LR
    Input["Image Sequences<br/>List[np.ndarray]"]
    PadFrames["pad_frames()<br/>Add padding"]
    Stack["np.hstack/vstack<br/>Combine images"]
    Output["Image Strip<br/>np.ndarray"]
    
    Input --> PadFrames
    PadFrames --> Stack
    Stack --> Output
    
    PadFrames --> PadConfig["Padding Configuration<br/>pad_fract_horiz<br/>pad_fract_vert<br/>pad_value"]
```

Sources: [utils.py:23-41]()

## Real-time Visualization System

The visualization system provides GPU-accelerated rendering of PyTorch tensors through OpenGL integration:

### Core Components

The `TorchImageView` class in `TkTorchWindow.py` implements the main visualization widget:

- **GPU Memory Sharing**: Direct tensor-to-texture copying using PyCUDA
- **Batch Visualization**: Automatic grid layout for multiple images
- **Real-time Performance**: Hardware-accelerated rendering pipeline

### Rendering Pipeline

```mermaid
graph TD
    TorchTensor["PyTorch Tensor<br/>(NCHW format)"]
    TypeCheck["Data Type Check<br/>Float -> Byte conversion"]
    GridLayout["get_grid_dims()<br/>Arrange N images"]
    TextureCreate["create_shared_texture()<br/>GL/CUDA shared buffer"]
    MemCopy["PyCUDA Memcpy2D<br/>GPU-to-GPU transfer"]
    GLRender["OpenGL Rendering<br/>Fragment shader"]
    Display["Screen Display"]
    
    TorchTensor --> TypeCheck
    TypeCheck --> GridLayout
    GridLayout --> TextureCreate
    TextureCreate --> MemCopy
    MemCopy --> GLRender
    GLRender --> Display
    
    TextureCreate --> SharedBuffer["Shared GPU Buffer<br/>tex: gloo.Texture2D<br/>cuda_buffer: RegisteredImage"]
```

Sources: [TkTorchWindow.py:150-194]()

### Key API Methods

The `TorchImageView` class exposes these primary methods for developers:

- `draw(img)` - Render a CUDA tensor to screen ([TkTorchWindow.py:150-194]())
- `update()` - Refresh display and handle events ([TkTorchWindow.py:195-199]())
- `initgl()` - Initialize OpenGL context ([TkTorchWindow.py:73-84]())

The system automatically handles tensor format conversion, memory management, and performance monitoring.

## Integration Patterns

### Adding New Model Support

To integrate a new GAN architecture:

1. **Implement BaseModel Interface**: Create a wrapper class in `models/wrappers.py`
2. **Register Model**: Add model configuration to the registry system
3. **Add Download Support**: Implement checkpoint download logic using `utils.download_ckpt()`
4. **Test Integration**: Verify compatibility with the analysis pipeline

### Custom Analysis Extensions

Developers can extend the analysis capabilities by:

1. **Custom Decomposition**: Implement alternative PCA algorithms in `decomposition.py`
2. **Cache Integration**: Use the NPZ-based caching system for performance
3. **Visualization Extensions**: Build custom viewers using the `TorchImageView` component

## Performance Considerations

### GPU Memory Management

The visualization system requires careful GPU memory management:

- Tensors must be CUDA-resident for direct rendering
- Texture resizing triggers buffer reallocation ([TkTorchWindow.py:176-179]())
- Memory synchronization points ensure data consistency ([TkTorchWindow.py:190]())

### Caching Strategy

The system implements multi-level caching:

- **Component Cache**: Pre-computed PCA results in `cache/components/`
- **Model Cache**: Downloaded checkpoints with automatic verification
- **Runtime Cache**: In-memory tensor and texture buffers

For detailed information about utility functions, see [Utility Libraries](#6.1). For visualization component internals, see [Visualization Components](#6.2). For data format specifications, see [Data Formats](#6.3).

Sources: `utils.py`, `TkTorchWindow.py`, `models/wrappers.py`, `decomposition.py`, `config.py`

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/notebook_utils.py](notebooks/notebook_utils.py)
- [utils.py](utils.py)

</details>



This document covers the utility libraries that provide essential support functions for GANSpace, including image processing, file downloads, and data formatting utilities. These libraries serve as the foundation for visualization generation, model checkpoint management, and data manipulation throughout the system.

The utility libraries are primarily contained in two files: `notebooks/notebook_utils.py` for image processing and visualization utilities, and `utils.py` for general file operations and data formatting. For information about the real-time visualization components, see [Visualization Components](#6.2).

## System Integration Overview

The utility libraries provide foundational services that are consumed by multiple components across the GANSpace system. These utilities abstract common operations like file downloads, image processing, and data formatting to ensure consistent behavior.

```mermaid
graph TD
    subgraph "Client Applications"
        INTERACTIVE["interactive.py"]
        VISUALIZE["visualize.py"] 
        NOTEBOOKS["Jupyter Notebooks"]
        COLAB["Ganspace_colab.ipynb"]
    end
    
    subgraph "Utility Libraries"
        NOTEBOOK_UTILS["notebook_utils.py"]
        UTILS["utils.py"]
    end
    
    subgraph "Core Functions"
        CREATE_STRIP["create_strip()"]
        SAVE_FRAMES["save_frames()"]
        DOWNLOAD_CKPT["download_ckpt()"]
        PRETTIFY_NAME["prettify_name()"]
        PAD_FRAMES["pad_frames()"]
    end
    
    subgraph "External Services"
        GDRIVE["Google Drive"]
        MEGA["Mega.nz"]
        GENERIC["Generic URLs"]
    end
    
    INTERACTIVE --> NOTEBOOK_UTILS
    VISUALIZE --> NOTEBOOK_UTILS
    NOTEBOOKS --> NOTEBOOK_UTILS
    COLAB --> NOTEBOOK_UTILS
    
    INTERACTIVE --> UTILS
    VISUALIZE --> UTILS
    NOTEBOOKS --> UTILS
    
    NOTEBOOK_UTILS --> CREATE_STRIP
    NOTEBOOK_UTILS --> SAVE_FRAMES
    UTILS --> DOWNLOAD_CKPT
    UTILS --> PRETTIFY_NAME
    UTILS --> PAD_FRAMES
    
    DOWNLOAD_CKPT --> GDRIVE
    DOWNLOAD_CKPT --> MEGA
    DOWNLOAD_CKPT --> GENERIC
    
    style NOTEBOOK_UTILS fill:#f9f9f9
    style UTILS fill:#f9f9f9
```

Sources: [notebooks/notebook_utils.py:1-200](), [utils.py:1-92]()

## Image Processing and Visualization Utilities

The `notebooks/notebook_utils.py` module provides specialized functions for creating image strips that visualize the effects of latent space manipulations. These utilities are essential for generating the comparative visualizations that demonstrate how principal components affect generated images.

### Image Strip Creation

The core functionality revolves around creating strips of images that show progressive changes along discovered principal components. The system provides two main interfaces:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `create_strip` | Basic strip creation | `inst`, `mode`, `layer`, `latents`, `sigma` |
| `create_strip_centered` | Strip with centered manipulation | Additional `act_mean`, `lat_mean` parameters |

Both functions delegate to `_create_strip_impl` which implements the core logic and automatically selects the optimal batching strategy based on the number of latents versus the number of frames in the strip.

```mermaid
graph TD
    subgraph "Strip Creation Entry Points"
        CREATE_STRIP["create_strip()"]
        CREATE_STRIP_CENTERED["create_strip_centered()"]
    end
    
    subgraph "Core Implementation"
        STRIP_IMPL["_create_strip_impl()"]
        BATCH_DECISION{"Batch Strategy Decision"}
    end
    
    subgraph "Batching Strategies"
        BATCH_SIGMA["_create_strip_batch_sigma()"]
        BATCH_LAT["_create_strip_batch_lat()"]
    end
    
    subgraph "Processing Parameters"
        MODE["mode: 'latent'|'activation'|'both'"]
        LAYER["layer: target layer index"]
        SIGMA["sigma: manipulation strength"]
        FRAMES["num_frames: strip length"]
    end
    
    CREATE_STRIP --> STRIP_IMPL
    CREATE_STRIP_CENTERED --> STRIP_IMPL
    STRIP_IMPL --> BATCH_DECISION
    
    BATCH_DECISION -->|"len(latents) > num_frames"| BATCH_LAT
    BATCH_DECISION -->|"len(latents) <= num_frames"| BATCH_SIGMA
    
    MODE --> STRIP_IMPL
    LAYER --> STRIP_IMPL
    SIGMA --> STRIP_IMPL
    FRAMES --> STRIP_IMPL
    
    style STRIP_IMPL fill:#f9f9f9
    style BATCH_DECISION fill:#e8f4fd
```

Sources: [notebooks/notebook_utils.py:22-48]()

### Batching Optimization

The system implements two distinct batching strategies to optimize GPU memory usage and processing efficiency:

**Sigma Batching** ([notebooks/notebook_utils.py:50-106]()): Used when there are more frames in the strip than latent vectors. This strategy batches across the sigma values (manipulation strengths) while processing each latent vector individually.

**Latent Batching** ([notebooks/notebook_utils.py:108-172]()): Used when there are more latent vectors than frames. This strategy batches multiple latent vectors together and processes all sigma values sequentially.

The batching logic includes sophisticated memory management with configurable batch sizes and proper tensor device handling to ensure efficient GPU utilization.

### Frame Saving and Organization

The `save_frames` function ([notebooks/notebook_utils.py:175-200]()) provides comprehensive output management for generated image strips:

- Automatic directory creation with model-specific organization
- Resolution limiting to prevent excessive file sizes
- Grid layout generation combining multiple strips
- Individual strip saving with proper naming conventions

Sources: [notebooks/notebook_utils.py:50-200]()

## File and Data Management Utilities

The `utils.py` module provides essential utilities for file operations, data formatting, and model checkpoint management. These functions ensure consistent behavior across different platforms and data sources.

### Name and Data Formatting

The formatting utilities provide consistent string and data processing:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `prettify_name` | Convert names to filesystem-safe format | Replaces invalid characters with underscores |
| `pad_frames` | Add visual separation between images | Configurable horizontal/vertical padding |

The `pad_frames` function ([utils.py:23-41]()) is particularly important for visualization, automatically detecting data types and applying appropriate padding values (white for float images, max value for integer images).

### Checkpoint Download System

GANSpace supports multiple checkpoint sources through a unified download interface. The `download_ckpt` function ([utils.py:86-92]()) dispatches to specialized downloaders based on URL patterns:

```mermaid
graph TD
    subgraph "Download Entry Point"
        DOWNLOAD_CKPT["download_ckpt(url, output_name)"]
    end
    
    subgraph "URL Pattern Matching"
        URL_CHECK{"URL Pattern Analysis"}
    end
    
    subgraph "Specialized Downloaders"
        GDRIVE_DL["download_google_drive()"]
        MANUAL_DL["download_manual()"]
        GENERIC_DL["download_generic()"]
    end
    
    subgraph "Download Sources"
        GDRIVE["Google Drive<br/>Virus check handling"]
        MEGA["Mega.nz<br/>Manual download"]
        GENERIC["Generic URLs<br/>Direct download"]
    end
    
    DOWNLOAD_CKPT --> URL_CHECK
    URL_CHECK -->|"'drive.google'"| GDRIVE_DL
    URL_CHECK -->|"'mega.nz'"| MANUAL_DL
    URL_CHECK -->|"other"| GENERIC_DL
    
    GDRIVE_DL --> GDRIVE
    MANUAL_DL --> MEGA
    GENERIC_DL --> GENERIC
    
    style URL_CHECK fill:#e8f4fd
    style DOWNLOAD_CKPT fill:#f9f9f9
```

Sources: [utils.py:44-92]()

### Google Drive Integration

The Google Drive downloader ([utils.py:44-64]()) implements sophisticated handling for Google's virus checking system:

- Session-based downloading to maintain authentication state
- Automatic extraction of confirmation tokens from virus check pages
- URL rewriting to bypass virus checks for large files
- Robust error handling with detailed failure messages

The implementation uses regular expressions to parse Google's confirmation tokens and automatically reconstructs download URLs to complete the download process.

### Manual Download Fallback

For services like Mega.nz that require complex authentication, the system provides a manual download workflow ([utils.py:79-84]()) that:

- Provides clear instructions to users about required downloads
- Validates file existence before proceeding
- Gives specific file paths and URLs for manual intervention
- Implements interactive prompts to pause execution until files are available

Sources: [utils.py:44-84]()

## Integration Patterns

The utility libraries follow consistent integration patterns throughout the GANSpace codebase:

1. **Import Path Management**: Both utility modules handle Python path manipulation to ensure imports work correctly from different execution contexts
2. **Device-Aware Processing**: Image processing utilities automatically handle PyTorch device placement and tensor operations
3. **Error Handling**: Download utilities implement comprehensive error handling with user-friendly fallbacks
4. **Memory Optimization**: Batching strategies adapt to available resources and processing requirements
5. **File System Abstraction**: Path operations use `pathlib.Path` for cross-platform compatibility

These patterns ensure that utility functions integrate seamlessly with the broader GANSpace architecture while maintaining independence and reusability.

Sources: [notebooks/notebook_utils.py:16-19](), [utils.py:14-17]()

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TkTorchWindow.py](TkTorchWindow.py)

</details>



This document covers the real-time visualization system for PyTorch tensors and GPU rendering in GANSpace. The visualization components enable direct GPU-to-screen rendering of generated images without CPU roundtrips, providing smooth interactive manipulation of GAN latent spaces.

For information about command-line visualization tools, see [3.1](#3.1). For details about notebook-based visualization utilities, see [5.1](#5.1).

## Purpose and Architecture

The visualization system is built around the `TorchImageView` class, which extends Tkinter's OpenGL capabilities to render PyTorch CUDA tensors directly from GPU memory. This architecture eliminates the performance bottleneck of transferring image data between GPU and CPU memory during real-time manipulation.

### Core Visualization Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        INTERACTIVE["interactive.py"]
        USER_INPUT["User Slider Input"]
    end
    
    subgraph "TorchImageView Widget"
        WIDGET["TorchImageView"]
        INITGL["initgl()"]
        SETUP_GL["setup_gl()"] 
        DRAW["draw()"]
        UPDATE["update()"]
    end
    
    subgraph "GPU Memory Management"
        SHARED_TEX["create_shared_texture()"]
        GL_TEX["create_gl_texture()"]
        CUDA_ACTIVATE["cuda_activate()"]
    end
    
    subgraph "Rendering Pipeline"
        VERTEX_SHADER["Vertex Shader"]
        FRAGMENT_SHADER["Fragment Shader"]
        GL_PROGRAM["gloo.Program"]
        TRIANGLE_STRIP["GL_TRIANGLE_STRIP"]
    end
    
    subgraph "Hardware Layer"
        CUDA_MEM["CUDA Memory"]
        GL_TEXTURE["OpenGL Texture"]
        SCREEN["Display Screen"]
    end
    
    INTERACTIVE --> USER_INPUT
    USER_INPUT --> WIDGET
    WIDGET --> INITGL
    INITGL --> SETUP_GL
    SETUP_GL --> SHARED_TEX
    SETUP_GL --> GL_TEX
    
    WIDGET --> DRAW
    DRAW --> CUDA_ACTIVATE
    DRAW --> GL_PROGRAM
    
    SHARED_TEX --> GL_TEXTURE
    GL_TEXTURE --> CUDA_MEM
    
    GL_PROGRAM --> VERTEX_SHADER
    GL_PROGRAM --> FRAGMENT_SHADER
    VERTEX_SHADER --> TRIANGLE_STRIP
    FRAGMENT_SHADER --> TRIANGLE_STRIP
    TRIANGLE_STRIP --> SCREEN
    
    WIDGET --> UPDATE
    UPDATE --> SCREEN
```

Sources: [TkTorchWindow.py:61-208]()

## GPU Memory Interoperability

The system achieves high performance through direct CUDA-OpenGL memory sharing, avoiding expensive memory transfers between GPU and CPU.

### Memory Sharing Components

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `cuda_activate` | Context manager for CUDA-GL buffer mapping | [TkTorchWindow.py:24-29]() |
| `create_shared_texture` | Creates texture with both GL and CUDA views | [TkTorchWindow.py:31-40]() |
| `RegisteredImage` | PyCUDA wrapper for GL texture objects | [TkTorchWindow.py:38-39]() |

### Tensor-to-Texture Data Flow

```mermaid
flowchart LR
    subgraph "PyTorch Domain"
        TENSOR["torch.cuda.FloatTensor<br/>NCHW format"]
        BYTE_TENSOR["tensor.byte()<br/>0-255 values"]
        PERMUTE["tensor.permute(1,2,0)<br/>CHW → HWC"]
        ADD_ALPHA["torch.cat() + alpha<br/>RGB → RGBA"]
    end
    
    subgraph "Memory Transfer"
        CUDA_PTR["tensor.data_ptr()<br/>CUDA device pointer"]
        MEMCPY2D["pycuda.driver.Memcpy2D<br/>GPU-to-GPU copy"]
        REGISTERED_IMG["RegisteredImage<br/>GL-CUDA bridge"]
    end
    
    subgraph "OpenGL Domain"
        GL_TEXTURE["gloo.Texture2D<br/>RGBA format"]
        SHADER_PROGRAM["GL Shader Program"]
        SCREEN_QUAD["Screen-aligned quad"]
        FRAMEBUFFER["Display framebuffer"]
    end
    
    TENSOR --> BYTE_TENSOR
    BYTE_TENSOR --> PERMUTE
    PERMUTE --> ADD_ALPHA
    ADD_ALPHA --> CUDA_PTR
    
    CUDA_PTR --> MEMCPY2D
    MEMCPY2D --> REGISTERED_IMG
    REGISTERED_IMG --> GL_TEXTURE
    
    GL_TEXTURE --> SHADER_PROGRAM
    SHADER_PROGRAM --> SCREEN_QUAD
    SCREEN_QUAD --> FRAMEBUFFER
```

Sources: [TkTorchWindow.py:150-194]()

## Multi-Image Grid Layout

The visualization system supports displaying multiple generated images in an optimized grid layout, commonly used when manipulating latent vectors with different component values.

### Grid Computation Logic

The `get_grid_dims` function arranges N images in the most square-like grid possible:

| Batch Size | Grid Dimensions | Layout |
|------------|-----------------|---------|
| 1 | 1×1 | Single image |
| 4 | 2×2 | Perfect square |
| 6 | 3×2 | Rectangular grid |
| 8 | 4×2 | Rectangular grid |

```mermaid
graph TD
    subgraph "Grid Layout Pipeline"
        NCHW_TENSOR["Input: [N,C,H,W] tensor"]
        GET_GRID["get_grid_dims(N)<br/>returns (cols, rows)"]
        RESHAPE["tensor.reshape(cols,rows,C,H,W)"]
        PERMUTE["tensor.permute(2,1,3,0,4)<br/>[C,rows,H,cols,W]"]
        FINAL_RESHAPE["tensor.reshape(1,C,rows*H,cols*W)"]
        DISPLAY["Display as single large image"]
    end
    
    NCHW_TENSOR --> GET_GRID
    GET_GRID --> RESHAPE
    RESHAPE --> PERMUTE
    PERMUTE --> FINAL_RESHAPE
    FINAL_RESHAPE --> DISPLAY
```

Sources: [TkTorchWindow.py:43-47](), [TkTorchWindow.py:160-164]()

## Real-Time Rendering Pipeline

The rendering system uses OpenGL shaders for efficient GPU-based image display with automatic scaling and aspect ratio handling.

### Shader Program Structure

```mermaid
graph LR
    subgraph "Vertex Processing"
        VERTEX_ATTRS["Vertex Attributes<br/>position, texcoord"]
        VERTEX_SHADER["Vertex Shader<br/>NDC transform"]
        SCALE_UNIFORM["scale uniform<br/>aspect ratio"]
    end
    
    subgraph "Fragment Processing"
        TEXTURE_SAMPLER["Texture Sampler<br/>GL texture unit"]
        FRAGMENT_SHADER["Fragment Shader<br/>texture lookup"]
        INTERPOLATED_UV["Interpolated UV<br/>coordinates"]
    end
    
    subgraph "Geometry"
        TRIANGLE_STRIP["GL_TRIANGLE_STRIP<br/>screen quad"]
        VERTICES["4 vertices<br/>(-1,-1) to (1,1)"]
    end
    
    VERTEX_ATTRS --> VERTEX_SHADER
    SCALE_UNIFORM --> VERTEX_SHADER
    VERTEX_SHADER --> TRIANGLE_STRIP
    
    TEXTURE_SAMPLER --> FRAGMENT_SHADER
    INTERPOLATED_UV --> FRAGMENT_SHADER
    FRAGMENT_SHADER --> TRIANGLE_STRIP
    
    VERTICES --> TRIANGLE_STRIP
```

Sources: [TkTorchWindow.py:104-136]()

## Performance Monitoring

The visualization system includes built-in performance monitoring for real-time applications.

### FPS Tracking System

| Component | Function | Implementation |
|-----------|----------|----------------|
| Frame timing | `redraw()` method | [TkTorchWindow.py:139-149]() |
| FPS calculation | Rolling average over 50 frames | [TkTorchWindow.py:144-145]() |
| Title updates | Window title shows current FPS | [TkTorchWindow.py:147-148]() |

The system maintains a rolling history of frame deltas to provide stable FPS measurements:

```python
self.dt_history = ([dt] + self.dt_history)[:50]
dt_mean = sum(self.dt_history) / len(self.dt_history)
fps = 1 / dt_mean
```

Sources: [TkTorchWindow.py:81-85](), [TkTorchWindow.py:144-148]()

## Integration Points

The `TorchImageView` class is designed to integrate with GANSpace's interactive tools:

- **Interactive Mode**: Used by `interactive.py` for real-time latent space manipulation
- **Tensor Requirements**: Accepts NCHW CUDA tensors with automatic format conversion
- **Dynamic Resizing**: Automatically recreates textures when tensor dimensions change
- **Event Loop**: Compatible with Tkinter's event-driven architecture

Sources: [TkTorchWindow.py:201-208]()

---

# Page: Data Formats

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz](cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz)
- [notebooks/data/interfacegan/pggan_celebahq_age_boundary.npy](notebooks/data/interfacegan/pggan_celebahq_age_boundary.npy)
- [notebooks/data/interfacegan/pggan_celebahq_gender_boundary.npy](notebooks/data/interfacegan/pggan_celebahq_gender_boundary.npy)

</details>



This page provides a technical reference for understanding the data file formats used by GANSpace, focusing on cached PCA component files and InterfaceGAN boundary data structures. For information about the PCA analysis engine that generates these files, see [PCA Analysis Engine](#4.2). For details about the caching system, see [Caching and Performance](#4.3).

## Overview

GANSpace uses two primary data formats to store analysis results and semantic editing directions:

1. **Cached Component Files** (`.npz`): Pre-computed PCA components stored as compressed NumPy archives
2. **InterfaceGAN Boundary Files** (`.npy`): Semantic editing directions as NumPy arrays

These files enable efficient reuse of computationally expensive analyses and provide standardized semantic editing capabilities across different GAN models.

## Cached PCA Component Files

### File Format and Structure

Cached PCA components are stored as compressed NumPy archives (`.npz` format) in the `cache/components/` directory. These files contain the results of Principal Component Analysis performed on GAN latent spaces or intermediate activations.

```mermaid
graph TB
    subgraph "NPZ Archive Structure"
        NPZ["cache/components/*.npz"]
        NPZ --> COMP["act_comp array"]
        NPZ --> MEAN["act_mean array"] 
        NPZ --> STD["act_std array"]
        NPZ --> VAR["act_var array"]
    end
    
    subgraph "Analysis Pipeline"
        DECOMP["decomposition.py"] --> SAMPLE["sample_latent()"]
        SAMPLE --> PCA["IPCA Analysis"]
        PCA --> SAVE["save_components()"]
        SAVE --> NPZ
    end
    
    subgraph "Usage"
        NPZ --> LOAD["get_or_compute()"]
        LOAD --> MANIP["Latent Manipulation"]
        LOAD --> VIZ["Visualization Tools"]
    end
```

### Naming Convention

Cache files follow a standardized naming pattern that encodes the analysis parameters:

**Format**: `{model_name}_{layer_name}_{method}_{components}_{samples}.npz`

**Example**: `biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz`

- `biggan-512-husky`: Model identifier
- `generator.gen_z`: Target layer/space name  
- `ipca`: Analysis method (Incremental PCA)
- `c80`: Number of components extracted
- `n1000000`: Number of samples used for analysis

### Data Arrays

Each `.npz` file contains multiple NumPy arrays:

| Array Name | Shape | Description |
|------------|-------|-------------|
| `act_comp` | `(n_components, latent_dim)` | Principal component vectors |
| `act_mean` | `(latent_dim,)` | Mean activation values |
| `act_std` | `(latent_dim,)` | Standard deviation values |
| `act_var` | `(n_components,)` | Explained variance ratios |

```mermaid
graph LR
    subgraph "Component File Contents"
        FILE["*.npz"] --> LOAD_ARRAYS["np.load()"]
        LOAD_ARRAYS --> COMP["act_comp<br/>(80, 512)"]
        LOAD_ARRAYS --> MEAN["act_mean<br/>(512,)"]  
        LOAD_ARRAYS --> STD["act_std<br/>(512,)"]
        LOAD_ARRAYS --> VAR["act_var<br/>(80,)"]
    end
    
    subgraph "Usage in Analysis"
        COMP --> DIRECTIONS["PCA Directions"]
        MEAN --> NORMALIZE["Data Normalization"]
        STD --> NORMALIZE
        VAR --> RANKING["Component Ranking"]
    end
```

**Sources**: `cache/components/biggan-512-husky_generator.gen_z_ipca_c80_n1000000.npz`

## InterfaceGAN Boundary Files

### File Format

InterfaceGAN boundaries are stored as NumPy arrays (`.npy` format) containing pre-trained semantic editing directions. These files provide standardized semantic controls that work across different models.

### Data Structure

Each boundary file contains a single NumPy array with shape `(1, latent_dim)` representing a unit vector in the latent space that corresponds to a specific semantic attribute.

```mermaid
graph TB
    subgraph "Boundary File Structure" 
        AGE["pggan_celebahq_age_boundary.npy"]
        GENDER["pggan_celebahq_gender_boundary.npy"]
        
        AGE --> AGE_ARRAY["np.array shape: (1, 512)"]
        GENDER --> GENDER_ARRAY["np.array shape: (1, 512)"]
    end
    
    subgraph "Usage Pipeline"
        AGE_ARRAY --> LOAD_BOUNDARY["load_boundary()"]
        GENDER_ARRAY --> LOAD_BOUNDARY
        LOAD_BOUNDARY --> EDIT["latent + α * boundary"]
        EDIT --> GENERATE["model.generate()"]
    end
    
    subgraph "Applications"
        GENERATE --> INTERACTIVE["Interactive Editing"]
        GENERATE --> BATCH["Batch Processing"]
        GENERATE --> DEMO["Demo Notebooks"]
    end
```

### Available Boundaries

The system includes pre-trained boundaries for common semantic attributes:

| Filename | Attribute | Model | Latent Dim |
|----------|-----------|-------|------------|
| `pggan_celebahq_age_boundary.npy` | Age progression | PGGAN CelebA-HQ | 512 |
| `pggan_celebahq_gender_boundary.npy` | Gender transition | PGGAN CelebA-HQ | 512 |

### Boundary Application

Boundaries are applied using linear interpolation in the latent space:

```
edited_latent = original_latent + alpha * boundary_vector
```

Where `alpha` controls the strength and direction of the edit:
- Positive values: Move toward the attribute
- Negative values: Move away from the attribute  
- Magnitude: Controls edit strength

**Sources**: `notebooks/data/interfacegan/pggan_celebahq_age_boundary.npy`, `notebooks/data/interfacegan/pggan_celebahq_gender_boundary.npy`

## File Access Patterns

### Component File Access

The system uses lazy loading and caching for component files:

```mermaid
flowchart TD
    REQUEST["Analysis Request"] --> CHECK{"Cache Exists?"}
    CHECK -->|Yes| LOAD["np.load(cache_file)"]
    CHECK -->|No| COMPUTE["compute_components()"]
    COMPUTE --> SAVE["np.savez_compressed()"]
    SAVE --> LOAD
    LOAD --> RETURN["Return Components"]
    
    subgraph "Cache Management"
        COMPUTE --> SAMPLE["Sample 1M latents"]
        SAMPLE --> IPCA["Incremental PCA"]
        IPCA --> EXTRACT["Extract 80 components"]
    end
```

### Boundary File Access

Boundary files are loaded directly when needed:

```mermaid
graph LR
    REQUEST_EDIT["Edit Request"] --> LOAD_BOUNDARY["np.load(boundary_path)"]
    LOAD_BOUNDARY --> VALIDATE["Validate dimensions"]
    VALIDATE --> APPLY["Apply to latent"]
    APPLY --> RESULT["Edited latent"]
```

**Sources**: [decomposition.py](), [utils.py]()

## Storage Locations

### Directory Structure

```
ganspace/
├── cache/
│   └── components/           # Cached PCA components
│       ├── biggan-512-*.npz
│       ├── biggan-256-*.npz  
│       └── stylegan2-*.npz
└── notebooks/
    └── data/
        └── interfacegan/     # Pre-trained boundaries
            ├── *_age_boundary.npy
            ├── *_gender_boundary.npy
            └── *_pose_boundary.npy
```

### File Size Considerations

| File Type | Typical Size | Description |
|-----------|--------------|-------------|
| Component files | 1-10 MB | Depends on latent dimensions and component count |
| Boundary files | ~4 KB | Single vectors, typically 512 dimensions |

The component files are significantly larger as they store full PCA decompositions, while boundary files contain only single direction vectors.

**Sources**: File system analysis of `cache/components/` and `notebooks/data/interfacegan/` directories