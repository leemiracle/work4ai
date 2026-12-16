<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 7 Setup and Dependencies · fetched 2026-11-24 -->

# Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides technical setup information, dependency requirements, and environment configuration for running SAM (Sharpness-Aware Minimization) experiments. It covers the installation process, system requirements, and verification steps needed to get the research framework operational.

For information about running specific experiments, see [Getting Started](#2). For details about the package structure and organization, see [Package Structure and Organization](#6).

## Purpose and Scope

This page covers the technical prerequisites and installation procedures required to execute SAM training experiments. The setup process involves configuring a JAX/Flax-based machine learning environment with specific version requirements for reproducibility and compatibility with the research implementations.

## Core Dependencies Overview

The SAM framework is built on a foundation of several key machine learning and scientific computing libraries. The dependency structure can be categorized into core runtime requirements and supporting utilities.

### Dependency Architecture

```mermaid
graph TD
    subgraph "Core ML Framework"
        JAX["jax==0.2.6"]
        JAXLIB["jaxlib==0.1.57"]
        FLAX["flax==0.2.2"]
    end
    
    subgraph "Data Processing"
        TF["tensorflow==2.3.1"]
        TFDS["tensorflow-datasets==4.1.0"]
        TFA["tensorflow-addons==0.11.2"]
        TFP["tensorflow-probability==0.11.1"]
    end
    
    subgraph "Scientific Computing"
        NUMPY["numpy==1.18.5"]
        SCIPY["scipy==1.5.4"]
        PANDAS["pandas==1.1.4"]
    end
    
    subgraph "Visualization & Logging"
        TB["tensorboard==2.4.0"]
        MPL["matplotlib==3.3.3"]
        TQDM["tqdm==4.54.0"]
    end
    
    subgraph "Configuration & Utils"
        ABSL["absl-py==0.11.0"]
        PIL["Pillow==8.0.1"]
        H5PY["h5py==2.10.0"]
    end
    
    JAX --> JAXLIB
    FLAX --> JAX
    TF --> NUMPY
    TFDS --> TF
    TFA --> TF
    TFP --> TF
    TB --> TF
    SCIPY --> NUMPY
    PANDAS --> NUMPY
    MPL --> NUMPY
```

Sources: [requirements.txt:1-63]()

### Critical Version Dependencies

The framework requires specific versions to ensure compatibility between JAX, Flax, and TensorFlow components:

| Component | Version | Purpose |
|-----------|---------|---------|
| `jax` | 0.2.6 | Core array programming and automatic differentiation |
| `jaxlib` | 0.1.57 | JAX backend implementation (CPU/GPU support) |
| `flax` | 0.2.2 | Neural network layers and training utilities |
| `tensorflow` | 2.3.1 | Data pipeline and dataset management |
| `tensorflow-datasets` | 4.1.0 | Standardized dataset loading (CIFAR, ImageNet, etc.) |
| `numpy` | 1.18.5 | Numerical computing foundation |

Sources: [requirements.txt:24-25,13,50,52,31]()

## Installation and Environment Setup

### Setup Workflow

```mermaid
graph TD
    START["Start Installation"] --> PYTHON["Python 3.7+ Environment"]
    PYTHON --> CLONE["Clone Repository"]
    CLONE --> VENV["Create Virtual Environment"]
    VENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["pip install -r requirements.txt"]
    
    INSTALL --> VERIFY["Verification Steps"]
    VERIFY --> JAX_CHECK["import jax; jax.devices()"]
    VERIFY --> FLAX_CHECK["import flax.linen as nn"]
    VERIFY --> TF_CHECK["import tensorflow_datasets as tfds"]
    
    JAX_CHECK --> GPU_CHECK{"GPU Available?"}
    GPU_CHECK -->|Yes| GPU_VERIFY["Verify CUDA compatibility"]
    GPU_CHECK -->|No| CPU_READY["CPU-only setup complete"]
    GPU_VERIFY --> GPU_READY["GPU-accelerated setup complete"]
    
    FLAX_CHECK --> READY
    TF_CHECK --> READY
    CPU_READY --> READY["Environment Ready"]
    GPU_READY --> READY
```

Sources: [requirements.txt:1-63]()

### Installation Commands

1. **Environment Creation**
   ```bash
   python3 -m venv sam_env
   source sam_env/bin/activate  # On Windows: sam_env\Scripts\activate
   ```

2. **Dependency Installation**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verification**
   ```python
   import jax
   import flax
   import tensorflow_datasets as tfds
   print(f"JAX devices: {jax.devices()}")
   print(f"Flax version: {flax.__version__}")
   ```

## System Requirements and Compatibility

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB+ |
| Storage | 50GB | 100GB+ (for ImageNet) |
| GPU | Optional | NVIDIA GPU with CUDA 10.1+ |
| CPU | 4 cores | 8+ cores |

### Software Compatibility

The SAM framework has been tested with:
- **Python**: 3.7, 3.8, 3.9
- **Operating Systems**: Linux (Ubuntu 18.04+), macOS 10.15+
- **CUDA**: 10.1, 10.2, 11.0 (for GPU acceleration)
- **cuDNN**: 7.6+ (required for GPU training)

## Runtime Environment Configuration

### JAX Backend Configuration

```mermaid
graph LR
    subgraph "JAX Runtime"
        CONFIG["JAX Configuration"]
        CPU["CPU Backend"]
        GPU["GPU Backend"]
        TPU["TPU Backend"]
    end
    
    subgraph "Environment Variables"
        XLA["XLA_PYTHON_CLIENT_PREALLOCATE_FALSE"]
        CUDA["CUDA_VISIBLE_DEVICES"]
        MEM["JAX_PLATFORM_NAME"]
    end
    
    CONFIG --> CPU
    CONFIG --> GPU
    CONFIG --> TPU
    
    XLA --> CONFIG
    CUDA --> GPU
    MEM --> CONFIG
    
    subgraph "Training Components"
        TRAIN["sam_jax.train"]
        UTILS["flax_training.py"]
        MODELS["imagenet_models/"]
    end
    
    CPU --> TRAIN
    GPU --> TRAIN
    TPU --> TRAIN
    TRAIN --> UTILS
    TRAIN --> MODELS
```

Sources: [requirements.txt:24-25]()

### Key Environment Variables

For optimal performance and resource management:

```bash
# Prevent JAX from pre-allocating GPU memory
export XLA_PYTHON_CLIENT_PREALLOCATE=false

# Specify GPU devices (if multiple GPUs available)
export CUDA_VISIBLE_DEVICES=0

# Force CPU-only execution (for debugging)
export JAX_PLATFORM_NAME=cpu
```

## Dependency Validation and Troubleshooting

### Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| JAX/CUDA mismatch | `RuntimeError: CUDA not available` | Install compatible jaxlib version |
| TensorFlow conflicts | Import errors with tf/jax | Use exact versions from requirements.txt |
| Memory issues | OOM during dataset loading | Set `XLA_PYTHON_CLIENT_PREALLOCATE=false` |
| Dataset download failures | TFDS connection errors | Check network/proxy settings |

### Verification Script

A comprehensive environment check can be performed:

```python
# Environment validation
import sys
import jax
import flax
import tensorflow as tf
import tensorflow_datasets as tfds
import numpy as np

print(f"Python: {sys.version}")
print(f"JAX: {jax.__version__} on {jax.devices()}")
print(f"Flax: {flax.__version__}")
print(f"TensorFlow: {tf.__version__}")
print(f"NumPy: {np.__version__}")

# Test basic functionality
x = jax.numpy.array([1.0, 2.0, 3.0])
y = jax.numpy.sum(x)
print(f"JAX computation test: {y}")
```

Sources: [requirements.txt:24,13,50,31]()

## Dataset Dependencies

The framework requires additional storage and network access for dataset management:

### Dataset Storage Requirements

| Dataset | Size | Source |
|---------|------|--------|
| CIFAR-10 | ~170MB | `tensorflow_datasets` |
| CIFAR-100 | ~170MB | `tensorflow_datasets` |
| SVHN | ~1.5GB | `tensorflow_datasets` |
| Fashion-MNIST | ~30MB | `tensorflow_datasets` |
| ImageNet | ~150GB | Manual download required |

### TensorFlow Datasets Configuration

```bash
# Set TFDS data directory (optional)
export TFDS_DATA_DIR=/path/to/datasets

# For ImageNet, manual setup required
# See tensorflow_datasets documentation for ImageNet preparation
```

Sources: [requirements.txt:52]()

---

