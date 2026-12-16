<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This page provides step-by-step instructions for installing, configuring, and running the Super Mario Bros PPO reinforcement learning system. It covers the essential setup procedures, basic training and testing commands, and Docker deployment options needed to begin using the system effectively.

For detailed information about the system architecture and components, see [Core System Architecture](#3). For comprehensive model performance analysis, see [Models and Performance](#4).

## Prerequisites

The system requires specific software dependencies to function correctly. The following components must be installed before proceeding:

### Hardware Requirements
- NVIDIA GPU with CUDA support (recommended for training)
- Minimum 8GB RAM
- 2GB free disk space for models and outputs

### Software Dependencies
- Python 3.7+
- PyTorch 1.5.1 with CUDA 10.1 support
- OpenCV for video processing
- FFmpeg for video encoding
- X11 libraries for GUI rendering

**Sources:** [README.md:53-83](), [Dockerfile:1-8]()

## Installation Methods

The system supports two primary installation approaches: direct Python installation and Docker containerization.

### Method 1: Direct Installation

```bash
# Install PyTorch with CUDA support
pip install torch==1.5.1+cu101 torchvision==0.6.1+cu101 -f https://download.pytorch.org/whl/torch_stable.html

# Install game environment and utilities
pip install gym-super-mario-bros==7.3.2 opencv-python==4.3.0.36 future==0.18.2 pyglet==1.5.7

# Install system libraries (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install libglib2.0-dev libsm6 libxext6 libxrender-dev freeglut3-dev ffmpeg
```

### Method 2: Docker Installation

```bash
# Clone repository
git clone https://github.com/vietnh1009/Super-mario-bros-PPO-pytorch
cd Super-mario-bros-PPO-pytorch

# Build Docker image
sudo docker build --network=host -t ppo .

# Run Docker container with GPU support
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch --gpus device=0 ppo
```

**Sources:** [README.md:62-78](), [Dockerfile:1-8]()

## Basic Usage Workflow

The system operates through two primary entry points that handle training and evaluation phases:

```mermaid
graph LR
    A["train.py"] --> B["Environment Setup"]
    C["test.py"] --> B
    B --> D["src/env.py"]
    D --> E["Super Mario Bros Game"]
    A --> F["Model Training"]
    F --> G["trained_models/"]
    G --> C
    C --> H["demo/ videos"]
    C --> I["output/ videos"]
```
**Diagram: System Entry Points and Data Flow**

### Training a New Model

The `train.py` script initiates the PPO training process for specific Super Mario Bros levels:

```bash
# Basic training command
python train.py --world 1 --stage 2 --lr 1e-4

# Training for puzzle levels
python train.py --world 4 --stage 4 --lr 7e-5
python train.py --world 7 --stage 4 --lr 1e-5
```

#### Training Parameters

| Parameter | Description | Common Values | Notes |
|-----------|-------------|---------------|-------|
| `--world` | Game world number | 1-8 | Corresponds to Mario world |
| `--stage` | Stage within world | 1-4 | Level difficulty varies |
| `--lr` | Learning rate | 1e-3, 1e-4, 1e-5, 7e-5 | Critical for convergence |

**Sources:** [README.md:57-61]()

### Testing Trained Models

The `test.py` script evaluates pre-trained models and generates demonstration videos:

```bash
# Test specific level
python test.py --world 4 --stage 4

# Test another trained model
python test.py --world 7 --stage 4
```

The testing process loads the corresponding model file `ppo_super_mario_bros_{world}_{stage}` and generates output videos in both `demo/` and `output/` directories.

**Sources:** [README.md:58]()

## Docker Deployment

The Docker environment provides a consistent, reproducible setup with all dependencies pre-configured:

```mermaid
graph TB
    A["Dockerfile"] --> B["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
    B --> C["System Dependencies"]
    C --> D["Python Packages"]
    D --> E["Working Directory"]
    E --> F["Container Ready"]
    
    G["Host System"] --> H["Volume Mount"]
    H --> E
    
    I["train.py / test.py"] --> J["Container Execution"]
    F --> J
```
**Diagram: Docker Container Architecture**

### Docker-Specific Configuration

When using Docker, certain modifications are required due to rendering limitations:

1. **Comment out rendering calls**: The `env.render()` function must be disabled in Docker environments
2. **File locations**: 
   - Training: Comment line in [src/process.py]()
   - Testing: Comment line in [test.py]()

**Important**: Video output will still be generated as MP4 files in the `output/` directory even with rendering disabled.

**Sources:** [README.md:78-79]()

## Verification and Testing

After installation, verify the setup using these procedures:

### 1. Environment Test
```bash
# Test basic imports
python -c "import gym_super_mario_bros; import torch; print('Setup successful')"
```

### 2. Quick Training Test
```bash
# Run short training session (will create model file)
python train.py --world 1 --stage 1 --lr 1e-4
```

### 3. Model Loading Test
```bash
# Test pre-trained model (if available)
python test.py --world 1 --stage 1
```

### Expected Outputs

After successful execution, you should observe:

| Component | Output Location | Description |
|-----------|----------------|-------------|
| Trained Models | `trained_models/` | PPO model files |
| Demo Videos | `demo/` | GIF demonstrations |
| Test Videos | `output/` | MP4 evaluation recordings |

**Sources:** [README.md:11-44]()

## Common Setup Issues and Solutions

### Learning Rate Sensitivity
The system requires careful learning rate tuning for different levels. Level-specific recommendations:

- **Standard levels**: 1e-3, 1e-4, 1e-5
- **Difficult levels** (1-3): 7e-5 after multiple attempts
- **Puzzle levels** (4-4, 7-4): Start with 1e-5

### Docker Rendering Bug
When using Docker, GUI rendering fails. Solution:
1. Comment out `env.render()` calls
2. Rely on MP4 output files for visualization
3. Training continues normally without visual feedback

**Sources:** [README.md:60-61](), [README.md:78-79]()

## Next Steps

After completing the setup:

1. **For training new models**: See [Training Pipeline](#3.1) for detailed PPO configuration
2. **For using pre-trained models**: See [Trained Model Artifacts](#4.1) for available models
3. **For understanding system architecture**: See [Core System Architecture](#3)
4. **For deployment guidance**: See [Docker Environment Setup](#6.1)

The system successfully completes 31 out of 32 Super Mario Bros levels, with comprehensive model artifacts and demonstration videos available for evaluation.

**Sources:** [README.md:7](), [README.md:80-83]()

---

