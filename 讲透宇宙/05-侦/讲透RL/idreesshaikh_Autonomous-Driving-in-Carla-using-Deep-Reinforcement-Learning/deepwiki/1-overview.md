<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces the Autonomous Driving in CARLA using Deep Reinforcement Learning repository, a comprehensive implementation that combines state-of-the-art deep reinforcement learning algorithms with the CARLA urban driving simulator to create end-to-end autonomous driving capabilities.

## Purpose and Scope

This repository implements an end-to-end solution for autonomous driving that can:
- Process visual observations from a simulated environment
- Make driving decisions using reinforcement learning algorithms
- Control a vehicle within the CARLA simulator
- Avoid obstacles and navigate roads safely

The system supports two primary approaches:
- Continuous action space control using Variational Autoencoder (VAE) + Proximal Policy Optimization (PPO)
- Discrete action space control using Dueling Deep Q-Network (DDQN)

For detailed information about system architecture, see [System Architecture](#2). For installation instructions, see [Installation and Setup](#3).

Sources: [README.md:1-19]()

## System Overview

The system consists of several integrated components working together to enable autonomous driving capabilities:

```mermaid
flowchart TD
    subgraph "Core Components"
        VAE["Variational Autoencoder (VAE)"]
        PPO["Proximal Policy Optimization (PPO)"]
        DDQN["Dueling Deep Q-Network (DDQN)"]
        Env["CARLA Environment"]
    end
    
    subgraph "Driver Scripts"
        ContinuousDriver["continuous_driver.py"]
        DiscreteDriver["discrete_driver.py"]
    end
    
    subgraph "CARLA Simulator"
        World["Virtual World"]
        Vehicle["Agent Vehicle"]
        Sensors["Cameras & Sensors"]
    end
    
    ContinuousDriver --> VAE
    ContinuousDriver --> PPO
    ContinuousDriver --> Env
    
    DiscreteDriver --> VAE
    DiscreteDriver --> DDQN
    DiscreteDriver --> Env
    
    Env --> World
    Env --> Vehicle
    Env --> Sensors
    
    Sensors --> VAE
    VAE --> PPO
    VAE --> DDQN
    
    PPO --> Vehicle
    DDQN --> Vehicle
```

**Diagram: High-level system architecture showing main components and their interactions**

Sources: [README.md:43-52](), [README.md:107-112]()

## Key Components

### 1. CARLA Simulation Environment

The system uses CARLA (version 0.9.8), an open-source urban driving simulator, to create a realistic environment for training and testing autonomous driving agents. The environment provides:

- Realistic urban settings (primarily Town02 and Town07)
- Various sensors (cameras, collision detectors)
- Vehicle physics
- Traffic and pedestrians

### 2. Variational Autoencoder (VAE)

The VAE processes high-dimensional visual input (160x80 semantically segmented images) from the CARLA environment and compresses them into a lower-dimensional latent space representation. This compression helps the reinforcement learning algorithms learn more efficiently by reducing the input dimensionality.

```mermaid
flowchart LR
    subgraph "VAE Architecture"
        direction LR
        Input["Input Image\n(160x80x3)"] --> Encoder
        Encoder --> LatentSpace["Latent Space\n(Low Dimension)"]
        LatentSpace --> Decoder
        Decoder --> Output["Reconstructed Image\n(160x80x3)"]
    end
    
    subgraph "Training Process"
        direction TB
        DriveData["Collected Images\n(12,000 samples)"] --> VAETrain["VAE Training"]
        VAETrain --> FrozenVAE["Frozen VAE Weights\nfor RL Training"]
    end
```

**Diagram: VAE architecture and training process**

Sources: [README.md:91-104]()

### 3. Reinforcement Learning Agents

The system implements two types of reinforcement learning agents:

#### a. Proximal Policy Optimization (PPO)

- Used for continuous action spaces
- On-policy algorithm
- Learns to navigate routes and avoid obstacles
- Receives encoded state representations from the VAE

#### b. Dueling Deep Q-Network (DDQN)

- Used for discrete action spaces
- Off-policy algorithm
- Currently marked as "work in progress" in the repository

Sources: [README.md:56-80](), [README.md:115-136]()

## Training and Inference Pipeline

The following diagram illustrates how data flows through the system during training and inference:

```mermaid
flowchart LR
    subgraph "CARLA Simulator"
        CarlaSim["CARLA Server"]
        Sensors["Camera Sensors"]
        Vehicle["Agent Vehicle"]
    end
    
    subgraph "Data Processing"
        Images["Raw Images\n(160x80x3)"]
        VAEEncoder["VAE Encoder\n(vae.py)"]
        LatentRep["Latent Representation"]
    end
    
    subgraph "Decision Making"
        PPOAgent["PPO Agent\n(agent.py)"]
        Actions["Continuous Actions\n(Steering, Throttle, Brake)"]
    end
    
    subgraph "Environment Feedback"
        Reward["Reward Calculation"]
        NewState["New State"]
        CollisionData["Collision Data"]
    end
    
    CarlaSim --> Sensors
    Sensors --> Images
    Images --> VAEEncoder
    VAEEncoder --> LatentRep
    LatentRep --> PPOAgent
    PPOAgent --> Actions
    Actions --> Vehicle
    Vehicle --> Reward
    Vehicle --> NewState
    Vehicle --> CollisionData
    Reward --> PPOAgent
    NewState --> Images
    CollisionData --> Reward
```

**Diagram: Training and inference pipeline showing data flow between components**

Sources: [README.md:107-112](), [simulation/environment.py](), [simulation/sensors.py]()

## Repository Structure

The repository is organized into several key directories and files:

| Component | File/Directory | Description |
|-----------|----------------|-------------|
| Driver Scripts | `continuous_driver.py` | Main entry point for training/testing PPO agent (continuous actions) |
| | `discrete_driver.py` | Main entry point for training/testing DDQN agent (discrete actions) |
| Environment | `simulation/environment.py` | Core environment class with gym-inspired structure |
| | `simulation/connection.py` | Handles connection to CARLA server |
| | `simulation/sensors.py` | Implements sensor classes (camera, collision) |
| | `simulation/settings.py` | Environment configuration settings |
| VAE | `autoencoder/` | VAE implementation for state representation |
| | `encoder_init.py` | Script to use the trained encoder for latent space conversion |
| PPO | `networks/on_policy/agent.py` | PPO agent implementation |
| | `networks/on_policy/ppo.py` | PPO network architecture |
| DDQN | `networks/off_policy/ddqn/` | DDQN implementation (work in progress) |
| Configuration | `parameters.py` | Hyperparameters for all components |
| Models | `preTrained_models/` | Pre-trained model weights |
| | `checkpoints/` | Training checkpoints |
| Logs | `runs/` | Tensorboard logs |
| | `logs/` | Training metrics |

Sources: [README.md:115-136]()

## Getting Started

To use this repository, you need to:

1. Install CARLA simulator (v0.9.8) with additional maps
2. Set up the Python environment with required dependencies
3. Run the driver scripts to train or test models

For detailed setup instructions, see [Installation and Setup](#3).

For information on training new agents or using pre-trained models, see [Training and Evaluation](#10).

Sources: [README.md:22-42](), [README.md:56-80]()

---

