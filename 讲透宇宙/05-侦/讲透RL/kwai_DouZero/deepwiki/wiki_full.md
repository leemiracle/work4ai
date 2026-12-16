# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to DouZero, a reinforcement learning framework designed to master the Chinese card game DouDizhu (Fighting the Landlord) through self-play deep reinforcement learning. DouZero represents a significant advancement in applying reinforcement learning to complex imperfect-information card games with large state and action spaces.

For detailed information about installation and setup, see [Getting Started](#2). For in-depth technical descriptions of system components, see [System Architecture](#3).

## What is DouZero?

DouZero is an AI system that employs deep reinforcement learning to play DouDizhu, one of the most popular card games in China. The system is distinguished by its use of a conceptually simple yet effective approach called Deep Monte Carlo (DMC) with action encoding and parallel actors, which allows it to handle the game's enormous action space (approximately 10^4 possible actions).

```mermaid
graph TD
    subgraph "DouZero Framework"
        Training["Training System (DMC)"]
        Game["Game Environment (DouDizhu)"]
        Models["Neural Network Models"]
        Evaluation["Evaluation System"]
    end
    
    Training -->|"trains"| Models
    Game -->|"provides state/action space"| Training
    Game -->|"simulates gameplay"| Evaluation
    Models -->|"used by"| Evaluation
    
    subgraph "Key Challenges Addressed"
        C1["Imperfect Information"]
        C2["Large State Space"]
        C3["Complex Action Space"]
        C4["Competition & Cooperation"]
    end
    
    C1 -.-> Game
    C2 -.-> Game
    C3 -.-> Game
    C4 -.-> Game
```

Sources: [README.md:13-13](), [README.md:67-70]()

## Game Overview: DouDizhu

DouDizhu ("Fighting the Landlord") is a three-player card game where one player (the "Landlord") competes against the other two players (the "Peasants") who form a team. The objective is to be the first to play all cards from your hand.

Key characteristics that make DouDizhu challenging for AI:

- **Imperfect information**: Players cannot see others' cards
- **Asymmetric roles**: The Landlord plays against two cooperating Peasants
- **Massive action space**: ~10^4 possible actions that vary significantly from turn to turn
- **Both competition and cooperation**: Peasants must coordinate without explicit communication

```mermaid
graph TD
    subgraph "DouDizhu Game Structure"
        Landlord["Landlord Player"]
        LandlordUp["Landlord Up Player"]
        LandlordDown["Landlord Down Player"]
        Cards["54 Playing Cards<br>(Standard deck + 2 jokers)"]
    end
    
    Cards -->|"17+3 cards"| Landlord
    Cards -->|"17 cards"| LandlordUp
    Cards -->|"17 cards"| LandlordDown
    
    LandlordUp -->|"cooperates"| LandlordDown
    LandlordDown -->|"cooperates"| LandlordUp
    
    LandlordUp -->|"competes"| Landlord
    LandlordDown -->|"competes"| Landlord
```

Sources: [README.md:13-13](), [README.md:67-70]()

## System Architecture

DouZero employs a distributed architecture with several key components:

```mermaid
classDiagram
    class DMC {
        +train()
        +learn()
        +getReward()
    }
    
    class GameEnvironment {
        +reset()
        +step()
        +getLegalActions()
        +getObservation()
    }
    
    class NeuralNetworkModels {
        +landlordModel
        +farmerModel
        +forward()
        +act()
    }
    
    class EvaluationSystem {
        +selfPlay()
        +compareAgents()
        +calculateMetrics()
    }
    
    class Actor {
        +act()
        +storeExperience()
    }
    
    class Learner {
        +getBatch()
        +learnFromBatch()
        +updateModel()
    }
    
    DMC --> Actor: "manages"
    DMC --> Learner: "manages"
    Actor --> GameEnvironment: "interacts with"
    Actor --> NeuralNetworkModels: "uses for action selection"
    Learner --> NeuralNetworkModels: "updates parameters"
    EvaluationSystem --> GameEnvironment: "runs games in"
    EvaluationSystem --> NeuralNetworkModels: "evaluates"
```

Sources: [README.md:99-125]()

### Training System (Deep Monte Carlo)

The training system utilizes a Deep Monte Carlo (DMC) approach with distributed architecture:

1. **Multiple Actor Processes**: Generate experience by playing games in parallel
2. **Centralized Learner Process**: Updates neural network parameters based on collected experience
3. **Shared Memory Buffers**: Enable efficient data transfer between actors and learner

The system supports both GPU and CPU training, with options for multiple GPUs where available. The training progress is periodically saved as checkpoints for later use or evaluation.

```mermaid
flowchart TD
    subgraph "DMC Training System"
        subgraph "Actor Processes"
            AP1["Actor 1"]
            AP2["Actor 2"]
            APN["Actor N"]
        end
        
        subgraph "Shared Memory"
            SM["Experience Buffers"]
            FQ["Free Queue"]
            FUQ["Full Queue"]
        end
        
        subgraph "Learner Process"
            LP["Neural Network Optimization"]
        end
        
        AP1 -->|"store experience"| SM
        AP2 -->|"store experience"| SM
        APN -->|"store experience"| SM
        
        AP1 <-->|"synchronize"| FQ
        AP2 <-->|"synchronize"| FQ
        APN <-->|"synchronize"| FQ
        
        AP1 <-->|"synchronize"| FUQ
        AP2 <-->|"synchronize"| FUQ
        APN <-->|"synchronize"| FUQ
        
        SM -->|"provide batches"| LP
        LP -->|"update models"| AP1
        LP -->|"update models"| AP2
        LP -->|"update models"| APN
    end
```

Sources: [README.md:99-125](), [README.md:126-163]()

### Game Environment

The Game Environment implements the rules of DouDizhu, providing:

1. **Game State Tracking**: Maintains current player positions, card distributions, and play history
2. **Legal Action Generation**: Determines valid card combinations that can be played each turn
3. **Observation Construction**: Creates game state representations for the learning agents
4. **Reward Calculation**: Computes rewards based on game outcomes (using ADP or WP metrics)

### Neural Network Models

DouZero uses separate neural network models for different player positions:

1. **Landlord Model**: Optimized for the Landlord role
2. **Farmer Models**: Specialized for the two Peasant positions (LandlordUp and LandlordDown)

These models take observations from the game environment and output action probabilities. They are continuously improved through the reinforcement learning process.

### Evaluation System

The evaluation system allows for:

1. **Self-Play**: Pitting trained models against each other or baseline agents
2. **Performance Metrics**: Measuring winning rates and other performance indicators
3. **Multiple Baselines**: Comparing against random agents, rule-based agents, and supervised learning models

## Training and Evaluation Workflow

```mermaid
flowchart TD
    subgraph "DouZero Workflow"
        T["train.py<br>Training Script"]
        E["evaluate.py<br>Evaluation Script"]
        GE["generate_eval_data.py<br>Generate Evaluation Data"]
        
        DZ["DouZero Core System"]
        
        Models["Neural Network Models"]
        Data["Evaluation Data"]
        Results["Performance Metrics"]
        
        T -->|"trains"| DZ
        DZ -->|"updates"| Models
        
        GE -->|"creates"| Data
        E -->|"uses"| Data
        E -->|"loads"| Models
        E -->|"produces"| Results
    end
```

Sources: [README.md:99-125](), [README.md:165-196]()

## Configuration Options

The DouZero system offers extensive configuration options for both training and evaluation:

### Training Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--xpid` | Experiment identifier | douzero |
| `--objective` | Reward type (ADP or WP) | ADP |
| `--actor_device_cpu` | Use CPU for actor processes | False |
| `--gpu_devices` | GPU devices to use | None |
| `--num_actor_devices` | Number of devices for simulation | None |
| `--num_actors` | Number of actors per device | None |
| `--training_device` | Device for training | None |
| `--load_model` | Load existing model | False |
| `--save_interval` | Minutes between model saves | None |
| `--total_frames` | Total environment frames to train | None |

Sources: [README.md:126-163]()

### Evaluation Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--landlord` | Agent for Landlord position | None |
| `--landlord_up` | Agent for LandlordUp position | None |
| `--landlord_down` | Agent for LandlordDown position | None |
| `--eval_data` | Path to evaluation data | None |
| `--num_workers` | Number of subprocesses | None |
| `--gpu_device` | GPU device to use | None |

Sources: [README.md:185-191]()

## Available Baselines

DouZero includes several pre-trained models and baseline agents for comparison:

| Agent Type | Description |
|------------|-------------|
| Random | Agents that play randomly (uniform distribution) |
| RLCard | Rule-based agents from the RLCard project |
| SL | Deep agents pre-trained on human data |
| DouZero-ADP | DouZero agents trained with Average Difference Points objective |
| DouZero-WP | DouZero agents trained with Winning Percentage objective |

Sources: [README.md:166-171]()

## Main Technologies and Dependencies

DouZero is built using:

- **PyTorch**: For neural network implementation and GPU acceleration
- **CUDA**: For GPU training acceleration (optional, CPU training also supported)
- **Python Multiprocessing**: For parallel actor processes during training
- **Shared Memory**: For efficient experience transfer between processes

The system design addresses the challenges of training reinforcement learning agents in a complex card game environment with both competitive and cooperative elements.

Sources: [README.md:72-95]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide will walk you through the process of setting up DouZero, a reinforcement learning framework for the DouDizhu card game. You'll learn how to install the necessary dependencies, configure your environment, and prepare for training and evaluation. For information about training your models, see [Training Guide](#4), and for evaluation procedures, see [Evaluation Guide](#5).

## System Requirements

Before installing DouZero, ensure your system meets the following requirements:

### Hardware Requirements
- **For Training**: CUDA-capable GPU recommended
- **For Evaluation**: GPU recommended but CPU is usable (slower)

### Software Requirements
- **Python**: Version 3.6 or higher
- **CUDA**: Required for GPU training
- **Operating System**: Linux (recommended), Windows (with limitations)

```mermaid
graph TD
    subgraph "Software Requirements"
        A["Python 3.6+"]
        B["CUDA Toolkit"] 
        C["PyTorch 1.6+"]
        D["RLCard"]
    end
    
    A --> E["DouZero"]
    B --> C
    C --> E
    D --> E
    
    subgraph "Hardware Options"
        F["GPU Setup (Recommended)"]
        G["CPU-only Setup (Limited)"]
    end
    
    F --> E
    G --> E
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [setup.py:24](), [requirements.txt:1-4](), [README.md:72-74]()

## Installation

DouZero can be installed through either pip or directly from source.

### Option 1: Installation via PyPI (Recommended)

The most straightforward way to install DouZero is through pip:

```bash
pip3 install douzero
```

For users in China who may experience slow download speeds, you can use the Tsinghua University mirror:

```bash
pip3 install douzero -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Sources: [README.md:84-91]()

### Option 2: Installation from Source

If you want the latest (potentially unstable) version or plan to modify the code:

1. Clone the repository:
```bash
git clone https://github.com/kwai/DouZero.git
```

2. Install dependencies:
```bash
cd douzero
pip3 install -r requirements.txt
```

3. Install the package in development mode:
```bash
pip3 install -e .
```

Sources: [README.md:76-78](), [README.md:79-83](), [README.md:92-95]()

## Installation Workflow

The diagram below illustrates the DouZero installation workflow:

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    
    B -->|"PyPI (Stable)"| C["pip install douzero"]
    B -->|"From Source (Latest)"| D["git clone repository"]
    
    C -->|"In China?"| E{"Yes/No"}
    E -->|"Yes"| F["Use Tsinghua Mirror"]
    E -->|"No"| G["Default PyPI"]
    
    D --> H["Install Dependencies"]
    H --> I["pip install -e ."]
    
    F --> J["Installation Complete"]
    G --> J
    I --> J
    
    J --> K["Ready for Training/Evaluation"]
```

Sources: [README.md:76-95]()

## Package Dependencies

DouZero depends on the following Python packages:

| Dependency | Purpose | Minimum Version |
|------------|---------|----------------|
| PyTorch    | Deep learning framework | 1.6.0 |
| RLCard     | Card game environment | - |
| GitPython  | Git integration for experiments | - |
| gitdb2     | Git database interface | - |

Sources: [requirements.txt:1-4](), [setup.py:20-23]()

## Platform-Specific Considerations

### Linux (Recommended)
Linux is the recommended platform for DouZero, especially for training with GPUs. All features are fully supported.

### Windows
Windows users can use DouZero with some limitations:

- **CPU-only for Actors**: Windows cannot use GPU for actor processes due to multiprocessing limitations on CUDA tensors
- **Training with GPU**: Still possible to use GPU for training but not for simulation
- **Evaluation**: Fully supported on both CPU and GPU

```mermaid
graph TD
    subgraph "Platform Compatibility"
        A["Linux"]
        B["Windows"]
    end
    
    A -->|"Full Support"| C["GPU Training"]
    A -->|"Full Support"| D["GPU Simulation"]
    A -->|"Full Support"| E["Evaluation"]
    
    B -->|"Full Support"| F["GPU Training"]
    B -->|"Not Supported"| G["GPU Simulation"]
    B -->|"Full Support"| H["Evaluation"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [README.md:96](), [README.md:207-208]()

## Directory Structure

After installation, you should have access to the following main components:

| Component | Description |
|-----------|-------------|
| `train.py` | Script for training DouZero agents |
| `evaluate.py` | Script for evaluating agent performance |
| `generate_eval_data.py` | Script for generating evaluation data |
| `douzero/` | Core package containing game environment, training system, etc. |
| `baselines/` | Location for pre-trained models |

Sources: [README.md:98-104](), [README.md:165-171]()

## Verifying Your Installation

To verify that DouZero has been installed correctly, you can run a simple test by checking the version:

```python
import douzero
print(douzero.__version__)  # Should print the current version number
```

## Next Steps

After successfully installing DouZero, you can:

1. **Download Pre-trained Models**: Available at [Google Drive](https://drive.google.com/drive/folders/1NmM2cXnI5CIWHaLJeoDZMiwt6lOTV_UB?usp=sharing) or [百度网盘](https://pan.baidu.com/s/18g-JUKad6D8rmBONXUDuOQ) (提取码: 4624)
2. **Start Training**: See the [Training Guide](#4) for detailed instructions
3. **Evaluate Models**: Refer to the [Evaluation Guide](#5)

## Troubleshooting

### Common Issues

#### 1. CUDA Issues
If you encounter CUDA-related errors, ensure that:
- Your CUDA installation is compatible with your PyTorch version
- Your GPU drivers are up to date

#### 2. Windows Multiprocessing Issues
Windows users may encounter `operation not supported` errors when trying to use GPUs for actor processes. This is a known limitation as multiprocessing on CUDA tensors is not supported in Windows.

Workaround: Use the CPU for actors by adding the `--actor_device_cpu` flag when running training scripts.

```bash
python3 train.py --actor_device_cpu
```

#### 3. Import Errors
If you encounter import errors, ensure that:
- All dependencies are correctly installed
- You're using Python 3.6 or higher
- The package was installed correctly

Sources: [README.md:207-208](), [README.md:117-120]()

## Command Line Reference

For quick reference, here are the basic commands to get started:

### Training
```bash
# Basic training with GPU
python3 train.py

# Training with CPU only
python3 train.py --actor_device_cpu --training_device cpu
```

### Evaluation
```bash
# Generate evaluation data
python3 generate_eval_data.py

# Run evaluation
python3 evaluate.py --landlord [MODEL] --landlord_up [MODEL] --landlord_down [MODEL]
```

Replace `[MODEL]` with `random`, `rlcard`, or the path to a pre-trained model.

Sources: [README.md:100-102](), [README.md:117-124](), [README.md:174-176](), [README.md:182-184]()

With this guide, you should now be ready to start using DouZero for reinforcement learning in the DouDizhu card game. Refer to the more detailed [Training Guide](#4) and [Evaluation Guide](#5) pages for in-depth information on those topics.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)
- [douzero/dmc/utils.py](douzero/dmc/utils.py)
- [douzero/env/env.py](douzero/env/env.py)

</details>



## Purpose and Scope
This document provides a comprehensive overview of the DouZero system architecture, illustrating how various components interact to enable efficient training and evaluation of DouDizhu playing agents through self-play deep reinforcement learning. For detailed information about training configuration, see [Training Guide](#4). For evaluation methodologies, see [Evaluation Guide](#5).

## High-Level Architecture Overview

The DouZero framework consists of four primary components: the training system, game environment, neural network models, and evaluation system.

### System Component Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Training["Training System (DMC)"]
        Game["Game Environment"]
        Models["Neural Network Models"]
        Evaluation["Evaluation System"]
    end
    
    Training -->|trains| Models
    Models -->|used by| Evaluation
    Game -->|provides data for| Training
    Game -->|simulates games for| Evaluation
    
    subgraph "User Interface"
        TrainScript["train.py"]
        EvalScript["evaluate.py"]
    end
    
    TrainScript -->|configures & runs| Training
    EvalScript -->|configures & runs| Evaluation
    
    subgraph "Supporting Components"
        Utils["Utility Functions"]
        Args["Argument Parsing"]
        Baselines["Baseline Agents"]
    end
    
    Utils -->|supports| Training
    Utils -->|supports| Evaluation
    Args -->|configures| Training
    Baselines -->|compared against in| Evaluation
```

Sources: README.md, douzero/dmc/dmc.py, douzero/dmc/utils.py

## Distributed Monte Carlo Training System

The core of DouZero is the Distributed Monte Carlo (DMC) training system, which implements a parallel actor-learner architecture for efficient reinforcement learning.

### DMC Architecture

```mermaid
graph TD
    subgraph "DMC System Components"
        dmc["DMC.train()\ndmc.py"]
        utils["Utils\nact(), get_batch(), create_buffers()"]
        models["Model class"]
        fileWriter["FileWriter\nlogs training progress"]
    end
    
    subgraph "Distributed Processing"
        actors["Actor Processes\nmultiple parallel instances"]
        learner["Learner Process\nsingle central instance"]
        buffers["Shared Memory Buffers\nexperience storage"]
        queues["Free/Full Queues\nsynchronization mechanism"]
    end
    
    subgraph "Environment Integration"
        env["Env class\ngame environment"]
    end
    
    dmc -->|manages| actors
    dmc -->|manages| learner
    dmc -->|initializes| buffers
    dmc -->|initializes| queues
    
    actors -->|interact with| env
    actors -->|fill| buffers
    actors -->|use| queues
    
    learner -->|reads from| buffers
    learner -->|updates| models
    learner -->|uses| queues
    
    models -->|used by| actors
    models -->|updated by| learner
    
    fileWriter -->|logs metrics from| dmc
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

The DMC training system operates through:

1. **Parallel Actor Processes**: Multiple actors (`act()` function in [douzero/dmc/utils.py:110-186]()) run in parallel, each playing games against itself to generate experience.

2. **Shared Memory Communication**: Experiences are stored in shared memory buffers created by `create_buffers()` function ([douzero/dmc/utils.py:78-108]()) and synchronized using queue mechanisms.

3. **Centralized Learning**: A learner process (`learn()` function in [douzero/dmc/dmc.py:23-59]()) collects batches of experience through `get_batch()` ([douzero/dmc/utils.py:42-60]()) and updates model parameters.

4. **Periodic Synchronization**: Updated model parameters are regularly synchronized from the learner back to the actors.

## Game Environment

The game environment implements the rules and mechanics of DouDizhu, providing a standardized interface for agents to interact with.

### Environment Component Structure

```mermaid
graph TD
    subgraph "Environment Architecture"
        env["Env class\nMain environment interface"]
        gameEnv["GameEnv class\nCore game implementation"]
        infoset["InfoSet\nGame state representation"]
        moves["MovesGener\nLegal move generation"]
    end
    
    subgraph "Observation Processing"
        getObs["get_obs()\nGenerate observations"]
        obsLandlord["_get_obs_landlord()\nLandlord observations"]
        obsUp["_get_obs_landlord_up()\nLandlord up observations"]
        obsDown["_get_obs_landlord_down()\nLandlord down observations"]
    end
    
    subgraph "External Interfaces"
        agents["AI Agents\nNeural network models"]
        training["Training System\nDMC"]
    end
    
    env -->|wraps| gameEnv
    gameEnv -->|creates| infoset
    gameEnv -->|uses| moves
    
    env -->|calls| getObs
    getObs -->|calls position-specific| obsLandlord
    getObs -->|calls position-specific| obsUp
    getObs -->|calls position-specific| obsDown
    
    training -->|interacts with| env
    agents -->|receives observations from| getObs
    agents -->|selects actions from| moves
```

Sources: douzero/env/env.py

The environment handles:

1. **Game State Management**: The `Env` class ([douzero/env/env.py:21-159]()) provides methods to reset the game, step through actions, and determine game outcomes.

2. **Observation Generation**: Different observation functions ([douzero/env/env.py:290-574]()) transform the game state into structured observations based on player position.

3. **Position-Specific Features**: Each player position (landlord, landlord_up, landlord_down) receives different observation features appropriate to their role and information availability.

4. **Reward Calculation**: The `_get_reward()` method ([douzero/env/env.py:97-118]()) calculates rewards based on game outcomes, supporting different reward schemes (win/loss or adjusted for bombs).

## Data Flow During Training

The following diagram illustrates how data flows through the system during training:

### Training Data Flow

```mermaid
flowchart TD
    subgraph "Actor Process"
        act["act() function"]
        env["Environment instance"]
        localBuffer["Local experience buffers"]
    end
    
    subgraph "Shared Memory"
        sharedBuffers["Shared memory buffers"]
        freeQueue["Free Queue\nAvailable buffer indices"]
        fullQueue["Full Queue\nFilled buffer indices"]
    end
    
    subgraph "Learner Process"
        getBatch["get_batch() function"]
        learn["learn() function"]
        optimizer["RMSprop Optimizer"]
        model["Neural Network Model"]
    end
    
    act -->|"1. Interacts with"| env
    env -->|"2. Returns observations"| act
    act -->|"3. Stores experiences"| localBuffer
    act -->|"4. Gets free buffer index"| freeQueue
    localBuffer -->|"5. Transfers to shared buffer"| sharedBuffers
    act -->|"6. Signals buffer filled"| fullQueue
    
    fullQueue -->|"7. Indicates data ready"| getBatch
    getBatch -->|"8. Retrieves batch"| sharedBuffers
    getBatch -->|"9. Returns buffer index"| freeQueue
    getBatch -->|"10. Provides batch"| learn
    
    learn -->|"11. Computes loss"| model
    learn -->|"12. Updates via"| optimizer
    optimizer -->|"13. Modifies parameters"| model
    model -->|"14. Parameters synchronized to"| act
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

The data flow process follows these steps:

1. Actor processes play games against themselves, generating experience data.
2. This experience is temporarily stored in local buffers within each actor.
3. When sufficient experience is accumulated, it's transferred to shared memory buffers.
4. The learner process samples batches from these buffers.
5. The neural network model is updated based on the sampled experiences.
6. Updated model parameters are synchronized back to the actors.

## Component Interactions Timeline

This sequence diagram shows the interactions between components during a training session:

### Training Session Sequence

```mermaid
sequenceDiagram
    participant TrainScript as "train.py"
    participant DMC as "DMC.train()"
    participant Actor as "Actor Process"
    participant Environment as "Env class"
    participant Buffer as "Shared Buffer"
    participant Learner as "Learner Process"
    participant Model as "Neural Network"
    
    TrainScript->>DMC: Initialize training
    
    DMC->>Model: Create models
    DMC->>Buffer: Create shared buffers
    DMC->>Actor: Spawn multiple processes
    
    loop Until training complete
        Actor->>Environment: Step(action)
        Environment->>Actor: Return observations, rewards
        Actor->>Buffer: Store experiences
        
        Learner->>Buffer: Request batch
        Buffer->>Learner: Provide batch
        Learner->>Model: Compute gradients
        Learner->>Model: Update parameters
        
        DMC->>Model: Save checkpoint (periodic)
    end
    
    DMC->>TrainScript: Return trained models
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

## System Configuration

DouZero supports various configuration options for the training process:

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_actor_devices` | Number of devices for simulation | Varies |
| `num_actors` | Number of actor processes per device | 5 |
| `training_device` | Device used for training | '0' (first GPU) |
| `save_interval` | Time between model checkpoints (minutes) | 30 |
| `batch_size` | Learner batch size | 32 |
| `unroll_length` | Experience sequence length | 100 |
| `num_buffers` | Number of shared memory buffers | 50 |
| `learning_rate` | Learning rate for optimization | 0.0001 |
| `objective` | Reward objective (ADP or WP) | 'adp' |

Sources: README.md, douzero/dmc/dmc.py

## Observation Structure

The system generates structured observations for each player position:

### Observation Features

| Feature Type | Landlord | Farmers (Up/Down) | Description |
|--------------|----------|-------------------|-------------|
| Hand cards | ✓ | ✓ | Current player's cards |
| Other cards | ✓ | ✓ | Remaining cards not in player's hand |
| Last move | ✓ | ✓ | Most recent play |
| Last moves by position | ✓ | ✓ | Recent plays by each position |
| Cards played by position | ✓ | ✓ | History of cards played by each position |
| Cards remaining by position | ✓ | ✓ | Count of cards remaining for each player |
| Bomb count | ✓ | ✓ | Number of bombs played so far |
| Action history | ✓ | ✓ | Sequence of previous 15 actions |

Sources: douzero/env/env.py

## System Architecture Challenges

The DouZero architecture addresses several challenges inherent to the DouDizhu domain:

1. **Large Action Space**: The action space in DouDizhu is on the order of 10^4, which is handled through efficient action encoding and neural network design.

2. **Imperfect Information**: Players cannot see each other's cards, requiring position-specific observation generation.

3. **Asymmetric Roles**: The landlord plays against two farmers who form a team, necessitating different models for different roles.

4. **Computation Efficiency**: The distributed architecture with shared memory buffers enables efficient parallel experience collection and learning.

For more detailed information on specific components, refer to [Training System (DMC)](#3.1), [Game Environment](#3.2), and [Neural Network Models](#3.3).

---

# Page: Training System (DMC)

# Training System (DMC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/arguments.py](douzero/dmc/arguments.py)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)
- [douzero/dmc/file_writer.py](douzero/dmc/file_writer.py)
- [douzero/dmc/utils.py](douzero/dmc/utils.py)

</details>



This document provides a detailed explanation of the Deep Monte Carlo (DMC) training system implemented in DouZero. The DMC system is the core training architecture responsible for implementing distributed reinforcement learning to train agents for playing DouDizhu. This page focuses on the system's architecture, components, data flow, and configuration options. For information about the neural network models used, see [Neural Network Models](#3.3), and for details about the game environment, see [Game Environment](#3.2).

## System Architecture Overview

The DMC training system employs a distributed actor-learner architecture that enables efficient parallel training. This architecture separates experience generation from model learning, allowing multiple actors to generate game experiences while a centralized learner updates the neural network models.

## DMC System Architecture Diagram

```mermaid
graph TD
    subgraph DMCSystem["DMC Training System"]
        train["train() function"]
        batch_and_learn["batch_and_learn() function"]
        learn["learn() function"]
        checkpoint["checkpoint() function"]
    end
    
    subgraph ActorSystem["Actor System"]
        act["act() function"]
        env["Environment"]
    end
    
    subgraph SharedMemory["Shared Memory"]
        buffers["Experience Buffers"]
        free_queue["Free Queues"]
        full_queue["Full Queues"]
    end
    
    subgraph Models["Neural Network Models"]
        model["Model class"]
        optimizers["RMSProp Optimizers"]
    end
    
    train --> batch_and_learn
    train --> checkpoint
    train --> act
    
    batch_and_learn --> get_batch["get_batch() function"]
    batch_and_learn --> learn
    
    act --> env
    env --> act
    
    learn --> model
    learn --> optimizers
    
    get_batch --> free_queue
    get_batch --> full_queue
    get_batch --> buffers
    
    act --> free_queue
    act --> full_queue
    act --> buffers
    
    model -- "Parameter Synchronization" --> act
```

Sources: [douzero/dmc/dmc.py:61-254](), [douzero/dmc/utils.py:110-185]()

## Core Components

### DMC Core

The core of the DMC system is implemented in the `train()` function in `douzero/dmc/dmc.py`. This function orchestrates the entire training process:

1. Initializes actor models for each device (CPU or GPU)
2. Creates shared memory buffers for efficient data transfer
3. Sets up free and full queues for communication
4. Initializes optimizers for model updates
5. Starts actor processes to generate experiences
6. Launches learner threads to update models
7. Manages the training loop, checkpointing, and logging

Sources: [douzero/dmc/dmc.py:61-254]()

### Actor Processes

Actor processes are implemented using the `act()` function in `douzero/dmc/utils.py`. Each actor process:

1. Creates a game environment instance
2. Runs games to generate experiences (state observations, actions, rewards)
3. Stores experiences in shared memory buffers
4. Uses free and full queues to coordinate with learner threads

The number of actor processes is controlled by the `--num_actors` parameter, with multiple actors able to run on each device specified by `--num_actor_devices`.

Sources: [douzero/dmc/utils.py:110-185]()

### Learner Threads

Learner threads are implemented through the `batch_and_learn()` function in `douzero/dmc/dmc.py`. Each thread:

1. Retrieves batches of experiences from buffers using `get_batch()`
2. Calls the `learn()` function to update model parameters
3. Logs statistics and updates the frame count

The actual learning occurs in the `learn()` function, which:
1. Computes the mean squared error loss between predicted values and targets
2. Updates model parameters using the RMSProp optimizer
3. Synchronizes updated parameters back to actor models

Sources: [douzero/dmc/dmc.py:154-170](), [douzero/dmc/dmc.py:23-59]()

### Shared Memory System

The shared memory system facilitates efficient data transfer between actor processes and learner threads. It consists of:

1. **Buffers**: Created by `create_buffers()` in `utils.py`, these are shared memory tensors with a hierarchical structure:
   ```
   buffers[device][position][key][buffer_index]
   ```
   Where:
   - `device`: GPU or CPU device
   - `position`: Player position (landlord, landlord_up, landlord_down)
   - `key`: Type of data (done, episode_return, target, obs_x_no_action, obs_action, obs_z)
   - `buffer_index`: Index of the buffer

2. **Queues**:
   - **Free Queue**: Contains indices of available buffer slots
   - **Full Queue**: Contains indices of buffer slots with data ready for processing

The `get_batch()` function samples data from these buffers for training.

Sources: [douzero/dmc/utils.py:78-108](), [douzero/dmc/utils.py:42-60]()

## Data Flow During Training

## Data Flow Diagram

```mermaid
flowchart LR
    subgraph ActorProcess["Actor Process"]
        act["act() function"]
        environment["Game Environment"]
        experience["Experience Collection"]
    end
    
    subgraph SharedMemory["Shared Memory"]
        freeQ["free_queue"]
        fullQ["full_queue"]
        memBuf["buffers (shared tensors)"]
    end
    
    subgraph LearnerThread["Learner Thread"]
        batchLearn["batch_and_learn()"]
        getBatch["get_batch()"]
        learnFunc["learn()"]
    end
    
    subgraph ModelUpdates["Model Updates"]
        neuralNet["Neural Network"]
        optim["RMSProp Optimizer"]
    end
    
    act --> environment
    environment --> experience
    experience --> memBuf
    
    act -- "request index" --> freeQ
    freeQ -- "provide index" --> act
    act -- "signal data ready" --> fullQ
    
    fullQ -- "get data indices" --> getBatch
    memBuf -- "read experiences" --> getBatch
    getBatch -- "return indices" --> freeQ
    
    getBatch --> batchLearn
    batchLearn --> learnFunc
    
    learnFunc --> neuralNet
    learnFunc --> optim
    
    neuralNet -- "parameter sync" --> act
```

Sources: [douzero/dmc/utils.py:110-185](), [douzero/dmc/utils.py:42-60](), [douzero/dmc/dmc.py:23-59]()

The data flow follows these steps:

1. **Experience Generation**:
   - Actor processes request buffer indices from the free queue
   - They interact with the environment and collect experiences (observations, actions, rewards)
   - Experiences are stored in shared memory buffers
   - Actors signal data availability by placing indices in the full queue

2. **Model Updates**:
   - Learner threads retrieve indices from the full queue
   - They sample batches of experiences from the buffers
   - The model is updated based on these experiences
   - Buffer indices are returned to the free queue for reuse
   - Updated model parameters are synchronized back to actor processes

This design allows for efficient parallel data generation and learning, with minimal data copying between processes.

## Training Process Sequence

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Actor as "Actor Processes"
    participant Buffer as "Shared Memory"
    participant Learner as "Learner Threads"
    participant Model as "Neural Network"
    
    Main->>Model: Initialize models
    Main->>Buffer: Create shared memory buffers
    Main->>Actor: Start actor processes
    Main->>Learner: Start learner threads
    
    loop Training Loop
        Actor->>Actor: Play games and generate experiences
        Actor->>Buffer: Store experiences in buffers
        Actor->>Buffer: Signal data availability
        
        Learner->>Buffer: Request batch of experiences
        Buffer->>Learner: Provide batch
        Learner->>Model: Compute loss (MSE)
        Learner->>Model: Update parameters
        Model-->>Actor: Synchronize parameters
        
        Main->>Main: Log statistics
        Main->>Main: Periodic checkpointing
    end
    
    Main->>Main: Final checkpoint
    Main->>Main: Close logger
```

Sources: [douzero/dmc/dmc.py:61-254]()

## Checkpointing and Logging

The training system includes automatic checkpointing and logging:

1. **Checkpointing**: Implemented in the `checkpoint()` function in `dmc.py`, which saves:
   - Model parameters for all player positions
   - Optimizer states
   - Training statistics
   - Frame counts

   Checkpoints are saved at intervals defined by the `--save_interval` parameter (in minutes).

2. **Logging**: The `FileWriter` class logs training metrics, including:
   - Mean episode returns for each player position
   - Loss values
   - Training speed (frames per second)

Sources: [douzero/dmc/dmc.py:191-210](), [douzero/dmc/file_writer.py]()

## Configuration Options

The DMC training system is highly configurable through command-line arguments defined in `douzero/dmc/arguments.py`:

### System Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--actor_device_cpu` | Use CPU for actor devices | False |
| `--gpu_devices` | Which GPUs to use | "0" |
| `--num_actor_devices` | Number of devices for simulation | 1 |
| `--num_actors` | Number of actors per device | 5 |
| `--training_device` | Device for training models | "0" |

### Training Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--total_frames` | Total frames to train for | 100000000000 |
| `--batch_size` | Learner batch size | 32 |
| `--unroll_length` | Unroll length (time dimension) | 100 |
| `--num_buffers` | Number of shared-memory buffers | 50 |
| `--num_threads` | Number of learner threads | 4 |
| `--max_grad_norm` | Max norm of gradients | 40.0 |
| `--exp_epsilon` | Exploration probability | 0.01 |
| `--objective` | Reward type (adp, wp, logadp) | "adp" |

### Optimizer Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--learning_rate` | Learning rate | 0.0001 |
| `--alpha` | RMSProp smoothing constant | 0.99 |
| `--momentum` | RMSProp momentum | 0 |
| `--epsilon` | RMSProp epsilon | 1e-5 |

Sources: [douzero/dmc/arguments.py]()

## Implementation Details

### Compute Loss Function

The `compute_loss()` function implements a simple mean squared error loss between the predicted values and target values:

```python
def compute_loss(logits, targets):
    loss = ((logits.squeeze(-1) - targets)**2).mean()
    return loss
```

This is a typical loss function used in value-based reinforcement learning, measuring the difference between predicted state-values and target returns.

Sources: [douzero/dmc/dmc.py:19-21]()

### Buffer Structure

The buffers created by `create_buffers()` store different types of data:

- `done`: Boolean indicating if episode has ended
- `episode_return`: Total episode return
- `target`: Target values for learning
- `obs_x_no_action`: State observation features without action encoding
- `obs_action`: Action encoding
- `obs_z`: Additional observation features

These data structures are carefully designed to efficiently represent the game state and action space of DouDizhu.

Sources: [douzero/dmc/utils.py:78-108]()

## Memory Management

The DMC system uses PyTorch's shared memory capabilities to efficiently transfer data between processes. This is crucial for performance, as it avoids expensive data copying operations:

```python
_buffer = torch.empty(**specs[key]).to(torch.device('cuda:'+str(device))).share_memory_()
```

The `share_memory_()` method allows tensors to be shared across processes, which is essential for the actor-learner architecture.

Sources: [douzero/dmc/utils.py:103-105]()

---

# Page: Game Environment

# Game Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/env_utils.py](douzero/dmc/env_utils.py)
- [douzero/env/env.py](douzero/env/env.py)
- [douzero/env/game.py](douzero/env/game.py)
- [douzero/env/move_generator.py](douzero/env/move_generator.py)

</details>



## Purpose and Scope

This document details the DouDizhu (Fighting the Landlord) game environment implementation in the DouZero system. It covers the card game rules, state representation, game mechanics, and observation formatting. This environment serves as the foundation for agent training and evaluation in the DouZero framework.

For information about the broader training system, see [Training System (DMC)](#3.1). For details about the neural network models that interact with this environment, see [Neural Network Models](#3.3).

## Environment Architecture

The DouZero game environment consists of several interconnected components that handle different aspects of the DouDizhu card game simulation.

```mermaid
classDiagram
    class Env {
        +players
        +_env
        +infoset
        +reset()
        +step()
        +_get_reward()
    }
    
    class GameEnv {
        +card_play_action_seq
        +three_landlord_cards
        +acting_player_position
        +info_sets
        +bomb_num
        +card_play_init()
        +step()
        +get_legal_card_play_actions()
        +get_infoset()
    }
    
    class InfoSet {
        +player_position
        +player_hand_cards
        +legal_actions
        +last_move
        +other_hand_cards
        +played_cards
    }
    
    class MovesGener {
        +cards_list
        +cards_dict
        +gen_moves()
        +gen_type_1_single()
        +gen_type_2_pair()
        +gen_type_4_bomb()
        +gen_type_8_serial_single()
    }
    
    class DummyAgent {
        +position
        +action
        +act()
        +set_action()
    }
    
    class Environment {
        +env
        +device
        +episode_return
        +initial()
        +step()
        +close()
    }
    
    Environment --* Env : "wraps for training"
    Env --* GameEnv : "contains"
    Env --* DummyAgent : "creates 3 instances"
    GameEnv --* InfoSet : "maintains 3 instances"
    GameEnv --* MovesGener : "uses for move generation"
```

Sources: [douzero/env/env.py:21-159](), [douzero/env/game.py:18-336](), [douzero/env/move_generator.py:5-219](), [douzero/dmc/env_utils.py:28-71]()

### Key Components

1. **Env Class**: A wrapper providing a standardized interface similar to OpenAI Gym.
2. **GameEnv Class**: Implements core DouDizhu game rules and mechanics.
3. **InfoSet Class**: Represents the complete game state information.
4. **MovesGener Class**: Generates legal moves based on the current hand.
5. **DummyAgent Class**: Facilitates interaction between the environment and player actions.
6. **Environment Class**: A utility wrapper for training that handles automatic resets and formats observations for PyTorch.

Sources: [douzero/env/env.py:21-159](), [douzero/env/game.py:18-336](), [douzero/env/game.py:337-373](), [douzero/env/move_generator.py:5-219](), [douzero/env/env.py:161-186](), [douzero/dmc/env_utils.py:28-71]()

## DouDizhu Game Rules

DouDizhu ("Fighting the Landlord") is a popular Chinese card game played with a standard deck of 54 cards (including two jokers).

### Cards and Roles

The game is played by three players with the following roles:
- **Landlord (地主)**: Plays against the two farmers.
- **Landlord Up (地主上家)**: One of the two farmers.
- **Landlord Down (地主下家)**: The other farmer.

The deck distribution is as follows:
- Landlord: 20 cards (17 initially + 3 extra cards)
- Landlord Up: 17 cards
- Landlord Down: 17 cards

```mermaid
graph TD
    subgraph "Card Representation"
        deck["Full Deck (54 cards)"]
        landlord["Landlord (20 cards)"]
        up["Landlord Up (17 cards)"]
        down["Landlord Down (17 cards)"]
        
        deck --> landlord
        deck --> up
        deck --> down
        
        subgraph "Card Values"
            direction TB
            values["3, 4, 5, 6, 7, 8, 9, 10, J, Q, K, A, 2, Black Joker, Red Joker"]
        end
        
        subgraph "Internal Representation"
            direction TB
            internal["3-14 (regular cards), 17 (2), 20 (Black Joker), 30 (Red Joker)"]
        end
    end
```

Sources: [douzero/env/env.py:15-19](), [douzero/env/game.py:5-11]()

### Game Flow

The game proceeds in a turn-based manner, with players taking actions in a fixed order.

```mermaid
flowchart TD
    start["Game Initialization"]
    deal["Deal Cards (Shuffle & Distribute)"]
    play["Gameplay Loop"]
    move["Player Takes Action"]
    validate["Validate Move"]
    update["Update Game State"]
    check["Check Game End"]
    reward["Calculate Rewards"]
    end["End Game"]
    
    start --> deal
    deal --> play
    play --> move
    move --> validate
    validate --> update
    update --> check
    check -- "Game Continues" --> play
    check -- "Game Over" --> reward
    reward --> end
    
    subgraph "Valid Move Types"
        direction TB
        singles["Single Card"]
        pairs["Pair of Cards"]
        triples["Three of a Kind"]
        bomb["Bomb (Four of a Kind)"]
        king["King Bomb (Two Jokers)"]
        seq["Card Sequences"]
        combo["Card Combinations"]
    end
```

Sources: [douzero/env/env.py:50-95](), [douzero/env/game.py:56-135](), [douzero/env/game.py:177-263]()

## Implementation Details

### Card Representation

Cards are represented as integers:
- Regular cards (3 to Ace): 3-14
- Card '2': 17
- Black Joker: 20
- Red Joker: 30

Each player's hand is stored as a list of these integers.

Sources: [douzero/env/env.py:6-7](), [douzero/env/game.py:5-11]()

### Game Initialization

When a new game is started:
1. The deck is shuffled.
2. Cards are dealt to the three players.
3. The three additional cards are assigned to the landlord.

```python
# Randomly shuffle the deck
_deck = deck.copy()
np.random.shuffle(_deck)
card_play_data = {'landlord': _deck[:20],
                  'landlord_up': _deck[20:37],
                  'landlord_down': _deck[37:54],
                  'three_landlord_cards': _deck[17:20],
                  }
```

Sources: [douzero/env/env.py:58-70]()

### State Transition

The `step()` method in the `Env` class handles state transitions:
1. The current player takes an action (plays cards).
2. The game state is updated.
3. The next player becomes active.
4. The game checks if it has ended.
5. Rewards are calculated if the game is over.

Sources: [douzero/env/env.py:75-95](), [douzero/env/game.py:103-136]()

### Legal Move Generation

The `MovesGener` class is responsible for generating all legal moves based on the current hand and the previously played move. It supports all the complex move combinations in DouDizhu:

1. Single cards
2. Pairs
3. Triples
4. Bombs (four of a kind)
5. King bomb (both jokers)
6. Three + single card
7. Three + pair
8. Card sequences
9. More complex combinations

Sources: [douzero/env/move_generator.py:5-219](), [douzero/env/game.py:177-263]()

## Observation Space

The environment generates different observations for each player position (landlord, landlord_up, landlord_down) using the `get_obs()` function and its player-specific implementations.

### Observation Format

Each observation is a dictionary containing:
- `position`: Player's position ('landlord', 'landlord_up', 'landlord_down')
- `x_batch`: Features for the current state and actions
- `z_batch`: Features encoding historical moves
- `legal_actions`: List of legal actions
- `x_no_action`: Features for the current state (without action-specific features)
- `z`: Features encoding historical moves (without batch dimension)

```mermaid
graph TD
    subgraph "Observation Generation"
        infoset["InfoSet (Complete Game State)"]
        get_obs["get_obs()"]
        landlord["_get_obs_landlord()"]
        up["_get_obs_landlord_up()"]
        down["_get_obs_landlord_down()"]
        
        infoset --> get_obs
        get_obs -- "if landlord" --> landlord
        get_obs -- "if landlord_up" --> up
        get_obs -- "if landlord_down" --> down
        
        landlord --> obs["Observation Dictionary"]
        up --> obs
        down --> obs
        
        obs -- "Used by" --> agent["AI Agent"]
        agent -- "Takes Action" --> env["Environment"]
    end
```

Sources: [douzero/env/env.py:188-574]()

### Feature Encoding

The observations include several carefully designed features:
1. **Player's hand cards**: Encoded as a binary vector.
2. **Other players' cards**: Cards that are visible to the player.
3. **Last move**: The most recent action played.
4. **Played cards**: Cards that have been played by each player.
5. **Number of cards left**: For each player.
6. **Bomb count**: The number of bombs played so far.
7. **Historical move sequence**: Encoded as a matrix for LSTM processing.

Sources: [douzero/env/env.py:221-230](), [douzero/env/env.py:290-372](), [douzero/env/env.py:374-469](), [douzero/env/env.py:472-573]()

## Reward Mechanism

The environment supports different reward objectives:
1. **wp (Win/Loss)**: Simple +1/-1 for winning/losing.
2. **adp (Adjusted Win/Loss)**: Rewards are doubled for each bomb played.
3. **logadp (Log-Adjusted Win/Loss)**: Rewards are increased by 1 for each bomb played.

Sources: [douzero/env/env.py:97-118](), [douzero/env/game.py:78-95]()

## Integration with Training System

The game environment is integrated with the training system through the `Environment` wrapper class in `env_utils.py`, which:
1. Handles automatic environment resets after game completion.
2. Formats observations for use with PyTorch tensors.
3. Tracks episode returns for reward calculation.
4. Moves tensors to the appropriate device (CPU/CUDA).

Sources: [douzero/dmc/env_utils.py:9-71]()

## Key Code Files and Classes

| File | Class/Function | Description |
|------|---------------|-------------|
| `env.py` | `Env` | Main environment wrapper with OpenAI Gym-like interface |
| `env.py` | `get_obs()` | Processes game state into observations for agents |
| `game.py` | `GameEnv` | Core implementation of DouDizhu game rules |
| `game.py` | `InfoSet` | Representation of the complete game state |
| `move_generator.py` | `MovesGener` | Generates legal moves for each game situation |
| `env_utils.py` | `Environment` | Wrapper for integration with the training system |

Sources: [douzero/env/env.py](), [douzero/env/game.py](), [douzero/env/move_generator.py](), [douzero/dmc/env_utils.py]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [douzero/dmc/models.py](douzero/dmc/models.py)

</details>



This page describes the neural network architecture used in DouZero for both Landlord and Farmer agents. It covers the model implementation details, architecture design, and how these models fit into the overall DouZero system. For information about how these models are trained, see [Training System (DMC)](#3.1).

## Model Overview

DouZero uses LSTM-based neural networks to handle the sequential decision-making process in the DouDizhu card game. The system employs separate models for different player positions:

1. **Landlord Model**: Used by the player in the Landlord position
2. **Farmer Models**: Used by the players in the Landlord Up and Landlord Down positions

The models are implemented in a PyTorch framework and designed to efficiently run on either CPU or GPU hardware.

Sources: [douzero/dmc/models.py:1-5]()

## Model Architecture

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Model Wrapper"
        Model["Model Class"]
        Land["LandlordLstmModel"]
        FarmerUp["FarmerLstmModel (Landlord Up)"]
        FarmerDown["FarmerLstmModel (Landlord Down)"]
        
        Model --> Land
        Model --> FarmerUp
        Model --> FarmerDown
    end
    
    subgraph "Input Features"
        Seq["Game History Sequence (z)"]
        State["Current Game State (x)"]
    end
    
    subgraph "Output"
        Val["Value Estimation"]
        Act["Action Selection"]
    end
    
    Seq --> Land
    State --> Land
    Seq --> FarmerUp
    State --> FarmerUp
    Seq --> FarmerDown
    State --> FarmerDown
    
    Land --> Val
    Land --> Act
    FarmerUp --> Val
    FarmerUp --> Act
    FarmerDown --> Val
    FarmerDown --> Act
```

The architecture wraps three models (one Landlord model and two Farmer models) into a single `Model` class for convenient access. Each position uses a specific type of neural network, with the Landlord using `LandlordLstmModel` and both Farmer positions using `FarmerLstmModel`.

Sources: [douzero/dmc/models.py:82-121]()

### Neural Network Structure

```mermaid
flowchart TD
    subgraph "Input Layer"
        z["Game History (z)"]
        x["Current State (x)"]
    end
    
    subgraph "LSTM Processing"
        lstm["LSTM Layer (162->128)"]
        z --> lstm
    end
    
    subgraph "Concatenation"
        concat["Concatenate LSTM Output and State"]
        lstm --> concat
        x --> concat
    end
    
    subgraph "Dense Layers"
        d1["Dense 1 (512 units)"]
        d2["Dense 2 (512 units)"]
        d3["Dense 3 (512 units)"]
        d4["Dense 4 (512 units)"]
        d5["Dense 5 (512 units)"]
        d6["Dense 6 (1 unit)"]
        
        concat --> d1
        d1 --> d2
        d2 --> d3
        d3 --> d4
        d4 --> d5
        d5 --> d6
    end
    
    subgraph "Output Modes"
        values["Values (for training)"]
        action["Action (for inference)"]
        
        d6 --> values
        d6 --> action
    end
```

Both model types (Landlord and Farmer) follow a similar neural network architecture with the following components:

1. **LSTM layer**: Processes sequential game history
2. **Feature concatenation**: Combines LSTM output with current game state features
3. **Dense layers**: A series of 5 fully-connected layers with 512 units each and ReLU activation
4. **Output layer**: A single unit providing value estimation for the current state-action pair

Sources: [douzero/dmc/models.py:11-79]()

## Landlord Model

The Landlord model (`LandlordLstmModel`) is designed specifically for the player in the Landlord position. Its architecture is as follows:

```python
LSTM(input_size=162, hidden_size=128, batch_first=True)
Linear(input_size=373+128, output_size=512)  # 373 state features + 128 LSTM output
Linear(512, 512) x 4
Linear(512, 1)  # Final output layer
```

Key features:
- Processes a sequence with 162 features per timestep
- Combines LSTM output with 373 game state features
- Total of 6 linear layers with ReLU activations

Sources: [douzero/dmc/models.py:11-44]()

## Farmer Models

The Farmer model (`FarmerLstmModel`) is used for both Landlord Up and Landlord Down positions. Its structure is similar to the Landlord model with a difference in input dimensions:

```python
LSTM(input_size=162, hidden_size=128, batch_first=True)
Linear(input_size=484+128, output_size=512)  # 484 state features + 128 LSTM output
Linear(512, 512) x 4
Linear(512, 1)  # Final output layer
```

Key differences from the Landlord model:
- Same LSTM input dimension (162)
- Different state feature dimension (484 vs 373)
- Identical architecture after the first dense layer

Sources: [douzero/dmc/models.py:46-79]()

## Model Input and Output

### Input Data

The models take two primary inputs:
- `z`: Sequential data representing the game history, with shape (batch_size, sequence_length, 162)
- `x`: Current state features, with shape (batch_size, feature_size) where feature_size is 373 for Landlord and 484 for Farmers

The difference in feature dimensions reflects the asymmetric nature of the DouDizhu game, where Landlord and Farmer players have different observation spaces and play different roles.

### Output Modes

The models support two output modes:
1. **Value Estimation**: Returns a dictionary with predicted values for each state-action pair, used during training
2. **Action Selection**: Returns the selected action index, used during self-play and evaluation

Action selection includes an optional exploration mechanism using epsilon-greedy approach, where random actions are selected with probability `flags.exp_epsilon`.

```mermaid
flowchart TD
    input["Model Input (z, x)"]
    
    subgraph "Forward Pass"
        lstm["LSTM Processing"]
        denses["Dense Layers Processing"]
        output["Output Value"]
        
        input --> lstm --> denses --> output
    end
    
    subgraph "Output Modes"
        train["return_value=True (Training)"]
        inference["return_value=False (Inference)"]
        
        output --> train
        output --> inference
        
        train --> value["Dictionary with Values"]
        
        subgraph "Action Selection Logic"
            random_check["Random Action Check"]
            argmax["Take argmax"]
            
            inference --> random_check
            random_check -->|"flags.exp_epsilon > 0 \n& random < epsilon"| random["Random Action"]
            random_check -->|otherwise| argmax
            
            argmax --> best["Best Action"]
            random --> action["Selected Action"]
            best --> action
        end
        
        action --> action_dict["Dictionary with Action"]
    end
```

Sources: [douzero/dmc/models.py:22-44](), [douzero/dmc/models.py:57-79]()

## Model Wrapper

The `Model` class serves as a wrapper to manage all three position-specific models. It provides the following functionality:

1. **Initialization**: Creates and initializes all three models (Landlord, Landlord Up, Landlord Down)
2. **Device Management**: Handles model placement on CPU or specific GPU devices
3. **Unified Interface**: Provides a common interface for forward passes regardless of player position
4. **Memory Sharing**: Enables memory sharing for distributed training across processes
5. **Evaluation Mode**: Switches all models to evaluation mode
6. **Parameter Access**: Provides access to model parameters for optimization

This wrapper design simplifies the management of multiple models and provides a clean interface for the rest of the DouZero system to interact with the neural networks.

```python
# Example of model creation and access
model = Model(device=0)  # Create models on GPU 0
landlord_parameters = model.parameters('landlord')  # Get Landlord model parameters
model.share_memory()  # Share memory for distributed training
model.eval()  # Set all models to evaluation mode
```

Sources: [douzero/dmc/models.py:87-121]()

## Integration with Training System

The neural network models integrate with the Deep Monte Carlo (DMC) training system in the following ways:

1. **Distributed Training**: Models are shared across processes using PyTorch's shared memory capabilities
2. **Actor-Learner Architecture**: Models are used by both actors (for self-play) and learners (for parameter updates)
3. **Value Estimation**: During training, models estimate state-action values that guide the learning process
4. **Action Selection**: During self-play, models select actions based on learned policies with exploration

```mermaid
flowchart TD
    subgraph "DMC Training System"
        actor["Actor Processes"]
        learner["Learner Process"]
        buffer["Experience Buffer"]
    end
    
    subgraph "Model Components"
        landlord["LandlordLstmModel"]
        farmer_up["FarmerLstmModel (Up)"]
        farmer_down["FarmerLstmModel (Down)"]
    end
    
    subgraph "Game Environment"
        env["DouDizhu Environment"]
    end
    
    actor -->|"self-play (inference mode)"| landlord
    actor -->|"self-play (inference mode)"| farmer_up
    actor -->|"self-play (inference mode)"| farmer_down
    
    landlord --> env
    farmer_up --> env
    farmer_down --> env
    
    env -->|"game outcomes"| buffer
    buffer -->|"training data"| learner
    
    learner -->|"parameter updates"| landlord
    learner -->|"parameter updates"| farmer_up
    learner -->|"parameter updates"| farmer_down
```

Sources: [douzero/dmc/models.py:87-121]()

## Summary

The neural network models in DouZero are:

1. LSTM-based architectures tailored for the DouDizhu card game
2. Position-specific, with separate models for Landlord and Farmer players
3. Designed to process both sequential game history and current game state features
4. Capable of both value estimation (for training) and action selection (for gameplay)
5. Wrapped in a unified interface for easy management and integration with the training system

These models form the core decision-making components of the DouZero system, enabling the agents to learn effective strategies through self-play reinforcement learning.

Sources: [douzero/dmc/models.py:1-121](), [README.md:1-65]()

---

# Page: Training Guide

# Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [douzero/dmc/arguments.py](douzero/dmc/arguments.py)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)

</details>



This guide provides comprehensive instructions for training DouZero agents using the Deep Monte Carlo (DMC) reinforcement learning framework. It covers setup requirements, basic and advanced training commands, and monitoring options. For information about evaluating trained models, see [Evaluation Guide](#5).

## 1. Training System Overview

DouZero uses a distributed Deep Monte Carlo (DMC) architecture for training agents. The system employs multiple actor processes for game simulation and experience collection, with a central learner that updates the model parameters based on the collected experience.

```mermaid
flowchart TD
    subgraph "Training System Architecture"
        train["train.py"]
        dmc["DMC Core (train function)"]
        actors["Actor Processes (act function)"]
        learner["Learner Threads (learn function)"]
        buffers["Shared Memory Buffers"]
        env["Game Environment"]
        models["Neural Network Models"]
        checkpoint["Checkpoint System"]
    end

    train -->|"initializes and configures"| dmc
    dmc -->|"spawns"| actors
    dmc -->|"spawns"| learner
    dmc -->|"creates"| buffers
    actors -->|"interact with"| env
    actors -->|"fill"| buffers
    buffers -->|"provide data to"| learner
    learner -->|"updates"| models
    models -->|"parameters synchronized to"| actors
    dmc -->|"periodically calls"| checkpoint
```

Sources: [douzero/dmc/dmc.py:61-253](), [README.md:98-125]()

## 2. Hardware Requirements

DouZero was designed to be trained on GPUs, though CPU-only training is also supported. GPU training is significantly faster and recommended for practical results.

| Configuration | Hardware | Notes |
|--------------|----------|-------|
| Recommended | 1+ NVIDIA GPUs | For multiple GPUs, training will be distributed |
| Minimum | Modern multi-core CPU | Significantly slower than GPU training |

Note: Windows users can only use CPU as actors due to limitations with CUDA tensor operations in multiprocessing on Windows.

Sources: [README.md:72-97](), [README.md:207-208]()

## 3. Basic Training Commands

### 3.1 Training with GPU

To start training with a single GPU, run:

```bash
python3 train.py
```

This command uses default settings: the first available GPU for both simulation and training, with 5 actor processes.

Sources: [README.md:98-102]()

### 3.2 Training with Multiple GPUs

To leverage multiple GPUs, use the following command structure:

```bash
python3 train.py --gpu_devices 0,1,2,3 --num_actor_devices 3 --num_actors 15 --training_device 3
```

This example:
- Makes GPUs 0-3 available to the system
- Uses the first 3 GPUs (0, 1, 2) for running simulation actors
- Runs 15 actor processes on each of those GPUs
- Uses GPU 3 exclusively for the training process

Sources: [README.md:103-112]()

### 3.3 Training with CPU

For CPU-only training:

```bash
python3 train.py --actor_device_cpu --training_device cpu
```

To use CPU for actors but GPU for training:

```bash
python3 train.py --actor_device_cpu
```

Sources: [README.md:113-124]()

## 4. Data Flow in Training Process

The following diagram illustrates how data flows through the DouZero training system:

```mermaid
flowchart TD
    subgraph "Actor Processes"
        act["act Function"]
        env["Environment Interaction"]
        actModel["Actor Model"]
        expBuf["Experience Buffer"]
    end

    subgraph "Shared Memory"
        freeBuf["Free Queue"]
        fullBuf["Full Queue"]
        memBuf["Shared Memory Buffers"]
    end

    subgraph "Learner Process"
        getBatch["get_batch Function"]
        learn["learn Function"]
        optimize["Optimizer"]
        model["Neural Network"]
    end

    act -->|"interacts with"| env
    env -->|"generates observations"| act
    act -->|"uses"| actModel
    act -->|"stores experiences in"| expBuf
    act -->|"gets buffer indices from"| freeBuf
    expBuf -->|"transfers data to"| memBuf
    act -->|"signals data availability via"| fullBuf

    fullBuf -->|"notifies data ready"| getBatch
    getBatch -->|"retrieves batch from"| memBuf
    getBatch -->|"returns indices to"| freeBuf
    getBatch -->|"provides batch to"| learn

    learn -->|"computes loss on"| model
    learn -->|"updates via"| optimize
    model -->|"parameters synchronized to"| actModel
```

Sources: [douzero/dmc/dmc.py:23-59](), [douzero/dmc/dmc.py:154-170]()

## 5. Advanced Training Configuration

DouZero provides numerous configuration options through command-line arguments.

### 5.1 General Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--xpid` | "douzero" | Experiment identifier, affects output directory names |
| `--save_interval` | 30 | Time interval (in minutes) between saving checkpoints |
| `--objective` | "adp" | Reward objective: "adp" (Average Difference Points), "wp" (Winning Percentage), or "logadp" |

Sources: [douzero/dmc/arguments.py:6-11]()

### 5.2 Training Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--actor_device_cpu` | False | Use CPU for actor processes (required for Windows) |
| `--gpu_devices` | "0" | Comma-separated list of GPU device IDs to use |
| `--num_actor_devices` | 1 | Number of devices used for running actor processes |
| `--num_actors` | 5 | Number of actor processes per device |
| `--training_device` | "0" | Device ID used for training (or "cpu") |
| `--load_model` | False | Load model and continue training from checkpoint |
| `--disable_checkpoint` | False | Disable automatic checkpoint saving |
| `--savedir` | "douzero_checkpoints" | Root directory for saving experiment data |

Sources: [douzero/dmc/arguments.py:14-29]()

### 5.3 Hyperparameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--total_frames` | 100000000000 | Total environment frames to train for |
| `--exp_epsilon` | 0.01 | Probability for exploration |
| `--batch_size` | 32 | Batch size for learner updates |
| `--unroll_length` | 100 | Time dimension for experience unrolling |
| `--num_buffers` | 50 | Number of shared-memory buffers |
| `--num_threads` | 4 | Number of learner threads |
| `--max_grad_norm` | 40.0 | Maximum gradient norm for clipping |

Sources: [douzero/dmc/arguments.py:32-45]()

### 5.4 Optimizer Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--learning_rate` | 0.0001 | Learning rate for RMSProp optimizer |
| `--alpha` | 0.99 | RMSProp smoothing constant |
| `--momentum` | 0 | RMSProp momentum |
| `--epsilon` | 1e-5 | RMSProp epsilon |

Sources: [douzero/dmc/arguments.py:48-55]()

## 6. Training Process Architecture

The following diagram shows how the training components interact with each other:

```mermaid
classDiagram
    class train_script {
        Parses arguments
        Initializes training
        Calls DMC train function
    }
    
    class DMC {
        +train(flags)
        -initialize_models()
        -create_buffers()
        -start_actor_processes()
        -create_optimizers()
        -checkpoint()
    }
    
    class Actor {
        +act(buffer, model, env)
        -generate_experiences()
        -store_in_buffer()
    }
    
    class Learner {
        +learn(model, batch, optimizer)
        -compute_loss()
        -update_model()
        -sync_actor_models()
    }
    
    class Model {
        +get_model(position)
        +share_memory()
        -forward()
    }
    
    class Buffer {
        Shared memory structure
        Experience storage
    }
    
    train_script --> DMC: initializes
    DMC --> Actor: spawns multiple
    DMC --> Learner: spawns multiple threads
    DMC --> Model: creates and manages
    DMC --> Buffer: creates
    Actor --> Buffer: writes to
    Buffer --> Learner: reads from
    Learner --> Model: updates
    Model --> Actor: parameters synced to
```

Sources: [douzero/dmc/dmc.py:61-116](), [douzero/dmc/dmc.py:144-153]()

## 7. Monitoring Training Progress

DouZero logs training statistics to the console and saves them to files in the experiment directory. The most important metrics to monitor are:

1. Mean episode return for each position (landlord, landlord_up, landlord_down)
2. Loss values for each position
3. Frame rate (FPS) showing training speed

Example console output:
```
After 10000 (L:3315 U:3342 D:3343) frames: @ 122.3 fps (avg@ 120.7 fps) (L:40.6 U:40.9 D:40.8) Stats:
{'loss_landlord': 0.537,
 'loss_landlord_down': 0.591,
 'loss_landlord_up': 0.604,
 'mean_episode_return_landlord': -32.14,
 'mean_episode_return_landlord_down': 18.63,
 'mean_episode_return_landlord_up': 13.51}
```

Sources: [douzero/dmc/dmc.py:214-243]()

## 8. Checkpoints and Model Saving

DouZero automatically saves checkpoints at regular intervals as specified by the `--save_interval` argument (default: 30 minutes).

### 8.1 Checkpoint Contents

Each checkpoint contains:
- Model state dictionaries for all three positions
- Optimizer state dictionaries
- Current training statistics
- Command-line flags used for training
- Current frame count

Sources: [douzero/dmc/dmc.py:191-209]()

### 8.2 Finding the Most Recent Checkpoint

A convenience script is provided to identify the most recent checkpoint:

```bash
sh get_most_recent.sh douzero_checkpoints/douzero/
```

This will create a symlink called `most_recent_model` pointing to the latest checkpoint.

Sources: [README.md:200-204]()

### 8.3 Resuming Training

To resume training from a checkpoint, use the `--load_model` flag:

```bash
python3 train.py --load_model
```

This will load the model, optimizer state, and training statistics from the checkpoint file.

Sources: [douzero/dmc/dmc.py:130-142]()

## 9. Training Time Considerations

Training time depends on hardware configuration, but here are some guidelines:

| Hardware | Approximate Training Time |
|----------|---------------------------|
| Single GPU (NVIDIA RTX 3090) | 2-3 days for strong performance |
| Multi-GPU (4x NVIDIA RTX 3090) | 12-18 hours for strong performance |
| CPU only | 1-2 weeks for comparable results |

Performance continues to improve over longer training periods, but with diminishing returns.

Sources: [README.md:98-125]()

## 10. Troubleshooting

### 10.1 CUDA Issues

If you encounter CUDA errors:
- Ensure CUDA is properly installed
- Verify GPU drivers are up to date
- Check that requested GPU IDs exist on your system
- Try reducing the number of actors per device

### 10.2 Windows-Specific Issues

Windows users may encounter "operation not supported" errors when trying to use GPUs as actors. This is because Windows does not support multiprocessing on CUDA tensors. Use the following command to train on Windows:

```bash
python3 train.py --actor_device_cpu
```

Sources: [README.md:207-208]()

### 10.3 Out of Memory Errors

If you encounter out of memory errors:
- Reduce the batch size (`--batch_size`)
- Reduce the unroll length (`--unroll_length`)
- Reduce the number of actors (`--num_actors`)
- Reduce the number of shared-memory buffers (`--num_buffers`)

Sources: [douzero/dmc/arguments.py:32-45]()

---

# Page: Evaluation Guide

# Evaluation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [baselines/put_pretrained_models_here](baselines/put_pretrained_models_here)
- [evaluate.py](evaluate.py)

</details>



This guide provides a comprehensive explanation of how to evaluate trained DouZero agents against various baseline agents and analyze their performance in the DouDizhu card game. The evaluation process consists of two main steps: generating evaluation data and performing self-play simulations.

For information about training models, see [Training Guide](#4). For details about the neural network models used, see [Neural Network Models](#3.3).

## 1. Evaluation System Overview

The DouZero evaluation system allows users to assess agent performance in a controlled environment. It supports evaluating different agents in each player position (Landlord, LandlordUp, and LandlordDown) and provides metrics such as win rates and average points.

### Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Step 1: Data Generation"
        genData["generate_eval_data.py"]
        evalDataPkl["eval_data.pkl"]
    end
    
    subgraph "Step 2: Self-Play Evaluation"
        evalScript["evaluate.py"]
        simFunc["simulation.evaluate()"]
        workers["Parallel Workers"]
        results["Evaluation Results"]
    end
    
    genData --> evalDataPkl
    evalDataPkl --> evalScript
    evalScript --> simFunc
    simFunc --> workers
    workers --> results
```

Sources: [README.md:165-190](), [evaluate.py:1-28]()

## 2. Generating Evaluation Data

Before running evaluations, you need to generate standardized game scenarios that ensure fair comparison across different agents. These scenarios include initial card distributions and player roles.

```bash
python3 generate_eval_data.py
```

Key parameters:
- `--output`: Path where the pickled data will be saved (default: eval_data.pkl)
- `--num_games`: Number of random games to generate (default: 10000)

Sources: [README.md:173-180]()

## 3. Self-Play Evaluation

After generating evaluation data, you can perform self-play evaluation using the `evaluate.py` script, which orchestrates games between the specified agents and collects performance metrics.

```bash
python3 evaluate.py
```

### Evaluation Architecture

```mermaid
flowchart TD
    evalScript["evaluate.py"] --> simModule["douzero.evaluation.simulation"]
    
    subgraph "Agent Configuration"
        landlord["--landlord argument"]
        landlordUp["--landlord_up argument"]
        landlordDown["--landlord_down argument"]
    end
    
    subgraph "Evaluation Process"
        simFunc["evaluate() function"]
        workers["num_workers processes"]
        envSim["Env simulation"]
        metrics["Performance metrics"]
    end
    
    evalScript --> landlord
    evalScript --> landlordUp
    evalScript --> landlordDown
    
    landlord --> simFunc
    landlordUp --> simFunc
    landlordDown --> simFunc
    
    simFunc --> workers
    workers --> envSim
    envSim --> metrics
```

Key parameters:
- `--landlord`: Agent for Landlord position (random, rlcard, or path to model checkpoint)
- `--landlord_up`: Agent for LandlordUp position (player before Landlord)
- `--landlord_down`: Agent for LandlordDown position (player after Landlord)
- `--eval_data`: Path to the evaluation data file (default: eval_data.pkl)
- `--num_workers`: Number of subprocesses for parallel evaluation (default: 5)
- `--gpu_device`: GPU device to use (empty string means CPU)

Sources: [README.md:182-190](), [evaluate.py:5-28]()

### Example Commands

```bash
# Evaluate DouZero-ADP in Landlord position against random agents
python3 evaluate.py --landlord baselines/douzero_ADP/landlord.ckpt --landlord_up random --landlord_down random

# Evaluate DouZero-ADP in Peasants position against RLCard agents
python3 evaluate.py --landlord rlcard --landlord_up baselines/douzero_ADP/landlord_up.ckpt --landlord_down baselines/douzero_ADP/landlord_down.ckpt
```

Sources: [README.md:192-196]()

## 4. Available Baseline Agents

DouZero provides several pre-implemented baseline agents for comparison. These agents represent different approaches to playing DouDizhu, from simple random play to sophisticated trained models.

| Agent Type | Command-line Argument | Location | Description |
|------------|----------------------|-----------|-------------|
| Random | `random` | douzero/evaluation/random_agent.py | Agent that selects actions uniformly from legal actions |
| RLCard | `rlcard` | douzero/evaluation/rlcard_agent.py | Rule-based agent from the RLCard project |
| SL | Path to checkpoint | baselines/sl/ | Pre-trained agent on human gameplay data |
| DouZero-ADP | Path to checkpoint | baselines/douzero_ADP/ | DouZero agent trained with Average Difference Points objective |
| DouZero-WP | Path to checkpoint | baselines/douzero_WP/ | DouZero agent trained with Winning Percentage objective |

Pre-trained model checkpoints are available from Google Drive or Baidu Netdisk links provided in the README. These files should be placed in the `baselines/` directory.

Sources: [README.md:166-171](), [baselines/put_pretrained_models_here]()

## 5. Evaluation Process Details

When you run the evaluation script, the following process occurs:

```mermaid
sequenceDiagram
    participant evalScript as "evaluate.py"
    participant simModule as "simulation.evaluate()"
    participant workers as "Worker Processes"
    participant env as "Game Environment"
    participant agents as "Agent Implementations"
    
    evalScript->>simModule: Call with agent configurations
    simModule->>workers: Create worker processes
    
    loop For each game scenario
        workers->>env: Initialize game
        
        loop Until game ends
            env->>agents: Request action (get_obs)
            agents->>env: Return selected action
            env->>env: Apply action, update state
        end
        
        env->>workers: Return game outcome
        workers->>workers: Update statistics
    end
    
    workers->>simModule: Return evaluation results
    simModule->>evalScript: Return aggregated metrics
```

Each worker process loads the specified agents (random, rule-based, or neural network models) and runs a subset of the evaluation games in parallel. When all workers complete, the results are aggregated to produce the final evaluation metrics.

Sources: [README.md:190](), [evaluate.py:20-28]()

## 6. Interpreting Results

Evaluation results include:

1. **Win Rate**: The percentage of games won by each player position
2. **Average Points**: The average points gained or lost per game

A higher win rate indicates a stronger agent in that particular position. The average points metric provides additional insight into how decisively the agent is winning or losing.

When interpreting results, consider:
- Landlord vs Peasants dynamics (Landlord plays alone against two Peasants)
- Position advantage/disadvantage in DouDizhu
- Statistical significance based on the number of evaluation games

## 7. Evaluating Your Own Models

To evaluate models from your own training runs:

1. Locate your model checkpoints, typically in `douzero_checkpoints/douzero/`
2. Use the provided script to find the most recent checkpoint:
   ```bash
   sh get_most_recent.sh douzero_checkpoints/douzero/
   ```
3. The most recent model will be available in the `most_recent_model` directory
4. Use these checkpoint paths in the evaluation command

```bash
# Example evaluating your own trained model
python3 evaluate.py --landlord most_recent_model/landlord.ckpt --landlord_up random --landlord_down random
```

Sources: [README.md:201-206]()

## 8. Advanced Evaluation Techniques

For more comprehensive evaluation, consider:

1. **Role Rotation**: Evaluate your agent in all three positions to assess overall performance
2. **Opponent Variation**: Test against different baseline agents to understand strengths and weaknesses
3. **Checkpoint Comparison**: Evaluate multiple checkpoints from training to analyze learning progress
4. **Ensemble Testing**: Combine multiple evaluation runs for more statistically significant results

When using GPU acceleration with the `--gpu_device` parameter, ensure you have CUDA installed. For CPU-only evaluation, leave this parameter empty.

Sources: [README.md:190](), [evaluate.py:18-19]()

---

# Page: API Reference: DMC

# API Reference: DMC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/__init__.py](douzero/dmc/__init__.py)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)
- [douzero/dmc/utils.py](douzero/dmc/utils.py)

</details>



This document provides a detailed API reference for the Distributed Monte Carlo (DMC) training system in the DouZero framework. DMC is the core training architecture used for self-play reinforcement learning of DouDizhu agents.

For information about the game environment itself, see [API Reference: Environment](#6.2). For neural network model details, see [API Reference: Models](#6.3).

## 1. DMC System Overview

The DMC (Distributed Monte Carlo) system is a distributed actor-learner architecture that enables efficient training of DouDizhu agents through self-play. It consists of multiple actor processes that interact with the game environment to generate experience data, and learner threads that update model parameters based on this collected experience.

```mermaid
flowchart TD
    subgraph "DMC Training System"
        train["train()"]
        learn["learn()"]
        compute_loss["compute_loss()"]
        checkpoint["checkpoint()"]
        batch_and_learn["batch_and_learn()"]
    end

    subgraph "Utility Functions"
        act["act()"]
        get_batch["get_batch()"]
        create_buffers["create_buffers()"]
        create_optimizers["create_optimizers()"]
        create_env["create_env()"]
    end

    subgraph "Data Flow"
        free_queue["free_queue"]
        full_queue["full_queue"]
        buffers["buffers"]
    end

    subgraph "Model Components"
        model["Model"]
        optimizers["optimizers"]
    end

    train --> create_buffers
    train --> create_optimizers
    train --> batch_and_learn
    train --> checkpoint
    
    batch_and_learn --> get_batch
    batch_and_learn --> learn
    learn --> compute_loss
    
    act --> create_env
    act --> free_queue
    act --> full_queue
    act --> buffers
    
    get_batch --> free_queue
    get_batch --> full_queue
    get_batch --> buffers
    
    learn --> model
    learn --> optimizers
```

Sources: [douzero/dmc/dmc.py:61-254](), [douzero/dmc/utils.py:39-185]()

## 2. Core Components

### 2.1 Training Function

The `train()` function is the main entry point for the DMC training system. It initializes all components, starts actor processes, and manages the learning process.

```mermaid
flowchart TB
    subgraph "train() Function Flow"
        init["Initialize models,\nbuffers & optimizers"]
        start_actors["Start actor processes"]
        start_threads["Start learning threads"]
        checkpoint["Save checkpoints"]
        monitor["Monitor & log progress"]
    end
    
    init --> start_actors
    start_actors --> start_threads
    start_threads --> monitor
    monitor --> checkpoint
    checkpoint --> monitor
```

Sources: [douzero/dmc/dmc.py:61-254]()

Key parameters for the `train()` function:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments containing training configuration |

### 2.2 Learning Functions

The DMC system includes several functions for the learning (optimization) process:

#### 2.2.1 `learn()`

Performs a learning (optimization) step on a batch of data for a specific position.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `position` | Player position ('landlord', 'landlord_up', 'landlord_down') |
| `actor_models` | Dictionary of actor models |
| `model` | Learner model for the specified position |
| `batch` | Batch of experience data |
| `optimizer` | Optimizer for the specified position |
| `flags` | Command-line arguments |
| `lock` | Thread lock for synchronization |

Returns a dictionary of statistics including mean episode return and loss.

Sources: [douzero/dmc/dmc.py:23-59]()

#### 2.2.2 `compute_loss()`

Computes the loss between the model's output and target values.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `logits` | Model predictions |
| `targets` | Target values |

Returns the mean squared error loss.

Sources: [douzero/dmc/dmc.py:19-21]()

#### 2.2.3 `batch_and_learn()`

Thread target for the learning process that gets batches and calls the `learn()` function.

Sources: [douzero/dmc/dmc.py:154-169]()

### 2.3 Checkpoint Function

The `checkpoint()` function saves model checkpoints and weights during training.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `frames` | Current frame count |

Sources: [douzero/dmc/dmc.py:191-210]()

## 3. Utility Functions

The DMC system relies on several utility functions defined in `utils.py`:

### 3.1 Environment Utilities

#### 3.1.1 `create_env()`

Creates a DouDizhu game environment.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments containing the objective |

Returns an `Env` instance.

Sources: [douzero/dmc/utils.py:39-40]()

### 3.2 Buffer Utilities

#### 3.2.1 `create_buffers()`

Creates shared memory buffers for different positions and devices.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments |
| `device_iterator` | Iterator over devices (GPU IDs or 'cpu') |

Returns a dictionary of buffers.

Sources: [douzero/dmc/utils.py:78-108]()

#### 3.2.2 `get_batch()`

Samples a batch from buffers based on indices received from the full queue.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `free_queue` | Queue for free buffer indices |
| `full_queue` | Queue for full buffer indices |
| `buffers` | Shared memory buffers |
| `flags` | Command-line arguments |
| `lock` | Thread lock for synchronization |

Returns a batch of experience data.

Sources: [douzero/dmc/utils.py:42-60]()

### 3.3 Optimizer Utilities

#### 3.3.1 `create_optimizers()`

Creates optimizers for the three positions (landlord, landlord_up, landlord_down).

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments |
| `learner_model` | Learner model |

Returns a dictionary of optimizers.

Sources: [douzero/dmc/utils.py:62-76]()

### 3.4 Actor Function

#### 3.4.1 `act()`

Actor function that runs in a separate process, generating data from the environment and sending it to the buffer.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `i` | Actor index |
| `device` | Device ID ('cpu' or GPU ID) |
| `free_queue` | Queue for free buffer indices |
| `full_queue` | Queue for full buffer indices |
| `model` | Actor model |
| `buffers` | Shared memory buffers |
| `flags` | Command-line arguments |

Sources: [douzero/dmc/utils.py:110-185]()

## 4. Data Flow and Process Communication

The DMC system uses a distributed architecture with interprocess communication via shared memory buffers and queues.

```mermaid
flowchart TB
    subgraph "Actor Processes"
        direction TB
        actor1["Actor 1"]
        actor2["Actor 2"]
        actorN["Actor N"]
    end

    subgraph "Shared Memory"
        free_queue["Free Queue"]
        full_queue["Full Queue"]
        buffers["Buffers"]
    end

    subgraph "Learner Process"
        direction TB
        thread1["Learning Thread 1"]
        thread2["Learning Thread 2"]
        threadM["Learning Thread M"]
    end

    actor1 -->|"Fill buffers"| buffers
    actor2 -->|"Fill buffers"| buffers
    actorN -->|"Fill buffers"| buffers
    
    actor1 -->|"Get indices"| free_queue
    actor2 -->|"Get indices"| free_queue
    actorN -->|"Get indices"| free_queue
    
    actor1 -->|"Put indices"| full_queue
    actor2 -->|"Put indices"| full_queue
    actorN -->|"Put indices"| full_queue
    
    full_queue -->|"Get indices"| thread1
    full_queue -->|"Get indices"| thread2
    full_queue -->|"Get indices"| threadM
    
    thread1 -->|"Get batches"| buffers
    thread2 -->|"Get batches"| buffers
    threadM -->|"Get batches"| buffers
    
    thread1 -->|"Return indices"| free_queue
    thread2 -->|"Return indices"| free_queue
    threadM -->|"Return indices"| free_queue
```

Sources: [douzero/dmc/dmc.py:98-111](), [douzero/dmc/utils.py:42-60](), [douzero/dmc/utils.py:110-185]()

### 4.1 Communication Process

1. Actor processes obtain free buffer indices from the `free_queue`
2. Actors generate experience by interacting with the game environment
3. Actors store experience in shared memory buffers and put buffer indices in the `full_queue`
4. Learner threads get buffer indices from the `full_queue`
5. Learner threads read experience data from buffers and perform learning steps
6. Learner threads return buffer indices to the `free_queue`

## 5. Key Data Structures

### 5.1 Buffers

The DMC system uses shared memory buffers to efficiently transfer data between actor and learner processes.

```python
Buffers = typing.Dict[str, typing.List[torch.Tensor]]
```

Buffer specifications:

| Key | Size | Dtype | Description |
|-----|------|-------|-------------|
| `done` | (T,) | torch.bool | Done flags |
| `episode_return` | (T,) | torch.float32 | Episode returns |
| `target` | (T,) | torch.float32 | Target values |
| `obs_x_no_action` | (T, x_dim) | torch.int8 | Observations without actions |
| `obs_action` | (T, 54) | torch.int8 | Action observations |
| `obs_z` | (T, 5, 162) | torch.int8 | Additional observations |

Sources: [douzero/dmc/utils.py:37](), [douzero/dmc/utils.py:78-108]()

### 5.2 Constants

#### 5.2.1 Card Mappings

```python
Card2Column = {3: 0, 4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6, 10: 7,
               11: 8, 12: 9, 13: 10, 14: 11, 17: 12}

NumOnes2Array = {0: np.array([0, 0, 0, 0]),
                 1: np.array([1, 0, 0, 0]),
                 2: np.array([1, 1, 0, 0]),
                 3: np.array([1, 1, 1, 0]),
                 4: np.array([1, 1, 1, 1])}
```

Sources: [douzero/dmc/utils.py:16-23]()

## 6. Training Workflow

The complete training workflow in the DMC system follows these steps:

1. Initialize FileWriter for logging
2. Create actor models, buffers, queues, and optimizers
3. Load checkpoints if available
4. Start actor processes to generate experience
5. Start learning threads for each position
6. Periodically save checkpoints and log statistics
7. Continue until reaching the specified total frames

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Actor as "Actor Processes"
    participant Learner as "Learner Threads"
    participant Env as "Game Environment"
    
    Main->>Main: Initialize components
    Main->>Actor: Start actor processes
    Main->>Learner: Start learner threads
    
    loop Until total frames reached
        Actor->>Env: Interact with environment
        Env->>Actor: Return observations & rewards
        Actor->>Main: Store experience in shared buffers
        Learner->>Main: Get batches from buffers
        Learner->>Learner: Update model parameters
        Learner->>Actor: Synchronize actor models
        Main->>Main: Log statistics & save checkpoints
    end
```

Sources: [douzero/dmc/dmc.py:61-254]()

## 7. Usage Examples

### 7.1 Training with DMC

To train DouZero agents using the DMC system, import the `train` function and `parser` from the `douzero.dmc` module and provide appropriate command-line arguments:

```python
from douzero.dmc import train, parser

# Configure training arguments
args = parser.parse_args()
args.xpid = "doudzero_training"
args.save_interval = 30  # Save checkpoint every 30 minutes

# Start training
train(args)
```

Sources: [douzero/dmc/__init__.py:1-3](), [douzero/dmc/dmc.py:61-254]()

---

# Page: API Reference: Arguments

# API Reference: Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/arguments.py](douzero/dmc/arguments.py)

</details>



This document provides a comprehensive reference for all command-line arguments available in the DouZero training system. These arguments configure various aspects of the training process including hardware utilization, hyperparameters, and optimizer settings. For information about the DMC training system itself, see [API Reference: DMC](#6).

## Overview

The DouZero system uses `argparse` to define and parse command-line arguments that control the training process. These arguments are defined in the arguments.py file and are used throughout the distributed training architecture.

```mermaid
flowchart TD
    subgraph "Arguments Flow"
        args["arguments.py Parser"]
        train["train.py Script"]
        dmc["DMC Training System"]
        actors["Actor Processes"]
        learner["Learner Process"]
        model["Neural Network Models"]
    end
    
    train -->|"1. Parses"| args
    args -->|"2. Configures"| dmc
    dmc -->|"3. Configures"| actors
    dmc -->|"4. Configures"| learner
    learner -->|"5. Trains"| model
    actors -->|"6. Uses"| model
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class args,train,dmc,actors,learner,model plain;
```

Sources: [douzero/dmc/arguments.py:1-56]()

## Argument Categories

The command-line arguments are organized into four categories:

```mermaid
graph TD
    subgraph "Argument Categories"
        A["Command Line Arguments"]
        B["General Settings"]
        C["Training Settings"]
        D["Hyperparameters"]
        E["Optimizer Settings"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["Experiment ID"]
    B --> B2["Save Interval"]
    B --> B3["Objective Function"]
    
    C --> C1["Device Configuration"]
    C --> C2["Checkpoint Settings"]
    C --> C3["Model Loading"]
    
    D --> D1["Training Duration"]
    D --> D2["Exploration Rate"]
    D --> D3["Batch & Buffer Settings"]
    D --> D4["Gradient Settings"]
    
    E --> E1["Learning Rate"]
    E --> E2["RMSProp Parameters"]
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,B1,B2,B3,C1,C2,C3,D1,D2,D3,D4,E1,E2 plain;
```

Sources: [douzero/dmc/arguments.py:5-55]()

## Detailed Argument Reference

### General Settings

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--xpid` | string | 'douzero' | Experiment ID used for identifying the training run |
| `--save_interval` | int | 30 | Time interval (in minutes) at which to save the model |
| `--objective` | string | 'adp' | Reward objective to use during training. Choices: 'adp', 'wp', 'logadp' |

**Note on Objectives**:
- `adp`: Average difference in points (average net score)
- `wp`: Win percentage (proportion of games won)
- `logadp`: Logarithm of the average difference in points

Sources: [douzero/dmc/arguments.py:5-11]()

### Training Settings

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--actor_device_cpu` | flag | False | If set, uses CPU for actor processes instead of GPU |
| `--gpu_devices` | string | '0' | Comma-separated list of GPU device IDs to use for training |
| `--num_actor_devices` | int | 1 | Number of devices used for running actor processes |
| `--num_actors` | int | 5 | Number of actor processes per device |
| `--training_device` | string | '0' | Device used for the learner process (GPU index or 'cpu') |
| `--load_model` | flag | False | If set, loads an existing model instead of starting from scratch |
| `--disable_checkpoint` | flag | False | If set, disables saving checkpoints during training |
| `--savedir` | string | 'douzero_checkpoints' | Directory where model checkpoints will be saved |

Sources: [douzero/dmc/arguments.py:13-29]()

### Hyperparameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--total_frames` | int | 100,000,000,000 | Total environment frames to train for |
| `--exp_epsilon` | float | 0.01 | Probability for random exploration during training |
| `--batch_size` | int | 32 | Batch size used by the learner process |
| `--unroll_length` | int | 100 | Length of game trajectories processed in a single batch |
| `--num_buffers` | int | 50 | Number of shared-memory buffers for experience collection |
| `--num_threads` | int | 4 | Number of learner threads for parallel processing |
| `--max_grad_norm` | float | 40.0 | Maximum gradient norm for gradient clipping |

Sources: [douzero/dmc/arguments.py:31-45]()

### Optimizer Settings

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--learning_rate` | float | 0.0001 | Learning rate for the RMSProp optimizer |
| `--alpha` | float | 0.99 | RMSProp smoothing constant |
| `--momentum` | float | 0 | RMSProp momentum factor |
| `--epsilon` | float | 1e-5 | RMSProp stability parameter |

Sources: [douzero/dmc/arguments.py:47-55]()

## Hardware Configuration and Distributed Architecture

The arguments influence how the distributed training system allocates computational resources:

```mermaid
flowchart TB
    subgraph "Hardware Configuration"
        A1["--actor_device_cpu"]
        A2["--gpu_devices"]
        A3["--num_actor_devices"]
        A4["--num_actors"]
        A5["--training_device"]
        A6["--num_threads"]
        
        B1["CPU Resources"]
        B2["GPU Resources"]
        
        C1["Actor Processes"]
        C2["Learner Process"]
        
        D["Shared Memory Buffers\n(--num_buffers)"]
    end
    
    A1 -->|"Determines\nactor device"| B1
    A2 -->|"Specifies\nGPU IDs"| B2
    A3 -->|"Configures\ndevice count"| C1
    A4 -->|"Configures\nactor count"| C1
    A5 -->|"Configures\nlearner device"| C2
    A6 -->|"Configures\nparallel threads"| C2
    
    B1 -.->|"May host"| C1
    B1 -.->|"May host"| C2
    B2 -.->|"May host"| C1
    B2 -.->|"May host"| C2
    
    C1 -->|"Writes\nexperience to"| D
    C2 -->|"Reads\nexperience from"| D
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A1,A2,A3,A4,A5,A6,B1,B2,C1,C2,D plain;
```

Sources: [douzero/dmc/arguments.py:13-24](), [douzero/dmc/arguments.py:40-43]()

## Training Hyperparameters Influence

The following diagram illustrates how various hyperparameters affect the training process:

```mermaid
flowchart TD
    subgraph "Training Hyperparameters"
        H1["--total_frames"]
        H2["--exp_epsilon"]
        H3["--batch_size"]
        H4["--unroll_length"]
        H5["--max_grad_norm"]
        
        O1["--learning_rate"]
        O2["--alpha"]
        O3["--momentum"]
        O4["--epsilon"]
        
        T1["Training Duration"]
        T2["Exploration vs. Exploitation"]
        T3["Batch Processing"]
        T4["Trajectory Length"]
        T5["Gradient Stability"]
        
        OPT["RMSProp Optimizer"]
    end
    
    H1 -->|"Determines"| T1
    H2 -->|"Controls"| T2
    H3 -->|"Configures"| T3
    H4 -->|"Determines"| T4
    H5 -->|"Ensures"| T5
    
    O1 -->|"Learning rate"| OPT
    O2 -->|"Smoothing constant"| OPT
    O3 -->|"Momentum factor"| OPT
    O4 -->|"Stability parameter"| OPT
    
    T3 -->|"Feeds into"| OPT
    T4 -->|"Affects"| T3
    T5 -->|"Limits"| OPT
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class H1,H2,H3,H4,H5,O1,O2,O3,O4,T1,T2,T3,T4,T5,OPT plain;
```

Sources: [douzero/dmc/arguments.py:31-55]()

## Common Usage Patterns

### Basic Training Command

```bash
python train.py --xpid my_experiment --objective adp
```

### Training with GPU Configuration

```bash
python train.py --gpu_devices 0,1 --num_actor_devices 2 --num_actors 8 --training_device 0
```

### Adjusting Learning Parameters

```bash
python train.py --batch_size 64 --learning_rate 0.0002 --exp_epsilon 0.05
```

### Loading a Pretrained Model

```bash
python train.py --load_model --savedir path/to/checkpoints
```

## Relationship to Other Components

The arguments defined in this module are used throughout the DMC (Deep Monte Carlo) training system to configure:

1. The number and distribution of actor processes
2. The learner process configuration
3. Model training hyperparameters
4. Checkpoint saving behavior

For detailed information about how these arguments interact with the DMC training system, see [API Reference: DMC](#6). For model-specific settings, refer to [API Reference: Models](#6.3).

Sources: [douzero/dmc/arguments.py:1-56]()

---

# Page: API Reference: Environment

# API Reference: Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/__init__.py](douzero/__init__.py)
- [douzero/env/env.py](douzero/env/env.py)
- [douzero/env/game.py](douzero/env/game.py)

</details>



## Purpose and Scope

This document provides detailed information about the environment components of the DouZero system, which implements the DouDizhu (Fighting the Landlord) card game mechanics and provides interfaces for agents to interact with the game. The environment is responsible for maintaining game state, enforcing rules, processing observations, and calculating rewards.

For information about training with these environments, see [Training Guide](#4).

## Environment Architecture

```mermaid
classDiagram
    class Env {
        +__init__(objective)
        +reset()
        +step(action)
        -_get_reward()
        -_game_infoset
        -_game_winner
        -_acting_player_position
    }
    
    class GameEnv {
        +__init__(players)
        +card_play_init(card_play_data)
        +step()
        +reset()
        +get_infoset()
        +get_legal_card_play_actions()
        +get_bomb_num()
        +get_winner()
    }
    
    class InfoSet {
        +player_position
        +player_hand_cards
        +legal_actions
        +last_move
        +last_two_moves
        +last_move_dict
        +played_cards
        +bomb_num
    }
    
    class DummyAgent {
        +__init__(position)
        +act(infoset)
        +set_action(action)
    }
    
    class MovesGener {
        +gen_moves()
        +gen_type_1_single()
        +gen_type_2_pair()
        +gen_type_3_triple()
        +gen_type_4_bomb()
        +gen_type_5_king_bomb()
        +gen_type_6_3_1()
        +gen_type_7_3_2()
        +gen_type_8_serial_single(repeat_num)
        +gen_type_9_serial_pair(repeat_num)
        +gen_type_10_serial_triple(repeat_num)
        +gen_type_11_serial_3_1(repeat_num)
        +gen_type_12_serial_3_2(repeat_num)
        +gen_type_13_4_2()
        +gen_type_14_4_22()
    }
    
    Env --> GameEnv: uses
    Env --> DummyAgent: creates
    GameEnv --> InfoSet: creates
    GameEnv --> MovesGener: uses for move generation
    InfoSet --> MovesGener: legal_actions generated by
    DummyAgent ..> InfoSet: acts based on
```

Sources: [douzero/env/env.py:21-159]()), [douzero/env/game.py:18-336]()

## Core Components

### Env Class

The `Env` class provides a standardized gym-like interface for agents to interact with the DouDizhu game environment.

| Method | Description |
|--------|-------------|
| `__init__(objective)` | Initializes the environment with the specified reward objective ('wp', 'adp', or 'logadp') |
| `reset()` | Resets the game, shuffles a new deck, and returns initial observations |
| `step(action)` | Executes an action, advances the game state, and returns the next observation, reward, done flag, and info |

#### Initialization

```python
env = Env(objective='wp')  # 'wp' is win/loss reward, 'adp' or 'logadp' include bomb effects
```

The `objective` parameter determines how rewards are calculated:
- `wp`: Simple win/loss (±1)
- `adp`: Actual double points (reward doubles for each bomb played)
- `logadp`: Logarithmic double points (reward increases by 1 for each bomb played)

Sources: [douzero/env/env.py:21-47]()

### GameEnv Class

The `GameEnv` class implements the DouDizhu game logic, including card dealing, turn management, and rule enforcement.

| Method | Description |
|--------|-------------|
| `__init__(players)` | Initializes the game with player objects |
| `card_play_init(card_play_data)` | Sets up players' initial hands |
| `step()` | Advances the game by one action |
| `get_legal_card_play_actions()` | Determines legal moves for the current player |
| `get_infoset()` | Generates the current game state information |
| `reset()` | Resets the game to its initial state |
| `get_bomb_num()` | Returns the number of bombs played |
| `get_winner()` | Returns the winner after game completion |

Sources: [douzero/env/game.py:18-289]()

### InfoSet Class

The `InfoSet` class represents the game state from a specific player's perspective, containing all information needed for decision-making.

```mermaid
classDiagram
    class InfoSet {
        +player_position: str
        +player_hand_cards: List[int]
        +num_cards_left_dict: Dict[str, int]
        +three_landlord_cards: List[int]
        +card_play_action_seq: List[List[int]]
        +other_hand_cards: List[int]
        +legal_actions: List[List[int]]
        +last_move: List[int]
        +last_two_moves: List[List[int]]
        +last_move_dict: Dict[str, List[int]]
        +played_cards: Dict[str, List[int]]
        +all_handcards: Dict[str, List[int]]
        +last_pid: str
        +bomb_num: int
    }
```

Key attributes:
- `player_position`: Position of the player ('landlord', 'landlord_up', or 'landlord_down')
- `player_hand_cards`: Cards in the player's hand
- `legal_actions`: List of valid actions the player can take
- `last_move`: Most recent valid move played
- `played_cards`: History of cards played by each player

Sources: [douzero/env/game.py:337-373]()

## Observation Processing

### Get Observation

The `get_obs` function transforms the game state information (InfoSet) into a format suitable for neural network input.

```mermaid
flowchart TD
    infoset["InfoSet"] --> check_position["Check player position"]
    check_position -->|landlord| get_obs_landlord["_get_obs_landlord()"]
    check_position -->|landlord_up| get_obs_landlord_up["_get_obs_landlord_up()"]
    check_position -->|landlord_down| get_obs_landlord_down["_get_obs_landlord_down()"]
    
    get_obs_landlord --> output["Create observation dictionary"]
    get_obs_landlord_up --> output
    get_obs_landlord_down --> output
    
    subgraph "Feature Encoding"
        cards2array["_cards2array()"] 
        one_hot_array["_get_one_hot_array()"]
        action_seq_array["_action_seq_list2array()"]
        process_action_seq["_process_action_seq()"]
        one_hot_bomb["_get_one_hot_bomb()"]
    end
    
    output --> return["Return observation"]
```

Sources: [douzero/env/env.py:188-219]()

### Observation Structure

Observations are returned as dictionaries with the following components:

| Key | Description |
|-----|-------------|
| `position` | Player position ('landlord', 'landlord_up', or 'landlord_down') |
| `x_batch` | Batch of state features including action feature (for all legal actions) |
| `z_batch` | Batch of historical move features (for all legal actions) |
| `legal_actions` | List of legal moves the player can make |
| `x_no_action` | State features excluding action feature (single state) |
| `z` | Historical move features (single state) |

Position-specific features differ between roles (landlord vs. farmers) but include:
- Player's hand cards
- Other players' hand cards (imperfect information)
- Last moves played
- Cards played by each player
- Number of cards left for each player
- Number of bombs played

Sources: [douzero/env/env.py:290-574]()

## Card Representation and Move Generation

### Card Representation

Cards are represented as integers:
- Regular cards: 3-14 (3 through A)
- 2: 17
- Black joker: 20
- Red joker: 30

The standard deck consists of:
- 4 copies each of cards 3-10, J, Q, K, A, 2
- 1 Black joker and 1 Red joker

Sources: [douzero/env/env.py:6-19]()

### Move Generation and Validation

The `MovesGener` class is responsible for generating all possible legal moves for the current player based on their hand cards and the previous move.

```mermaid
flowchart TD
    get_legal["get_legal_card_play_actions()"] --> mg["Create MovesGener"]
    mg --> get_move_type["Identify rival move type"]
    
    get_move_type --> gen_moves["Generate possible moves"]
    gen_moves --> filter_moves["Filter valid moves"]
    
    filter_moves --> |"Rival move not 'pass'"| add_pass["Add 'pass' move"]
    filter_moves --> |"Not bomb/pass"| add_bombs["Add bomb moves"]
    
    add_pass --> sort_moves["Sort moves"]
    add_bombs --> sort_moves
    
    sort_moves --> return_moves["Return legal moves"]
```

Move types include:
- Singles, pairs, triples
- Sequences (straight, consecutive pairs)
- Combinations (3+1, 3+2, 4+2, etc.)
- Bombs (four of a kind or joker pair)

Sources: [douzero/env/game.py:177-263]()

## Game Flow and Environment Stepping

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Env"
    participant GameEnv as "GameEnv"
    participant DummyAgent as "DummyAgent"
    
    Agent->>Env: reset()
    Env->>GameEnv: reset()
    Env->>GameEnv: card_play_init(shuffled_cards)
    GameEnv->>Env: return
    Env->>Agent: return initial observation
    
    loop Until game over
        Agent->>Env: step(action)
        Env->>DummyAgent: set_action(action)
        Env->>GameEnv: step()
        GameEnv->>DummyAgent: act(infoset)
        DummyAgent->>GameEnv: return action
        GameEnv->>GameEnv: update game state
        GameEnv->>GameEnv: game_done()
        GameEnv->>Env: return
        
        alt Game over
            Env->>Env: _get_reward()
            Env->>Agent: return None, reward, True, {}
        else Game continues
            Env->>Env: get observation
            Env->>Agent: return obs, 0.0, False, {}
        end
    end
```

Sources: [douzero/env/env.py:50-95](), [douzero/env/game.py:103-136]()

## DummyAgent

The `DummyAgent` class serves as an intermediary between the `Env` wrapper and the `GameEnv` implementation, enabling a gym-like interface where external agents can make decisions while the game engine expects players to be "in" the game.

| Method | Description |
|--------|-------------|
| `__init__(position)` | Initializes the agent with a position identifier |
| `act(infoset)` | Returns the previously set action when called by GameEnv |
| `set_action(action)` | Sets the action to be returned during the next act call |

Sources: [douzero/env/env.py:161-186]()

## Reward Calculation

The `_get_reward` method in the `Env` class calculates rewards based on the specified objective:

| Objective | Win (Landlord) | Loss (Landlord) | Bomb Effect |
|-----------|----------------|-----------------|-------------|
| `wp` | +1 | -1 | None |
| `adp` | +2^bomb_num | -2^bomb_num | Exponential |
| `logadp` | +(bomb_num+1) | -(bomb_num+1) | Linear |

Sources: [douzero/env/env.py:97-118]()

## Usage Example

```python
from douzero.env.env import Env

# Create environment with win/loss reward
env = Env(objective='wp')

# Reset environment and get initial observation
obs = env.reset()

# Game loop
done = False
while not done:
    # Select action (typically from a policy)
    action = select_action(obs)
    
    # Take a step in the environment
    next_obs, reward, done, _ = env.step(action)
    
    # Update observation
    obs = next_obs
    
    if done:
        print(f"Game over, reward: {reward}")
```

---

# Page: API Reference: Models

# API Reference: Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/models.py](douzero/dmc/models.py)

</details>



## Purpose and Scope

This document provides detailed information about the neural network models used in DouZero for playing the Chinese card game DouDizhu. The models are implemented using PyTorch and are designed for different player positions in the game: Landlord, Landlord Up (Farmer), and Landlord Down (Farmer). For information about the training system that uses these models, see [API Reference: DMC](#6).

The models follow a value-based reinforcement learning approach, where each model estimates the value of taking different actions in a given game state.

## Model Architecture Overview

DouZero employs LSTM-based neural networks to handle the sequential nature of card games. There are two distinct model architectures:

1. **LandlordLstmModel**: Used for the Landlord player position
2. **FarmerLstmModel**: Used for both farmer positions (Landlord Up and Landlord Down)

Both models share a similar high-level architecture but differ in their input dimensions.

```mermaid
flowchart TB
    subgraph "Model Architecture"
        input["Input Features"]
        lstm["LSTM Layer"]
        concat["Concatenation"]
        dense["Dense Layers (5x)"]
        output["Output Layer (Value)"]
        
        input -->|"Sequential Features (z)"| lstm
        lstm --> concat
        input -->|"One-hot Features (x)"| concat
        concat --> dense
        dense --> output
    end
```

Sources: [douzero/dmc/models.py:11-79]()

## Model Classes

### LandlordLstmModel

The `LandlordLstmModel` is designed specifically for the Landlord player position.

```mermaid
classDiagram
    class LandlordLstmModel {
        +lstm: LSTM(162, 128)
        +dense1: Linear(373+128, 512)
        +dense2: Linear(512, 512)
        +dense3: Linear(512, 512)
        +dense4: Linear(512, 512)
        +dense5: Linear(512, 512)
        +dense6: Linear(512, 1)
        +forward(z, x, return_value, flags)
    }
```

**Key Features:**
- LSTM layer with input size 162 and hidden size 128
- Concatenates LSTM output with additional features (373 dimensions)
- Five dense layers with ReLU activation
- Final output layer that produces a scalar value

**Forward Method:**
- Takes sequential input `z` for the LSTM and static features `x`
- Returns either action values or selected actions based on the `return_value` flag
- Supports exploration via epsilon-greedy strategy when `flags.exp_epsilon > 0`

Sources: [douzero/dmc/models.py:11-44]()

### FarmerLstmModel

The `FarmerLstmModel` is used for both farmer positions (Landlord Up and Landlord Down).

```mermaid
classDiagram
    class FarmerLstmModel {
        +lstm: LSTM(162, 128)
        +dense1: Linear(484+128, 512)
        +dense2: Linear(512, 512)
        +dense3: Linear(512, 512)
        +dense4: Linear(512, 512)
        +dense5: Linear(512, 512)
        +dense6: Linear(512, 1)
        +forward(z, x, return_value, flags)
    }
```

**Key Features:**
- Structure similar to LandlordLstmModel
- Main difference is in the dimension of input features (484 vs 373)
- Same LSTM configuration, activation functions, and output structure

**Forward Method:**
- Identical behavior to LandlordLstmModel's forward method
- Returns value estimates or selected actions

Sources: [douzero/dmc/models.py:46-79]()

## Model Wrapper

The `Model` class serves as a wrapper for all three player position models, providing a unified interface to interact with them.

```mermaid
classDiagram
    class Model {
        +models: dict
        +__init__(device=0)
        +forward(position, z, x, training, flags)
        +share_memory()
        +eval()
        +parameters(position)
        +get_model(position)
        +get_models()
    }
    
    Model --> LandlordLstmModel: contains
    Model --> FarmerLstmModel: contains
```

**Key Features:**
- Creates and maintains instances of the model for each player position
- Handles device placement (CPU or specific GPU)
- Provides methods to access and manipulate the underlying models

**Methods:**
- `forward`: Routes the forward call to the appropriate position-specific model
- `share_memory`: Makes model parameters shareable between processes (for distributed training)
- `eval`: Sets all models to evaluation mode
- `parameters`: Returns parameters of a specific model for optimization
- `get_model`/`get_models`: Accessor methods for the underlying models

Sources: [douzero/dmc/models.py:87-121]()

## Input and Output Specifications

### Model Inputs

Both models take two types of inputs:

1. **Sequential features (`z`)**: 
   - Shape: `[batch_size, sequence_length, 162]`
   - Contains card play history information

2. **Static features (`x`)**:
   - For Landlord: Shape `[batch_size, 373]`
   - For Farmers: Shape `[batch_size, 484]`
   - Contains current hand cards and other game state information

### Model Outputs

The models can produce two types of outputs depending on the `return_value` parameter:

1. **Value mode** (`return_value=True`):
   - Returns a dictionary with key 'values'
   - Values shape: `[batch_size, 1]`
   - Used during training to estimate state-action values

2. **Action mode** (`return_value=False`):
   - Returns a dictionary with key 'action'
   - Action is a single integer representing the chosen action index
   - Uses epsilon-greedy exploration if specified in flags

Sources: [douzero/dmc/models.py:22-44](), [douzero/dmc/models.py:57-79]()

## Usage Examples

### Model Creation and Device Placement

```python
# Create models on default GPU (device 0)
model = Model(device=0)

# Create models on CPU
model = Model(device="cpu")

# Create models on specific GPU
model = Model(device=1)  # Uses CUDA device 1
```

### Forward Pass

```python
# For training (return values)
values_dict = model.forward(position="landlord", z=z_tensor, x=x_tensor, training=True)

# For action selection
action_dict = model.forward(position="landlord_up", z=z_tensor, x=x_tensor, training=False, flags=flags)
```

### Distributed Training

```python
# Make model parameters shareable between processes
model.share_memory()
```

### Accessing Models

```python
# Get a specific model
landlord_model = model.get_model("landlord")

# Get parameters for optimization
optimizer = torch.optim.Adam(model.parameters("landlord"), lr=0.001)
```

Sources: [douzero/dmc/models.py:92-121]()

## Model Dictionary for Evaluation

The codebase includes a `model_dict` that maps player positions to their respective model classes. This is used primarily in evaluation rather than training.

| Position | Model Class |
|----------|-------------|
| landlord | LandlordLstmModel |
| landlord_up | FarmerLstmModel |
| landlord_down | FarmerLstmModel |

Sources: [douzero/dmc/models.py:81-85]()

## Integration with System Architecture

```mermaid
flowchart TD
    subgraph "Training System"
        actor["Actor Processes"]
        learner["Learner Process"]
    end
    
    subgraph "Model Layer"
        wrapper["Model Wrapper"]
        landlord["LandlordLstmModel"]
        farmer1["FarmerLstmModel (Up)"]
        farmer2["FarmerLstmModel (Down)"]
        
        wrapper --> landlord
        wrapper --> farmer1
        wrapper --> farmer2
    end
    
    subgraph "Environment"
        env["Game Environment"]
    end
    
    actor -->|"Observations"| wrapper
    wrapper -->|"Actions"| actor
    learner -->|"Updates Parameters"| wrapper
    actor -->|"Interacts with"| env
    env -->|"Game States"| actor
```

Sources: [douzero/dmc/models.py:87-121]()

## Performance Considerations

- The models use shareable memory for efficient distributed training
- GPU acceleration is supported with configurable device selection
- The LSTM architecture is designed to capture sequential information from game history
- Model size is kept reasonable (mostly 512-unit hidden layers) for efficient inference

Sources: [douzero/dmc/models.py:92-107]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms for the DouZero project and provides guidelines for those interested in contributing to its development. For information about the DouZero system architecture and components, please refer to the [System Architecture](#3) page.

## License Information

### Apache License 2.0

DouZero is released under the Apache License 2.0, a permissive free software license that allows users to use, modify, and distribute the software under certain conditions.

```mermaid
flowchart TD
    A["Apache License 2.0"]
    B["User Rights"]
    C["User Obligations"]
    
    A --> B
    A --> C
    
    B1["Use the software freely"]
    B2["Modify the software"]
    B3["Distribute original or modified versions"]
    B4["Use for commercial purposes"]
    
    C1["Include original license"]
    C2["State changes to files"]
    C3["Include copyright notices"]
    C4["Include NOTICE file if present"]
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

The full text of the license can be found in the [LICENSE](LICENSE) file in the project repository.

Sources: [LICENSE:1-201](), [README.md:8-8]()

### Key License Provisions

Under the Apache License 2.0, you are permitted to:

- Use the software for any purpose
- Modify the source code
- Distribute the original or modified versions
- Use the software in commercial products

When distributing DouZero or derivative works, you must:

1. Include a copy of the Apache License 2.0
2. Clearly state any significant changes made to the files
3. Retain all copyright, patent, trademark, and attribution notices
4. Include any NOTICE file with attributions if present

Sources: [LICENSE:66-128]()

### Citing DouZero

If you use DouZero in academic research, please cite the following paper:

```
Zha, Daochen et al. "DouZero: Mastering DouDizhu with Self-Play Deep Reinforcement Learning." ICML (2021).
```

BibTeX format:

```bibtex
@InProceedings{pmlr-v139-zha21a,
  title = 	 {DouZero: Mastering DouDizhu with Self-Play Deep Reinforcement Learning},
  author =       {Zha, Daochen and Xie, Jingru and Ma, Wenye and Zhang, Sheng and Lian, Xiangru and Hu, Xia and Liu, Ji},
  booktitle = 	 {Proceedings of the 38th International Conference on Machine Learning},
  pages = 	 {12333--12344},
  year = 	 {2021},
  editor = 	 {Meila, Marina and Zhang, Tong},
  volume = 	 {139},
  series = 	 {Proceedings of Machine Learning Research},
  month = 	 {18--24 Jul},
  publisher =    {PMLR}
}
```

Sources: [README.md:44-65]()

## Contributing to DouZero

The DouZero project welcomes contributions from the community. This section outlines how you can contribute and the resources available to help you.

```mermaid
flowchart LR
    A["Ways to Contribute to DouZero"]
    B["Code Contributions"]
    C["Issue Reporting"]
    D["Documentation"]
    E["Community Support"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B1["Bug fixes"]
    B2["Feature enhancements"]
    B3["Performance improvements"]
    B4["Model improvements"]
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C1["Bug reports"]
    C2["Feature requests"]
    
    C --> C1
    C --> C2
    
    D1["Code documentation"]
    D2["Wiki contributions"]
    D3["Tutorials"]
    
    D --> D1
    D --> D2
    D --> D3
    
    E1["Answer questions"]
    E2["Share experiences"]
    
    E --> E1
    E --> E2
```

Sources: [README.md:29-37](), [README.md:211-213]()

### Getting Started with Contributions

To contribute to DouZero:

1. Fork the repository on GitHub
2. Clone your fork to your local machine
3. Create a new branch for your changes
4. Make your changes following the coding conventions
5. Test your changes
6. Submit a pull request with a clear description of the changes

For significant changes, it's recommended to discuss your ideas in the community channels before starting implementation.

### Coding Guidelines

When contributing code to DouZero, please adhere to the following guidelines:

- Follow the existing code style and structure
- Provide appropriate comments for new functionality
- Include tests for new features or bug fixes
- Update documentation to reflect your changes

### Issue Reporting

If you find a bug or have a feature request, please submit an issue on the GitHub repository with:

- A clear title and description
- Steps to reproduce the issue (for bugs)
- Expected and actual behavior (for bugs)
- Any relevant logs or screenshots
- Suggestions for implementation (for feature requests)

### Community Channels

DouZero has several community channels where you can discuss issues, ask questions, and interact with other contributors:

#### Slack
Join the discussions in the [DouZero Slack channel](https://join.slack.com/t/douzero/shared_invite/zt-rg3rygcw-ouxxDk5o4O0bPZ23vpdwxA).

#### QQ Groups
Several QQ groups are available for Chinese-speaking users:
- Group 1: 819204202
- Group 2: 954183174
- Group 3: 834954839
- Group 4: 211434658
- Group 5: 189203636

The password for all groups is: douzeroqqgroup

Sources: [README.md:29-37]()

## Community Projects and Extensions

The DouZero community has created several extensions and improvements to the original project. These can provide inspiration or starting points for your own contributions.

### Notable Community Projects

| Project | Description | Link |
|---------|-------------|------|
| DouZero ResNet | An improved version of DouZero using ResNet architecture | [GitHub Repository](https://github.com/Vincentzyx/Douzero_Resnet) |
| DouZero FullAuto | A fully automated version of DouZero | [GitHub Repository](https://github.com/Vincentzyx/DouZero_For_HLDDZ_FullAuto) |

### Development Tools and Resources

DouZero development leverages several key repositories and tools:

```mermaid
graph TD
    A["DouZero Development Resources"]
    B["Code Repositories"]
    C["Demo Systems"]
    D["Related Projects"]
    
    A --> B
    A --> C
    A --> D
    
    B1["DouZero Main Repository<br>github.com/kwai/DouZero"]
    B2["DouZero Colab<br>daochenzha/douzero-colab"]
    
    B --> B1
    B --> B2
    
    C1["Online Demo<br>douzero.org"]
    C2["RLCard Showdown<br>Local Demo System"]
    
    C --> C1
    C --> C2
    
    D1["RLCard Project"]
    D2["Awesome-Game-AI"]
    
    D --> D1
    D --> D2
```

Sources: [README.md:15-24](), [README.md:211-217]()

## Core Team and Acknowledgments

### Core Team Members

The following individuals are part of the core team responsible for developing DouZero:

- **Algorithm**: Daochen Zha, Jingru Xie, Wenye Ma, Sheng Zhang, Xiangru Lian, Xia Hu, Ji Liu
- **GUI Demo**: Songyi Huang
- **Community contributors**: Vincentzyx

### Acknowledgments

DouZero acknowledges the following projects and resources:

- The demo is largely based on [RLCard-Showdown](https://github.com/datamllab/rlcard-showdown)
- Code implementation is inspired by [TorchBeast](https://github.com/facebookresearch/torchbeast)

Sources: [README.md:210-217]()