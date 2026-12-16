# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



DI-star is a large-scale game AI distributed training platform specifically developed for StarCraft II. This page provides a high-level introduction to the platform's architecture, components, and capabilities. DI-star has successfully trained grand-master level AI agents capable of competing with top human players.

For detailed installation instructions, see [Installation and Setup](#2). For training-specific information, see [Training Pipeline](#3).

## Purpose and Scope

DI-star enables researchers and developers to:

1. Train AI agents for StarCraft II using both supervised learning (from human replays) and reinforcement learning (through self-play)
2. Deploy and test trained agents against human players, built-in bots, or other agents
3. Scale training from a single machine to distributed computing environments
4. Develop and experiment with new AI algorithms for real-time strategy games

The platform is designed to be modular, efficient, and accessible for both research and practical applications.

Sources: [README.md:1-16]()

## System Architecture

DI-star consists of several integrated components forming a complete AI training and deployment ecosystem:

```mermaid
graph TD
    subgraph "Core Components"
        training["Training Systems"] --> sl["Supervised Learning (SL)"]
        training --> rl["Reinforcement Learning (RL)"]
        
        environment["SC2 Environment"]
        
        agents["Agent System"] --> network["Neural Network Model"]
        agents --> features["Features Processing"]
        agents --> action["Action Selection"]
        
        league["League System"] --> opponents["Opponent Selection"]
        league --> history["Historical Models"]
    end
    
    subgraph "Training Infrastructure"
        coordinator["Coordinator"]
        learner["Learner"]
        actor["Actor"]
        
        coordinator --> learner
        coordinator --> actor
        coordinator --> league
    end
    
    subgraph "Data Pipeline"
        replays["Human Replays"]
        zdata["Z Data Generation"]
        
        replays --> zdata
        zdata --> sl
    end
    
    environment <--> actor
    learner --> network
```

The architecture follows a distributed design pattern that separates:
- **Environment interaction** (Actors that interface with StarCraft II)
- **Model training** (Learners that update neural network parameters)
- **Coordination** (Components that manage data flow and training process)

This separation enables efficient scaling of the training process across multiple machines.

Sources: [README.md:118-124]()

## Training Pipeline

DI-star employs a two-phase training approach:

```mermaid
flowchart LR
    subgraph "Phase 1: Supervised Learning"
        replays["Human Replays"] --> decoder["Replay Decoder"]
        decoder --> zdata["Z Data Generator"]
        zdata --> sltraining["SL Training"]
        sltraining --> slmodel["SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        slmodel --> rltraining["RL Training"]
        rltraining --> selfplay["Self-Play"]
        selfplay --> league["League System"]
        league --> selection["Opponent Selection"]
        selection --> selfplay
        selfplay --> trajectories["Experience Trajectories"]
        trajectories --> rltraining
        rltraining --> rlmodel["RL Model"]
    end
    
    slmodel -- "Initial Policy" --> rlmodel
    rlmodel -- "Deployment" --> agent["Deployable Agent"]
```

### Supervised Learning (SL)
The first phase trains models using human replay data:
- Replay decoding extracts game states and actions from human replays
- Z data generation creates strategic information (build orders, unit compositions)
- Neural networks learn to mimic human decision-making

### Reinforcement Learning (RL)
The second phase refines models through experience:
- Self-play against various opponents from a league system
- Training against built-in StarCraft II bots
- Continuous policy improvement through environment interaction

The final result is a robust agent that combines human strategic knowledge with optimized decision-making developed through reinforcement learning.

Sources: [README.md:127-182]()

## Agent System

The agent is the core AI entity that makes decisions within the StarCraft II environment:

```mermaid
graph TD
    subgraph "Agent Architecture"
        agent["Agent"] --> features["Features Extractor"]
        features --> network["Neural Network"]
        network --> action["Action Selection"]
        
        zstate["Z State Tracker"]
        buildorder["Build Order Tracker"]
        stats["Statistics Tracker"]
        
        zstate --> agent
        buildorder --> agent
        stats --> agent
    end
    
    subgraph "Environment Interface"
        env["SC2 Environment"] --> observations["Game Observations"]
        observations --> actor["Actor"]
        actor --> agent
        action --> actor
        actor --> commands["Game Commands"]
        commands --> env
    end
```

The agent processes observations from the StarCraft II environment through:
1. **Features extraction** - Converting raw game state into neural network inputs
2. **Neural network inference** - Processing feature vectors to determine action probabilities
3. **Action selection** - Choosing optimal actions based on network outputs and game state

Additional components track strategic information (Z state), build orders, and cumulative statistics to inform decision-making processes.

Sources: [README.md:94-114]()

## Distributed Training System

DI-star can scale from single-machine training to distributed clusters:

```mermaid
graph TD
    subgraph "Distributed Architecture"
        coordinator["Coordinator"] --> learner1["Learner 1"]
        coordinator --> learner2["Learner 2"]
        coordinator --> actor1["Actor 1"]
        coordinator --> actor2["Actor 2"]
        coordinator --> actorN["Actor N"]
        
        league["League Manager"] --> coordinator
        
        actor1 -- "Trajectories" --> coordinator
        actor2 -- "Trajectories" --> coordinator
        actorN -- "Trajectories" --> coordinator
        
        coordinator -- "Trajectories" --> learner1
        coordinator -- "Trajectories" --> learner2
        
        learner1 -- "Model Updates" --> coordinator
        learner2 -- "Model Updates" --> coordinator
        
        coordinator -- "Model Updates" --> actor1
        coordinator -- "Model Updates" --> actor2
        coordinator -- "Model Updates" --> actorN
    end
```

### Components of the Distributed System:

| Component | Purpose | Scaling |
|-----------|---------|---------|
| **Coordinator** | Central node that manages data flow between actors and learners | Single instance per training run |
| **Learner** | Updates model parameters based on collected trajectories | Can be scaled across multiple GPUs/machines |
| **Actor** | Interacts with StarCraft II, collects experience data | Can be scaled to many instances |
| **League Manager** | Maintains opponent pool, manages matchmaking | Single instance per training run |

The distributed architecture allows DI-star to efficiently utilize multiple GPUs and machines, significantly accelerating the training process.

Sources: [README.md:141-182]()

## Pre-trained Models

DI-star provides several pre-trained models for immediate use:

| Model | Training Method | Skill Level | Play Style |
|-------|----------------|-------------|------------|
| `sl_model` | Supervised Learning | Diamond | Balanced |
| `rl_model` | Reinforcement Learning | Master/Grandmaster | Balanced |
| `Abathur` | Reinforcement Learning | Master/Grandmaster | Mutalisk preference |
| `Brakk` | Reinforcement Learning | Master/Grandmaster | Lingbane rush |
| `Dehaka` | Reinforcement Learning | Master/Grandmaster | Roach/Ravager |
| `Zagara` | Reinforcement Learning | Master/Grandmaster | Roach rush |

These models can be used for playing against the AI, agent vs agent matches, or as starting points for further training and development.

Sources: [README.md:77-89]()

## System Requirements

DI-star has the following base requirements:

- Python 3.6-3.8
- StarCraft II client (retail version)
- PyTorch 1.7.1 (with CUDA recommended for real-time performance)
- GPU with CUDA support (for optimal performance)

For distributed training, multiple machines with GPU capabilities are recommended.

Sources: [README.md:26-68]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/installation.md](docs/installation.md)
- [docs/installation.pdf](docs/installation.pdf)

</details>



This document provides comprehensive instructions for installing and configuring the DI-star platform. It covers both the pre-built application for playing against trained AI agents and the development environment setup for researchers and developers.

For information about the overall system architecture, see [Overview](#1). For details on how to run training after installation, see [Training Pipeline](#3).

## Installation Options

DI-star offers two installation approaches depending on your needs:

```mermaid
flowchart TD
    A["Choose Installation Option"] --> B["Pre-built Application"]
    A --> C["Development Environment"]
    
    B --> D["Play against trained AI agents"]
    C --> E["Train new models and modify code"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```

## Pre-built Application Installation

The pre-built application allows you to play against trained DI-star AI agents without setting up a development environment.

### System Requirements

- **Operating System**: Windows
- **Graphics**: NVIDIA graphics card GTX 1060 or better
- **Storage**: Space for StarCraft II and DI-star application

### Installation Steps

1. **Download the DI-star package** from one of the following sources:
   - Google Drive: https://drive.google.com/file/d/1re0eJNQxL6OjQZTIq7jeq-6DyIRUB020/view?usp=sharing
   - Tencent Cloud: https://share.weiyun.com/8hERro2k

2. **Extract the package**
   - Unzip `distar.zip` to a location of your choice

3. **Launch the application**
   - Open `distar_play/DI-Star Play.exe`

4. **Configure StarCraft II**
   - Select your StarCraft II installation path when prompted
   - Click "Activate SC2 4.10.0" to ensure the correct game version is installed
   - This will open a replay in version 4.10.0
   - After download completes and the replay starts, close StarCraft II

5. **Start playing**
   - Choose a game mode and AI opponent
   - Click "Start" to begin playing

### Additional Configuration

- **Replay Storage**: Replays are automatically saved within the DI-star folder
- **Custom Hotkeys**: Place your Hotkeys folder in your StarCraft II documents folder to use custom hotkeys

Sources: [docs/installation.md:1-52]()

## Development Environment Setup

For researchers and developers who want to work with the DI-star codebase, the following setup is recommended based on the repository structure.

### Prerequisites

- **Python**: 3.7 or higher
- **CUDA**: 10.1 or higher (for GPU training)
- **StarCraft II**: Version 4.10.0
- **Git**: For cloning the repository

### Installation Process

```mermaid
flowchart TD
    A["Installation Process"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Configure StarCraft II"]
    D --> E["Set up Environment Variables"]
    E --> F["Verify Installation"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```

1. **Clone the repository**
   ```bash
   git clone https://github.com/opendilab/DI-star.git
   cd DI-star
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure StarCraft II**
   - Install StarCraft II version 4.10.0
   - Set the StarCraft II path in your configuration files

4. **Verify installation**
   - Run basic tests to ensure the environment is properly set up

## System Component Architecture

The following diagram illustrates the key components of DI-star that need to be set up and configured:

```mermaid
graph TD
    subgraph "Installation Components"
        A["StarCraftII_Installation"]
        B["DI-star_Codebase"]
        C["Python_Environment"]
        D["CUDA_Toolkit"]
    end
    
    subgraph "Runtime Components"
        E["StarCraft_Environment"]
        F["Agent_System"]
        G["Training_System"]
        H["Configuration_Files"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> F
    C --> G
    D --> G
    H --> E
    H --> F
    H --> G
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

## Configuration System

DI-star requires proper configuration for both training and inference. The configuration files control various aspects of the system:

| Configuration Category | Description | Typical Location |
|------------------------|-------------|------------------|
| StarCraft II Path | Path to StarCraft II installation | Environment variables or config files |
| Model Parameters | Neural network architecture settings | Configuration files |
| Training Settings | Parameters for SL and RL training | Configuration files |
| League Configuration | Settings for opponent selection | Configuration files |
| Hardware Resources | GPU, CPU, and memory allocation | Environment variables |

## Troubleshooting Common Issues

### StarCraft II Version Compatibility
- DI-star is specifically designed for StarCraft II version 4.10.0
- Using other versions may cause unexpected behavior or errors

### GPU Requirements
- Training requires NVIDIA GPU with adequate VRAM
- For optimal performance, GTX 1060 or better is recommended

### Python Environment
- Using a virtual environment is recommended to avoid dependency conflicts
- Ensure all requirements are properly installed

## Next Steps

After completing installation and setup:

- Learn about the [Training Pipeline](#3) to understand how agents are trained
- Explore [Supervised Learning](#3.1) for initial model training
- Study [Reinforcement Learning](#3.2) for advanced training through self-play
- Try [Small-Scale Training](#6) on your local machine
- Configure [Distributed Training](#7) for large-scale experiments

Sources: [docs/installation.md:1-52]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/replays/replay_4.10.0.SC2Replay](data/replays/replay_4.10.0.SC2Replay)
- [docs/guidance_to_small_scale_training.md](docs/guidance_to_small_scale_training.md)

</details>



The DI-star training pipeline provides a comprehensive framework for developing StarCraft II AI agents. It follows a two-phase approach: first training a model using Supervised Learning (SL) from human replay data, then improving this model with Reinforcement Learning (RL) through self-play or against built-in bots. This page gives an overview of the entire training process, while detailed information on specific components can be found in their respective wiki pages: [Supervised Learning (SL)](#3.1), [Reinforcement Learning (RL)](#3.2), and [Z Data Generation](#3.3).

## Training Pipeline Overview

```mermaid
flowchart LR
    subgraph "Phase 1: Supervised Learning"
        A["Human Replays"] --> B["Replay Decoder"]
        B --> C["Z Data Generation"]
        C --> D["SL Training"]
        D --> E["SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        E --> F["RL Training"]
        F --> G["Self-Play"]
        G --> H["League System"]
        H --> I["Opponents Selection"]
        I --> G
        G --> J["RL Model"]
        J --> F
    end
    
    E -- "Evaluate" --> K["Test Against Bots"]
    J -- "Evaluate" --> K
```

Sources: [README.md:125-126](), [docs/guidance_to_small_scale_training.md:11-28]()

The training pipeline begins with supervised learning from human replays, followed by reinforcement learning to further improve the agent's performance. This approach balances learning from human expertise and discovering novel strategies through self-play.

## System Architecture

```mermaid
graph TD
    subgraph "Distributed Training System"
        A["Coordinator"] --- B["Learner"]
        A --- C["Actor"]
        A --- D["League Manager"]
        
        C -- "Trajectories" --> A
        A -- "Trajectories" --> B
        B -- "Model Updates" --> A
        A -- "Model Updates" --> C
        D -- "Opponent Selection" --> A
    end
    
    subgraph "Data Sources"
        E["Human Replays"] --> F["Replay Decoder"]
        F --> G["Training Data"]
        G --> B
    end
    
    subgraph "Evaluation"
        H["Built-in Bots"] --> I["Evaluation System"]
        J["Trained Models"] --> I
    end
```

Sources: [docs/guidance_to_small_scale_training.md:191-208](), [README.md:174-183]()

The training system consists of several key components that work together to process data, train models, and evaluate performance. The coordinator orchestrates communication between components, while the league manager handles opponent selection for reinforcement learning.

## Phase 1: Supervised Learning

Supervised Learning (SL) is the first phase of the training pipeline, which trains a model from human replays to learn basic strategies and mechanics. The trained model serves as the foundation for subsequent reinforcement learning.

### Supervised Learning Process

```mermaid
flowchart TD
    A["Human Replays"] --> B["Replay Actor"]
    B["Replay Actor"] --> C["Replay Decoding"]
    C --> D["Extract Game States\nand Actions"]
    D --> E["Coordinator"]
    E --> F["Learner"]
    F --> G["Model Training"]
    G --> H["Trained SL Model"]
    H --> I["Model Evaluation"]
    I --> J["Test Against\nBuilt-in Bots"]
```

Sources: [docs/guidance_to_small_scale_training.md:31-136](), [README.md:127-139]()

The SL training process involves:

1. **Replay Collection**: Gathering human replay data for training
2. **Replay Decoding**: Extracting game states and actions from replays
3. **Model Training**: Learning to predict human actions from game states
4. **Model Evaluation**: Testing the trained model against built-in bots

For detailed information on the SL process, see [Supervised Learning (SL)](#3.1).

### Key Components in SL Training

| Component | Purpose |
|-----------|---------|
| Replay Actor | Processes replay files and extracts training data |
| Coordinator | Orchestrates communication between components |
| Learner | Updates model parameters based on training data |
| Z Data Generator | Extracts strategic information from replays |

Sources: [README.md:134-139](), [docs/guidance_to_small_scale_training.md:127-136]()

The SL training can run in either integrated mode (single command) or remote mode (separate processes), with the latter being more efficient for large-scale training.

#### Integrated Mode
```
python -m distar.bin.sl_train --data <path>
```

#### Remote Mode
```
python -m distar.bin.sl_train --type coordinator
python -m distar.bin.sl_train --type learner --remote
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [README.md:134-139]()

## Phase 2: Reinforcement Learning

Reinforcement Learning (RL) is the second phase of the training pipeline, which refines the SL model through self-play or against built-in bots. This phase allows the agent to discover novel strategies and improve beyond human demonstrations.

### Reinforcement Learning Process

```mermaid
flowchart TD
    A["SL Model"] --> B["RL Training"]
    B --> C["League System"]
    C --> D["Self-Play"]
    C --> E["Play Against Bots"]
    
    D --> F["Game Results"]
    E --> F
    
    F --> G["Update League"]
    G --> C
    
    D --> H["Generate Trajectories"]
    E --> H
    
    H --> I["Coordinator"]
    I --> J["Learner"]
    J --> K["Update Model"]
    K --> L["New Model Checkpoint"]
    
    L --> M["Actor"]
    M --> D
    M --> E
```

Sources: [docs/guidance_to_small_scale_training.md:188-255](), [README.md:161-183]()

The RL training process involves:

1. **Initialize with SL Model**: Starting with the model trained on human replays
2. **League System**: Managing a population of agents for diverse training
3. **Self-Play or Bot Play**: Generating game experiences through play
4. **Model Updates**: Improving the model based on game outcomes

For detailed information on the RL process, see [Reinforcement Learning (RL)](#3.2).

### Key Components in RL Training

| Component | Purpose |
|-----------|---------|
| League | Manages player population and matches |
| Coordinator | Handles communication between components |
| Learner | Updates model parameters based on game experiences |
| Actor | Plays games and generates training data |

Sources: [docs/guidance_to_small_scale_training.md:191-208]()

The RL training also supports both integrated and remote modes:

#### Training against bots
```
python -m distar.bin.rl_train
```

#### Training with self-play
```
python -m distar.bin.rl_train --task selfplay
```

#### Remote mode
```
python -m distar.bin.rl_train --type league --task selfplay
python -m distar.bin.rl_train --type coordinator
python -m distar.bin.rl_train --type learner
python -m distar.bin.rl_train --type actor
```

Sources: [README.md:164-183]()

## Z Data Generation

Z data represents strategic information extracted from replays, such as build orders and unit compositions. It helps guide the agent's behavior during training and evaluation. For more details, see [Z Data Generation](#3.3).

```mermaid
flowchart LR
    A["Human Replays"] --> B["Z Data Generator"]
    B --> C["Extract Winning\nPlayer Data"]
    C --> D["Building Orders"]
    C --> E["Unit Compositions"]
    C --> F["Upgrade Timings"]
    D --> G["Z Data JSON Files"]
    E --> G
    F --> G
    G --> H["Agent Strategic Guidance"]
```

Sources: [docs/guidance_to_small_scale_training.md:127-136]()

Z data is generated using the following command:
```
python -m distar.bin.gen_z --data <replay path> --name <output file name> --num_workers <number of workers>
```

The output file will be saved at `distar/agent/default/lib`.

## Small-Scale vs. Large-Scale Training

The DI-star framework supports both small-scale training (on a single machine) and large-scale distributed training (across multiple machines).

### Small-Scale Training

| Resource | Recommendation |
|----------|----------------|
| RAM | 32GB |
| GPU | 8GB VRAM (e.g., 3070) |
| Batch size | 2 |
| Trajectory length | 32 |

Sources: [docs/guidance_to_small_scale_training.md:70-86]()

### Large-Scale Training

#### Supervised Learning
- 56 Nvidia A100 GPUs for learner
- 1792 CPU cores for replay actor
- Batch size: 336
- Trajectory length: 64
- Training time: ~2 days (165k iterations)

#### Reinforcement Learning
- 128 Nvidia A100 GPUs (32 per learner)
- ~10,000 CPU cores for 300 actors
- Batch size: 192 per learner
- Trajectory length: 64
- Training time: ~2 months (2200k iterations)

Sources: [docs/guidance_to_small_scale_training.md:177-186](), [docs/guidance_to_small_scale_training.md:279-285]()

## Configuration System

Both SL and RL training phases use YAML configuration files to control training parameters.

### SL Configuration Files
- Model: `distar/agent/default/model/actor_critic_default_config.yaml`
- Learner: `distar/ctools/worker/learner/base_learner_default_config.yaml`
- Entry: `distar/bin/sl_user_config.yaml`

### RL Configuration Files
- Entry: `distar/bin/rl_user_config.yaml`

Sources: [docs/guidance_to_small_scale_training.md:58-86](), [docs/guidance_to_small_scale_training.md:210-234]()

### Key Configuration Parameters

#### For SL Training
- `experiment_name`: Name of the experiment
- `trajectory_length`: Length of LSTM sequences
- `batch_size`: Number of trajectories per batch
- `num_workers`: Workers for data processing
- `replay_actor_num_workers`: Workers for replay decoding in remote mode
- `load_path`: Path to resume training from a previous checkpoint

#### For RL Training
- `common.experiment_name`: Name of the experiment
- `league.resume_path`: Path to resume a previous experiment
- `league.active_players`: Configuration for active players
- `league.historical_players`: Configuration for historical players
- `actor.env_num`: Number of environments to run in parallel
- `actor.gpu_batch_inference`: Whether to use GPU for model inference

Sources: [docs/guidance_to_small_scale_training.md:70-86](), [docs/guidance_to_small_scale_training.md:210-234]()

## Evaluation System

Both SL and RL models are evaluated by playing against built-in StarCraft II bots:

```
python -m distar.bin.play --game_type agent_vs_bot --model1 <model_path> --model2 bot3
```

This runs a game between the trained agent and a level-3 built-in bot, which helps assess the agent's performance.

Sources: [docs/guidance_to_small_scale_training.md:112-126]()

For distributed evaluations, the system can also be configured to run multiple evaluation games in parallel using different actors.

---

# Page: Supervised Learning (SL)

# Supervised Learning (SL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/agent/default/replay_decoder.py](distar/agent/default/replay_decoder.py)
- [distar/bin/rl_train.py](distar/bin/rl_train.py)
- [distar/bin/rl_user_config.yaml](distar/bin/rl_user_config.yaml)
- [distar/bin/sl_train.py](distar/bin/sl_train.py)
- [distar/bin/sl_user_config.yaml](distar/bin/sl_user_config.yaml)
- [distar/pysc2/lib/remote_controller.py](distar/pysc2/lib/remote_controller.py)

</details>



This document explains the Supervised Learning (SL) component of the DI-star platform, which serves as the first phase of the agent training pipeline. SL uses human replay data to train an initial model that can imitate human gameplay strategies in StarCraft II. This initial model then serves as the foundation for further refinement through Reinforcement Learning (RL). For information about the RL phase, see [Reinforcement Learning (RL)](#3.2).

## 1. System Purpose

Supervised Learning in DI-star serves to bootstrap the agent's neural network by learning from expert human players. This approach allows the model to acquire basic gameplay understanding before moving to reinforcement learning, making the overall training process more efficient and stable.

Key objectives of the SL system:
- Process StarCraft II replay files to extract observations and actions
- Generate strategic information ("Z data") from replays
- Train a neural network to predict human-like actions given game state observations

Sources: [distar/bin/sl_train.py:9-50](), [distar/bin/sl_user_config.yaml:1-53]()

## 2. SL System Architecture

The Supervised Learning system consists of several key components that work together to process replay data and train the initial model.

### Architectural Overview

```mermaid
flowchart TD
    A["Human Replay Files"] --> B["ReplayDecoder"]
    B --> C["Processed Trajectories"]
    C --> D["SLLearner"]
    
    E["SC2 Game Engine"] <--> F["RemoteController"]
    F --> B
    
    G["Configuration System"] --> B
    G --> D
    
    D --> H["Trained SL Model"]
    
    I["Z Data Generation"] --> C
    
    subgraph "Data Processing Pipeline"
        B
        I
        C
    end
    
    subgraph "Training Pipeline"
        D
        H
    end
```

Sources: [distar/bin/sl_train.py:35-41](), [distar/agent/default/replay_decoder.py:216-435]()

### Key Components

| Component | Purpose | Key File |
|-----------|---------|----------|
| ReplayDecoder | Processes StarCraft II replay files to extract observations and actions | distar/agent/default/replay_decoder.py |
| SLLearner | Manages the training process for the SL model | Referenced in distar/bin/sl_train.py |
| RemoteController | Interfaces with the StarCraft II game engine | distar/pysc2/lib/remote_controller.py |
| ReplayActor | Manages replay processing workers in distributed mode | Referenced in distar/bin/sl_train.py |
| Configuration System | Provides configurable parameters for training | distar/bin/sl_user_config.yaml |

Sources: [distar/bin/sl_train.py:47-50](), [distar/agent/default/replay_decoder.py:216-228]()

## 3. Replay Data Processing

The replay processing system extracts and transforms StarCraft II replay data into usable training examples.

### Replay Decoding Process

```mermaid
flowchart TD
    A["Replay File (.SC2Replay)"] --> B["ReplayDecoder.run()"]
    B --> C{"Player Race Check"}
    C -- "Valid Race" --> D["Parse Replay Info"]
    C -- "Invalid Race" --> Z["Skip Replay"]
    D --> E["Start SC2 Process"]
    E --> F["Parse Replay"]
    F --> G["Extract Actions"]
    G --> H["FilterActions"]
    H --> I["Transform Observations"]
    I --> J["Generate Z Data"]
    J --> K["Return Trajectory Data"]
    
    subgraph "ReplayDecoder Class"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```

Sources: [distar/agent/default/replay_decoder.py:361-407](), [distar/agent/default/replay_decoder.py:236-348]()

### Key Processing Steps

1. **Replay File Identification**: The system loads a replay file and extracts metadata.
2. **Player Selection**: A specific player's perspective is chosen for extraction.
3. **Race Filtering**: Replays can be filtered by player race (e.g., only Zerg players).
4. **Action Extraction**: The system extracts all player actions from the replay.
5. **Action Filtering**: The `FilterActions` class removes redundant or invalid actions.
6. **Observation Processing**: Game state observations are processed into feature vectors.
7. **Z Data Generation**: Strategic information like build orders is extracted.
8. **Trajectory Construction**: The processed actions and observations are compiled into trajectories for training.

Sources: [distar/agent/default/replay_decoder.py:242-298](), [distar/agent/default/replay_decoder.py:70-195]()

### Replay Decoder Implementation

The `ReplayDecoder` class handles the complex task of interfacing with the StarCraft II engine to extract meaningful data from replay files:

```
ReplayDecoder
├── __init__(cfg): Initialize with configuration
├── run(path, player_index): Main entry point to process a replay
├── _parse_replay_info(): Extract basic replay metadata
├── _parse_replay(): Extract observations and actions
├── _restart(): Manage SC2 process
└── _close(): Clean up resources
```

The `FilterActions` class helps clean up the extracted actions by filtering out redundant or problematic actions:

```
FilterActions
├── __init__(flag): Initialize with filtering flag
├── filter(actions, a_id, last_last_ob, last_ob, ob): Filter action sequence
├── run(last_last_ob, last_ob, ob, cached_actions): Process current batch of actions
└── gen_ability_id/gen_unit_tags: Helper methods
```

Sources: [distar/agent/default/replay_decoder.py:216-435](), [distar/agent/default/replay_decoder.py:70-195]()

## 4. Training Process

The SL training process is orchestrated by the SLLearner class, which handles data batching, model training, and checkpointing.

### Training Pipeline

```mermaid
flowchart TD
    A["Processed Trajectories"] --> B["Data Loader"]
    B --> C["Batch Formation"]
    C --> D["Model Forward Pass"]
    D --> E["Loss Calculation"]
    E --> F["Gradient Backpropagation"]
    F --> G["Model Update"]
    G --> H["Checkpoint Saving"]
    
    I["Configuration"] --> J["Loss Weights"]
    J --> E
    
    K["Learning Rate Scheduler"] --> G
    
    subgraph "SLLearner"
        B
        C
        D
        E
        F
        G
        H
        K
    end
```

Sources: [distar/bin/sl_user_config.yaml:12-53](), [distar/bin/sl_train.py:35-41]()

### Training Configuration

The SL training process is highly configurable through the `sl_user_config.yaml` file:

| Parameter Group | Key Parameters | Purpose |
|-----------------|----------------|---------|
| Learning Parameters | learning_rate, weight_decay, lr_decay | Control model optimization |
| Data Processing | batch_size, trajectory_length, num_workers | Control data handling |
| Loss Weights | action_type, delay, queued, etc. | Balance multiple prediction heads |
| Gradient Clipping | type, threshold | Prevent gradient explosions |
| Training Control | steps, warm_up_steps | Control training duration |
| Checkpointing | save_ckpt_after_iter | Control model saving frequency |

Sources: [distar/bin/sl_user_config.yaml:12-55]()

### Loss Function

The SL model uses a multi-head loss function, with each head trained to predict different aspects of player actions:

1. **Action Type**: What kind of action to perform (e.g., build, attack, move)
2. **Delay**: Time delay between actions
3. **Queued**: Whether the action is queued after previous actions
4. **Selected Units**: Which units to select for the action
5. **Target Unit**: Which unit to target with the action
6. **Target Location**: Where to target the action

Each loss component is weighted by a configurable factor to balance their contributions to the overall learning process.

Sources: [distar/bin/sl_user_config.yaml:43-52]()

## 5. Running SL Training

The SL training system can be run in different modes, depending on the computing resources available and the specific needs of the training task.

### Training Modes

```mermaid
flowchart TD
    A["sl_train.py"] --> B{"Mode Selection"}
    
    B -- "type=learner" --> C["SLLearner"]
    B -- "type=coordinator" --> D["Coordinator"]
    B -- "type=replay_actor" --> E["ReplayActor"]
    
    C -- "use_distributed=True" --> F["Distributed Training"]
    C -- "use_distributed=False" --> G["Single Node Training"]
    
    E --> H["ReplayDecoder"]
    H --> I["Process Replays"]
    
    D --> J["Manage Communication"]
    J --> C
    J --> E
```

Sources: [distar/bin/sl_train.py:9-50]()

### Command Line Usage

To run SL training, use the `sl_train.py` script with appropriate command line arguments:

```
python distar/bin/sl_train.py --config path/to/config.yaml --type [learner|coordinator|replay_actor] [--remote] [--data path/to/data]
```

Key command line options:
- `--config`: Path to configuration file (default: sl_user_config.yaml)
- `--type`: Component to run (learner, coordinator, or replay_actor)
- `--remote`: Enable remote mode for distributed training
- `--data`: Path to training data file

For distributed training:
- `--init_method`: URL for distributed initialization
- `--rank`: Process rank in distributed training
- `--world_size`: Total number of distributed processes

Sources: [distar/bin/sl_train.py:9-17]()

### Configuration Options

The `sl_user_config.yaml` file contains a comprehensive set of configuration options. Key sections include:

```yaml
# Common Settings
common:
  experiment_name: 'sl_train'  # Directory for logs and checkpoints

# Communication Settings
communication:
  coordinator_ip: '127.0.0.1'  # Coordinator server address
  coordinator_port: 23333      # Coordinator server port

# Learner Settings
learner:
  agent: 'default'             # Agent name
  learning_rate: 0.001         # Base learning rate
  weight_decay: 0.00001        # Weight decay in optimizer
  steps: 100000                # Max training steps
  
  # Data processing settings
  data:
    batch_size: 2              # Training batch size
    trajectory_length: 4       # Sequence length for training
    num_workers: 4             # Data loading workers
    parse_race: ['Z']          # Races to include in training
```

Sources: [distar/bin/sl_user_config.yaml:1-55]()

## 6. Output and Integration with RL

The Supervised Learning phase produces a trained model that serves as the starting point for the Reinforcement Learning phase.

### SL Training Output

```mermaid
flowchart TD
    A["SL Training"] --> B["Trained SL Model (.pth)"]
    B --> C["RL Training Input"]
    D["Human Gameplay Knowledge"] --> A
    
    E["Z Data Generation"] --> F["Strategic Information"]
    F --> A
    
    B --> G["Agent Behavior Tests"]
    
    subgraph "Training Pipeline"
        A
        B
        C
    end
```

Sources: [distar/bin/rl_train.py:83-92]()

### Transition to RL Training

After SL training completes, the model is used as the starting point for RL training, which is configured through `rl_user_config.yaml`. The trained SL model provides:

1. **Initial Policy**: A reasonable starting point for action selection
2. **Feature Extraction**: Knowledge of how to process game observations
3. **Strategic Understanding**: Basic comprehension of build orders and game flow

In the RL training script (`rl_train.py`), the SL model path is specified in the configuration:

```yaml
var1: &model_path 'default'  # Path to SL model

# Used in active players configuration
active_players:
  checkpoint_path: [ *model_path ]
  teacher_path: [ *model_path ]  # Usually the supervised model
```

The SL model also serves as the "teacher" model in RL training, providing a reference policy for techniques like policy distillation or KL-divergence regularization.

Sources: [distar/bin/rl_train.py:83-92](), [distar/bin/rl_user_config.yaml:1-5](), [distar/bin/rl_user_config.yaml:164-174]()

## 7. Summary

The Supervised Learning system in DI-star provides a critical first phase in the agent training pipeline. By learning from human replay data, it builds a foundation of gameplay knowledge that is further refined through Reinforcement Learning. The system handles the complex tasks of replay decoding, feature extraction, and neural network training through a modular and configurable architecture.

Key takeaways:
- SL uses human replay data to train an initial StarCraft II agent
- ReplayDecoder processes replay files into training trajectories
- Z Data Generation extracts strategic information to guide learning
- Multiple prediction heads learn different aspects of gameplay
- The trained model serves as both initialization and teacher for RL

For information on how this SL model is refined through Reinforcement Learning, see [Reinforcement Learning (RL)](#3.2). For details on Z Data Generation, see [Z Data Generation](#3.3).

Sources: [distar/bin/sl_train.py:9-50](), [distar/agent/default/replay_decoder.py:216-435]()

---

# Page: Reinforcement Learning (RL)

# Reinforcement Learning (RL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/replays/replay_4.10.0.SC2Replay](data/replays/replay_4.10.0.SC2Replay)
- [docs/guidance_to_small_scale_training.md](docs/guidance_to_small_scale_training.md)

</details>



This document explains the Reinforcement Learning (RL) system in DI-star, which refines models that were initially trained through Supervised Learning (SL). For information about the Supervised Learning phase, see [Supervised Learning (SL)](#3.1).

RL represents the second phase of the DI-star training pipeline, where agents improve through self-play and competition against other agents in a managed league system.

## RL System Overview

The RL system in DI-star follows a distributed architecture designed to efficiently train agents through self-play and opponent-based learning. After obtaining an initial model from Supervised Learning, the RL system refines this model by having agents play against various opponents and learn from these experiences.

```mermaid
flowchart TD
    subgraph "RL Training System"
        A["League Manager"] --> B["Active Players"]
        A --> C["Historical Players"]
        A --> D["Bot Opponents"]
        
        E["Coordinator"] --> F["Learner"]
        E --> G["Actor"]
        E --> A
        
        G -- "Trajectories" --> E
        E -- "Trajectories" --> F
        F -- "Model Updates" --> E
        E -- "Model Updates" --> G
        A -- "Opponent Selection" --> E
        
        H["SL Model"] --> B
    end
```

Sources: [docs/guidance_to_small_scale_training.md:188-208]()

## Key Components

The RL system consists of four main components that work together to facilitate the training process:

| Component | Role |
|-----------|------|
| League | Central manager that stores player status, distributes jobs to actors, and determines when learners need to reset |
| Coordinator | Communication hub that manages metadata exchange and establishes direct socket connections between actors and learners |
| Learner | Updates model parameters based on received trajectories |
| Actor | Executes games between players and sends trajectories to learners and results to the league |

### Players and League Management

In the league system, there are two main types of players:

1. **Active Players**: These are the players being actively updated by learners
2. **Historical Players**: Fixed players that are not updated (e.g., previous checkpoints or built-in bots)

```mermaid
flowchart LR
    subgraph "League Management System"
        A["League Manager"] --> B["Player Status Management"]
        A --> C["Game Result Collection"]
        A --> D["Job Distribution"]
        A --> E["Learner Reset Control"]
        
        F["Active Players"] --> G["Main Player"]
        F --> H["League Exploiter"]
        F --> I["Main Exploiter"]
        F --> J["Expert Exploiter"]
        
        K["Historical Players"] --> L["Previous Checkpoints"]
        K --> M["Built-in Bots"]
        
        A --- F
        A --- K
    end
```

Sources: [docs/guidance_to_small_scale_training.md:193-196](), [docs/guidance_to_small_scale_training.md:262-266]()

## Training Process

The RL training process involves several coordinated steps between system components:

```mermaid
sequenceDiagram
    participant L as League
    participant C as Coordinator
    participant A as Actor
    participant R as Learner
    
    Note over L,R: Training Initialization
    R->>L: Request initial model
    L->>R: Provide model checkpoint
    
    loop Training Loop
        A->>L: Request job
        L->>A: Provide matchup (models, map)
        A->>C: Register for communication
        R->>C: Register for communication
        C-->>A: Establish direct connection with Learner
        A->>A: Execute games
        A->>L: Report game results
        A->>R: Send trajectories via Coordinator
        R->>R: Update model parameters
        R->>L: Report training progress
        L->>R: Send reset flag if needed
    end
```

Sources: [docs/guidance_to_small_scale_training.md:197-208]()

## Self-Play Mechanism

The self-play mechanism is central to the RL training process. It allows agents to continuously improve by playing against progressively more challenging opponents.

```mermaid
flowchart TD
    subgraph "Self-Play Training Loop"
        A["Initial SL Model"] --> B["Active Player"]
        B --> C["Play Games"]
        D["Opponent Selection"] --> C
        C --> E["Collect Trajectories"]
        E --> F["Update Model"]
        F --> B
        
        G["League System"] --> D
        C --> H["Update Player Status"]
        H --> G
    end
```

Sources: [docs/guidance_to_small_scale_training.md:188-192]()

## Configuration System

The RL system is configured through YAML files, primarily `rl_user_config.yaml`, which allows customization of various training parameters.

### Key Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| common.experiment_name | Name of the experiment (default: rl_train) |
| league.resume_path | Path to resume a previous experiment |
| league.active_players | Configuration for active players (multiple parameters can be specified) |
| league.historical_players | Configuration for historical players |
| actor.env_num | Number of environments to run in parallel |
| actor.gpu_batch_inference | Whether to use GPU for model inference (default: False) |

Sources: [docs/guidance_to_small_scale_training.md:211-232]()

## Starting RL Training

To start the RL training process, you need to run four scripts in separate terminal windows:

```
python -m distar.bin.rl_train --type league --task selfplay
python -m distar.bin.rl_train --type coordinator
python -m distar.bin.rl_train --type learner
python -m distar.bin.rl_train --type actor
```

If you want to train multiple active players simultaneously (e.g., MP0 and MP1), you need to run multiple learner instances:

```
python -m distar.bin.rl_train --type learner --player_id MP0
python -m distar.bin.rl_train --type learner --player_id MP1
```

Sources: [docs/guidance_to_small_scale_training.md:236-241](), [docs/guidance_to_small_scale_training.md:219-223]()

## Output Files and Directories

After starting training, the system creates various directories and files:

| Path | Description |
|------|-------------|
| actor_log | Logs from actors |
| league_models | Backups of league models |
| league_resume | Resume files for continuing training |
| config | Backups of configuration files |
| log | League logs |
| tb_log | Tensorboard logs for the league |
| default_tb_logger | Tensorboard files (loss/accuracy/learning rate) |
| default_logger.txt | Learner logs |
| MP0/default_logger.txt | Logs for specific player (MP0) |
| MP0/default_tb_logger | Tensorboard logs for specific player |
| tmp/successive_model | Backup of successive models (if using DAPO) |

Sources: [docs/guidance_to_small_scale_training.md:242-254]()

## Technical Implementation Details

### Agent-Environment Interaction

```mermaid
flowchart TD
    subgraph "Agent-Environment Interaction"
        A["SC2 Environment"] -- "Observations" --> B["Actor"]
        B -- "Observations" --> C["Agent"]
        C --> D["Feature Processing"]
        D --> E["Neural Network Model"]
        E --> F["Action Selection"]
        F -- "Actions" --> B
        B -- "Actions" --> A
        
        G["Strategy Z"] --> C
        H["Build Order Tracking"] --> C
        I["Cumulative Stats Tracking"] --> C
    end
```

Sources: [docs/guidance_to_small_scale_training.md:197-201]()

### Differences from AlphaStar

DI-star's RL implementation differs from AlphaStar in several key ways:

1. **Observation Handling**: Instead of using the opponent's full observation, DI-star extracts critical information to reduce data transmission and memory usage
2. **Active Player Configuration**: DI-star uses four active players:
   - Main Player
   - League Exploiter
   - Main Exploiter
   - Expert Exploiter (uses hand-picked strategies)
3. **Exploiter Reset**: League and Main Exploiters are reset to a historical checkpoint of the Main Player rather than to the supervised model in later stages

Sources: [docs/guidance_to_small_scale_training.md:261-267]()

## Training Tips

For effective RL training, consider the following tips:

1. **Value Pretraining**: Initially fix the policy model and only train the value network components to prevent policy updates in wrong directions
2. **Map Reduction**: Consider reducing the number of maps during training to decrease complexity

Sources: [docs/guidance_to_small_scale_training.md:271-277]()

## Small-Scale vs. Large-Scale Training

DI-star supports both small-scale and large-scale training setups:

| Aspect | Small-Scale | Large-Scale |
|--------|-------------|-------------|
| Hardware | Single machine with 32GB RAM, 8GB GPU | 128 NVIDIA A100 GPUs, ~10,000 CPU cores |
| Batch Size | 4 | 192 per learner |
| Trajectory Length | 16 | 64 |
| Training Time | Days | ~2 months (2.2M iterations) |
| Actor Count | Few | 300 |
| Learner Count | 1 | 4 |

Sources: [docs/guidance_to_small_scale_training.md:255-260](), [docs/guidance_to_small_scale_training.md:279-284]()

## Integration with Supervised Learning

The RL system builds upon the models trained by the Supervised Learning system. The initial SL model provides a foundation that RL refines through self-play.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        A["Human Replays"] --> B["Replay Processing"]
        B --> C["Supervised Learning"]
        C --> D["Initial SL Model"]
        D --> E["Reinforcement Learning"]
        E --> F["League System"]
        F --> G["Active Players"]
        G --> H["Self-Play"]
        H --> I["Refined RL Model"]
        I --> E
    end
```

Sources: [docs/guidance_to_small_scale_training.md:19-21](), [docs/guidance_to_small_scale_training.md:188-208]()

---

# Page: Z Data Generation

# Z Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/agent/default/agent.py](distar/agent/default/agent.py)
- [distar/bin/gen_z.py](distar/bin/gen_z.py)

</details>



## Purpose and Scope

This document explains the Z Data Generation system in DI-star, which extracts strategic information from StarCraft II replay files for use in agent training. Z data consists of valuable strategic patterns like build orders, unit compositions, and building placements that are used to guide agent behavior during both supervised learning and reinforcement learning phases. 

This page focuses specifically on how Z data is extracted from replay files and its structure. For information about how the Z data is used during the training process, see [Supervised Learning (SL)](#3.1) and [Reinforcement Learning (RL)](#3.2).

## What is Z Data?

Z data represents strategic information extracted from successful StarCraft II replay files. It captures patterns of successful play that agents can learn from, serving as expert demonstrations during training. The term "Z" comes from the system's internal name for these strategic features.

Z data consists of three primary components:

1. **Building Order (BO)**: Sequence of buildings and units constructed during a game
2. **Cumulative Statistics**: Units/upgrades acquired throughout the game
3. **Building Locations**: Spatial positions where buildings were placed

```mermaid
graph TD
    subgraph "Z Data Components"
        A["Z Data"] --> B["Building Order (BO)"]
        A --> C["Cumulative Statistics"]
        A --> D["Building Locations"]
        A --> E["Game Loop Information"]
        
        B --> B1["Sequence of action indices"]
        C --> C1["Unit/upgrade statistics"]
        D --> D1["Spatial coordinates"]
        E --> E1["Timing information"]
    end
```

Sources: [distar/bin/gen_z.py:294-297](), [distar/agent/default/agent.py:295-297]()

## Z Data Generation Process

The Z data generation process involves parsing StarCraft II replay files, extracting relevant action sequences, and organizing them into a structured format for agent training.

```mermaid
flowchart LR
    subgraph "Z Data Generation Pipeline"
        A["SC2 Replay Files"] --> B["ReplayDecoder"]
        B --> C["FilterActions"]
        C --> D["Action Processing"]
        D --> E["Z Data Extraction"]
        E --> F["JSON Output"]
    end
    
    subgraph "Parallel Processing"
        W["Worker Processes"] --> B
        R["Result Process"] --> F
    end
```

Sources: [distar/bin/gen_z.py:225-354](), [distar/bin/gen_z.py:400-410]()

### 1. Replay Collection and Parsing

The system begins by collecting high-quality StarCraft II replay files, typically from expert human players who won their matches. These replays are then processed to extract raw action sequences.

The replay parsing uses the StarCraft II API to step through the game state and extract information about:
- Player actions
- Unit states
- Building placements
- Research/upgrades

Sources: [distar/bin/gen_z.py:242-289]()

### 2. Action Filtering

Not all actions in a replay are significant for strategic learning. The `FilterActions` class filters and processes the raw actions to focus on strategically important ones:

- Training actions (creating units)
- Research actions (technology upgrades)
- Building construction
- Morphing (for Zerg units)

The filter also handles cases where multiple identical actions happen in a short timeframe, consolidating them to avoid duplication.

Sources: [distar/bin/gen_z.py:81-205]()

### 3. Z Data Extraction

After filtering actions, the system extracts the three key components of Z data:

```mermaid
graph TD
    subgraph "Z Data Extraction Process"
        A["Filtered Actions"] --> B["Extract Building Order"]
        A --> C["Extract Cumulative Stats"]
        A --> D["Extract Building Locations"]
        
        B --> E["beginning_order"]
        C --> F["cumulative_stat"]
        D --> G["bo_location"]
        
        E --> H["Z Data JSON"]
        F --> H
        G --> H
    end
```

Sources: [distar/bin/gen_z.py:294-297]()

#### Building Order (BO)

The building order represents the sequence of strategic actions taken by a player, encoded as indices in the `BEGINNING_ORDER_ACTIONS` list. These typically include:
- Building construction
- Unit training
- Research/upgrades

Sources: [distar/bin/gen_z.py:294-295]()

#### Cumulative Statistics

Cumulative statistics track what units, buildings, and upgrades were acquired throughout the game. These are represented as a vector where each position corresponds to a specific unit type or upgrade, with 1 indicating it was acquired and 0 indicating it wasn't.

Sources: [distar/bin/gen_z.py:295]()

#### Building Locations

Building locations are spatial coordinates on the StarCraft II map grid where buildings were placed. These are stored as integer indices that can be converted to (x, y) coordinates.

Sources: [distar/bin/gen_z.py:296]()

### 4. Parallel Processing

To efficiently process large numbers of replay files, the system uses parallel processing with multiple worker processes:

```mermaid
flowchart TD
    subgraph "Parallel Z Data Generation"
        A["Replay Files Queue"] --> B1["Worker Process 1"]
        A --> B2["Worker Process 2"]
        A --> B3["Worker Process N"]
        
        B1 --> C["Result Queue"]
        B2 --> C
        B3 --> C
        
        C --> D["Result Process"]
        D --> E["Z Data JSON File"]
    end
```

1. A queue of replay files is created
2. Multiple worker processes pull replay files from the queue
3. Each worker processes its replay and puts the results in a result queue
4. A dedicated result process collects processed data and writes it to a JSON file

Sources: [distar/bin/gen_z.py:49-71](), [distar/bin/gen_z.py:400-410]()

## Z Data Structure

The extracted Z data is stored in a JSON file with the following structure:

```json
{
  "map_name": {
    "race": {
      "born_location": [
        [beginning_order, cumulative_stat, bo_location, game_loop],
        [beginning_order, cumulative_stat, bo_location, game_loop],
        ...
      ]
    }
  }
}
```

Where:
- `map_name`: The name of the StarCraft II map
- `race`: Player race (e.g., "zerg", "terran", "protoss", or combinations for mirror matchups)
- `born_location`: Starting location ID on the map
- `beginning_order`: List of building order action indices
- `cumulative_stat`: List of cumulative statistic indices
- `bo_location`: List of building location indices
- `game_loop`: Game timing information

This structure allows the system to retrieve appropriate Z data based on the current map, race, and starting location during agent training.

Sources: [distar/bin/gen_z.py:49-71](), [distar/agent/default/agent.py:189-211]()

## Usage in Agent Training

During agent training, the Z data guides the agent's learning process:

```mermaid
flowchart LR
    subgraph "Z Data in Agent Training"
        A["Agent Initialization"] --> B["Load Z Data JSON"]
        B --> C["Select Appropriate Z Data"]
        C --> D["Guide Agent Learning"]
        
        E["Map Name"] --> C
        F["Player Race"] --> C
        G["Starting Location"] --> C
    end
```

When an agent is initialized for a new game:

1. It loads the Z data JSON file
2. Based on the current map, race, and starting location, it selects appropriate Z data
3. The selected Z data is used to guide the agent's learning:
   - Building order rewards encourage following successful build sequences
   - Cumulative stat rewards encourage acquiring important units/upgrades
   - Location information guides building placement

Sources: [distar/agent/default/agent.py:145-255](), [distar/agent/default/agent.py:609-613]()

### Reward Mechanisms

The agent receives rewards based on how closely it follows the selected Z data:

- **Build Order Rewards**: Using Levenshtein distance to measure similarity between the agent's build order and the target build order
- **Cumulative Stat Rewards**: Using Hamming distance to measure similarity between the agent's acquired units/upgrades and the target
- **Location Rewards**: Measuring distance between building placements and target locations

Sources: [distar/agent/default/agent.py:614-713]()

## Command-line Usage

The Z data generation script can be run from the command line using:

```bash
python -m distar.bin.gen_z --data <replay_dir_or_file> --name <output_name> --num_workers <n>
```

Parameters:
- `--data`: Path to a directory containing replay files or a text file with replay paths
- `--name`: Name of the output JSON file (saved in `distar/agent/default/lib/`)
- `--num_workers`: Number of parallel worker processes to use (default: 1)

The script will process the specified replays and generate a Z data JSON file that can be used for agent training.

Sources: [distar/bin/gen_z.py:376-410]()

## Summary

Z Data Generation is a crucial component of the DI-star platform that extracts strategic information from StarCraft II replays to guide agent learning. By analyzing successful gameplay patterns and encoding them as structured data, the system enables agents to learn from expert demonstrations during both supervised learning and reinforcement learning phases.

The Z data extraction process involves parsing replay files, filtering actions, extracting key strategic information, and organizing it into a structured format. This data is then used to provide guidance and rewards during agent training, helping agents learn effective StarCraft II strategies.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distar/bin/user_config.yaml](distar/bin/user_config.yaml)

</details>



This page provides an overview of the primary components that make up the DI-star system architecture. It explains how these components interact and function together to create a complete StarCraft II AI training platform. For detailed information about specific components, see the dedicated pages for the [Learner System](#4.1), [Actor System](#4.2), [League System](#4.3), and [Agent Architecture](#4.4).

## System Architecture Overview

DI-star is designed with a modular architecture that separates core concerns into distinct components. This separation enables distributed training capabilities and allows for flexible development and testing.

```mermaid
graph TD
    subgraph "Core Components"
        C["Coordinator"] --> L["Learner"]
        C --> A["Actor"]
        C --> LS["League System"]
        
        A --> AG["Agent"]
        AG --> F["Feature Processor"]
        AG --> M["Model"]
        AG --> AS["Action Selector"]
        
        subgraph "Environment Management"
            A --> ENV["SC2 Environment"]
        end
    end
    
    ENV <--> SC2["StarCraft II Game"]
    
    C <--> DB["Experience Database"]
    L <--> DB
    
    style C fill:white,stroke:black
    style L fill:white,stroke:black
    style A fill:white,stroke:black
    style LS fill:white,stroke:black
    style AG fill:white,stroke:black
    style F fill:white,stroke:black
    style M fill:white,stroke:black
    style AS fill:white,stroke:black
    style ENV fill:white,stroke:black
    style SC2 fill:white,stroke:black
    style DB fill:white,stroke:black
```

Sources: [README.md:119-124](), [distar/bin/user_config.yaml:13-33]()

## Coordinator

The Coordinator is the central orchestrator of the DI-star system. It manages communication between other components and facilitates data flow throughout the system.

### Key Responsibilities:
- Manages communication between Actors and Learners
- Distributes model updates from Learners to Actors
- Collects trajectories from Actors and sends them to Learners
- Interfaces with the League System for opponent selection in self-play

```mermaid
flowchart TD
    subgraph "Coordinator Flow"
        C["Coordinator"]
        
        C -->|"Distributes updated models"| A["Actors"]
        A -->|"Send gameplay trajectories"| C
        C -->|"Sends trajectories"| L["Learners"]
        L -->|"Provide model updates"| C
        
        C <-->|"Opponent selection"| LS["League System"]
    end
    
    style C fill:white,stroke:black
    style A fill:white,stroke:black
    style L fill:white,stroke:black
    style LS fill:white,stroke:black
```

Sources: [README.md:134-139](), [README.md:176-179]()

## Actor System

The Actor system is responsible for interacting with the StarCraft II environment and collecting gameplay data.

### Key Responsibilities:
- Manages StarCraft II environment instances
- Executes agent actions in the environment
- Collects observations and rewards
- Generates gameplay trajectories for training
- Supports both training and evaluation modes

### Actor Configuration:
The Actor can be configured for different job types:
- `train`: Used for RL training data collection
- `eval`: Used for agent evaluation
- `train_test`: Training in single-process mode
- `eval_test`: Evaluation in single-process mode

Sources: [README.md:119-124](), [distar/bin/user_config.yaml:13-33]()

## Learner System

The Learner is responsible for updating model parameters based on gameplay trajectories provided by Actors through the Coordinator.

### Key Responsibilities:
- Processes gameplay trajectories 
- Updates neural network model weights
- Implements learning algorithms (for both SL and RL)
- Distributes updated models back to the Coordinator
- Supports distributed training across multiple GPUs

```mermaid
flowchart LR
    subgraph "Training Data Flow"
        A["Actors"] -->|"Gameplay Trajectories"| C["Coordinator"]
        C -->|"Batched Trajectories"| L["Learner"]
        L -->|"Model Updates"| C
        C -->|"Updated Models"| A
    end
    
    style A fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [README.md:154-159](), [README.md:176-179]()

## League System

The League System manages opponent selection for training in self-play reinforcement learning scenarios.

### Key Responsibilities:
- Maintains a population of agent models at different skill levels
- Selects appropriate opponents for training matches
- Manages historical models for continuity in training
- Supports different training schemes (self-play, fixed opponents, etc.)

```mermaid
graph TD
    subgraph "League System"
        LS["League Manager"]
        LS --> AP["Active Players"]
        LS --> HP["Historical Players"]
        LS --> BO["Bot Opponents"]
        
        LS <--> MM["Matchmaking System"]
    end
    
    C["Coordinator"] <--> LS
    
    style LS fill:white,stroke:black
    style AP fill:white,stroke:black
    style HP fill:white,stroke:black
    style BO fill:white,stroke:black
    style MM fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [README.md:176-179](), [README.md:169-173]()

## Agent Architecture

The Agent is the decision-making entity that processes observations from the StarCraft II environment and selects actions.

### Key Components:
- **Feature Processor**: Transforms raw game observations into features for the neural network
- **Neural Network Model**: Processes features to generate policy and value predictions
- **Action Selector**: Converts neural network outputs into valid game actions
- **Statistics Z**: A mechanism for tracking build orders and game statistics

```mermaid
graph TD
    subgraph "Agent Architecture"
        AG["Agent"]
        
        AG --> FP["Feature Processor"]
        AG --> NNM["Neural Network Model"]
        AG --> AS["Action Selector"]
        
        Z["Statistics Z"] --> AG
        BOT["Build Order Tracker"] --> AG
        
        FP -->|"Processed Features"| NNM
        NNM -->|"Policy & Value"| AS
    end
    
    ENV["Environment"] -->|"Observations"| FP
    AS -->|"Actions"| ENV
    
    style AG fill:white,stroke:black
    style FP fill:white,stroke:black
    style NNM fill:white,stroke:black
    style AS fill:white,stroke:black
    style Z fill:white,stroke:black
    style BOT fill:white,stroke:black
    style ENV fill:white,stroke:black
```

Sources: [distar/bin/user_config.yaml:4-12](), [README.md:119-124]()

## Component Interaction in Different Training Modes

DI-star supports two primary training paradigms: Supervised Learning (SL) and Reinforcement Learning (RL). The core components interact differently depending on the training mode.

### Supervised Learning Mode

In SL mode, the system learns from human replay data:

```mermaid
flowchart TD
    subgraph "Supervised Learning Pipeline"
        RA["Replay Actor"] -->|"Decoded Replay Data"| C["Coordinator"]
        C -->|"Training Data"| L["Learner"]
        L -->|"Model Updates"| C
    end
    
    R["Human Replays"] --> RA
    
    style R fill:white,stroke:black
    style RA fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [README.md:127-139](), [README.md:154-159]()

### Reinforcement Learning Mode

In RL mode, the system learns through self-play or against built-in bots:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Pipeline"
        A["Actors"] -->|"Gameplay Trajectories"| C["Coordinator"]
        C -->|"Training Data"| L["Learner"]
        L -->|"Model Updates"| C
        C -->|"Updated Models"| A
        
        LS["League System"] <-->|"Opponent Selection"| C
        A <-->|"Game Interaction"| ENV["SC2 Environment"]
    end
    
    style A fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
    style LS fill:white,stroke:black
    style ENV fill:white,stroke:black
```

Sources: [README.md:162-180]()

## Distributed Training Support

DI-star's architecture supports distributed training across multiple machines and GPUs:

### Distribution Patterns:

| Component | Distribution Method | Configuration |
|-----------|---------------------|--------------|
| Coordinator | Single instance per training run | N/A |
| Learner | Multiple instances, data-parallel training | `--init_method`, `--rank`, `--world_size` |
| Actor | Multiple instances, environment parallelization | `env_num` |
| League | Single instance per training run | N/A |

```mermaid
graph TD
    subgraph "Distributed System"
        C["Coordinator"] 
        
        subgraph "Learners"
            L1["Learner 0"] 
            L2["Learner 1"]
            L3["..."]
            L4["Learner N"]
        end
        
        subgraph "Actors"
            A1["Actor 0"]
            A2["Actor 1"] 
            A3["..."]
            A4["Actor M"]
        end
        
        LS["League System"]
    end
    
    C <--> L1
    C <--> L2
    C <--> L3
    C <--> L4
    
    C <--> A1
    C <--> A2
    C <--> A3
    C <--> A4
    
    C <--> LS
    
    style C fill:white,stroke:black
    style L1 fill:white,stroke:black
    style L2 fill:white,stroke:black
    style L3 fill:white,stroke:black
    style L4 fill:white,stroke:black
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style A4 fill:white,stroke:black
    style LS fill:white,stroke:black
```

Sources: [README.md:141-160](), [README.md:181-182]()

## Component Configuration

Components in DI-star are configured through YAML files. The configuration system allows tuning various aspects of each component.

### Key Configuration Categories:

| Component | Configuration Keys | Description |
|-----------|-------------------|-------------|
| Agent | `z_path`, `show_Z`, `zero_z_exceed_loop` | Controls agent behavior and statistics tracking |
| Actor | `job_type`, `gpu_batch_inference`, `env_num` | Controls actor behavior and environment management |
| Environment | `map_name`, `player_ids`, `races` | Controls StarCraft II environment settings |
| Feature | `zero_z_value`, `zergling_num` | Controls feature processing parameters |

Sources: [distar/bin/user_config.yaml:1-44]()

## Summary

The core components of DI-star work together to create a flexible and scalable platform for training StarCraft II AI agents. The modular design allows for both single-machine and distributed training setups, supporting both supervised learning from replays and reinforcement learning through self-play or against built-in bots.

For more detailed information on specific components, see the dedicated pages on:
- [Learner System](#4.1)
- [Actor System](#4.2)
- [League System](#4.3)
- [Agent Architecture](#4.4)

The [Configuration System](#5) page provides more details on how to configure these components for different training scenarios.

---

# Page: Learner System

# Learner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/ctools/torch_utils/lr_scheduler_util.py](distar/ctools/torch_utils/lr_scheduler_util.py)
- [distar/ctools/worker/learner/base_learner.py](distar/ctools/worker/learner/base_learner.py)

</details>



The Learner System is a core component of DI-star responsible for updating model parameters during training. It handles the training loop, including data loading, forward and backward passes, optimization, and checkpointing. The system is designed to support both supervised learning (SL) and reinforcement learning (RL) training paradigms and can work in both single-machine and distributed training environments.

For information about the Actor System which handles environment interactions and data collection, see [Actor System](#4.2). For information about the overall training pipeline, see [Training Pipeline](#3).

## 1. System Architecture

The Learner System is built around the `BaseLearner` abstract base class, which defines the core functionality for model learning in DI-star. Specific implementations for supervised and reinforcement learning inherit from this base class.

### Learner System Architecture Diagram

```mermaid
graph TD
    subgraph "BaseLearner Components"
        BaseLearner["BaseLearner"] --> Model["_model"]
        BaseLearner --> Optimizer["_optimizer"]
        BaseLearner --> LRScheduler["_lr_scheduler"]
        BaseLearner --> DataLoader["_dataloader"]
        BaseLearner --> Loss["_loss"]
        BaseLearner --> Hooks["_hooks"]
        BaseLearner --> CheckpointManager["_checkpointer_manager"]
        BaseLearner --> LogBuffer["_log_buffer"]
        
        Hooks --> BeforeRunHooks["before_run hooks"]
        Hooks --> BeforeIterHooks["before_iter hooks"]
        Hooks --> AfterIterHooks["after_iter hooks"]
        Hooks --> AfterRunHooks["after_run hooks"]
        
        Optimizer --> AdamOptimizer["Adam Optimizer"]
        LRScheduler --> WarmupScheduler["GradualWarmupScheduler/MultiStepLR"]
    end
```

Sources: [distar/ctools/worker/learner/base_learner.py:24-383]()

## 2. Initialization Process

The Learner System's initialization process involves several key steps that set up the training environment:

### Learner Initialization Flow

```mermaid
flowchart TD
    Init["__init__"] --> LoadConfig["Load configuration"]
    LoadConfig --> SetupDistributed["Setup distributed training (if enabled)"]
    SetupDistributed --> InitModel["_init_model()"]
    InitModel --> SetupDataloader["_setup_dataloader()"]
    SetupDataloader --> SetupOptimizer["_setup_optimizer()"]
    SetupOptimizer --> SetupLoss["_setup_loss()"]
    SetupLoss --> SetupWrapper["_setup_wrapper()"]
    SetupWrapper --> SetupHook["_setup_hook()"]
    SetupHook --> SetupLogger["Setup loggers"]
    SetupLogger --> RegisterStats["Register statistics"]
```

The initialization process includes:

1. **Configuration Loading**: Merges default config with user-provided settings
2. **Device Selection**: Sets up CUDA if available and requested
3. **Distributed Setup**: Initializes distributed backend if multiple GPUs/nodes are used
4. **Model Initialization**: Sets up the neural network model and moves it to the appropriate device
5. **Dataloader Setup**: Configures data loading mechanisms (abstract method implemented by subclasses)
6. **Optimizer Setup**: Initializes Adam optimizer and learning rate scheduler
7. **Loss Setup**: Creates the loss computation module (abstract method implemented by subclasses)
8. **Hooks Registration**: Sets up hooks for various training stages
9. **Logging Setup**: Initializes logging and metrics recording

Sources: [distar/ctools/worker/learner/base_learner.py:37-88]()

## 3. Training Process

The heart of the Learner System is the training loop, which orchestrates the model update process:

### Training Loop Diagram

```mermaid
sequenceDiagram
    participant BL as BaseLearner
    participant Hooks as Hooks
    participant DL as DataLoader
    participant M as Model
    participant L as Loss
    participant O as Optimizer
    
    BL->>Hooks: call_hook('before_run')
    loop For max_iterations
        BL->>DL: _get_iter_data()
        BL->>Hooks: call_hook('before_iter')
        BL->>BL: _train(data)
        activate BL
        BL->>M: Forward pass
        M-->>BL: Return processed data
        BL->>L: Compute loss
        L-->>BL: Return loss variables
        BL->>BL: Backward pass
        BL->>BL: Sync gradients (if distributed)
        BL->>BL: Clip gradients
        BL->>O: Update parameters
        deactivate BL
        BL->>Hooks: call_hook('after_iter')
        BL->>BL: Increment iteration counter
    end
    BL->>Hooks: call_hook('after_run')
```

Each training iteration involves:

1. **Data Retrieval**: Getting a batch of data from the dataloader
2. **Forward Pass**: Processing the data through the model
3. **Loss Computation**: Calculating the loss for optimization
4. **Backward Pass**: Computing gradients
5. **Gradient Synchronization**: Syncing gradients across devices in distributed mode
6. **Gradient Clipping**: Applying gradient norm constraints
7. **Parameter Update**: Updating model weights via the optimizer

The training loop is surrounded by hook calls that allow for custom operations at different stages.

Sources: [distar/ctools/worker/learner/base_learner.py:248-272](), [distar/ctools/worker/learner/base_learner.py:186-213]()

## 4. Learning Rate Management

The Learner System supports flexible learning rate scheduling, including a gradual warmup strategy:

```mermaid
graph LR
    subgraph "Learning Rate Management"
        Setup["_setup_optimizer()"] --> CheckWarmup["Check use_warmup"]
        CheckWarmup -->|Yes| Warmup["GradualWarmupScheduler"]
        CheckWarmup -->|No| Regular["MultiStepLR"]
        
        Warmup --> AfterScheduler["_after_lr_scheduler (MultiStepLR)"]
        
        Regular --> Decay["Apply lr_decay at intervals"]
        AfterScheduler --> Decay
    end
```

The learning rate scheduler supports:

1. **Standard Decay**: Regular MultiStepLR with decay at specified intervals
2. **Warmup Schedule**: GradualWarmupScheduler that gradually increases the learning rate before handing off to the regular scheduler

This approach helps stabilize training, especially in the early stages.

Sources: [distar/ctools/worker/learner/base_learner.py:157-181](), [distar/ctools/torch_utils/lr_scheduler_util.py:7-48]()

## 5. Hooks System

The Hooks System provides a flexible mechanism for extending the Learner's functionality:

```mermaid
graph TD
    subgraph "Hook System"
        Register["register_hook()"] --> Hooks["_hooks dictionary"]
        Hooks --> BeforeRun["before_run hooks"]
        Hooks --> BeforeIter["before_iter hooks"]
        Hooks --> AfterIter["after_iter hooks"]
        Hooks --> AfterRun["after_run hooks"]
        
        CallHook["call_hook(name)"] --> ExecuteHooks["Execute all hooks for the specified stage"]
        
        BeforeRun --> CommonHooks["Common Hooks:
- Setup
- Logging
- Checkpointing
- Evaluation"]
        BeforeIter --> CommonHooks
        AfterIter --> CommonHooks
        AfterRun --> CommonHooks
    end
```

Hooks allow for injecting custom behavior at four key points in the training process:
- **before_run**: Before the training loop starts
- **before_iter**: Before each training iteration
- **after_iter**: After each training iteration
- **after_run**: After the training loop completes

Common hooks include logging metrics, saving checkpoints, evaluating the model, and adjusting hyperparameters.

Sources: [distar/ctools/worker/learner/base_learner.py:98-107](), [distar/ctools/worker/learner/base_learner.py:238-246](), [distar/ctools/worker/learner/base_learner.py:282-291]()

## 6. Distributed Training Support

The Learner System supports distributed training across multiple GPUs or nodes:

```mermaid
graph TD
    subgraph "Distributed Training"
        Config["use_distributed = True"] --> DistInit["dist_init()"]
        DistInit --> RankAssign["Assign rank & world_size"]
        RankAssign --> ModelWrap["Wrap model in DistModule"]
        
        Training["Training process"] --> SyncGrad["model.sync_gradients()"]
        SyncGrad --> Update["Continue with update"]
        
        RankOps["Rank-specific operations"] --> CheckRank{"rank == 0?"}
        CheckRank -->|Yes| MainOps["Main process operations:
- Logging
- Checkpointing
- Reporting"]
        CheckRank -->|No| SkipOps["Skip operations"]
    end
```

Key aspects of distributed training:
1. **Initialization**: Setting up the distributed backend with proper rank assignment
2. **Model Wrapping**: Using DistModule to enable gradient synchronization
3. **Gradient Sync**: Synchronizing gradients across devices during backpropagation
4. **Rank-Based Operations**: Performing certain operations only on the main process (rank 0)

This enables efficient scaling of training across multiple computational resources.

Sources: [distar/ctools/worker/learner/base_learner.py:54-59](), [distar/ctools/worker/learner/base_learner.py:93-95](), [distar/ctools/worker/learner/base_learner.py:207-208]()

## 7. Logging and Metrics

The Learner System includes comprehensive logging and metrics tracking:

| Metric Type | Description | Registration |
|-------------|-------------|--------------|
| `cur_lr` | Current learning rate | Registered in both record and TensorBoard |
| `data_time` | Time spent in data loading | Tracked via time_wrapper |
| `train_time` | Time spent in training | Tracked via time_wrapper |
| `forward_time` | Time for forward pass | Measured with timer |
| `backward_time` | Time for backward pass | Measured with timer |
| `gradient` | Gradient norm | Computed after clipping |
| Loss metrics | Various loss components | Registered by _loss.register_stats |

The log buffer collects these metrics during training, and they are periodically reported through:
- Console logging
- TensorBoard visualizations
- Internal variable records

Sources: [distar/ctools/worker/learner/base_learner.py:215-237](), [distar/ctools/worker/learner/base_learner.py:110-132]()

## 8. Integration with DI-star System

The Learner System integrates with the overall DI-star architecture as follows:

```mermaid
graph TD
    subgraph "DI-star Training Pipeline"
        Actor["Actor System"] -->|"Trajectories"| Coordinator["Coordinator"]
        Coordinator -->|"Batched Data"| Learner["Learner System"]
        Learner -->|"Model Updates"| Coordinator
        Coordinator -->|"Updated Model"| Actor
        
        League["League System"] -->|"Opponent Selection"| Coordinator
        
        SL["Supervised Learning"] -->|"Initial Model"| RL["Reinforcement Learning"]
        RL --> Learner
    end
```

The Learner System receives processed data batches from the coordinator, which collects trajectories from actors interacting with the StarCraft II environment. After updating the model, the Learner sends the improved parameters back to the coordinator for distribution to actors.

In the overall pipeline, the Learner is used in both supervised learning (training from human replays) and reinforcement learning (training from self-play) phases, with different specific implementations for each paradigm.

Sources: [distar/ctools/worker/learner/base_learner.py:24-26]()

## 9. Customization and Extension

The Learner System is designed for extensibility through:

1. **Subclassing BaseLearner**: Implementing abstract methods for specific learning algorithms:
   - `_setup_dataloader()`: Define how training data is loaded
   - `_setup_model()`: Initialize the model architecture
   - `_setup_loss()`: Define the loss computation logic

2. **Custom Hooks**: Adding hooks for specific functionality:
   ```python
   learner.register_hook(CustomHook())
   ```

3. **Configuration**: Extensive configuration options through YAML files and dictionaries

This flexibility allows for implementing various learning algorithms while reusing the core training infrastructure.

Sources: [distar/ctools/worker/learner/base_learner.py:135-155]()

## 10. Checkpoint Management

The Learner System includes robust checkpoint management for saving and resuming training:

```mermaid
graph TD
    subgraph "Checkpoint Management"
        Init["Initialize _checkpointer_manager"] --> AutoCheckpoint["@auto_checkpoint decorator"]
        AutoCheckpoint --> Run["run() method"]
        
        Run --> SaveHook["save_ckpt_after_run hook"]
        Run -->|"Exception"| AutoSave["Automatic save_checkpoint()"]
        
        SaveHook --> SaveState["Save model state dict"]
        AutoSave --> SaveState
        
        SaveState --> SaveOptim["Save optimizer state"]
        SaveOptim --> SaveLR["Save lr_scheduler state"]
        SaveLR --> SaveIter["Save iteration counter"]
        
        LoadPath["_load_path property"] --> Resume["Resume from checkpoint"]
    end
```

The checkpointing system ensures that training progress is not lost due to interruptions and allows for seamless resumption of training runs.

Sources: [distar/ctools/worker/learner/base_learner.py:247-248](), [distar/ctools/worker/learner/base_learner.py:302-314]()

---

# Page: Actor System

# Actor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/actor/actor.py](distar/actor/actor.py)

</details>



## Overview

The Actor System is a core component of the DI-star platform responsible for managing interactions between agents and the StarCraft II environment. It handles environment initialization, observation processing, action execution, and data collection for training. The Actor System serves as the bridge between the neural network models that drive agent behavior and the game environment.

For details about agent implementation and architecture, see [Agent Architecture](#4.4). For information about training systems that work with data collected by actors, see [Learner System](#4.1).

Sources: [distar/actor/actor.py:23-388]()

## Actor System Architecture

The Actor System is designed around a central `Actor` class that orchestrates multiple processes and components to efficiently interact with the StarCraft II environment.

```mermaid
flowchart TD
    subgraph "Actor System"
        A["Actor"] --> B["ActorComm"]
        A --> C["SC2Env"]
        A --> D["Agent Instances"]
        
        B <--> E["Coordinator"]
        C <--> F["StarCraft II Game"]
        D --> G["Model Inference"]
        
        A --> H["Processes Management"]
        H --> I["Multi-process Inference"]
        
        B --> J["Job Management"]
        B --> K["Data Transfer"]
        B --> L["Model Updates"]
    end
    
    F --> M["Game Observations"]
    M --> A
    A --> N["Game Actions"]
    N --> F
    
    E --> O["Training Data"]
    K --> O
```

**Actor System Components**

- **Actor**: The main class that orchestrates the entire system
- **ActorComm**: Handles communication with the coordinator for distributed training
- **SC2Env**: Manages the StarCraft II game environment
- **Agent Instances**: Multiple agent instances that can interact with the environment
- **Process Management**: Handles multi-process execution for parallelized environment interaction

Sources: [distar/actor/actor.py:23-36](), [distar/actor/actor.py:40-104]()

## Job Types and Operation Modes

The Actor System can operate in different modes depending on the job type configured:

```mermaid
flowchart LR
    A["Actor"] --> B["Job Types"]
    
    B --> C["train"]
    B --> D["test"]
    B --> E["eval"]
    B --> F["train_test"]
    
    C --> G["Multi-process with Coordinator"]
    D --> H["Single-process Testing"]
    E --> I["Evaluation Mode"]
    F --> J["Supervised Training Tests"]
    
    A --> K["Execution Modes"]
    K --> L["Single Process Inference"]
    K --> M["Multi-process Inference"]
    K --> N["GPU Batch Inference"]
```

- **Train Mode**: Connects to a coordinator, runs multiple environments in parallel, collects data for learning
- **Test Mode**: Runs a single environment for testing agent performance
- **Eval Mode**: Evaluates agent performance in multiple environments
- **Train_test Mode**: Used for supervised learning testing with teacher models

The Actor can also use GPU batch inference for improved performance when running on capable hardware.

Sources: [distar/actor/actor.py:28-31](), [distar/actor/actor.py:325-348]()

## Core Inference Loop

The core of the Actor System is the inference loop that handles the interaction between agents and the environment:

```mermaid
sequenceDiagram
    participant A as "Actor"
    participant E as "SC2Env"
    participant AG as "Agents"
    participant C as "ActorComm"
    
    A->>E: reset()
    E-->>A: observations, game_info, map_name
    A->>AG: reset(map_name, race, game_info, observations)
    
    loop Until Episode End
        A->>AG: step(observations)
        AG-->>A: actions
        A->>E: step(actions)
        E-->>A: next_observations, reward, done
        
        opt Training Mode
            A->>AG: collect_data(observations, reward, done)
            AG-->>A: trajectory_data
            A->>C: send_data(trajectory_data)
        end
        
        alt done == True
            A->>C: send_result(result_info)
            break Episode Finished
            end
        else done == False
            A->>A: observations = next_observations
        end
    end
```

The inference loop maintains the following workflow:
1. Reset the environment to start a new episode
2. Initialize agents with the new game state
3. For each step in the episode:
   - Get actions from agents
   - Execute actions in the environment
   - Collect and process the results
   - Send data to learners (in training mode)
4. When an episode ends, send result information and start a new episode

Sources: [distar/actor/actor.py:105-266]()

## Multi-process and GPU Optimization

For efficient operation, the Actor System supports multi-process execution and GPU batch inference:

```mermaid
flowchart TD
    subgraph "Actor System"
        A["Actor.run()"] --> B{"Job Type?"}
        
        B -->|"test"| C["_inference_loop()"]
        
        B -->|"train/eval"| D["_start_multi_inference_loop()"]
        D --> E["Create Child Processes"]
        E --> F["Run _inference_loop() in each process"]
        
        D --> G{"GPU Batch Inference?"}
        G -->|"Yes"| H["_gpu_inference_loop()"]
        G -->|"No"| I["Manage Process Communication"]
        
        H --> J["Move Models to GPU"]
        H --> K["Batch Process Observations"]
        
        I --> L["Update Models"]
        I --> M["Collect Results"]
    end
```

- **Multi-process Execution**: The system creates multiple processes, each running an inference loop with its own environment instance
- **GPU Batch Inference**: When enabled, agent observations are batched and processed on the GPU for better performance
- **Process Management**: Communication between processes is managed through pipes and a result queue

Sources: [distar/actor/actor.py:268-300](), [distar/actor/actor.py:302-320]()

## Environment and Agent Management

The Actor System handles the setup and management of both the environment and the agents:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["SC2Env"] --> B["StarCraft II Client"]
        A --> C["Map Configuration"]
        A --> D["Race Selection"]
    end
    
    subgraph "Agent Management"
        E["Agent Initialization"] --> F["Model Loading"]
        E --> G["Player ID Assignment"]
        E --> H["Race Assignment"]
        
        F --> I["Model Sharing"]
        F --> J["Teacher Model Setup"]
    end
    
    K["Actor._setup_agents()"] --> E
    K --> L["Model Path Configuration"]
    
    M["Actor._inference_loop()"] --> A
    M --> N["Episode Management"]
    N --> O["Data Collection"]
```

- **Environment Setup**: Configures the SC2Env with appropriate settings
- **Agent Management**: Creates and initializes agent instances, loads models
- **Model Sharing**: Optimizes memory usage by sharing models between agents when possible
- **Teacher Models**: For supervised learning, teacher models can be loaded alongside regular models

Sources: [distar/actor/actor.py:40-104](), [distar/actor/actor.py:105-117]()

## Communication and Data Flow

In training mode, the Actor System communicates with other components through an ActorComm instance:

```mermaid
flowchart LR
    subgraph "Actor System"
        A["Actor"] --> B["ActorComm"]
    end
    
    subgraph "Communication Tasks"
        B --> C["ask_for_job()"]
        B --> D["send_data()"]
        B --> E["send_result()"]
        B --> F["update_model()"]
        B --> G["async_update_model()"]
    end
    
    C --> H["Coordinator"]
    D --> I["Learner"]
    E --> J["League System"]
    H --> K["Job Assignment"]
    K --> A
    I --> L["Model Updates"]
    L --> F
```

The communication system handles:
- Requesting jobs from the coordinator
- Sending collected trajectory data to learners
- Sending game results for league management
- Receiving updated models from learners
- Synchronous or asynchronous model updates

Sources: [distar/actor/actor.py:35-36](), [distar/actor/actor.py:170-187](), [distar/actor/actor.py:230-251]()

## Data Collection Process

During training, the Actor System collects data from agent-environment interactions:

```mermaid
sequenceDiagram
    participant A as "Actor"
    participant AG as "Agent"
    participant C as "ActorComm"
    participant L as "Learner"
    
    A->>AG: collect_data(observations, reward, done)
    AG-->>A: trajectory_data
    
    opt Send Data Players
        A->>C: send_data(trajectory_data, player_id)
        C->>L: trajectory_data
    end
    
    alt Episode End
        A->>AG: get_unit_num_info() & get_stat_data()
        AG-->>A: stats_data
        A->>C: send_result(result_info)
    end
```

The collected data includes:
- Trajectory data: observations, actions, rewards for reinforcement learning
- Statistics data: unit counts, build orders, win/loss results
- Game metadata: game duration, steps, iterations

Sources: [distar/actor/actor.py:170-187](), [distar/actor/actor.py:230-251]()

## Configuration Options

The Actor System can be configured through various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| job_type | Type of job (train, test, eval) | - |
| league_job_type | Type of league job | 'train' |
| gpu_batch_inference | Whether to use GPU batch inference | False |
| env_num | Number of environment instances | 1 |
| episode_num | Number of episodes to run | 1 |
| print_freq | Frequency of logging information | 100 |
| use_cuda | Whether to use CUDA for inference | False |
| player_ids | IDs of players in the game | - |

The configuration is loaded from a default configuration file and can be overridden by the provided configuration.

Sources: [distar/actor/actor.py:20-27](), [distar/actor/actor.py:302-320]()

## Integration with the DI-star Platform

The Actor System integrates with the broader DI-star platform:

```mermaid
flowchart TD
    subgraph "DI-star Platform"
        A["Coordinator"] --> B["Actor System"]
        A --> C["Learner System"]
        A --> D["League System"]
        
        B --> E["StarCraft II Environment"]
        B --> F["Agent Instances"]
        
        B -->|"Trajectory Data"| C
        C -->|"Model Updates"| B
        
        B -->|"Game Results"| D
        D -->|"Opponent Selection"| B
    end
```

- **Coordinator Interaction**: The Actor receives jobs and configurations from the coordinator
- **Learner Integration**: Sends trajectory data to learners and receives model updates
- **League System**: Reports game results to the league system for opponent selection
- **Environment Management**: Handles all interactions with the StarCraft II environment

Sources: [distar/actor/actor.py:170-187](), [distar/actor/actor.py:230-251](), [distar/actor/actor.py:325-348]()

---

# Page: League System

# League System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/ctools/worker/league/cum_stat.py](distar/ctools/worker/league/cum_stat.py)
- [distar/ctools/worker/league/unit_num_stat.py](distar/ctools/worker/league/unit_num_stat.py)

</details>



## Purpose and Scope

The League System is a core component of the DI-star platform responsible for managing opponent selection during reinforcement learning training. It maintains a population of diverse opponents for effective self-play training, tracks performance statistics, and implements matchmaking strategies to ensure optimal learning progression.

This page focuses on the League System's architecture, components, and integration with the reinforcement learning pipeline. For information about the Reinforcement Learning System itself, see [Reinforcement Learning (RL)](#3.2). For details about the Actor System that interfaces with the StarCraft II environment, see [Actor System](#4.2).

## League System Architecture

The League System serves as the backbone of self-play training, managing a diverse set of opponents that help agents explore the complex strategy space of StarCraft II.

```mermaid
graph TD
    subgraph "League System"
        LM["League Manager"] --> AP["Active Players"]
        LM --> HP["Historical Players"]
        LM --> BO["Bot Opponents"]
        LM --> MM["Matchmaking"]
        
        AP --> ST["Statistical Tracking"]
        HP --> ST
        
        MM --> OS["Opponent Selection"]
    end
    
    subgraph "External Interactions"
        RL["RL System"] <--> LM
        A["Actor System"] --> ST
    end
```

**Diagram: League System Components and Interactions**

Sources: 
- Based on the overall system architecture diagram provided

The League System consists of several key components:

1. **League Manager**: Orchestrates the entire league, maintaining player populations and facilitating matchmaking
2. **Player Populations**: 
   - Active Players: Currently training agents
   - Historical Players: Previously trained agents preserved for diversity
   - Bot Opponents: Built-in AI or rule-based opponents
3. **Matchmaking**: Selects appropriate opponents for effective learning
4. **Statistical Tracking**: Collects and analyzes performance data from matches

## Player Management

The League System maintains different categories of players to ensure a diverse and challenging set of opponents during training.

```mermaid
graph TD
    subgraph "Player Population Management"
        LM["League Manager"]
        
        LM --> AP["Active Players"]
        LM --> HP["Historical Players"]
        LM --> BO["Bot Opponents"]
        
        AP --> PS["Player Snapshot"]
        PS --> HP
        
        subgraph "Player Properties"
            PID["Player ID"]
            ER["ELO Rating"]
            MM["Model Metadata"]
            PS2["Performance Stats"]
        end
        
        AP --- PID
        AP --- ER
        AP --- MM
        AP --- PS2
    end
```

**Diagram: Player Population Structure**

Sources:
- Based on the overall system architecture and training pipeline diagrams provided

### Active Players

Active players represent agents currently in training. These players continuously update their models through reinforcement learning and contribute to the diversity of the league.

### Historical Players

Historical players are snapshots of active players taken at various stages of training. They provide a stable benchmark for evaluating progress and ensure training against a variety of skill levels and strategies.

### Bot Opponents

Bot opponents include built-in AI opponents or rule-based bots that offer consistent challenges and can help explore specific strategies or scenarios.

## Matchmaking System

The matchmaking system is responsible for selecting appropriate opponents for each training match, balancing between:

1. Learning from stronger opponents
2. Consolidating skills against weaker opponents
3. Exploring diverse strategies

```mermaid
flowchart TD
    RL["RL System"] -->|"Request Match"| LM["League Manager"]
    LM --> MM["Matchmaking"]
    
    subgraph "Matchmaking Process"
        MM -->|"Query"| AP["Active Players"]
        MM -->|"Query"| HP["Historical Players"] 
        MM -->|"Query"| BO["Bot Opponents"]
        
        MM -->|"Selection Criteria"| SC["Selection Criteria"]
        SC --> SL["Skill Level"]
        SC --> SD["Strategy Diversity"]
        SC --> PR["Previous Results"]
    end
    
    MM -->|"Selected Opponent"| LM
    LM -->|"Opponent Reference"| RL
```

**Diagram: Matchmaking Workflow**

Sources:
- Based on the training pipeline and league system diagrams provided

The matchmaking system likely implements various selection strategies, including:

- **Random Selection**: Simple random opponent selection
- **Skill-Based Matching**: Selecting opponents of appropriate skill level
- **Prioritized Fictitious Self-Play**: Prioritizing opponents that previously defeated the agent
- **Nash Sampling**: Selecting opponents based on Nash equilibrium calculations

## Statistical Tracking

The League System maintains detailed statistics about player performance and unit usage to inform matchmaking decisions and track training progress.

```mermaid
graph TD
    subgraph "Statistical Tracking Components"
        MS["Match Statistics"]
        
        MS --> UNS["UnitNumStat"]
        MS --> CS["CumStat"]
        
        UNS --> UD["Unit Distribution Analysis"]
        CS --> PA["Performance Analysis"]
        
        UD --> MM["Matchmaking"]
        PA --> MM
    end
```

**Diagram: Statistical Tracking System**

Sources:
- [distar/ctools/worker/league/unit_num_stat.py:8-144]()
- [distar/ctools/worker/league/cum_stat.py:12-104]()

### Unit Number Statistics

The `UnitNumStat` class records the distribution of unit types produced by players across matches. This information helps track strategic tendencies and ensure diverse opponent selection.

Key features:
- Tracks unit production for all three StarCraft II races (Zerg, Terran, Protoss)
- Uses exponential moving average (EMA) to track trends over time
- Normalizes unit counts to enable meaningful comparisons

Sources:
- [distar/ctools/worker/league/unit_num_stat.py:8-144]()

### Cumulative Statistics

The `CumStat` class maintains cumulative statistics about player performance across multiple dimensions, including:

- Win rates against different opponents
- Performance with different strategies
- Map-specific performance
- Strategic tendencies

This class categorizes statistics into four types based on build order execution:
1. Out-of-build-order and incomplete (0)
2. Out-of-build-order but complete (1)
3. In-build-order but incomplete (2)
4. In-build-order and complete (3)

Sources:
- [distar/ctools/worker/league/cum_stat.py:12-104]()

## Integration with RL Training

The League System is tightly integrated with the Reinforcement Learning training pipeline, facilitating efficient self-play learning.

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant LM as League Manager
    participant A as Actor
    participant L as Learner
    
    C->>LM: Request opponent
    LM->>LM: Run matchmaking
    LM-->>C: Return selected opponent
    C->>A: Configure match with opponent
    A->>A: Run StarCraft II match
    A-->>C: Return match trajectories
    C->>LM: Update match statistics
    C->>L: Send trajectories for learning
    L-->>C: Return model updates
    C->>A: Update model weights
    
    Note over C,LM: The cycle continues with increasingly diverse and challenging opponents
```

**Diagram: League System in RL Training Loop**

Sources:
- Based on the distributed training architecture diagram provided

The integration between the League System and RL training provides several key benefits:

1. **Curriculum Learning**: Gradually exposing the agent to more challenging opponents
2. **Catastrophic Forgetting Prevention**: Maintaining performance against earlier strategies
3. **Exploration of Strategy Space**: Encouraging discovery of diverse strategies
4. **Performance Measurement**: Providing consistent benchmarks for progress evaluation

## Conclusion

The League System is a crucial component of the DI-star platform that ensures effective reinforcement learning through intelligent opponent selection and management. By maintaining a diverse population of opponents and tracking detailed performance statistics, it enables agents to explore the complex strategy space of StarCraft II and develop robust, adaptable gameplay.

The statistical tracking components, particularly `UnitNumStat` and `CumStat`, provide valuable insights into agent performance and strategic tendencies, informing matchmaking decisions and helping measure training progress.

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/agent/default/lib/stat.py](distar/agent/default/lib/stat.py)
- [distar/agent/default/model/head/action_type_head.py](distar/agent/default/model/head/action_type_head.py)
- [distar/agent/default/rl_training/as_rl_utils.py](distar/agent/default/rl_training/as_rl_utils.py)
- [distar/bin/play.py](distar/bin/play.py)
- [docs/agent.md](docs/agent.md)

</details>



This page describes the internal architecture of agents in the DI-star system, including how agents process observations from the StarCraft II environment and select actions. For information about the training of agents, see [Training Pipeline](#3), and for details about how agents interact with the environment, see [Actor System](#4.2).

## Agent Overview

The agent architecture in DI-star follows a policy-value network design commonly used in deep reinforcement learning for complex games. Agents receive observations from the StarCraft II environment, process them through a neural network, and output actions to be executed in the game.

```mermaid
flowchart LR
    subgraph "Agent Architecture"
        direction TB
        Obs["Observation"] --> Features["Feature Extraction"]
        Features --> Core["Core Network (LSTM)"]
        Core --> PolicyHeads["Policy Heads"]
        Core --> ValueHead["Value Head"]
        PolicyHeads --> ActionSelection["Action Selection"]
        ActionSelection --> Action["Action Output"]
        Stats["Stat Tracking"] -.-> Core
    end
```

Sources: [distar/agent/default/lib/stat.py](), [docs/agent.md]()

## Observation Processing

When an agent receives an observation from the environment, it contains three primary components:

| Observation Component | Description |
|------------------------|-------------|
| `raw_obs` | Raw observation data from the StarCraft II client in protobuf format |
| `opponent_obs` | Observation data for the opponent (used in certain training scenarios) |
| `action_result` | Result of the previous action executed by the agent |

The agent processes these observations by:
1. Extracting features from the raw observation
2. Tracking game statistics and unit counts
3. Encoding the processed features for the neural network

## Agent Action Structure

Actions in DI-star are structured as dictionaries with the following components:

| Action Component | Description |
|-------------------|-------------|
| `func_id` | Ability ID from pysc2 that defines what action to take |
| `skip_steps` | Number of frames to skip before the next observation is needed |
| `queued` | Boolean indicating whether to queue the action (like using shift key) |
| `unit_tags` | List of unit tags representing selected units for the action |
| `target_unit_tag` | Unit tag of the target unit for the action (if applicable) |
| `location` | Target location for the action (if applicable) |

Sources: [docs/agent.md:13-26]()

## Neural Network Architecture

The agent's neural network consists of several interconnected components:

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        direction TB
        Input["Input Features"] --> LSTM["LSTM Core"]
        LSTM --> ActionType["Action Type Head"]
        LSTM --> Delay["Delay Head"]
        LSTM --> Queued["Queued Head"]
        LSTM --> SelectedUnits["Selected Units Head"]
        LSTM --> TargetUnit["Target Unit Head"]
        LSTM --> TargetLocation["Target Location Head"]
        LSTM --> Value["Value Head"]
        
        ScalarContext["Scalar Context (Z)"] -.-> ActionType
        ScalarContext -.-> Delay
        ScalarContext -.-> Queued
        ScalarContext -.-> SelectedUnits
        ScalarContext -.-> TargetUnit
        ScalarContext -.-> TargetLocation
    end
```

Sources: [distar/agent/default/model/head/action_type_head.py]()

### Policy Heads

The agent uses multiple policy heads to output different components of an action:

1. **Action Type Head**: Selects the type of action to perform (build, attack, move, etc.)
2. **Delay Head**: Determines the number of frames to wait before the next action
3. **Queued Head**: Decides whether to queue the action
4. **Selected Units Head**: Chooses which units to select for the action
5. **Target Unit Head**: Selects a target unit (if applicable)
6. **Target Location Head**: Determines a target location (if applicable)

Each head is trained to predict the appropriate component of the action. For example, the Action Type Head processes LSTM outputs and produces a probability distribution over possible action types:

```mermaid
flowchart LR
    subgraph "Action Type Head"
        direction TB
        LSTMOutput["LSTM Output"] --> Project["Project Layer"]
        ScalarContext["Scalar Context"] --> GLU["Gated Linear Unit"]
        Project --> ResBlocks["Residual Blocks"]
        ResBlocks --> GLU
        GLU --> ActionDist["Action Distribution"]
        ActionDist --> Softmax["Softmax"]
        Softmax --> ActionType["Action Type"]
    end
```

Sources: [distar/agent/default/model/head/action_type_head.py:17-67]()

## Action Selection Mechanism

The action selection process follows these steps:

1. The LSTM core processes the feature input and produces a hidden state
2. Each policy head takes the hidden state and produces a probability distribution
3. An action is sampled from each distribution (or the highest probability action is chosen during evaluation)
4. The selected action components are combined into a complete action
5. Race-specific action masking is applied to ensure only valid actions are selected

For example, the Action Type Head uses race-specific masking to ensure only actions available to the current race (Zerg, Terran, or Protoss) are considered:

```python
if self.use_mask:
    mask = ACTION_RACE_MASK[self.race].to(x.device)
    x = x.masked_fill(~mask.unsqueeze(dim=0), -1e9)
```

Sources: [distar/agent/default/model/head/action_type_head.py:52-55]()

## Statistical Tracking

The agent maintains internal statistics to track game state and inform decision-making:

```mermaid
flowchart TD
    subgraph "Agent Statistics System"
        direction TB
        ActionResult["Action Result"] --> StatUpdate["Stat Update"]
        Observation["Observation"] --> StatUpdate
        StatUpdate --> UnitCount["Unit Count Tracking"]
        StatUpdate --> SuccessRate["Action Success Rate"]
        UnitCount --> MaxUnitNum["Max Unit Numbers"]
        UnitCount --> CurrentUnits["Current Unit Counts"]
        SuccessRate --> ActionStats["Action Statistics"]
        StatUpdate --> GetStatData["Get Stat Data"]
        GetStatData --> Z["Z Data (Strategic Information)"]
        Z -.-> NeuralNetwork["Neural Network Input"]
    end
```

Sources: [distar/agent/default/lib/stat.py:6-44]()

The `Stat` class maintains:
1. Unit counts by type
2. Action success rates
3. Maximum unit numbers
4. Race-specific statistics

This statistical information helps the agent make informed decisions and is also used to compute the "Z data" (strategic information) that guides the agent's behavior.

## Integration with Training

During training, agents' actions are evaluated using various loss functions:

1. **Policy Gradient Loss**: Updates the policy based on action outcome advantages
2. **Value Loss**: Updates the value function to better predict expected returns
3. **Entropy Loss**: Encourages exploration by penalizing deterministic policies
4. **KL Loss**: Keeps the policy close to a reference policy (e.g., from supervised learning)

```mermaid
flowchart TD
    subgraph "Training Integration"
        direction TB
        Environment["StarCraft II Environment"] --> Observation["Observation"]
        Observation --> Agent["Agent"]
        Agent --> Action["Action"]
        Action --> Environment
        
        Agent --> Trajectory["Trajectory Collection"]
        Trajectory --> LearnerSystem["Learner System"]
        LearnerSystem --> PolicyLoss["Policy Gradient Loss"]
        LearnerSystem --> ValueLoss["Value Loss"]
        LearnerSystem --> EntropyLoss["Entropy Loss"]
        LearnerSystem --> KLLoss["KL Loss"]
        
        PolicyLoss & ValueLoss & EntropyLoss & KLLoss --> NetworkUpdate["Neural Network Update"]
        NetworkUpdate -.-> Agent
    end
```

Sources: [distar/agent/default/rl_training/as_rl_utils.py:1-313]()

## Race-Specific Components

The agent architecture includes race-specific components to handle the different mechanics and units for each StarCraft II race:

| Race | Description |
|------|-------------|
| Zerg | Fast-producing race with emphasis on overwhelming numbers |
| Terran | Versatile race with mechanical units and structures |
| Protoss | Technologically advanced race with powerful but expensive units |

Each race has a specific action mask that constrains the available actions:

```python
ACTION_RACE_MASK = {
    'zerg': torch.tensor([False, False, True, True, ...]),
    'terran': torch.tensor([False, False, True, True, ...]),
    'protoss': torch.tensor([False, False, True, True, ...])
}
```

Sources: [distar/agent/default/lib/stat.py:533-631]()

## Creating Custom Agents

To create a custom agent, you need to implement the `step` function that receives observations and returns actions:

1. Create a new directory structure following the template
2. Implement the step function to process observations and return actions
3. Configure the agent in the user configuration file

Sources: [docs/agent.md:1-39]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/bin/user_config.yaml](distar/bin/user_config.yaml)

</details>



The Configuration System in DI-star provides a centralized mechanism for customizing the behavior of various components throughout the platform. Through configuration files, users can control agent behavior, training parameters, environment settings, and execution modes without modifying code.

For information on applying these configurations in training pipelines, see [Training Pipeline](#3). For details on how individual components use these configurations, see [Core Components](#4).

## Configuration File Overview

DI-star primarily uses YAML configuration files to define system behavior. The main configuration file is `user_config.yaml` in the `distar/bin/` directory, which contains settings organized into logical sections.

### Configuration File Structure

```mermaid
graph TD
    A["user_config.yaml"]
    
    A --> B["common section"]
    A --> C["agent section"]
    A --> D["feature section"]
    A --> E["actor section"]
    A --> F["env section"]
    
    B --> B1["Operation type (play/sl/rl)"]
    
    C --> C1["Z statistics settings"]
    C --> C2["Unit selection behavior"]
    
    D --> D1["Feature processing parameters"]
    
    E --> E1["Job type (train/eval)"]
    E --> E2["Hardware utilization"]
    E --> E3["Model paths and agents"]
    
    F --> F1["Map settings"]
    F --> F2["Player and race settings"]
    F --> F3["Game parameters"]
```

Sources: [distar/bin/user_config.yaml:1-44]()

The configuration file uses YAML anchors (e.g., `&model_path`) and references (e.g., `*model_path`) to maintain consistency and avoid duplication across settings:

```yaml
var1: &model_path 'default'  # Define anchor
# Later in the file:
model_paths:
  model1: *model_path  # Reference the anchor
```

## System Integration

The configuration system determines how DI-star components operate and interact with each other:

```mermaid
flowchart TD
    subgraph "ConfigSystem"
        A["user_config.yaml"]
    end
    
    subgraph "TrainingComponents"
        B["SupervisedLearningSystem"]
        C["ReinforcementLearningSystem"]
        D["LeagueSystem"]
    end
    
    subgraph "ExecutionComponents"
        E["ActorSystem"]
        F["AgentSystem"]
        G["StarCraftIIEnvironment"]
    end
    
    A -->|"common.type='sl'"| B
    A -->|"common.type='rl'"| C
    A -->|"actor settings"| E
    A -->|"agent settings"| F
    A -->|"env settings"| G
    A -->|"player_ids"| D
    
    B --> F
    C --> F
    E --> G
    D --> C
    F --> E
```

Sources: [distar/bin/user_config.yaml:2-4](), [distar/bin/user_config.yaml:13-33]()

## Key Configuration Sections

### Common Configuration

The `common` section defines the high-level operation mode:

```yaml
common:
  type: 'play'  # one of ["play", "sl", "rl"]
```

This setting determines whether DI-star operates in:
- `play` mode: For evaluation or playing against bots/humans
- `sl` mode: For supervised learning from replay data
- `rl` mode: For reinforcement learning through self-play or against bots

Sources: [distar/bin/user_config.yaml:2-3]()

### Agent Configuration

The `agent` section controls the AI agent's behavior:

```yaml
agent:
  z_path: '7map_filter_spine.json'  # statistics Z file
  show_Z: True  # whether print statistics Z
  zero_z_exceed_loop: True  # set Z to 0 if game passes the game loop in Z
  extra_units: True  # select extra units if selected units exceed 64
  fake_reward_prob: 0.8  # probability which set Z to 0
```

Key parameters:
- `z_path`: Path to the JSON file containing strategic statistics ("Z data")
- `show_Z`: Controls display of Z statistics during execution
- `zero_z_exceed_loop`: Sets Z behavior when game exceeds expected length
- `extra_units`: Controls unit selection behavior when count exceeds limits
- `fake_reward_prob`: Sets probability for exploration via Z randomization

Sources: [distar/bin/user_config.yaml:4-9]()

### Feature Configuration

The `feature` section defines parameters for processing game state features:

```yaml
feature:
  zero_z_value: 1.  # value used for 0Z
  zergling_num: 8  # how many zerglings are allowed in Z
```

These settings affect how game state is represented and processed.

Sources: [distar/bin/user_config.yaml:10-12]()

### Actor Configuration

The `actor` section controls the execution environment for agents:

```yaml
actor:
  job_type: 'eval_test'  # job type: train, eval, train_test, eval_test
  gpu_batch_inference: False  # whether to use gpu for batch inference
  env_num: 1  # environment number
  episode_num: 1  # episode number
  print_freq: 1000  # log frequency in actor log
  traj_len: 2  # trajectory length
  use_cuda: False  # whether to use gpu in 'train_test' or 'eval_test'
  fake_model: False # if True, skip model loading 
  player_ids: ['model1', 'model2']  # player ids used in RL
  agents: 
    model1: 'default'  # key is one of player_ids, value is agent name
    model2: 'default'  
  model_paths:
    model1: *model_path  # key is one of player_ids, value is model checkpoint path
    model2: *model_path
```

Key parameters:
- `job_type`: Determines operational mode (training, evaluation, with/without multiprocessing)
- `gpu_batch_inference`: Enables GPU for batch processing
- `env_num`: Number of parallel environments to run
- `episode_num`: Number of episodes to run
- `traj_len`: Length of trajectories for training
- `player_ids`, `agents`, `model_paths`: Configuration for players and their models

Sources: [distar/bin/user_config.yaml:13-32]()

### Environment Configuration

The `env` section configures the StarCraft II game environment:

```yaml
env:
  map_name: 'random'  # one of ['KairosJunction', 'KingsCove', 'NewRepugnancy'], random mean a random map from these three
  player_ids: ['agent1', 'bot10']  # player ids shown in game and replay, bot0 - bot10 means built-in bots
  races: ['zerg', 'zerg']  # player races
  map_size_resolutions: [True, True] # if True, ignore minimap_resolutions
  minimap_resolutions: [[160, 152], [160, 152]]  # minimap feature resulution
  realtime: False  # whether to use realtime in game, set True when play with human
  replay_dir: '.'  # where to save replay
  game_steps_per_episode: 100000  # maximum length in one game
  update_both_obs: False  # request opponent's observation in own observation
  version: '4.10.0'  # SC2 game version
```

Key parameters:
- `map_name`: StarCraft II map selection ('random' chooses from a predefined set)
- `player_ids`: Identifiers for players (note: 'bot0' through 'bot10' represent built-in AI)
- `races`: Race selection for each player
- `realtime`: Controls real-time execution (required for human play)
- `replay_dir`: Directory for saving game replays
- `game_steps_per_episode`: Maximum game length

Sources: [distar/bin/user_config.yaml:33-43]()

## Configuration Workflow

The following diagram illustrates how configuration affects DI-star's execution flow:

```mermaid
flowchart TD
    A["Load user_config.yaml"]
    A --> B{"Check common.type"}
    
    B -->|"type = 'play'"| C["Play Mode"]
    B -->|"type = 'sl'"| D["Supervised Learning"]
    B -->|"type = 'rl'"| E["Reinforcement Learning"]
    
    C --> F["Configure Actor with job_type='eval'"]
    D --> G["Configure Actor with job_type='train'"]
    E --> H["Configure Actor with job_type='train'"]
    
    F --> I["Load model from model_paths"]
    G --> J["Set up SL training pipeline"]
    H --> K["Set up RL training pipeline"]
    
    I --> L["Configure SC2 Environment"]
    J --> M["Process replay data"]
    K --> N["Initialize League System"]
    
    L --> O["Execute gameplay"]
    M --> P["Train model on replay data"]
    N --> Q["Execute self-play training"]
```

Sources: [distar/bin/user_config.yaml:2-3](), [distar/bin/user_config.yaml:13-14]()

## Configuration Examples

### Playing Against Built-in Bots

Configuration for playing against a StarCraft II built-in bot:

```yaml
common:
  type: 'play'
agent:
  z_path: '7map_filter_spine.json'
  show_Z: True
actor:
  job_type: 'eval_test'
  env_num: 1
  model_paths:
    model1: 'path/to/your/model.pth.tar'
env:
  map_name: 'KairosJunction'
  player_ids: ['agent1', 'bot7']  # Level 7 built-in bot
  races: ['zerg', 'zerg']
  replay_dir: './replays'
```

### Supervised Learning Training

Configuration for training from replay data:

```yaml
common:
  type: 'sl'
agent:
  z_path: '7map_filter_spine.json'
actor:
  job_type: 'train'
  gpu_batch_inference: True
  env_num: 16
  use_cuda: True
  traj_len: 64
```

### Reinforcement Learning Training

Configuration for reinforcement learning through self-play:

```yaml
common:
  type: 'rl'
agent:
  z_path: '7map_filter_spine.json'
  fake_reward_prob: 0.2
actor:
  job_type: 'train'
  gpu_batch_inference: True
  env_num: 32
  episode_num: 1000
  traj_len: 128
  use_cuda: True
  player_ids: ['model1', 'model2']
env:
  map_name: 'random'
  game_steps_per_episode: 100000
```

Sources: [distar/bin/user_config.yaml:1-43]()

## Configuration Parameters Reference

This table provides a quick reference for important configuration parameters:

| Section | Parameter | Description | Impact |
|---------|-----------|-------------|--------|
| common | type | Operation mode | Determines main execution path |
| agent | z_path | Path to Z statistics | Controls strategic information |
| agent | show_Z | Display Z statistics | Affects logging/debugging |
| agent | fake_reward_prob | Probability to zero Z | Controls exploration |
| feature | zero_z_value | Value when Z is zeroed | Affects model input |
| feature | zergling_num | Zergling limit in Z | Restricts unit composition |
| actor | job_type | Actor operation mode | Controls execution mode |
| actor | gpu_batch_inference | GPU usage for batch | Affects performance |
| actor | env_num | Parallel environments | Controls parallelism |
| actor | traj_len | Trajectory length | Affects learning stability |
| actor | model_paths | Model checkpoints | Determines agent behavior |
| env | map_name | SC2 map selection | Changes game environment |
| env | player_ids | Player identifiers | Sets up opponents |
| env | races | Player races | Determines available units/tech |
| env | realtime | Real-time execution | Required for human play |
| env | game_steps_per_episode | Maximum game length | Prevents endless games |

Sources: [distar/bin/user_config.yaml:1-43]()

## Best Practices

For effective use of the DI-star configuration system:

1. **Start with templates**: Begin with example configurations for your use case
2. **Understand parameter interactions**: Some settings influence others (e.g., `job_type` affects `use_cuda`)
3. **Resource optimization**: Adjust `env_num`, `gpu_batch_inference`, and `traj_len` based on your hardware
4. **Checkpoint management**: Maintain clear organization of model checkpoints referenced in `model_paths`
5. **Progressive complexity**: When training agents, start with simpler environments before scaling up
6. **Consistent Z statistics**: Ensure the Z statistics file matches your training scenario
7. **Version control**: Track successful configurations for different scenarios

For more information on how these configurations affect training, see [Supervised Learning (SL)](#3.1) and [Reinforcement Learning (RL)](#3.2).

---

# Page: Small-Scale Training Guide

# Small-Scale Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/replays/replay_4.10.0.SC2Replay](data/replays/replay_4.10.0.SC2Replay)
- [docs/guidance_to_small_scale_training.md](docs/guidance_to_small_scale_training.md)

</details>



## Purpose and Scope

This guide provides practical instructions for training DI-star agents on a single machine with limited computational resources. While the DI-star platform is designed to scale to large distributed systems (see [Distributed Training](#7)), this guide focuses on how to achieve reasonable results using modest hardware (single PC with 32GB RAM and 8GB GPU). We'll cover both supervised learning (SL) from replay data and reinforcement learning (RL) through self-play.

## Overview of Small-Scale Training Pipeline

DI-star follows a two-phase training approach similar to AlphaStar:
1. **Supervised Learning (SL)**: Training initial models using human replay data
2. **Reinforcement Learning (RL)**: Refining models through self-play or against built-in bots

The small-scale approach focuses on a single race (Zerg) and uses a limited set of replay data to make the process feasible on consumer hardware.

```mermaid
flowchart TD
    subgraph "Phase 1: Supervised Learning"
        A["Human Replays (Limited Dataset)"] --> B["Replay Decoder"]
        B --> C["Z Data Generation"]
        C --> D["Supervised Learning Training"]
        D --> E["Initial SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        E --> F["RL Training"]
        F --> G["Self-Play"]
        G --> H["League System (Simplified)"]
        H --> I["Opponent Selection"]
        I --> G
        G --> J["Refined RL Model"]
    end
    
    E -- "Evaluate" --> K["Test Against Built-in Bots"]
    J -- "Evaluate" --> K
```

Sources: [docs/guidance_to_small_scale_training.md:19-28](), [docs/guidance_to_small_scale_training.md:31-137](), [docs/guidance_to_small_scale_training.md:187-209]()

## Hardware Requirements

For small-scale training, the following minimum specifications are recommended:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| RAM | 32GB | 64GB or more |
| GPU | 8GB VRAM (e.g., RTX 3070) | 12GB+ VRAM |
| CPU | 8 cores | 16+ cores |
| Storage | 50GB free space | 100GB+ free space |

Sources: [docs/guidance_to_small_scale_training.md:84-86]()

## Phase 1: Supervised Learning

### Obtaining Replay Data

For small-scale training, you don't need a massive dataset. Approximately 9,000 Zerg-vs-Zerg replays (about 276MB) are sufficient.

```bash
# Download the replays from the provided link or use your own collection
# Place them in a directory that you'll reference in the training command
```

#### Setting Up StarCraft II Client Versions

Each replay requires a specific SC2 client version. The system uses environment variables to locate different SC2 versions:

```bash
# On Linux (versions 3.16 - 4.10 are supported)
export SC2PATH4_8_3=</your/4.8.3/path/of/StarCraft II>
export SC2PATH4_8_4=</your/4.8.4/path/of/StarCraft II>

# On Windows (version 4.10.0 and newer)
# Double click the replays and the system will download the required version
```

Sources: [docs/guidance_to_small_scale_training.md:32-55]()

### Configuration

The supervised learning configuration is controlled by several YAML files, with the main entry point being `sl_user_config.yaml`:

```mermaid
flowchart TD
    A["sl_user_config.yaml<br>(Main Configuration)"] --> B["actor_critic_default_config.yaml<br>(Model Configuration)"]
    A --> C["base_learner_default_config.yaml<br>(Learner Configuration)"]
    A -- "overrides" --> B
    A -- "overrides" --> C
```

Key configuration parameters:

| Parameter | Description | Default | Recommendation |
|-----------|-------------|---------|---------------|
| `experiment_name` | Name for logs and checkpoints | `sl_train` | Any descriptive name |
| `trajectory_length` | Length of sequences for LSTM training | 32 | 32-64 (higher if RAM allows) |
| `batch_size` | Number of trajectories per update | 2 | 2-4 (higher if RAM allows) |
| `num_workers` | Workers for decoding replay data | 4 | At least batch_size |
| `load_path` | Path to resume from checkpoint | `''` (disabled) | Path to checkpoint if resuming |

Sources: [docs/guidance_to_small_scale_training.md:58-86]()

### Training Process

To start supervised training:

```bash
python -m distar.bin.sl_train --data <abs/path/of/replay/paths>
```

This command will:
1. Process the replay data
2. Train the model according to the configuration
3. Generate output files in the experiment directory

The training progress can be monitored via TensorBoard logs located in the `default_tb_logger` directory.

#### Remote Mode

For slightly larger setups that still fit on a single machine but benefit from process separation:

```bash
python -m distar.bin.sl_train --type coordinator
python -m distar.bin.sl_train --type learner --remote
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [docs/guidance_to_small_scale_training.md:90-110]()

### Evaluating the Supervised Model

While loss and accuracy are tracked during training, the true measure of agent performance is gameplay. To evaluate the model:

```bash
python -m distar.bin.play --game_type agent_vs_bot --model1 <abs/path/of/checkpoint/paths> --model2 bot3
```

This command pits your model against the level-3 built-in StarCraft II bot.

#### Generating Strategy Files

The system uses statistical strategy information ("Z data") to guide the agent's play:

```bash
python -m distar.bin.gen_z --data <replay path> --name <output file name> --num_workers <number of workers>
```

This generates strategy files in the `distar/agent/default/lib` directory.

Sources: [docs/guidance_to_small_scale_training.md:112-136]()

### Tips for SL Training

1. **Learning Rate Warm-up**: Use learning rate warm-up to avoid local minima during early training.
2. **Temperature Setting**: Use temperature 1.0 for initial evaluation, 0.8 after fine-tuning.
3. **Resource Allocation**: If you have more resources, increase both batch_size and trajectory_length for better performance.

Sources: [docs/guidance_to_small_scale_training.md:170-176](), [docs/guidance_to_small_scale_training.md:137-169]()

## Phase 2: Reinforcement Learning

After obtaining a decent supervised model, you can improve it through reinforcement learning.

### Key Components

```mermaid
graph TD
    subgraph "RL System Components"
        A["League"] -- "Distributes jobs" --> B["Actor"]
        A -- "Sends reset flags" --> C["Learner"]
        B -- "Game results" --> A
        B -- "Trajectories" --> D["Coordinator"]
        D -- "Data" --> C
        C -- "Model updates" --> D
        D -- "Updates" --> B
    end
    
    E["SL Model"] -- "Initial model" --> C
    F["Historical Models"] -- "Stored in" --> A
```

| Component | Role | Script to Run |
|-----------|------|--------------|
| League | Central controller that manages players, distributes jobs, and tracks statistics | First |
| Coordinator | Handles efficient data transfer between components | Second |
| Learner | Updates model weights based on trajectories | Third |
| Actor | Runs games between players and collects trajectories | Fourth |

Sources: [docs/guidance_to_small_scale_training.md:190-208]()

### Configuration

The main configuration file for RL is `rl_user_config.yaml`. Key parameters include:

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `common.experiment_name` | Name of the experiment | Default: `rl_train` |
| `league.resume_path` | Path to resume training | For continuing previous experiments |
| `league.active_players` | List of players to actively train | Length determines number of learners |
| `league.historical_players` | Fixed players (from SL or prior RL) | Used as opponents |
| `actor.env_num` | Number of parallel SC2 environments | Higher is better, limited by CPU |
| `actor.gpu_batch_inference` | Whether to use GPU for inference | Default: `False` (CPU) |

Sources: [docs/guidance_to_small_scale_training.md:211-233]()

### Training Process

Start RL training by running the following commands in separate terminal windows:

```bash
python -m distar.bin.rl_train --type league --task selfplay
python -m distar.bin.rl_train --type coordinator
python -m distar.bin.rl_train --type learner
python -m distar.bin.rl_train --type actor
```

For multiple active players (e.g., MP0 and MP1), run multiple learners:

```bash
python -m distar.bin.rl_train --type learner --player_id MP0
python -m distar.bin.rl_train --type learner --player_id MP1
```

Sources: [docs/guidance_to_small_scale_training.md:234-254]()

### Tips for RL Training

1. **Value Pretraining**: Initially fix the policy model and only train the value network to prevent policy from updating in wrong directions.

2. **Map Reduction**: Start with more maps for diversity, then reduce the number to focus training.

3. **Active Player Management**: If using multiple active players, consider periodic resets to supervised or historical checkpoints to maintain diversity.

Sources: [docs/guidance_to_small_scale_training.md:270-277]()

## Modifications from AlphaStar

DI-star's small-scale implementation includes several modifications to make it feasible on limited hardware:

### Supervised Learning Modifications

- Keeping spatial features at original map size for more precise building placement
- Adding effects like corrosive bile to spatial features
- Simplified feature sets to reduce complexity
- Boolean vectors for unit types and order types
- Optimizations for Zerg-specific play patterns

### Reinforcement Learning Modifications

- Critical information extraction instead of full opponent observation
- Modified player roles in league training
- Strategic reset of exploiter agents to historical checkpoints

Sources: [docs/guidance_to_small_scale_training.md:144-168](), [docs/guidance_to_small_scale_training.md:261-267]()

## Experimental Results

The repository includes experimental results showing:

1. **Supervised Learning**: Larger batch size × trajectory length significantly improves training efficiency.

2. **Reinforcement Learning**: Increasing the number of environments in actor components improves sample efficiency.

These results suggest that even with limited resources, you can achieve reasonable performance by optimizing these key parameters.

Sources: [docs/guidance_to_small_scale_training.md:136-141](), [docs/guidance_to_small_scale_training.md:255-259]()

## Directory Structure

After running training, the following directories are created:

### Supervised Learning
- `checkpoint/`: Contains model checkpoints
- `sl_user_config.yaml`: Backup of training config
- `default_tb_logger/`: TensorBoard logs (loss/accuracy/lr)
- `default_logger.txt`: Learner log

### Reinforcement Learning
- `actor_log/`: Actor logs
- `league_models/`: League model backups
- `league_resume/`: League state for resuming
- `config/`: Config backups
- `log/`: League logs
- `tb_log/`: TensorBoard logs for league
- `default_tb_logger/`: TensorBoard logs for learner
- `default_logger.txt`: Learner logs
- `MP*/`: Logs for specific player learners
- `tmp/successive_model/`: Backup of successive models

Sources: [docs/guidance_to_small_scale_training.md:94-99](), [docs/guidance_to_small_scale_training.md:243-254]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distar/ctools/torch_utils/lr_scheduler_util.py](distar/ctools/torch_utils/lr_scheduler_util.py)
- [distar/ctools/worker/learner/base_learner.py](distar/ctools/worker/learner/base_learner.py)

</details>



## Purpose and Scope

This document details how to set up and utilize distributed training capabilities in DI-star. Distributed training allows you to accelerate model training across multiple GPUs and/or machines, which is essential for training competitive StarCraft II agents. The training pipeline in DI-star supports distribution for both Supervised Learning (SL) and Reinforcement Learning (RL) scenarios.

For information about training on a single machine with limited resources, see [Small-Scale Training Guide](#6).

Sources: [README.md:141-147](), [README.md:181-182]()

## System Architecture

The distributed training architecture in DI-star follows a coordinator-learner-actor pattern, which allows efficient parallelization of different training components.

### Distributed Architecture Diagram

```mermaid
flowchart TD
    subgraph "Distributed Training System"
        A["Coordinator"] --> B["Learner(s)"]
        A --> C["Actor(s)"]
        
        C -- "Trajectories/Replay Data" --> A
        A -- "Trajectories/Replay Data" --> B
        B -- "Model Updates" --> A
        A -- "Model Updates" --> C
    end
    
    subgraph "League System"
        D["League Manager"] -- "Opponent Selection" --> A
    end
    
    subgraph "External"
        E["StarCraft II Environment"] <--> C
    end
```

Sources: [README.md:175-181](), [distar/ctools/worker/learner/base_learner.py:36-57]()

### Component Roles

| Component | Role |
|-----------|------|
| Coordinator | Central manager that orchestrates communication between actors and learners |
| Learner | Updates model parameters based on training data; can be distributed across multiple GPUs |
| Actor | Interacts with StarCraft II environment to collect data (for RL) or processes replay files (for SL) |
| League Manager | (For RL self-play) Manages population of agents and selects opponents |

Sources: [README.md:175-181]()

## Distributed PyTorch Implementation

DI-star's distributed training is built on top of PyTorch's distributed capabilities. The system handles initialization, gradient synchronization, and process coordination.

### Distributed Training Core Components

```mermaid
classDiagram
    class BaseLearner {
        -use_distributed: bool
        -rank: int
        -world_size: int
        +__init__(cfg, method, init_method, rank, world_size)
        +_train(data)
        +run(max_iterations)
        +close()
    }
    
    class DistModule {
        +sync_gradients()
    }
    
    class dist_utils {
        +dist_init(method, init_method, rank, world_size)
        +dist_finalize()
    }
    
    BaseLearner --> DistModule : uses
    BaseLearner --> dist_utils : calls
```

The `BaseLearner` class is the foundation for distributed training, handling initialization, synchronization, and cleanup of the distributed environment.

Sources: [distar/ctools/worker/learner/base_learner.py:36-57](), [distar/ctools/worker/learner/base_learner.py:204-212]()

## Setting Up Distributed Training

### Configuration Parameters

The distributed training configuration is controlled by several key parameters:

| Parameter | Description |
|-----------|-------------|
| `init_method` | URL for initialization of the distributed process group (e.g., `tcp://127.0.0.1`) |
| `rank` | Unique identifier for each process (0 to world_size-1) |
| `world_size` | Total number of processes in the distributed training |
| `remote` | Flag to indicate remote execution of learner/actor |

Sources: [README.md:141-160]()

### Multi-GPU Setup on a Single Machine

To run distributed SL training on a machine with multiple GPUs:

1. Start the coordinator process:
```bash
python -m distar.bin.sl_train --type coordinator
```

2. Start multiple learner processes (one per GPU):
```bash
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 0 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 1 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 2 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 3 --world_size 4
```

3. Start the replay actor process:
```bash
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [README.md:151-160]()

### Multi-Machine Setup

For distributed training across multiple machines, you need to:

1. Choose a machine to host the coordinator
2. Configure the `init_method` to use the coordinator machine's IP address
3. Set the proper `rank` for each process (must be unique across all machines)
4. Ensure all machines can communicate via the specified network protocol

Sources: [README.md:153-155]()

## Distributed Training Workflow

### Supervised Learning (SL) Distributed Workflow

```mermaid
sequenceDiagram
    participant ReplayActor
    participant Coordinator
    participant Learner1
    participant Learner2
    
    ReplayActor->>ReplayActor: Process replay data
    ReplayActor->>Coordinator: Send processed data
    Coordinator->>Learner1: Distribute batch 1
    Coordinator->>Learner2: Distribute batch 2
    
    Learner1->>Learner1: Forward pass
    Learner2->>Learner2: Forward pass
    
    Learner1->>Learner1: Backward pass
    Learner2->>Learner2: Backward pass
    
    Learner1->>Learner1: Sync gradients
    Learner2->>Learner2: Sync gradients
    
    Learner1->>Learner1: Update model
    Learner2->>Learner2: Update model
    
    Learner1->>Coordinator: Report metrics
    Learner2->>Coordinator: Report metrics
```

Sources: [README.md:135-139](), [distar/ctools/worker/learner/base_learner.py:184-214]()

### Reinforcement Learning (RL) Distributed Workflow

```mermaid
sequenceDiagram
    participant Actor
    participant League
    participant Coordinator
    participant Learner
    
    League->>Actor: Select opponent
    Actor->>Actor: Generate gameplay data
    Actor->>Coordinator: Send trajectories
    Coordinator->>Learner: Distribute trajectories
    
    Learner->>Learner: Update policy
    Learner->>Coordinator: Send model updates
    Coordinator->>Actor: Distribute model updates
    
    Actor->>League: Update player statistics
```

Sources: [README.md:175-180]()

## Implementation Details

### Gradient Synchronization

In distributed mode, after the backward pass, DI-star synchronizes gradients across all learner processes:

```python
# Inside _train method
loss.backward()
if self._use_distributed:
    self._model.sync_gradients()
gradient = self._grad_clip.apply(self._model.parameters())
self._optimizer.step()
```

This ensures consistent updates across all workers.

Sources: [distar/ctools/worker/learner/base_learner.py:204-212]()

### Learning Rate Scheduling

DI-star supports learning rate warm-up for distributed training to help with training stability:

```mermaid
graph TD
    A["Initialize Training"] --> B["Gradual Learning Rate Warm-up"]
    B --> C["Regular LR Scheduling"]
    C --> D["LR Decay at Intervals"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

The `GradualWarmupScheduler` progressively increases the learning rate for a specified number of steps before applying the configured learning rate decay schedule.

Sources: [distar/ctools/worker/learner/base_learner.py:157-181](), [distar/ctools/torch_utils/lr_scheduler_util.py:7-48]()

## Performance Considerations

### Resource Allocation

| Component | Resource Needs |
|-----------|---------------|
| Coordinator | Minimal CPU, moderate memory |
| Learner | High GPU memory, significant CPU |
| Actor | Moderate CPU, minimal GPU (if using) |
| League | Moderate CPU, high memory for many agents |

### Optimization Tips

1. **Batch Size**: Increase the batch size proportionally to the number of GPUs for better efficiency
2. **Data Prefetching**: DI-star's data loading is designed to prefetch data to avoid GPU starvation
3. **Communication Overhead**: Consider network bandwidth when distributing across machines
4. **Memory Management**: Monitor GPU memory usage, especially with large models or batch sizes

Sources: [distar/ctools/worker/learner/base_learner.py:97-182]()

## Conclusion

Distributed training in DI-star enables efficient scaling of the training process across multiple GPUs and machines. By separating the system into coordinator, learner, and actor components, DI-star achieves good parallelization of computation and data collection. This architecture is crucial for training competitive StarCraft II agents, which require processing large amounts of gameplay data and performing compute-intensive neural network training.

For more details on the specific learning algorithms used in training, refer to [Supervised Learning (SL)](#3.1) and [Reinforcement Learning (RL)](#3.2) sections.

Sources: [README.md:1-17](), [README.md:141-160](), [README.md:175-182]()

---

# Page: Playing Against Agents

# Playing Against Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page guides you through the process of running trained DI-star agents and playing against them. It covers how to set up the environment, download necessary models, and run different game modes including human versus agent, agent versus agent, and agent versus bot matchups. For information about training your own agents, see [Training Pipeline](#3) or [Small-Scale Training Guide](#6).

## System Overview

The DI-star platform provides a straightforward interface for playing against or testing pre-trained StarCraft II agents. This system allows for real-time interaction with trained models in various configurations.

```mermaid
graph TD
    subgraph "Play System Components"
        A["play.py Module"] --> B["Game Controller"]
        B --> C["SC2 Instance Manager"]
        
        D["Model Loader"] --> E["Agent Instance"]
        
        F["Game Config"] --> B
        
        C --> G["SC2 Instance 1"]
        C --> H["SC2 Instance 2"]
        
        E --> G
        
        I["Human Input"] --> H
    end
    
    subgraph "Models"
        J["RL Models"] --> D
        K["SL Models"] --> D
    end
```

Sources: [README.md:93-109]()

## Prerequisites

Before playing against agents, ensure you have completed the following setup steps:

1. **Hardware Requirements**: 
   - GPU with CUDA support is recommended for optimal real-time performance
   - CPU-only mode is available but may experience latency

2. **StarCraft II Installation**:
   - Install StarCraft II version 4.10.0 (compatible with the trained models)
   - Set the game to lowest picture quality for better performance

3. **DI-star Installation**:
   - Clone and install the DI-star repository following the instructions in the [Installation and Setup](#2) page

4. **Model Download**:
   - Download one or more pre-trained models using the download script

```bash
python -m distar.bin.download_model --name rl_model
```

Sources: [README.md:70-89]()

## Available Models

DI-star provides multiple pre-trained models with different characteristics and playstyles:

| Model Name | Type | Skill Level | Playstyle Characteristics |
|------------|------|------------|---------------------------|
| `sl_model` | Supervised Learning | Diamond | Trained on human replays |
| `rl_model` | Reinforcement Learning | Master/Grandmaster | Default RL model, balanced style |
| `Abathur` | Reinforcement Learning | Master/Grandmaster | Prefers mutalisk-based strategies |
| `Brakk` | Reinforcement Learning | Master/Grandmaster | Specializes in lingbane rush tactics |
| `Dehaka` | Reinforcement Learning | Master/Grandmaster | Focuses on roach/ravager compositions |
| `Zagara` | Reinforcement Learning | Master/Grandmaster | Prefers roach rush strategies |

Sources: [README.md:83-89]()

## System Architecture for Playing Against Agents

The diagram below illustrates the architecture of the play system, showing how different components interact when a human plays against an agent:

```mermaid
flowchart TD
    subgraph "Human Player"
        A["Human Input"] --> B["SC2 Client"]
    end
    
    subgraph "DI-star Play System"
        C["distar.bin.play Module"] --> D["Game Controller"]
        D --> E["SC2 Instance Manager"]
        
        F["Model Loader"] --> G["Agent Instance"]
        H["Game Config"] --> D
        
        E --> I["SC2 Instance 1\n(Agent)"]
        E --> J["SC2 Instance 2\n(Human)"]
        
        G --> I
        J <--> B
    end
    
    subgraph "Models"
        K["Pre-trained Models"] --> F
    end
```

Sources: [README.md:94-109]()

## Game Modes

DI-star provides three main game modes for interacting with trained agents.

### Human vs Agent

This mode allows you to play directly against a trained DI-star agent:

```bash
python -m distar.bin.play
```

When running this command:
1. Two StarCraft II instances will launch
2. The first instance will be controlled by the agent (default: RL model)
3. You will control the second instance as a normal StarCraft II game

Additional options:
- `--cpu`: Run on CPU instead of GPU (not recommended due to latency)
- `--model1 <model_name>`: Specify a different model for the agent

```mermaid
sequenceDiagram
    participant Human as "Human Player"
    participant SC2_Human as "SC2 Instance (Human)"
    participant Controller as "Game Controller"
    participant Agent as "DI-star Agent"
    participant SC2_Agent as "SC2 Instance (Agent)"
    
    Human->>SC2_Human: Input commands
    SC2_Human->>Controller: Update game state
    Controller->>SC2_Agent: Sync game state
    SC2_Agent->>Agent: Provide observations
    Agent->>Agent: Process with neural network
    Agent->>SC2_Agent: Execute actions
    SC2_Agent->>Controller: Update game state
    Controller->>SC2_Human: Sync game state
    SC2_Human->>Human: Display results
```

Sources: [README.md:94-104]()

### Agent vs Agent

This mode lets you watch two DI-star agents play against each other:

```bash
python -m distar.bin.play --game_type agent_vs_agent
```

Configuration options:
- `--model1 <model_name>`: Specify the model for the first agent
- `--model2 <model_name>`: Specify the model for the second agent

This mode is useful for:
- Comparing different agent models and strategies
- Observing high-level play without human input
- Studying agent decision-making processes

Sources: [README.md:106-109]()

### Agent vs Bot

This mode pits a DI-star agent against the built-in StarCraft II elite bot:

```bash
python -m distar.bin.play --game_type agent_vs_bot
```

This mode is useful for:
- Benchmarking agent performance against standard AI
- Testing agent adaptability to predetermined strategies
- Observing how the agent handles non-learning opponents

Sources: [README.md:111-115]()

## Model Selection and Behavior

Each pre-trained model in DI-star exhibits different strategic preferences and behaviors. The selection of models allows for varying gameplay experiences.

```mermaid
graph TD
    subgraph "Model Selection System"
        A["distar.bin.play"] --> B["Model Loader"]
        B --> C["Model Selection"]
        C --> D["RL Models"]
        C --> E["SL Models"]
        
        D --> F["Default RL"]
        D --> G["Abathur"]
        D --> H["Brakk"]
        D --> I["Dehaka"]
        D --> J["Zagara"]
        
        F --> K["Master/GM Level\nBalanced Style"]
        G --> L["Mutalisk\nSpecialist"]
        H --> M["Lingbane Rush\nSpecialist"]
        I --> N["Roach/Ravager\nSpecialist"]
        J --> O["Roach Rush\nSpecialist"]
        
        E --> P["SL Model"]
        P --> Q["Diamond Level\nHuman-like Style"]
    end
```

Sources: [README.md:83-89]()

## Technical Implementation Details

The play functionality is implemented through several key components:

1. **Game Controller**: Manages the StarCraft II instances and synchronizes game states between them
2. **Model Loader**: Loads the specified pre-trained models and prepares them for inference
3. **Agent Instance**: Processes game observations and produces actions using the loaded model
4. **SC2 Instance Manager**: Handles communication with the StarCraft II API and game instances

The system uses TCP/IP communication to connect with StarCraft II instances, requiring proper network configuration to function correctly.

Sources: [README.md:66-115]()

## Common Issues and Troubleshooting

When playing against agents, you may encounter some common issues:

1. **Connection Loss**: In rare cases, the two StarCraft II instances may lose connection, causing the agent to stop issuing actions. If this occurs, restart the game.

2. **Performance Issues**: 
   - Ensure StarCraft II is set to the lowest graphic settings
   - Using a GPU with CUDA is highly recommended for real-time performance
   - CPU-only mode may experience significant latency

3. **Version Compatibility**: The models are optimized for StarCraft II version 4.10.0. Using other versions may lead to unexpected behavior or errors.

Sources: [README.md:100-104]()

## Playing with Custom Agents

If you've trained your own agent or want to use a custom agent implementation, you can use it in the play system by:

1. Ensuring your agent follows the agent structure outlined in the [Agent Architecture](#4.4) page
2. Specifying the path to your custom model with the `--model1` or `--model2` parameters

For creating custom agents, refer to the [Agent Architecture](#4.4) page for more detailed information.

Sources: [README.md:118-124]()