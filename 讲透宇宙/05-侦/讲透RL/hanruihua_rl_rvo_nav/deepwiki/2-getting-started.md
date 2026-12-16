<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [setup.sh](setup.sh)

</details>



This document provides step-by-step instructions for installing, configuring, and running the rl_rvo_nav reinforcement learning system for multi-robot navigation. It covers system prerequisites, installation procedures, directory structure overview, and basic usage examples to help you begin training and testing policies.

For detailed information about the training pipeline, see [Training System](#3). For policy architecture details, see [Policy Architecture](#4). For environment configuration, see [Environment System](#5).

## System Requirements

The rl_rvo_nav system requires specific dependencies and external packages to function properly. The system is built on Python 3.x and uses PyTorch for deep learning operations.

### Hardware Prerequisites

| Component | Requirement | Recommended |
|-----------|------------|-------------|
| CPU | Multi-core processor | 8+ cores for parallel training |
| RAM | 8GB minimum | 16GB+ for complex scenarios |
| Storage | 2GB free space | 10GB+ for model storage and logs |
| GPU | Optional | CUDA-compatible for faster training |

### Software Dependencies

The core dependencies are defined in the package setup configuration:

| Package | Version | Purpose |
|---------|---------|---------|
| `matplotlib` | Latest | Visualization and plotting |
| `numpy` | Latest | Numerical computations |
| `scipy` | Latest | Scientific computing |
| `transforms3d` | Latest | 3D transformations |
| `gym` | 0.20.0 | OpenAI Gym environment interface |
| `Pathlib` | Latest | Path handling utilities |
| `mpi4py` | Latest | Message Passing Interface for distributed training |

Sources: [setup.py:8-16]()

## Installation Process

### Installation Overview

```mermaid
graph TD
    CLONE["Clone Repository<br/>git clone"] --> DEPS["Install Dependencies<br/>setup.sh"]
    DEPS --> MAIN_PKG["Install Main Package<br/>pip install -e ."]
    MAIN_PKG --> GYM_PKG["Install Gym Environment<br/>pip install -e ./gym_env"]
    GYM_PKG --> EXT_SIM["Install External Simulator<br/>intelligent-robot-simulator"]
    EXT_SIM --> VERIFY["Verify Installation<br/>Import Tests"]
    
    VERIFY --> READY["System Ready<br/>for Training/Testing"]
```

Sources: [setup.sh:1-4]()

### Step 1: Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/hanruihua/rl_rvo_nav.git
cd rl_rvo_nav
```

### Step 2: Automated Installation

The system provides an automated installation script that handles package dependencies:

```bash
chmod +x setup.sh
./setup.sh
```

This script performs two critical installation steps:
1. Installs the main `rl_rvo_nav` package in development mode
2. Installs the `gym_env` package containing the multi-robot navigation environment

Sources: [setup.sh:2-3]()

### Step 3: Manual Installation (Alternative)

If you prefer manual installation or need to troubleshoot, you can install packages individually:

```bash
# Install main package
pip install -e .

# Install gym environment package
pip install -e ./gym_env
```

### Step 4: External Simulator Installation

The system depends on the `intelligent-robot-simulator` package (version 2.5) for physics simulation and rendering. Install it according to its documentation:

```bash
# Follow intelligent-robot-simulator installation guide
# This is required for the environment to function properly
```

## Package Structure Overview

### Core Package Architecture

```mermaid
graph TB
    subgraph "rl_rvo_nav Package"
        SETUP["setup.py<br/>Package Configuration"]
        MAIN_PKG["rl_rvo_nav<br/>Main Package Module"]
    end
    
    subgraph "gym_env Package"
        GYM_SETUP["gym_env/setup.py<br/>Environment Package Config"]
        MRNAV["gym_env/mrnav<br/>Multi-robot Navigation Environment"]
        IR_GYM["gym_env/ir_gym<br/>Core Simulation Engine"]
        RVO_SYSTEM["gym_env/reciprocal_vel_obs<br/>RVO Collision Avoidance"]
    end
    
    subgraph "Training Components"
        TRAIN_S1["train_process_s1.py<br/>Stage 1 Training Script"]
        TRAIN_S2["train_process.py<br/>Stage 2 Training Script"]
        MULTI_PPO["multi_ppo<br/>PPO Algorithm Implementation"]
        RNN_AC["rnn_ac<br/>Actor-Critic Policy"]
    end
    
    subgraph "Testing Components"
        POLICY_TEST["policy_test.py<br/>Policy Testing Script"]
        POST_TRAIN["post_train<br/>Evaluation Engine"]
        PRETRAINED["model_save/<br/>Pre-trained Models"]
    end
    
    SETUP --> MAIN_PKG
    GYM_SETUP --> MRNAV
    MRNAV --> IR_GYM
    IR_GYM --> RVO_SYSTEM
    
    TRAIN_S1 --> MULTI_PPO
    TRAIN_S2 --> MULTI_PPO
    MULTI_PPO --> RNN_AC
    MULTI_PPO --> MRNAV
    
    POLICY_TEST --> POST_TRAIN
    POST_TRAIN --> MRNAV
    PRETRAINED --> POST_TRAIN
```

Sources: [setup.py:4-6]()

## Directory Structure

After successful installation, your directory structure should include:

| Directory/File | Purpose |
|----------------|---------|
| `train_process_s1.py` | Stage 1 training script (4 robots) |
| `train_process.py` | Stage 2 training script (10 robots) |
| `policy_test.py` | Policy testing and evaluation |
| `multi_ppo/` | PPO algorithm implementation |
| `rnn_ac/` | RNN-based actor-critic policy |
| `gym_env/` | Gym environment package |
| `model_save/` | Trained model storage |
| `world_config/` | Environment configuration files |
| `setup.py` | Main package configuration |
| `setup.sh` | Installation script |

## Verification

### Import Test

Verify the installation by testing core imports in a Python session:

```python
# Test main package import
import rl_rvo_nav

# Test gym environment registration
import gym
env = gym.make('mrnav-v1')

# Test core components
from multi_ppo import multi_ppo
from rnn_ac import rnn_ac
```

### Environment Test

Test the multi-robot navigation environment:

```python
import gym
import gym_env.mrnav

# Create environment instance
env = gym.make('mrnav-v1')

# Test basic environment operations
observation = env.reset()
action = env.action_space.sample()
next_obs, reward, done, info = env.step(action)

print(f"Observation shape: {observation.shape}")
print(f"Action shape: {action.shape}")
print(f"Environment test successful")
```

## Quick Start Examples

### Running Pre-trained Models

Test the system with provided pre-trained models:

```bash
# Test pre-trained policy
python policy_test.py
```

### Basic Training

Start training with default configurations:

```bash
# Stage 1 training (4 robots)
python train_process_s1.py

# Stage 2 training (10 robots, continued from Stage 1)
python train_process.py
```

## Configuration Files

The system uses YAML configuration files for environment and training setup:

| Configuration File | Purpose |
|-------------------|---------|
| `world_config/train_world.yaml` | Training environment configuration |
| `world_config/test_world.yaml` | Basic testing environment |
| `world_config/test_world_lines.yaml` | Testing with line obstacles |
| `world_config/test_world_dyna_obs.yaml` | Testing with dynamic obstacles |

## Next Steps

After successful installation and verification:

1. **Training**: Begin with the two-stage training process described in [Two-Stage Training Process](#3.1)
2. **Policy Architecture**: Understand the RNN-based policy design in [Policy Architecture](#4)
3. **Environment Configuration**: Customize scenarios using [Environment Configuration](#5.3)
4. **Testing**: Evaluate policies using [Policy Testing and Evaluation](#6)

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| `gym==0.20.0` version conflict | Ensure exact version match in virtual environment |
| `mpi4py` installation fails | Install system MPI libraries first |
| `intelligent-robot-simulator` not found | Follow external simulator installation guide |
| Import errors after installation | Verify both packages installed with `-e` flag |

### Environment Issues

| Issue | Solution |
|-------|----------|
| `mrnav-v1` environment not registered | Ensure `gym_env` package properly installed |
| Simulation rendering errors | Check `intelligent-robot-simulator` installation |
| Configuration file not found | Verify `world_config/` directory exists |

Sources: [setup.py:1-19](), [setup.sh:1-4]()

---

