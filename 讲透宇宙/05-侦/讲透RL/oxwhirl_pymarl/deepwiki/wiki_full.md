# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to PyMARL (Python Multi-Agent Reinforcement Learning), a framework developed by WhiRL (WhiteSon Research in Learning) for implementing and experimenting with deep multi-agent reinforcement learning algorithms. It covers the framework's purpose, architecture, key components, and their interactions at a high level. For installation instructions, see [Installation](#1.1), and for a quick start guide, see [Quick Start Guide](#1.2).

## What is PyMARL?

PyMARL is a PyTorch-based framework designed specifically for deep multi-agent reinforcement learning research. It provides implementations of several state-of-the-art algorithms and a standardized infrastructure for training, testing, and comparing these algorithms in multi-agent environments, primarily using the StarCraft Multi-Agent Challenge (SMAC).

```mermaid
graph TD
    subgraph "PyMARL Framework"
        A["WhiRL's Multi-Agent RL Framework"]
        B["MARL Algorithms"]
        C["StarCraft II Environment"]
        D["Configuration System"]
        E["Runner System"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end
    
    subgraph "Implemented Algorithms"
        B --> QMIX["QMIX: Monotonic Value Function Factorisation"]
        B --> COMA["COMA: Counterfactual Multi-Agent Policy Gradients"]
        B --> VDN["VDN: Value-Decomposition Networks"]
        B --> IQL["IQL: Independent Q-Learning"]
        B --> QTRAN["QTRAN: Learning to Factorize with Transformation"]
    end
```

Sources: [README.md:7-16]()

## System Architecture

PyMARL is designed with a modular architecture that separates algorithms, environments, configuration, and execution logic. This design allows for easy experimentation with different algorithm components and environments.

```mermaid
graph TD
    subgraph "Core Components"
        main["main.py: Entry Point"]
        config["Configuration System"]
        runners["Runner System"]
        controllers["Multi-Agent Controller (MAC)"]
        agents["Agents"]
        env["Environment Interface"]
        learners["Learners"]
        mixers["Mixers"]
    end
    
    main --> config
    config --> runners
    config --> env
    config --> controllers
    
    runners --> controllers
    runners --> env
    
    controllers --> agents
    
    learners --> agents
    learners --> mixers
    
    subgraph "Execution Flow"
        runners --> |"Reset/Step"| env
        env --> |"States/Rewards"| runners
        runners --> |"Get Actions"| controllers
        controllers --> |"Process State"| agents
        agents --> |"Return Actions"| controllers
        controllers --> |"Return Actions"| runners
        runners --> |"Store Experience"| replaybuffer["Replay Buffer"]
        runners --> |"Sample Batch"| learners
    end
```

Sources: [README.md:16-50]()

## Key Components

### Algorithms

PyMARL implements several multi-agent reinforcement learning algorithms, each with different approaches to coordination and value factorization:

| Algorithm | Description | Key Features |
|-----------|-------------|--------------|
| QMIX | Monotonic Value Function Factorisation | Uses a mixing network with monotonicity constraints |
| COMA | Counterfactual Multi-Agent Policy Gradients | Uses a counterfactual baseline for credit assignment |
| VDN | Value-Decomposition Networks | Simple summation of individual agent values |
| IQL | Independent Q-Learning | Agents learn independently without explicit coordination |
| QTRAN | Learning to Factorize with Transformation | Transforms joint action-value function for complex factorization |

Sources: [README.md:9-14]()

### Algorithm Components and Relationships

The algorithms share common components but differ in their approach to learning and coordination:

```mermaid
graph TD
    subgraph "Algorithm Components"
        Agents["Agent Networks"]
        Learners["Learning Modules"]
        Mixers["Mixing Networks"]
    end
    
    subgraph "Value-Based Methods"
        QMIX["qmix.py: QMIX"]
        VDN["vdn.py: VDN"]
        IQL["iql.py: IQL"]
        QTRAN["qtran.py: QTRAN"]
        
        QLearner["q_learner.py: Q-Learner"]
        QMIXMixer["mixers/qmix.py: QMIX Mixer"]
        VDNMixer["mixers/vdn.py: VDN Mixer"]
        QTRANMixer["mixers/qtran.py: QTRAN Transformer"]
    end
    
    subgraph "Policy Gradient Methods"
        COMA["coma.py: COMA"]
        COMALearner["coma_learner.py: COMA Learner"]
    end
    
    Learners --> QLearner
    Learners --> COMALearner
    Mixers --> QMIXMixer
    Mixers --> VDNMixer
    Mixers --> QTRANMixer
    
    QMIX --> QLearner
    QMIX --> QMIXMixer
    VDN --> QLearner
    VDN --> VDNMixer
    IQL --> QLearner
    QTRAN --> QLearner
    QTRAN --> QTRANMixer
    COMA --> COMALearner
```

Sources: [README.md:9-14]()

### Environment Integration

PyMARL primarily uses the StarCraft II environment through SMAC (StarCraft Multi-Agent Challenge), but its design allows for integration with other multi-agent environments.

### Configuration System

PyMARL uses a flexible YAML-based configuration system with separate files for algorithms and environments:

```mermaid
flowchart TD
    CMD["Command Line Arguments"]
    main["main.py"]
    configs["Configuration Files"]
    
    CMD --> main
    main --> configs
    
    subgraph "Configuration Structure"
        algConfigs["Algorithm Configs (src/config/algs/)"]
        envConfigs["Environment Configs (src/config/envs/)"]
        defaultConfig["default.yaml: Base Configuration"]
        
        configs --> algConfigs
        configs --> envConfigs
        configs --> defaultConfig
        
        algConfigs --> qmixConfig["qmix.yaml"]
        algConfigs --> vdnConfig["vdn.yaml"]
        algConfigs --> comaConfig["coma.yaml"]
        algConfigs --> iqlConfig["iql.yaml"]
        algConfigs --> qtranConfig["qtran.yaml"]
        
        envConfigs --> sc2Config["sc2.yaml"]
    end
```

Sources: [README.md:40-46]()

### Runner System and Execution Flow

The Runner system manages the training loop, including interactions between agents and the environment, data collection, and training:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant runner as "Runner"
    participant mac as "Multi-Agent Controller"
    participant agents as "Agents"
    participant env as "Environment"
    participant buffer as "Replay Buffer"
    participant learner as "Learner"
    
    main ->> runner: Initialize
    
    loop For each episode
        runner ->> env: Reset environment
        env ->> runner: Initial state
        
        loop Until episode ends
            runner ->> mac: get_actions(state)
            mac ->> agents: Process state
            agents ->> mac: Return actions/values
            mac ->> runner: Return actions
            runner ->> env: Step(actions)
            env ->> runner: next_state, rewards, done
            runner ->> buffer: Store experience
            
            alt Training step
                runner ->> buffer: Sample batch
                runner ->> learner: Train on batch
                learner ->> agents: Update parameters
            end
        end
    end
```

Sources: [README.md:35-39]()

## Features and Capabilities

### Model Management

PyMARL provides functionality for:
- Saving trained models at configurable intervals
- Loading models for continued training or evaluation
- Generating StarCraft II replays for visualization

Sources: [README.md:57-75]()

### Integration and Deployment

PyMARL supports:
- Docker containerization for reproducible environments
- Experiment management with Sacred
- Comprehensive logging and visualization options

Sources: [README.md:20-24](), [README.md:47-50]()

## Extending PyMARL

The modular design of PyMARL makes it straightforward to extend with new:
- Algorithms and algorithmic components
- Environment integrations
- Runners and execution modes

For detailed guidelines on extending PyMARL, see [Extending PyMARL](#7).

Sources: [README.md:79-80]()

## License

PyMARL is licensed under the Apache License v2.0.

Sources: [README.md:100-102](), [LICENSE:1-202]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [install_sc2.sh](install_sc2.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing PyMARL, a framework for deep multi-agent reinforcement learning developed by the WhiRL research lab. For information about running your first experiment after installation, see [Quick Start Guide](#1.2).

## Prerequisites

Before installing PyMARL, ensure your system meets the following requirements:

- Linux, macOS, or Windows with WSL (Windows Subsystem for Linux)
- Python 3.6+ (Python 3.7 recommended)
- CUDA-compatible GPU (recommended for faster training)
- Docker (recommended for consistent environment setup)
- Git

Note that some performance results may vary depending on the StarCraft II version. The results in the SMAC paper used SC2.4.6.2.69232, not SC2.4.10.

Sources: [README.md:1-4]()

## Installation Methods

PyMARL can be installed using either Docker (recommended) or a virtual environment.

```mermaid
flowchart TD
    A["Installation Methods"]
    A --> B["Docker (Recommended)"]
    A --> C["Virtual Environment\n(Not Recommended)"]
    
    B --> D["Docker Build"]
    B --> E["Install SC2"]
    B --> F["Run Container"]
    
    C --> G["Clone Repository"]
    C --> H["Install Dependencies"]
    C --> I["Install SC2"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [README.md:18-33]()

## Installation with Docker (Recommended)

Docker provides a consistent environment for running PyMARL experiments, isolating dependencies and ensuring reproducibility.

### Building the Docker Image

1. Clone the PyMARL repository:
   ```bash
   git clone https://github.com/oxwhirl/pymarl.git
   cd pymarl
   ```

2. Build the Docker image:
   ```bash
   cd docker
   bash build.sh
   ```

This creates a Docker image with all necessary dependencies including PyTorch, CUDA, and other required packages.

Sources: [README.md:20-24]()

## Setting up StarCraft II and SMAC

Regardless of your installation method, you need to set up StarCraft II and the SMAC maps:

```bash
bash install_sc2.sh
```

This script performs the following operations:

1. Creates a `3rdparty` directory in your PyMARL folder
2. Downloads and extracts StarCraft II into this directory
3. Sets the `SC2PATH` environment variable
4. Downloads and installs the SMAC maps into the StarCraft II Maps directory

```mermaid
flowchart TD
    A["install_sc2.sh Script"]
    A --> B["Create 3rdparty Directory"]
    A --> C["Set SC2PATH Environment Variable"]
    A --> D{"Is StarCraftII Installed?"}
    D -->|"No"| E["Download SC2.4.10.zip"]
    D -->|"Yes"| F["Skip Installation"]
    E --> G["Extract SC2.4.10.zip"]
    G --> H["Create Maps Directory"]
    F --> H
    H --> I["Download SMAC_Maps.zip"]
    I --> J["Extract Maps to SC2PATH/Maps"]
```

Sources: [install_sc2.sh:1-42]()

## Installation with Virtual Environment (Alternative)

While not recommended, you can install PyMARL using a virtual environment:

1. Clone the PyMARL repository:
   ```bash
   git clone https://github.com/oxwhirl/pymarl.git
   cd pymarl
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

The requirements.txt file installs the following key dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| PyTorch | 0.4.1   | Deep learning framework |
| pysc2   | 3.0.0   | StarCraft II Python API |
| sacred  | 0.7.2   | Experiment management |
| numpy   | 1.15.2  | Numerical computations |
| SMAC    | git     | StarCraft Multi-Agent Challenge |

Additionally, it installs supporting libraries for visualization, data handling, and more.

Sources: [README.md:33](), [requirements.txt:1-49]()

## Installation Architecture

The following diagram illustrates the complete installation architecture for PyMARL:

```mermaid
graph TD
    subgraph "Host System"
        A["install_sc2.sh"] --> B["Download StarCraft II"]
        A --> C["Install SMAC Maps"]
        
        D["docker/build.sh"] --> E["Build Docker Image"]
        
        F["run.sh"] --> G["Launch Container"]
    end
    
    subgraph "Docker Container"
        J["CUDA + Ubuntu"] --> K["System Dependencies"]
        K --> L["Python Environment"]
        L --> M["PyTorch"]
        L --> N["SMAC"]
        L --> O["Sacred"]
        
        P["/pymarl mount"] --> Q["PyMARL Code"]
        
        Q --> R["Training/Evaluation"]
        M --> R
        N --> R
        O --> R
    end
    
    G --> "Docker Container"
```

Sources: [README.md:18-33](), [install_sc2.sh:1-42]()

## Verifying Installation

To verify that PyMARL has been correctly installed, try running a simple experiment:

```bash
# If using Docker:
bash run.sh 0 python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z

# If using virtual environment:
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

This command runs the QMIX algorithm on the 2s3z map (2 Stalkers and 3 Zealots). If the installation is successful, you should see training output in your terminal and results stored in the `Results` folder.

Sources: [README.md:35-52]()

## Dependency Details

Here is a more detailed breakdown of the key dependencies in PyMARL:

```mermaid
graph TD
    subgraph "PyMARL Dependencies"
        A["PyTorch (0.4.1)"] --> B["Deep Learning Framework"]
        C["pysc2 (3.0.0)"] --> D["StarCraft II Python API"]
        E["SMAC (GitHub)"] --> F["StarCraft Multi-Agent Challenge"]
        G["Sacred (0.7.2)"] --> H["Experiment Management"]
        I["tensorboard-logger (0.1.0)"] --> J["Visualization"]
        K["numpy (1.15.2)"] --> L["Numerical Computation"]
    end
```

Sources: [requirements.txt:1-49]()

## Platform-Specific Notes

- **Windows**: PyMARL is primarily designed for Linux systems. Windows users should use WSL or Docker.
- **macOS**: Fully supported, but training may be slower without CUDA acceleration.
- **Linux**: Recommended platform for best performance.

Note that replays cannot be watched using the Linux version of StarCraft II. You'll need to use either the Mac or Windows version of the StarCraft II client.

Sources: [README.md:76]()

## Troubleshooting

If you encounter issues during installation:

1. **Docker Build Failures**: Ensure you have the latest Docker version and sufficient disk space.
2. **SC2 Installation Issues**: Check your internet connection and disk space. The SC2 download is approximately 1.5GB.
3. **Python Package Conflicts**: Use a clean virtual environment or Docker to avoid dependency conflicts.
4. **GPU Issues**: Verify that your CUDA installation is compatible with the installed PyTorch version.

For further support, raise an issue in the PyMARL GitHub repository.

Sources: [README.md:79-80]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/config/envs/sc2.yaml](src/config/envs/sc2.yaml)
- [src/main.py](src/main.py)

</details>



This guide provides step-by-step instructions for running your first experiment with PyMARL after installation. If you need installation instructions, please refer to [Installation](#1.1).

## Prerequisites

Before running experiments, ensure you have:

1. Completed the PyMARL installation
2. Set up StarCraft II and SMAC maps using the installation script

```bash
bash install_sc2.sh
```

## Basic Workflow

Below is the basic workflow for running experiments in PyMARL:

```mermaid
flowchart LR
    subgraph "Setup"
        A["Installation"] --> B["Configuration"]
    end
    subgraph "Execution"
        B --> C["Run Experiment"]
        C --> D["Monitor Results"]
    end
    subgraph "Analysis"
        D --> E["Evaluate Models"]
        E --> F["Generate Replays"]
    end
```

Sources: [README.md:35-54]()

## Running Your First Experiment

To run a basic experiment using the QMIX algorithm on the StarCraft II environment with the "2s3z" map (2 Stalkers and 3 Zealots):

```bash
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

If using Docker:

```bash
bash run.sh $GPU python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

Sources: [README.md:35-39](), [README.md:47-50]()

## Understanding Command-Line Parameters

The following diagram illustrates how command-line parameters relate to configuration files in PyMARL:

```mermaid
flowchart TD
    subgraph "Command Line"
        A["python3 src/main.py"] --> B["--config=qmix"]
        A --> C["--env-config=sc2"]
        A --> D["with env_args.map_name=2s3z"]
    end
    
    subgraph "Configuration Files"
        E["src/config/default.yaml"] --> H["Base Configuration"]
        B --> F["src/config/algs/qmix.yaml"] --> H
        C --> G["src/config/envs/sc2.yaml"] --> H
        D --> I["Override Parameters"] --> H
    end
    
    H --> J["Complete Configuration"]
    J --> K["Run Experiment"]
```

Sources: [src/main.py:38-88]()

## Experiment Results

All experiment results are stored in the `Results` folder. The structure is as follows:

```mermaid
flowchart TD
    subgraph "Results Directory"
        A["Results/"] --> B["sacred/"]
        A --> C["models/"] 
        A --> D["Tensorboard logs/"]
    end
    
    B --> E["Experiment_1/"]
    B --> F["Experiment_2/"]
    
    E --> G["config.json"]
    E --> H["cout.txt"]
    E --> I["metrics.json"]
```

Sources: [README.md:52]()

## Configuration Options

PyMARL uses a hierarchical configuration system:

1. **Default configuration**: Base settings in `src/config/default.yaml`
2. **Algorithm configuration**: Specific algorithm settings in `src/config/algs/*.yaml`
3. **Environment configuration**: Environment settings in `src/config/envs/*.yaml`
4. **Command-line overrides**: Parameters provided directly on the command line

Here are some common environment parameters you can override:

| Parameter | Description | Default | Example Usage |
|-----------|-------------|---------|--------------|
| env_args.map_name | SMAC map to use | "3m" | env_args.map_name=2s3z |
| env_args.difficulty | AI difficulty | "7" | env_args.difficulty=6 |
| env_args.reward_win | Reward for winning | 200 | env_args.reward_win=100 |
| env_args.reward_death_value | Reward for enemy deaths | 10 | env_args.reward_death_value=5 |

Sources: [src/config/envs/sc2.yaml:3-32]()

## Saving and Loading Models

### Saving Models

To save trained models, add `save_model=True` to your command:

```bash
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z save_model=True
```

Models are saved in the results directory under the folder called *models*.

### Loading Models

To load a previously trained model:

```bash
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=PATH_TO_MODEL
```

Replace `PATH_TO_MODEL` with the path to your saved model.

Sources: [README.md:58-64]()

## Watching StarCraft II Replays

To save a replay of your trained model:

```bash
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=PATH_TO_MODEL save_replay=True runner=episode
```

The replay is saved in the StarCraft II Replay directory. To watch the replay:

```bash
python -m pysc2.bin.play --norender --rgb_minimap_size 0 --replay NAME.SC2Replay
```

Sources: [README.md:66-76]()

## PyMARL System Components in Action

This diagram shows the main components that interact during experiment execution:

```mermaid
flowchart TD
    subgraph "PyMARL System Components"
        A["main.py"] --> B["run.py"]
        
        B --> C["Runner"]
        B --> D["Learner"]
        
        C --> E["Environment"]
        C --> F["Multi-Agent Controller"]
        
        F --> G["Agent 1"]
        F --> H["Agent 2"]
        F --> I["Agent N"]
        
        D --> J["Algorithm"] 
        J --> K["Mixer (e.g. QMixMixer)"]
        
        G --> F
        H --> F
        I --> F
        
        F --> C
        E --> C
        C --> D
    end
```

Sources: [src/main.py:26-35]()

## Experiment Execution Flow

This sequence diagram shows the execution flow of a PyMARL experiment:

```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "main.py"
    participant R as "Runner"
    participant MAC as "Multi-Agent Controller"
    participant E as "Environment"
    participant L as "Learner"
    
    U->>M: Run experiment command
    M->>M: Parse configuration
    M->>R: Initialize runner
    
    loop For t_max timesteps
        R->>E: Reset environment
        E->>R: Initial state
        
        loop Until episode ends
            R->>MAC: Select actions(state)
            MAC->>MAC: Process observations
            MAC->>R: Return actions
            R->>E: Execute actions
            E->>R: Next state, rewards, done
            R->>R: Store experience
            
            alt Training step
                R->>L: Train on batch
                L->>L: Update networks
            end
        end
        
        alt Test interval reached
            R->>R: Evaluate policy
        end
    end
    
    R->>M: Complete experiment
    M->>U: Save results
```

Sources: [src/main.py:26-35]()

## Next Steps

After running your first experiment, you might want to:

1. Learn more about [Configuration System](#2) to customize your experiments
2. Understand [Environment Configuration](#2.1) for StarCraft II
3. Explore different [Algorithms](#3) available in PyMARL
4. Learn about [Running Experiments](#5) in detail

Remember that all experiment results, including models and logs, are saved in the `Results` folder for later analysis.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/default.yaml](src/config/default.yaml)

</details>



The PyMARL Configuration System provides a flexible, structured method for defining and customizing experiment parameters. This system allows users to control all aspects of their multi-agent reinforcement learning experiments without modifying code directly. For specific details about configuring environments, see [Environment Configuration](#2.1). For algorithm-specific configuration details, see [Algorithm Configuration](#2.2).

## Overview

The configuration system in PyMARL organizes settings hierarchically through YAML files. It follows a layered approach that combines default settings with specialized configuration files and command-line overrides.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["main.py"]
    B -->|"Parse Arguments"| C["Load Configurations"]
    C -->|"--env-config"| D["Environment Config"]
    C -->|"--config"| E["Algorithm Config"]
    
    subgraph "Environment Configs"
        D --> SC2["sc2.yaml"]
        D --> SC2Beta["sc2_beta.yaml"]
    end
    
    subgraph "Algorithm Configs"
        E --> QMIX["qmix.yaml"]
        E --> VDN["vdn.yaml"]
        E --> COMA["coma.yaml"]
        E --> IQL["iql.yaml"]
        E --> QTRAN["qtran.yaml"]
    end
    
    F["default.yaml"] --> G["Base Configuration"]
    SC2 --> G
    SC2Beta --> G
    QMIX --> G
    VDN --> G
    COMA --> G
    IQL --> G
    QTRAN --> G
    
    G --> H["Complete Configuration"]
    H --> I["Sacred Experiment"]
```

Sources: [src/config/default.yaml]()

## Default Configuration

The default configuration file (`default.yaml`) serves as the foundation for all experiments and contains baseline settings across several categories:

### PyMARL Options

These settings control the basic behavior of the PyMARL framework:

```
runner: "episode"            # Runner type
mac: "basic_mac"             # Multi-agent controller
env: "sc2"                   # Default environment
batch_size_run: 1            # Parallel environment count
test_nepisode: 20            # Test episode count
test_interval: 2000          # Testing frequency
```

### Logging Options

These settings define how experiment results are saved and monitored:

```
use_tensorboard: False       # TensorBoard integration
save_model: False            # Model checkpointing
save_model_interval: 2000000 # Checkpoint frequency
checkpoint_path: ""          # Load model from path
local_results_path: "results" # Results storage location
```

### RL Hyperparameters

These settings control the learning algorithm behavior:

```
gamma: 0.99                  # Discount factor
batch_size: 32               # Training batch size
buffer_size: 32              # Replay buffer capacity
lr: 0.0005                   # Learning rate for agents
critic_lr: 0.0005            # Learning rate for critics
grad_norm_clip: 10           # Gradient clipping threshold
```

### Agent Parameters

These settings define the agent architecture and inputs:

```
agent: "rnn"                 # Agent network architecture
rnn_hidden_dim: 64           # RNN hidden dimension
obs_agent_id: True           # Include agent ID in observations
obs_last_action: True        # Include last action in observations
```

Sources: [src/config/default.yaml:3-47]()

## Configuration Mapping to Code

The configuration parameters directly influence which code components are used in an experiment. The following diagram illustrates how key configuration values map to code entities:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        Runner["runner: 'episode'"]
        MAC["mac: 'basic_mac'"]
        Env["env: 'sc2'"]
        Agent["agent: 'rnn'"]
        UseReplayBuffer["buffer_size: 32"]
    end
    
    subgraph "Code Components"
        RunnerClass["EpisodeRunner class"]
        MACClass["BasicMAC class"]
        EnvClass["SC2Env class"]
        AgentClass["RNNAgent class"]
        ReplayBuffer["ReplayBuffer class"]
    end
    
    Runner --> RunnerClass
    MAC --> MACClass
    Env --> EnvClass
    Agent --> AgentClass
    UseReplayBuffer --> ReplayBuffer
```

Sources: [src/config/default.yaml:4-7](), [src/config/default.yaml:40-41]()

## Configuration Loading Sequence

When launching PyMARL, the configuration system follows this sequence:

1. Parse command-line arguments
2. Load `default.yaml` as the base configuration
3. Load environment-specific configuration (e.g., `sc2.yaml`) based on `--env-config`
4. Load algorithm-specific configuration (e.g., `qmix.yaml`) based on `--config`
5. Merge configurations with later ones overriding earlier ones
6. Apply any direct command-line overrides
7. Initialize Sacred experiment with the complete configuration

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Default as "default.yaml"
    participant EnvConfig as "Environment Config"
    participant AlgConfig as "Algorithm Config"
    participant Sacred as "Sacred Experiment"
    
    User->>Main: Run with args
    Main->>Default: Load base config
    Main->>EnvConfig: Load based on --env-config
    Main->>AlgConfig: Load based on --config
    Main->>Main: Merge configurations
    Main->>Main: Apply command-line overrides
    Main->>Sacred: Initialize with config
    Sacred->>User: Run experiment
```

Sources: [src/config/default.yaml]()

## Command-Line Usage

The configuration system can be controlled via command-line arguments:

```
python src/main.py --config=qmix --env-config=sc2 with env_args.map_name=3m
```

Key command-line parameters:

- `--config`: Specifies which algorithm configuration to use
- `--env-config`: Specifies which environment configuration to use
- `with key=value`: Directly override specific configuration settings
- `--checkpoint_path`: Load a saved model (for evaluation or continued training)
- `--save_replay`: Save StarCraft II replays (with loaded checkpoint)

Sources: [src/config/default.yaml:21-27]()

## Configuration Categories

The full configuration is divided into logical sections:

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| PyMARL Options | Core framework settings | runner, mac, env, batch_size_run |
| Logging Options | Results and model saving | use_tensorboard, save_model, checkpoint_path |
| RL Hyperparameters | Learning algorithm parameters | gamma, batch_size, lr, grad_norm_clip |
| Agent Parameters | Agent architecture and inputs | agent, rnn_hidden_dim, obs_agent_id |
| Experiment Parameters | Experiment identification | repeat_id, label |
| Environment Arguments | Environment-specific settings | env_args.map_name, env_args.seed |

Sources: [src/config/default.yaml:3-47]()

## Sacred Integration

PyMARL uses Sacred for experiment management, which provides:

1. Automatic logging of all configuration parameters
2. Metrics tracking and result storage
3. Experiment organization and reproducibility

The configuration system directly feeds into Sacred's experiment infrastructure, ensuring all parameters are properly tracked and available for analysis.

Sources: [src/config/default.yaml:45-47]()

## Extending the Configuration System

To add custom parameters:

1. For global defaults: Modify `default.yaml`
2. For environment-specific settings: Create/modify environment config files
3. For algorithm-specific settings: Create/modify algorithm config files
4. For temporary changes: Use command-line overrides

When adding new components that require configuration, follow the existing pattern of reading values from the configuration dictionary provided by Sacred.

Sources: [src/config/default.yaml]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/envs/sc2.yaml](src/config/envs/sc2.yaml)
- [src/config/envs/sc2_beta.yaml](src/config/envs/sc2_beta.yaml)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope

This document details the environment configuration system within PyMARL, focusing specifically on how to configure the reinforcement learning environments used by the framework. We explain the environment configuration files, their parameters, and how they integrate with the larger configuration system. For information about algorithm configuration, please see [Algorithm Configuration](#2.2).

## Environment Configuration in PyMARL

The environment configuration in PyMARL specifies how the multi-agent environment behaves during training and testing. It primarily focuses on the StarCraft II (SC2) environment, which is the main testbed for the algorithms implemented in this framework.

```mermaid
flowchart TD
    subgraph "PyMARL Configuration System"
        CLArgs["Command Line Arguments"] --> |"--env-config"| EnvLoader["_get_config() function"]
        EnvLoader --> |"Loads YAML file"| EnvConfig["Environment Config YAML"]
        EnvConfig --> |"recursive_dict_update()"| FinalConfig["Final Configuration"]
        DefConfig["default.yaml"] --> FinalConfig
        AlgConfig["Algorithm Config YAML"] --> FinalConfig
    end
    
    subgraph "Environment Configurations"
        EnvConfig --> SC2["sc2.yaml \n- SC2 settings\n- observation parameters\n- reward structure\n- test parameters"]
        EnvConfig --> SC2Beta["sc2_beta.yaml \n- Alternative SC2 settings"]
    end
    
    FinalConfig --> Runner["Experiment Runner"]
    Runner --> Environment["SC2 Environment"]
```

Sources: [src/main.py:38-52](), [src/main.py:83-88]()

## Configuration Loading Process

Environment configuration files are loaded from the `src/config/envs/` directory. The process begins when you run PyMARL with a specific environment configuration flag:

```
python src/main.py --env-config=sc2
```

This command instructs PyMARL to load the `sc2.yaml` configuration file. The loading process follows these steps:

1. The `_get_config()` function extracts the environment configuration name from command line arguments
2. The corresponding YAML file is loaded from the `src/config/envs/` directory
3. The environment configuration is merged with the default configuration and algorithm configuration using `recursive_dict_update()`
4. The final configuration is passed to the runner

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant Config as Configuration System
    participant Runner as Runner System
    
    User->>Main: "python src/main.py --env-config=sc2"
    Main->>Config: "_get_config(params, '--env-config', 'envs')"
    Config->>Config: "Load sc2.yaml"
    Config->>Main: "Return environment config dictionary"
    Main->>Config: "recursive_dict_update(default_config, env_config)"
    Main->>Config: "recursive_dict_update(combined_config, alg_config)"
    Main->>Runner: "Pass final config to run()"
    Runner->>Runner: "Configure environment based on env_args"
```

Sources: [src/main.py:38-52](), [src/main.py:83-88]()

## StarCraft II Environment Configuration

The most commonly used environment in PyMARL is StarCraft II. The framework provides a default configuration in `sc2.yaml` which contains the following categories of settings:

### Basic Environment Settings

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env` | Environment type | `sc2` |
| `map_name` | SC2 map to use | `"3m"` |
| `difficulty` | AI difficulty level | `"7"` |
| `game_version` | SC2 game version | `null` |
| `continuing_episode` | Whether episodes continue after timeout | `False` |
| `move_amount` | Movement distance per step | `2` |
| `step_mul` | Game steps per agent step | `8` |
| `seed` | Random seed | `null` |
| `debug` | Enable debug mode | `False` |

### Observation Settings

These parameters control what information is available to the agents:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `obs_all_health` | Observe all units' health | `True` |
| `obs_own_health` | Observe own health | `True` |
| `obs_last_action` | Include last action in observation | `False` |
| `obs_pathing_grid` | Include pathing grid in observation | `False` |
| `obs_terrain_height` | Include terrain height in observation | `False` |
| `obs_instead_of_state` | Use observations instead of state | `False` |
| `obs_timestep_number` | Include timestep in observation | `False` |
| `state_last_action` | Include last actions in state | `True` |
| `state_timestep_number` | Include timestep in state | `False` |

### Reward Settings

These parameters define the reward structure for the agents:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `reward_death_value` | Reward for enemy unit killed | `10` |
| `reward_defeat` | Reward for losing the game | `0` |
| `reward_win` | Reward for winning the game | `200` |
| `reward_scale` | Enable reward scaling | `True` |
| `reward_scale_rate` | Reward scaling factor | `20` |
| `reward_negative_scale` | Scaling for negative rewards | `0.5` |
| `reward_only_positive` | Use only positive rewards | `True` |
| `reward_sparse` | Sparse rewards (only win/loss) | `False` |

### Testing and Logging Settings

These settings control the testing and logging behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `test_greedy` | Use greedy action selection during test | `True` |
| `test_nepisode` | Number of test episodes | `32` |
| `test_interval` | Test frequency (timesteps) | `10000` |
| `log_interval` | Logging frequency (timesteps) | `10000` |
| `runner_log_interval` | Runner logging frequency | `10000` |
| `learner_log_interval` | Learner logging frequency | `10000` |
| `t_max` | Maximum timesteps | `2050000` |

### Replay Settings

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `replay_dir` | Directory to save replays | `""` |
| `replay_prefix` | Prefix for replay files | `""` |

Sources: [src/config/envs/sc2.yaml:1-41]()

## Alternative Environment Configurations

PyMARL also includes `sc2_beta.yaml`, which provides alternative settings for the SC2 environment. The main differences include:

- Higher values for `t_max` (10050000 vs 2050000)
- Different logging intervals (20000 vs 10000)
- Different number of test episodes (24 vs 32)

This configuration can be used with:

```
python src/main.py --env-config=sc2_beta
```

Sources: [src/config/envs/sc2_beta.yaml:1-40]()

## Customizing Environment Configuration

To create a custom environment configuration:

1. Create a new YAML file in the `src/config/envs/` directory (e.g., `my_custom_env.yaml`)
2. Define your environment parameters
3. Run PyMARL with your custom configuration: `python src/main.py --env-config=my_custom_env`

### Example: Creating a Custom SC2 Map Configuration

```yaml
env: sc2

env_args:
  map_name: "8m"  # 8 Marines map
  difficulty: "6"  # Slightly easier difficulty
  reward_win: 300  # Higher reward for winning
  reward_death_value: 15  # Higher reward for killing units
  obs_pathing_grid: True  # Include pathing information
  
# Test with more episodes
test_nepisode: 50
# Run longer
t_max: 5000000
```

## Configuration Inheritance

All environment configurations inherit from the default configuration (`default.yaml`) and can override specific parameters. The merging of configurations is performed using the `recursive_dict_update()` function, which ensures that nested dictionaries are properly merged.

```mermaid
flowchart TB
    subgraph "Configuration Inheritance"
        Default["default.yaml"]
        SC2["sc2.yaml"]
        SC2Beta["sc2_beta.yaml"]
        Custom["custom_env.yaml"]
        
        Default --> SC2
        Default --> SC2Beta
        Default --> Custom
        
        SC2 --> |"--env-config=sc2"| Final["Final Configuration"]
        SC2Beta --> |"--env-config=sc2_beta"| Final
        Custom --> |"--env-config=custom_env"| Final
        
        AlgConfig["Algorithm Config"] --> Final
    end
```

Sources: [src/main.py:55-61](), [src/main.py:83-88]()

## Relationship with Algorithm Configuration

Environment configuration works alongside algorithm configuration to define the full experimental setup. While environment configuration controls the environment behavior, algorithm configuration defines the learning algorithm parameters.

Both configurations are loaded separately and then merged with the default configuration:

```python
env_config = _get_config(params, "--env-config", "envs")
alg_config = _get_config(params, "--config", "algs")
config_dict = recursive_dict_update(config_dict, env_config)
config_dict = recursive_dict_update(config_dict, alg_config)
```

This allows for a flexible combination of different environments and algorithms.

Sources: [src/main.py:83-88]()

---

# Page: Algorithm Configuration

# Algorithm Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/iql.yaml](src/config/algs/iql.yaml)
- [src/config/algs/qmix.yaml](src/config/algs/qmix.yaml)
- [src/config/algs/vdn.yaml](src/config/algs/vdn.yaml)

</details>



This document explains how to configure multi-agent reinforcement learning algorithms in PyMARL. It covers common parameters across algorithms and algorithm-specific configuration options. For information about environment configuration, see [Environment Configuration](#2.1).

## Overview of Algorithm Configuration System

PyMARL uses YAML files to configure different algorithms. These configuration files specify parameters for exploration strategies, learning methods, network architectures, and buffer management. The algorithm configuration files are located in the `src/config/algs/` directory.

```mermaid
graph TD
    subgraph "Configuration System"
        MainConfig["main.py"]
        DefaultConfig["default.yaml"]
        AlgConfig["Algorithm Configs<br>(src/config/algs/)"]
        EnvConfig["Environment Configs<br>(src/config/envs/)"]
        
        MainConfig -->|"Loads"| DefaultConfig
        MainConfig -->|"Loads"| AlgConfig
        MainConfig -->|"Loads"| EnvConfig
        
        AlgConfig --> QMIX["qmix.yaml"]
        AlgConfig --> VDN["vdn.yaml"]
        AlgConfig --> COMA["coma.yaml"]
        AlgConfig --> IQL["iql.yaml"]
        AlgConfig --> QTRAN["qtran.yaml"]
    end
    
    subgraph "Application Code"
        Runner["Runner System"]
        ActionSelector["Action Selectors"]
        Learner["Learners"]
        Mixer["Mixers"]
        
        Runner -->|"Uses"| ActionSelector
        Runner -->|"Uses"| Learner
        Learner -->|"Uses"| Mixer
    end
    
    QMIX -->|"Configures"| ActionSelector
    QMIX -->|"Configures"| Learner
    QMIX -->|"Configures"| Mixer
    VDN -->|"Configures"| ActionSelector
    VDN -->|"Configures"| Learner
    VDN -->|"Configures"| Mixer
    IQL -->|"Configures"| ActionSelector
    IQL -->|"Configures"| Learner
```

Sources: [src/config/algs/qmix.yaml](), [src/config/algs/vdn.yaml](), [src/config/algs/iql.yaml]()

## Common Parameters Across Algorithms

PyMARL algorithms share many common parameters that control various aspects of learning and execution. This section details these parameters and their effects.

### Action Selection Parameters

```mermaid
graph LR
    subgraph "Action Selection Configuration"
        ActionSelector["action_selector"]
        EpsilonStart["epsilon_start"]
        EpsilonFinish["epsilon_finish"]
        EpsilonAnnealTime["epsilon_anneal_time"]
    end
    
    subgraph "Code Implementation"
        EpsilonGreedy["EpsilonGreedyActionSelector"]
        Multinomial["MultinomialActionSelector"]
    end
    
    ActionSelector -->|"epsilon_greedy"| EpsilonGreedy
    ActionSelector -->|"multinomial"| Multinomial
    EpsilonStart --> EpsilonGreedy
    EpsilonFinish --> EpsilonGreedy
    EpsilonAnnealTime --> EpsilonGreedy
```

Sources: [src/config/algs/qmix.yaml:3-7](), [src/config/algs/vdn.yaml:3-7](), [src/config/algs/iql.yaml:3-7]()

- `action_selector`: Specifies the strategy for selecting actions during training and execution
  - `"epsilon_greedy"`: Select highest-valued action with probability 1-ε, random action with probability ε
  - `"multinomial"`: Sample actions from a probability distribution (used by COMA)

- `epsilon_start`: Initial value of epsilon (typically 1.0 for maximum exploration)
- `epsilon_finish`: Final value of epsilon after annealing (typically 0.05 for minimal exploration)
- `epsilon_anneal_time`: Number of timesteps over which to decrease epsilon from start to finish value

### Runner Configuration

- `runner`: Specifies how episodes are executed
  - `"episode"`: Run complete episodes sequentially
  - `"parallel"`: Run multiple environments in parallel

Sources: [src/config/algs/qmix.yaml:9](), [src/config/algs/vdn.yaml:9](), [src/config/algs/iql.yaml:9]()

### Replay Buffer Configuration

- `buffer_size`: Size of the experience replay buffer, which stores transitions for off-policy learning

Sources: [src/config/algs/qmix.yaml:11](), [src/config/algs/vdn.yaml:11](), [src/config/algs/iql.yaml:11]()

### Learning Parameters

- `target_update_interval`: Number of episodes between target network updates
- `agent_output_type`: Type of output produced by the agent network
  - `"q"`: Q-values for each action (used by QMIX, VDN, IQL, QTRAN)
  - `"pi"`: Policy distribution over actions (used by COMA)
  
- `learner`: Specifies the learning algorithm
  - `"q_learner"`: Standard Q-learning (used by QMIX, VDN, IQL)
  - `"coma_learner"`: Counterfactual multi-agent learner
  - `"qtran_learner"`: QTRAN learner

- `double_q`: Whether to use double Q-learning to reduce overestimation bias

Sources: [src/config/algs/qmix.yaml:14-19](), [src/config/algs/vdn.yaml:14-19](), [src/config/algs/iql.yaml:14-19]()

### Mixing Network Configuration

- `mixer`: Specifies the mixing network for value factorization
  - `"qmix"`: QMIX mixing network with monotonicity constraints
  - `"vdn"`: VDN mixer (simple summation of agent values)
  - Empty or omitted: No mixing (for independent learning in IQL)

Sources: [src/config/algs/qmix.yaml:20](), [src/config/algs/vdn.yaml:20](), [src/config/algs/iql.yaml:20]()

## Algorithm-Specific Parameters

### QMIX-Specific Parameters

QMIX uses a hypernetwork-based mixing network with monotonicity constraints:

- `mixing_embed_dim`: Dimension of the mixing network embedding (default: 32)
- `hypernet_layers`: Number of layers in the hypernetwork (default: 2)
- `hypernet_embed`: Dimension of the hypernetwork embedding (default: 64)

Sources: [src/config/algs/qmix.yaml:21-23]()

## Parameter Mapping to Code Components

```mermaid
graph TD
    subgraph "Algorithm Configuration Parameters"
        AS["action_selector"]
        ES["epsilon_start"]
        EF["epsilon_finish"]
        EAT["epsilon_anneal_time"]
        R["runner"]
        BS["buffer_size"]
        TUI["target_update_interval"]
        AOT["agent_output_type"]
        L["learner"]
        DQ["double_q"]
        M["mixer"]
        MED["mixing_embed_dim"]
        HL["hypernet_layers"]
        HE["hypernet_embed"]
    end
    
    subgraph "PyMARL Components"
        ActionSelectors["src/components/action_selectors.py"]
        Runners["src/runners/"]
        ReplayBuffer["src/components/episode_buffer.py"]
        Learners["src/learners/"]
        Mixers["src/modules/mixers/"]
        Controller["src/controllers/basic_controller.py"]
    end
    
    AS --> ActionSelectors
    ES --> ActionSelectors
    EF --> ActionSelectors
    EAT --> ActionSelectors
    
    R --> Runners
    
    BS --> ReplayBuffer
    
    AOT --> Controller
    TUI --> Learners
    L --> Learners
    DQ --> Learners
    
    M --> Mixers
    MED --> Mixers
    HL --> Mixers
    HE --> Mixers
```

Sources: [src/config/algs/qmix.yaml](), [src/config/algs/vdn.yaml](), [src/config/algs/iql.yaml]()

## Algorithm Configuration Comparison

The following table compares the configurations of three algorithms implemented in PyMARL:

| Parameter | QMIX | VDN | IQL |
|-----------|------|-----|-----|
| action_selector | epsilon_greedy | epsilon_greedy | epsilon_greedy |
| epsilon_start | 1.0 | 1.0 | 1.0 |
| epsilon_finish | 0.05 | 0.05 | 0.05 |
| epsilon_anneal_time | 50000 | 50000 | 50000 |
| runner | episode | episode | episode |
| buffer_size | 5000 | 5000 | 5000 |
| target_update_interval | 200 | 200 | 200 |
| agent_output_type | q | q | q |
| learner | q_learner | q_learner | q_learner |
| double_q | True | True | True |
| mixer | qmix | vdn | None |
| mixing_embed_dim | 32 | N/A | N/A |
| hypernet_layers | 2 | N/A | N/A |
| hypernet_embed | 64 | N/A | N/A |

Sources: [src/config/algs/qmix.yaml](), [src/config/algs/vdn.yaml](), [src/config/algs/iql.yaml]()

## Customizing Algorithm Configurations

To customize an algorithm's configuration, you can:

1. Modify existing YAML files in `src/config/algs/`
2. Create a new YAML file with custom parameters

When running an experiment, specify the algorithm configuration using the `--config` command-line argument:

```bash
python3 src/main.py --config=qmix --env-config=sc2
```

To create a custom configuration based on an existing one, create a new YAML file in `src/config/algs/` directory that includes only the parameters you want to change from the default configuration.

## Parameter Impact on Training

Understanding how different parameters affect training can help you customize configurations for specific tasks:

### Exploration Parameters

- Higher `epsilon_start` and slower `epsilon_anneal_time` increase exploration, which helps in complex environments but may slow initial learning
- Lower `epsilon_finish` maintains some exploration throughout training, helping prevent premature convergence to suboptimal policies

### Replay Buffer

- Larger `buffer_size` allows more diverse experience sampling, improving stability but requiring more memory
- Smaller buffers focus learning on more recent experiences, which can be beneficial in non-stationary environments

### Target Network Updates

- More frequent updates (lower `target_update_interval`) can speed up learning but may cause instability
- Less frequent updates provide more stable training but may slow down convergence

### Mixer Selection

- `qmix` provides the most expressive value factorization but is more complex
- `vdn` is simpler but more restrictive in the joint action-values it can represent
- No mixer (IQL) allows fully independent learning but may struggle in tasks requiring coordination

Sources: [src/config/algs/qmix.yaml](), [src/config/algs/vdn.yaml](), [src/config/algs/iql.yaml]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose and Scope

This document provides a technical overview of the multi-agent reinforcement learning (MARL) algorithms implemented in the PyMARL framework. It covers the fundamental approaches, architectures, and implementation details of each algorithm, as well as their relationships with other components of the framework. For detailed configuration information on specific algorithms, see [Algorithm Configuration](#2.2).

## Algorithm Overview

PyMARL implements several state-of-the-art cooperative multi-agent reinforcement learning algorithms, each with distinct approaches to training decentralized policies. The framework is designed to facilitate research and experimentation in MARL, with a focus on algorithms that enable decentralized execution while potentially leveraging centralized training.

```mermaid
graph TD
    subgraph "PyMARL Algorithm Classification"
        A["Multi-Agent Reinforcement<br>Learning Algorithms"]
        
        A --> B["Value-Based Methods"]
        A --> C["Policy Gradient Methods"]
        
        B --> D["Independent Learning<br>(IQL)"]
        B --> E["Value Factorization"]
        
        E --> F["Simple Summation<br>(VDN)"]
        E --> G["Monotonic Factorization<br>(QMIX)"]
        E --> H["Transformation-Based<br>(QTRAN)"]
        
        C --> I["Counterfactual Baselines<br>(COMA)"]
    end
```

Sources: [README.md:9-14]()

## Key Characteristics and Implementation

Each algorithm in PyMARL has distinct characteristics regarding how agent policies are trained and how value functions are decomposed or combined:

| Algorithm | Learning Approach | Training | Execution | Key Feature | Learner |
|-----------|-------------------|----------|-----------|-------------|---------|
| QMIX | Value-based | Centralized | Decentralized | Monotonic value function mixing | QLearner |
| VDN | Value-based | Centralized | Decentralized | Simple summation of agent values | QLearner |
| COMA | Policy gradient | Centralized | Decentralized | Counterfactual advantage functions | COMALearner |
| IQL | Value-based | Decentralized | Decentralized | Independent agent learning | QLearner |
| QTRAN | Value-based | Centralized | Decentralized | Transformation-based factorization | QTranLearner |

Sources: [src/learners/__init__.py:1-9](), [README.md:9-14]()

## Algorithm Architecture and Implementation Structure

The algorithms in PyMARL are implemented through a modular architecture that separates core algorithm logic, learning mechanisms, and agent execution.

```mermaid
graph TD
    subgraph "Code Structure"
        CONFIG["config/algs/*.yaml"] --> AGENT["Agent Classes"]
        CONFIG --> LEARNER["Learner Classes"]
        CONFIG --> MIXER["Mixer Classes"]
        
        AGENT --> CONTROLLER["Multi-Agent Controller<br>(MAC)"]
        LEARNER --> CONTROLLER
        MIXER --> LEARNER
        
        CONTROLLER --> RUNNER["Runner"]
    end
    
    subgraph "Implementation Components"
        REGISTRY["Algorithm Registry<br>src/components/registry.py"] --> ALG["Algorithm Selection"]
        QLEARNER["QLearner<br>src/learners/q_learner.py"] --> ALG
        COMALEARNER["COMALearner<br>src/learners/coma_learner.py"] --> ALG
        QTRANLEARNER["QTranLearner<br>src/learners/qtran_learner.py"] --> ALG
    end
```

Sources: [src/learners/__init__.py:1-9]()

### Learner Registration System

Algorithms are dynamically loaded through the registry pattern, allowing for flexible configuration and extension:

```mermaid
graph LR
    subgraph "Learner Registration"
        INIT["__init__.py"] --> REGISTRY["REGISTRY Dictionary"]
        REGISTRY --> Q["q_learner"]
        REGISTRY --> COMA["coma_learner"]
        REGISTRY --> QTRAN["qtran_learner"]
        
        Q --> QCLASS["QLearner Class"]
        COMA --> COMACLASS["COMALearner Class"]
        QTRAN --> QTRANCLASS["QTranLearner Class"]
    end
```

Sources: [src/learners/__init__.py:1-9]()

## Detailed Algorithm Descriptions

### QMIX

QMIX is a value-based method that uses a mixing network with monotonicity constraints to combine individual agent Q-values into a system-level Q-value, allowing for more complex value functions than simple summation.

Key characteristics:
- Implements centralized training with decentralized execution
- Uses a mixing network that enforces monotonicity constraints
- Maintains Individual agent Q-networks
- Allows for representation of complex joint action-values

QMIX ensures that the maximization of the joint action-value corresponds to each agent maximizing its individual action-value, enabling decentralized execution.

### VDN (Value Decomposition Networks)

VDN is a simpler value factorization approach that assumes the joint action-value function can be decomposed into a sum of individual agent value functions.

Key characteristics:
- Simpler architecture compared to QMIX
- Linear summation of individual agent values
- Shares the QLearner implementation with QMIX, but uses a different mixer

VDN serves as a baseline value factorization method and often performs well in environments with simpler coordination requirements.

### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA is a policy gradient method that uses a centralized critic to train decentralized actors. It implements a counterfactual baseline to address the multi-agent credit assignment problem.

Key characteristics:
- Policy gradient approach rather than value-based
- Uses a counterfactual baseline to address credit assignment
- Requires a centralized critic during training
- Implemented with its dedicated COMALearner class

COMA directly optimizes policies rather than deriving them from value functions, making it suitable for large or continuous action spaces.

### IQL (Independent Q-Learning)

IQL treats each agent as an independent learner with its own Q-function, ignoring the non-stationarity of the environment from each agent's perspective.

Key characteristics:
- Fully decentralized training and execution
- No parameter sharing or explicit coordination mechanism
- Simplest approach to multi-agent learning
- Uses the same QLearner implementation as QMIX and VDN, but without a mixer

IQL serves as a baseline to demonstrate the benefits of more sophisticated coordination mechanisms in other algorithms.

### QTRAN (Q-Learning with Transformation)

QTRAN addresses the limitations of QMIX's monotonicity constraint by using a different factorization approach involving transformation of the joint action-value function.

Key characteristics:
- Allows for more general factorizations than QMIX
- Uses a transformation to bridge individual and joint Q-values
- More complex optimization problem
- Uses a specialized QTranLearner implementation

QTRAN can theoretically represent a broader class of value functions than QMIX, at the cost of additional complexity.

## Algorithm Selection and Integration

Algorithms in PyMARL are selected through the configuration system and integrated with the runner and environment components:

```mermaid
flowchart TD
    subgraph "Algorithm Selection Flow"
        CONFIG["Command-line Arguments<br>--config=ALGORITHM"] --> MAIN["main.py"]
        MAIN --> SACRED["Sacred Experiment"]
        SACRED --> RUNNER["Runner Instance"]
        RUNNER --> MAC["Multi-Agent Controller"]
        MAC --> ALGORITHM["Algorithm Components<br>(Learner, Mixer, Agents)"]
        
        ALGORITHM --> TRAIN["Training Loop"]
        TRAIN --> UPDATE["Parameter Updates"]
    end
```

Sources: [README.md:35-45]()

## Implementation Commonalities and Differences

While the algorithms differ in their approach to multi-agent learning, they share common implementation patterns in PyMARL:

1. All algorithms use a centralized runner to collect experiences
2. The Multi-Agent Controller (MAC) manages agent policy execution
3. Learners handle parameter updates based on algorithm-specific logic
4. QMIX, VDN, and IQL share the same QLearner implementation but differ in their mixing networks or lack thereof
5. COMA and QTRAN use specialized learner implementations for their unique approaches

This modular design facilitates comparison between algorithms and extension of the framework with new techniques.

Sources: [src/learners/__init__.py:1-9](), [README.md:9-14]()

---

# Page: QMIX

# QMIX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/qmix.yaml](src/config/algs/qmix.yaml)
- [src/config/algs/qmix_beta.yaml](src/config/algs/qmix_beta.yaml)
- [src/modules/mixers/qmix.py](src/modules/mixers/qmix.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the QMIX algorithm and its implementation in PyMARL. QMIX is a value-based multi-agent reinforcement learning algorithm that uses a mixing network with monotonicity constraints to factorize the joint action-value function. This page covers the algorithm's core concepts, architecture, implementation details, and configuration options. For information about other algorithms in PyMARL, see [Algorithms](#3).

## 1. QMIX Algorithm Overview

QMIX is a multi-agent reinforcement learning algorithm that enables centralized training with decentralized execution. It addresses the challenge of learning cooperative behaviors in multi-agent systems while maintaining the ability for agents to execute independently at test time.

Key features of QMIX:
- Factorizes the joint action-value function into individual agent value functions
- Uses a state-dependent mixing network to combine individual agent values
- Enforces monotonicity constraints to ensure consistency between joint and individual action selections
- Allows centralized training but decentralized execution

Sources: [src/config/algs/qmix.yaml](), [src/modules/mixers/qmix.py]()

## 2. QMIX Architecture

```mermaid
flowchart TB
    subgraph "Agent Network Structure"
        A1["Agent 1"] --> Q1["Q-value 1"]
        A2["Agent 2"] --> Q2["Q-value 2"]
        A3["Agent n"] --> Qn["Q-value n"]
    end
    
    subgraph "QMIX Mixer Network"
        Q1 --> MIX["Mixing Network"]
        Q2 --> MIX
        Qn --> MIX
        STATE["Global State"] --> HYP["Hypernetworks"]
        HYP --> W["Weights & Biases"]
        W --> MIX
        MIX --> QTOT["Joint Q-value (Qtot)"]
    end
    
    style A1 fill:#f9f9f9,stroke:#333
    style A2 fill:#f9f9f9,stroke:#333
    style A3 fill:#f9f9f9,stroke:#333
    style HYP fill:#f9f9f9,stroke:#333
    style MIX fill:#f9f9f9,stroke:#333
```

QMIX combines individual agent Q-values into a joint Q-value using a mixing network whose weights are generated by hypernetworks that take the global state as input. The key innovation is enforcing monotonicity in the mixing network, ensuring that:

∂Qtot/∂Qi ≥ 0 for all agents i

This property guarantees that maximizing the joint action-value is consistent with each agent greedily maximizing its own value function.

Sources: [src/modules/mixers/qmix.py:7-41]()

## 3. QMIX Mixer Implementation

The core of QMIX's implementation is the `QMixer` class, which implements the mixing network with monotonicity constraints.

```mermaid
classDiagram
    class QMixer {
        +state_dim
        +n_agents
        +embed_dim
        +hyper_w_1
        +hyper_w_final
        +hyper_b_1
        +V
        +forward(agent_qs, states)
    }
    
    class nn.Module {
        +forward()
    }
    
    nn.Module <|-- QMixer
```

The `QMixer` takes individual agent Q-values and the global state as input and outputs the joint Q-value. It uses hypernetworks to generate the weights and biases of the mixing network based on the state. The monotonicity is enforced by using the absolute value of the weights generated by the hypernetworks.

Key components:
- `hyper_w_1`: Hypernetwork that generates weights for the first layer
- `hyper_w_final`: Hypernetwork that generates weights for the final layer
- `hyper_b_1`: State-dependent bias for the hidden layer
- `V`: State-dependent bias for the output (represented as V(s))

Sources: [src/modules/mixers/qmix.py:7-60]()

## 4. Forward Pass in QMIX Mixer

The forward pass of the QMIX mixer processes the individual agent Q-values and the global state to produce a joint Q-value:

1. Reshape inputs to appropriate dimensions
2. Generate weights and biases using hypernetworks
3. Apply monotonicity constraints by taking absolute values of weights
4. Compute the first hidden layer with ELU activation
5. Compute the output layer with state-dependent bias
6. Return the joint Q-value

```mermaid
flowchart LR
    AQ["Agent Q-values"] --> RESHAPE["Reshape Inputs"]
    S["States"] --> RESHAPE
    RESHAPE --> W1["Generate w1, b1 (Hypernetworks)"]
    W1 --> ABS1["Apply |w1|"]
    ABS1 --> L1["First Layer: ELU(Q·|w1| + b1)"]
    RESHAPE --> W2["Generate w_final (Hypernetwork)"]
    W2 --> ABS2["Apply |w_final|"]
    ABS2 --> L2["Second Layer"]
    RESHAPE --> VS["Generate V(s)"]
    VS --> ADD["Add V(s)"]
    L1 --> L2
    L2 --> ADD
    ADD --> QTOT["Qtot"]
```

Sources: [src/modules/mixers/qmix.py:41-60]()

## 5. Configuration Options

QMIX can be configured through the configuration files in PyMARL. The primary configuration file is `qmix.yaml`. Here are the key configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `action_selector` | Type of action selection strategy | `"epsilon_greedy"` |
| `epsilon_start` | Initial value for epsilon in epsilon-greedy | `1.0` |
| `epsilon_finish` | Final value for epsilon after annealing | `0.05` |
| `epsilon_anneal_time` | Number of steps to anneal epsilon | `50000` |
| `runner` | Type of runner to use | `"episode"` |
| `buffer_size` | Size of the replay buffer | `5000` |
| `target_update_interval` | Episodes between target network updates | `200` |
| `agent_output_type` | Type of output from the agent network | `"q"` |
| `learner` | Learning algorithm to use | `"q_learner"` |
| `double_q` | Whether to use double Q-learning | `True` |
| `mixer` | Type of mixing network | `"qmix"` |
| `mixing_embed_dim` | Dimension of the mixing network embedding | `32` |
| `hypernet_layers` | Number of layers in the hypernetworks | `2` |
| `hypernet_embed` | Dimension of the hypernetwork embedding | `64` |

Sources: [src/config/algs/qmix.yaml:1-25](), [src/config/algs/qmix_beta.yaml:1-24]()

## 6. Hypernetwork Variations

QMIX supports different hypernetwork architectures by configuring the `hypernet_layers` parameter:

1. Single-layer hypernetwork (`hypernet_layers=1`):
   - Direct mapping from state to weights

2. Two-layer hypernetwork (`hypernet_layers=2`):
   - Includes a hidden layer with ReLU activation
   - Enables more complex state-dependent weight generation

```mermaid
flowchart TB
    subgraph "Single-layer Hypernetwork"
        S1["State"] --> L1["Linear Layer"] --> W1["Weights"]
    end
    
    subgraph "Two-layer Hypernetwork"
        S2["State"] --> L2["Linear Layer"] --> R["ReLU"] --> L3["Linear Layer"] --> W2["Weights"]
    end
```

Sources: [src/modules/mixers/qmix.py:17-31]()

## 7. Integration with PyMARL

QMIX integrates with the PyMARL framework through several key connections:

```mermaid
flowchart LR
    subgraph "Agent Components"
        AG["Agent Network"] --> QV["Q-Values"]
    end
    
    subgraph "QMIX Components"
        QV --> QMIX["QMixer"]
        STATE["Global State"] --> QMIX
        QMIX --> QTOT["Joint Q-value"]
    end
    
    subgraph "Learning Components"
        QTOT --> QL["QLearner"]
        TARGET["Target Networks"] --> QL
        QL --> LOSS["TD Loss"]
        LOSS --> UPDATE["Parameter Updates"]
        UPDATE --> AG
        UPDATE --> QMIX
    end
    
    subgraph "Execution Components"
        QV --> SEL["Epsilon-Greedy Selector"]
        SEL --> ACT["Actions"]
        ACT --> ENV["Environment"]
        ENV --> STATE
        ENV --> REWARD["Rewards"]
        ENV --> OBS["Observations"]
        OBS --> AG
    end
```

QMIX uses the Q-Learner (`q_learner`) to train the networks, which handles:
- Experience replay from the buffer
- Target network updates
- Double Q-learning (when enabled)
- Optimization of the networks

Sources: [src/config/algs/qmix.yaml:17-19]()

## 8. Running QMIX Experiments

To run a QMIX experiment in PyMARL, use the following command:

```
python src/main.py --config=qmix --env-config=sc2
```

This will use the default QMIX configuration from `qmix.yaml` and the StarCraft II environment configuration from `sc2.yaml`. For more information about running experiments, see [Running Experiments](#5).

Sources: [src/config/algs/qmix.yaml]()

## 9. Advantages and Limitations

### Advantages:
- Maintains decentralized execution capability
- Can represent a broader class of joint action-value functions compared to VDN
- State-dependent mixing allows more complex coordination patterns
- Monotonicity constraints ensure consistency between joint and individual actions

### Limitations:
- Monotonicity constraints may limit the class of representable functions
- May struggle in scenarios with strong anti-coordination requirements
- Complexity increases with the number of agents and state dimensions

For information about other value factorization methods in PyMARL, such as VDN, see [VDN](#3.2) or QTRAN, see [QTRAN](#3.5).

Sources: [src/modules/mixers/qmix.py]()

## 10. Summary

QMIX is a powerful multi-agent reinforcement learning algorithm that enables centralized training with decentralized execution through value factorization. Its implementation in PyMARL uses hypernetworks to generate a state-dependent mixing network with monotonicity constraints. This approach allows QMIX to learn cooperative behaviors while maintaining the ability for agents to act independently during execution.

The algorithm is highly configurable through the PyMARL configuration system, with options for controlling exploration, network architecture, and learning parameters. QMIX serves as a foundation for several other value factorization methods in the PyMARL framework.

Sources: [src/config/algs/qmix.yaml](), [src/modules/mixers/qmix.py]()

---

# Page: VDN

# VDN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/vdn.yaml](src/config/algs/vdn.yaml)
- [src/config/algs/vdn_beta.yaml](src/config/algs/vdn_beta.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Value Decomposition Network (VDN) algorithm and its implementation in PyMARL. VDN is a multi-agent reinforcement learning algorithm that uses a simple approach to combine individual agent Q-values to form a joint team Q-value. For information about other algorithms like QMIX that use more complex value factorization methods, see [QMIX](#3.1).

## 1. Algorithm Overview

Value Decomposition Network (VDN) is a cooperative multi-agent reinforcement learning algorithm that decomposes a team's value function into a sum of individual agent value functions. This approach enables centralized training with decentralized execution, a key paradigm in multi-agent reinforcement learning.

VDN uses a simple summation operation to combine individual agent Q-values, in contrast to more complex mixing approaches used by algorithms like QMIX. The core idea is that the joint action-value function Q_tot can be represented as:

```
Q_tot(s, a) = ∑ Q_i(s_i, a_i)
```

Where Q_i is the value function for agent i, s_i is agent i's local observation, and a_i is agent i's action.

Sources: [src/config/algs/vdn.yaml:20]()

## 2. VDN Architecture

```mermaid
graph TD
    subgraph "VDN Architecture"
        A1["Agent 1 Network"] --> Q1["Q-value 1"]
        A2["Agent 2 Network"] --> Q2["Q-value 2"]
        A3["Agent N Network"] --> Q3["Q-value N"]
        
        Q1 --> SUM["VDN Mixer (Sum)"]
        Q2 --> SUM
        Q3 --> SUM
        
        SUM --> Qtot["Joint Q-value"]
    end
```

The VDN architecture consists of individual agent networks that produce Q-values for each agent based on their local observations. These individual Q-values are then simply summed together by the VDN mixer to produce the joint Q-value for the team. This simple summation approach contrasts with more complex mixing approaches like QMIX, which uses a neural network to combine the individual Q-values while respecting monotonicity constraints.

Sources: [src/config/algs/vdn.yaml:17-20]()

## 3. Implementation in PyMARL

In PyMARL, VDN is implemented using the same Q-learning infrastructure as other value-based methods, but with a specific mixer that performs simple summation.

```mermaid
graph TD
    subgraph "VDN Implementation in PyMARL"
        Config["vdn.yaml Configuration"] --> Runner["Episode Runner"]
        Config --> QLearn["Q_Learner"]
        Config --> EpsGreedy["Epsilon Greedy Selector"]
        Config --> VDNMixer["VDN Mixer"]
        
        QLearn --> Agents["Agent Networks"]
        Agents --> VDNMixer
        VDNMixer --> JointQ["Joint Q-value"]
        
        EpsGreedy --> ActionSelection["Action Selection"]
        JointQ --> TD["TD Learning"]
        TD --> NetworkUpdate["Network Update"]
    end
```

The implementation uses the `QLearner` class for training, with double Q-learning enabled. It follows an episodic training approach with the episode runner and uses epsilon-greedy exploration with annealing.

Sources: [src/config/algs/vdn.yaml:3-20](), [src/learners/__init__.py:7]()

## 4. Configuration Options

VDN in PyMARL can be configured through the YAML configuration files. Here are the key configuration options:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| action_selector | Method for selecting actions | epsilon_greedy |
| epsilon_start | Starting value for epsilon in epsilon-greedy | 1.0 |
| epsilon_finish | Final value for epsilon after annealing | 0.05 |
| epsilon_anneal_time | Time steps over which to anneal epsilon | 50000 |
| runner | Type of runner to use | episode |
| buffer_size | Size of the replay buffer | 5000 |
| target_update_interval | Episodes between target network updates | 200 |
| agent_output_type | Type of output from agent networks | q |
| learner | Learning algorithm to use | q_learner |
| double_q | Whether to use double Q-learning | True |
| mixer | Type of mixer to use | vdn |

There's also a beta version of the VDN configuration (`vdn_beta.yaml`) that uses a parallel runner instead of an episode runner, which can speed up training by running multiple environments simultaneously.

Sources: [src/config/algs/vdn.yaml:1-22](), [src/config/algs/vdn_beta.yaml:9-10]()

## 5. VDN vs. QMIX

VDN can be considered a simplified version of QMIX. The key difference is in how they combine individual agent Q-values:

```mermaid
graph TD
    subgraph "Value Factorization Approaches"
        subgraph "VDN"
            V1["Agent 1 Q-value"] --> VS["+"]
            V2["Agent 2 Q-value"] --> VS
            V3["Agent N Q-value"] --> VS
            VS --> VQ["VDN Joint Q-value"]
        end
        
        subgraph "QMIX"
            Q1["Agent 1 Q-value"] --> QM["QMIX Mixer Network"]
            Q2["Agent 2 Q-value"] --> QM
            Q3["Agent N Q-value"] --> QM
            S["State"] --> QM
            QM --> QQ["QMIX Joint Q-value"]
        end
    end
```

The key differences include:

1. **Mixing Function**: VDN uses simple summation, while QMIX uses a neural network mixer
2. **State Information**: QMIX's mixer uses global state information, while VDN does not
3. **Representational Capacity**: QMIX can represent a richer class of joint action-value functions due to its non-linear mixing network
4. **Complexity**: VDN is simpler with fewer parameters to learn

Both algorithms share the same basic Q-learning framework and are trained using the same `QLearner` class in PyMARL.

Sources: [src/config/algs/vdn.yaml:20]()

## 6. Training Process

The training process for VDN follows the standard deep Q-learning approach with experience replay and target networks:

1. Collect experiences using epsilon-greedy exploration
2. Store experiences in a replay buffer
3. Sample batches from the replay buffer for training
4. Calculate target Q-values using the target network
5. Update the main network to minimize TD error
6. Periodically update the target network

Double Q-learning is used to reduce overestimation bias by decoupling action selection and evaluation.

```mermaid
sequenceDiagram
    participant ER as Experience Replay
    participant M as Main Network
    participant T as Target Network
    participant VDN as VDN Mixer
    
    loop For each episode
        Note over M: Generate actions using epsilon-greedy
        Note over M, ER: Collect experiences
        Note over ER: Store experiences
        
        loop For each training step
            ER->>M: Sample batch
            M->>M: Compute Q-values for current states
            T->>T: Compute Q-values for next states
            Note over T: Select best actions
            T->>T: Evaluate selected actions
            Note over VDN: Sum individual Q-values
            Note over M, T: Compute TD targets and errors
            Note over M: Update networks
        end
        
        Note over M, T: Every target_update_interval episodes
        M->>T: Update target network
    end
```

Sources: [src/config/algs/vdn.yaml:11-20]()

## 7. Usage and Performance Considerations

VDN is generally a good starting point for cooperative multi-agent reinforcement learning due to its simplicity. Some considerations:

- **Advantages**:
  - Simpler architecture with fewer parameters than QMIX
  - Faster training and lower computational requirements
  - Often sufficient for tasks with limited coordination requirements

- **Limitations**:
  - Limited representation capacity compared to QMIX
  - May struggle with tasks requiring complex coordination
  - Cannot represent value functions where one agent's action strongly depends on another's

- **When to use VDN vs. QMIX**:
  - Start with VDN for simpler tasks or when computational resources are limited
  - Switch to QMIX if VDN fails to learn an effective policy, especially in tasks requiring complex coordination

Both algorithms support the same configuration options, making it easy to switch between them for experimentation.

Sources: [src/config/algs/vdn.yaml:1-22]()

## 8. Running VDN in PyMARL

To run VDN on the StarCraft II environment, use the following command:

```
python src/main.py --config=vdn --env-config=sc2 with env_args.map_name=2s3z
```

To use the beta version with parallel runner:

```
python src/main.py --config=vdn_beta --env-config=sc2 with env_args.map_name=2s3z
```

The algorithm's performance can be monitored using TensorBoard logs generated during training.

Sources: [src/config/algs/vdn.yaml:22](), [src/config/algs/vdn_beta.yaml:23]()

---

# Page: COMA

# COMA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/coma.yaml](src/config/algs/coma.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose and Scope
This document describes the Counterfactual Multi-Agent (COMA) algorithm as implemented in the PyMARL framework. COMA is a policy gradient-based multi-agent reinforcement learning algorithm that addresses the credit assignment problem using a counterfactual baseline. This page covers the conceptual understanding of COMA, its configuration in PyMARL, and how it relates to other algorithms in the framework.

For information about other algorithms implemented in PyMARL, see [QMIX](#3.1), [VDN](#3.2), [IQL](#3.4), or [QTRAN](#3.5).

## Algorithm Overview

COMA is designed for cooperative multi-agent reinforcement learning tasks. Its primary innovation is addressing the credit assignment problem - determining how much each agent's actions contributed to the team's success. Unlike value-based methods such as QMIX and VDN, COMA is a policy gradient method that uses a centralized critic to evaluate actions while maintaining decentralized actors for execution.

The key feature of COMA is its counterfactual baseline approach:

1. For each agent, COMA calculates the Q-value of the joint action actually taken
2. It then computes Q-values for counterfactual joint actions where only that agent's action is changed
3. By comparing these values, it determines a counterfactual advantage that helps isolate each agent's contribution

This approach allows for more targeted credit assignment than methods that don't explicitly address this problem.

## COMA Components in PyMARL

```mermaid
graph TD
    subgraph "PyMARL COMA Implementation"
        L["learner: 'coma_learner'"] --> CL["COMALearner"]
        CL --> AS["action_selector: 'multinomial'"]
        CL --> AOT["agent_output_type: 'pi_logits'"]
        CL --> CQF["critic_q_fn: 'coma'"]
        CL --> CBF["critic_baseline_fn: 'coma'"]
        CL --> CTM["critic_train_mode: 'seq'"]
        CL --> TDL["td_lambda: 0.8"]
        CL --> TUI["target_update_interval: 200"]
    end
```

Sources: [src/learners/__init__.py](), [src/config/algs/coma.yaml]()

## Training Flow

```mermaid
sequenceDiagram
    participant AG as "Agent Networks"
    participant AS as "action_selector: 'multinomial'"
    participant ENV as "Environment"
    participant BUF as "buffer_size: 8"
    participant CL as "COMALearner"
    participant CC as "critic_q_fn: 'coma'"
    
    AG->>AS: Forward pass (pi_logits)
    AS->>ENV: Selected actions
    ENV->>BUF: States, actions, rewards
    BUF->>CL: Training batch
    CL->>CC: States, actions
    CC->>CL: Q-values, Baselines
    CL->>CL: Compute counterfactual advantages
    CL->>AG: Policy gradient update (lr: 0.0005)
    CL->>CC: Critic update (critic_lr: 0.0005)
```

Sources: [src/config/algs/coma.yaml]()

## Configuration Options

COMA in PyMARL is configured through the `coma.yaml` configuration file. The key parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| action_selector | "multinomial" | Selection method for agent actions |
| epsilon_start | 0.5 | Initial exploration rate |
| epsilon_finish | 0.01 | Final exploration rate |
| epsilon_anneal_time | 100000 | Time steps to anneal epsilon |
| runner | "parallel" | Type of runner for collecting experiences |
| buffer_size | 8 | Size of the experience buffer |
| batch_size_run | 8 | Batch size for environment execution |
| batch_size | 8 | Batch size for learning updates |
| target_update_interval | 200 | Update interval for target networks |
| lr | 0.0005 | Learning rate for policy networks |
| critic_lr | 0.0005 | Learning rate for critic network |
| td_lambda | 0.8 | Lambda parameter for TD-lambda returns |
| agent_output_type | "pi_logits" | Type of agent network output |
| learner | "coma_learner" | Learner class used for training |
| critic_q_fn | "coma" | Q-function used by the critic |
| critic_baseline_fn | "coma" | Baseline function used by the critic |
| critic_train_mode | "seq" | Training mode for the critic |
| critic_train_reps | 1 | Number of critic training repetitions |
| q_nstep | 0 | Number of steps for Q-learning |

Sources: [src/config/algs/coma.yaml]()

## Key Components

### COMALearner

The `COMALearner` is registered in the PyMARL learner registry and is responsible for implementing the COMA algorithm's training logic. This class manages the training of both the agent policy networks and the centralized critic.

```mermaid
graph TD
    subgraph "COMALearner Registration"
        I["src/learners/__init__.py"] --> R["REGISTRY"]
        R --> E["REGISTRY['coma_learner'] = COMALearner"]
    end
```

Sources: [src/learners/__init__.py]()

### Action Selection

COMA uses multinomial action selection, which selects actions by sampling from the probability distribution output by the agent's policy network. It incorporates epsilon-greedy exploration with annealing, starting at 0.5 and decreasing to 0.01 over 100,000 time steps.

Unlike Q-learning based methods that output Q-values, COMA's agents output policy logits (`agent_output_type: "pi_logits"`) which are converted to action probabilities for sampling.

Sources: [src/config/algs/coma.yaml]()

### Critic Design

The COMA critic is centralized and evaluates the joint actions of all agents. Key aspects of the critic include:

- Uses the 'coma' Q-function and baseline function
- Trained in sequence mode (`critic_train_mode: "seq"`)
- Employs TD-lambda returns with lambda set to 0.8
- Target network updated every 200 training steps
- Uses a separate learning rate (`critic_lr: 0.0005`)

The critic is essential for computing the counterfactual advantage that helps determine each agent's contribution to the team's success.

Sources: [src/config/algs/coma.yaml]()

## Comparison with Other PyMARL Algorithms

COMA differs from other algorithms in PyMARL in several important ways:

1. **Algorithm Type**: COMA is a policy gradient method that outputs action probabilities, whereas QMIX, VDN, and IQL are value-based methods that output Q-values.

2. **Centralization Approach**: 
   - COMA: Uses a centralized critic for credit assignment
   - QMIX: Uses a mixing network to factorize the joint value function
   - VDN: Simply sums individual Q-values
   - IQL: Treats agents as completely independent learners

3. **Credit Assignment Method**: COMA explicitly addresses credit assignment through counterfactual evaluation, which is not directly addressed in algorithms like IQL.

4. **Neural Network Output**: COMA agents output policy logits (`pi_logits`), while value-based methods output Q-values.

5. **Action Selection**: COMA uses multinomial sampling from a probability distribution, while value-based methods typically use epsilon-greedy selection based on Q-values.

Sources: [src/config/algs/coma.yaml](), [src/learners/__init__.py]()

---

# Page: IQL

# IQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/iql.yaml](src/config/algs/iql.yaml)
- [src/config/algs/iql_beta.yaml](src/config/algs/iql_beta.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of Independent Q-Learning (IQL) as implemented in PyMARL. IQL is a multi-agent reinforcement learning algorithm where agents learn independently without explicit coordination mechanisms. For information about other algorithms that incorporate value function factorization, see [QMIX](#3.1) or [VDN](#3.2).

## Algorithm Overview

Independent Q-Learning (IQL) represents one of the simplest approaches to multi-agent reinforcement learning. In IQL, each agent learns its own Q-function independently, treating other agents as part of the environment. This approach essentially applies single-agent Q-learning to each agent separately.

```mermaid
graph TD
    subgraph "Environment"
        Env["Environment State"]
    end
    
    subgraph "Agent 1"
        Obs1["Local Observation 1"] --> QNet1["Q-Network 1"]
        QNet1 --> Action1["Action 1"]
    end
    
    subgraph "Agent 2"
        Obs2["Local Observation 2"] --> QNet2["Q-Network 2"]
        QNet2 --> Action2["Action 2"]
    end
    
    subgraph "Agent n"
        Obsn["Local Observation n"] --> QNetn["Q-Network n"]
        QNetn --> Actionn["Action n"]
    end
    
    Env --> Obs1
    Env --> Obs2
    Env --> Obsn
    
    Action1 --> Env
    Action2 --> Env
    Actionn --> Env
```

**Independent Q-Learning Conceptual Architecture**

Sources: [src/config/algs/iql.yaml]()

### Key Characteristics

1. **Independence**: Each agent trains its own Q-network without consideration of other agents' policies.
2. **No Mixing**: Unlike QMIX or VDN, there is no mixing of Q-values across agents.
3. **Simplicity**: Straightforward implementation and computationally efficient.
4. **Limitations**: May struggle with coordination in environments requiring complex cooperative behaviors.

## Implementation in PyMARL

IQL in PyMARL leverages the same Q-Learning infrastructure used by other algorithms, but without the mixing networks that algorithms like QMIX employ.

### Configuration

The IQL algorithm is configured through the `iql.yaml` configuration file, which specifies key parameters:

```mermaid
graph TD
    iqlConfig["iql.yaml Configuration"]
    
    subgraph "Exploration Parameters"
        actionSel["action_selector: epsilon_greedy"]
        epsilonStart["epsilon_start: 1.0"]
        epsilonFinish["epsilon_finish: 0.05"]
        epsilonAnneal["epsilon_anneal_time: 50000"]
    end
    
    subgraph "Learning Parameters"
        learner["learner: q_learner"]
        doubleQ["double_q: True"]
        targetUpdate["target_update_interval: 200"]
        buffer["buffer_size: 5000"]
        outputType["agent_output_type: q"]
    end
    
    subgraph "Execution Parameters"
        runner["runner: episode"]
        mixer["mixer: (None)"]
    end
    
    iqlConfig --> "Exploration Parameters"
    iqlConfig --> "Learning Parameters"
    iqlConfig --> "Execution Parameters"
```

**IQL Configuration Structure**

Sources: [src/config/algs/iql.yaml]()

Key configuration parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| action_selector | "epsilon_greedy" | Uses epsilon-greedy exploration strategy |
| epsilon_start | 1.0 | Initial exploration rate (100% random actions) |
| epsilon_finish | 0.05 | Final exploration rate (5% random actions) |
| epsilon_anneal_time | 50000 | Time steps to anneal epsilon from start to finish |
| runner | "episode" | Uses episode-based runner for execution |
| buffer_size | 5000 | Size of experience replay buffer |
| target_update_interval | 200 | Updates target network every 200 episodes |
| agent_output_type | "q" | Agents output Q-values |
| learner | "q_learner" | Uses Q-Learning for training |
| double_q | True | Employs Double Q-Learning to reduce overestimation |
| mixer | (None) | No mixer is used, maintaining independence between agents |

Sources: [src/config/algs/iql.yaml]()

### Training Workflow

The IQL training process in PyMARL follows these steps:

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant MAC as "Multi-Agent Controller"
    participant QNet as "Agent Q-Networks"
    participant Env as "Environment"
    participant Buffer as "Replay Buffer"
    participant QLearner as "q_learner"
    
    Runner->>Env: Reset environment
    Env->>Runner: Initial state
    
    loop For each timestep
        Runner->>MAC: get_actions(state)
        MAC->>QNet: Forward pass
        QNet->>MAC: Return Q-values
        MAC->>Runner: Return actions (epsilon-greedy)
        Runner->>Env: Execute actions
        Env->>Runner: Next state, rewards, done
        Runner->>Buffer: Store (s, a, r, s', done)
        
        alt Training step
            Runner->>Buffer: Sample batch
            Buffer->>QLearner: Provide batch
            QLearner->>QNet: Update agent parameters
            
            alt Every target_update_interval episodes
                QLearner->>QNet: Update target networks
            end
        end
    end
```

**IQL Training Workflow in PyMARL**

Sources: [src/config/algs/iql.yaml](), [src/learners/__init__.py]()

### Key Components

1. **Q-Learner**: IQL uses the standard `QLearner` class in PyMARL, which is a centralized trainer for Q-learning. However, unlike in QMIX or VDN, no mixer is employed. This makes each agent truly independent.

2. **Episode Runner**: The standard configuration uses the episode-based runner, though a parallel runner option exists in the beta configuration for improved training efficiency.

3. **Epsilon-Greedy Action Selection**: Controls the exploration-exploitation trade-off during training, gradually reducing random exploration as training progresses.

## Parallel Execution Option

PyMARL also provides a beta configuration (`iql_beta.yaml`) that supports parallel execution for faster training:

| Parameter | Standard | Beta |
|-----------|----------|------|
| runner | "episode" | "parallel" |
| batch_size_run | (not specified) | 8 |
| name | "iql" | "iql_smac_parallel" |

Sources: [src/config/algs/iql.yaml](), [src/config/algs/iql_beta.yaml]()

## Usage Example

To run an experiment with IQL, you can use the following command:

```
python3 src/main.py --config=iql --env-config=sc2
```

To use the parallel version:

```
python3 src/main.py --config=iql_beta --env-config=sc2
```

## Advantages and Limitations

### Advantages
- Simple implementation
- Computationally efficient
- Fully decentralized execution
- Works well in environments with limited agent interactions

### Limitations
- May struggle with coordination tasks
- No explicit mechanism to handle the non-stationarity problem in MARL
- Performance usually inferior to coordinated learning approaches in complex cooperative tasks

## Implementation Relationship to Other Algorithms

```mermaid
graph TD
    subgraph "PyMARL MARL Algorithms"
        QL["q_learner"]
        IQL["Independent Q-Learning (IQL)"]
        VDN["Value Decomposition Network (VDN)"]
        QMIX["QMIX"]
        
        IQL -->|"Uses"| QL
        VDN -->|"Uses"| QL
        QMIX -->|"Uses"| QL
        
        IQL -->|"No mixer"| NoMix["mixer: None"]
        VDN -->|"Simple sum"| VDNMix["VDN Mixer (Additive)"]
        QMIX -->|"Monotonic factorization"| QMIXMix["QMIX Mixer (Neural Network)"]
    end
```

**Relationship of IQL to Other Q-Learning Algorithms in PyMARL**

Sources: [src/config/algs/iql.yaml](), [src/learners/__init__.py]()

IQL shares the same Q-Learning infrastructure with other algorithms like QMIX and VDN, but differs in that it has no mixer component, making each agent truly independent.

---

# Page: QTRAN

# QTRAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/algs/qtran.yaml](src/config/algs/qtran.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose

QTRAN (Q-Transformation) is a multi-agent reinforcement learning algorithm implemented in the PyMARL framework. It extends value factorization methods by applying a transformation technique to the joint action-value function, allowing for more flexible factorization while maintaining optimal joint actions. This approach addresses limitations in previous value factorization methods such as QMIX and VDN.

For information about other algorithms in PyMARL, see [QMIX](#3.1), [VDN](#3.2), [COMA](#3.3), and [IQL](#3.4).

## Theoretical Foundation

QTRAN was introduced in the paper "QTRAN: Learning to Factorize with Transformation for Cooperative Multi-Agent Reinforcement Learning" by Son et al. (2019). While algorithms like VDN use simple summation and QMIX employs monotonic mixing networks, QTRAN introduces a novel transformation approach that can represent a broader class of joint action-value functions.

The key innovation in QTRAN is the transformation of the joint Q-function into a factorizable form while preserving the same optimal joint actions. This allows it to overcome the representational limitations of monotonicity constraints in QMIX.

## Implementation in PyMARL

### Algorithm Components

```mermaid
graph TD
    A["QTRAN"] --> B["QTranLearner"]
    A --> C["qtran_base Mixer"]
    A --> D["Agent Networks"]
    
    B --> E["Q-Learning Updates"]
    B --> F["Double Q-Learning"]
    B --> G["Target Network Updates"]
    
    C --> H["Q-Transformation"]
    C --> I["Joint Q-Value Factorization"]
    
    D --> J["Individual Agent Q-Values"]
    
    K["Losses"] --> K1["Optimal Actions Loss<br>(opt_loss)"]
    K --> K2["Non-Optimal Actions Loss<br>(nopt_min_loss)"]
    
    B --> K
```

Sources: [src/learners/__init__.py](), [src/config/algs/qtran.yaml]()

In PyMARL, QTRAN is implemented through the following core components:

1. **QTranLearner**: A specialized learner derived from the QLearner class that handles the QTRAN-specific learning algorithm
2. **qtran_base Mixer**: A mixer that implements the Q-transformation approach and factorization
3. **Agent Networks**: Individual agent networks that compute Q-values for each agent

The implementation is registered in the learner registry:

```python
from .qtran_learner import QLearner as QTranLearner
REGISTRY["qtran_learner"] = QTranLearner
```

### Code Structure and Configuration

```mermaid
graph TD
    A["main.py"] --> B["--config=qtran"]
    B --> C["src/config/algs/qtran.yaml"]
    C --> D["QTranLearner"]
    C --> E["qtran_base Mixer"]
    
    D --> F["Training Loop"]
    E --> G["Value Factorization"]
    
    H["Configuration Parameters"] --> C
    
    I["Experience Collection"] --> J["Epsilon-Greedy<br>Action Selection"]
    I --> K["Episode Runner"]
    I --> L["Replay Buffer<br>(size: 5000)"]
    
    C --> I
```

Sources: [src/config/algs/qtran.yaml]()

## Configuration Options

QTRAN can be configured through the `qtran.yaml` configuration file. Key parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| action_selector | epsilon_greedy | Action selection strategy |
| epsilon_start | 1.0 | Initial exploration rate |
| epsilon_finish | 0.05 | Final exploration rate |
| epsilon_anneal_time | 50000 | Steps to anneal epsilon |
| runner | episode | Type of episode runner |
| buffer_size | 5000 | Experience replay buffer size |
| target_update_interval | 200 | Episodes between target network updates |
| agent_output_type | q | Agents output Q-values |
| learner | qtran_learner | Uses QTRAN learner |
| double_q | True | Enables double Q-learning |
| mixer | qtran_base | Uses QTRAN base mixer |
| mixing_embed_dim | 64 | Dimension of mixing embeddings |
| qtran_arch | qtran_paper | Architecture following the QTRAN paper |
| opt_loss | 1 | Weight for optimal actions loss |
| nopt_min_loss | 0.1 | Weight for non-optimal actions loss |
| network_size | small | Size of neural networks |

Sources: [src/config/algs/qtran.yaml]()

## Comparison with Other PyMARL Algorithms

```mermaid
graph TD
    A["PyMARL Value Factorization Methods"] --> B["VDN"]
    A --> C["QMIX"]
    A --> D["QTRAN"]
    
    B --> E["Simple Summation<br>Q_tot = ∑ Q_i"]
    C --> F["Monotonic Mixing<br>∂Q_tot/∂Q_i ≥ 0"]
    D --> G["Transformation-based<br>Factorization"]
    
    H["Representational Capacity"] --> I["Increasing"]
    I -.-> B
    I -..-> C
    I --> D
```

QTRAN differs from other algorithms in PyMARL:

- **VDN**: Uses simple addition to combine individual agent Q-values
- **QMIX**: Uses a monotonic mixing network with constraints (∂Q_tot/∂Q_i ≥ 0)
- **QTRAN**: Applies transformation to enable more flexible factorization beyond monotonicity constraints

This gives QTRAN greater representational capacity to model complex coordination patterns that cannot be represented by VDN or QMIX.

## Loss Functions

QTRAN employs multiple loss terms controlled by parameters in the configuration file:

1. **Optimal Actions Loss** (weighted by `opt_loss: 1`): Ensures accurate Q-values for optimal actions
2. **Non-Optimal Actions Loss** (weighted by `nopt_min_loss: 0.1`): Enforces factorizability constraints for non-optimal actions

The balance between these losses is critical for effective learning.

## Usage

To use QTRAN in PyMARL, specify it in the command line:

```
python3 src/main.py --config=qtran --env-config=sc2
```

This will run QTRAN with the settings specified in `qtran.yaml` on the StarCraft II environment.

## Limitations and Considerations

While QTRAN offers greater representational capacity than QMIX, it comes with some trade-offs:

- Higher computational complexity due to the transformation operations
- More hyperparameters to tune (particularly the loss weights)
- Potentially less stable learning due to the complex loss function

Proper tuning of the loss weights (`opt_loss` and `nopt_min_loss`) is important for achieving good performance.

Sources: [src/config/algs/qtran.yaml]()

---

# Page: StarCraft II Environment

# StarCraft II Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_sc2.sh](install_sc2.sh)
- [src/config/envs/sc2.yaml](src/config/envs/sc2.yaml)
- [src/config/envs/sc2_beta.yaml](src/config/envs/sc2_beta.yaml)
- [src/main.py](src/main.py)

</details>



This document provides a comprehensive guide to the StarCraft II environment in PyMARL. It covers configuration options, observation spaces, reward mechanisms, and available scenarios. For information about running experiments with this environment, see [Running Experiments](#5).

## Overview

The StarCraft II environment in PyMARL is built on top of the StarCraft Multi-Agent Challenge (SMAC), which leverages Blizzard's StarCraft II API to create scenarios for testing multi-agent reinforcement learning algorithms. This environment provides controlled micromanagement scenarios where each unit is controlled by an individual agent that must coordinate with other agents to defeat enemy units.

```mermaid
graph TD
    subgraph "PyMARL Framework"
        Runner["Runner System"]
        Config["Configuration System"]
        Algs["MARL Algorithms"]
    end
    
    subgraph "SC2 Environment"
        SC2Env["SC2Env Class"]
        SMAC["SMAC Interface"]
        MapDef["Map Definitions"]
        ObsBuilder["Observation Builder"]
        Rewards["Reward Calculation"]
    end
    
    subgraph "StarCraft II Resources"
        SC2API["SC2 API"]
        Maps["SMAC Map Files"]
    end
    
    Config --> |"env_args"| SC2Env
    Runner --> |"interact with"| SC2Env
    SC2Env --> |"use"| SMAC
    SMAC --> |"load"| MapDef
    SMAC --> |"generate"| ObsBuilder
    SMAC --> |"calculate"| Rewards
    SMAC --> |"communicate with"| SC2API
    SC2API --> |"loads"| Maps
    Algs --> |"consume observations"| ObsBuilder
    Algs --> |"receive rewards"| Rewards
```

Sources: [src/config/envs/sc2.yaml](), [install_sc2.sh]()

## Installation

The StarCraft II environment requires both the StarCraft II game client and SMAC maps. PyMARL includes a convenience script to handle the installation process:

1. The `install_sc2.sh` script downloads and installs StarCraft II v4.10
2. It sets up the appropriate environment variables
3. It downloads and installs the SMAC maps into the correct directory

```bash
# Execute from your PyMARL directory
./install_sc2.sh
```

Sources: [install_sc2.sh:1-42]()

## Configuration Options

The SC2 environment can be configured through YAML files located in `src/config/envs/`. The default configuration is in `sc2.yaml`, with an alternative in `sc2_beta.yaml`.

### Core Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `map_name` | Specifies which SMAC scenario to load | `"3m"` |
| `difficulty` | Controls the difficulty of the enemy AI | `"7"` |
| `step_mul` | Controls the game speed (higher = faster) | `8` |
| `move_amount` | Distance units move when given a move command | `2` |
| `seed` | Random seed for reproducibility | `null` |

### Observation Space Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `obs_all_health` | Include health of all units | `True` |
| `obs_own_health` | Include health of agent's own unit | `True` |
| `obs_last_action` | Include agent's previous action in observation | `False` |
| `obs_pathing_grid` | Include pathing information | `False` |
| `obs_terrain_height` | Include terrain height in observation | `False` |
| `obs_instead_of_state` | Use agent observations instead of global state | `False` |
| `state_last_action` | Include last actions in global state | `True` |
| `state_timestep_number` | Include timestep in global state | `False` |

### Reward Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `reward_death_value` | Reward/penalty for unit death | `10` |
| `reward_win` | Reward for winning the scenario | `200` |
| `reward_defeat` | Reward for losing the scenario | `0` |
| `reward_negative_scale` | Scale factor for negative rewards | `0.5` |
| `reward_only_positive` | If True, only positive rewards are given | `True` |
| `reward_scale` | Whether to scale rewards | `True` |
| `reward_scale_rate` | Rate at which to scale rewards | `20` |
| `reward_sparse` | If True, only terminal rewards are given | `False` |

### Debugging Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `debug` | Enable debug mode | `False` |
| `replay_dir` | Directory to save replays | `""` |
| `replay_prefix` | Prefix for replay files | `""` |

Sources: [src/config/envs/sc2.yaml:1-40](), [src/config/envs/sc2_beta.yaml:1-39]()

## Configuration Flow

The following diagram illustrates how SC2 environment configurations are loaded and processed:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["main.py"]
    B --> |"--env-config=sc2"| C["Load SC2 Configuration"]
    
    subgraph "Configuration Loading"
        C --> D["src/config/envs/sc2.yaml"]
        F["src/config/default.yaml"] --> G["Base Configuration"]
        D --> G
    end
    
    G --> H["Complete Configuration"]
    H --> I["Environment Initialization"]
    I --> J["SC2Env Instance"]
    
    J --> K["Reset Environment"]
    K --> L["Episode Start"]
    L --> M["Agent-Environment Interaction"]
```

Sources: [src/main.py:73-98](), [src/config/envs/sc2.yaml]()

## SMAC Scenarios

The StarCraft II environment includes various map scenarios, each presenting different challenges for coordination. Maps are specified via the `map_name` parameter in the configuration.

### Available Map Types

1. **Symmetric Maps**: Equal number and types of units on both sides
   - `3m`: 3 Marines vs 3 Marines
   - `8m`: 8 Marines vs 8 Marines
   - `25m`: 25 Marines vs 25 Marines
   - `5m_vs_6m`: 5 Marines vs 6 Marines

2. **Asymmetric Maps**: Different unit compositions
   - `MMM`: 1 Medivac, 2 Marauders, 7 Marines vs same
   - `MMM2`: 1 Medivac, 2 Marauders, 7 Marines vs 1 Medivac, 3 Marauders, 8 Marines
   - `2s3z`: 2 Stalkers & 3 Zealots vs same
   - `3s5z`: 3 Stalkers & 5 Zealots vs same
   - `1c3s5z`: 1 Colossus, 3 Stalkers & 5 Zealots vs same

3. **Micro-trick Maps**: Require specific micromanagement techniques
   - `corridor`: 6 Zealots vs 24 Zerglings
   - `6h_vs_8z`: 6 Hydralisks vs 8 Zealots
   - `bane_vs_bane`: 20 Zerglings & 4 Banelings vs same

Sources: [install_sc2.sh:27-39]()

## Environment Structure

The SC2 environment in PyMARL follows this structure:

```mermaid
classDiagram
    class SC2Environment {
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +get_total_actions()
        +get_stats()
    }
    
    class SMACInterface {
        +setup_scenario(map_name)
        +reset()
        +step(actions)
        +get_unit_sizes()
        +get_unit_types()
    }
    
    class ObservationBuilder {
        +get_obs()
        +get_state()
        +get_avail_actions()
    }
    
    class RewardCalculator {
        +compute_reward()
        +win_counted
        +defeat_counted
    }
    
    SC2Environment --> SMACInterface: uses
    SMACInterface --> ObservationBuilder: creates
    SMACInterface --> RewardCalculator: creates
    ObservationBuilder -- RewardCalculator: share state
```

Sources: [src/config/envs/sc2.yaml]()

## Observation and State Spaces

The StarCraft II environment provides both local observations (per-agent view) and global state information.

### Agent Observations

Each agent receives an observation vector that may include:

- **Unit Information**: Health, shield, position, unit type
- **Ally Information**: Relative positions, health, and shield of visible allies
- **Enemy Information**: Relative positions, health, and shield of visible enemies
- **Spatial Information**: Pathing grid, terrain height (if enabled)
- **History**: Last action (if enabled)

The specific composition of the observation vector depends on the configuration parameters like `obs_all_health`, `obs_pathing_grid`, etc.

### Global State

The global state contains information about all units, regardless of individual agents' visibility. This includes:

- **All Unit Information**: Health, shields, positions for all units
- **Previous Actions**: Last actions taken by all agents (if `state_last_action` is enabled)
- **Timestep**: Current timestep number (if `state_timestep_number` is enabled)

The global state is used during centralized training but is not available during decentralized execution.

Sources: [src/config/envs/sc2.yaml:8-15](), [src/config/envs/sc2.yaml:26-27]()

## Reward System

The StarCraft II environment provides a flexible reward system that can be customized through configuration parameters.

### Default Reward Mechanism

By default, agents receive rewards for:
- Dealing damage to enemy units (proportional to damage dealt)
- Killing enemy units (`reward_death_value`)
- Winning the scenario (`reward_win`)

The default configuration scales positive rewards (`reward_scale` and `reward_scale_rate`) and reduces negative rewards (`reward_negative_scale`).

### Reward Variants

Several variants can be configured:
- **Sparse Rewards**: Only terminal rewards are given (`reward_sparse`)
- **Only Positive**: Negative rewards are eliminated (`reward_only_positive`)
- **Custom Scaling**: Adjust the impact of different reward components

The following diagram illustrates the reward calculation process:

```mermaid
flowchart TD
    A["Agent Actions"] --> B["Environment Step"]
    B --> C["Raw Reward Calculation"]
    C --> D{{"reward_sparse?"}}
    D -->|"Yes"| E["Only Terminal Rewards"]
    D -->|"No"| F["Full Step Rewards"]
    
    F --> G{{"reward_only_positive?"}}
    G -->|"Yes"| H["Filter Negative Rewards"]
    G -->|"No"| I["Keep All Rewards"]
    
    I --> J{{"reward_scale?"}}
    J -->|"Yes"| K["Apply Scaling"]
    J -->|"No"| L["Raw Rewards"]
    
    H --> J
    E --> M["Final Reward"]
    K --> M
    L --> M
```

Sources: [src/config/envs/sc2.yaml:16-23]()

## Usage Example

To use a specific StarCraft II environment configuration, you can specify it when running experiments:

```bash
# Run with default SC2 configuration (3m map)
python src/main.py --env-config=sc2

# Run with a specific map
python src/main.py --env-config=sc2 env_args.map_name=2s3z

# Run with modified reward settings
python src/main.py --env-config=sc2 env_args.reward_sparse=True env_args.reward_win=500
```

Source: [src/main.py:84]()

## Debugging and Visualization

The StarCraft II environment supports saving replay files for visualization and debugging. To enable this feature:

1. Set `replay_dir` to the directory where replays should be saved
2. Optionally set `replay_prefix` to add a prefix to replay filenames
3. The replays can be viewed using the StarCraft II client

Additionally, setting `debug` to `True` enables more verbose output about the environment state.

Sources: [src/config/envs/sc2.yaml:24-25](), [src/config/envs/sc2.yaml:32]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/.gitignore](src/.gitignore)
- [src/__init__.py](src/__init__.py)
- [src/components/__init__.py](src/components/__init__.py)

</details>



This page provides a comprehensive guide to running experiments in the PyMARL framework. It covers experiment execution, configuration, saving and loading models, and viewing results. For information about configuring algorithms, see [Algorithm Configuration](#2.2), and for details about environment setup, refer to [Environment Configuration](#2.1).

## 1. Experiment Runners

PyMARL provides different types of runners to execute experiments, each serving different purposes.

```mermaid
classDiagram
    class Runner {
        +setup()
        +run()
        +_save_results()
        +log_train_stats_t()
        +log_test_stats_t()
    }
    
    class EpisodeRunner {
        +run()
        +_run_episode()
    }
    
    class ParallelRunner {
        +run()
        +_run_parallel()
    }
    
    Runner <|-- EpisodeRunner
    Runner <|-- ParallelRunner
```

### 1.1 Episode Runner

The Episode Runner executes one episode at a time, making it simpler and easier to debug. This runner is also required for saving replays in StarCraft II.

### 1.2 Parallel Runner

The Parallel Runner runs multiple environments in parallel, which can significantly speed up training but makes debugging more challenging.

Sources: README.md

## 2. Running an Experiment

### 2.1 Basic Command Structure

To run an experiment, use the main.py script with the appropriate configuration parameters:

```
python3 src/main.py --config=<algorithm> --env-config=<environment> with env_args.map_name=<map_name>
```

For example, to run QMIX on the StarCraft II 2s3z map:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

Sources: README.md:35-39

### 2.2 Running with Docker

To run experiments using the Docker container:

```
bash run.sh $GPU python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

Replace `$GPU` with the ID of the GPU you want to use.

Sources: README.md:47-50

## 3. Experiment Workflow

The following diagram illustrates the experiment workflow in PyMARL:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant run_sequential as "run_sequential()"
    participant Runner as "Runner"
    participant mac as "Multi-Agent Controller"
    participant Env as "Environment"
    participant Learner as "Learner"
    participant ReplayBuffer as "ReplayBuffer"
    
    main->>run_sequential: Start experiment
    run_sequential->>Runner: Initialize
    
    loop For each episode
        Runner->>Env: Reset environment
        Env->>Runner: Initial state
        
        loop Until episode ends
            Runner->>mac: get_actions(state)
            mac->>Runner: Return actions
            Runner->>Env: Step(actions)
            Env->>Runner: Next state, rewards, done
            Runner->>ReplayBuffer: Store experience
            
            alt Training step
                Runner->>ReplayBuffer: Sample batch
                Runner->>Learner: train(batch)
                Learner->>mac: Update agent parameters
            end
        end
        
        Runner->>main: Log episode statistics
    end
```

The experiment workflow begins with the `main.py` script, which initializes the Runner. The Runner then manages the interaction between the environment, the Multi-Agent Controller (MAC), and the Learner. For each episode, the environment is reset, and then actions are taken until the episode ends. During training, experiences are stored in a replay buffer and used to update the agent parameters.

Sources: README.md

## 4. Saving and Loading Results

### 4.1 Saving Models

Models can be saved during training by setting the `save_model` parameter to `True` (default is `False`). The frequency of saving can be adjusted using the `save_model_interval` parameter.

Models are saved in the results directory under a folder called `models`. Each run creates a subdirectory containing models saved at different timesteps during training.

Example configuration:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z save_model=True save_model_interval=100000
```

Sources: README.md:58-60

### 4.2 Loading Models

To continue training from a saved model or to test a trained model, use the `checkpoint_path` parameter:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=results/models/qmix/2s3z/model_500000
```

Training will resume from the specified checkpoint.

Sources: README.md:64-64

## 5. Watching StarCraft II Replays

The `save_replay` option allows saving replay files for loaded models. When using this option:

1. Ensure you're using the episode runner: `runner=episode`
2. Specify a checkpoint path with `checkpoint_path`
3. Set `save_replay=True`

Example:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=results/models/qmix/2s3z/model_500000 runner=episode save_replay=True
```

Replay files will be saved in the Replay directory of StarCraft II. The saved replays can be watched by double-clicking on them or using:

```
python -m pysc2.bin.play --norender --rgb_minimap_size 0 --replay NAME.SC2Replay
```

Note: Replays cannot be watched using the Linux version of StarCraft II. Use either Mac or Windows versions.

Sources: README.md:66-76

## 6. Results and Experiment Management

```mermaid
graph TD
    RunExperiment["run_experiment()"] --> ResultsDir["Results Directory"]
    ResultsDir --> ModelsDir["models/"]
    ResultsDir --> SacredInfo["sacred/"]
    ResultsDir --> Config["config.json"]
    ResultsDir --> Stats["stats.csv"]
    
    ModelsDir --> ModelCheckpoints["model_timestamp/"]
    SacredInfo --> RunRecords["run_records"]
    SacredInfo --> ConfigBackups["config_backups"]
```

All experiment results are stored in the `Results` folder. Each experiment run creates a subdirectory containing:

- Models saved during training (if enabled)
- Sacred experiment information
- Configuration files
- Statistics in CSV format

The Sacred framework is used for experiment management, tracking configurations and results.

Sources: README.md:52

## 7. Common Experiment Parameters

The following parameters can be used to customize experiment execution:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--config` | Algorithm configuration | Required |
| `--env-config` | Environment configuration | Required |
| `env_args.map_name` | Map name for StarCraft II | Required |
| `runner` | Type of runner (episode or parallel) | parallel |
| `save_model` | Whether to save models | False |
| `save_model_interval` | Interval for saving models | 100000 |
| `checkpoint_path` | Path to load a model | None |
| `save_replay` | Whether to save StarCraft II replays | False |
| `env_args.save_replay_prefix` | Prefix for replay files | map_name |
| `test_nepisode` | Number of test episodes | 20 |
| `test_interval` | Interval for running test episodes | 10000 |

Sources: README.md

## 8. Advanced Usage

### 8.1 Using Different StarCraft II Versions

The performance of algorithms can vary between different versions of StarCraft II. The results reported in the SMAC paper use SC2.4.6.2.69232, not SC2.4.10.

To use a specific version, ensure you have that version installed and correctly configured.

### 8.2 Running on Beta Maps

The previous config files used for the SMAC Beta have the suffix `_beta`. To run experiments on beta maps:

```
python3 src/main.py --config=qmix_beta --env-config=sc2_beta with env_args.map_name=2s3z
```

Sources: README.md:1-5, README.md:54

---

# Page: Docker Support

# Docker Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [run.sh](run.sh)
- [run_interactive.sh](run_interactive.sh)

</details>



## Purpose and Overview

This document describes the Docker support provided with PyMARL, which enables consistent and reproducible execution of multi-agent reinforcement learning experiments across different environments. Docker containerization isolates dependencies and configurations, ensuring that experiments run reliably regardless of the host system.

For information on running experiments without Docker, see [Running Experiments](#5).

## Docker Image Architecture

The PyMARL Docker image includes all necessary dependencies for running the framework, including CUDA support for GPU acceleration, Python libraries, and StarCraft II integration.

```mermaid
graph TD
    subgraph "PyMARL Docker Image"
        A["nvidia/cuda:9.2-cudnn7-devel-ubuntu16.04"] --> B["Ubuntu Dependencies"]
        B --> C["Python 3 + pip"]
        C --> D["Python Libraries"]
        D --> E["PyTorch"]
        D --> F["Sacred (OxWhirl Fork)"]
        D --> G["SMAC Library"]
        
        H["Host File System Mount"] -.-> I["/pymarl Directory"]
        J["StarCraftII"] -.-> K["/pymarl/3rdparty/StarCraftII"]
    end
    
    subgraph "Key Components"
        D --> D1["numpy, scipy, pyyaml"]
        D --> D2["matplotlib, imageio"]
        D --> D3["tensorboard-logger"]
        D --> D4["pygame, jsonpickle"]
    end
```

The Docker image is built on NVIDIA's CUDA 9.2 image with cuDNN7 support, providing GPU acceleration capabilities. The image includes all necessary Python libraries for training and evaluation, including PyTorch for neural network operations and SMAC for StarCraft II multi-agent environments.

Sources: [docker/Dockerfile:1-51]()

## Building the Docker Image

To build the PyMARL Docker image:

1. Navigate to the `docker` directory within the PyMARL repository
2. Run the `build.sh` script

```bash
cd docker
./build.sh
```

This creates a Docker image tagged as `pymarl:1.0`.

Sources: [docker/build.sh:1-4]()

## Running PyMARL with Docker

PyMARL provides two scripts for running Docker containers:

1. `run.sh` - For running commands in non-interactive mode
2. `run_interactive.sh` - For running an interactive shell

### Docker Container Workflow

```mermaid
flowchart LR
    A["Host System"] --> B["run.sh GPU_ID command"]
    A --> C["run_interactive.sh GPU_ID"]
    
    subgraph "Docker Container"
        D["PyMARL Codebase"]
        E["StarCraft II"]
        F["GPU Access"]
    end
    
    B --> D
    C --> D
    D <--> E
    D <--> F
```

Both scripts:
- Mount the current directory to `/pymarl` inside the container
- Use the specified GPU ID
- Generate a unique container name
- Run as the current user to avoid permission issues

Sources: [run.sh:1-20](), [run_interactive.sh:1-20]()

### Non-Interactive Mode

Use `run.sh` to execute specific commands:

```bash
./run.sh 0 python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

This command:
- Uses GPU 0
- Runs the PyMARL framework with QMIX algorithm on the 2s3z StarCraft II map

Sources: [run.sh:1-20]()

### Interactive Mode

Use `run_interactive.sh` to get a shell in the container:

```bash
./run_interactive.sh 0 bash
```

This launches a bash shell in the container with GPU 0 accessible, allowing you to run multiple commands interactively.

Sources: [run_interactive.sh:1-20]()

## GPU Support and Handling

PyMARL's Docker scripts automatically detect whether to use `nvidia-docker` or standard `docker` based on what's available on your system. The scripts use the `NV_GPU` environment variable to specify which GPU should be used by the container.

```mermaid
flowchart TD
    A["run.sh/run_interactive.sh"] --> B{"nvidia-docker available?"}
    B -->|Yes| C["Use nvidia-docker"]
    B -->|No| D["Use standard docker"]
    C --> E["Set NV_GPU environment variable"]
    E --> F["Launch container with GPU access"]
    D --> G["Launch container without GPU acceleration"]
```

GPU selection happens by providing the GPU ID as the first argument to the run scripts. For example, to use GPU 0:

```bash
./run.sh 0 command_to_run
```

Sources: [run.sh:9-13](), [run_interactive.sh:9-13]()

## Docker Image Contents

The PyMARL Docker image includes the following components:

| Component | Description |
|-----------|-------------|
| Base Image | NVIDIA CUDA 9.2 with cuDNN7 on Ubuntu 16.04 |
| System Libraries | Build tools, wget, curl, SSL, OpenBLAS, HDF5, protobuf |
| Python | Python 3 with pip |
| Numerical Libraries | NumPy, SciPy |
| Visualization | Matplotlib, Tensorboard-logger, PyGame |
| Deep Learning | PyTorch, torchvision |
| MARL Framework | SMAC (StarCraft Multi-Agent Challenge) |
| Experiment Management | Sacred (OxWhirl fork) |

The image is configured to use `/pymarl` as the working directory, which is mounted from the host when running containers.

Sources: [docker/Dockerfile:1-51]()

## Docker Environment Variables

The Docker image includes several environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| CUDA_PATH | /usr/local/cuda | Path to CUDA installation |
| CUDA_INCLUDE_PATH | /usr/local/cuda/include | Path to CUDA header files |
| CUDA_LIBRARY_PATH | /usr/local/cuda/lib64 | Path to CUDA libraries |
| SC2PATH | /pymarl/3rdparty/StarCraftII | Path to StarCraft II installation |

Sources: [docker/Dockerfile:4-7](), [docker/Dockerfile:49]()

## Best Practices

### Resource Management

- Specify the GPU explicitly to avoid conflicts when running multiple experiments
- Use non-interactive mode for batch processing or running on remote servers
- Use interactive mode for debugging or development

### Data Persistence

- Results and logs are stored in the mounted directory, persisting after the container is stopped
- Model checkpoints are also saved to the mounted directory

### Container Cleanup

To remove containers after they complete:

```bash
docker rm $(docker ps -a -q --filter ancestor=pymarl:1.0 --filter status=exited)
```

This command removes all exited containers that were created from the PyMARL image.

---

# Page: Extending PyMARL

# Extending PyMARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/default.yaml](src/config/default.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)
- [src/modules/mixers/qmix.py](src/modules/mixers/qmix.py)

</details>



This document provides guidelines for extending the PyMARL framework with new algorithms, environments, and components. It explains the extension points available in the codebase and the steps required to integrate custom implementations. For information about running existing experiments, see [Running Experiments](#5), and for installation instructions, see [Installation](#1.1).

## Table of Contents

## 1. Extension Points Overview

PyMARL is designed with modularity in mind, offering several key extension points that allow researchers to implement and test new multi-agent reinforcement learning methods.

```mermaid
flowchart TD
    subgraph "PyMARL Extension Points"
        A["Algorithms"] --- A1["New MARL algorithm"]
        B["Learners"] --- B1["Custom learning method"]
        C["Mixers"] --- C1["Value function factorization"]
        D["Agents"] --- D1["Agent architecture"]
        E["Environments"] --- E1["New multi-agent tasks"]
        F["Runners"] --- F1["Custom episode execution"]
    end

    subgraph "Registration System"
        R["REGISTRY dictionaries"] --- R1["Component discovery"]
    end

    subgraph "Configuration"
        C2["YAML files"] --- C3["Parameter configuration"]
    end

    A --> R
    B --> R
    C --> R
    D --> R
    E --> R
    F --> R
    
    R --> C2
```

Sources: src/learners/__init__.py, src/config/default.yaml

## 2. Adding New Algorithms

PyMARL implements various MARL algorithms (QMIX, VDN, COMA, IQL, QTRAN) that can serve as templates for new algorithms. To add a new algorithm, you'll need to:

1. Create new algorithm components (learner, mixer if needed)
2. Register them in the appropriate registries
3. Create a configuration file

```mermaid
graph TD
    subgraph "Algorithm Implementation"
        A1["Create algorithm module"] --> A2["Implement learner class"]
        A2 --> A3["Implement mixer (if needed)"]
        A3 --> A4["Register components"]
    end
    
    subgraph "Configuration"
        B1["Create algorithm YAML"] --> B2["Set default parameters"]
    end
    
    A4 --> B1
    B2 --> C["Test algorithm"]
```

### 2.1 Component Registry System

PyMARL uses registry dictionaries to manage different algorithm components. When adding a new algorithm, you'll need to register your components in the appropriate registries:

```mermaid
graph LR
    subgraph "Registry System"
        L["Learners Registry"]
        M["Mixers Registry"]
        A["Agents Registry"]
        S["Schemes Registry"]
    end
    
    NewAlgorithm --> L
    NewAlgorithm --> M
    NewAlgorithm --> A
    NewAlgorithm --> S
```

For example, to register a new learner:

1. Create your learner class in a file under `src/learners/`
2. Add an import and registry entry in `src/learners/__init__.py` similar to existing entries

Sources: src/learners/__init__.py

## 3. Creating Custom Learners

Learners handle the training process for agents. Create a new learner by:

1. Creating a new class in the `src/learners/` directory
2. Implementing the required methods (initialization, training, saving/loading)
3. Registering it in `src/learners/__init__.py`

### 3.1 Learner Interface

A learner class should implement these key methods:

- `__init__(self, mac, scheme, logger, args)`: Initialize the learner with agents, data scheme, logger, and arguments
- `train(self, batch, t_env, episode_num)`: Update network parameters based on a batch of experiences
- `save_models(self, path)`: Save model parameters
- `load_models(self, path)`: Load model parameters

Example of registering a new learner:

```
# In src/learners/__init__.py
from .q_learner import QLearner
from .coma_learner import COMALearner
from .qtran_learner import QLearner as QTranLearner
from .my_new_learner import MyNewLearner  # Import your new learner

REGISTRY = {}

REGISTRY["q_learner"] = QLearner
REGISTRY["coma_learner"] = COMALearner
REGISTRY["qtran_learner"] = QTranLearner
REGISTRY["my_new_learner"] = MyNewLearner  # Register your new learner
```

Sources: src/learners/__init__.py

## 4. Implementing Custom Mixers

Mixers combine individual agent values into a team value. The QMIX and VDN algorithms use mixers to factorize the joint action-value function.

### 4.1 Mixer Interface

A mixer should implement:

- `__init__(self, args)`: Initialize the mixer with arguments
- `forward(self, agent_qs, states)`: Combine individual agent values based on the global state

```mermaid
graph TD
    subgraph "Mixer Structure"
        A["__init__(args)"] --> B["Setup network layers"]
        C["forward(agent_qs, states)"] --> D["Combine values"]
    end
    
    subgraph "Example: QMIX Mixer"
        Q1["Hypernetworks generate weights"]
        Q2["Monotonic constraints"]
        Q3["State-dependent mixing"]
    end
    
    D --> Q1
    D --> Q2
    D --> Q3
```

Example from QMIX mixer implementation:

The QMixer class in [src/modules/mixers/qmix.py:7-60]() demonstrates how to implement a mixer with state-dependent weights generated by hypernetworks.

Sources: src/modules/mixers/qmix.py

## 5. Creating Custom Agents

Agents define the policy or value network architecture. The default agent in PyMARL is an RNN-based agent.

### 5.1 Agent Interface

A custom agent should implement:

- `__init__(self, input_shape, args)`: Initialize the agent with input dimensions and arguments
- `forward(self, inputs, hidden_state)`: Process inputs to produce actions or values
- `init_hidden(self, batch_size)`: Initialize the hidden state

### 5.2 Agent Registration

Register your agent in the agent registry similar to learners and mixers.

## 6. Adding New Environments

PyMARL primarily works with the StarCraft II environment but can be extended to support other environments.

### 6.1 Environment Wrapper Requirements

To add a new environment:

1. Create a wrapper class in `src/envs/` that implements the required interface
2. Register it in the environment registry
3. Create a configuration file in `src/config/envs/`

### 6.2 Environment Interface

An environment wrapper should implement:

- `__init__(self, **kwargs)`: Initialize the environment
- `reset(self)`: Reset the environment and return the initial state
- `step(self, actions)`: Execute actions and return next state, rewards, done flags
- `get_obs(self)`: Return current observations
- `get_state(self)`: Return global state if available
- `get_avail_actions(self)`: Return available actions for each agent
- `get_stats(self)`: Return environment statistics

## 7. Configuration for Extensions

Each new component requires proper configuration. Configuration files are YAML-based and stored in the `src/config/` directory.

### 7.1 Algorithm Configuration

Create a YAML file for your algorithm in `src/config/algs/` that specifies:

- Learning parameters
- Network architecture
- Component selections

Example structure based on default.yaml:

```yaml
# For a new algorithm named "my_algo"
# src/config/algs/my_algo.yaml
name: "my_algo"

# Algorithm-specific parameters
learner: "my_new_learner"
mixer: "my_mixer"  # If applicable
agent: "rnn"  # Or your custom agent

# Learning hyperparameters
lr: 0.001
optimizer: "adam"
epsilon_start: 1.0
epsilon_finish: 0.05
epsilon_anneal_time: 50000

# Architecture parameters
hidden_dim: 64
mixing_embed_dim: 32
```

Sources: src/config/default.yaml

### 7.2 Environment Configuration

Similarly, create a YAML file for your environment in `src/config/envs/` specifying environment-specific parameters.

## 8. Best Practices for Extensions

1. **Follow existing patterns**: Use existing implementations as templates
2. **Test incrementally**: Implement and test one component at a time
3. **Maintain compatibility**: Ensure new components work with existing framework
4. **Document thoroughly**: Include comments and documentation for your extensions
5. **Version control**: Create branches for new features

```mermaid
graph TD
    subgraph "Extension Development Process"
        A["Study existing code"] --> B["Design extension"]
        B --> C["Implement components"]
        C --> D["Create configurations"]
        D --> E["Test with simple scenarios"]
        E --> F["Integrate with framework"]
        F --> G["Document & contribute"]
    end
```

## 9. Debugging Extensions

When implementing extensions, common issues include:

1. **Registration errors**: Ensure components are properly registered in the appropriate registry
2. **Configuration errors**: Verify that all required parameters are specified in configuration files
3. **Interface mismatches**: Make sure your components implement all required methods with the correct signatures
4. **Tensor dimension errors**: Check tensor shapes carefully, especially between agents and mixers

Use PyTorch's debugging tools and PyMARL's logging system to diagnose issues.

## 10. Example: Adding a New Algorithm

Here's a simplified workflow for adding a new algorithm:

```mermaid
graph TD
    A["Create learner class"] --> B["Implement algorithm logic"]
    B --> C["Create mixer (if needed)"]
    C --> D["Register components in registries"]
    D --> E["Create configuration file"]
    E --> F["Test algorithm"]
    
    subgraph "Implementation Details"
        B1["Define forward pass"]
        B2["Implement loss function"]
        B3["Define update rule"]
    end
    
    B --> B1
    B --> B2
    B --> B3
```

Start by studying similar algorithms as reference. For example, if your algorithm is Q-learning based, start with the QLearner implementation.

## Conclusion

PyMARL's modular architecture makes it flexible for implementing and testing new MARL algorithms. By following the patterns established in the codebase, you can extend various components to implement your custom algorithms, environments, or agent architectures.