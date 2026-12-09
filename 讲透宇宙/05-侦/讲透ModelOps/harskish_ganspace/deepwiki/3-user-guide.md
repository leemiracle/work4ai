<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 3 User Guide · fetched 2026-11-28 -->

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

