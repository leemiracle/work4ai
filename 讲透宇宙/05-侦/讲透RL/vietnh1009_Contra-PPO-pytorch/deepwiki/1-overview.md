<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Contra-PPO-pytorch · page 1 Overview · fetched 2026-12-07 -->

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

