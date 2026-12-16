<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Contra-PPO-pytorch · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This page provides the essential steps to set up and run the Contra-PPO-pytorch system for the first time. It covers Docker environment setup, basic training commands, and initial testing procedures. For detailed environment configuration, see [Environment Setup](#2.1). For comprehensive usage instructions, see [Usage Guide](#4).

## Prerequisites

Before getting started, ensure you have the following installed on your system:

- Docker with NVIDIA container runtime support (for GPU acceleration)
- Git (to clone the repository)
- NVIDIA GPU drivers (for CUDA support)

The system is designed to run entirely within Docker containers to ensure consistent environments across different hardware configurations.

## System Overview

The getting started process involves three main phases: environment setup, training execution, and model evaluation. The following diagram illustrates the basic workflow:

#### Getting Started Workflow
```mermaid
graph TD
    CLONE["git clone repository"]
    BUILD["docker build -t ppo ."]
    RUN["docker run with GPU support"]
    TRAIN["python train.py --level 1"]
    TEST["python test.py --level 1"]
    OUTPUT["View output videos"]
    
    CLONE --> BUILD
    BUILD --> RUN
    RUN --> TRAIN
    TRAIN --> TEST
    TEST --> OUTPUT
    
    TRAIN --> MODELS["trained_models/"]
    TEST --> VIDEOS["output/"]
```

Sources: [README.md:19-43](), [Dockerfile:1-8]()

## Docker Environment Setup

The system uses Docker for consistent deployment across different environments. The Docker configuration includes PyTorch with CUDA support, OpenCV, and other required dependencies.

#### Docker Build and Run Process
```mermaid
graph LR
    BASE["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
    DEPS["System Dependencies<br/>libglib2.0-dev, libsm6, libxext6<br/>libxrender-dev, freeglut3-dev, ffmpeg"]
    PYTHON["Python Packages<br/>opencv-python==4.3.0.36<br/>future==0.18.2<br/>pyglet==1.5.7"]
    WORKSPACE["/Contra-PPO-pytorch"]
    
    BASE --> DEPS
    DEPS --> PYTHON
    PYTHON --> WORKSPACE
```

Sources: [Dockerfile:1-8]()

### Build Docker Image

1. Clone the repository:
```bash
git clone https://github.com/vietnh1009/Contra-PPO-pytorch
cd Contra-PPO-pytorch
```

2. Build the Docker image:
```bash
sudo docker build --network=host -t ppo .
```

### Run Docker Container

Execute the Docker container with GPU support:
```bash
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo
```

This command mounts the current directory and enables GPU access for training acceleration.

Sources: [README.md:32-40]()

## First Training Run

Once inside the Docker container, initiate training with the basic command structure. The training script `train.py` accepts various parameters to configure the learning process.

### Basic Training Command

```bash
python train.py --level 1 --lr 1e-4
```

This command starts training on Contra level 1 with a learning rate of 1e-4. The training process will:
- Initialize the PPO neural network model
- Create multiple parallel game environments  
- Begin collecting experience and updating the model
- Save checkpoints periodically in `trained_models/`

### Key Training Components

The training process involves several key files and classes:

| Component | File | Purpose |
|-----------|------|---------|
| Main training loop | `train.py` | Orchestrates the entire training process |
| PPO model | `src/model.py` | Defines the actor-critic neural network |
| Environment wrapper | `src/env.py` | Handles game environment setup and processing |
| Multi-environment coordinator | `src/model.py` | Manages parallel environment execution |

Sources: [README.md:23]()

## First Test Run

After training has produced model checkpoints, test the trained agent's performance using the test script.

### Basic Test Command

```bash
python test.py --level 1
```

This command will:
- Load the trained model from `trained_models/ppo_contra_level1`
- Run the agent in the game environment
- Generate performance videos in the `output/` directory

### Test Process Flow

```mermaid
graph TD
    LOAD["Load trained model<br/>from trained_models/"]
    INIT["Initialize test environment<br/>src/env.py"]
    PROCESS["Run test process<br/>src/process.py"]
    RECORD["Record gameplay video<br/>Monitor wrapper"]
    SAVE["Save output video<br/>output/video_1.mp4"]
    
    LOAD --> INIT
    INIT --> PROCESS
    PROCESS --> RECORD
    RECORD --> SAVE
```

Sources: [README.md:24]()

## Expected Outputs

### Training Artifacts

During training, the system generates several types of outputs:

| Artifact Type | Location | Description |
|---------------|----------|-------------|
| Model checkpoints | `trained_models/ppo_contra_level1` | Saved neural network weights and training state |
| TensorBoard logs | Generated during training | Training metrics and performance curves |
| Console output | Terminal | Real-time training progress and statistics |

### Test Artifacts

Testing produces visual outputs to evaluate agent performance:

| Artifact Type | Location | Description |
|---------------|----------|-------------|
| Performance videos | `output/video_1.mp4` | Recorded gameplay showing agent behavior |
| Test statistics | Console output | Performance metrics and scores |

Sources: [README.md:10-12]()

## Common Issues and Solutions

### Docker Rendering Bug

When using Docker, there is a known rendering issue that affects visualization:

**Problem**: The `env.render()` function causes issues in Docker environments.

**Solution**: Comment out the `env.render()` line in the following files:
- [src/process.py]() for training
- [test.py]() for testing

This prevents window pop-ups but does not affect the core training or testing functionality. Video output files will still be generated correctly.

**Note**: This only affects real-time visualization; all other functionality remains intact.

Sources: [README.md:42-43]()

## Next Steps

After successfully completing the getting started process:

1. **Environment Configuration**: For advanced Docker setup and GPU optimization, see [Environment Setup](#2.1)
2. **Training Customization**: For detailed training parameters and hyperparameter tuning, see [Training an Agent](#4.1)
3. **Model Architecture**: To understand the PPO implementation details, see [PPO Neural Network Model](#3.1)
4. **Performance Analysis**: For interpreting training results and videos, see [Performance Videos](#5.2)

The basic setup provides a foundation for exploring the full capabilities of the PPO training system for Contra NES gameplay.

---

