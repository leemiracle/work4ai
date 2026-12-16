# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/video-1.gif](demo/video-1.gif)

</details>



This document provides an overview of the Contra-PPO-pytorch repository, a reinforcement learning system that implements Proximal Policy Optimization (PPO) to train AI agents to play the Contra NES game. The system uses PyTorch for deep learning, OpenAI Gym's retro library for game environment integration, and multiprocessing for parallel training acceleration.

For detailed setup instructions, see [Environment Setup](#2.1). For training and testing procedures, see [Training an Agent](#4.1) and [Testing a Trained Model](#4.2).

## System Purpose

The Contra-PPO-pytorch system serves as a complete reinforcement learning pipeline for training autonomous game-playing agents. It implements the PPO algorithm, which was developed by OpenAI and used to train OpenAI Five, the first AI to defeat world champions in competitive esports.

The system transforms raw game frames from the Contra NES environment into processed observations suitable for neural network training, implements custom reward shaping to guide agent behavior, and provides comprehensive evaluation and visualization capabilities.

**Sources:** [README.md:1-43]()

## High-Level System Architecture

The system follows a modular architecture with distinct components for training, testing, environment management, and model persistence:

### Main System Components

```mermaid
graph TB
    subgraph "Entry Points"
        TRAIN["train.py"]
        TEST["test.py"]
    end
    
    subgraph "Core ML Components"
        MODEL["src/model.py"]
        ENV["src/env.py"]
        PROCESS["src/process.py"]
    end
    
    subgraph "Environment Integration"
        RETRO["retro.make('Contra-Nes')"]
        WRAPPERS["Environment Wrappers"]
        MULTIENV["MultipleEnvironments"]
    end
    
    subgraph "Artifacts"
        TRAINED["trained_models/"]
        OUTPUT["output/"]
        VIDEOS["MP4 Files"]
    end
    
    subgraph "Infrastructure"
        DOCKER["Dockerfile"]
        PYTORCH["PyTorch + CUDA"]
    end
    
    TRAIN --> MODEL
    TRAIN --> ENV
    TRAIN --> MULTIENV
    TEST --> MODEL
    TEST --> PROCESS
    
    MODEL --> TRAINED
    ENV --> RETRO
    ENV --> WRAPPERS
    MULTIENV --> ENV
    
    PROCESS --> OUTPUT
    PROCESS --> VIDEOS
    
    DOCKER --> PYTORCH
    PYTORCH --> TRAIN
    PYTORCH --> TEST
```

**Sources:** [README.md:19-43]()

## Core Component Mapping

This diagram maps the system's functional components to their corresponding code entities:

### Code Entity Architecture

```mermaid
graph LR
    subgraph "Training Pipeline"
        TRAIN_PY["train.py"]
        PPO_MODEL["PPOModel class"]
        MULTIPLE_ENV["MultipleEnvironments class"]
    end
    
    subgraph "Environment Processing"
        ENV_PY["src/env.py"]
        CUSTOM_REWARD["CustomReward wrapper"]
        CUSTOM_SKIP["CustomSkipFrame wrapper"]
        MONITOR["Monitor wrapper"]
    end
    
    subgraph "Neural Network"
        MODEL_PY["src/model.py"]
        CONV_LAYERS["Conv2d layers"]
        ACTOR_HEAD["actor head"]
        CRITIC_HEAD["critic head"]
    end
    
    subgraph "Evaluation"
        TEST_PY["test.py"]
        PROCESS_PY["src/process.py"]
        EVAL_PROCESS["evaluation process"]
    end
    
    TRAIN_PY --> PPO_MODEL
    TRAIN_PY --> MULTIPLE_ENV
    MULTIPLE_ENV --> ENV_PY
    
    ENV_PY --> CUSTOM_REWARD
    ENV_PY --> CUSTOM_SKIP
    ENV_PY --> MONITOR
    
    PPO_MODEL --> MODEL_PY
    MODEL_PY --> CONV_LAYERS
    MODEL_PY --> ACTOR_HEAD
    MODEL_PY --> CRITIC_HEAD
    
    TEST_PY --> PROCESS_PY
    PROCESS_PY --> EVAL_PROCESS
```

**Sources:** [README.md:23-24]()

## Training and Testing Workflow

The system provides two primary execution modes with distinct workflows:

### Execution Flow

```mermaid
graph TD
    subgraph "Training Mode"
        TRAIN_CMD["python train.py --level 1 --lr 1e-4"]
        PARALLEL_ENVS["Multiple parallel environments"]
        EXPERIENCE_COLLECTION["Experience collection"]
        PPO_UPDATE["PPO model updates"]
        CHECKPOINT_SAVE["Model checkpointing"]
    end
    
    subgraph "Testing Mode"
        TEST_CMD["python test.py --level 1"]
        LOAD_MODEL["Load trained model"]
        SINGLE_ENV["Single environment"]
        RECORD_VIDEO["Record gameplay"]
        SAVE_MP4["Save output MP4"]
    end
    
    subgraph "Concurrent Evaluation"
        EVAL_PROCESS["src/process.py evaluation"]
        PERFORMANCE_MONITOR["Performance monitoring"]
        VIDEO_OUTPUT["Video generation"]
    end
    
    TRAIN_CMD --> PARALLEL_ENVS
    PARALLEL_ENVS --> EXPERIENCE_COLLECTION
    EXPERIENCE_COLLECTION --> PPO_UPDATE
    PPO_UPDATE --> CHECKPOINT_SAVE
    PPO_UPDATE --> EVAL_PROCESS
    
    TEST_CMD --> LOAD_MODEL
    LOAD_MODEL --> SINGLE_ENV
    SINGLE_ENV --> RECORD_VIDEO
    RECORD_VIDEO --> SAVE_MP4
    
    EVAL_PROCESS --> PERFORMANCE_MONITOR
    PERFORMANCE_MONITOR --> VIDEO_OUTPUT
```

**Sources:** [README.md:23-24]()

## Key System Features

The Contra-PPO-pytorch system implements several advanced features for efficient reinforcement learning:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Parallel Training** | `MultipleEnvironments` class | Accelerates data collection by running multiple game instances simultaneously |
| **Custom Reward Shaping** | `CustomReward` wrapper | Provides domain-specific rewards beyond raw game score |
| **Frame Processing** | `CustomSkipFrame` wrapper | Stacks frames and converts to grayscale for neural network input |
| **Concurrent Evaluation** | `src/process.py` | Monitors training progress with real-time performance assessment |
| **Video Recording** | `Monitor` wrapper | Captures gameplay videos for visualization and analysis |
| **Docker Integration** | `Dockerfile` | Ensures reproducible environments with GPU support |

### Environment Processing Pipeline

```mermaid
graph LR
    subgraph "Raw Input"
        RETRO_ENV["retro.make('Contra-Nes')"]
        RAW_FRAMES["Raw game frames"]
    end
    
    subgraph "Wrapper Chain"
        MONITOR_WRAP["Monitor wrapper"]
        REWARD_WRAP["CustomReward wrapper"]
        SKIP_WRAP["CustomSkipFrame wrapper"]
    end
    
    subgraph "Processed Output"
        GRAY_FRAMES["84x84 grayscale"]
        STACKED_FRAMES["4-frame stack"]
        TENSOR_INPUT["torch.Tensor input"]
    end
    
    RETRO_ENV --> RAW_FRAMES
    RAW_FRAMES --> MONITOR_WRAP
    MONITOR_WRAP --> REWARD_WRAP
    REWARD_WRAP --> SKIP_WRAP
    SKIP_WRAP --> GRAY_FRAMES
    GRAY_FRAMES --> STACKED_FRAMES
    STACKED_FRAMES --> TENSOR_INPUT
```

**Sources:** [README.md:1-43]()

## Docker Integration

The system provides containerized deployment for consistent execution across different hardware configurations:

### Docker Workflow

```mermaid
graph TB
    subgraph "Docker Setup"
        DOCKERFILE["Dockerfile"]
        BASE_IMAGE["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
        DEPENDENCIES["OpenCV, FFmpeg, OpenGL"]
    end
    
    subgraph "Container Execution"
        BUILD_CMD["docker build -t ppo ."]
        RUN_CMD["docker run --runtime=nvidia --gpus device=0"]
        VOLUME_MOUNT["--volume PWD:/Contra-PPO-pytorch"]
    end
    
    subgraph "Runtime Environment"
        CUDA_SUPPORT["NVIDIA GPU support"]
        TRAIN_EXEC["python train.py execution"]
        TEST_EXEC["python test.py execution"]
    end
    
    DOCKERFILE --> BASE_IMAGE
    BASE_IMAGE --> DEPENDENCIES
    DEPENDENCIES --> BUILD_CMD
    BUILD_CMD --> RUN_CMD
    RUN_CMD --> VOLUME_MOUNT
    VOLUME_MOUNT --> CUDA_SUPPORT
    CUDA_SUPPORT --> TRAIN_EXEC
    CUDA_SUPPORT --> TEST_EXEC
```

**Sources:** [README.md:26-43]()

The system architecture ensures separation of concerns between environment management, neural network training, and evaluation, while providing robust infrastructure for reproducible reinforcement learning experiments.

---

# Page: Getting Started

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

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This page provides detailed instructions for setting up the development environment required to run the Contra-PPO-pytorch system. The setup process uses Docker to ensure consistent environments across different hardware configurations, with specific support for GPU acceleration and multimedia processing capabilities required for reinforcement learning training.

For information about running training and testing commands once the environment is set up, see [Quick Start Guide](#2.2).

## System Requirements

The Contra-PPO-pytorch system requires a Docker-based environment with the following specifications:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Base Image | `pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel` | PyTorch ML framework with CUDA support |
| GPU Support | NVIDIA GPU with CUDA 10.1 compatibility | Accelerated neural network training |
| System Libraries | OpenGL, FFmpeg, OpenCV dependencies | Game rendering and video processing |
| Python Packages | OpenCV, pyglet, future | Computer vision and game environment |

## Docker Environment Architecture

The environment setup follows a containerized architecture that isolates all dependencies and provides consistent execution across different host systems:

### Container Structure
```mermaid
graph TB
    subgraph "Host System"
        HOST_GPU["NVIDIA GPU Driver"]
        HOST_DOCKER["Docker Runtime"]
        HOST_REPO["Repository Clone"]
    end
    
    subgraph "Docker Container"
        BASE_IMAGE["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
        SYS_DEPS["System Dependencies"]
        PYTHON_DEPS["Python Dependencies"]
        WORKSPACE["/Contra-PPO-pytorch"]
    end
    
    subgraph "System Dependencies"
        GLIB["libglib2.0-dev"]
        X11["libsm6 libxext6 libxrender-dev"]
        OPENGL["freeglut3-dev"]
        FFMPEG["ffmpeg"]
    end
    
    subgraph "Python Dependencies"
        OPENCV["opencv-python==4.3.0.36"]
        FUTURE["future==0.18.2"]
        PYGLET["pyglet==1.5.7"]
    end
    
    HOST_DOCKER --> BASE_IMAGE
    HOST_GPU --> BASE_IMAGE
    HOST_REPO --> WORKSPACE
    
    BASE_IMAGE --> SYS_DEPS
    BASE_IMAGE --> PYTHON_DEPS
    
    SYS_DEPS --> GLIB
    SYS_DEPS --> X11
    SYS_DEPS --> OPENGL
    SYS_DEPS --> FFMPEG
    
    PYTHON_DEPS --> OPENCV
    PYTHON_DEPS --> FUTURE
    PYTHON_DEPS --> PYGLET
```

Sources: [Dockerfile:1-8](), [README.md:26-43]()

## Setup Process

### Docker Image Build

The environment is built using the provided Dockerfile which installs all necessary dependencies in the correct order:

### Build Command Structure
```mermaid
graph LR
    subgraph "Build Process"
        CLONE["Repository Clone"]
        BUILD_CMD["docker build"]
        BUILD_ARGS["--network=host -t ppo ."]
        IMAGE_READY["ppo Docker Image"]
    end
    
    subgraph "Build Steps"
        PULL_BASE["Pull pytorch/pytorch base"]
        INSTALL_SYS["Install system packages"]
        INSTALL_PY["Install Python packages"]
        SET_WORKDIR["Set /Contra-PPO-pytorch"]
    end
    
    CLONE --> BUILD_CMD
    BUILD_CMD --> BUILD_ARGS
    BUILD_ARGS --> IMAGE_READY
    
    BUILD_CMD --> PULL_BASE
    PULL_BASE --> INSTALL_SYS
    INSTALL_SYS --> INSTALL_PY
    INSTALL_PY --> SET_WORKDIR
    SET_WORKDIR --> IMAGE_READY
```

Sources: [README.md:32-34](), [Dockerfile:1-8]()

**Build Command:**
```bash
sudo docker build --network=host -t ppo .
```

### Container Runtime Configuration

The system requires specific runtime configurations to enable GPU access and volume mounting:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--runtime` | `nvidia` | Enable NVIDIA GPU runtime |
| `--gpus` | `device=0` | Specify GPU device |
| `--volume` | `$PWD/../Contra-PPO-pytorch:/Contra-PPO-pytorch` | Mount source code |
| `--rm` | - | Remove container after exit |
| `-it` | - | Interactive terminal mode |

**Run Command:**
```bash
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo
```

## Dependencies and Libraries

### System-Level Dependencies

The environment installs several system libraries required for game rendering and multimedia processing:

```mermaid
graph TB
    subgraph "Graphics and Display"
        GLIB["libglib2.0-dev<br/>Core system libraries"]
        X11_LIBS["libsm6 libxext6 libxrender-dev<br/>X11 windowing system"]
        OPENGL["freeglut3-dev<br/>OpenGL rendering"]
    end
    
    subgraph "Media Processing"
        FFMPEG["ffmpeg<br/>Video encoding/decoding"]
    end
    
    subgraph "Game Environment"
        RETRO_SUPPORT["Retro game emulation"]
        RENDER_SUPPORT["Frame rendering"]
    end
    
    GLIB --> RETRO_SUPPORT
    X11_LIBS --> RENDER_SUPPORT
    OPENGL --> RENDER_SUPPORT
    FFMPEG --> RENDER_SUPPORT
```

Sources: [Dockerfile:4]()

### Python Package Dependencies

The system requires specific Python packages with pinned versions for compatibility:

```mermaid
graph TB
    subgraph "Computer Vision"
        OPENCV["opencv-python==4.3.0.36<br/>Image processing and frame handling"]
    end
    
    subgraph "Game Environment"
        PYGLET["pyglet==1.5.7<br/>Game window management"]
    end
    
    subgraph "Utility Libraries"
        FUTURE["future==0.18.2<br/>Python 2/3 compatibility"]
    end
    
    subgraph "Core Framework"
        PYTORCH["PyTorch 1.5.1<br/>Neural network training"]
        CUDA["CUDA 10.1 + cuDNN 7<br/>GPU acceleration"]
    end
    
    OPENCV --> PYTORCH
    PYGLET --> OPENCV
    FUTURE --> PYTORCH
    PYTORCH --> CUDA
```

Sources: [Dockerfile:5](), [Dockerfile:1]()

## Known Issues and Workarounds

### Rendering Issues in Docker

When running the system inside Docker containers, there are known rendering limitations that affect visualization:

| Issue | Location | Workaround |
|-------|----------|------------|
| Environment rendering | Training mode | Comment out `env.render()` in `src/process.py` |
| Test visualization | Testing mode | Comment out `env.render()` in `test.py` |
| Impact | Visual feedback | Training continues normally, test outputs MP4 files |

**File Locations to Modify:**
- Training: [src/process.py]() - Remove `env.render()` calls
- Testing: [test.py]() - Remove `env.render()` calls

### GPU Device Selection

The default configuration uses the first GPU (`device=0`). To use a different GPU, modify the `--gpus` parameter:

```bash
# Use second GPU
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=1 ppo
```

## Verification

After completing the environment setup, verify the installation by checking that the container can access:

1. **PyTorch with CUDA**: Ensure GPU acceleration is available
2. **OpenCV**: Image processing capabilities
3. **Pyglet**: Game environment rendering
4. **Volume Mount**: Source code accessibility at `/Contra-PPO-pytorch`

The environment is ready when you can successfully enter the container and navigate to the working directory without errors.

Sources: [README.md:26-43](), [Dockerfile:1-8]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This guide provides step-by-step instructions for quickly running the Contra-PPO-pytorch system to train and test PPO agents. It covers the essential commands and workflows needed to get started with training an agent to play Contra NES.

This page assumes you have already completed the environment setup described in [Environment Setup](#2.1). For detailed explanations of the training pipeline and model architecture, see [Training Pipeline](#3.3) and [PPO Neural Network Model](#3.1).

## Basic Usage Overview

The system provides two main entry points for interaction: training new agents and testing existing models. Both operations can be performed using simple command-line interfaces.

```mermaid
graph TD
    USER["User"] --> TRAIN_CMD["python train.py"]
    USER --> TEST_CMD["python test.py"]
    
    TRAIN_CMD --> TRAIN_PROCESS["Training Process"]
    TEST_CMD --> TEST_PROCESS["Testing Process"]
    
    TRAIN_PROCESS --> MODEL_SAVE["trained_models/ppo_contra_level1"]
    TRAIN_PROCESS --> TENSORBOARD["tensorboard/ppo_contra"]
    
    TEST_PROCESS --> VIDEO_OUTPUT["output/video_1.mp4"]
    
    MODEL_SAVE --> TEST_PROCESS
```

Sources: [train.py:1-153](), [test.py:1-51](), [README.md:19-25]()

## Training Your First Agent

### Basic Training Command

To start training a PPO agent on Contra level 1, use the following command:

```bash
python train.py --level 1 --lr 1e-4
```

This command initializes the training process with default parameters optimized for Contra gameplay.

### Training Process Flow

```mermaid
graph TD
    START["python train.py"] --> ARGS["get_args()"]
    ARGS --> TRAIN_FUNC["train(opt)"]
    
    TRAIN_FUNC --> ENVS["MultipleEnvironments"]
    TRAIN_FUNC --> MODEL["PPO model"]
    TRAIN_FUNC --> OPTIMIZER["torch.optim.Adam"]
    
    ENVS --> PARALLEL["32 parallel processes"]
    MODEL --> CUDA_CHECK["CUDA availability check"]
    
    PARALLEL --> EXPERIENCE["Experience collection"]
    EXPERIENCE --> GAE["GAE calculation"]
    GAE --> UPDATE["Model updates"]
    
    UPDATE --> SAVE_CHECK["Episode % 200 == 0"]
    SAVE_CHECK --> SAVE["torch.save()"]
    SAVE --> CONTINUE["Continue training"]
    
    CONTINUE --> EXPERIENCE
```

Sources: [train.py:44-152](), [train.py:20-41]()

### Key Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--level` | 1 | Contra level to train on |
| `--lr` | 1e-4 | Learning rate for Adam optimizer |
| `--num_processes` | 32 | Number of parallel environments |
| `--num_local_steps` | 128 | Steps per environment per update |
| `--save_interval` | 200 | Episodes between model saves |
| `--batch_size` | 128 | Batch size for PPO updates |

Sources: [train.py:23-40]()

### Training Output Artifacts

The training process generates several important files:

- **Model checkpoints**: `trained_models/ppo_contra_level{level}`
- **TensorBoard logs**: `tensorboard/ppo_contra/`
- **Concurrent test videos**: Generated by background evaluation process

Sources: [train.py:37](), [train.py:36](), [train.py:61-62]()

## Testing a Trained Model

### Basic Testing Command

To test a trained model and generate a performance video:

```bash
python test.py --level 1
```

This loads the saved model for level 1 and runs a single episode while recording video output.

### Testing Process Flow

```mermaid
graph TD
    START["python test.py"] --> ARGS["get_args()"]
    ARGS --> TEST_FUNC["test(opt)"]
    
    TEST_FUNC --> ENV["create_train_env()"]
    TEST_FUNC --> MODEL["PPO model"]
    TEST_FUNC --> LOAD["model.load_state_dict()"]
    
    ENV --> VIDEO_PATH["video_{level}.mp4"]
    LOAD --> CUDA_CHECK["CUDA availability"]
    
    CUDA_CHECK --> EVAL_LOOP["Evaluation loop"]
    EVAL_LOOP --> FORWARD["model(state)"]
    FORWARD --> POLICY["F.softmax(logits)"]
    POLICY --> ACTION["torch.argmax(policy)"]
    ACTION --> STEP["env.step(action)"]
    STEP --> RENDER["env.render()"]
    
    RENDER --> DONE_CHECK["Level completed?"]
    DONE_CHECK --> EVAL_LOOP
    DONE_CHECK --> FINISH["Save video & exit"]
```

Sources: [test.py:22-46](), [test.py:12-19]()

### Testing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--level` | 1 | Level to test the agent on |
| `--saved_path` | "trained_models" | Path to load model from |
| `--output_path` | "output" | Path to save video output |

Sources: [test.py:15-18]()

## Docker-Based Execution

### Building the Docker Image

```bash
sudo docker build --network=host -t ppo .
```

### Running Training in Docker

```bash
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo
```

Inside the container, execute training commands normally:

```bash
python train.py --level 1 --lr 1e-4
```

### Docker Rendering Issue

When using Docker, comment out the `env.render()` line to avoid rendering bugs:

- Training: Comment line in [src/process.py]()
- Testing: Comment line in [test.py:42]()

Sources: [README.md:26-42]()

## Command-Line Arguments Reference

### Complete Training Arguments

```mermaid
graph TD
    TRAIN_ARGS["train.py arguments"]
    
    TRAIN_ARGS --> BASIC["Basic Parameters"]
    TRAIN_ARGS --> PPO["PPO Hyperparameters"]
    TRAIN_ARGS --> SYSTEM["System Configuration"]
    
    BASIC --> LEVEL["--level (default: 1)"]
    BASIC --> LR["--lr (default: 1e-4)"]
    
    PPO --> GAMMA["--gamma (default: 0.9)"]
    PPO --> TAU["--tau (default: 1.0)"]
    PPO --> BETA["--beta (default: 0.01)"]
    PPO --> EPSILON["--epsilon (default: 0.2)"]
    
    SYSTEM --> BATCH_SIZE["--batch_size (default: 128)"]
    SYSTEM --> NUM_PROCESSES["--num_processes (default: 32)"]
    SYSTEM --> NUM_LOCAL_STEPS["--num_local_steps (default: 128)"]
    SYSTEM --> SAVE_INTERVAL["--save_interval (default: 200)"]
```

Sources: [train.py:23-40]()

### Complete Testing Arguments

```mermaid
graph TD
    TEST_ARGS["test.py arguments"]
    
    TEST_ARGS --> TEST_LEVEL["--level (default: 1)"]
    TEST_ARGS --> SAVED_PATH["--saved_path (default: 'trained_models')"]
    TEST_ARGS --> OUTPUT_PATH["--output_path (default: 'output')"]
    
    TEST_LEVEL --> MODEL_FILE["ppo_contra_level{level}"]
    OUTPUT_PATH --> VIDEO_FILE["video_{level}.mp4"]
```

Sources: [test.py:15-18]()

## Expected Output and Monitoring

### Training Output

During training, you'll see periodic loss reports:

```
Episode: 200. Total loss: 0.523
Episode: 400. Total loss: 0.445
```

Model checkpoints are automatically saved every 200 episodes to `trained_models/ppo_contra_level1`.

### Testing Output

Testing produces:

1. **Console output**: "Level 1 completed" message
2. **Video file**: `output/video_1.mp4` showing agent gameplay
3. **Real-time visualization**: Live game window (if not using Docker)

### File Structure After Execution

```
Contra-PPO-pytorch/
├── trained_models/
│   └── ppo_contra_level1
├── output/
│   └── video_1.mp4
├── tensorboard/
│   └── ppo_contra/
└── [source files]
```

Sources: [train.py:72-73](), [test.py:24](), [train.py:49-53]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [src/model.py](src/model.py)
- [train.py](train.py)

</details>



This document provides a comprehensive overview of the core architectural components that make up the Contra-PPO-pytorch reinforcement learning system. It covers the three primary subsystems: the PPO neural network model, the environment management layer, and the training pipeline orchestration.

For detailed implementation guides on using these components, see [Training an Agent](#4.1) and [Testing a Trained Model](#4.2). For environment setup requirements, see [Environment Setup](#2.1).

## System Overview

The core architecture consists of three tightly integrated subsystems that work together to implement the Proximal Policy Optimization algorithm for training agents to play Contra NES.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["train.py"]
        TRAIN_FUNC["train()"]
        GET_ARGS["get_args()"]
    end
    
    subgraph "Neural Network Layer"
        PPO_MODEL["PPO"]
        CONV_LAYERS["conv1, conv2, conv3"]
        ACTOR_HEAD["actor_linear"]
        CRITIC_HEAD["critic_linear"]
        FORWARD["forward()"]
    end
    
    subgraph "Environment Management"
        MULTI_ENV["MultipleEnvironments"]
        CUSTOM_REWARD["CustomReward"]
        CUSTOM_SKIP["CustomSkipFrame"]
        MONITOR["Monitor"]
        CREATE_ENV["create_train_env()"]
    end
    
    subgraph "Data Processing"
        PROCESS_FRAME["process_frame()"]
        ACTION_MAP["ACTION_MAPPING"]
        RETRO_ENV["retro.make()"]
    end
    
    TRAIN --> TRAIN_FUNC
    TRAIN_FUNC --> PPO_MODEL
    TRAIN_FUNC --> MULTI_ENV
    
    PPO_MODEL --> CONV_LAYERS
    PPO_MODEL --> ACTOR_HEAD
    PPO_MODEL --> CRITIC_HEAD
    PPO_MODEL --> FORWARD
    
    MULTI_ENV --> CREATE_ENV
    CREATE_ENV --> CUSTOM_REWARD
    CREATE_ENV --> CUSTOM_SKIP
    CREATE_ENV --> MONITOR
    
    CUSTOM_REWARD --> PROCESS_FRAME
    CUSTOM_SKIP --> ACTION_MAP
    CREATE_ENV --> RETRO_ENV
```

Sources: [train.py:44-148](), [src/model.py:9-41](), [src/env.py:131-154]()

## PPO Neural Network Architecture

The `PPO` class implements the core neural network using an actor-critic architecture with convolutional feature extraction designed for processing game frames.

### Network Structure

```mermaid
graph TD
    subgraph "Input Layer"
        INPUT["Input Tensor"]
        SHAPE["Shape: (batch, 4, 84, 84)"]
    end
    
    subgraph "Feature Extraction"
        CONV1["conv1: Conv2d(4, 32, 8x8, stride=4)"]
        CONV2["conv2: Conv2d(32, 64, 4x4, stride=2)"]
        CONV3["conv3: Conv2d(64, 64, 3x3, stride=1)"]
        RELU_OPS["F.relu() activations"]
        FLATTEN["x.view(x.size(0), -1)"]
    end
    
    subgraph "Output Heads"
        ACTOR["actor_linear: Linear(3136, 512) -> Linear(512, num_actions)"]
        CRITIC["critic_linear: Linear(3136, 512) -> Linear(512, 1)"]
        POLICY_OUT["Policy Logits"]
        VALUE_OUT["Value Estimate"]
    end
    
    INPUT --> SHAPE
    SHAPE --> CONV1
    CONV1 --> RELU_OPS
    RELU_OPS --> CONV2
    CONV2 --> RELU_OPS
    RELU_OPS --> CONV3
    CONV3 --> RELU_OPS
    RELU_OPS --> FLATTEN
    FLATTEN --> ACTOR
    FLATTEN --> CRITIC
    ACTOR --> POLICY_OUT
    CRITIC --> VALUE_OUT
```

The network processes 4-frame stacked grayscale images (84x84 pixels) through three convolutional layers, producing both policy distributions and value estimates.

| Component | Input Shape | Output Shape | Purpose |
|-----------|-------------|--------------|---------|
| `conv1` | (batch, 4, 84, 84) | (batch, 32, 20, 20) | Initial feature extraction |
| `conv2` | (batch, 32, 20, 20) | (batch, 64, 9, 9) | Spatial downsampling |
| `conv3` | (batch, 64, 9, 9) | (batch, 64, 7, 7) | Fine-grained features |
| `actor_linear` | (batch, 3136) | (batch, num_actions) | Policy distribution |
| `critic_linear` | (batch, 3136) | (batch, 1) | State value estimation |

Sources: [src/model.py:9-41](), [src/model.py:35-40]()

## Environment Management System

The environment management layer handles game interaction, reward shaping, and frame processing through a series of wrapper classes that transform raw game states into neural network inputs.

### Environment Wrapper Chain

```mermaid
graph LR
    subgraph "Game Interface"
        RETRO["retro.make('Contra-Nes')"]
        RAW_STATE["Raw Game State"]
    end
    
    subgraph "Wrapper Layer"
        CUSTOM_REWARD["CustomReward wrapper"]
        CUSTOM_SKIP["CustomSkipFrame wrapper"]
        MONITOR_WRAP["Monitor integration"]
    end
    
    subgraph "Processing Functions"
        PROCESS_FRAME_FUNC["process_frame()"]
        ACTION_MAPPING_FUNC["ACTION_MAPPING lookup"]
        RECORD_FUNC["monitor.record()"]
    end
    
    subgraph "Output"
        PROCESSED_STATE["Processed State"]
        SHAPED_REWARD["Shaped Reward"]
        STACKED_FRAMES["4-Frame Stack"]
    end
    
    RETRO --> RAW_STATE
    RAW_STATE --> CUSTOM_REWARD
    CUSTOM_REWARD --> PROCESS_FRAME_FUNC
    CUSTOM_REWARD --> SHAPED_REWARD
    CUSTOM_REWARD --> MONITOR_WRAP
    MONITOR_WRAP --> RECORD_FUNC
    CUSTOM_REWARD --> CUSTOM_SKIP
    CUSTOM_SKIP --> ACTION_MAPPING_FUNC
    CUSTOM_SKIP --> STACKED_FRAMES
    PROCESS_FRAME_FUNC --> PROCESSED_STATE
```

### Reward Shaping Logic

The `CustomReward` wrapper implements domain-specific reward shaping based on game state information:

| Reward Component | Calculation | Range | Purpose |
|------------------|-------------|-------|---------|
| Progress Reward | `min(max((info["xscroll"] - self.curr_pos - 0.01), -3), 3)` | [-3, 3] | Encourage forward movement |
| Score Reward | `min(max((info["score"] - self.curr_score), 0), 2)` | [0, 2] | Reward score increases |
| Death Penalty | `-15` when `info["lives"] < self.curr_lives` | -15 | Penalize losing lives |
| Completion Bonus | `+50` if level completed | +50 | Reward level completion |
| Game Over Penalty | `-35` if all lives lost | -35 | Penalize game over |

All rewards are normalized by dividing by 10 before returning.

Sources: [src/env.py:49-88](), [src/env.py:69-81]()

### Frame Processing Pipeline

The `CustomSkipFrame` wrapper implements frame stacking and action repetition:

```mermaid
graph TD
    subgraph "Action Processing"
        DISCRETE_ACTION["Discrete Action (0-7)"]
        ACTION_LOOKUP["ACTION_MAPPING lookup"]
        RETRO_ACTION["12-element retro action"]
    end
    
    subgraph "Frame Skipping"
        SKIP_LOOP["4-frame skip loop"]
        COLLECT_FRAMES["Collect last 2 frames"]
        MAX_POOLING["np.max() over frames"]
    end
    
    subgraph "Frame Stacking"
        STATES_BUFFER["self.states array"]
        SHIFT_FRAMES["states[:-1] = states[1:]"]
        ADD_NEW["states[-1] = max_state"]
        OUTPUT_STACK["4-frame stack output"]
    end
    
    DISCRETE_ACTION --> ACTION_LOOKUP
    ACTION_LOOKUP --> RETRO_ACTION
    RETRO_ACTION --> SKIP_LOOP
    SKIP_LOOP --> COLLECT_FRAMES
    COLLECT_FRAMES --> MAX_POOLING
    MAX_POOLING --> STATES_BUFFER
    STATES_BUFFER --> SHIFT_FRAMES
    SHIFT_FRAMES --> ADD_NEW
    ADD_NEW --> OUTPUT_STACK
```

Sources: [src/env.py:90-117](), [src/env.py:97-111]()

## Multi-Environment Parallel Processing

The `MultipleEnvironments` class orchestrates parallel game environments using multiprocessing for efficient experience collection.

### Process Communication Architecture

```mermaid
graph TB
    subgraph "Main Training Process"
        TRAIN_LOOP["Training Loop"]
        AGENT_CONNS["agent_conns[0..N-1]"]
        SEND_ACTIONS["Send actions to workers"]
        COLLECT_RESULTS["Collect experiences"]
    end
    
    subgraph "Worker Process 0"
        ENV_CONN_0["env_conns[0]"]
        GAME_ENV_0["create_train_env()"]
        WORKER_LOOP_0["Worker message loop"]
    end
    
    subgraph "Worker Process 1"
        ENV_CONN_1["env_conns[1]"]
        GAME_ENV_1["create_train_env()"]
        WORKER_LOOP_1["Worker message loop"]
    end
    
    subgraph "Worker Process N"
        ENV_CONN_N["env_conns[N]"]
        GAME_ENV_N["create_train_env()"]
        WORKER_LOOP_N["Worker message loop"]
    end
    
    TRAIN_LOOP --> AGENT_CONNS
    AGENT_CONNS --> SEND_ACTIONS
    SEND_ACTIONS -.-> ENV_CONN_0
    SEND_ACTIONS -.-> ENV_CONN_1
    SEND_ACTIONS -.-> ENV_CONN_N
    
    ENV_CONN_0 --> WORKER_LOOP_0
    ENV_CONN_1 --> WORKER_LOOP_1
    ENV_CONN_N --> WORKER_LOOP_N
    
    WORKER_LOOP_0 --> GAME_ENV_0
    WORKER_LOOP_1 --> GAME_ENV_1
    WORKER_LOOP_N --> GAME_ENV_N
    
    GAME_ENV_0 -.-> COLLECT_RESULTS
    GAME_ENV_1 -.-> COLLECT_RESULTS
    GAME_ENV_N -.-> COLLECT_RESULTS
```

Each worker process runs independently and communicates through message passing:
- `"step"` messages trigger environment steps with provided actions
- `"reset"` messages reset the environment state
- Results are sent back through the same pipe connection

Sources: [src/env.py:131-154](), [src/env.py:143-153]()

## Training Pipeline Integration

The training system orchestrates all components through the main training loop, implementing PPO's experience collection and model update phases.

### Experience Collection Flow

```mermaid
graph TD
    subgraph "PPO Training Loop"
        COLLECT_PHASE["Experience Collection Phase"]
        NUM_LOCAL_STEPS["num_local_steps iterations"]
        FORWARD_PASS["model(curr_states)"]
        POLICY_SAMPLING["Categorical(policy).sample()"]
        ENV_STEP["Parallel environment steps"]
        STORE_EXPERIENCE["Store states, actions, rewards"]
    end
    
    subgraph "Advantage Estimation"
        GAE_CALC["GAE calculation"]
        RETURNS_CALC["Returns calculation"]
        ADVANTAGES["advantages = R - values"]
    end
    
    subgraph "Model Update"
        EPOCHS_LOOP["num_epochs iterations"]
        BATCH_SAMPLING["Random batch sampling"]
        POLICY_RATIO["ratio = exp(new_log_prob - old_log_prob)"]
        CLIPPED_LOSS["Clipped surrogate loss"]
        CRITIC_LOSS["Smooth L1 loss"]
        ENTROPY_LOSS["Entropy regularization"]
        TOTAL_LOSS["Combined loss"]
        BACKPROP["Backward pass + optimizer step"]
    end
    
    COLLECT_PHASE --> NUM_LOCAL_STEPS
    NUM_LOCAL_STEPS --> FORWARD_PASS
    FORWARD_PASS --> POLICY_SAMPLING
    POLICY_SAMPLING --> ENV_STEP
    ENV_STEP --> STORE_EXPERIENCE
    STORE_EXPERIENCE --> GAE_CALC
    
    GAE_CALC --> RETURNS_CALC
    RETURNS_CALC --> ADVANTAGES
    ADVANTAGES --> EPOCHS_LOOP
    
    EPOCHS_LOOP --> BATCH_SAMPLING
    BATCH_SAMPLING --> POLICY_RATIO
    POLICY_RATIO --> CLIPPED_LOSS
    CLIPPED_LOSS --> CRITIC_LOSS
    CRITIC_LOSS --> ENTROPY_LOSS
    ENTROPY_LOSS --> TOTAL_LOSS
    TOTAL_LOSS --> BACKPROP
    BACKPROP --> COLLECT_PHASE
```

The training loop alternates between experience collection (using current policy) and model updates (using collected experiences), implementing the core PPO algorithm.

Sources: [train.py:81-108](), [train.py:115-122](), [train.py:125-146]()

## Key Integration Points

The system achieves cohesion through several critical integration mechanisms:

1. **Shared Memory Model**: The `PPO` model uses `model.share_memory()` to enable access from both training and evaluation processes
2. **Tensor Device Management**: Consistent CUDA/CPU tensor handling across all components
3. **Action Space Mapping**: The `ACTION_MAPPING` dictionary bridges discrete action indices to 12-element retro actions
4. **State Shape Consistency**: All components maintain the (batch, 4, 84, 84) tensor format expectation

Sources: [train.py:59](), [train.py:67-68](), [src/env.py:13-23](), [src/env.py:93]()

---

# Page: PPO Neural Network Model

# PPO Neural Network Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model.py](src/model.py)
- [train.py](train.py)

</details>



This document covers the neural network architecture implementation of the Proximal Policy Optimization (PPO) algorithm used to train agents for playing Contra NES. The model implements an actor-critic architecture with convolutional feature extraction specifically designed for processing game frame inputs.

For information about the training pipeline that uses this model, see [Training Pipeline](#3.3). For details about how game environments provide input to this model, see [Game Environment Management](#3.2).

## Architecture Overview

The PPO neural network is implemented as a single `PPO` class that combines both actor and critic networks sharing a common convolutional feature extractor. This design enables efficient learning from visual game states while maintaining separate policy and value estimation capabilities.

### PPO Model Architecture

```mermaid
graph TD
    INPUT[Input_Frames] --> CONV1[conv1]
    CONV1 --> CONV2[conv2]
    CONV2 --> CONV3[conv3]
    CONV3 --> FLATTEN[Flatten]
    FLATTEN --> ACTOR_HEAD[actor_linear]
    FLATTEN --> CRITIC_HEAD[critic_linear]
    ACTOR_HEAD --> POLICY_OUTPUT[Policy_Logits]
    CRITIC_HEAD --> VALUE_OUTPUT[Value_Estimate]
    
    CONV1 --> CONV1_SPEC["Conv2d(num_inputs, 32, kernel_size=8, stride=4)"]
    CONV2 --> CONV2_SPEC["Conv2d(32, 64, kernel_size=4, stride=2)"]
    CONV3 --> CONV3_SPEC["Conv2d(64, 64, kernel_size=3, stride=1)"]
    ACTOR_HEAD --> ACTOR_SPEC["Sequential(Linear(3136, 512), ReLU, Linear(512, num_actions))"]
    CRITIC_HEAD --> CRITIC_SPEC["Sequential(Linear(3136, 512), ReLU, Linear(512, 1))"]
```

Sources: [src/model.py:9-24]()

## Convolutional Feature Extraction

The model employs three convolutional layers designed to extract spatial features from game frames. Each layer progressively reduces spatial dimensions while increasing feature depth.

| Layer | Input Channels | Output Channels | Kernel Size | Stride | Activation |
|-------|---------------|-----------------|-------------|---------|------------|
| conv1 | num_inputs (4) | 32 | 8×8 | 4 | ReLU |
| conv2 | 32 | 64 | 4×4 | 2 | ReLU |
| conv3 | 64 | 64 | 3×3 | 1 | ReLU |

The convolutional layers transform 84×84 pixel game frames through progressive downsampling:
- After conv1: 84×84 → 20×20 (with stride 4)
- After conv2: 20×20 → 9×9 (with stride 2)  
- After conv3: 9×9 → 7×7 (with stride 1)

The final feature map size of 64×7×7 = 3136 is flattened for input to the fully connected layers.

Sources: [src/model.py:12-14](), [src/model.py:36-39]()

## Actor-Critic Heads

The model implements separate actor and critic heads that share the convolutional feature extractor but have distinct fully connected layers.

### Actor Network (Policy)
The actor network outputs action probabilities for the discrete action space:

```mermaid
graph LR
    FEATURES[Shared_Features_3136] --> ACTOR_FC1[Linear_3136_to_512]
    ACTOR_FC1 --> ACTOR_RELU[ReLU]
    ACTOR_RELU --> ACTOR_FC2[Linear_512_to_num_actions]
    ACTOR_FC2 --> POLICY_LOGITS[Policy_Logits]
```

### Critic Network (Value Function)
The critic network estimates state values:

```mermaid
graph LR
    FEATURES[Shared_Features_3136] --> CRITIC_FC1[Linear_3136_to_512]
    CRITIC_FC1 --> CRITIC_RELU[ReLU]
    CRITIC_RELU --> CRITIC_FC2[Linear_512_to_1]
    CRITIC_FC2 --> VALUE_ESTIMATE[Value_Estimate]
```

Both networks use identical architectures with 512 hidden units and ReLU activation, differing only in output dimensions.

Sources: [src/model.py:15-24]()

## Weight Initialization

The model uses Xavier uniform initialization for all convolutional and linear layers, with bias terms initialized to zero. This initialization strategy helps maintain stable gradients during training.

### Initialization Strategy

```mermaid
graph TD
    MODULES[All_Modules] --> CHECK_TYPE{Instance_Check}
    CHECK_TYPE -->|Conv2d_or_Linear| XAVIER[Xavier_Uniform_Weight]
    CHECK_TYPE -->|Other| SKIP[Skip_Initialization]
    XAVIER --> ZERO_BIAS[Zero_Bias_Initialization]
```

The `_initialize_weights` method iterates through all modules and applies Xavier uniform initialization to weights and zero initialization to biases for convolutional and linear layers.

Sources: [src/model.py:27-33]()

## Forward Pass Implementation

The forward pass processes input frames through the complete network architecture, returning both policy logits and value estimates.

### Forward Pass Flow

```mermaid
graph TD
    INPUT_X[Input_x] --> CONV1_FORWARD[F.relu_conv1_x]
    CONV1_FORWARD --> CONV2_FORWARD[F.relu_conv2_x]
    CONV2_FORWARD --> CONV3_FORWARD[F.relu_conv3_x]
    CONV3_FORWARD --> VIEW_FLATTEN[x.view_x.size_0_-1]
    VIEW_FLATTEN --> ACTOR_LINEAR[actor_linear_x]
    VIEW_FLATTEN --> CRITIC_LINEAR[critic_linear_x]
    ACTOR_LINEAR --> RETURN_TUPLE[Return_actor_critic_tuple]
    CRITIC_LINEAR --> RETURN_TUPLE
```

The forward method performs these operations:
1. Applies ReLU activation after each convolutional layer
2. Flattens the final feature map using `view(x.size(0), -1)`
3. Passes flattened features to both actor and critic heads
4. Returns a tuple of (actor_output, critic_output)

Sources: [src/model.py:35-40]()

## Integration with Training System

The PPO model integrates with the training pipeline through specific interfaces and usage patterns.

### Model Usage in Training

```mermaid
graph TD
    TRAIN_INIT[train_function] --> MODEL_INIT[PPO_envs.num_states_envs.num_actions]
    MODEL_INIT --> CUDA_CHECK{torch.cuda.is_available}
    CUDA_CHECK -->|True| MODEL_CUDA[model.cuda]
    CUDA_CHECK -->|False| SHARED_MEMORY[model.share_memory]
    MODEL_CUDA --> SHARED_MEMORY
    SHARED_MEMORY --> OPTIMIZER[torch.optim.Adam_model.parameters_lr]
    OPTIMIZER --> FORWARD_CALLS[model_curr_states_calls]
    FORWARD_CALLS --> LOGITS_VALUES[logits_value_outputs]
```

The training script initializes the model with environment-specific parameters:
- `num_states`: Number of input channels (typically 4 for frame stacking)
- `num_actions`: Size of discrete action space (8 for Contra)

The model is moved to CUDA if available and configured for multiprocessing with `share_memory()` to enable parameter sharing across parallel environments.

Sources: [train.py:55-59](), [train.py:83-84]()

## Model Persistence

The model state is saved periodically during training using PyTorch's standard serialization:

```python
torch.save(model.state_dict(), "{}/ppo_contra_level{}".format(opt.saved_path, opt.level))
```

This saves only the model parameters, requiring the model architecture to be reconstructed when loading.

Sources: [train.py:71-73]()

---

# Page: Game Environment Management

# Game Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [train.py](train.py)

</details>



This document covers the game environment management system that handles the interface between the Contra NES game and the PPO training algorithm. The system transforms raw game states into neural network inputs, implements custom reward shaping, and provides parallel environment execution for efficient training.

For information about the PPO neural network architecture, see [PPO Neural Network Model](#3.1). For details on the training pipeline that uses these environments, see [Training Pipeline](#3.3).

## Environment Wrapper Architecture

The environment management system uses a layered wrapper architecture built on top of the `retro` library. Each wrapper adds specific functionality to transform the raw game environment into a format suitable for reinforcement learning.

### Wrapper Stack Architecture

```mermaid
graph TD
    retro["retro.make('Contra-Nes')"]
    CustomReward["CustomReward wrapper"]
    CustomSkipFrame["CustomSkipFrame wrapper"]
    PPOModel["PPO Model Input"]
    
    retro --> CustomReward
    CustomReward --> CustomSkipFrame
    CustomSkipFrame --> PPOModel
    
    retro -.- retro_details["Raw NES emulation<br/>12-button controller<br/>RGB frames"]
    CustomReward -.- reward_details["Custom reward shaping<br/>Frame preprocessing<br/>Video recording"]
    CustomSkipFrame -.- skip_details["Action repetition<br/>Frame stacking<br/>Max pooling"]
    PPOModel -.- model_details["4-frame stack<br/>84x84 grayscale<br/>8 discrete actions"]
```

Sources: [src/env.py:119-128]()

The `create_train_env` function orchestrates the wrapper stack, starting with the base `retro` environment and applying each wrapper in sequence.

## Action Space Mapping

The system maps 8 discrete actions to complex NES controller combinations through the `ACTION_MAPPING` dictionary. This reduces the action space complexity while maintaining the essential gameplay mechanics.

### Action Mapping Table

| Action ID | Description | Controller Combination |
|-----------|-------------|----------------------|
| 0 | Fire | `[1,0,0,0,0,0,0,0,0,0,0,0]` |
| 1 | Left + Fire | `[1,0,0,0,0,0,1,0,0,0,0,0]` |
| 2 | Right + Fire | `[1,0,0,0,0,0,0,1,0,0,0,0]` |
| 3 | Down + Fire | `[1,0,0,0,0,1,0,0,0,0,0,0]` |
| 4 | Jump + Fire | `[1,0,0,0,0,0,0,0,1,0,0,0]` |
| 5 | Right + Up + Fire | `[1,0,0,0,1,0,0,1,0,0,0,0]` |
| 6 | Right + Down + Fire | `[1,0,0,0,0,1,0,1,0,0,0,0]` |
| 7 | Right + Jump + Fire | `[1,0,0,0,0,0,0,1,1,0,0,0]` |

Sources: [src/env.py:13-23]()

The `CustomSkipFrame` wrapper applies these mappings when executing actions, converting the discrete action indices into the full 12-button NES controller format.

## Frame Processing Pipeline

Raw game frames undergo several preprocessing steps to create neural network inputs. The `process_frame` function handles the core transformation from RGB game screenshots to grayscale tensors.

### Frame Processing Flow

```mermaid
graph LR
    raw_frame["Raw RGB Frame<br/>240x224x3"]
    cvt_gray["cv2.cvtColor()<br/>RGB to Grayscale"]
    resize["cv2.resize()<br/>84x84"]
    normalize["Normalize<br/>/ 255.0"]
    tensor_shape["Tensor Shape<br/>(1, 84, 84)"]
    
    raw_frame --> cvt_gray
    cvt_gray --> resize
    resize --> normalize
    normalize --> tensor_shape
```

Sources: [src/env.py:40-46]()

The `process_frame` function returns a normalized grayscale tensor with shape `(1, 84, 84)` suitable for convolutional neural networks. When frames are unavailable, it returns a zero tensor of the same shape.

## Custom Reward Shaping

The `CustomReward` wrapper implements domain-specific reward shaping for the Contra game. It tracks game state variables and provides rewards based on progress, score, and survival.

### Reward Components

```mermaid
graph TD
    game_info["Game Info Dictionary"]
    xscroll["X-Scroll Position"]
    score["Game Score"]
    lives["Player Lives"]
    
    progress_reward["Progress Reward<br/>min(max(xscroll_delta - 0.01, -3), 3)"]
    score_reward["Score Reward<br/>min(max(score_delta, 0), 2)"]
    death_penalty["Death Penalty<br/>-15 per life lost"]
    completion_bonus["Level Completion<br/>+50 if completed<br/>-35 if game over"]
    
    total_reward["Total Reward / 10.0"]
    
    game_info --> xscroll
    game_info --> score
    game_info --> lives
    
    xscroll --> progress_reward
    score --> score_reward
    lives --> death_penalty
    lives --> completion_bonus
    
    progress_reward --> total_reward
    score_reward --> total_reward
    death_penalty --> total_reward
    completion_bonus --> total_reward
```

Sources: [src/env.py:49-82]()

The reward calculation in the `step` method combines multiple factors:
- **Progress reward**: Encourages rightward movement through the level
- **Score reward**: Rewards point accumulation from defeating enemies
- **Death penalty**: Penalizes losing lives
- **Completion bonus**: Large reward for completing levels or penalty for game over

## Frame Skipping and Stacking

The `CustomSkipFrame` wrapper implements frame skipping with max pooling and maintains a stack of recent frames. This reduces computational load while preserving temporal information.

### Frame Skipping Process

```mermaid
graph TD
    action_input["Discrete Action Input"]
    action_map["ACTION_MAPPING lookup"]
    skip_loop["Execute action 4 times"]
    collect_states["Collect last 2 states"]
    max_pool["Max pooling across states"]
    stack_update["Update frame stack"]
    output["4-frame stack output"]
    
    action_input --> action_map
    action_map --> skip_loop
    skip_loop --> collect_states
    collect_states --> max_pool
    max_pool --> stack_update
    stack_update --> output
    
    skip_loop -.- loop_details["Default skip=4<br/>Accumulate rewards<br/>Check for done"]
    max_pool -.- pool_details["np.max() across<br/>last 2 frames<br/>Reduces flicker"]
    stack_update -.- stack_details["Shift stack left<br/>Add new frame<br/>Shape: (4, 84, 84)"]
```

Sources: [src/env.py:90-116]()

The `CustomSkipFrame` wrapper maintains a `states` array of shape `(4, 84, 84)` and outputs stacked frames with shape `(1, 4, 84, 84)` for batch processing.

## Video Recording System

The `Monitor` class provides video recording capabilities using `ffmpeg` to capture agent gameplay for evaluation and visualization.

### Monitor Configuration

The `Monitor` class initializes an `ffmpeg` process with specific video encoding parameters:

```python
# ffmpeg command configuration
["ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", 
 "-s", "{}X{}".format(width, height), "-pix_fmt", "rgb24", 
 "-r", "60", "-i", "-", "-an", "-vcodec", "mpeg4", saved_path]
```

Sources: [src/env.py:26-38]()

The `record` method streams raw image arrays to the `ffmpeg` process, which encodes them into MP4 video files at 60 FPS.

## Multi-Environment Parallelization

The `MultipleEnvironments` class manages multiple game environments running in parallel processes, enabling efficient data collection for PPO training.

### Multi-Environment Architecture

```mermaid
graph TD
    MultipleEnvironments["MultipleEnvironments"]
    
    subgraph "Process 0"
        env0["create_train_env()"]
        conn0["env_conns[0]"]
    end
    
    subgraph "Process 1"
        env1["create_train_env()"]
        conn1["env_conns[1]"]
    end
    
    subgraph "Process N"
        envN["create_train_env()"]
        connN["env_conns[N]"]
    end
    
    agent_conns["agent_conns[]<br/>Main process connections"]
    
    MultipleEnvironments --> agent_conns
    agent_conns --> conn0
    agent_conns --> conn1
    agent_conns --> connN
    
    conn0 --> env0
    conn1 --> env1
    connN --> envN
```

Sources: [src/env.py:131-154]()

### Communication Protocol

The multi-environment system uses a simple message protocol over `multiprocessing.Pipe`:

| Message Type | Parameters | Response |
|--------------|------------|----------|
| `"step"` | `action` | `(state, reward, done, info)` |
| `"reset"` | `None` | `initial_state` |

Sources: [src/env.py:147-153]()

The `run` method in each environment process listens for these messages and executes the corresponding environment operations, enabling synchronous parallel environment execution from the main training process.

## Environment Factory Function

The `create_train_env` function serves as the primary factory for creating configured training environments. It handles the complete wrapper stack setup and optional video recording.

```python
def create_train_env(level, output_path=None):
    env = retro.make("Contra-Nes", state="Level{}".format(level), 
                     use_restricted_actions=retro.Actions.FILTERED)
    if output_path:
        monitor = Monitor(240, 224, output_path)
    else:
        monitor = None
    
    env = CustomReward(env, monitor)
    env = CustomSkipFrame(env)
    return env
```

Sources: [src/env.py:119-128]()

This function creates environments with the specified game level, optional video recording, and the complete wrapper stack required for PPO training.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [src/model.py](src/model.py)
- [train.py](train.py)

</details>



This document explains the Proximal Policy Optimization (PPO) training pipeline implementation, covering the main training loop, experience collection, advantage estimation, and model optimization process. The training pipeline coordinates multiple parallel environments to efficiently collect experiences and update the neural network policy.

For information about the neural network architecture, see [PPO Neural Network Model](#3.1). For details about environment management and reward processing, see [Game Environment Management](#3.2). For concurrent evaluation during training, see [Evaluation System](#3.4).

## Training Loop Architecture

The training pipeline follows a standard PPO implementation with parallel environment collection and batched model updates. The main training loop alternates between experience collection and model optimization phases.

```mermaid
graph TB
    subgraph "Training Process"
        INIT["train() Function<br/>Initialize environments and model"]
        RESET["Environment Reset<br/>agent_conns.send('reset')"]
        COLLECT["Experience Collection<br/>num_local_steps iterations"]
        GAE["GAE Computation<br/>Calculate advantages and returns"]
        UPDATE["Model Update<br/>num_epochs training epochs"]
        SAVE["Model Checkpoint<br/>Save every save_interval episodes"]
        LOOP["Next Episode<br/>curr_episode += 1"]
    end
    
    subgraph "Concurrent Evaluation"
        TEST_PROC["test() Process<br/>Concurrent model evaluation"]
        VIDEO_OUT["Performance Videos<br/>Monitor training progress"]
    end
    
    INIT --> RESET
    RESET --> COLLECT
    COLLECT --> GAE
    GAE --> UPDATE
    UPDATE --> SAVE
    SAVE --> LOOP
    LOOP --> COLLECT
    
    INIT --> TEST_PROC
    TEST_PROC --> VIDEO_OUT
    
    style COLLECT fill:#e8f5e8
    style GAE fill:#fff3e0
    style UPDATE fill:#e1f5fe
    style SAVE fill:#f3e5f5
```

Sources: [train.py:44-148]()

## Experience Collection Phase

The experience collection phase gathers training data from multiple parallel environments over `num_local_steps` steps. Each step involves action sampling, environment execution, and data storage.

```mermaid
graph TD
    subgraph "Experience Collection Loop"
        CURRENT_STATE["curr_states<br/>Current environment states"]
        FORWARD["model(curr_states)<br/>Forward pass through PPO"]
        POLICY["F.softmax(logits)<br/>Convert logits to policy"]
        SAMPLE["Categorical(policy).sample()<br/>Sample actions"]
        SEND["agent_conns.send('step', action)<br/>Send actions to environments"]
        RECEIVE["agent_conns.recv()<br/>Receive (state, reward, done, info)"]
        STORE["Store experience<br/>states, actions, rewards, values, log_policies"]
        UPDATE_STATE["curr_states = new_state<br/>Update current state"]
    end
    
    subgraph "Data Storage"
        STATES["states[]<br/>Environment states"]
        ACTIONS["actions[]<br/>Sampled actions"]
        REWARDS["rewards[]<br/>Environment rewards"]
        VALUES["values[]<br/>Value estimates"]
        LOG_POLICIES["old_log_policies[]<br/>Action log probabilities"]
        DONES["dones[]<br/>Episode termination flags"]
    end
    
    CURRENT_STATE --> FORWARD
    FORWARD --> POLICY
    POLICY --> SAMPLE
    SAMPLE --> SEND
    SEND --> RECEIVE
    RECEIVE --> STORE
    STORE --> UPDATE_STATE
    UPDATE_STATE --> CURRENT_STATE
    
    STORE --> STATES
    STORE --> ACTIONS
    STORE --> REWARDS
    STORE --> VALUES
    STORE --> LOG_POLICIES
    STORE --> DONES
    
    style FORWARD fill:#e8f5e8
    style SAMPLE fill:#fff3e0
    style SEND fill:#e1f5fe
    style RECEIVE fill:#e1f5fe
```

Sources: [train.py:81-107]()

## Generalized Advantage Estimation (GAE)

After experience collection, the pipeline computes advantages using GAE, which provides a bias-variance tradeoff for advantage estimation. The GAE computation works backwards through the collected experiences.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `gamma` | Discount factor for future rewards | 0.9 |
| `tau` | GAE parameter controlling bias-variance tradeoff | 1.0 |
| `next_value` | Bootstrap value from final state | From model forward pass |

```mermaid
graph TD
    subgraph "GAE Computation"
        BOOTSTRAP["next_value = model(curr_states)<br/>Bootstrap value estimation"]
        REVERSE["Reverse iteration<br/>Through collected experiences"]
        GAE_CALC["gae = gae * gamma * tau + reward + gamma * next_value * (1-done) - value<br/>GAE calculation"]
        RETURN_CALC["R = gae + value<br/>Return calculation"]
        ADVANTAGE["advantages = R - values<br/>Advantage calculation"]
    end
    
    subgraph "GAE Variables"
        GAE_VAR["gae<br/>Running GAE estimate"]
        RETURNS["R[]<br/>Computed returns"]
        ADVANTAGES["advantages<br/>Final advantages"]
    end
    
    BOOTSTRAP --> REVERSE
    REVERSE --> GAE_CALC
    GAE_CALC --> RETURN_CALC
    RETURN_CALC --> ADVANTAGE
    
    GAE_CALC --> GAE_VAR
    RETURN_CALC --> RETURNS
    ADVANTAGE --> ADVANTAGES
    
    style GAE_CALC fill:#fff3e0
    style RETURN_CALC fill:#e8f5e8
    style ADVANTAGE fill:#e1f5fe
```

Sources: [train.py:109-124]()

## Model Update Phase

The model update phase implements the PPO algorithm with clipped surrogate objective. It performs multiple epochs of training on the collected experience batch, using random mini-batches for each update.

```mermaid
graph TD
    subgraph "PPO Update Loop"
        EPOCH_LOOP["for epoch in num_epochs<br/>Multiple training epochs"]
        SHUFFLE["torch.randperm()<br/>Shuffle experience indices"]
        BATCH_LOOP["for batch in batch_size<br/>Process mini-batches"]
        FORWARD_NEW["model(states[batch_indices])<br/>Forward pass with current policy"]
        POLICY_NEW["F.softmax(logits)<br/>Current policy distribution"]
        LOG_PROB["new_m.log_prob(actions)<br/>Log probability of actions"]
        RATIO["torch.exp(new_log_policy - old_log_policies)<br/>Policy ratio calculation"]
        CLIP["torch.clamp(ratio, 1-epsilon, 1+epsilon)<br/>Clipped ratio"]
        ACTOR_LOSS["actor_loss = -torch.mean(torch.min(ratio * advantages, clipped_ratio * advantages))<br/>PPO clipped objective"]
        CRITIC_LOSS["critic_loss = F.smooth_l1_loss(R, value)<br/>Value function loss"]
        ENTROPY_LOSS["entropy_loss = torch.mean(new_m.entropy())<br/>Entropy regularization"]
        TOTAL_LOSS["total_loss = actor_loss + critic_loss - beta * entropy_loss<br/>Combined loss"]
        BACKWARD["total_loss.backward()<br/>Backpropagation"]
        CLIP_GRAD["torch.nn.utils.clip_grad_norm_(model.parameters(), 0.5)<br/>Gradient clipping"]
        OPTIMIZER["optimizer.step()<br/>Parameter update"]
    end
    
    EPOCH_LOOP --> SHUFFLE
    SHUFFLE --> BATCH_LOOP
    BATCH_LOOP --> FORWARD_NEW
    FORWARD_NEW --> POLICY_NEW
    POLICY_NEW --> LOG_PROB
    LOG_PROB --> RATIO
    RATIO --> CLIP
    CLIP --> ACTOR_LOSS
    FORWARD_NEW --> CRITIC_LOSS
    POLICY_NEW --> ENTROPY_LOSS
    ACTOR_LOSS --> TOTAL_LOSS
    CRITIC_LOSS --> TOTAL_LOSS
    ENTROPY_LOSS --> TOTAL_LOSS
    TOTAL_LOSS --> BACKWARD
    BACKWARD --> CLIP_GRAD
    CLIP_GRAD --> OPTIMIZER
    OPTIMIZER --> BATCH_LOOP
    
    style RATIO fill:#e8f5e8
    style ACTOR_LOSS fill:#fff3e0
    style CRITIC_LOSS fill:#e1f5fe
    style TOTAL_LOSS fill:#f3e5f5
```

Sources: [train.py:125-147]()

## Parallel Environment Management

The training pipeline coordinates multiple parallel environments using the `MultipleEnvironments` class, which manages inter-process communication for efficient experience collection.

```mermaid
graph TD
    subgraph "Environment Coordination"
        ENVS["MultipleEnvironments<br/>num_processes parallel environments"]
        AGENT_CONNS["agent_conns[]<br/>Agent-side connections"]
        ENV_CONNS["env_conns[]<br/>Environment-side connections"]
        PROCESSES["mp.Process(target=run)<br/>Worker processes"]
    end
    
    subgraph "Communication Protocol"
        RESET_CMD["('reset', None)<br/>Reset command"]
        STEP_CMD["('step', action)<br/>Step command"]
        STATE_RESP["(state, reward, done, info)<br/>Environment response"]
    end
    
    subgraph "Data Aggregation"
        COLLECT_STATES["torch.from_numpy(np.concatenate(states))<br/>Concatenate states"]
        COLLECT_REWARDS["torch.FloatTensor(rewards)<br/>Tensor conversion"]
        COLLECT_DONES["torch.FloatTensor(dones)<br/>Done flags"]
    end
    
    ENVS --> AGENT_CONNS
    ENVS --> ENV_CONNS
    ENVS --> PROCESSES
    
    AGENT_CONNS --> RESET_CMD
    AGENT_CONNS --> STEP_CMD
    ENV_CONNS --> STATE_RESP
    
    STATE_RESP --> COLLECT_STATES
    STATE_RESP --> COLLECT_REWARDS
    STATE_RESP --> COLLECT_DONES
    
    style ENVS fill:#e8f5e8
    style AGENT_CONNS fill:#fff3e0
    style COLLECT_STATES fill:#e1f5fe
```

Sources: [train.py:55-107](), [src/env.py:131-154]()

## Training Configuration

The training pipeline accepts various hyperparameters that control the PPO algorithm behavior and training process.

| Parameter | Description | Default | Usage |
|-----------|-------------|---------|-------|
| `lr` | Learning rate for Adam optimizer | 1e-4 | Controls update step size |
| `gamma` | Discount factor | 0.9 | Future reward weighting |
| `tau` | GAE parameter | 1.0 | Bias-variance tradeoff |
| `beta` | Entropy coefficient | 0.01 | Exploration encouragement |
| `epsilon` | PPO clipping parameter | 0.2 | Policy update constraint |
| `num_local_steps` | Steps per experience collection | 128 | Batch size for updates |
| `num_epochs` | Training epochs per update | 10 | Model update frequency |
| `num_processes` | Parallel environments | 32 | Experience collection parallelism |
| `batch_size` | Mini-batch size | 128 | SGD batch size |
| `save_interval` | Model checkpoint frequency | 200 | Episodes between saves |

Sources: [train.py:20-41]()

## Concurrent Evaluation Process

The training pipeline launches a separate evaluation process that runs concurrently with training, providing real-time feedback on model performance without interrupting the training loop.

```mermaid
graph LR
    subgraph "Main Training Process"
        TRAIN_LOOP["Training Loop<br/>Experience collection and updates"]
        MODEL_SHARED["model.share_memory()<br/>Shared model parameters"]
    end
    
    subgraph "Evaluation Process"
        TEST_PROCESS["mp.Process(target=test)<br/>Concurrent evaluation"]
        TEST_FUNC["test() Function<br/>Model performance evaluation"]
        VIDEO_RECORD["Video Recording<br/>Gameplay visualization"]
    end
    
    TRAIN_LOOP --> MODEL_SHARED
    MODEL_SHARED --> TEST_PROCESS
    TEST_PROCESS --> TEST_FUNC
    TEST_FUNC --> VIDEO_RECORD
    
    style TRAIN_LOOP fill:#e8f5e8
    style TEST_PROCESS fill:#fff3e0
    style VIDEO_RECORD fill:#e1f5fe
```

Sources: [train.py:59-62]()

## Model Checkpointing

The training pipeline implements periodic model checkpointing to preserve training progress and enable model recovery.

```mermaid
graph TD
    subgraph "Checkpointing Logic"
        EPISODE_CHECK["curr_episode % save_interval == 0<br/>Check save condition"]
        SAVE_MODEL["torch.save(model.state_dict(), path)<br/>Save model parameters"]
        PATH_FORMAT["'{}/ppo_contra_level{}'.format(saved_path, level)<br/>Checkpoint path"]
    end
    
    subgraph "File System"
        SAVED_PATH["saved_path<br/>trained_models/"]
        CHECKPOINT["ppo_contra_level{}<br/>Model checkpoint file"]
    end
    
    EPISODE_CHECK --> SAVE_MODEL
    SAVE_MODEL --> PATH_FORMAT
    PATH_FORMAT --> SAVED_PATH
    SAVED_PATH --> CHECKPOINT
    
    style SAVE_MODEL fill:#f3e5f5
    style CHECKPOINT fill:#e1f5fe
```

Sources: [train.py:71-73]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/process.py](src/process.py)
- [test.py](test.py)
- [train.py](train.py)

</details>



## Purpose and Scope

The evaluation system provides comprehensive testing and monitoring capabilities for trained PPO agents playing Contra NES. It operates in two distinct modes: concurrent evaluation during training for real-time performance monitoring, and standalone evaluation for testing final trained models. The system handles model loading, performance assessment, video recording, and automatic checkpointing of successful agents.

For information about the training pipeline that integrates with this evaluation system, see [Training Pipeline](#3.3). For details about generated performance videos and model artifacts, see [Performance Videos](#5.2) and [Trained Model Artifacts](#5.1).

## Evaluation Modes

The evaluation system operates in two primary modes, each serving different purposes in the development and testing workflow:

| Mode | Purpose | Entry Point | When Used |
|------|---------|-------------|-----------|
| **Concurrent Evaluation** | Real-time monitoring during training | `src/process.py:test()` | Automatically during training |
| **Standalone Evaluation** | Final model testing and video generation | `test.py:test()` | After training completion |

## Concurrent Evaluation During Training

The concurrent evaluation system runs in a separate process alongside the main training loop, providing continuous performance monitoring without interrupting the training process.

### Process Architecture

```mermaid
graph TD
    subgraph "Training Process"
        TRAIN["train.py:train()"]
        GLOBAL_MODEL["PPO Global Model"]
        OPTIMIZER["torch.optim.Adam"]
    end
    
    subgraph "Evaluation Process"
        SPAWN["mp.Process(target=test)"]
        LOCAL_MODEL["PPO Local Model"]
        ENV["create_train_env(level)"]
        RENDER["env.render()"]
    end
    
    subgraph "Shared Memory"
        SHARED_STATE["model.share_memory()"]
        STATE_SYNC["local_model.load_state_dict(global_model.state_dict())"]
    end
    
    subgraph "Evaluation Outputs"
        SUCCESS_MODELS["ppo_contra_success_{lives}"]
        VISUAL_FEEDBACK["Real-time Rendering"]
        ACTION_TRACKING["actions deque"]
    end
    
    TRAIN --> SPAWN
    GLOBAL_MODEL --> SHARED_STATE
    SHARED_STATE --> STATE_SYNC
    STATE_SYNC --> LOCAL_MODEL
    LOCAL_MODEL --> ENV
    ENV --> RENDER
    ENV --> SUCCESS_MODELS
    LOCAL_MODEL --> ACTION_TRACKING
    ACTION_TRACKING --> VISUAL_FEEDBACK
    
    style SPAWN fill:#e8f5e8
    style LOCAL_MODEL fill:#e1f5fe
    style SUCCESS_MODELS fill:#f3e5f5
```

Sources: [train.py:61-62](), [src/process.py:12-49]()

### Implementation Details

The concurrent evaluation function continuously synchronizes with the global training model and evaluates performance:

```mermaid
graph LR
    subgraph "Model Synchronization"
        CHECK_DONE["if done:"]
        LOAD_STATE["local_model.load_state_dict(global_model.state_dict())"]
    end
    
    subgraph "Action Selection"
        FORWARD["logits, value = local_model(state)"]
        SOFTMAX["policy = F.softmax(logits, dim=1)"]
        ARGMAX["action = torch.argmax(policy).item()"]
    end
    
    subgraph "Performance Monitoring"
        STEP["state, reward, done, info = env.step(action)"]
        SUCCESS_CHECK["if done and info['lives'] != 0 or info['level'] == opt.level"]
        SAVE_SUCCESS["torch.save(local_model.state_dict(), success_path)"]
    end
    
    subgraph "Termination Conditions"
        MAX_STEPS["curr_step > opt.num_max_steps"]
        ACTION_REPEAT["actions.count(actions[0]) == actions.maxlen"]
        RESET["env.reset()"]
    end
    
    CHECK_DONE --> LOAD_STATE
    LOAD_STATE --> FORWARD
    FORWARD --> SOFTMAX
    SOFTMAX --> ARGMAX
    ARGMAX --> STEP
    STEP --> SUCCESS_CHECK
    SUCCESS_CHECK --> SAVE_SUCCESS
    STEP --> MAX_STEPS
    MAX_STEPS --> ACTION_REPEAT
    ACTION_REPEAT --> RESET
    RESET --> CHECK_DONE
```

Sources: [src/process.py:25-49]()

Key features of the concurrent evaluation:
- **Model Synchronization**: Loads latest global model state on each episode start [src/process.py:28]()
- **Greedy Action Selection**: Uses `torch.argmax()` for deterministic evaluation [src/process.py:32]()
- **Success Detection**: Automatically saves models that complete levels or achieve specific conditions [src/process.py:35-36]()
- **Action Repetition Detection**: Prevents infinite loops by monitoring action patterns [src/process.py:24,40]()
- **Termination Handling**: Implements multiple termination conditions for robust evaluation [src/process.py:40-41]()

## Standalone Model Evaluation

The standalone evaluation system provides comprehensive testing of trained models with video recording capabilities for final assessment and demonstration purposes.

### Evaluation Pipeline

```mermaid
graph TD
    subgraph "Initialization"
        ARGS["get_args()"]
        SEED["torch.manual_seed(123)"]
        CREATE_ENV["create_train_env(level, video_path)"]
        LOAD_MODEL["model.load_state_dict(torch.load(model_path))"]
    end
    
    subgraph "Model Configuration"
        PPO_INIT["PPO(env.observation_space.shape[0], len(ACTION_MAPPING))"]
        CUDA_CHECK["if torch.cuda.is_available()"]
        EVAL_MODE["model.eval()"]
    end
    
    subgraph "Evaluation Loop"
        RESET["state = torch.from_numpy(env.reset())"]
        INFERENCE["logits, value = model(state)"]
        POLICY["policy = F.softmax(logits, dim=1)"]
        ACTION["action = torch.argmax(policy).item()"]
        STEP["state, reward, done, info = env.step(action)"]
        RENDER["env.render()"]
    end
    
    subgraph "Termination"
        LEVEL_CHECK["info['level'] > opt.level or done"]
        COMPLETE["Level {level} completed"]
        VIDEO_SAVE["Automatic video recording"]
    end
    
    ARGS --> SEED
    SEED --> CREATE_ENV
    CREATE_ENV --> LOAD_MODEL
    LOAD_MODEL --> PPO_INIT
    PPO_INIT --> CUDA_CHECK
    CUDA_CHECK --> EVAL_MODE
    EVAL_MODE --> RESET
    RESET --> INFERENCE
    INFERENCE --> POLICY
    POLICY --> ACTION
    ACTION --> STEP
    STEP --> RENDER
    RENDER --> LEVEL_CHECK
    LEVEL_CHECK --> COMPLETE
    STEP --> VIDEO_SAVE
    LEVEL_CHECK --> RESET
    
    style CREATE_ENV fill:#e8f5e8
    style EVAL_MODE fill:#e1f5fe
    style VIDEO_SAVE fill:#f3e5f5
```

Sources: [test.py:22-46]()

### Configuration and Parameters

The standalone evaluation accepts the following command-line parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--level` | `1` | Game level to evaluate |
| `--saved_path` | `"trained_models"` | Directory containing trained model files |
| `--output_path` | `"output"` | Directory for generated performance videos |

Sources: [test.py:12-19]()

### Model Loading Strategy

The evaluation system implements robust model loading with automatic device detection:

```mermaid
graph LR
    subgraph "Device Detection"
        CUDA_AVAILABLE["torch.cuda.is_available()"]
    end
    
    subgraph "CUDA Path"
        CUDA_LOAD["torch.load(model_path)"]
        CUDA_DEVICE["model.cuda()"]
    end
    
    subgraph "CPU Path"
        CPU_LOAD["torch.load(model_path, map_location=lambda storage, loc: storage)"]
        CPU_DEVICE["CPU execution"]
    end
    
    subgraph "Model State"
        MODEL_FILE["trained_models/ppo_contra_level{level}"]
        EVAL_MODE["model.eval()"]
    end
    
    CUDA_AVAILABLE --> CUDA_LOAD
    CUDA_AVAILABLE --> CPU_LOAD
    CUDA_LOAD --> CUDA_DEVICE
    CPU_LOAD --> CPU_DEVICE
    MODEL_FILE --> CUDA_LOAD
    MODEL_FILE --> CPU_LOAD
    CUDA_DEVICE --> EVAL_MODE
    CPU_DEVICE --> EVAL_MODE
```

Sources: [test.py:25-32]()

## Performance Monitoring and Artifacts

The evaluation system generates multiple types of artifacts for performance analysis and demonstration:

### Artifact Types

| Artifact Type | Location | Purpose | Generated By |
|---------------|----------|---------|--------------|
| **Success Models** | `trained_models/ppo_contra_success_{lives}` | Models that achieved specific milestones | Concurrent evaluation |
| **Performance Videos** | `output/video_{level}.mp4` | Gameplay recordings | Standalone evaluation |
| **Console Output** | Terminal | Level completion notifications | Both modes |

### Video Recording Integration

The evaluation system automatically records gameplay videos through the environment wrapper system:

```mermaid
graph TD
    subgraph "Environment Creation"
        CREATE_ENV["create_train_env(level, video_path)"]
        MONITOR_WRAPPER["Monitor wrapper"]
        VIDEO_PATH["output/video_{level}.mp4"]
    end
    
    subgraph "Recording Process"
        ENV_STEP["env.step(action)"]
        FRAME_CAPTURE["Automatic frame capture"]
        VIDEO_ENCODING["MP4 encoding"]
    end
    
    subgraph "Playback Loop"
        RENDER["env.render()"]
        VISUAL_DISPLAY["Real-time display"]
        RECORDING["Simultaneous recording"]
    end
    
    CREATE_ENV --> MONITOR_WRAPPER
    MONITOR_WRAPPER --> VIDEO_PATH
    VIDEO_PATH --> ENV_STEP
    ENV_STEP --> FRAME_CAPTURE
    FRAME_CAPTURE --> VIDEO_ENCODING
    ENV_STEP --> RENDER
    RENDER --> VISUAL_DISPLAY
    VISUAL_DISPLAY --> RECORDING
    
    style VIDEO_PATH fill:#f3e5f5
    style FRAME_CAPTURE fill:#e8f5e8
    style RECORDING fill:#e1f5fe
```

Sources: [test.py:24](), [src/process.py:38]()

## Integration with Training System

The evaluation system integrates seamlessly with the training pipeline through shared memory and multiprocessing:

### Process Communication

```mermaid
graph TD
    subgraph "Training Process"
        TRAIN_MAIN["train.py:train()"]
        GLOBAL_MODEL["PPO Global Model"]
        SHARE_MEMORY["model.share_memory()"]
    end
    
    subgraph "Process Management"
        MP_CONTEXT["mp.get_context('spawn')"]
        PROCESS_START["process.start()"]
        PROCESS_TARGET["target=test"]
    end
    
    subgraph "Evaluation Process"
        TEST_FUNC["src/process.py:test()"]
        LOCAL_MODEL["PPO Local Model"]
        STATE_SYNC["Periodic state synchronization"]
    end
    
    subgraph "Shared Resources"
        MODEL_PARAMS["Model parameters"]
        CUDA_MEMORY["GPU memory"]
        FILE_SYSTEM["Checkpoint files"]
    end
    
    TRAIN_MAIN --> SHARE_MEMORY
    SHARE_MEMORY --> MP_CONTEXT
    MP_CONTEXT --> PROCESS_START
    PROCESS_START --> PROCESS_TARGET
    PROCESS_TARGET --> TEST_FUNC
    TEST_FUNC --> LOCAL_MODEL
    LOCAL_MODEL --> STATE_SYNC
    STATE_SYNC --> GLOBAL_MODEL
    
    GLOBAL_MODEL --> MODEL_PARAMS
    MODEL_PARAMS --> CUDA_MEMORY
    CUDA_MEMORY --> FILE_SYSTEM
    FILE_SYSTEM --> LOCAL_MODEL
    
    style SHARE_MEMORY fill:#e8f5e8
    style STATE_SYNC fill:#e1f5fe
    style CUDA_MEMORY fill:#fff3e0
```

Sources: [train.py:54-62](), [src/process.py:12]()

The evaluation system provides essential feedback mechanisms for monitoring training progress and validating model performance across both development and production scenarios.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides practical instructions for using the Contra-PPO-pytorch system to train and test PPO agents. It covers the primary workflows, command-line interfaces, and configuration options needed to operate the system effectively.

For detailed environment setup instructions, see [Environment Setup](#2.1). For in-depth technical details about the training pipeline, see [Training Pipeline](#3.3). For information about generated artifacts, see [Artifacts & Output](#5).

## Overview

The system provides two primary execution modes through Python scripts:

| Mode | Script | Purpose |
|------|--------|---------|
| Training | `train.py` | Train a PPO agent on specified game level |
| Testing | `test.py` | Evaluate a trained model and generate performance video |

Both scripts support command-line arguments for configuration and can be executed within Docker containers for consistent environments.

## Basic Usage Patterns

### Training Workflow

The training workflow involves running the `train.py` script with appropriate parameters:

```bash
python train.py --level 1 --lr 1e-4
```

**Training Usage Workflow**
```mermaid
graph LR
    START["Start Training"] --> ARGS["Parse Arguments"]
    ARGS --> ENV["Initialize MultipleEnvironments"]
    ENV --> MODEL["Create PPO Model"]
    MODEL --> PROCESS["Launch Test Process"]
    PROCESS --> LOOP["Training Loop"]
    LOOP --> SAVE["Save Model Checkpoint"]
    SAVE --> LOOP
    LOOP --> END["Training Complete"]
```

### Testing Workflow

The testing workflow evaluates a trained model and generates video output:

```bash
python test.py --level 1
```

**Testing Usage Workflow**
```mermaid
graph LR
    START["Start Testing"] --> ARGS["Parse Arguments"]
    ARGS --> ENV["Create Test Environment"]
    ENV --> LOAD["Load Trained Model"]
    LOAD --> EVAL["Evaluation Loop"]
    EVAL --> VIDEO["Generate MP4 Video"]
    VIDEO --> END["Testing Complete"]
```

Sources: [README.md:19-24](), [test.py:1-51](), [train.py:1-153]()

## Command Line Interface

### Training Parameters

The `train.py` script accepts multiple configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--level` | int | 1 | Game level to train on |
| `--lr` | float | 1e-4 | Learning rate for optimizer |
| `--gamma` | float | 0.9 | Discount factor for rewards |
| `--tau` | float | 1.0 | Parameter for GAE calculation |
| `--beta` | float | 0.01 | Entropy coefficient |
| `--epsilon` | float | 0.2 | Clipped surrogate objective parameter |
| `--batch_size` | int | 128 | Training batch size |
| `--num_epochs` | int | 10 | Training epochs per update |
| `--num_local_steps` | int | 128 | Steps before model update |
| `--num_processes` | int | 32 | Number of parallel environments |
| `--save_interval` | int | 200 | Episodes between model saves |

### Testing Parameters

The `test.py` script uses a simpler parameter set:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--level` | int | 1 | Game level to test |
| `--saved_path` | str | "trained_models" | Directory containing saved models |
| `--output_path` | str | "output" | Directory for output videos |

**Command Line Argument Processing**
```mermaid
graph TD
    CLI["Command Line Input"] --> PARSER["argparse.ArgumentParser"]
    PARSER --> TRAIN_ARGS["Training Arguments"]
    PARSER --> TEST_ARGS["Testing Arguments"]
    
    TRAIN_ARGS --> LEVEL["--level"]
    TRAIN_ARGS --> LR["--lr"]
    TRAIN_ARGS --> GAMMA["--gamma"]
    TRAIN_ARGS --> PROCESSES["--num_processes"]
    TRAIN_ARGS --> SAVE_INT["--save_interval"]
    
    TEST_ARGS --> TEST_LEVEL["--level"]
    TEST_ARGS --> SAVED_PATH["--saved_path"]
    TEST_ARGS --> OUTPUT_PATH["--output_path"]
```

Sources: [train.py:20-42](), [test.py:12-19]()

## Execution Modes

### Direct Python Execution

Both scripts can be executed directly in environments with proper dependencies:

```bash
# Training example
python train.py --level 1 --lr 1e-4 --num_processes 16

# Testing example  
python test.py --level 1 --saved_path trained_models --output_path output
```

### Docker Execution

For consistent environments, use the provided Docker container:

```bash
# Build Docker image
sudo docker build --network=host -t ppo .

# Run container with GPU support
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo

# Execute scripts within container
python train.py --level 1 --lr 1e-4
python test.py --level 1
```

**Docker Execution Flow**
```mermaid
graph TD
    BUILD["docker build -t ppo ."] --> IMAGE["PPO Docker Image"]
    IMAGE --> RUN["docker run --runtime=nvidia"]
    RUN --> CONTAINER["Running Container"]
    CONTAINER --> TRAIN_SCRIPT["python train.py"]
    CONTAINER --> TEST_SCRIPT["python test.py"]
    TRAIN_SCRIPT --> MODELS["trained_models/"]
    TEST_SCRIPT --> VIDEOS["output/video_*.mp4"]
```

Sources: [README.md:26-42]()

## File System Integration

### Model Persistence

Training automatically saves model checkpoints to the `trained_models/` directory:

- **Filename pattern**: `ppo_contra_level{level_number}`
- **Save frequency**: Every 200 episodes (configurable via `--save_interval`)
- **Format**: PyTorch state dictionary

### Video Output

Testing generates performance videos in the `output/` directory:

- **Filename pattern**: `video_{level_number}.mp4`
- **Content**: Agent gameplay recording
- **Purpose**: Visual evaluation of model performance

**File System Usage Pattern**
```mermaid
graph LR
    subgraph "Input Files"
        TRAIN_PY["train.py"]
        TEST_PY["test.py"]
        CONFIG["Command Line Args"]
    end
    
    subgraph "Runtime Artifacts"
        MODELS["trained_models/ppo_contra_level1"]
        LOGS["tensorboard/ppo_contra/"]
        VIDEOS["output/video_1.mp4"]
    end
    
    TRAIN_PY --> MODELS
    TRAIN_PY --> LOGS
    TEST_PY --> VIDEOS
    CONFIG --> TRAIN_PY
    CONFIG --> TEST_PY
    MODELS --> TEST_PY
```

Sources: [train.py:71-73](), [test.py:24-31](), [README.md:23-24]()

## Process Management

### Concurrent Evaluation

During training, the system launches a separate evaluation process:

```python
# From train.py
process = mp.Process(target=test, args=(opt, model, envs.num_states, envs.num_actions))
process.start()
```

This enables real-time monitoring of training progress without interrupting the main training loop.

### Multi-Environment Processing

Training utilizes multiple parallel environments managed by the `MultipleEnvironments` class:

```python
# From train.py
envs = MultipleEnvironments(opt.level, opt.num_processes)
```

**Process Architecture**
```mermaid
graph TD
    MAIN["Main Training Process"] --> MULTI_ENV["MultipleEnvironments"]
    MAIN --> TEST_PROCESS["Concurrent Test Process"]
    
    MULTI_ENV --> ENV1["Environment 1"]
    MULTI_ENV --> ENV2["Environment 2"]
    MULTI_ENV --> ENVN["Environment N"]
    
    TEST_PROCESS --> EVAL["Model Evaluation"]
    TEST_PROCESS --> VIDEO_GEN["Video Generation"]
```

Sources: [train.py:54-62](), [train.py:61-62]()

## Common Usage Scenarios

### Quick Start Training

For immediate results with default settings:

```bash
python train.py --level 1
```

### Production Training

For longer, more thorough training:

```bash
python train.py --level 1 --lr 1e-4 --num_processes 32 --save_interval 100
```

### Model Evaluation

After training completion:

```bash
python test.py --level 1
```

### Docker-based Workflow

For reproducible environments:

```bash
# Setup
sudo docker build --network=host -t ppo .
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo

# Inside container
python train.py --level 1 --lr 1e-4
python test.py --level 1
```

Sources: [README.md:19-42](), [train.py:1-153](), [test.py:1-51]()

---

# Page: Training an Agent

# Training an Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)
- [train.py](train.py)

</details>



This document provides a comprehensive guide to training a PPO (Proximal Policy Optimization) agent to play Contra NES using the training system. It covers the training command execution, hyperparameter configuration, training pipeline flow, and monitoring procedures.

For information about evaluating trained models, see [Testing a Trained Model](#4.2). For details about the underlying PPO neural network architecture, see [PPO Neural Network Model](#3.1).

## Training Command and Configuration

Training is initiated through the main training script with various configurable parameters:

```bash
python train.py --level 1 --lr 1e-4
```

The training system supports multiple command-line arguments for fine-tuning the learning process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--level` | 1 | Contra game level to train on |
| `--lr` | 1e-4 | Learning rate for Adam optimizer |
| `--gamma` | 0.9 | Discount factor for rewards |
| `--tau` | 1.0 | Parameter for GAE (Generalized Advantage Estimation) |
| `--beta` | 0.01 | Entropy coefficient for exploration |
| `--epsilon` | 0.2 | Clipping parameter for PPO surrogate objective |
| `--batch_size` | 128 | Batch size for model updates |
| `--num_epochs` | 10 | Number of optimization epochs per update |
| `--num_local_steps` | 128 | Steps collected before each model update |
| `--num_processes` | 32 | Number of parallel environments |
| `--save_interval` | 200 | Episodes between model checkpoints |

Sources: [train.py:20-41]()

## Training Pipeline Overview

The training system implements a multi-stage pipeline that combines parallel environment execution with PPO optimization:

```mermaid
graph TD
    START["Training Start"] --> INIT["Initialize Components"]
    INIT --> ENVS["MultipleEnvironments<br/>32 parallel processes"]
    INIT --> MODEL["PPO Model<br/>Actor-Critic Network"]
    INIT --> TESTPROC["Test Process<br/>Concurrent Evaluation"]
    
    ENVS --> COLLECT["Experience Collection<br/>num_local_steps=128"]
    MODEL --> COLLECT
    
    COLLECT --> STATES["states[]<br/>Game frame stacks"]
    COLLECT --> ACTIONS["actions[]<br/>Agent decisions"]
    COLLECT --> REWARDS["rewards[]<br/>Environment feedback"]
    COLLECT --> VALUES["values[]<br/>Critic predictions"]
    COLLECT --> OLDPOLICY["old_log_policies[]<br/>Action probabilities"]
    
    STATES --> GAE["GAE Calculation<br/>Advantage estimation"]
    REWARDS --> GAE
    VALUES --> GAE
    OLDPOLICY --> GAE
    
    GAE --> ADVANTAGES["advantages<br/>A(s,a) values"]
    GAE --> RETURNS["R<br/>Target returns"]
    
    ADVANTAGES --> EPOCHS["Training Epochs<br/>num_epochs=10"]
    RETURNS --> EPOCHS
    ACTIONS --> EPOCHS
    STATES --> EPOCHS
    
    EPOCHS --> BATCHES["Mini-batch Updates<br/>batch_size=128"]
    BATCHES --> LOSS["Loss Calculation<br/>Actor + Critic + Entropy"]
    LOSS --> BACKPROP["Backpropagation<br/>Gradient clipping"]
    BACKPROP --> UPDATE["Model Update<br/>Adam optimizer"]
    
    UPDATE --> CHECKPOINT{"Episode %<br/>save_interval == 0?"}
    CHECKPOINT -->|Yes| SAVE["Save Model<br/>ppo_contra_level{level}"]
    CHECKPOINT -->|No| COLLECT
    SAVE --> COLLECT
    
    TESTPROC --> EVAL["Performance Evaluation<br/>Video generation"]
    UPDATE --> TESTPROC
```

Sources: [train.py:44-148](), [src/env.py:131-154]()

## Hyperparameter Configuration

The training system uses carefully tuned hyperparameters optimized for the Contra NES environment:

### Core PPO Parameters

- **Clipping Epsilon (ε)**: Set to 0.2 for conservative policy updates [train.py:28]()
- **Entropy Coefficient (β)**: Set to 0.01 to encourage exploration [train.py:27]()
- **Learning Rate**: Default 1e-4 with Adam optimizer [train.py:24]()

### Experience Collection

- **Local Steps**: 128 steps collected before each update [train.py:31]()
- **Parallel Processes**: 32 environments running simultaneously [train.py:33]()
- **Total Experience**: 4,096 steps per update cycle (128 × 32)

### Optimization Schedule

- **Training Epochs**: 10 epochs per collected batch [train.py:30]()
- **Mini-batch Size**: 128 samples per gradient update [train.py:29]()
- **Gradient Clipping**: 0.5 norm clipping to prevent instability [train.py:145]()

Sources: [train.py:20-41]()

## Parallel Environment Processing

The training system leverages multiprocessing to accelerate experience collection through parallel environment execution:

```mermaid
graph TB
    MAIN["Main Training Process<br/>train.py"] --> MULTIENV["MultipleEnvironments<br/>num_processes=32"]
    
    MULTIENV --> CONN1["agent_conns[0]<br/>mp.Pipe()"]
    MULTIENV --> CONN2["agent_conns[1]<br/>mp.Pipe()"]
    MULTIENV --> CONNN["agent_conns[31]<br/>mp.Pipe()"]
    
    CONN1 --> PROC1["Environment Process 0<br/>create_train_env()"]
    CONN2 --> PROC2["Environment Process 1<br/>create_train_env()"]
    CONNN --> PROCN["Environment Process 31<br/>create_train_env()"]
    
    PROC1 --> RETRO1["retro.make('Contra-Nes')<br/>Level state"]
    PROC2 --> RETRO2["retro.make('Contra-Nes')<br/>Level state"]
    PROCN --> RETRON["retro.make('Contra-Nes')<br/>Level state"]
    
    RETRO1 --> WRAPPER1["CustomReward<br/>+ CustomSkipFrame"]
    RETRO2 --> WRAPPER2["CustomReward<br/>+ CustomSkipFrame"]
    RETRON --> WRAPPERN["CustomReward<br/>+ CustomSkipFrame"]
    
    WRAPPER1 --> FRAMES1["84x84 grayscale<br/>4-frame stack"]
    WRAPPER2 --> FRAMES2["84x84 grayscale<br/>4-frame stack"]
    WRAPPERN --> FRAMESN["84x84 grayscale<br/>4-frame stack"]
    
    FRAMES1 --> COLLECT["Experience Collection<br/>Parallel execution"]
    FRAMES2 --> COLLECT
    FRAMESN --> COLLECT
```

Each environment process operates independently, executing the game loop and applying environment wrappers for frame processing and reward shaping. The main training process coordinates action distribution and state collection through inter-process communication.

Sources: [src/env.py:131-154](), [src/env.py:119-128]()

## Training Loop Implementation

The core training loop implements the PPO algorithm with experience collection and model optimization phases:

### Experience Collection Phase

The training loop collects experiences over `num_local_steps` iterations:

1. **State Processing**: Current game states are fed to the PPO model [train.py:82-83]()
2. **Action Selection**: Policy distribution sampling with categorical sampling [train.py:85-87]()
3. **Environment Interaction**: Actions sent to parallel environments [train.py:92-94]()
4. **Experience Storage**: States, actions, rewards, and values collected [train.py:96-107]()

### Advantage Calculation

Generalized Advantage Estimation (GAE) computes advantage values for policy updates:

```python
# GAE computation with bootstrap values
gae = gae * opt.gamma * opt.tau
gae = gae + reward + opt.gamma * next_value.detach() * (1 - done) - value.detach()
```

Sources: [train.py:115-124]()

### Model Optimization

The optimization phase performs multiple epochs of gradient updates:

1. **Batch Sampling**: Random permutation of collected experiences [train.py:126]()
2. **Loss Calculation**: Actor loss (clipped surrogate) + Critic loss (smooth L1) + Entropy loss [train.py:136-142]()
3. **Gradient Updates**: Adam optimizer with gradient clipping [train.py:143-146]()

Sources: [train.py:125-147]()

## Model Checkpointing and Monitoring

The training system implements automatic checkpointing and concurrent evaluation:

### Checkpointing Strategy

- **Save Frequency**: Every 200 episodes [train.py:34]()
- **File Format**: PyTorch state dictionary [train.py:72-73]()
- **Naming Convention**: `ppo_contra_level{level}` [train.py:73]()
- **Storage Location**: `trained_models/` directory [train.py:37]()

### Concurrent Evaluation

A separate test process runs alongside training to monitor performance:

- **Process Creation**: Spawned using multiprocessing [train.py:61-62]()
- **Evaluation Function**: `test` function from `src.process` [train.py:12]()
- **Shared Memory**: Model parameters shared between processes [train.py:59]()

Sources: [train.py:61-62](), [train.py:71-74]()

## Code Structure Reference

The training system coordinates multiple code components to implement the PPO algorithm:

```mermaid
graph TB
    subgraph "Training Entry Point"
        TRAINPY["train.py<br/>Main training script"]
        GETARGS["get_args()<br/>Argument parsing"]
        TRAINMAIN["train()<br/>Main training loop"]
    end
    
    subgraph "Environment System"
        ENVPY["src/env.py<br/>Environment management"]
        MULTIENV["MultipleEnvironments<br/>Parallel coordination"]
        CREATEENV["create_train_env()<br/>Environment factory"]
        CUSTOMREWARD["CustomReward<br/>Reward shaping"]
        CUSTOMSKIP["CustomSkipFrame<br/>Frame stacking"]
    end
    
    subgraph "Model System"
        MODELPY["src/model.py<br/>Neural network"]
        PPOCLASS["PPO<br/>Actor-Critic model"]
    end
    
    subgraph "Evaluation System"
        PROCESSPY["src/process.py<br/>Testing utilities"]
        TESTFUNC["test()<br/>Evaluation function"]
    end
    
    TRAINPY --> GETARGS
    TRAINPY --> TRAINMAIN
    
    TRAINMAIN --> MULTIENV
    TRAINMAIN --> PPOCLASS
    TRAINMAIN --> TESTFUNC
    
    MULTIENV --> CREATEENV
    CREATEENV --> CUSTOMREWARD
    CREATEENV --> CUSTOMSKIP
    
    GETARGS --> TRAINMAIN
    PPOCLASS --> TRAINMAIN
    TESTFUNC --> PPOCLASS
```

The training system follows a clear separation of concerns with dedicated modules for environment management, model implementation, and evaluation utilities.

Sources: [train.py:1-153](), [src/env.py:1-154]()

---

# Page: Testing a Trained Model

# Testing a Trained Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/process.py](src/process.py)
- [test.py](test.py)

</details>



This document explains how to evaluate trained PPO models on the Contra NES game environment. It covers loading saved model checkpoints, running inference, and generating performance videos to assess agent behavior.

For information about training new models, see [Training an Agent](#4.1). For details about the generated video artifacts, see [Performance Videos](#5.2).

## Purpose and Scope

The testing system allows you to:
- Load trained PPO model checkpoints from disk
- Run inference on specific game levels
- Generate MP4 videos showing agent performance
- Evaluate model behavior and completion rates

## Basic Usage

The primary interface for testing trained models is the `test.py` script:

```bash
python test.py --level 1
```

This command loads the trained model for level 1 and runs inference while recording gameplay video.

**Sources:** [README.md:23-24](), [test.py:48-50]()

## Command Line Arguments

The test script accepts the following parameters:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--level` | int | 1 | Game level to test (1-8) |
| `--saved_path` | str | "trained_models" | Directory containing model checkpoints |
| `--output_path` | str | "output" | Directory for generated video files |

**Sources:** [test.py:12-19]()

## Model Loading Process

### Test Workflow

```mermaid
graph TD
    START["python test.py"] --> ARGS["get_args()"]
    ARGS --> ENV["create_train_env(level, video_path)"]
    ENV --> MODEL["PPO(observation_space, action_space)"]
    MODEL --> CUDA_CHECK{"torch.cuda.is_available()"}
    
    CUDA_CHECK -->|Yes| LOAD_GPU["model.load_state_dict(torch.load(checkpoint))"]
    CUDA_CHECK -->|No| LOAD_CPU["model.load_state_dict(torch.load(checkpoint, map_location))"]
    
    LOAD_GPU --> CUDA_MOVE["model.cuda()"]
    LOAD_CPU --> EVAL_MODE["model.eval()"]
    CUDA_MOVE --> EVAL_MODE
    
    EVAL_MODE --> RESET["env.reset()"]
    RESET --> INFERENCE_LOOP["Inference Loop"]
    
    INFERENCE_LOOP --> FORWARD["model(state)"]
    FORWARD --> SOFTMAX["F.softmax(logits)"]
    SOFTMAX --> ACTION["torch.argmax(policy)"]
    ACTION --> STEP["env.step(action)"]
    STEP --> RENDER["env.render()"]
    RENDER --> CHECK_DONE{"done or level completed?"}
    
    CHECK_DONE -->|No| FORWARD
    CHECK_DONE -->|Yes| COMPLETE["Level completed"]
```

The model loading process handles both GPU and CPU inference modes. For GPU inference, the checkpoint is loaded directly and the model is moved to CUDA. For CPU inference, the checkpoint is loaded with `map_location` to handle GPU-trained models on CPU-only systems.

**Sources:** [test.py:22-32]()

## Inference Loop

### Core Inference Process

```mermaid
graph LR
    STATE["state: torch.Tensor"] --> MODEL["PPO.forward()"]
    MODEL --> LOGITS["logits: policy outputs"]
    MODEL --> VALUE["value: state value estimate"]
    
    LOGITS --> SOFTMAX["F.softmax(logits, dim=1)"]
    SOFTMAX --> POLICY["policy: action probabilities"]
    POLICY --> ARGMAX["torch.argmax(policy)"]
    ARGMAX --> ACTION["action: selected action"]
    
    ACTION --> ENV_STEP["env.step(action)"]
    ENV_STEP --> NEW_STATE["next_state"]
    ENV_STEP --> REWARD["reward"]
    ENV_STEP --> DONE["done"]
    ENV_STEP --> INFO["info"]
    
    NEW_STATE --> STATE
```

The inference loop uses greedy action selection, always choosing the action with the highest probability. This differs from training where actions are sampled from the policy distribution.

**Sources:** [test.py:34-42]()

## Video Generation

The test environment automatically records gameplay video by specifying the output path during environment creation:

```python
env = create_train_env(opt.level, "{}/video_{}.mp4".format(opt.output_path, opt.level))
```

The video file is saved to `output/video_{level}.mp4` and contains the complete gameplay session from environment reset to level completion or termination.

**Sources:** [test.py:24]()

## Performance Evaluation

### Completion Criteria

The test loop terminates when either:
- The agent completes the target level (`info["level"] > opt.level`)
- The environment signals done (agent dies or fails)

```python
if info["level"] > opt.level or done:
    print("Level {} completed".format(opt.level))
    break
```

### Test Process During Training

The system also includes a concurrent evaluation process used during training:

```mermaid
graph TD
    GLOBAL_MODEL["global_model: shared parameters"] --> TEST_FUNC["test() function"]
    TEST_FUNC --> LOCAL_MODEL["local_model: PPO instance"]
    LOCAL_MODEL --> LOAD_STATE["load_state_dict(global_model)"]
    
    LOAD_STATE --> INFERENCE["inference with current model"]
    INFERENCE --> SUCCESS_CHECK{"level completed?"}
    SUCCESS_CHECK -->|Yes| SAVE_SUCCESS["save successful model"]
    SUCCESS_CHECK -->|No| CONTINUE["continue testing"]
    
    SAVE_SUCCESS --> CHECKPOINT["ppo_contra_success_{lives}"]
    CONTINUE --> STEP_LIMIT{"max steps reached?"}
    STEP_LIMIT -->|Yes| RESET["reset environment"]
    STEP_LIMIT -->|No| INFERENCE
```

This process continuously evaluates the model during training and saves successful checkpoints when the agent completes levels.

**Sources:** [src/process.py:12-49]()

## Docker Environment Considerations

When running tests in Docker, there are specific considerations for rendering:

- The `env.render()` call may cause issues in Docker environments
- Comment out `env.render()` in [test.py:42]() when using Docker
- Video recording will still function properly
- The MP4 output file will be generated regardless of rendering issues

This is mentioned in the README as a known Docker limitation that doesn't affect core functionality.

**Sources:** [README.md:42]()

## File Structure

The testing system expects the following directory structure:

```
├── trained_models/
│   ├── ppo_contra_level1    # Model checkpoint for level 1
│   ├── ppo_contra_level2    # Model checkpoint for level 2
│   └── ...
├── output/
│   ├── video_1.mp4          # Generated test video for level 1
│   ├── video_2.mp4          # Generated test video for level 2
│   └── ...
└── test.py                  # Main test script
```

**Sources:** [test.py:16-17](), [test.py:27-31]()

---

# Page: Artifacts & Output

# Artifacts & Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [output/video_1.mp4](output/video_1.mp4)
- [trained_models/ppo_contra_level1](trained_models/ppo_contra_level1)

</details>



This document provides an overview of the various artifacts and output files generated by the Contra-PPO-pytorch system during training and evaluation. The system produces two primary categories of artifacts: trained model files for persistence and reuse, and performance videos for evaluation and monitoring.

For detailed information about trained model formats and usage, see [Trained Model Artifacts](#5.1). For specifics about video generation and interpretation, see [Performance Videos](#5.2).

## Artifact Types Overview

The system generates several types of artifacts during its operation:

| Artifact Type | Purpose | Generated By | Default Location |
|---------------|---------|--------------|------------------|
| Model Checkpoints | Persistent storage of trained neural network weights | `train.py` | `trained_models/` |
| Performance Videos | Visual evaluation of agent gameplay | `test.py` via `src/process.py` | `output/` |
| TensorBoard Logs | Training metrics and monitoring data | `train.py` | Training logs directory |
| Temporary States | Intermediate training states and buffers | Runtime only | Memory |

## Artifact Generation Pipeline

The following diagram shows how different components of the system generate artifacts:

```mermaid
graph TD
    subgraph "Training Process"
        TRAIN_PY["train.py"]
        MODEL_PY["src/model.py"]
        ENV_PY["src/env.py"]
        MULTIENV["MultipleEnvironments"]
    end
    
    subgraph "Testing Process"
        TEST_PY["test.py"]
        PROCESS_PY["src/process.py"]
        MONITOR["Monitor Wrapper"]
    end
    
    subgraph "Model Artifacts"
        CHECKPOINT["Model Checkpoints"]
        PPO_MODEL["ppo_contra_level1"]
        OPTIMIZER["Optimizer State"]
    end
    
    subgraph "Video Artifacts"
        MP4_FILES["video_1.mp4"]
        GAMEPLAY["Gameplay Recording"]
        PERFORMANCE["Performance Metrics"]
    end
    
    subgraph "Log Artifacts"
        TENSORBOARD["TensorBoard Logs"]
        METRICS["Training Metrics"]
        REWARDS["Reward Curves"]
    end
    
    TRAIN_PY --> CHECKPOINT
    MODEL_PY --> PPO_MODEL
    TRAIN_PY --> OPTIMIZER
    TRAIN_PY --> TENSORBOARD
    
    TEST_PY --> PROCESS_PY
    PROCESS_PY --> MONITOR
    MONITOR --> MP4_FILES
    MONITOR --> GAMEPLAY
    
    MULTIENV --> METRICS
    ENV_PY --> REWARDS
    
    CHECKPOINT --> PPO_MODEL
    GAMEPLAY --> PERFORMANCE
    METRICS --> TENSORBOARD
    REWARDS --> TENSORBOARD
```

Sources: Based on system architecture diagrams and training pipeline flow.

## Directory Structure

The artifact directory structure follows a standardized layout:

```mermaid
graph TD
    subgraph "Project Root"
        ROOT["/Contra-PPO-pytorch"]
    end
    
    subgraph "Model Storage"
        TRAINED_DIR["trained_models/"]
        LEVEL1_DIR["ppo_contra_level1/"]
        MODEL_FILE["model.pth"]
        OPTIMIZER_FILE["optimizer.pth"]
        CONFIG_FILE["config.json"]
    end
    
    subgraph "Video Output"
        OUTPUT_DIR["output/"]
        VIDEO_1["video_1.mp4"]
        VIDEO_N["video_N.mp4"]
        EVAL_LOGS["evaluation_logs.txt"]
    end
    
    subgraph "Training Logs"
        LOGS_DIR["logs/"]
        TENSORBOARD_DIR["tensorboard/"]
        EVENTS_FILE["events.out.tfevents"]
    end
    
    ROOT --> TRAINED_DIR
    ROOT --> OUTPUT_DIR
    ROOT --> LOGS_DIR
    
    TRAINED_DIR --> LEVEL1_DIR
    LEVEL1_DIR --> MODEL_FILE
    LEVEL1_DIR --> OPTIMIZER_FILE
    LEVEL1_DIR --> CONFIG_FILE
    
    OUTPUT_DIR --> VIDEO_1
    OUTPUT_DIR --> VIDEO_N
    OUTPUT_DIR --> EVAL_LOGS
    
    LOGS_DIR --> TENSORBOARD_DIR
    TENSORBOARD_DIR --> EVENTS_FILE
```

Sources: Inferred from system architecture diagrams and deployment patterns.

## Artifact Lifecycle

The system follows a predictable lifecycle for artifact generation:

### Training Phase
- **Initialization**: Creates directory structure if not present
- **Periodic Checkpointing**: Saves model state every 200 episodes via `train.py`
- **Continuous Logging**: Writes training metrics to TensorBoard logs
- **Final Persistence**: Saves complete model state upon training completion

### Evaluation Phase  
- **Model Loading**: Loads trained model from `trained_models/` directory
- **Performance Recording**: Generates MP4 videos via `Monitor` wrapper in `src/env.py`
- **Concurrent Evaluation**: Runs evaluation process during training via `src/process.py`
- **Output Generation**: Saves videos to `output/` directory

## File Format Specifications

### Model Checkpoints
- **Format**: PyTorch `.pth` files containing serialized tensors
- **Contents**: Neural network weights, optimizer state, training metadata
- **Compression**: Uncompressed binary format for fast loading
- **Versioning**: Timestamped filenames for version control

### Video Files
- **Format**: MP4 container with H.264 video codec
- **Resolution**: Matches game resolution (typically 240x224 upscaled)
- **Frame Rate**: 60 FPS matching NES frame rate
- **Audio**: Optional, depends on environment configuration

### Log Files
- **Format**: TensorBoard event files for metrics visualization
- **Contents**: Scalar metrics, histograms, episode rewards
- **Frequency**: Updated every training step
- **Retention**: Persistent across training sessions

## Usage Patterns

### Model Persistence
```bash
# Models saved automatically during training
python train.py --level 1 --lr 1e-4
# Creates: trained_models/ppo_contra_level1/
```

### Video Generation
```bash
# Videos generated during testing
python test.py --level 1
# Creates: output/video_1.mp4
```

### Artifact Inspection
- Model files can be loaded using `torch.load()`
- Videos can be viewed with any MP4-compatible player
- Logs can be visualized using TensorBoard

Sources: [train.py](), [test.py](), [src/model.py](), [src/process.py](), [src/env.py]()

---

# Page: Trained Model Artifacts

# Trained Model Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.py](test.py)
- [train.py](train.py)
- [trained_models/ppo_contra_level1](trained_models/ppo_contra_level1)

</details>



This document describes the trained model artifacts generated by the PPO training system, including their format, storage locations, and usage. These artifacts contain the learned neural network parameters that enable the AI agent to play Contra NES.

For information about performance videos generated during testing, see [Performance Videos](#5.2).

## Overview

The system generates trained model artifacts as PyTorch state dictionaries containing the parameters of the PPO neural network. These artifacts enable model persistence, allowing trained agents to be saved during training and loaded later for inference or further training.

## File Format and Structure

### Model State Dictionary Format

The trained models are saved as PyTorch state dictionaries using `torch.save()`. Each artifact contains the complete set of learned parameters for the PPO neural network, including:

- Convolutional layer weights and biases
- Actor head parameters (policy network)
- Critic head parameters (value network)
- All intermediate layer parameters

### Naming Convention

Model artifacts follow a standardized naming pattern:

```
ppo_contra_level{level_number}
```

Where `{level_number}` corresponds to the Contra game level the model was trained on.

**Model Artifact Naming Structure**
```mermaid
graph LR
    PREFIX["ppo_contra_level"] --> LEVEL["level number"]
    LEVEL --> EXAMPLES["Examples:<br/>ppo_contra_level1<br/>ppo_contra_level2<br/>ppo_contra_level3"]
    
    style PREFIX fill:#f9f9f9
    style LEVEL fill:#f9f9f9  
    style EXAMPLES fill:#f9f9f9
```

Sources: [train.py:72-73](), [test.py:27](), [test.py:30]()

## Storage and Organization

### Default Storage Location

Model artifacts are stored in the `trained_models` directory by default. This location can be configured via command-line arguments in both training and testing scripts.

### Directory Structure

```
trained_models/
├── ppo_contra_level1
├── ppo_contra_level2
└── ppo_contra_level3
```

**Artifact Storage Architecture**
```mermaid
graph TD
    TRAIN["train.py"] --> SAVE["torch.save()"]
    TEST["test.py"] --> LOAD["torch.load()"]
    
    SAVE --> MODELS["trained_models/"]
    MODELS --> LEVEL1["ppo_contra_level1"]
    MODELS --> LEVEL2["ppo_contra_level2"]
    MODELS --> LEVELN["ppo_contra_level{n}"]
    
    LEVEL1 --> LOAD
    LEVEL2 --> LOAD
    LEVELN --> LOAD
    
    LOAD --> INFERENCE["Model Inference"]
    
    style TRAIN fill:#f9f9f9
    style TEST fill:#f9f9f9
    style SAVE fill:#f9f9f9
    style LOAD fill:#f9f9f9
    style MODELS fill:#f9f9f9
```

Sources: [train.py:37](), [test.py:16](), [train.py:52-53]()

## Artifact Creation Process

### Training Checkpoint System

During training, model artifacts are created automatically at regular intervals using a checkpoint system. The default save interval is every 200 episodes, though this can be configured.

**Model Checkpoint Creation Flow**
```mermaid
graph TD
    EPISODE["curr_episode"] --> CHECK{"curr_episode % save_interval == 0"}
    CHECK -->|True| SAVE["torch.save(model.state_dict())"]
    CHECK -->|False| CONTINUE["Continue Training"]
    
    SAVE --> PATH["'{}/ppo_contra_level{}'.format(saved_path, level)"]
    PATH --> DISK["Save to trained_models/"]
    
    CONTINUE --> EPISODE
    DISK --> EPISODE
    
    style CHECK fill:#f9f9f9
    style SAVE fill:#f9f9f9
    style PATH fill:#f9f9f9
```

Sources: [train.py:71-73](), [train.py:34]()

### Save Interval Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `save_interval` | 200 | Number of episodes between model saves |
| `saved_path` | "trained_models" | Directory path for saving models |

Sources: [train.py:34](), [train.py:37]()

## Model Loading and Inference

### Device-Aware Loading

The system implements device-aware model loading to handle both CPU and GPU environments:

**Model Loading Process**
```mermaid
graph TD
    LOAD_REQUEST["Model Load Request"] --> CUDA_CHECK{"torch.cuda.is_available()"}
    
    CUDA_CHECK -->|True| GPU_LOAD["torch.load(model_path)"]
    CUDA_CHECK -->|False| CPU_LOAD["torch.load(model_path, map_location=lambda storage, loc: storage)"]
    
    GPU_LOAD --> CUDA_MOVE["model.cuda()"]
    CPU_LOAD --> EVAL_MODE["model.eval()"]
    CUDA_MOVE --> EVAL_MODE
    
    EVAL_MODE --> INFERENCE["Ready for Inference"]
    
    style CUDA_CHECK fill:#f9f9f9
    style GPU_LOAD fill:#f9f9f9
    style CPU_LOAD fill:#f9f9f9
    style EVAL_MODE fill:#f9f9f9
```

Sources: [test.py:26-32]()

### Loading Implementation Details

The model loading process handles device compatibility automatically:

```python
# GPU-enabled loading
model.load_state_dict(torch.load("{}/ppo_contra_level{}".format(opt.saved_path, opt.level)))

# CPU-only loading with device mapping
model.load_state_dict(torch.load("{}/ppo_contra_level{}".format(opt.saved_path, opt.level),
                                 map_location=lambda storage, loc: storage))
```

Sources: [test.py:27](), [test.py:30-31]()

## Compatibility and Requirements

### PyTorch Version Compatibility

Model artifacts are saved using PyTorch's native serialization format, ensuring compatibility across PyTorch versions while maintaining the standard limitations of cross-version compatibility.

### Device Transfer

The system automatically handles device transfer when loading models:

| Source Device | Target Device | Handling |
|---------------|---------------|----------|
| GPU | GPU | Direct loading |
| GPU | CPU | Automatic device mapping |
| CPU | GPU | Load then transfer to CUDA |
| CPU | CPU | Direct loading |

Sources: [test.py:26-32]()

## Usage Examples

### Command-Line Model Specification

When testing a trained model, specify the level to automatically load the corresponding artifact:

```bash
# Load and test ppo_contra_level1
python test.py --level 1

# Load and test ppo_contra_level2 from custom path
python test.py --level 2 --saved_path custom_models/
```

### Training Configuration

During training, configure the save path and interval:

```bash
# Train with custom save location and interval
python train.py --level 1 --saved_path my_models/ --save_interval 100
```

Sources: [test.py:15-16](), [train.py:34](), [train.py:37]()

## Model Architecture Persistence

The saved state dictionaries preserve the complete PPO model architecture as defined in the `PPO` class, including:

- **Feature Extraction Layers**: Convolutional layers for processing game frames
- **Actor Network**: Policy output layers for action selection
- **Critic Network**: Value estimation layers for advantage calculation

The model structure must match between training and inference phases, as the state dictionary only contains parameter values, not the architectural definition.

Sources: [test.py:25](), [train.py:56]()

---

# Page: Performance Videos

# Performance Videos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [output/video_1.mp4](output/video_1.mp4)
- [src/env.py](src/env.py)
- [test.py](test.py)

</details>



This document covers the performance videos generated by the Contra-PPO-pytorch system, which record gameplay footage of trained AI agents playing Contra NES. These videos serve as visual demonstrations of training progress and final model performance. For information about the trained model files themselves, see [Trained Model Artifacts](#5.1).

## Video Generation System

The system generates performance videos through a combination of the testing pipeline and video recording infrastructure. Videos are automatically created when running the test script with appropriate output paths configured.

### Video Recording Pipeline

```mermaid
graph TD
    TestScript["test.py"] --> CreateEnv["create_train_env()"]
    CreateEnv --> Monitor["Monitor class"]
    Monitor --> FFmpeg["ffmpeg subprocess"]
    
    TestScript --> LoadModel["PPO model loading"]
    LoadModel --> ModelEval["model.eval()"]
    
    ModelEval --> GameLoop["Game execution loop"]
    GameLoop --> FrameCapture["Frame capture"]
    FrameCapture --> Monitor
    
    Monitor --> VideoFile["output/video_X.mp4"]
    
    GameLoop --> PolicyDecision["Policy decision"]
    PolicyDecision --> ActionExecution["env.step(action)"]
    ActionExecution --> FrameCapture
```

**Video Recording Flow**
Sources: [src/env.py:26-38](), [test.py:22-46]()

### Core Components

The video recording system consists of several key components working together:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Monitor` | [src/env.py:26-38]() | Video recording management using ffmpeg |
| `test.py` | [test.py:22-46]() | Main testing script that generates videos |
| `CustomReward` | [src/env.py:49-88]() | Environment wrapper with video recording integration |
| `create_train_env` | [src/env.py:119-128]() | Environment factory with optional video recording |

## Video File Format and Storage

### File Specifications

Performance videos are stored as MP4 files with the following specifications:

- **Format**: MPEG-4 (`.mp4`)
- **Resolution**: 240x224 pixels (native NES resolution)
- **Frame Rate**: 60 FPS
- **Codec**: mpeg4
- **Location**: `output/video_{level}.mp4`

### FFmpeg Configuration

The video encoding is handled by the `Monitor` class which configures ffmpeg with specific parameters:

```mermaid
graph LR
    RawFrames["Raw RGB24 frames"] --> FFmpegPipe["ffmpeg subprocess"]
    FFmpegPipe --> MP4["video_{level}.mp4"]
    
    Config["FFmpeg Configuration"] --> FFmpegPipe
    Config --> Resolution["240x224"]
    Config --> FrameRate["60 FPS"]
    Config --> Codec["mpeg4"]
    Config --> PixelFormat["rgb24"]
```

**FFmpeg Video Processing Pipeline**
Sources: [src/env.py:29-30]()

The ffmpeg command constructed by the Monitor class includes:
- `-f rawvideo -vcodec rawvideo`: Input format specification
- `-s 240X224`: Video resolution
- `-pix_fmt rgb24`: Pixel format
- `-r 60`: Frame rate
- `-an`: No audio
- `-vcodec mpeg4`: Output codec

## Performance Video Generation Process

### Test Script Execution

The primary method for generating performance videos is through the test script:

```mermaid
graph TD
    TestStart["python test.py --level 1"] --> ArgParse["Argument parsing"]
    ArgParse --> EnvCreate["create_train_env() with video path"]
    EnvCreate --> ModelLoad["Load trained PPO model"]
    ModelLoad --> ModelEval["Set model to eval mode"]
    
    ModelEval --> GameLoop["Main game loop"]
    GameLoop --> StateProcess["Process game state"]
    StateProcess --> PolicyInference["model(state) -> logits, value"]
    PolicyInference --> ActionSelect["torch.argmax(policy)"]
    ActionSelect --> EnvStep["env.step(action)"]
    
    EnvStep --> FrameRecord["Monitor.record(frame)"]
    FrameRecord --> VideoWrite["Write to video file"]
    
    EnvStep --> CheckComplete["Check completion"]
    CheckComplete --> GameLoop
    CheckComplete --> VideoFinish["Finalize video file"]
```

**Test Script Video Generation Flow**
Sources: [test.py:22-46]()

### Frame Recording Integration

The video recording is integrated into the environment wrapper system:

```mermaid
graph TD
    EnvStep["env.step(action)"] --> CustomReward["CustomReward.step()"]
    CustomReward --> BaseEnvStep["Base environment step"]
    BaseEnvStep --> FrameCapture["Capture RGB frame"]
    
    FrameCapture --> MonitorCheck{"Monitor exists?"}
    MonitorCheck -->|Yes| RecordFrame["monitor.record(state)"]
    MonitorCheck -->|No| SkipRecord["Skip recording"]
    
    RecordFrame --> AdditionalStep["Additional env step"]
    AdditionalStep --> RecordFrame2["monitor.record(n_state)"]
    
    RecordFrame2 --> FrameProcess["process_frame()"]
    FrameProcess --> RewardCalc["Calculate reward"]
    RewardCalc --> ReturnState["Return processed state"]
```

**Environment Video Recording Integration**
Sources: [src/env.py:61-68]()

## Video Content and Interpretation

### Gameplay Elements Captured

Performance videos capture the following gameplay elements:

1. **Agent Movement**: Character movement patterns and navigation decisions
2. **Combat Actions**: Firing patterns and enemy engagement strategies
3. **Level Progression**: Advancement through game levels and checkpoint completion
4. **Performance Metrics**: Implicit score progression and survival duration

### Video Analysis Indicators

When analyzing performance videos, key indicators include:

- **Smooth Movement**: Consistent, purposeful agent movement indicates good training
- **Strategic Firing**: Appropriate weapon usage and enemy targeting
- **Level Completion**: Successfully reaching level end or progressing to next level
- **Survival Time**: Duration of gameplay before game over

## Technical Implementation Details

### Monitor Class Architecture

The `Monitor` class handles the low-level video recording:

```mermaid
graph TD
    MonitorInit["Monitor.__init__()"] --> FFmpegCmd["Build ffmpeg command"]
    FFmpegCmd --> SubprocessStart["sp.Popen(command)"]
    SubprocessStart --> PipeReady["Video pipe ready"]
    
    GameFrame["Game frame data"] --> RecordCall["monitor.record()"]
    RecordCall --> ByteWrite["pipe.stdin.write()"]
    ByteWrite --> FFmpegProcess["ffmpeg processing"]
    FFmpegProcess --> VideoFile["MP4 output"]
    
    FileNotFound["FileNotFoundError"] --> GracefulFail["Graceful degradation"]
```

**Monitor Class Video Recording System**
Sources: [src/env.py:26-38]()

### Frame Processing Pipeline

Before recording, frames undergo processing through the environment wrapper system:

- **Color Conversion**: RGB frames from retro environment
- **Resolution**: Native 240x224 NES resolution maintained
- **Frame Rate**: 60 FPS recording matches game speed
- **Buffering**: Direct pipe writing to ffmpeg subprocess

Sources: [src/env.py:36-37](), [src/env.py:62-67]()

## Usage and Configuration

### Command Line Generation

To generate performance videos:

```bash
python test.py --level 1 --output_path output
```

This creates `output/video_1.mp4` showing the trained agent's performance on Level 1.

### Programmatic Access

Video recording can be enabled programmatically through the environment factory:

```python
env = create_train_env(level=1, output_path="output/video_1.mp4")
```

The `output_path` parameter enables video recording via the Monitor class integration.

Sources: [test.py:24](), [src/env.py:119-128]()

---

# Page: Demo & Visualization

# Demo & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-1.gif](demo/video-1.gif)
- [output/video_1.mp4](output/video_1.mp4)

</details>



This document covers the demonstration and visualization capabilities of the Contra-PPO-pytorch system, including automated video generation, performance monitoring, and real-time evaluation displays. This page focuses on the visual output and demonstration features of the trained agent.

For information about the underlying training process, see [Training Pipeline](#3.3). For details about saved model artifacts, see [Trained Model Artifacts](#5.1).

## Demo Generation Pipeline

The system provides automated demonstration generation through the testing infrastructure. The primary entry point is the `test.py` script, which loads trained models and generates gameplay videos showing agent performance.

### Test Execution Flow

```mermaid
graph TD
    TESTPY["test.py<br/>Main Demo Script"]
    PROCESS["src/process.py<br/>Test Process Helper"]
    MODEL["trained_models/<br/>Model Loading"]
    ENV["src/env.py<br/>Environment Setup"]
    
    subgraph "Demo Generation"
        MONITOR["Monitor Wrapper<br/>Video Recording"]
        GAMEPLAY["Agent Gameplay<br/>Action Execution"]
        FRAMES["Frame Capture<br/>84x84 RGB Processing"]
    end
    
    subgraph "Output Generation"
        VIDEO["output/video_1.mp4<br/>Performance Video"]
        METRICS["Performance Metrics<br/>Score/Lives/Progress"]
    end
    
    TESTPY --> PROCESS
    TESTPY --> MODEL
    PROCESS --> ENV
    ENV --> MONITOR
    MONITOR --> GAMEPLAY
    GAMEPLAY --> FRAMES
    FRAMES --> VIDEO
    GAMEPLAY --> METRICS
    
    style TESTPY fill:#e1f5fe
    style PROCESS fill:#fff3e0
    style VIDEO fill:#f3e5f5
```

Sources: Based on system architecture diagrams showing test.py, src/process.py, and output/video_1.mp4 components.

### Video Recording Integration

The demonstration system integrates video recording directly into the environment wrapper chain. The `Monitor` wrapper automatically captures gameplay frames and compiles them into MP4 format.

```mermaid
graph LR
    subgraph "Environment Wrapper Chain"
        RETRO["retro.make<br/>Contra-Nes"]
        MONITOR["Monitor<br/>gym.wrappers.Monitor"]
        REWARD["CustomReward<br/>Score Processing"]
        SKIP["CustomSkipFrame<br/>Frame Stacking"]
    end
    
    subgraph "Video Pipeline"
        CAPTURE["Frame Capture<br/>RGB 84x84"]
        ENCODE["Video Encoding<br/>FFmpeg Backend"]
        OUTPUT["MP4 Output<br/>output/ Directory"]
    end
    
    RETRO --> MONITOR
    MONITOR --> REWARD
    REWARD --> SKIP
    
    MONITOR --> CAPTURE
    CAPTURE --> ENCODE
    ENCODE --> OUTPUT
    
    style MONITOR fill:#e8f5e8
    style CAPTURE fill:#fff9c4
    style OUTPUT fill:#f3e5f5
```

Sources: Based on environment processing pipeline showing Monitor wrapper and video recording functionality.

## Performance Visualization Components

The system provides multiple visualization components for monitoring agent performance during both training and testing phases.

### Real-time Evaluation System

During training, a concurrent evaluation process continuously monitors model performance and generates visualization artifacts.

| Component | Purpose | Output Format |
|-----------|---------|---------------|
| `src/process.py` | Test process coordination | Performance metrics |
| Monitor wrapper | Video recording | MP4 files |
| Concurrent evaluation | Real-time feedback | Performance videos |
| Model checkpointing | Progress tracking | Model snapshots |

### Training Progress Monitoring

The system implements concurrent evaluation that runs alongside the main training loop, providing real-time visual feedback on learning progress.

```mermaid
graph TB
    subgraph "Training Loop"
        TRAIN["train.py<br/>Main Training"]
        COLLECT["Experience Collection<br/>num_local_steps"]
        UPDATE["Model Update<br/>PPO Algorithm"]
        SAVE["Model Checkpointing<br/>Every 200 episodes"]
    end
    
    subgraph "Concurrent Evaluation"
        EVAL["Test Process<br/>src/process.py"]
        DEMO["Demo Generation<br/>Performance Video"]
        MONITOR["Performance Monitoring<br/>Score/Lives Tracking"]
    end
    
    subgraph "Visual Outputs"
        VIDEOS["output/<br/>Performance Videos"]
        METRICS["Performance Metrics<br/>Real-time Feedback"]
    end
    
    TRAIN --> COLLECT
    COLLECT --> UPDATE
    UPDATE --> SAVE
    SAVE --> COLLECT
    
    UPDATE --> EVAL
    EVAL --> DEMO
    DEMO --> MONITOR
    
    MONITOR --> VIDEOS
    MONITOR --> METRICS
    
    style EVAL fill:#e8f5e8
    style DEMO fill:#fff9c4
    style VIDEOS fill:#f3e5f5
```

Sources: Based on training pipeline flow showing concurrent evaluation and video recording components.

## Demo Command Interface

The testing system provides a command-line interface for generating demonstrations with configurable parameters.

### Test Script Parameters

The `test.py` script accepts various parameters for controlling demo generation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--level` | Game level selection | 1 |
| `--model_path` | Trained model location | `trained_models/` |
| `--output_dir` | Video output directory | `output/` |
| `--episodes` | Number of demo episodes | Configurable |

### Demo Generation Process

The demonstration generation follows a structured process that loads trained models and executes gameplay sessions with video recording enabled.

```mermaid
graph TD
    subgraph "Model Loading"
        CHECKPOINT["Model Checkpoint<br/>trained_models/ppo_contra_level1"]
        PARAMS["Model Parameters<br/>Actor-Critic Weights"]
        DEVICE["Device Selection<br/>CUDA/CPU"]
    end
    
    subgraph "Environment Setup"
        GAME["Contra NES<br/>retro.make"]
        WRAPPERS["Environment Wrappers<br/>Monitor + CustomReward"]
        RECORDING["Video Recording<br/>Monitor Configuration"]
    end
    
    subgraph "Demo Execution"
        EPISODES["Episode Loop<br/>Configurable Count"]
        INFERENCE["Model Inference<br/>Action Selection"]
        GAMEPLAY["Game Execution<br/>Environment Steps"]
        CAPTURE["Frame Capture<br/>RGB Processing"]
    end
    
    CHECKPOINT --> PARAMS
    PARAMS --> DEVICE
    DEVICE --> GAME
    GAME --> WRAPPERS
    WRAPPERS --> RECORDING
    RECORDING --> EPISODES
    EPISODES --> INFERENCE
    INFERENCE --> GAMEPLAY
    GAMEPLAY --> CAPTURE
    CAPTURE --> EPISODES
    
    style CHECKPOINT fill:#e1f5fe
    style RECORDING fill:#e8f5e8
    style CAPTURE fill:#f3e5f5
```

Sources: Based on model architecture and testing system components showing checkpoint loading and demo execution flow.

## Video Output Specifications

The system generates standardized video outputs that provide comprehensive visual documentation of agent performance.

### Output Format Standards

| Specification | Value |
|---------------|--------|
| Resolution | 84x84 (processed) |
| Frame Rate | Game-dependent |
| Format | MP4 |
| Encoding | FFmpeg backend |
| Location | `output/` directory |

### Performance Metrics Display

The generated videos include visual indicators and metrics that help evaluate agent performance:

- Game score progression
- Lives remaining
- Level completion status
- Action selection visualization
- Real-time performance indicators

Sources: Based on environment processing pipeline and video output specifications from system architecture diagrams.