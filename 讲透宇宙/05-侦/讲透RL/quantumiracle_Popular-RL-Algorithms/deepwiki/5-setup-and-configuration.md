<!-- source: DeepWiki mcp.deepwiki.com · repo quantumiracle/Popular-RL-Algorithms · page 5 Setup and Configuration · fetched 2026-12-07 -->

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [img/drl_book.png](img/drl_book.png)
- [img/pmoe.png](img/pmoe.png)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive guide for setting up the Popular RL Algorithms repository, managing dependencies, and understanding the project structure. It covers environment setup, dependency installation, and configuration management necessary to run the various reinforcement learning algorithms implemented in this codebase.

For detailed dependency information, see [Dependencies and Requirements](#5.1). For information about the codebase organization and model management, see [Project Structure and Model Persistence](#5.2).

## Quick Start Overview

The repository requires a Python environment with deep learning frameworks, reinforcement learning libraries, and scientific computing packages. The setup process involves installing dependencies, configuring environment variables, and understanding the directory structure for training outputs and model persistence.

```mermaid
graph TB
    subgraph "Setup Process"
        ENV["Python Environment<br/>Python 3.6+"]
        DEP["Install Dependencies<br/>requirements.txt"]
        CONFIG["Configure Paths<br/>Model/Log Directories"]
        VERIFY["Verify Installation<br/>Test Imports"]
    end
    
    ENV --> DEP
    DEP --> CONFIG
    CONFIG --> VERIFY
    
    subgraph "Key Components"
        TORCH["torch==1.1.0<br/>torchvision==0.3.0"]
        TF["tensorflow-gpu==2.4.0<br/>tensorboard==1.14.0"]
        GYM["gym==0.10.9<br/>mujoco-py==1.50.1.68"]
        MISC["numpy, scipy<br/>matplotlib"]
    end
    
    DEP --> TORCH
    DEP --> TF
    DEP --> GYM
    DEP --> MISC
```

Sources: [requirements.txt:1-146]()

## Development Environment Setup

### Core Dependencies

The repository requires several categories of dependencies managed through the main requirements file:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| Deep Learning | `tensorflow-gpu==2.4.0`, `torch==1.1.0` | Neural network training |
| RL Environments | `gym==0.10.9`, `mujoco-py==1.50.1.68` | Environment simulation |
| Scientific Computing | `numpy==1.15.4`, `scipy==1.1.0` | Mathematical operations |
| Visualization | `matplotlib==3.0.2`, `tensorboard==1.14.0` | Training monitoring |
| Optimization | `bayesian-optimization==1.0.0` | Hyperparameter tuning |

### Git Configuration

The repository uses specific ignore patterns to exclude training artifacts and temporary files:

```mermaid
graph LR
    subgraph "Excluded Directories"
        RUNS["runs/<br/>Training logs"]
        MODEL["model/<br/>Saved models"]
        TEST["test/<br/>Test files"]
        CACHE["__pycache__/<br/>Python cache"]
    end
    
    subgraph "Excluded Files"
        NPY["*.npy<br/>NumPy arrays"]
        IPYNB[".ipynb_checkpoints<br/>Jupyter checkpoints"]
        TEMP["ramble_sac.md<br/>Temporary docs"]
    end
    
    GIT[".gitignore"] --> RUNS
    GIT --> MODEL
    GIT --> TEST
    GIT --> CACHE
    GIT --> NPY
    GIT --> IPYNB
    GIT --> TEMP
```

Sources: [.gitignore:1-14]()

## Repository Structure Overview

The codebase follows a modular architecture with algorithm implementations, shared infrastructure, and output directories:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        SAC_FILES["sac.py, sac_v2.py<br/>sac_discrete.py"]
        PPO_FILES["ppo_continuous.py<br/>ppo_gae_continuous.py"]
        TD3_FILES["td3.py<br/>ddpg.py"]
        OTHER_ALGOS["ac.py, dqn.py<br/>qmix.py"]
    end
    
    subgraph "Shared Infrastructure"
        COMMON["common/<br/>Neural networks, buffers"]
        ENV_FILES["reacher.py<br/>Custom environments"]
        REQUIREMENTS["requirements.txt<br/>Dependencies"]
    end
    
    subgraph "Output Directories"
        RUNS_DIR["runs/<br/>TensorBoard logs"]
        MODEL_DIR["model/<br/>Saved checkpoints"]
        TEST_DIR["test/<br/>Experimental code"]
    end
    
    subgraph "Advanced Features"
        RECURRENT["*_lstm.py, *_gru.py<br/>Sequence models"]
        MULTIPROC["*_multiprocess.py<br/>Parallel training"]
        RESEARCH["pmoe_*.py, sdt_*.py<br/>Research extensions"]
    end
    
    SAC_FILES -.-> COMMON
    PPO_FILES -.-> COMMON
    TD3_FILES -.-> COMMON
    OTHER_ALGOS -.-> COMMON
    
    COMMON --> ENV_FILES
    REQUIREMENTS --> COMMON
    
    SAC_FILES --> RUNS_DIR
    PPO_FILES --> MODEL_DIR
    TD3_FILES --> TEST_DIR
```

Sources: [.gitignore:1-14](), [requirements.txt:1-146]()

## Configuration Management

### Environment Variables

The repository relies on standard paths for model persistence and logging outputs. Key directories are automatically created during training:

- `runs/` - TensorBoard logs and training metrics
- `model/` - Saved model checkpoints and parameters  
- `test/` - Experimental and development code

### Dependency Conflicts

Several packages in the requirements may have version conflicts in modern environments:

```mermaid
graph TB
    subgraph "Potential Conflicts"
        TF_OLD["tensorflow-gpu==2.4.0<br/>Older TF version"]
        TORCH_OLD["torch==1.1.0<br/>Older PyTorch"]
        NUMPY_OLD["numpy==1.15.4<br/>Version constraints"]
        PILLOW["Pillow==8.2.0<br/>Security updates needed"]
    end
    
    subgraph "Resolution Strategy"
        CONDA["Use conda environments<br/>for isolation"]
        DOCKER["Docker containers<br/>for reproducibility"]
        VIRTUAL["Virtual environments<br/>with pip"]
    end
    
    TF_OLD --> CONDA
    TORCH_OLD --> DOCKER
    NUMPY_OLD --> VIRTUAL
    PILLOW --> CONDA
```

### Hardware Requirements

The setup accommodates various hardware configurations through optional dependencies:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| GPU | NVIDIA with CUDA | `tensorflow-gpu`, `torch` acceleration |
| CPU | Multi-core recommended | `*_multiprocess.py` implementations |
| RAM | 8GB+ recommended | Large replay buffers, batch processing |
| Storage | 10GB+ free | Model checkpoints, training logs |

Sources: [requirements.txt:127](), [requirements.txt:134-135]()

## Installation Verification

After dependency installation, verify the setup by testing key imports:

```python
# Core RL frameworks
import torch
import tensorflow as tf
import gym

# Scientific computing
import numpy as np
import scipy

# Visualization
import matplotlib.pyplot as plt
import tensorboard

# Environment simulation  
import mujoco_py
import pybullet
```

Check for GPU availability:
- TensorFlow: `tf.config.list_physical_devices('GPU')`
- PyTorch: `torch.cuda.is_available()`

## Common Setup Issues

### MuJoCo Configuration
The `mujoco-py==1.50.1.68` dependency requires MuJoCo physics engine installation and license configuration. Environment variables must be set for the MuJoCo installation path.

### OpenAI Baselines Integration
The repository includes OpenAI Baselines as a Git dependency, which may require manual installation if the automated process fails.

### Multi-GPU Setup
For multi-GPU training using files like `sac_v2_multiprocess_multi_gpu.py`, ensure proper CUDA device configuration and memory allocation.

Sources: [requirements.txt:8](), [requirements.txt:70](), [.gitignore:4-6]()

---

For detailed dependency analysis and version compatibility, see [Dependencies and Requirements](#5.1).

For information about directory structure, model saving patterns, and development workflow, see [Project Structure and Model Persistence](#5.2).

---

