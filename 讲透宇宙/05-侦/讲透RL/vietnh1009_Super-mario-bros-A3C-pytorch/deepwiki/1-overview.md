<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-A3C-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Super Mario Bros A3C reinforcement learning system, a PyTorch implementation that trains autonomous agents to play Super Mario Bros using the Asynchronous Advantage Actor-Critic (A3C) algorithm. The system demonstrates deep reinforcement learning principles through parallel worker training, neural network-based decision making, and custom environment integration.

This page introduces the system's core concepts and architecture. For detailed information about specific subsystems, see [System Architecture](#2), [Training and Testing](#3), and [Demonstrations and Outputs](#4).

## System Description

The Super Mario Bros A3C system implements the asynchronous reinforcement learning algorithm introduced in "Asynchronous Methods for Deep Reinforcement Learning" to train agents that can autonomously navigate and complete Super Mario Bros levels. The system uses multiple parallel workers that explore the game environment simultaneously, sharing knowledge through a global neural network model.

The implementation focuses on simplicity and clarity while maintaining algorithmic correctness. Key capabilities include:

- Asynchronous training with multiple worker processes
- ActorCritic neural network with convolutional and LSTM layers  
- Custom environment wrappers for reward shaping and frame processing
- Video recording and demonstration generation
- Pre-trained model loading and evaluation

## System Architecture

**Main Components Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        train_py["train.py"]
        test_py["test.py"]
    end
    
    subgraph "Core Implementation [src/]"
        model_py["model.py<br/>ActorCritic class"]
        env_py["env.py<br/>create_train_env()<br/>create_test_env()"]
    end
    
    subgraph "External Dependencies"
        gym_mario["gym_super_mario_bros"]
        pytorch["PyTorch"]
        opencv["cv2"]
    end
    
    subgraph "Outputs"
        demo_videos["demo/*.gif"]
        training_videos["video_*.mp4"]
        saved_models["*.pth files"]
    end
    
    train_py --> model_py
    train_py --> env_py
    test_py --> model_py
    test_py --> env_py
    
    model_py --> pytorch
    env_py --> gym_mario
    env_py --> opencv
    
    train_py --> training_videos
    train_py --> saved_models
    test_py --> demo_videos
```

Sources: [README.md:1-67]()

**Training and Testing Workflow**

```mermaid
sequenceDiagram
    participant User
    participant train_py
    participant test_py
    participant ActorCritic
    participant create_train_env
    participant create_test_env
    participant mario_env["gym_super_mario_bros"]
    
    Note over User, mario_env: Training Workflow
    User->>train_py: "python train.py"
    train_py->>ActorCritic: "Initialize global model"
    train_py->>create_train_env: "Setup training environment"
    create_train_env->>mario_env: "Create wrapped environment"
    train_py->>train_py: "Spawn multiple workers"
    loop "Asynchronous Training"
        train_py->>mario_env: "Worker explores environment"
        mario_env->>train_py: "Return state, reward, done"
        train_py->>ActorCritic: "Update global model"
    end
    
    Note over User, mario_env: Testing Workflow  
    User->>test_py: "python test.py"
    test_py->>ActorCritic: "Load trained model"
    test_py->>create_test_env: "Setup test environment"
    create_test_env->>mario_env: "Create recording environment"
    test_py->>mario_env: "Run agent episodes"
    mario_env->>test_py: "Generate demo videos"
```

Sources: [README.md:49-51]()

## Key Components

| Component | File Location | Primary Function |
|-----------|---------------|------------------|
| Training System | `train.py` | Orchestrates A3C training with multiple workers |
| Testing System | `test.py` | Evaluates trained models and generates demos |
| Neural Network | `src/model.py` | ActorCritic implementation with CNN + LSTM |
| Environment Setup | `src/env.py` | Custom wrappers for Super Mario Bros environment |
| Demo Outputs | `demo/video_*.gif` | Visual demonstrations of agent performance |
| Training Videos | `video_*.mp4` | Recorded training sessions and results |

Sources: [README.md:1-67]()

## A3C Algorithm Implementation

The system implements the three core aspects of A3C:

**Actor-Critic Architecture**: The `ActorCritic` class combines policy learning (actor) and value estimation (critic) in a single neural network. The actor outputs action probabilities while the critic estimates state values for advantage calculation.

**Advantage Computation**: Instead of raw rewards, the system uses advantage values that compare actions against expected baseline performance, leading to more stable learning.

**Asynchronous Training**: Multiple worker processes explore different parts of the environment simultaneously, updating a shared global model to accelerate learning and reduce correlation between experiences.

Sources: [README.md:38-45]()

## Usage

The system provides two main entry points:

- **Training**: Execute `python train.py` to start A3C training with multiple workers
- **Testing**: Execute `python test.py` to evaluate trained models and generate demonstration videos

Pre-trained models are available for immediate testing, and the system generates both training progress videos and final demonstration clips showing agent performance across various Super Mario Bros levels.

Sources: [README.md:49-55]()

## Technical Requirements

The system requires:
- Python 3.6+
- PyTorch for neural network implementation
- OpenCV (cv2) for image processing
- Gym environment framework
- gym_super_mario_bros for game environment
- NumPy for numerical operations

Sources: [README.md:57-63]()

---

