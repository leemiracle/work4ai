<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [demo.py](demo.py)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for installing dependencies, configuring the environment, and running your first training session with the pysc2-examples reinforcement learning framework. It covers the essential setup required to train and evaluate RL agents in StarCraft II mini-game environments.

For detailed information about the training algorithms and their implementation, see [RL Algorithms](#4). For advanced environment configuration and parallel training setup, see [Environment Integration](#5).

## System Requirements and Dependencies

The pysc2-examples framework requires several core dependencies that must be installed in a specific order to ensure compatibility.

### Core Dependencies Overview

```mermaid
graph TD
    subgraph "External Dependencies"
        SC2["StarCraft II Game Engine"]
        MAPS["Game Maps<br/>• Mini Games<br/>• Ladder Maps"]
    end
    
    subgraph "Python Libraries"
        PYSC2["PySC2<br/>deepmind/pysc2"]
        BASELINES["OpenAI Baselines<br/>openai/baselines"]
        TF["TensorFlow 1.3+"]
        NUMPY["NumPy"]
        ABSL["absl-py"]
        CLOUD["cloudpickle"]
    end
    
    subgraph "Training Framework"
        TRAIN["train_mineral_shards.py"]
        ENJOY["enjoy_mineral_shards.py"]
        DEMO["demo.py"]
    end
    
    SC2 --> PYSC2
    MAPS --> PYSC2
    PYSC2 --> TRAIN
    BASELINES --> TRAIN
    TF --> BASELINES
    NUMPY --> BASELINES
    ABSL --> TRAIN
    CLOUD --> BASELINES
    
    TRAIN --> ENJOY
    PYSC2 --> DEMO
```

Sources: [README.md:1-96](), [requirements.txt:1-6](), [Dockerfile:1-53]()

## Installation Process

The installation follows a three-phase approach: Python dependencies, StarCraft II game installation, and map downloads.

### Phase 1: Python Dependencies

Install the required Python libraries using pip. The framework depends on specific versions to ensure compatibility.

```bash
# Install PySC2 from source
pip install git+https://github.com/deepmind/pysc2

# Install OpenAI Baselines from source  
pip install git+https://github.com/openai/baselines

# Install additional dependencies
pip install numpy tensorflow absl-py cloudpickle
```

The complete dependency list is maintained in [requirements.txt:1-6]().

### Phase 2: StarCraft II Installation

#### Windows and macOS
Purchase and install StarCraft II from Battle.net, or use the free Starter Edition:
- Download from: http://us.battle.net/sc2/en/legacy-of-the-void/

#### Linux
Download the Linux client and extract to the default location:

```bash
# Download StarCraft II Linux client
wget http://blzdistsc2-a.akamaihd.net/Linux/SC2.3.16.1.zip

# Extract to default location (~/StarCraftII/)
unzip -P iagreetotheeula SC2.3.16.1.zip
```

Sources: [README.md:34-49](), [Dockerfile:17-21]()

### Phase 3: Map Installation

Download and extract the required maps to the StarCraft II Maps directory:

```bash
# Download mini games (required for training)
wget https://github.com/deepmind/pysc2/releases/download/v1.2/mini_games.zip

# Download ladder maps (optional)
wget http://blzdistsc2-a.akamaihd.net/MapPacks/Melee.zip

# Extract to Maps directory
unzip mini_games.zip -d ~/StarCraftII/Maps/
unzip -P iagreetotheeula Melee.zip -d ~/StarCraftII/Maps/
```

Sources: [README.md:50-54](), [Dockerfile:23-35]()

## Quick Start Training

### Basic Training Setup

The framework provides immediate training capabilities through the main training script `train_mineral_shards.py`. This script supports multiple algorithms and configuration options.

```mermaid
flowchart TD
    START["python train_mineral_shards.py"] --> ALG{"Algorithm Selection"}
    
    ALG -->|"--algorithm=a2c"| A2C_SETUP["A2C Configuration<br/>• SubprocVecEnv<br/>• Multiple Agents<br/>• CnnPolicy"]
    ALG -->|"--algorithm=deepq"| DQN_SETUP["DQN Configuration<br/>• SC2Env Single Agent<br/>• Experience Replay<br/>• CNN-to-MLP Network"]
    
    A2C_SETUP --> A2C_TRAIN["A2C Training Loop<br/>a2c.learn()"]
    DQN_SETUP --> DQN_TRAIN["DQN Training Loop<br/>deepq_*.learn()"]
    
    A2C_TRAIN --> CHECKPOINT["Model Checkpointing<br/>Best Performance Saving"]
    DQN_TRAIN --> CHECKPOINT
    
    CHECKPOINT --> EVAL["Evaluation<br/>enjoy_mineral_shards.py"]
```

Sources: [README.md:56-79](), [train_mineral_shards.py]()

### Training Commands

#### A2C Algorithm Training
```bash
# Basic A2C training
python train_mineral_shards.py --algorithm=a2c

# A2C with custom configuration
python train_mineral_shards.py --algorithm=a2c --num_agents=2 --num_scripts=2 --timesteps=2000000
```

#### DQN Algorithm Training  
```bash
# Basic DQN training
python train_mineral_shards.py --algorithm=deepq

# DQN with advanced features
python train_mineral_shards.py --algorithm=deepq --prioritized=True --dueling=True --timesteps=2000000 --exploration_fraction=0.2
```

Sources: [README.md:58-79]()

## Configuration Parameters

The training system accepts numerous configuration parameters to customize the learning process:

| Parameter | Description | Default Value | Type |
|-----------|-------------|---------------|------|
| `map` | Gym Environment | `CollectMineralShards` | string |
| `log` | Logging type | `tensorboard` | string |
| `algorithm` | RL Algorithm | `a2c` | string |
| `timesteps` | Total training steps | `2000000` | int |
| `exploration_fraction` | Exploration fraction (DQN) | `0.5` | float |
| `prioritized` | Use prioritized replay (DQN) | `False` | boolean |
| `dueling` | Use dueling network (DQN) | `False` | boolean |
| `lr` | Learning rate | `0.0005` | float |
| `num_agents` | Number of agents (A2C) | `4` | int |
| `num_scripts` | Number of scripted agents (A2C) | `4` | int |
| `nsteps` | Steps per policy update | `20` | int |

Sources: [README.md:82-95]()

## Verification and Testing

### Basic Functionality Test

Run the demo script to verify installation:

```bash
python demo.py
```

This script uses `SubprocVecEnv` from [demo.py:58]() to create a simple environment and executes random actions using the `construct_action` function defined in [demo.py:25-35]().

### Training Verification

Start a short training session to verify the system:

```bash
# Quick A2C test (reduced timesteps)
python train_mineral_shards.py --algorithm=a2c --timesteps=10000

# Quick DQN test  
python train_mineral_shards.py --algorithm=deepq --timesteps=10000
```

### Model Evaluation

After training, evaluate the learned policy:

```bash
python enjoy_mineral_shards.py
```

This loads the saved model and runs evaluation episodes in the environment.

Sources: [README.md:62-66](), [demo.py:56-83]()

## Docker Installation (Alternative)

For containerized deployment, use the provided Dockerfile which automates the entire installation process:

```bash
# Build the Docker image
docker build -t pysc2-examples .

# Run training in container
docker run --gpus all -it pysc2-examples python train_mineral_shards.py --algorithm=a2c
```

The Dockerfile installs StarCraft II version 4.0.2 and all required maps automatically, as defined in [Dockerfile:17-35]().

Sources: [Dockerfile:1-53]()

## Next Steps

Once you have successfully completed the setup and run your first training session:

1. Explore different algorithms and their parameters - see [RL Algorithms](#4)
2. Understand the training pipeline architecture - see [Core Training Pipeline](#3)  
3. Learn about parallel environment configuration - see [Environment Integration](#5)
4. Set up evaluation and testing workflows - see [Evaluation and Testing](#7)

The framework is now ready for experimentation with reinforcement learning in StarCraft II environments.

---

