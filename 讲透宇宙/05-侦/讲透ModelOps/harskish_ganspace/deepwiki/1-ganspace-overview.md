<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 1 GANSpace Overview · fetched 2026-11-28 -->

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

