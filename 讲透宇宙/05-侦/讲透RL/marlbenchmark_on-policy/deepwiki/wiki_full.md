# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to the On-Policy Multi-Agent Reinforcement Learning (MARL) framework, which primarily implements MAPPO (Multi-Agent Proximal Policy Optimization) and its variants. The codebase represents an implementation of the algorithms described in the paper "The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games".

## Purpose and Scope

The On-Policy repository is designed to:

1. Provide implementations of multi-agent reinforcement learning algorithms, with a focus on MAPPO
2. Support various cooperative multi-agent environments 
3. Enable both centralized and decentralized training approaches
4. Serve as a research platform for advancing MARL techniques

For detailed installation instructions, see [Installation & Requirements](#1.1).

## System Architecture Overview

The system follows a modular design with several key components:

```mermaid
graph TD
    subgraph "Training System"
        Scripts["Training Scripts"]
        Runners["Runner Classes"]
        Config["Configuration System"]
    end
    
    subgraph "Core Components"
        Algorithms["Algorithm Implementations"]
        Policies["Policy Networks"]
        ReplayBuffers["Replay Buffers"]
    end
    
    subgraph "Environment Interfaces"
        EnvWrappers["Environment Wrappers"]
        SMAC["StarCraft II (SMAC)"]
        MPE["Multi-Particle Environments"]
        Hanabi["Hanabi"]
        GRF["Google Research Football"]
    end
    
    Scripts --> Config
    Scripts --> Runners
    Runners --> Algorithms
    Runners --> EnvWrappers
    Runners --> ReplayBuffers
    Algorithms --> Policies
    EnvWrappers --> SMAC
    EnvWrappers --> MPE
    EnvWrappers --> Hanabi
    EnvWrappers --> GRF
```

Sources: [README.md:25-38]()

## Supported Algorithms

The codebase implements several MARL algorithms:

1. **MAPPO (Multi-Agent PPO)**: The primary algorithm with both recurrent and non-recurrent variants
2. **HAPPO (Heterogeneous-Agent PPO)**: An extension for heterogeneous agent settings
3. **HATRPO (Heterogeneous-Agent TRPO)**: TRPO variant for heterogeneous agents
4. **MAT (Multi-Agent Transformer)**: Transformer-based architecture for MARL

```mermaid
graph TD
    subgraph "Algorithm Selection"
        AlgoSelect["algorithm_name parameter"]
    end
    
    subgraph "Algorithm Variants"
        RMAPPO["rmappo: Recurrent MAPPO"]
        MAPPO["mappo: Non-recurrent MAPPO"]
        IPPO["ippo: Independent PPO"]
        HAPPO["happo/hatrpo: Heterogeneous agents"]
        MAT["mat/mat_dec: Transformer policy"]
    end
    
    AlgoSelect --> RMAPPO
    AlgoSelect --> MAPPO
    AlgoSelect --> IPPO
    AlgoSelect --> HAPPO
    AlgoSelect --> MAT
    
    RMAPPO --> |"use_recurrent_policy=True"| PolicyNetwork["Policy Network"]
    MAPPO --> |"use_recurrent_policy=False"| PolicyNetwork
    IPPO --> |"use_centralized_V=False"| PolicyNetwork
    HAPPO --> |"Uses SeparatedRunner"| PolicyNetwork
    MAT --> |"Transformer architecture"| PolicyNetwork
```

Sources: [README.md:7-11](), [README.md:23-24]()

## Supported Environments

The framework supports multiple cooperative multi-agent environments:

| Environment | Description | Key Features |
|-------------|-------------|--------------|
| StarCraftII (SMAC) | StarCraft Multi-Agent Challenge | Micromanagement scenarios with partial observability |
| SMAC v2 | Updated version of SMAC | Environment distributions and expanded capabilities |
| Multi-Particle Environments (MPEs) | Simple 2D physics scenarios | Includes spread, speaker-listener, and reference scenarios |
| Hanabi | Cooperative card game | Partial observability and implicit communication |
| Google Research Football (GRF) | Football (soccer) simulator | Complex team coordination in dynamic environment |

Sources: [README.md:14-20](), [README.md:95-100]()

## Training Pipeline

The training pipeline follows this sequence:

```mermaid
sequenceDiagram
    participant Scripts as "Training Scripts"
    participant Runner as "Runner"
    participant Env as "Environment"
    participant Policy as "Policy Network"
    participant Buffer as "Replay Buffer"
    
    Scripts->>Runner: Initialize with config
    Runner->>Env: Create environment
    Runner->>Policy: Initialize policy network
    Runner->>Buffer: Create replay buffer
    
    loop Training Loop
        Runner->>Env: Reset environment
        loop Episode
            Runner->>Policy: Get actions
            Policy-->>Runner: Return actions
            Runner->>Env: Execute actions
            Env-->>Runner: Return observations/rewards
            Runner->>Buffer: Store experiences
        end
        Runner->>Buffer: Compute returns & advantages
        Runner->>Policy: Update policy (PPO updates)
        
        alt Evaluation Interval
            Runner->>Env: Evaluate current policy
        end
        
        alt Save Interval
            Runner->>Runner: Save model checkpoint
        end
    end
```

Sources: [README.md:30-34]()

## Key Components in Detail

### Actor-Critic Architecture

MAPPO uses an actor-critic architecture implemented as follows:

```mermaid
graph TD
    subgraph "R_MAPPOPolicy"
        Actor["R_Actor"]
        Critic["R_Critic"]
    end
    
    subgraph "Actor Components"
        BaseNet1["Base Network"] --> RNN1["RNN Layer"]
        RNN1 --> ActionDist["Action Distribution"]
        ActionDist --> Categorical["Categorical"]
        ActionDist --> Gaussian["DiagGaussian"]
        ActionDist --> Bernoulli["Bernoulli"]
    end
    
    subgraph "Critic Components"
        BaseNet2["Base Network"] --> RNN2["RNN Layer"]
        RNN2 --> ValueOut["Value Output"]
    end
    
    Actor --> BaseNet1
    Critic --> BaseNet2
```

Sources: [README.md:25-32]()

### Training Configuration

The codebase uses a centralized configuration system with command-line arguments to customize training:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `--algorithm_name` | Algorithm selection | rmappo, mappo, ippo, happo, hatrpo, mat |
| `--env_name` | Environment selection | SMAC, MPE, Hanabi, GRF |
| `--share_policy` | Whether to use shared policy | True (centralized), False (decentralized) |
| `--use_centralized_V` | Whether to use centralized value function | True (MAPPO), False (IPPO) |
| `--use_recurrent_policy` | Whether to use RNN in policy | True (rmappo), False (mappo) |

Sources: [README.md:37-38](), [README.md:105-111]()

### Training and Evaluation Scripts

The repository provides ready-to-use scripts for training and evaluation:

- Training scripts located in `scripts/` folder with naming convention `train_<algo>_<environment>.sh`
- Python training scripts can be found in `scripts/train/` folder
- Evaluation scripts, like `eval_hanabi_forward.sh` for Hanabi

Results are stored in `scripts/results/` and can be visualized using either Weights & Biases or Tensorboard.

Sources: [README.md:34-35](), [README.md:105-114]()

## Environment Integration

The framework integrates with multiple environments through dedicated wrapper classes:

```mermaid
graph TD
    subgraph "Environment Wrapper System"
        EnvWrapper["Base Environment Wrapper"]
        
        SMAC_Wrapper["StarCraftEnv"] 
        MPE_Wrapper["MPEEnv"]
        Hanabi_Wrapper["HanabiEnv"]
        GRF_Wrapper["GRFEnv"]
        
        EnvWrapper --> SMAC_Wrapper
        EnvWrapper --> MPE_Wrapper
        EnvWrapper --> Hanabi_Wrapper
        EnvWrapper --> GRF_Wrapper
    end
    
    subgraph "StarCraft Components"
        SMAC_Wrapper --> SMACEnv["SMAC"]
        SMAC_Wrapper --> SMACv2Env["SMACv2"]
        SMAC_Wrapper --> StarCraft2v2["StarCraft2v2"]
    end
    
    subgraph "MPE Components"
        MPE_Wrapper --> Spread["simple_spread"]
        MPE_Wrapper --> SpeakerListener["simple_speaker_listener"]
        MPE_Wrapper --> Reference["simple_reference"]
    end
```

Sources: [README.md:28-29](), [README.md:95-100]()

## Centralized vs. Decentralized Approaches

The framework supports two fundamental approaches to multi-agent learning:

```mermaid
graph TD
    subgraph "Training Approaches"
        Config["Configuration"]
        Config --> |"share_policy=True"| Shared["Shared Policy"]
        Config --> |"share_policy=False"| Separated["Separated Policy"]
    end
    
    subgraph "Runners"
        Shared --> SharedRunner["Shared Runner"]
        Separated --> SeparatedRunner["Separated Runner"]
    end
    
    subgraph "Buffer Types"
        SharedRunner --> SharedBuffer["SharedReplayBuffer"]
        SeparatedRunner --> SeparatedBuffer["SeparatedReplayBuffer"]
    end
    
    subgraph "Policy Types"
        SharedRunner --> |"One policy for all agents"| CentralizedPolicy["Centralized Policy"]
        SeparatedRunner --> |"Different policy per agent"| DecentralizedPolicy["Decentralized Policies"]
    end
```

Sources: [README.md:23-24](), [README.md:30-31]()

## Getting Started

To use this codebase, follow these steps:

1. Install the necessary dependencies (see [Installation & Requirements](#1.1))
2. Configure the experiment using the configuration parameters
3. Run one of the provided training scripts or create your own
4. Visualize results using Weights & Biases or Tensorboard

For detailed examples and configurations specific to different environments, see the Training & Evaluation section.

Sources: [README.md:41-58](), [README.md:105-112]()

---

# Page: Installation & Requirements

# Installation & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for setting up the on-policy Multi-Agent Reinforcement Learning (MARL) environment, including installing all dependencies and configuring the supported environments. For information about how to use the configuration system after installation, see [Configuration System](#1.2).

## System Overview

The on-policy repository implements several Multi-Agent Reinforcement Learning algorithms with a focus on MAPPO (Multi-Agent Proximal Policy Optimization). Before diving into installation, it's helpful to understand the components that will be installed:

**System Components Overview**

```mermaid
graph TD
    subgraph "On-Policy MARL Framework"
        Algorithms[Algorithms]
        Environments[Environments]
        Runners[Runners]
        Utils[Utilities]
    end
    
    Algorithms --> MAPPO["MAPPO (main)"]
    Algorithms --> HAPPO["HAPPO"]
    Algorithms --> HATRPO["HATRPO"]
    Algorithms --> MAT["Multi-Agent Transformer"]
    
    Environments --> SC2["StarCraft II"]
    Environments --> MPE["Multi-Particle Env"]
    Environments --> Hanabi["Hanabi"]
    Environments --> GRF["Google Research Football"]
    Environments --> SMACV2["SMAC V2"]
    
    Runners --> SharedRunner["SharedRunner (Centralized)"]
    Runners --> SeparatedRunner["SeparatedRunner (Decentralized)"]
    
    Utils --> ReplayBuffer["ReplayBuffer"]
    Utils --> ValueNorm["ValueNorm"]
```

Sources: [README.md:14-20]()

## Prerequisites

Before installing the on-policy repository, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | Version 3.6.1 |
| CUDA      | CUDA 10.1 (for GPU support, can be adapted to other versions) |
| OS        | Linux (recommended, most testing done on Linux) |
| Storage   | ~10GB (including environments) |

Sources: [README.md:41-47]()

## Base Installation

Follow these steps to set up the base environment:

**Installation Process**

```mermaid
flowchart TD
    A["Create conda environment"] --> B["Install PyTorch"]
    B --> C["Install on-policy package"]
    C --> D["Install environment-specific dependencies"]
    D --> E["Verify installation"]
```

### 1. Create a conda environment

```bash
conda create -n marl python==3.6.1
conda activate marl
```

### 2. Install PyTorch

For CUDA 10.1:

```bash
pip install torch==1.5.1+cu101 torchvision==0.6.1+cu101 -f https://download.pytorch.org/whl/torch_stable.html
```

For other CUDA versions, please refer to the [PyTorch website](https://pytorch.org/get-started/locally/).

### 3. Install on-policy package

```bash
cd on-policy
pip install -e .
```

### 4. Install dependencies

The repository provides a `requirements.txt` file, but it may contain redundant packages. It's recommended to install packages as needed when you encounter missing dependencies.

Sources: [README.md:41-58]()

## Environment-Specific Installation

Each supported environment requires additional setup steps:

**Environment Setup Flowchart**

```mermaid
flowchart TD
    A["Choose environments to install"] --> B{"Which environment?"}
    B -->|"StarCraft II"| C["Install StarCraft II"]
    B -->|"Hanabi"| D["Install Hanabi"]
    B -->|"MPE"| E["Install MPE dependencies"]
    B -->|"GRF"| F["Install Google Research Football"]
    B -->|"SMAC V2"| G["Install SMAC V2"]
    
    C --> C1["Download SC2.4.10.zip"]
    C1 --> C2["Set SC2PATH environment variable"]
    C2 --> C3["Download SMAC Maps"]
    C3 --> C4["Configure stableid.json"]
    
    D --> D1["Install CFFI"]
    D1 --> D2["Build Hanabi from source"]
    
    E --> E1["Install Seaborn"]
    
    F --> F1["Follow GRF repository instructions"]
    
    G --> G1["Ensure 32x32_flat.SC2Map exists"]
```

### StarCraft II Environment

1. Download [StarCraft II 4.10](http://blzdistsc2-a.akamaihd.net/Linux/SC2.4.10.zip)
2. Unzip the archive (password: `iagreetotheeula`)
3. Set the environment variable:
   ```bash
   echo "export SC2PATH=~/StarCraftII/" >> ~/.bashrc
   source ~/.bashrc
   ```
4. Download SMAC Maps and move them to `~/StarCraftII/Maps/`
5. For stable IDs, copy `stableid.json` from [s2client-proto](https://github.com/Blizzard/s2client-proto) to `~/StarCraftII/`

For SMAC v2, ensure you have the `32x32_flat.SC2Map` map file in your `SMAC_Maps` folder.

Sources: [README.md:60-74]()

### Hanabi Environment

The Hanabi environment code has been modified from the original open-source version to be compatible with the algorithms in this repository.

1. Install CFFI:
   ```bash
   pip install cffi
   ```
2. Build from source:
   ```bash
   cd envs/hanabi
   mkdir build & cd build
   cmake ..
   make -j
   ```

Sources: [README.md:76-85]()

### Multi-Particle Environment (MPE)

MPE requires the Seaborn package for visualization:

```bash
pip install seaborn
```

The repository supports three cooperative MPE scenarios:
- simple_spread
- simple_speaker_listener (referred to as 'Comm' in the paper)
- simple_reference

Sources: [README.md:88-100]()

### Google Research Football (GRF)

For GRF, follow the installation instructions in the official [football repository](https://github.com/google-research/football/blob/master/README.md).

Sources: [README.md:102-103]()

## Dependency Relationships

The following diagram illustrates the key dependency relationships in the on-policy codebase:

```mermaid
graph TD
    subgraph "Core Dependencies"
        Python["Python 3.6.1"]
        PyTorch["PyTorch 1.5.1"]
        NumPy["NumPy"]
        CUDA["CUDA 10.1 (for GPU)"]
    end
    
    subgraph "Environment Dependencies"
        SC2["StarCraftII 4.10"]
        PySC2["PySC2"]
        SC2Proto["S2ClientProtocol"]
        HanabiLib["Hanabi Library"]
        CFFI["CFFI"]
        MPEDeps["Seaborn"]
        GRFDeps["Football Environment"]
    end
    
    subgraph "Visualization Tools"
        WandB["Weights & Biases"]
        Tensorboard["TensorboardX"]
    end
    
    OnPolicy["On-Policy Package"] --> Python
    OnPolicy --> PyTorch
    PyTorch --> CUDA
    OnPolicy --> NumPy
    
    OnPolicy --> SC2
    SC2 --> PySC2
    SC2 --> SC2Proto
    
    OnPolicy --> HanabiLib
    HanabiLib --> CFFI
    
    OnPolicy --> MPEDeps
    OnPolicy --> GRFDeps
    
    OnPolicy --> WandB
    OnPolicy --> Tensorboard
```

Sources: [requirements.txt:1-147](), [environment.yaml:1-197]()

## Verification

To verify your installation, you can run a simple training script:

```bash
cd onpolicy/scripts
chmod +x ./train_mpe.sh
./train_mpe.sh
```

This will start training on the MPE environment using default parameters. If the script runs without errors, your installation is successful.

Results will be stored in the `scripts/results` directory. The repository uses Weights & Biases as the default visualization platform. To use Tensorboard instead, add the `--use_wandb` flag to your command.

Sources: [README.md:105-112]()

## Troubleshooting

If you encounter issues during installation:

1. **Missing dependencies**: Install packages as needed when you encounter errors about missing modules.
2. **CUDA version mismatch**: Adjust the PyTorch installation command for your specific CUDA version.
3. **StarCraft II issues**: Ensure the SC2PATH environment variable is correctly set and the required map files are in the correct location.
4. **Hanabi build errors**: Make sure you have all the necessary build tools (gcc, cmake, make) installed.

For more detailed debugging and assistance, refer to the repository's [GitHub issues page](https://github.com/marlbenchmark/on-policy/issues).

Sources: [README.md:58-58]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/config.py](onpolicy/config.py)
- [requirements.txt](requirements.txt)

</details>



This document explains the configuration system used in the On-Policy MARL framework. The configuration system provides a centralized way to control various aspects of algorithm behavior, environment settings, network architecture, and training parameters. It serves as the entry point for customizing training runs, evaluations, and environment interactions.

For information about training scripts and execution, see [Training Pipeline](#2.1).

## Overview

The configuration system in this codebase is built on Python's `argparse` library and centralizes all parameters needed for training and evaluation. It allows users to customize various aspects of their experiments via command-line arguments or configuration files. The configuration parameters are organized into logical categories such as algorithm settings, environment parameters, network architecture, optimization parameters, and more.

```mermaid
graph TD
    A["Command-line Arguments"] --> B["Config Parser"]
    C["Default Values"] --> B
    B --> D["Configuration Object"]
    D --> E["Training Scripts"]
    D --> F["Runner System"]
    D --> G["Algorithm Selection"]
    D --> H["Environment Setup"]
    D --> I["Network Architecture"]
    D --> J["Optimization Parameters"]
```

Sources: [onpolicy/config.py:1-20]()

## Parameter Categories

The configuration system organizes parameters into logical categories to make them easier to understand and manage. Below is an overview of the main parameter categories:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        A["Preparation Parameters"] 
        B["Environment Parameters"]
        C["Replay Buffer Parameters"]
        D["Network Parameters"]
        E["Optimizer Parameters"]
        F["Algorithm-specific Parameters"]
        G["Run Parameters"]
        H["Save & Log Parameters"]
        I["Evaluation Parameters"]
        J["Render Parameters"]
        K["Pretrained Parameters"]
    end
```

Sources: [onpolicy/config.py:4-155]()

### Preparation Parameters

These parameters control basic experiment setup, hardware utilization, and experiment identification:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `algorithm_name` | Algorithm to use (rmappo, mappo, happo, hatrpo, mat, mat_dec) | mappo |
| `experiment_name` | Identifier for the experiment | check |
| `seed` | Random seed for reproducibility | 1 |
| `cuda` | Whether to use GPU for training | True |
| `n_training_threads` | Number of training threads | 1 |
| `n_rollout_threads` | Number of parallel environments for rollouts | 32 |
| `num_env_steps` | Total environment steps to train on | 10e6 |
| `use_wandb` | Whether to use Weights & Biases for logging | True |

Sources: [onpolicy/config.py:160-179]()

### Environment Parameters

These parameters specify which environment to use and how to configure it:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `env_name` | Name of the environment (StarCraft2, MPE, etc.) | StarCraft2 |
| `use_obs_instead_of_state` | Whether to use local observations instead of global state | False |

Sources: [onpolicy/config.py:182-184]()

### Network Parameters

These parameters control the neural network architecture used for policies and value functions:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `share_policy` | Whether agents share the same policy network | True |
| `use_centralized_V` | Whether to use centralized value function | True |
| `hidden_size` | Dimension of hidden layers | 64 |
| `layer_N` | Number of layers for networks | 1 |
| `use_ReLU` | Whether to use ReLU activation (otherwise Tanh) | True |
| `use_popart` | Whether to use PopArt reward normalization | False |
| `use_feature_normalization` | Whether to use layer normalization for inputs | True |
| `use_orthogonal` | Whether to use orthogonal initialization | True |
| `use_recurrent_policy` | Whether to use RNN-based policy | True |
| `recurrent_N` | Number of recurrent layers | 1 |
| `data_chunk_length` | Sequence length for training recurrent policies | 10 |

Sources: [onpolicy/config.py:191-221]()

### Optimizer Parameters

These parameters control the optimization process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lr` | Learning rate | 5e-4 |
| `critic_lr` | Critic learning rate | 5e-4 |
| `opti_eps` | RMSprop optimizer epsilon | 1e-5 |
| `weight_decay` | Weight decay coefficient | 0 |

Sources: [onpolicy/config.py:224-230]()

### PPO Parameters

These parameters are specific to the PPO algorithm:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ppo_epoch` | Number of PPO epochs per update | 15 |
| `clip_param` | PPO clip parameter | 0.2 |
| `num_mini_batch` | Number of minibatches for PPO | 1 |
| `entropy_coef` | Entropy coefficient | 0.01 |
| `value_loss_coef` | Value loss coefficient | 1 |
| `max_grad_norm` | Maximum norm of gradients | 10.0 |
| `gamma` | Discount factor | 0.99 |
| `gae_lambda` | GAE lambda parameter | 0.95 |
| `use_gae` | Whether to use Generalized Advantage Estimation | True |
| `use_huber_loss` | Whether to use Huber loss for value function | True |
| `huber_delta` | Coefficient of Huber loss | 10.0 |

Sources: [onpolicy/config.py:241-270]()

## Configuration Flow

The following diagram illustrates how configuration parameters flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant Config as "config.py"
    participant Runner as "Runner Classes"
    participant Env as "Environments"
    participant Algo as "Algorithms"
    participant Network as "Neural Networks"
    
    User->>Config: Command-line arguments
    Config->>Config: Parse arguments
    Config->>Config: Set default values
    Config->>Runner: Initialize with parsed args
    Runner->>Env: Configure environment with params
    Runner->>Algo: Initialize algorithm with params
    Algo->>Network: Configure network architecture
    Network->>Network: Set up layers based on params
    Runner->>Runner: Configure training parameters
```

Sources: [onpolicy/config.py:1-307]()

## Integration with Training Scripts

The configuration system is the central connection point between training scripts and the underlying components. When a user runs a training script, the configuration is passed to the appropriate runner, which then configures algorithms, environments, and networks.

```mermaid
graph TD
    subgraph "Training Scripts"
        A["train_mpe.py"]
        B["train_smac.py"]
        C["train_hanabi.py"]
        D["train_grf.py"]
    end
    
    subgraph "Configuration System"
        E["config.py"]
        F["get_config()"]
        G["argparse.ArgumentParser"]
    end
    
    subgraph "Runner System"
        H["MPERunner"]
        I["SMACRunner"]
        J["HanabiRunner"]
        K["GRFRunner"]
    end
    
    A -->|"imports"| E
    B -->|"imports"| E
    C -->|"imports"| E
    D -->|"imports"| E
    
    E -->|"defines"| F
    F -->|"creates"| G
    
    A -->|"instantiates"| H
    B -->|"instantiates"| I
    C -->|"instantiates"| J
    D -->|"instantiates"| K
    
    H -->|"configured by"| G
    I -->|"configured by"| G
    J -->|"configured by"| G
    K -->|"configured by"| G
```

Sources: [onpolicy/config.py:1-307](), [README.md:22-38]()

## Algorithm Selection Mechanism

The configuration system handles algorithm selection through the `algorithm_name` parameter. This parameter determines which algorithm implementation to use and sets related parameters accordingly:

```mermaid
graph TD
    A["algorithm_name parameter"] -->|"rmappo"| B["MAPPO with RNN"]
    A -->|"mappo"| C["MAPPO without RNN"]
    A -->|"happo"| D["HAPPO"]
    A -->|"hatrpo"| E["HATRPO"]
    A -->|"mat"| F["Multi-Agent Transformer"]
    A -->|"mat_dec"| G["Decentralized MAT"]
    
    B -->|"sets"| H["use_recurrent_policy=True"]
    C -->|"sets"| I["use_recurrent_policy=False"]
    D -->|"uses"| J["SeparatedRunner"]
    E -->|"uses"| J
    F -->|"uses"| K["Transformer policy"]
    G -->|"uses"| L["Decentralized Transformer"]
```

Sources: [onpolicy/config.py:160-162]()

## Usage Examples

The configuration system can be used both programmatically and via command-line arguments. Here's an example of how to use the command-line interface:

```bash
python train_smac.py --algorithm_name=rmappo --env_name=StarCraft2 --map_name=3m \
    --n_rollout_threads=16 --num_mini_batch=1 --episode_length=100 --num_env_steps=10000000 \
    --ppo_epoch=5 --use_ReLU --use_recurrent_policy
```

This command would train an RMAPPO agent on the StarCraft2 3m map with the specified parameters.

Sources: [README.md:105-111]()

## Environment-Specific Parameters

While the configuration system defines many common parameters, each environment may have its own specific parameters defined in their respective scripts. For example, StarCraft II has specific parameters for map selection, reward scaling, and other environment-specific features.

The configuration parser is designed to be extensible, allowing environment-specific runner scripts to add their own parameters as needed.

Sources: [README.md:15-20](), [onpolicy/config.py:182-184]()

## Best Practices

When using the configuration system, consider the following best practices:

1. **Use scripts folder**: Pre-configured scripts for common scenarios are available in the `scripts/` directory
2. **Environment considerations**: Different environments may require different hyperparameters
3. **Algorithm selection**: Choose the appropriate algorithm for your task (MAPPO for most cooperative tasks)
4. **Logging**: Use Weights & Biases (`--use_wandb`) for better experiment tracking
5. **Reproducibility**: Always set a seed (`--seed`) for reproducible results

Sources: [README.md:32-38]()

## Related Features

The configuration system interfaces with several other subsystems:

- **Logging**: Controls what data is logged and where (Weights & Biases or TensorBoard)
- **Evaluation**: Controls when and how model evaluation occurs
- **Rendering**: Controls visualization of environment and agent behavior
- **Checkpointing**: Controls model saving and loading

For more details on these features, see [Training & Evaluation](#5).

Sources: [onpolicy/config.py:276-293]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/runner/separated/base_runner.py](onpolicy/runner/separated/base_runner.py)
- [onpolicy/runner/shared/base_runner.py](onpolicy/runner/shared/base_runner.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical overview of the on-policy Multi-Agent Reinforcement Learning (MARL) system architecture. It covers the core components and their relationships, focusing on how they interact to implement algorithms such as MAPPO (Multi-Agent Proximal Policy Optimization). For information about specific algorithms, see [Algorithms](#3), and for detailed training procedures, see [Training Pipeline](#2.1).

## Core Architecture Components

The codebase follows a modular design with four main component types:

1. **Runners:** Manage the training/evaluation process and orchestrate component interactions
2. **Algorithms:** Implement reinforcement learning algorithms (MAPPO, HAPPO, etc.)
3. **Environments:** Provide interfaces to various multi-agent environments
4. **Utilities:** Support functionality such as replay buffers and value normalization

```mermaid
graph TD
    subgraph "Component Hierarchy"
        Scripts["Training Scripts"]
        Runners["Runners"]
        Algorithms["Algorithms"]
        Environments["Environments"]
        Utilities["Utilities"]
        
        Scripts --> Runners
        Runners --> Algorithms
        Runners --> Environments
        Algorithms --> Utilities
    end

    subgraph "Code Structure"
        BaseRunner["base_runner.py"]
        RMAPPO["r_mappo.py"]
        RMAPPOPolicy["rMAPPOPolicy.py"]
        SharedBuffer["shared_buffer.py"]
        SeparatedBuffer["separated_buffer.py"]
        ValueNorm["valuenorm.py"]
        
        BaseRunner --> |"initializes"| RMAPPO
        RMAPPO --> |"trains"| RMAPPOPolicy
        BaseRunner --> |"uses"| SharedBuffer
        BaseRunner --> SeparatedBuffer
        RMAPPO --> |"uses"| ValueNorm
    end
```

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/algorithms/r_mappo/r_mappo.py](), [onpolicy/utils/valuenorm.py](), [README.md]()

## Runner System

The Runner component is the central orchestrator responsible for training and evaluation. There are two types of runners:

1. **SharedRunner:** Uses a single policy for all agents (centralized training)
2. **SeparatedRunner:** Uses separate policies for each agent (decentralized training)

```mermaid
graph TD
    subgraph "Runner Hierarchy"
        BaseRunner["Runner (Abstract Base)"]
        SharedRunner["SharedRunner"]
        SeparatedRunner["SeparatedRunner"]
        
        BaseRunner --> SharedRunner
        BaseRunner --> SeparatedRunner
    end

    subgraph "Runner API"
        run["run()"]
        warmup["warmup()"]
        collect["collect(step)"]
        insert["insert(data)"]
        compute["compute()"]
        train["train()"]
        save["save()"]
        
        BaseRunner --> run
        BaseRunner --> warmup
        BaseRunner --> collect
        BaseRunner --> insert
        BaseRunner --> compute
        BaseRunner --> train
        BaseRunner --> save
    end
```

Each Runner initializes several key components:
- Environment(s) for training and evaluation
- Policy network(s) based on selected algorithm
- Replay buffer for storing training data
- Trainer for policy updates

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/runner/separated/base_runner.py]()

## Algorithm System

The main algorithm is MAPPO (Multi-Agent PPO), implemented in the `R_MAPPO` class. The algorithm system handles policy training and updates.

```mermaid
graph TD
    subgraph "R_MAPPO Components"
        RMAPPO["R_MAPPO (Trainer)"]
        RMAPPOPolicy["R_MAPPOPolicy"]
        
        RMAPPO --> |"trains"| RMAPPOPolicy
        RMAPPOPolicy --> Actor["Actor Network"]
        RMAPPOPolicy --> Critic["Critic Network"]
    end

    subgraph "Training Methods"
        train["train(buffer)"]
        ppo_update["ppo_update(sample)"]
        cal_value_loss["cal_value_loss()"]
        
        train --> ppo_update
        ppo_update --> cal_value_loss
    end
```

The `R_MAPPO` class contains the following key methods:
- `train(buffer)`: Performs policy updates using data from the replay buffer
- `ppo_update(sample)`: Updates actor and critic networks using PPO algorithm
- `cal_value_loss()`: Calculates value function loss for critic updates

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:8-233]()

## Replay Buffer System

The replay buffer system stores and processes experiences for training. There are two types of buffers:

1. **SharedReplayBuffer:** Used with SharedRunner for centralized training
2. **SeparatedReplayBuffer:** Used with SeparatedRunner for decentralized training

```mermaid
graph TD
    subgraph "Buffer Components"
        Buffer["ReplayBuffer"]
        SharedBuffer["SharedReplayBuffer"]
        SeparatedBuffer["SeparatedReplayBuffer"]
        
        Buffer --> SharedBuffer
        Buffer --> SeparatedBuffer
    end

    subgraph "Buffer Storage"
        obs["observations"]
        share_obs["shared_observations"]
        rewards["rewards"]
        actions["actions"]
        masks["masks"]
        value_preds["value_predictions"]
        returns["returns"]
        
        Buffer --> obs
        Buffer --> share_obs
        Buffer --> rewards
        Buffer --> actions
        Buffer --> masks
        Buffer --> value_preds
        Buffer --> returns
    end

    subgraph "Buffer Methods"
        compute_returns["compute_returns()"]
        feed_forward_generator["feed_forward_generator()"]
        recurrent_generator["recurrent_generator()"]
        
        Buffer --> compute_returns
        Buffer --> feed_forward_generator
        Buffer --> recurrent_generator
    end
```

Key buffer functionalities:
- Store trajectory data (observations, actions, rewards, etc.)
- Compute returns and advantages for RL training
- Generate mini-batches for policy updates

Sources: [onpolicy/runner/shared/base_runner.py:95-99](), [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## Value Normalization

The `ValueNorm` class provides value function normalization to stabilize training:

```mermaid
graph TD
    subgraph "ValueNorm Class"
        ValueNorm["ValueNorm"]
        RunningStats["Running Statistics"]
        
        ValueNorm --> RunningStats
        RunningStats --> running_mean["running_mean"]
        RunningStats --> running_mean_sq["running_mean_sq"]
        RunningStats --> debiasing_term["debiasing_term"]
    end

    subgraph "ValueNorm Methods"
        update["update(input_vector)"]
        normalize["normalize(input_vector)"]
        denormalize["denormalize(input_vector)"]
        running_mean_var["running_mean_var()"]
        
        ValueNorm --> update
        ValueNorm --> normalize
        ValueNorm --> denormalize
        ValueNorm --> running_mean_var
    end
```

Key functions of ValueNorm:
- Track running statistics of value function outputs
- Normalize values to stabilize training
- Denormalize values for reward calculation

Sources: [onpolicy/utils/valuenorm.py:1-79](), [onpolicy/algorithms/r_mappo/r_mappo.py:47-50]()

## Training Data Flow

The following diagram illustrates how data flows through the system during training:

```mermaid
sequenceDiagram
    participant Runner as Runner
    participant Env as Environment
    participant Policy as Policy
    participant Buffer as ReplayBuffer
    participant Algorithm as R_MAPPO
    
    Runner->>Env: reset()
    loop Episode Steps
        Runner->>Policy: get_actions(obs)
        Policy-->>Runner: actions
        Runner->>Env: step(actions)
        Env-->>Runner: next_obs, rewards, dones
        Runner->>Buffer: insert(obs, actions, rewards, etc.)
    end
    Runner->>Buffer: compute_returns()
    Runner->>Algorithm: train(buffer)
    Algorithm->>Policy: update actor & critic
    Algorithm-->>Runner: training_info
```

Sources: [onpolicy/runner/shared/base_runner.py:101-141]()

## Runner Initialization and Algorithm Selection

The Runner is initialized with configuration parameters that determine which algorithm and environment to use:

```mermaid
graph TD
    subgraph "Runner Initialization"
        config["Configuration"]
        all_args["all_args"]
        
        config --> all_args
        all_args --> algorithm_name["algorithm_name"]
        all_args --> env_name["env_name"]
        all_args --> use_centralized_V["use_centralized_V"]
    end

    subgraph "Algorithm Selection"
        algorithm_name --> RMAPPO["R_MAPPO"]
        algorithm_name --> MAT["MAT"]
        algorithm_name --> HAPPO["HAPPO"]
        algorithm_name --> HATRPO["HATRPO"]
    end

    subgraph "Runner Type Selection"
        use_share_policy["share_policy"]
        
        use_share_policy --> |True| SharedRunner["SharedRunner"]
        use_share_policy --> |False| SeparatedRunner["SeparatedRunner"]
    end
```

Algorithm selection logic:
- For MAPPO/RMAPPO, the system initializes `R_MAPPO` from [onpolicy/algorithms/r_mappo/r_mappo.py]()
- For MAT, the system initializes `MATTrainer` from [onpolicy/algorithms/mat/mat_trainer.py]()
- For HAPPO/HATRPO, the system uses decentralized training with `SeparatedRunner`

Sources: [onpolicy/runner/shared/base_runner.py:66-72](), [onpolicy/runner/separated/base_runner.py:70-78]()

## Component Integration Table

The following table shows how the main components are integrated:

| Component              | Initialized By       | Interacts With                               | Purpose                                     |
|------------------------|----------------------|----------------------------------------------|---------------------------------------------|
| Runner                 | Training Script      | Environment, Algorithm, Buffer               | Orchestrate training process                |
| R_MAPPO                | Runner               | R_MAPPOPolicy, Buffer, ValueNorm             | Implement MAPPO algorithm                   |
| R_MAPPOPolicy          | Runner               | Actor Network, Critic Network                | Define policy networks                      |
| SharedReplayBuffer     | SharedRunner         | Environment data, R_MAPPO                    | Store and process experiences               |
| SeparatedReplayBuffer  | SeparatedRunner      | Environment data, R_MAPPO                    | Store agent-specific experiences            |
| ValueNorm              | R_MAPPO              | Value function outputs                       | Normalize value function                    |

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/algorithms/r_mappo/r_mappo.py]()

## System Extensibility

The system architecture is designed for extensibility:

1. **Algorithm Extensibility**: New algorithms can be added by:
   - Creating a new algorithm class in the algorithms folder
   - Adding algorithm selection logic in the Runner

2. **Environment Extensibility**: New environments can be added by:
   - Creating a new environment wrapper in the envs folder
   - Adding environment selection logic in the Runner

3. **Runner Extensibility**: Custom training loops can be implemented by:
   - Extending the base Runner class
   - Overriding methods like `run()`, `collect()`, etc.

Sources: [README.md:14-20](), [onpolicy/runner/shared/base_runner.py:66-72]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/runner/separated/base_runner.py](onpolicy/runner/separated/base_runner.py)
- [onpolicy/runner/shared/base_runner.py](onpolicy/runner/shared/base_runner.py)
- [onpolicy/utils/shared_buffer.py](onpolicy/utils/shared_buffer.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)

</details>



This page documents the training pipeline of the On-Policy Multi-Agent Reinforcement Learning (MARL) framework. It explains the core process flow from data collection to policy updates used when training agents with algorithms like MAPPO, HAPPO, and MAT. For information about specific algorithms, see [Algorithms](#3), and for environment-specific details, see [Environments](#4).

## 1. Pipeline Overview

The On-Policy MARL training pipeline consists of several interlinked phases that collectively enable agents to learn effective policies through interaction with environments. The pipeline follows these key stages:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        A["Environment Setup"] --> B["Warmup Phase"]
        B --> C["Collection Phase"]
        C --> D["Buffer Storage"]
        D --> E["Return Computation"]
        E --> F["Policy Update"]
        F --> G["Evaluation & Logging"]
        G --> |"Next Iteration"| C
    end

    subgraph "Key Components"
        direction TB
        R["Runner\n(Orchestrates Pipeline)"]
        AL["Algorithm\n(MAPPO/HAPPO/MAT)"]
        BU["Replay Buffer\n(Experience Storage)"]
        PO["Policy Networks\n(Actor-Critic)"]
    end

    R --- A
    R --- B
    R --- C
    R --- D
    R --- E
    R --- G
    AL --- F
    BU --- D
    BU --- E
    PO --- C
    PO --- F
```

Sources: [onpolicy/runner/shared/base_runner.py:101-141]()

## 2. Core Pipeline Components

The training pipeline is implemented primarily through the Runner class, which coordinates the various components:

```mermaid
classDiagram
    class Runner {
        +run()
        +warmup()
        +collect(step)
        +insert(data)
        +compute()
        +train()
        +save()
        +restore()
    }
    
    class SharedReplayBuffer {
        +insert()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator()
        +after_update()
    }
    
    class R_MAPPO {
        +train()
        +ppo_update()
        +cal_value_loss()
        +prep_training()
        +prep_rollout()
    }
    
    class ValueNorm {
        +update()
        +normalize()
        +denormalize()
    }
    
    Runner --> SharedReplayBuffer : uses
    Runner --> R_MAPPO : calls trainer
    R_MAPPO --> ValueNorm : optional normalization
```

Sources: [onpolicy/runner/shared/base_runner.py:12-103](), [onpolicy/algorithms/r_mappo/r_mappo.py:8-67]()

## 3. Data Collection

The first active phase of the pipeline involves collecting experiences through agent-environment interaction.

### 3.1 Environment Interaction

During data collection, agents:
1. Observe the current state of the environment
2. Select actions based on their policy (actor network)
3. Execute actions in the environment
4. Receive rewards and next observations

The implementation details vary between shared and separated runners, but both follow similar patterns for collecting experiences from environments.

Sources: [onpolicy/runner/shared/base_runner.py:109-111]()

### 3.2 Experience Storage

Collected experiences are stored in a buffer for later processing:

```mermaid
flowchart LR
    subgraph "Experience Collection"
        direction TB
        A["Observation"] --> B["Action Selection"]
        B --> C["Environment Step"]
        C --> D["Experience Tuple"]
        D --> E["Insert to Buffer"]
    end

    subgraph "SharedReplayBuffer"
        direction TB
        OBS["Observations\n(share_obs, obs)"]
        ACT["Actions\n(actions, action_log_probs)"]
        REW["Rewards"]
        VAL["Values\n(value_preds)"]
        MSK["Masks\n(masks, active_masks)"]
        RNN["RNN States\n(rnn_states, rnn_states_critic)"]
    end

    D --> OBS
    D --> ACT
    D --> REW
    D --> VAL
    D --> MSK
    D --> RNN
```

The `SharedReplayBuffer` stores multiple types of data:
- Observations (both local and shared/centralized)
- Actions and action log probabilities
- Rewards and value predictions
- Masks (indicating episode boundaries and agent activity)
- RNN states (for recurrent policies)

Sources: [onpolicy/utils/shared_buffer.py:21-124]()

## 4. Return and Advantage Computation

After collecting a batch of experiences, the pipeline computes returns and advantages:

### 4.1 Return Calculation

The `compute_returns` method in the buffer class calculates returns using either:
- Simple discounted returns: `Gt = rt + γ * Vt+1`
- Generalized Advantage Estimation (GAE): `Gt = δt + γλδt+1 + ...`

Where:
- δ (delta) is the temporal difference error: `δt = rt + γVt+1 - Vt`
- γ (gamma) is the discount factor
- λ (lambda) is the GAE parameter

Sources: [onpolicy/utils/shared_buffer.py:179-262](), [onpolicy/runner/shared/base_runner.py:120-134]()

### 4.2 Value Normalization

To improve training stability, the pipeline can use value normalization:

```mermaid
flowchart LR
    V["Value Predictions"] --> VN["ValueNorm"]
    R["Returns"] --> VN
    VN --> NV["Normalized Values"]
    VN --> NR["Normalized Returns"]
    NV --> AD["Advantage\nCalculation"]
    NR --> AD
    AD --> A["Normalized\nAdvantages"]
```

The `ValueNorm` class maintains running statistics (mean and variance) to normalize and denormalize value predictions and returns.

Sources: [onpolicy/utils/valuenorm.py:8-79](), [onpolicy/algorithms/r_mappo/r_mappo.py:44-50]()

## 5. Policy Update

The core learning process occurs during policy updates, which are implemented in the `R_MAPPO` class:

### 5.1 Mini-batch Processing

The buffer provides data generators (like `feed_forward_generator` or `recurrent_generator`) that yield mini-batches of experiences for training:

```mermaid
flowchart TD
    Buffer["SharedReplayBuffer"] --> |"generate mini-batches"| Gen["Generator\n(feed_forward or recurrent)"]
    Gen --> MB1["Mini-batch 1"]
    Gen --> MB2["Mini-batch 2"]
    Gen --> MBN["Mini-batch N"]
    MB1 --> RMAPPO["R_MAPPO.ppo_update()"]
    MB2 --> RMAPPO
    MBN --> RMAPPO
    RMAPPO --> AL["Actor Loss"]
    RMAPPO --> VL["Value Loss"]
    AL --> AP["Actor Parameters\nUpdate"]
    VL --> CP["Critic Parameters\nUpdate"]
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:91-169](), [onpolicy/utils/shared_buffer.py:340-608]()

### 5.2 PPO Update

The PPO algorithm updates both actor and critic networks:

1. **Actor Update**:
   - Computes the ratio of new and old policy probabilities
   - Clips the ratio to prevent too large updates
   - Maximizes the minimum of clipped and unclipped objectives

2. **Critic Update**:
   - Computes value loss (MSE or Huber loss between predicted values and returns)
   - Updates critic parameters to minimize this loss

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## 6. Training Loop Integration

The entire pipeline is orchestrated by the `run` method in the Runner class, which integrates all components:

```mermaid
sequenceDiagram
    participant Runner
    participant Environment
    participant Buffer
    participant Algorithm
    
    Runner->>Environment: Reset environment
    Note over Runner: Training loop begins
    loop For num_env_steps
        Runner->>Environment: Collect experiences
        Runner->>Buffer: Insert experiences
        Note over Runner: Episode complete?
        Runner->>Buffer: Compute returns
        Runner->>Algorithm: Update policy
        Note over Runner: Evaluation interval?
        Runner->>Environment: Evaluate policy
        Note over Runner: Save interval?
        Runner->>Runner: Save model
        Note over Runner: Log interval?
        Runner->>Runner: Log statistics
    end
```

The training loop continues until a specified number of environment steps have been taken, with periodic evaluation, logging, and model saving.

Sources: [onpolicy/runner/shared/base_runner.py:136-141]()

## 7. Shared vs. Separated Training

The framework supports two distinct approaches to multi-agent training:

### 7.1 Shared Policy Training

In shared policy training (implemented in `shared/base_runner.py`):
- All agents share the same policy networks
- A single trainer updates the shared policy
- A single buffer stores experiences from all agents

This approach is suitable for homogeneous agents with similar roles.

Sources: [onpolicy/runner/shared/base_runner.py:12-188]()

### 7.2 Separated Policy Training

In separated policy training (implemented in `separated/base_runner.py`):
- Each agent has its own policy networks
- Each agent has its own trainer and buffer
- Updates are performed sequentially in a random order

This approach is suitable for heterogeneous agents with different roles or capabilities and is required for algorithms like HAPPO and HATRPO.

Sources: [onpolicy/runner/separated/base_runner.py:16-220]()

## 8. Summary

The training pipeline in the On-Policy MARL framework follows a standard reinforcement learning workflow adapted for multi-agent systems. The modular design allows for different algorithms, policy architectures, and training approaches to be used within the same overall pipeline structure.

Key distinguishing features include:
- Support for both shared and separated policies
- Flexible buffer implementations for different data organization needs
- Value normalization for training stability
- Support for both feed-forward and recurrent policy networks

For more details on specific algorithms, see [MAPPO Algorithm](#3.1), and for environment-specific training configurations, see [Training & Evaluation](#5).

---

# Page: Shared vs Separated Training

# Shared vs Separated Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/runner/separated/base_runner.py](onpolicy/runner/separated/base_runner.py)
- [onpolicy/runner/separated/mpe_runner.py](onpolicy/runner/separated/mpe_runner.py)
- [onpolicy/runner/shared/base_runner.py](onpolicy/runner/shared/base_runner.py)
- [onpolicy/runner/shared/mpe_runner.py](onpolicy/runner/shared/mpe_runner.py)

</details>



This page documents the two fundamental approaches to multi-agent policy training implemented in the on-policy repository: shared (centralized) training and separated (decentralized) training. These approaches differ in how policies are structured, how agents share information, and how policy updates are performed during training.

For information about the overall training pipeline, see [Training Pipeline](#2.1). For details on specific algorithms that leverage these training approaches, see [Algorithms](#3).

## 1. Overview of Training Approaches

The framework supports two distinct approaches to multi-agent policy training:

1. **Shared Policy Training**: A single policy network is shared across all agents, with centralized value functions. 
2. **Separated Policy Training**: Each agent has its own independent policy network, with separate policy updates.

These approaches reflect different philosophies in MARL: centralized vs. decentralized control.

```mermaid
graph TD
    subgraph "Training Approaches"
        A["Training Type"] --> B["Shared Policy Training"]
        A --> C["Separated Policy Training"]
        
        B --> D["Single policy network\nfor all agents"]
        B --> E["Centralized buffer\nfor all experiences"]
        B --> F["Simultaneous policy\nupdates"]
        
        C --> G["Separate policy network\nfor each agent"]
        C --> H["Individual buffer\nfor each agent"]
        C --> I["Sequential policy\nupdates"]
    end
```

Sources: [onpolicy/runner/shared/base_runner.py:73-84](), [onpolicy/runner/separated/base_runner.py:85-94]()

## 2. Architecture Comparison

### 2.1 Shared Policy Architecture

In shared policy training, a single policy network and training algorithm manage all agents. This approach is implemented through the `SharedRunner` class.

```mermaid
graph TD
    subgraph "Shared Training Architecture"
        Runner["SharedRunner"] --> Policy["Single Policy Network"]
        Runner --> TrainAlgo["Single Trainer Instance"]
        Runner --> Buffer["SharedReplayBuffer"]
        
        Policy --> Actor["Actor Network"]
        Policy --> Critic["Critic Network"]
        
        Buffer --> Experiences["Combined experiences\nfrom all agents"]
        
        TrainAlgo --> PolicyUpdate["Update all agents\nsimultaneously"]
    end
```

Sources: [onpolicy/runner/shared/base_runner.py:12-187](), [onpolicy/runner/shared/mpe_runner.py:11-248]()

### 2.2 Separated Policy Architecture

In separated policy training, each agent has its own policy network and training algorithm. This approach is implemented through the `SeparatedRunner` class.

```mermaid
graph TD
    subgraph "Separated Training Architecture"
        Runner["SeparatedRunner"] --> PolicyArray["Array of Policy Networks"]
        Runner --> TrainerArray["Array of Trainer Instances"]
        Runner --> BufferArray["Array of SeparatedReplayBuffers"]
        
        PolicyArray --> Policy1["Policy for Agent 1"]
        PolicyArray --> Policy2["Policy for Agent 2"]
        PolicyArray --> PolicyN["Policy for Agent N"]
        
        TrainerArray --> Trainer1["Trainer for Agent 1"]
        TrainerArray --> Trainer2["Trainer for Agent 2"]
        TrainerArray --> TrainerN["Trainer for Agent N"]
        
        BufferArray --> Buffer1["Buffer for Agent 1"]
        BufferArray --> Buffer2["Buffer for Agent 2"]
        BufferArray --> BufferN["Buffer for Agent N"]
        
        Runner --> Sequential["Sequential policy updates\nin random order"]
    end
```

Sources: [onpolicy/runner/separated/base_runner.py:16-220](), [onpolicy/runner/separated/mpe_runner.py:16-313]()

## 3. Implementation Details

### 3.1 Shared Runner Implementation

The Shared Runner approach is implemented through these key components:

1. **Single Policy**: A single instance of policy network (either `R_MAPPOPolicy` or `TransformerPolicy` for MAT) used by all agents
2. **Single Trainer**: One trainer instance updates the policy for all agents
3. **Shared Buffer**: A unified buffer for storing experiences from all agents

#### Key Code Components:

- **Policy Initialization**:
  ```python
  # Initialize a single policy for all agents
  self.policy = Policy(self.all_args, 
                       self.envs.observation_space[0], 
                       share_observation_space, 
                       self.envs.action_space[0], 
                       device=self.device)
  ```

- **Centralized Buffer**:
  ```python
  # Single buffer for all agents
  self.buffer = SharedReplayBuffer(self.all_args,
                                  self.num_agents,
                                  self.envs.observation_space[0],
                                  share_observation_space,
                                  self.envs.action_space[0])
  ```

- **Single Policy Training**:
  ```python
  # Train all agents at once
  train_infos = self.trainer.train(self.buffer)
  ```

Sources: [onpolicy/runner/shared/base_runner.py:73-99](), [onpolicy/runner/shared/base_runner.py:136-141]()

### 3.2 Separated Runner Implementation

The Separated Runner approach is implemented through these key components:

1. **Multiple Policies**: Each agent has its own policy network 
2. **Multiple Trainers**: Each agent has its own trainer
3. **Separate Buffers**: Each agent maintains its own replay buffer
4. **Sequential Updates**: Agents are updated one-by-one, in a randomized order

#### Key Code Components:

- **Policy Initialization**:
  ```python
  # Initialize a separate policy for each agent
  self.policy = []
  for agent_id in range(self.num_agents):
      share_observation_space = self.envs.share_observation_space[agent_id] if self.use_centralized_V else self.envs.observation_space[agent_id]
      po = Policy(self.all_args,
                 self.envs.observation_space[agent_id],
                 share_observation_space,
                 self.envs.action_space[agent_id],
                 device=self.device)
      self.policy.append(po)
  ```

- **Decentralized Buffers and Trainers**:
  ```python
  # Create separate trainers and buffers for each agent
  self.trainer = []
  self.buffer = []
  for agent_id in range(self.num_agents):
      # Create trainer for this agent
      tr = TrainAlgo(self.all_args, self.policy[agent_id], device=self.device)
      # Create buffer for this agent
      bu = SeparatedReplayBuffer(self.all_args,
                                self.envs.observation_space[agent_id],
                                share_observation_space,
                                self.envs.action_space[agent_id])
      self.buffer.append(bu)
      self.trainer.append(tr)
  ```

- **Sequential Training**:
  ```python
  # Train agents sequentially in random order
  for agent_id in torch.randperm(self.num_agents):
      self.trainer[agent_id].prep_training()
      # Update this agent's policy
      train_info = self.trainer[agent_id].train(self.buffer[agent_id])
  ```

Sources: [onpolicy/runner/separated/base_runner.py:85-111](), [onpolicy/runner/separated/base_runner.py:135-183]()

## 4. Training Process Comparison

The following diagram illustrates the key differences in the training process between shared and separated approaches:

```mermaid
sequenceDiagram
    participant Env as Environment
    
    %% Shared Training
    participant SR as SharedRunner
    participant SP as SharedPolicy
    participant SB as SharedBuffer
    
    %% Separated Training
    participant SeR as SeparatedRunner
    participant P1 as Policy1
    participant P2 as Policy2
    participant B1 as Buffer1
    participant B2 as Buffer2
    
    %% Header Separations
    Note over SR,SB: Shared Training
    Note over SeR,B2: Separated Training
    
    %% Shared Training Process
    Env->>SR: Observations
    SR->>SP: Get actions for all agents
    SP-->>SR: Actions for all agents
    SR->>Env: Execute actions
    Env-->>SR: Rewards, next observations
    SR->>SB: Store experiences for all agents
    SR->>SP: Update policy (all agents together)
    
    %% Separated Training Process
    Env->>SeR: Observations
    SeR->>P1: Get actions for agent 1
    P1-->>SeR: Actions for agent 1
    SeR->>P2: Get actions for agent 2
    P2-->>SeR: Actions for agent 2
    SeR->>Env: Execute actions
    Env-->>SeR: Rewards, next observations
    SeR->>B1: Store agent 1 experiences
    SeR->>B2: Store agent 2 experiences
    SeR->>P1: Update policy for agent 1
    SeR->>P2: Update policy for agent 2
```

Sources: [onpolicy/runner/shared/mpe_runner.py:16-40](), [onpolicy/runner/separated/mpe_runner.py:20-45]()

## 5. Comparison Table

| Feature | Shared Policy Training | Separated Policy Training |
|---------|------------------------|---------------------------|
| **Policy Structure** | Single policy network | Separate policy network per agent |
| **Observation Space** | Shared observation space | Individual observation spaces |
| **Training Method** | Simultaneous updates | Sequential updates (random order) |
| **Memory Usage** | Lower (shared parameters) | Higher (separate parameters) |
| **Suitable For** | Homogeneous agents | Heterogeneous agents |
| **Algorithm Examples** | R-MAPPO, MAT | HAPPO, HATRPO |
| **Implementation** | `SharedRunner` | `SeparatedRunner` |
| **Buffer Type** | `SharedReplayBuffer` | `SeparatedReplayBuffer` (one per agent) |

Sources: [onpolicy/runner/shared/base_runner.py:66-72](), [onpolicy/runner/separated/base_runner.py:70-78]()

## 6. When to Use Each Approach

### 6.1 Use Shared Training When:

- Agents have similar roles or capabilities
- Efficient parameter usage is important
- Using algorithms like MAPPO that benefit from centralized training
- Agents can benefit from shared learning experiences

### 6.2 Use Separated Training When:

- Agents have different roles or action spaces
- Independent policy updates are desired
- Using algorithms like HAPPO that require sequential policy updates
- Agents need to specialize in different behaviors

Sources: [onpolicy/runner/shared/base_runner.py:12-16](), [onpolicy/runner/separated/base_runner.py:16-17]()

## 7. Configuration and Usage

The training approach is configured through command-line arguments when running the training scripts. The key parameter is `--share_policy`, which determines whether to use shared or separated training:

- `--share_policy True`: Uses shared policy training via `SharedRunner`
- `--share_policy False`: Uses separated policy training via `SeparatedRunner`

Additional related parameters:

- `--use_centralized_V`: Whether to use centralized value functions
- `--algorithm_name`: Certain algorithms (like HAPPO/HATRPO) inherently use separated runners

Example command for shared training with MAPPO:
```bash
python train/train_mpe.py --env_name MPE --algorithm_name rmappo --share_policy True
```

Example command for separated training with HAPPO:
```bash
python train/train_mpe.py --env_name MPE --algorithm_name happo --share_policy False
```

Sources: [onpolicy/runner/shared/base_runner.py:31-32](), [onpolicy/runner/separated/base_runner.py:29-30]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/mat/mat_trainer.py](onpolicy/algorithms/mat/mat_trainer.py)
- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in the on-policy repository. We focus on the multi-agent algorithms, their architectures, components, and implementation details. For information about training procedures and evaluation, see [Training & Evaluation](#5).

## Overview of Implemented Algorithms

The repository implements several multi-agent reinforcement learning algorithms, with MAPPO (Multi-Agent Proximal Policy Optimization) being the primary focus. The algorithms are designed for cooperative multi-agent tasks and follow an actor-critic architecture with centralized training and decentralized execution.

```mermaid
graph TD
    subgraph "On-Policy Algorithm Family"
        MAPPO["MAPPO
        (Multi-Agent PPO)"]
        RMAPPO["R_MAPPO
        (Recurrent MAPPO)"]
        IPPO["IPPO
        (Independent PPO)"]
        HAPPO["HAPPO
        (Heterogeneous-Agent PPO)"]
        HATRPO["HATRPO
        (Heterogeneous-Agent TRPO)"]
        MAT["MAT
        (Multi-Agent Transformer)"]
    end
    
    PPO --> MAPPO
    MAPPO --> RMAPPO
    MAPPO --> IPPO
    MAPPO --> HAPPO
    MAPPO --> MAT
    TRPO --> HATRPO
    
    classDef algo font-weight:bold;
    class MAPPO,RMAPPO,IPPO,HAPPO,HATRPO,MAT algo;
```

Sources: [README.md:7-7](), [README.md:13-20]()

## MAPPO Algorithm

MAPPO (Multi-Agent Proximal Policy Optimization) extends the PPO algorithm to multi-agent settings. It uses a centralized value function (critic) that can access global information during training, while each agent's policy (actor) uses only local observations during execution.

### Key Components

The MAPPO implementation includes:

1. **R_MAPPO Trainer**: Handles policy updates using PPO's clipped objective
2. **Centralized Critic**: Estimates the state value using global information
3. **Decentralized Actors**: Generate actions based on local observations
4. **Value Normalization**: Stabilizes training by normalizing value targets

```mermaid
graph TD
    subgraph "R_MAPPO Implementation"
        RMAPPO["R_MAPPO Class"] --> PolicyUpdate["ppo_update()"]
        RMAPPO --> ValueLoss["cal_value_loss()"]
        RMAPPO --> Train["train()"]
        
        PolicyUpdate --> AdvantageNorm["Normalize Advantages"]
        PolicyUpdate --> ClipObj["Importance Weight Clipping"]
        PolicyUpdate --> PolicyGrad["Policy Gradient Update"]
        
        ValueLoss --> ClipValue["Value Clipping"]
        ValueLoss --> NormValue["Value Normalization"]
        ValueLoss --> LossFunction["MSE/Huber Loss"]
        
        Train --> RecurrentGen["Recurrent Generator"]
        Train --> FeedForwardGen["Feed Forward Generator"]
        Train --> UpdateLoop["PPO Epoch Loop"]
    end
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:8-233]()

### Value Normalization

Value normalization is a crucial component used to stabilize training in MAPPO. It tracks running statistics of the value targets to normalize them before computing losses.

```mermaid
graph LR
    subgraph "ValueNorm Component"
        ValueNorm["ValueNorm Class"] --> UpdateStats["update()"]
        ValueNorm --> NormalizeValues["normalize()"]
        ValueNorm --> DenormalizeValues["denormalize()"]
        
        UpdateStats --> RunningMean["Running Mean"]
        UpdateStats --> RunningVar["Running Variance"]
        
        NormalizeValues --> StdNorm["Standardization"]
        DenormalizeValues --> InvStdNorm["Inverse Standardization"]
    end
```

Sources: [onpolicy/utils/valuenorm.py:8-79]()

### Training Process

The training process in MAPPO follows these steps:

1. Collect experiences using rollouts
2. Compute advantages and normalize them
3. Update policy networks using PPO's clipped objective
4. Update value networks to minimize value loss

```mermaid
flowchart TD
    Start["Start Training"] --> CollectExp["Collect Experiences"]
    CollectExp --> CompAdv["Compute Advantages"]
    CompAdv --> NormAdv["Normalize Advantages"]
    NormAdv --> GenMiniBatch["Generate Mini-batches"]
    
    subgraph "PPO Epoch Loop"
        GenMiniBatch --> UpdatePolicy["Update Policy Networks"]
        UpdatePolicy --> UpdateValue["Update Value Networks"]
        UpdateValue --> NextBatch["Next Mini-batch"]
        NextBatch --> |"Until all batches processed"| UpdatePolicy
    end
    
    NextBatch --> |"Complete epoch"| NextEpoch["Next PPO Epoch"]
    NextEpoch --> |"Until all epochs complete"| GenMiniBatch
    NextEpoch --> |"Training complete"| End["End Training"]
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## PPO Implementation Details

The Proximal Policy Optimization (PPO) algorithm is implemented with the following key features:

| Feature | Description | Default Setting |
|---------|-------------|----------------|
| Clipped Objective | Prevents large policy updates | clip_param (default: 0.2) |
| Value Function Clipping | Clips value prediction changes | Same as policy clipping |
| Advantage Normalization | Normalizes advantages for stable training | Enabled |
| Mini-batch Updates | Multiple updates per batch of data | ppo_epoch, num_mini_batch |
| Entropy Bonus | Encourages exploration | entropy_coef |
| Value Loss | MSE or Huber loss for value function | value_loss_coef, huber_delta |
| Gradient Clipping | Prevents large gradient updates | max_grad_norm |

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:20-50](), [onpolicy/algorithms/r_mappo/r_mappo.py:91-169]()

### Example MAPPO Update (Pseudo-code)

```
1. Collect trajectories using current policy
2. Compute advantages and returns
3. For each PPO epoch:
   a. Sample mini-batches from collected data
   b. Compute policy ratio: r(θ) = π_θ(a|s) / π_θold(a|s)
   c. Compute clipped objective: min(r(θ) * A, clip(r(θ), 1-ε, 1+ε) * A)
   d. Compute value loss: MSE or Huber loss between value predictions and returns
   e. Update actor and critic networks
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:91-169]()

## Other Algorithms

### MAT (Multi-Agent Transformer)

MAT leverages transformer architectures for multi-agent reinforcement learning. It maintains similar training objectives to MAPPO but replaces the recurrent neural networks with transformer-based architectures to better capture agent interactions.

```mermaid
graph TD
    subgraph "MAT Implementation"
        MATTrainer["MATTrainer Class"] --> PolicyUpdate["ppo_update()"]
        MATTrainer --> ValueLoss["cal_value_loss()"]
        MATTrainer --> Train["train()"]
        
        PolicyUpdate --> TransformerNetwork["Transformer Network"]
        PolicyUpdate --> PPOObjective["PPO Objective"]
        
        TransformerNetwork --> Attention["Self-Attention"]
        TransformerNetwork --> ActorHead["Actor Head"]
        TransformerNetwork --> CriticHead["Critic Head"]
        
        Train --> FFGenerator["Feed Forward Generator"]
        Train --> UpdateLoop["PPO Epoch Loop"]
    end
```

Sources: [onpolicy/algorithms/mat/mat_trainer.py:9-211]()

### HAPPO and HATRPO

HAPPO (Heterogeneous-Agent PPO) and HATRPO (Heterogeneous-Agent Trust Region Policy Optimization) extend MAPPO and TRPO respectively to handle heterogeneous agent teams. They use separate policy networks for different agent types and apply trust region constraints to ensure stable policy updates.

Key differences from MAPPO:
- Uses separated runners instead of shared runners
- Applies separate learning rates and update steps for different agent types
- Incorporates trust region constraints for stable learning

## Configuration and Selection

Algorithm selection is handled through command-line arguments and configuration files. The main parameters include:

```mermaid
graph TD
    Config["config.py"] --> AlgoSelect["--algorithm_name"]
    Config --> PolicyShare["--share_policy"]
    Config --> RecurrentOpt["--use_recurrent_policy"]
    Config --> CentralV["--use_centralized_V"]
    
    AlgoSelect --> RMAPPO["rmappo: Recurrent MAPPO"]
    AlgoSelect --> MAPPO["mappo: Non-recurrent MAPPO"]
    AlgoSelect --> IPPO["ippo: Independent PPO"]
    AlgoSelect --> HAPPO["happo: Heterogeneous-Agent PPO"]
    AlgoSelect --> HATRPO["hatrpo: Heterogeneous-Agent TRPO"]
    AlgoSelect --> MAT["mat: Multi-Agent Transformer"]
    
    PolicyShare --> |"True"| SharedRunner["Shared Policy Runner"]
    PolicyShare --> |"False"| SepRunner["Separated Policy Runner"]
    
    RecurrentOpt --> |"True"| RNN["RNN-based Policy"]
    RecurrentOpt --> |"False"| FF["Feed-forward Policy"]
    
    CentralV --> |"True"| CentralCritic["Centralized Critic"]
    CentralV --> |"False"| DecentralCritic["Decentralized Critic (IPPO)"]
```

Sources: [README.md:23-38]()

## Practical Considerations

When using these algorithms, consider the following factors:

1. **Parameter Sharing**: By default, all agents share the same policy network to improve sample efficiency, but this can be disabled for heterogeneous agent teams.

2. **Recurrent vs. Feed-forward**: Recurrent policies (R_MAPPO) handle partial observability better but are more computationally expensive.

3. **Value Normalization**: Value normalization is crucial for stable training but adds some computational overhead.

4. **Hyperparameters**: Key hyperparameters include clip_param, ppo_epoch, num_mini_batch, and learning rates.

Sources: [README.md:9-11](), [onpolicy/algorithms/r_mappo/r_mappo.py:20-50]()

## Algorithm Selection Guide

| Algorithm | When to Use | Key Features |
|-----------|-------------|--------------|
| R_MAPPO | Partially observable environments | Recurrent policies, better handling of partial observability |
| MAPPO | Fully observable environments | Faster training, good for simpler tasks |
| IPPO | Independent learning | No centralized critic, fully decentralized |
| HAPPO/HATRPO | Heterogeneous agent teams | Separate policies for different agent types |
| MAT | Complex agent interactions | Transformer architecture for capturing agent relationships |

Sources: [README.md:13-20](), [README.md:23-38]()

---

# Page: MAPPO Algorithm

# MAPPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/__init__.py](onpolicy/algorithms/__init__.py)
- [onpolicy/algorithms/r_mappo/__init__.py](onpolicy/algorithms/r_mappo/__init__.py)
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py](onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py)
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py](onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py)
- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)

</details>



This document provides a detailed explanation of the Multi-Agent Proximal Policy Optimization (MAPPO) algorithm implementation in the codebase. MAPPO is an extension of PPO for multi-agent reinforcement learning scenarios, enabling cooperative training of multiple agents. For information about other algorithms like HAPPO, HATRPO, or MAT, see [MAT and Other Algorithms](#3.3).

## 1. Algorithm Overview

MAPPO (Multi-Agent PPO) adapts the single-agent PPO algorithm to work effectively in multi-agent environments. The implementation in this codebase focuses on a centralized training with decentralized execution (CTDE) paradigm, where actors make decisions based on local observations while critics can utilize global information during training.

The key features of this MAPPO implementation are:

- **Recurrent policy support** (R_MAPPO) for handling partially observable environments
- **Centralized value function** that can access global state information
- **Value normalization** techniques to improve training stability
- **PPO-style policy updates** with clipping to constrain policy changes

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:8-14]()
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py:6-15]()

## 2. Algorithm Architecture

MAPPO follows an actor-critic architecture designed specifically for multi-agent scenarios. The implementation consists of three main components:

```mermaid
graph TD
    subgraph "MAPPO Algorithm Components"
        R_MAPPO["R_MAPPO (Trainer)"] --> |"Performs policy updates"| R_MAPPOPolicy
        R_MAPPOPolicy --> |"Contains"| R_Actor["R_Actor (Policy Network)"]
        R_MAPPOPolicy --> |"Contains"| R_Critic["R_Critic (Value Network)"]
        R_MAPPO --> |"Uses"| ValueNorm["ValueNorm (Optional)"]
    end
```

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:8-50]()
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py:6-37]()
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-175]()

### 2.1 R_MAPPO Trainer

The `R_MAPPO` class acts as the trainer for MAPPO policies. It handles:
- Policy optimization updates
- Value function updates
- Advantage calculation
- PPO clipping to constrain policy changes
- Optional value normalization for improved stability

```mermaid
flowchart TD
    subgraph "R_MAPPO Trainer Workflow"
        init["Initialize trainer\nwith policy"] --> train["train(buffer)"]
        train --> advantages["Calculate advantages\nfrom buffer"]
        advantages --> normalize["Normalize advantages"]
        normalize --> loop["Loop through epochs\nand mini-batches"]
        loop --> update["ppo_update(sample)"]
        update --> policy_update["Update actor network"]
        update --> value_update["Update critic network"]
    end
```

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:15-50]()
- [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

### 2.2 R_MAPPOPolicy

The `R_MAPPOPolicy` class wraps the actor and critic networks, providing a unified interface for:
- Action selection based on observations
- Value function prediction based on centralized information
- Evaluation of actions for training
- Learning rate decay over training episodes

Sources:
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py:6-127]()

### 2.3 Actor Network (R_Actor)

The actor network (`R_Actor`) is responsible for:
- Processing individual agent observations
- Outputting action distributions
- Optionally using recurrent layers for temporal processing
- Supporting various action spaces through the ACTLayer

Sources:
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-117]()

### 2.4 Critic Network (R_Critic)

The critic network (`R_Critic`) is responsible for:
- Processing centralized observations
- Predicting value function estimates
- Optionally using recurrent layers for temporal processing
- Supporting PopArt or ValueNorm for value normalization

Sources:
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:120-175]()

## 3. Algorithm Implementation Details

### 3.1 PPO Update Mechanism

The core of MAPPO is the PPO update mechanism that performs policy and value function updates using collected experiences.

```mermaid
flowchart TD
    input["Input Sample Batch"] --> eval["Evaluate Actions\n(Get values, log probs, entropy)"]
    eval --> ratio["Calculate Importance Sampling Ratio\nimp_weights = exp(new_log_probs - old_log_probs)"]
    ratio --> surrogate["Calculate Surrogate Objectives\nsurr1 = imp_weights * advantages\nsurr2 = clamp(imp_weights) * advantages"]
    surrogate --> policy_loss["Policy Loss\n-min(surr1, surr2)"]
    
    eval --> value_loss["Calculate Value Loss\n(MSE or Huber Loss)"]
    
    policy_loss --> actor_optim["Update Actor Network"]
    value_loss --> critic_optim["Update Critic Network"]
```

Key aspects of the PPO update:

1. **Importance Sampling Ratio**: Measures how much the current policy differs from the data collection policy
2. **Surrogate Objective**: Two terms are used with clipping to prevent destructively large policy updates
3. **Entropy Bonus**: Encourages exploration by adding a bonus proportional to policy entropy
4. **Value Function Loss**: Either MSE or Huber loss, with optional clipping

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:91-167]()

### 3.2 Value Normalization

The implementation optionally uses value normalization to improve training stability:

1. **ValueNorm**: Normalizes value function targets to have zero mean and unit variance
2. **PopArt**: Adaptive normalization that preserves the relative scale of rewards

These help maintain stable learning even when reward scales vary significantly across different environments or over time.

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:43-50]()
- [onpolicy/utils/valuenorm.py:8-79]()

### 3.3 Advantage Calculation

Advantages are calculated as the difference between returns and value function predictions:

```python
advantages = buffer.returns[:-1] - buffer.value_preds[:-1]
```

Then normalized across the batch to have zero mean and unit variance:

```python
advantages = (advantages - mean_advantages) / (std_advantages + 1e-5)
```

This normalization helps stabilize training by preventing very large or small advantage values from dominating updates.

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:179-187]()

## 4. Training Flow

The full training process involves several components working together:

```mermaid
sequenceDiagram
    participant Runner
    participant Buffer as "ReplayBuffer"
    participant MAPPO as "R_MAPPO"
    participant Policy as "R_MAPPOPolicy"
    
    Runner->>Buffer: Collect experiences
    Runner->>Buffer: Compute returns & advantages
    Runner->>MAPPO: Call train(buffer)
    activate MAPPO
    MAPPO->>MAPPO: Normalize advantages
    loop For each epoch
        MAPPO->>Buffer: Get mini-batches
        loop For each mini-batch
            MAPPO->>Policy: Evaluate actions
            MAPPO->>MAPPO: Calculate policy & value losses
            MAPPO->>Policy: Update actor network
            MAPPO->>Policy: Update critic network
        end
    end
    MAPPO-->>Runner: Return training info
    deactivate MAPPO
```

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## 5. Key Parameters

MAPPO's behavior can be tuned through various parameters defined in the initialization:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `clip_param` | PPO clipping parameter | Controls how much the policy can change in a single update |
| `ppo_epoch` | Number of epochs to update policies | More epochs allow greater data reuse but may lead to overfitting |
| `num_mini_batch` | Number of mini-batches per epoch | Controls update batch size |
| `value_loss_coef` | Coefficient for value loss | Balances value vs policy learning |
| `entropy_coef` | Coefficient for entropy bonus | Higher values encourage more exploration |
| `max_grad_norm` | Gradient clipping value | Prevents destructively large gradient updates |
| `use_recurrent_policy` | Whether to use RNN | Enables handling of partial observability |
| `use_popart` | Whether to use PopArt | Adapts to changing reward scales |
| `use_valuenorm` | Whether to use ValueNorm | Normalizes value function targets |

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py:24-41]()

## 6. Network Architecture

The MAPPO implementation supports different network architectures based on the input observation type and configuration:

```mermaid
flowchart TD
    subgraph "Actor Network"
        obs["Agent Observation"] --> base_select{"Observation\nType?"}
        base_select -->|"1D Vector"| mlp_base["MLPBase"]
        base_select -->|"3D Image"| cnn_base["CNNBase"]
        
        mlp_base --> rnn_check{"Use RNN?"}
        cnn_base --> rnn_check
        
        rnn_check -->|"Yes"| rnn["RNNLayer"]
        rnn_check -->|"No"| actlayer["ACTLayer"]
        rnn --> actlayer
        
        actlayer --> action_dist{"Action\nSpace?"}
        action_dist -->|"Discrete"| categorical["Categorical\nDistribution"]
        action_dist -->|"Continuous"| gaussian["Gaussian\nDistribution"]
        action_dist -->|"Binary"| bernoulli["Bernoulli\nDistribution"]
    end
```

Sources:
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-117]()
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:120-175]()

## 7. Action Selection and Evaluation

The action selection process involves:

1. Processing observations through the base network
2. Optional RNN processing for temporal information
3. Generating action distributions through the ACTLayer
4. Sampling actions from the distribution (or taking the mode in deterministic mode)

During training, actions are also evaluated to compute log probabilities and entropy for the PPO update.

Sources:
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:44-117]()
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py:48-74]()

## 8. Conclusion

The MAPPO implementation in this codebase offers a flexible and efficient approach to multi-agent reinforcement learning. Key features include:

- Support for recurrent policies (R_MAPPO)
- Centralized training with decentralized execution
- Value normalization for improved stability
- Standard PPO clipping mechanism for controlled policy updates
- Compatible with various multi-agent environments

When implementing your own multi-agent RL system, this MAPPO implementation provides a solid foundation that can be adapted to various cooperative multi-agent tasks.

Sources:
- [onpolicy/algorithms/r_mappo/r_mappo.py]()
- [onpolicy/algorithms/r_mappo/algorithm/rMAPPOPolicy.py]()
- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py]()

---

# Page: Actor-Critic Architecture

# Actor-Critic Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py](onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py)
- [onpolicy/algorithms/utils/act.py](onpolicy/algorithms/utils/act.py)
- [onpolicy/algorithms/utils/mlp.py](onpolicy/algorithms/utils/mlp.py)
- [onpolicy/algorithms/utils/util.py](onpolicy/algorithms/utils/util.py)

</details>



This document describes the Actor-Critic architecture implemented in the On-Policy Multi-Agent Reinforcement Learning (MARL) framework. The architecture serves as the neural network foundation for algorithms such as MAPPO, HAPPO, and HATRPO. For details about specific algorithms built on this architecture, see [MAPPO Algorithm](#3.1) and [MAT and Other Algorithms](#3.3).

## 1. Overview

The Actor-Critic architecture in this codebase follows a modular design pattern that separates policy (Actor) and value function (Critic) into distinct network components. Both components can optionally use recurrent layers to handle sequential decision-making problems.

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        A["R_Actor"] --> |"Actions & Log Probs"| Output1["Actions"]
        C["R_Critic"] --> |"Value Estimates"| Output2["Values"]
        
        subgraph "Actor Pipeline"
            A --> Base1["Base Network (CNN/MLP)"]
            Base1 --> RNN1["RNN Layer (optional)"]
            RNN1 --> ACT["ACTLayer"]
            ACT --> Distribution["Action Distribution"]
        end
        
        subgraph "Critic Pipeline"
            C --> Base2["Base Network (CNN/MLP)"]
            Base2 --> RNN2["RNN Layer (optional)"]
            RNN2 --> V["Value Output"]
        end
        
        Distribution --> |"Sample/Mode"| Output1
    end
```

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-175]()

## 2. Actor Network

The Actor network (`R_Actor`) is responsible for generating actions based on observations. It processes observations through a base network, optionally applies recurrent processing, and outputs actions along with their log probabilities.

### 2.1 Structure

```mermaid
flowchart TD
    subgraph "R_Actor"
        Input["Observations"] --> BaseNetwork["Base Network (CNN/MLP)"]
        BaseNetwork --> Features["Actor Features"]
        Features --> Recurrent{"use_recurrent_policy?"}
        Recurrent -->|"Yes"| RNN["RNN Layer"]
        Recurrent -->|"No"| ACT["ACTLayer"]
        RNN --> ACT
        ACT --> Output["Actions & Log Probs"]
    end
```

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-43](), [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:44-71]()

### 2.2 Components and Functionality

The Actor consists of several key components:

1. **Base Network**: Processes raw observations
   - Uses CNN for 3D observations (like images)
   - Uses MLP for 2D observations (like state vectors)

2. **Recurrent Layer** (optional): Processes sequential data
   - Enabled when `use_recurrent_policy` or `use_naive_recurrent_policy` is true
   - Maintains hidden states across timesteps

3. **Action Layer**: Converts features to actions
   - Handles different action spaces (discrete, continuous, multi-discrete, etc.)
   - Implements various probability distributions for different action types

The main methods of the Actor network are:

- **forward**: Computes actions from observations
- **evaluate_actions**: Computes log probabilities and entropies of given actions

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:44-117]()

## 3. Critic Network

The Critic network (`R_Critic`) estimates the value function of states. It takes centralized observations (in MAPPO) or local observations (in IPPO) and outputs value predictions.

### 3.1 Structure

```mermaid
flowchart TD
    subgraph "R_Critic"
        Input["Centralized Observations"] --> BaseNetwork["Base Network (CNN/MLP)"]
        BaseNetwork --> Features["Critic Features"]
        Features --> Recurrent{"use_recurrent_policy?"}
        Recurrent -->|"Yes"| RNN["RNN Layer"]
        Recurrent -->|"No"| ValueOut["Value Output Layer"]
        RNN --> ValueOut
        ValueOut --> Output["Value Predictions"]
    end
```

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:120-175]()

### 3.2 Components and Functionality

The Critic network has a similar structure to the Actor but produces value estimates instead of actions:

1. **Base Network**: Same as Actor's base network
2. **Recurrent Layer** (optional): Same as Actor's recurrent layer
3. **Value Output Layer**: Outputs scalar value predictions
   - Can use PopArt normalization if `use_popart` is enabled

The main method of the Critic network is:

- **forward**: Computes value estimates from observations

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:156-175]()

## 4. Base Networks

Both Actor and Critic use base networks to extract features from observations. The codebase provides two types of base networks:

### 4.1 MLP Base

MLP (Multi-Layer Perceptron) Base is used for processing vector observations.

```mermaid
flowchart LR
    Input["Input Observation"] --> FeatureNorm{"use_feature_normalization?"}
    FeatureNorm -->|"Yes"| LayerNorm["LayerNorm"]
    FeatureNorm -->|"No"| MLP["MLP Layers"]
    LayerNorm --> MLP
    MLP --> Output["Feature Output"]
```

The MLP Base consists of multiple layers with configurable activation functions (ReLU or Tanh) and normalization.

Sources: [onpolicy/algorithms/utils/mlp.py:6-58]()

### 4.2 CNN Base

CNN (Convolutional Neural Network) Base is used for processing image observations (not shown in provided code snippets).

## 5. Action Layer

The Action Layer (`ACTLayer`) is responsible for converting actor network features into actions. It supports various action spaces by using different probability distributions.

```mermaid
flowchart TD
    subgraph "ACTLayer"
        Input["Network Features"] --> ActionType{"Action Space Type"}
        
        ActionType -->|"Discrete"| Categorical["Categorical Distribution"]
        ActionType -->|"Box"| DiagGaussian["Diagonal Gaussian Distribution"]
        ActionType -->|"MultiBinary"| Bernoulli["Bernoulli Distribution"]
        ActionType -->|"MultiDiscrete"| MultiCategorical["Multiple Categorical Distributions"]
        ActionType -->|"Mixed"| MixedDistributions["Mixed Action Distributions"]
        
        Categorical --> Sample{"deterministic?"}
        DiagGaussian --> Sample
        Bernoulli --> Sample
        MultiCategorical --> Sample
        MixedDistributions --> Sample
        
        Sample -->|"Yes"| Mode["Distribution Mode"]
        Sample -->|"No"| SampleAction["Distribution Sample"]
        
        Mode --> Output["Actions & Log Probs"]
        SampleAction --> Output
    end
```

Sources: [onpolicy/algorithms/utils/act.py:5-235]()

### 5.1 Supported Action Spaces

The Action Layer handles different action spaces using specialized distributions:

| Action Space | Distribution | Description |
|--------------|--------------|-------------|
| Discrete | Categorical | For discrete action spaces with n possible actions |
| Box | DiagGaussian | For continuous action spaces with Gaussian distribution |
| MultiBinary | Bernoulli | For binary action spaces (0 or 1 for each dimension) |
| MultiDiscrete | Multiple Categorical | For multiple discrete action dimensions |
| Mixed | Combined | For environments with both discrete and continuous actions |

Sources: [onpolicy/algorithms/utils/act.py:13-42]()

### 5.2 Main Methods

The Action Layer provides several methods for action handling:

- **forward**: Computes actions and their log probabilities
- **evaluate_actions**: Computes log probabilities and entropy of given actions
- **get_probs**: Returns action probabilities
- **evaluate_actions_trpo**: Special method for TRPO/HATRPO algorithms

Sources: [onpolicy/algorithms/utils/act.py:44-235]()

## 6. Recurrent Layer

When recurrent processing is enabled, both Actor and Critic use a RNN layer for handling sequential data. This allows the networks to maintain memory of past observations, which is particularly useful in partially observable environments.

```mermaid
flowchart LR
    subgraph "RNN Layer"
        Input["Features"] --> RNN["GRU Cell(s)"]
        HiddenState["Previous Hidden State"] --> RNN
        Mask["Reset Mask"] --> RNN
        RNN --> OutputFeatures["Output Features"]
        RNN --> NewHiddenState["New Hidden State"]
    end
```

The recurrent layer is implemented as a GRU (Gated Recurrent Unit) cell that processes features and maintains hidden states across timesteps. The hidden states can be reset based on episode boundaries using mask inputs.

## 7. Configuration Options

The Actor-Critic architecture can be configured through various parameters:

| Parameter | Description |
|-----------|-------------|
| hidden_size | Size of hidden layers |
| use_orthogonal | Whether to use orthogonal initialization |
| use_ReLU | Whether to use ReLU (True) or Tanh (False) activations |
| use_popart | Whether to use PopArt normalization for value function |
| use_feature_normalization | Whether to normalize input features |
| use_naive_recurrent_policy | Whether to use a simple recurrent policy |
| use_recurrent_policy | Whether to use a recurrent policy |
| recurrent_N | Number of recurrent layers |
| use_policy_active_masks | Whether to mask out inactive agents |

These configuration options allow for flexibility in designing the neural network architecture for different environments and learning tasks.

## 8. Integration with MAPPO

The Actor-Critic architecture serves as the backbone for the MAPPO algorithm. During training:

1. The Actor generates actions based on observations
2. These actions are executed in the environment
3. The Critic estimates the value of the resulting states
4. The difference between estimated values and actual returns forms the advantage function
5. The advantage function is used to update the Actor policy

For more details on how this architecture is used in the MAPPO algorithm, see [MAPPO Algorithm](#3.1).

Sources: [onpolicy/algorithms/r_mappo/algorithm/r_actor_critic.py:12-175]()

---

# Page: MAT and Other Algorithms

# MAT and Other Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/mat/mat_trainer.py](onpolicy/algorithms/mat/mat_trainer.py)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of Multi-Agent Transformer (MAT) and other alternative algorithms implemented in the codebase, including HAPPO and HATRPO. For information about the main MAPPO algorithm, see [MAPPO Algorithm](#3.1). For details about the Actor-Critic architecture shared by these algorithms, see [Actor-Critic Architecture](#3.2).

## Algorithm Overview

In addition to the primary MAPPO implementation, this codebase provides several advanced multi-agent reinforcement learning algorithms that offer different capabilities and performance characteristics. These include transformer-based approaches and heterogeneous-agent algorithms that extend the core PPO methodology.

```mermaid
graph TD
    subgraph "Algorithm Family"
        MAPPO["MAPPO/R_MAPPO"] --> |"Adds transformer\narchitecture"| MAT["Multi-Agent Transformer (MAT)"]
        MAPPO --> |"Heterogeneous\nagents"| HAPPO["Heterogeneous-Agent PPO (HAPPO)"]
        HAPPO --> |"TRPO variant"| HATRPO["Heterogeneous-Agent TRPO (HATRPO)"]
        MAT --> |"Decentralized\nvariant"| MAT_DEC["MAT Decentralized (MAT_DEC)"]
    end
    
    subgraph "Training Approaches"
        CentralizedTraining["Centralized Training\n(SharedRunner)"] --- MAPPO
        CentralizedTraining --- MAT
        DecentralizedTraining["Decentralized Training\n(SeparatedRunner)"] --- HAPPO
        DecentralizedTraining --- HATRPO
        DecentralizedTraining --- MAT_DEC
    end
    
    subgraph "Network Architecture"
        RNN["RNN-based\nPolicy"] --- MAPPO
        Transformer["Transformer-based\nPolicy"] --- MAT
        Transformer --- MAT_DEC
        RNN --- HAPPO
        RNN --- HATRPO
    end
```

Sources: [README.md:1-127]()

## Multi-Agent Transformer (MAT)

MAT is a variant of MAPPO that replaces the recurrent neural network (RNN) policy with a transformer-based architecture. Transformers are particularly effective for modeling complex sequential dependencies and can capture long-range interactions between agents more effectively than RNNs in some scenarios.

### MAT Architecture

The Multi-Agent Transformer uses the attention mechanism to model relationships between agents and their observations over time:

```mermaid
graph TD
    subgraph "MAT Policy Architecture"
        OBS["Agent Observations"] --> EMB["Embedding Layer"]
        EMB --> TRANS["Transformer Encoder"]
        TRANS --> |"Actor Head"| ACT["Action Distribution"]
        TRANS --> |"Critic Head"| VAL["Value Function"]
    end
    
    subgraph "Transformer Encoder Detail"
        Input["Input Embeddings"] --> ATT["Self-Attention\nMechanism"]
        ATT --> FFN["Feed-Forward\nNetwork"]
        FFN --> Output["Encoded Representation"]
    end
    
    subgraph "Training Components"
        MATTrainer["MATTrainer"] --> |"Computes losses"| LossFn["Policy & Value Loss"]
        MATTrainer --> |"Updates"| TransformerParams["Transformer Parameters"]
    end
```

### MAT Training Process

The MAT training process is similar to MAPPO but adapted for the transformer architecture:

1. **Architecture**: Uses transformer-based policy networks instead of RNNs
2. **Training**: Implements PPO-style training with clipped surrogate objective
3. **Variants**: Offers both centralized (MAT) and decentralized (MAT_DEC) training approaches

The core training loop is implemented in the `MATTrainer` class, which handles policy updates using collected experiences:

```mermaid
sequenceDiagram
    participant Buffer as Replay Buffer
    participant Trainer as MATTrainer
    participant Policy as MAT Policy
    
    Buffer->>Trainer: feed_forward_generator_transformer()
    Note over Trainer: Standardize advantages
    loop For each PPO epoch
        loop For each mini-batch
            Trainer->>Policy: evaluate_actions()
            Policy-->>Trainer: values, action_log_probs, entropy
            Trainer->>Trainer: Calculate value_loss & policy_loss
            Trainer->>Policy: optimizer.zero_grad()
            Trainer->>Trainer: loss.backward()
            Trainer->>Policy: optimizer.step()
        end
    end
    Trainer-->>Runner: Return training info
```

Sources: [onpolicy/algorithms/mat/mat_trainer.py:1-211]()

### MAT Implementation Details

The `MATTrainer` class implements PPO-style updates adapted for transformer policies:

- **Policy Evaluation**: The transformer evaluates actions by computing values, action log probabilities, and entropy
- **Loss Calculation**: Combines policy loss, value loss, and entropy for joint optimization
- **Gradient Clipping**: Applies gradient clipping to the transformer parameters during updates
- **Value Normalization**: Supports value normalization for stabilizing training

Key implementation details:

1. **PPO Updates**: Uses importance sampling with clipped surrogate objective similar to MAPPO
2. **Value Loss**: Supports both MSE and Huber loss functions with optional clipping
3. **Normalization**: Includes value normalization options for more stable training
4. **Advantage Standardization**: Standardizes advantages before training to improve stability

Sources: [onpolicy/algorithms/mat/mat_trainer.py:9-156](), [onpolicy/algorithms/mat/mat_trainer.py:160-211]()

## HAPPO (Heterogeneous-Agent PPO)

HAPPO extends MAPPO to better handle heterogeneous agent teams where agents may have different capabilities, observations, or action spaces.

### HAPPO Architecture

The key distinction in HAPPO is its use of separated policies for different agent types, implemented through the `SeparatedRunner` framework:

```mermaid
graph TD
    subgraph "HAPPO System Components"
        ARGS["Algorithm Arguments"] --> |"happo"| SepRunner["SeparatedRunner"]
        SepRunner --> AgentPolicies["Separate Policy Per Agent Type"]
        AgentPolicies --> ActorNetworks["Actor Networks"]
        AgentPolicies --> CriticNetworks["Critic Networks"]
        SepRunner --> SepBuffer["SeparatedReplayBuffer"]
        SepBuffer --> |"Store experiences"| AgentExperiences["Agent-specific Experiences"]
    end
    
    subgraph "Decentralized Execution"
        AgentPolicies --> |"Execution"| IndActions["Independent Actions"]
        CriticNetworks --> |"Training only"| CenValue["Centralized Value Estimation"]
    end
```

### HAPPO vs. MAPPO

| Feature | MAPPO | HAPPO |
|---------|-------|-------|
| Policy Sharing | Shared policy across agents | Separate policies per agent type |
| Runner | SharedRunner | SeparatedRunner |
| Training | Centralized training | Decentralized training with centralized critic |
| Replay Buffer | SharedReplayBuffer | SeparatedReplayBuffer |
| Policy Updates | Simultaneous update of shared policy | Coordinated updates of separate policies |
| Use Case | Homogeneous agent teams | Heterogeneous agent teams |

Sources: [README.md:22-33]()

## HATRPO (Heterogeneous-Agent TRPO)

HATRPO is a variant of HAPPO that replaces the PPO update mechanism with Trust Region Policy Optimization (TRPO). TRPO provides stronger theoretical guarantees on policy improvement by constraining the size of policy updates.

### HATRPO vs. HAPPO

HATRPO maintains the same architecture as HAPPO for handling heterogeneous agents but uses different update mechanisms:

```mermaid
graph TD
    subgraph "Update Mechanisms"
        HAPPO_Update["HAPPO (PPO-style update)"] --> |"Uses"| PPOClip["Clipped Surrogate Objective"]
        HATRPO_Update["HATRPO (TRPO-style update)"] --> |"Uses"| KLConstraint["KL-Divergence Constraint"]
        KLConstraint --> |"Enforced via"| ConjugateGradient["Conjugate Gradient Method"]
        PPOClip --> |"Simpler but less\nguaranteed"| ApproxConstraint["Approximate Trust Region"]
        KLConstraint --> |"More expensive but\nbetter guarantees"| ExactConstraint["Exact Trust Region"]
    end
```

Both HAPPO and HATRPO maintain the heterogeneous-agent approach but differ in their policy optimization techniques:

1. **HAPPO**: Uses clipped surrogate objective (like PPO) for approximate trust region
2. **HATRPO**: Uses KL-divergence constraint (like TRPO) for exact trust region
3. **Computational Cost**: HATRPO is typically more computationally expensive due to the conjugate gradient method
4. **Update Stability**: HATRPO may provide more stable updates in complex environments

Sources: [README.md:22-38]()

## Algorithm Selection and Configuration

The algorithm can be selected using command-line arguments when running training scripts:

```mermaid
graph LR
    subgraph "Algorithm Selection"
        config["config.py"] --> |"Parse arguments"| algArgs["--algorithm_name"]
        algArgs --> |"rmappo"| RMAPPO["use_recurrent_policy=True"]
        algArgs --> |"mappo"| MAPPO["use_recurrent_policy=False"]
        algArgs --> |"ippo"| IPPO["use_centralized_V=False"]
        algArgs --> |"happo/hatrpo"| HAPPO_HATRPO["use SeparatedRunner"]
        algArgs --> |"mat/mat_dec"| MAT["Transformer policy"]
    end
    
    subgraph "Runner Selection"
        sharePolicy["--share_policy"] --> |"True"| SharedRunner["Shared Runner"]
        sharePolicy --> |"False"| SeparatedRunner["Separated Runner"]
    end
```

### Algorithm Configuration Parameters

| Parameter | Description | Relevant Algorithms |
|-----------|-------------|---------------------|
| `--algorithm_name` | Algorithm selection (rmappo, mappo, happo, hatrpo, mat, mat_dec) | All |
| `--share_policy` | Whether to share policy across agents | All |
| `--use_recurrent_policy` | Whether to use RNN-based policy (auto-set by algorithm) | MAPPO/RMAPPO/HAPPO/HATRPO |
| `--use_transformer_policy` | Whether to use transformer-based policy (for MAT) | MAT/MAT_DEC |
| `--ppo_epoch` | Number of PPO update iterations per batch | All |
| `--clip_param` | PPO clipping parameter | All |
| `--value_loss_coef` | Value loss coefficient in combined loss | All |
| `--entropy_coef` | Entropy coefficient in combined loss | All |
| `--use_max_grad_norm` | Whether to use gradient clipping | All |
| `--max_grad_norm` | Maximum norm for gradient clipping | All |

Sources: [README.md:22-38](), [onpolicy/algorithms/mat/mat_trainer.py:16-42]()

## Usage Examples

To train agents using the MAT algorithm:

```bash
# For centralized MAT
python train.py --algorithm_name mat --share_policy True

# For decentralized MAT
python train.py --algorithm_name mat_dec --share_policy False
```

To train with HAPPO/HATRPO (which use separated policies by design):

```bash
# For HAPPO
python train.py --algorithm_name happo --share_policy False

# For HATRPO
python train.py --algorithm_name hatrpo --share_policy False
```

Sources: [README.md:105-111]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/utils/popart.py](onpolicy/algorithms/utils/popart.py)
- [onpolicy/envs/starcraft2/StarCraft2_Env.py](onpolicy/envs/starcraft2/StarCraft2_Env.py)
- [onpolicy/runner/separated/mpe_runner.py](onpolicy/runner/separated/mpe_runner.py)
- [onpolicy/runner/shared/mpe_runner.py](onpolicy/runner/shared/mpe_runner.py)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the multi-agent environments supported by the MAPPO (Multi-Agent Proximal Policy Optimization) framework and how they integrate with the broader system architecture. The environments serve as the testing grounds where agents learn cooperative policies through reinforcement learning.

For information about the algorithms used to train agents in these environments, see [Algorithms](#3). For details on training and evaluation procedures, see [Training & Evaluation](#5).

## Environment Integration

The MAPPO framework integrates with multiple multi-agent environments through a standardized interface. Each environment provides observations, accepts actions, and returns rewards that drive the reinforcement learning process.

```mermaid
flowchart TD
    subgraph "Environment Integration System"
        Runner["Runner Classes"] --> |"reset()"|Env["Environment Interface"]
        Runner --> |"step(actions)"|Env
        Runner --> |"get_obs()"|Env
        Runner --> |"get_state()"|Env
        
        Env --> SMAC["StarCraft II (SMAC)"]
        Env --> MPE["Multi-Particle Env (MPE)"]
        Env --> Hanabi["Hanabi"]
        Env --> GRF["Google Research Football"]
        
        SMAC --> |"Provides"|ObsSM["Unit Observations\nAlly/Enemy Features\nSpatial Information"]
        SMAC --> |"Accepts"|ActSM["Movement Actions\nAttack Actions"]
        SMAC --> |"Returns"|RewSM["Battle Rewards\nVictory/Defeat"]
        
        MPE --> |"Provides"|ObsMP["Agent Positions\nVelocities\nOther Agent Info"]
        MPE --> |"Accepts"|ActMP["Physical Actions\nCommunication"]
        MPE --> |"Returns"|RewMP["Task-specific Rewards\nIndividual Rewards"]
        
        Hanabi --> |"Provides"|ObsHB["Card Knowledge\nHints\nGame State"]
        Hanabi --> |"Accepts"|ActHB["Play Cards\nDiscard\nHint Actions"]
        Hanabi --> |"Returns"|RewHB["Team Score"]
        
        GRF --> |"Provides"|ObsGF["Player Positions\nBall Position\nGame State"]
        GRF --> |"Accepts"|ActGF["Movement\nPass\nShoot"]
        GRF --> |"Returns"|RewGF["Goals\nGame Outcome"]
    end
```

Sources: [README.md:14-20](), [onpolicy/runner/shared/mpe_runner.py:12-95](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-108]()

## Supported Environments

The framework currently supports the following multi-agent environments:

### 1. StarCraft II (SMAC)

The StarCraft Multi-Agent Challenge (SMAC) is a benchmark for cooperative multi-agent reinforcement learning research based on Blizzard's StarCraft II RTS game. It focuses on micromanagement challenges where each agent controls an individual game unit.

```mermaid
flowchart TD
    subgraph "StarCraft II Environment"
        SC2["StarCraft2Env Class"] --> Units["Unit Management"]
        SC2 --> Map["Map Features"]
        SC2 --> Rewards["Reward System"]
        SC2 --> Observations["Observation Space"]
        
        Units --> Allies["Allied Units"]
        Units --> Enemies["Enemy Units"]
        
        Map --> Pathing["Pathing Grid"]
        Map --> Terrain["Terrain Height"]
        
        Rewards --> Battle["Battle Rewards"]
        Rewards --> Victory["Victory/Defeat"]
        Rewards --> Death["Unit Death Value"]
        
        Observations --> Move["Movement Features"]
        Observations --> Agent["Agent Features"]
        Observations --> EnemyObs["Enemy Features"]
        Observations --> AllyObs["Ally Features"]
        
        SC2 --> Actions["Action Space"]
        Actions --> NoOp["No-Op"]
        Actions --> Stop["Stop"]
        Actions --> Move4["Move (4 directions)"]
        Actions --> Attack["Attack Enemies"]
    end
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-1142]()

Key features:
- **Maps**: Various scenarios with different unit compositions and challenges
- **Partially Observable**: Agents have limited sight range and can only observe units within it
- **Observation Space**: Includes movement features, enemy/ally information, and agent's own features
- **Action Space**: Movement in four directions, stop, attack specific enemies
- **Reward Structure**: Based on damage dealt, units killed, and mission outcome

The StarCraft environment provides a complex test bed for multi-agent coordination, as agents must work together to defeat enemy units while managing their own survival.

### 2. Multi-Particle Environment (MPE)

The Multi-Particle Environment consists of simple 2D particle-world scenarios where agents interact with each other and their environment.

```mermaid
flowchart TD
    subgraph "Multi-Particle Environment"
        MPE["MPE Environment"] --> Scenarios["Scenarios"]
        MPE --> Physics["Physics Engine"]
        MPE --> Agents["Agent Types"]
        
        Scenarios --> Spread["simple_spread"]
        Scenarios --> Comm["simple_speaker_listener (Comm)"]
        Scenarios --> Ref["simple_reference"]
        
        Physics --> Position["Position"]
        Physics --> Velocity["Velocity"]
        Physics --> Collision["Collision"]
        
        Agents --> Speaker["Speaker Agent"]
        Agents --> Listener["Listener Agent"]
        Agents --> Physical["Physical Agent"]
        
        MPE --> Rewards["Reward Types"]
        Rewards --> Global["Global Reward"]
        Rewards --> Individual["Individual Rewards"]
        
        MPE --> ActionSpace["Action Space"]
        ActionSpace --> Physical["Physical Actions"]
        ActionSpace --> Communication["Communication Actions"]
    end
```

Sources: [README.md:88-100](), [onpolicy/runner/shared/mpe_runner.py:11-248](), [onpolicy/runner/separated/mpe_runner.py:16-312]()

Key features:
- **Scenarios**: 
  - `simple_spread`: Agents must cover landmarks while avoiding collisions
  - `simple_speaker_listener`: Communication scenario where speaker must guide listener
  - `simple_reference`: Cooperative reference game
- **Multi-modal Actions**: Some scenarios include physical and communication actions
- **Individual Rewards**: Agents may receive individual feedback for their actions
- **Simple Physics**: 2D physics with position, velocity, and basic collision

MPE provides simpler environments than SMAC but allows for testing different aspects of multi-agent learning, particularly communication and coordination.

### 3. Hanabi

Hanabi is a cooperative card game where players have imperfect information about their own cards but can see others' cards. The goal is to build a firework display by playing cards in the correct sequence.

```mermaid
flowchart TD
    subgraph "Hanabi Environment"
        Hanabi["Hanabi Environment"] --> GameState["Game State"]
        Hanabi --> Actions["Action Types"]
        Hanabi --> Observations["Observation Space"]
        
        GameState --> Deck["Card Deck"]
        GameState --> Hands["Player Hands"]
        GameState --> Board["Play Area"]
        GameState --> Hints["Hint Tokens"]
        GameState --> Lives["Life Tokens"]
        
        Actions --> Play["Play Card"]
        Actions --> Discard["Discard Card"]
        Actions --> GiveHint["Give Hint"]
        
        Observations --> OtherCards["Other Players' Cards"]
        Observations --> HintInfo["Received Hints"]
        Observations --> BoardState["Board State"]
        Observations --> TokenCounts["Token Counts"]
        
        Hanabi --> Reward["Team Score"]
    end
```

Sources: [README.md:76-86]()

Key features:
- **Cooperative**: Players work together to achieve the highest possible score
- **Imperfect Information**: Players cannot see their own cards
- **Communication Constraint**: Limited ability to communicate through hint tokens
- **Common Reward**: All agents receive the same team score

Hanabi challenges agents to develop efficient communication protocols and inference capabilities to achieve coordination with limited information.

### 4. Google Research Football (GRF)

Google Research Football is a reinforcement learning environment where agents control football (soccer) players in a physics-based 3D world.

```mermaid
flowchart TD
    subgraph "Google Research Football"
        GRF["GRF Environment"] --> GameState["Game State"]
        GRF --> ActionSpace["Action Space"]
        GRF --> ObservationSpace["Observation Space"]
        
        GameState --> PlayerPositions["Player Positions"]
        GameState --> BallPosition["Ball Position"]
        GameState --> GameMode["Game Mode"]
        GameState --> Score["Score"]
        
        ActionSpace --> Movement["Movement Actions"]
        ActionSpace --> BallControl["Ball Control"]
        ActionSpace --> Pass["Pass"]
        ActionSpace --> Shoot["Shoot"]
        
        ObservationSpace --> GameStateObs["Game State"]
        ObservationSpace --> SpatialFeatures["Spatial Features"]
        ObservationSpace --> PlayerFeatures["Player Features"]
        
        GRF --> Reward["Game Reward"]
        Reward --> Goals["Goals Scored"]
        Reward --> GameOutcome["Win/Loss/Draw"]
    end
```

Sources: [README.md:101-103]()

Key features:
- **Team Sport Simulation**: Agents must cooperate as a team to win against opponents
- **Complex Physics**: Realistic physics-based football simulation
- **Hierarchical Tasks**: Multiple sub-tasks involved in playing football
- **Dense/Sparse Rewards**: Can be configured with different reward structures

GRF provides a challenging environment for multi-agent coordination in a dynamic, adversarial setting.

### 5. StarCraft II (SMAC) v2

SMAC v2.0 is an extension of the original SMAC benchmark with additional features and improvements.

```mermaid
flowchart TD
    subgraph "SMAC v2 Environment"
        SMACv2["SMAC v2 Environment"] --> Distributions["Environment Distributions"]
        SMACv2 --> Features["Enhanced Features"]
        SMACv2 --> Capabilities["Unit Capabilities"]
        
        Distributions --> Fixed["Fixed Distribution"]
        Distributions --> AllTeams["All Teams Distribution"]
        Distributions --> Position["Position Distribution"]
        
        Features --> AdvancedObs["Advanced Observations"]
        Features --> EnhancedRewards["Enhanced Rewards"]
        
        Capabilities --> UnitTypes["Different Unit Types"]
        Capabilities --> Abilities["Unit Abilities"]
    end
```

Sources: [README.md:3](), [README.md:20](), [README.md:74]()

Key features:
- **Environment Distributions**: Multiple distribution types for increased variability
- **Enhanced Capabilities**: More sophisticated unit capabilities and interactions
- **Procedural Generation**: Support for generating diverse scenarios
- **Same Core Interface**: Maintains compatibility with the original SMAC interface

SMAC v2 offers more challenging and diverse scenarios while maintaining backward compatibility with the original SMAC environment.

## Environment Interface

All environments in the framework implement a common interface pattern to ensure consistency across different environment types. This standardization allows the training algorithms to work with any supported environment.

```mermaid
classDiagram
    class Environment {
        +reset() List
        +step(actions) List
        +get_obs() List
        +get_state() List
        +get_avail_actions() List
        +render() Image
        +close() None
    }
    
    class StarCraft2Env {
        +map_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +reward_battle() Float
        +get_unit_by_id(id) Unit
        +get_obs_agent(agent_id) Array
        +get_state(agent_id) Array
    }
    
    class MPEEnv {
        +scenario_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +get_obs() List
        +get_state() List
    }
    
    class HanabiEnv {
        +players: Integer
        +hand_size: Integer
        +get_obs() List
        +get_state() List
    }
    
    class GRFEnv {
        +scenario_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +get_obs() List
        +get_state() List
    }
    
    Environment <|-- StarCraft2Env
    Environment <|-- MPEEnv
    Environment <|-- HanabiEnv
    Environment <|-- GRFEnv
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-1142](), [onpolicy/runner/shared/mpe_runner.py:11-249](), [onpolicy/runner/separated/mpe_runner.py:16-313]()

## Observation and State Spaces

The distinction between observations and states is important in multi-agent environments:

- **Observations**: Local information available to individual agents
- **State**: Global information about the entire environment (may not be available during execution)

This table summarizes the observation and state spaces for each environment:

| Environment | Observation Space | State Space | Centralized Value Function |
|-------------|------------------|------------|---------------------------|
| StarCraft II | Agent's view of allies, enemies, and terrain | Full information about all units and map | Optional |
| MPE | Agent's position, velocity, other visible entities | Concatenated observations or full environment state | Optional |
| Hanabi | Visible cards, hints received, game state | Full game state including all players' cards | Usually required |
| GRF | Player's view of the field, ball, and nearby players | Full game state including all players and ball | Optional |

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:978-1142](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:1152-1325](), [onpolicy/runner/shared/mpe_runner.py:132-139]()

## Environment Integration with Runners

The environment is accessed through Runner classes that handle the training loop, data collection, and agent-environment interaction. There are two main types of runners:

1. **Shared Policy Runners**: All agents share the same policy network
2. **Separated Policy Runners**: Each agent has its own policy network

```mermaid
sequenceDiagram
    participant Runner as Runner
    participant Env as Environment
    participant Buffer as ReplayBuffer
    participant Trainer as Trainer
    
    Runner->>Env: reset()
    Env-->>Runner: initial_obs, initial_state
    
    loop For each episode
        loop For each step
            Runner->>Trainer: get_actions(obs)
            Trainer-->>Runner: actions
            Runner->>Env: step(actions)
            Env-->>Runner: next_obs, rewards, dones, info
            Runner->>Buffer: insert(obs, actions, rewards, etc.)
        end
        Runner->>Buffer: compute_returns()
        Runner->>Trainer: update_policy(buffer_data)
    end
```

Sources: [onpolicy/runner/shared/mpe_runner.py:16-94](), [onpolicy/runner/separated/mpe_runner.py:20-81]()

## Environment Configuration

Environments are configured through command-line arguments or configuration files. Key configuration parameters include:

| Parameter | Description | Applicable Environments |
|-----------|-------------|------------------------|
| `env_name` | Name of the environment to use (e.g., "StarCraft2", "MPE") | All |
| `map_name` / `scenario_name` | Specific map or scenario within the environment | SMAC, MPE, GRF |
| `episode_length` | Maximum number of steps per episode | All |
| `n_rollout_threads` | Number of parallel environments for data collection | All |
| `use_centralized_V` | Whether to use centralized value function | All |
| `use_obs_instead_of_state` | Use observations instead of state for centralized critic | All |

Sources: [README.md:35-39]()

## Summary

The multi-agent environments in this framework provide diverse challenges for testing and developing cooperative multi-agent reinforcement learning algorithms. Each environment offers unique characteristics:

- **StarCraft II**: Complex tactical combat requiring coordinated action
- **MPE**: Simpler physics-based scenarios with optional communication
- **Hanabi**: Limited information cooperative game with communication constraints
- **GRF**: Dynamic team sports simulation with hierarchical tasks
- **SMAC v2**: Enhanced version of SMAC with more diverse scenarios

These environments integrate with the MAPPO algorithm through a standardized interface, allowing for consistent training and evaluation across different domains. The framework's modular design enables researchers to focus on algorithm development while leveraging established environment implementations.

---

# Page: StarCraft II Environment

# StarCraft II Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/utils/popart.py](onpolicy/algorithms/utils/popart.py)
- [onpolicy/envs/starcraft2/SMACv2_modified.py](onpolicy/envs/starcraft2/SMACv2_modified.py)
- [onpolicy/envs/starcraft2/StarCraft2_Env.py](onpolicy/envs/starcraft2/StarCraft2_Env.py)
- [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py](onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py)

</details>



This document details the StarCraft II environment implementation in the on-policy MARL framework. It explains the environment architecture, observation and action spaces, reward mechanisms, and advanced features. For information about other environments like Multi-Particle Environment, see [Multi-Particle Environment](#4.2).

## Overview

The StarCraft II environment provides a multi-agent setting for micromanagement scenarios where each agent controls an individual unit in the StarCraft II game. It serves as a challenging testbed for cooperative multi-agent reinforcement learning algorithms. The environment is based on the StarCraft Multi-Agent Challenge (SMAC) and interfaces with the StarCraft II game through the PySC2 library.

```mermaid
graph TD
    classDef interfaces stroke-dasharray: 5 5
    classDef mainClasses stroke-width:2px

    MARL["MARL Training System"] --> Runners["Runners (SharedRunner)"]
    Runners --> EnvWrappers["Environment Wrappers"]
    EnvWrappers --> StarCraft2_Env["StarCraft2_Env"]
    EnvWrappers --> SMACv2["SMACv2"]
    
    StarCraft2_Env --> |"implements"| MultiAgentEnv["MultiAgentEnv Interface"]
    SMACv2 --> |"wraps"| StarCraftCapabilityEnvWrapper["StarCraftCapabilityEnvWrapper"]
    StarCraftCapabilityEnvWrapper --> |"wraps"| StarCraft2v2["StarCraft2v2"]
    StarCraft2v2 --> |"implements"| MultiAgentEnv
    
    StarCraft2_Env --> |"communicates with"| PySC2["PySC2 API"]
    StarCraft2v2 --> |"communicates with"| PySC2
    PySC2 --> SC2["StarCraft II Game"]
    
    class MultiAgentEnv interfaces
    class StarCraft2_Env,SMACv2,StarCraft2v2 mainClasses
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:5-6](), [onpolicy/envs/starcraft2/SMACv2_modified.py:1-18]()

## Environment Architecture

The StarCraft II environment implements the `MultiAgentEnv` interface, providing a standardized way for runners to interact with the environment. There are three main implementations available:

1. **StarCraft2_Env**: The original SMAC environment
2. **SMACv2**: An enhanced version with additional features
3. **StarCraft2v2**: Extended version with capability modifiers

### Core Components

```mermaid
classDiagram
    class StarCraft2Env {
        +agents: Dict
        +enemies: Dict
        +n_agents: int
        +n_enemies: int
        +episode_limit: int
        +n_actions: int
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_agent_actions(agent_id)
        +get_avail_actions()
    }
    
    class MultiAgentEnv {
        <<interface>>
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
    }
    
    class SMACv2 {
        +env: StarCraftCapabilityEnvWrapper
        +n_agents: int
        +reset()
        +step(actions)
    }
    
    StarCraft2Env --|> MultiAgentEnv
    SMACv2 --|> MultiAgentEnv
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-66](), [onpolicy/envs/starcraft2/SMACv2_modified.py:6-18]()

## Environment Initialization

When initializing the StarCraft II environment, various parameters can be configured to customize the environment:

```python
# Example initialization parameters
starcraft_args = {
    "map_name": "8m",           # SC2 map to use
    "step_mul": 8,              # Game steps per agent step
    "move_amount": 2,           # Distance units move per step
    "difficulty": "7",          # AI difficulty
    "reward_only_positive": True, # Use only positive rewards
    "obs_all_health": True,     # Observe all units' health
    "obs_own_health": True,     # Observe own health
    "obs_last_action": True,    # Include last action in observation
    "obs_pathing_grid": False,  # Include pathing grid in observation
    "obs_terrain_height": False, # Include terrain height in observation
    "state_last_action": True   # Include last action in global state
}
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:68-205](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:72-211]()

## Observation and State Spaces

### Agent Observations

Each agent receives a limited observation of the environment based on its sight range. The observation includes:

```mermaid
graph TD
    subgraph "Agent Observation"
        MovementFeats["Movement Features"]
        EnemyFeats["Enemy Features"]
        AllyFeats["Ally Features"]
        OwnFeats["Own Features"]
        
        MovementFeats --> AvailActions["Available Move Actions"]
        MovementFeats --> PathingGrid["Pathing Grid (optional)"]
        MovementFeats --> TerrainHeight["Terrain Height (optional)"]
        
        EnemyFeats --> CanAttack["Can Attack"]
        EnemyFeats --> EnemyDist["Distance"]
        EnemyFeats --> EnemyPos["Relative Position"]
        EnemyFeats --> EnemyHealth["Health (if visible)"]
        EnemyFeats --> EnemyShield["Shield (if applicable)"]
        EnemyFeats --> EnemyType["Unit Type"]
        
        AllyFeats --> Visible["Visibility"]
        AllyFeats --> AllyDist["Distance"]
        AllyFeats --> AllyPos["Relative Position"]
        AllyFeats --> AllyHealth["Health"]
        AllyFeats --> AllyShield["Shield (if applicable)"]
        AllyFeats --> AllyType["Unit Type"]
        AllyFeats --> AllyLastAction["Last Action (optional)"]
        
        OwnFeats --> OwnHealth["Own Health"]
        OwnFeats --> OwnShield["Own Shield (if applicable)"]
        OwnFeats --> OwnType["Own Unit Type"]
    end
```

The observation space is defined by:

| Component | Description | Size |
|-----------|-------------|------|
| Movement Features | Available move actions, pathing grid, terrain height | Variable |
| Enemy Features | Information about visible enemies | n_enemies × features_per_enemy |
| Ally Features | Information about visible allies | (n_agents-1) × features_per_ally |
| Own Features | Agent's own information | Variable |

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:978-1142](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:1452-1694]()

### Global State

The global state provides complete information about all units in the environment and is used for centralized training:

```mermaid
graph TD
    subgraph "Global State"
        AllAllyFeats["All Ally Features"]
        AllEnemyFeats["All Enemy Features"]
        AllLastActions["All Last Actions (optional)"]
        TimeStep["Timestep Number (optional)"]
        
        AllAllyFeats --> AllyHealth["Health"]
        AllAllyFeats --> AllyCooldown["Cooldown/Energy"]
        AllAllyFeats --> AllyPos["Relative Position"]
        AllAllyFeats --> AllyShield["Shield (if applicable)"]
        AllAllyFeats --> AllyType["Unit Type"]
        
        AllEnemyFeats --> EnemyHealth["Health"]
        AllEnemyFeats --> EnemyPos["Relative Position"]
        AllEnemyFeats --> EnemyShield["Shield (if applicable)"]
        AllEnemyFeats --> EnemyType["Unit Type"]
    end
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:1152-1158](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:1696-1927]()

## Action Space

Each agent can perform the following actions:

```mermaid
graph LR
    subgraph "Agent Action Space"
        NoOp["0: No-op (dead only)"]
        Stop["1: Stop"]
        Move["2-5: Move"]
        Attack["6+: Attack/Heal"]
        
        Move --> North["2: Move North"]
        Move --> South["3: Move South"]
        Move --> East["4: Move East"]
        Move --> West["5: Move West"]
        
        Attack --> Enemies["Attack Enemy Units"]
        Attack --> Allies["Heal Ally Units (Medivac)"]
    end
```

The action space is discrete with size determined by:
- 1 No-op action (only valid when agent is dead)
- 1 Stop action
- 4 Move actions (North, South, East, West)
- n_enemies Attack actions

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:617-710](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:717-856]()

## Reward Function

The reward function incentivizes agents to work together to defeat enemy units:

```mermaid
flowchart LR
    subgraph "Reward Components"
        DamageToEnemy["Damage to Enemy Units"]
        KillReward["Reward for Killing Enemies"]
        WinReward["Reward for Winning Battle"]
        DamageToAlly["Penalty for Taking Damage (optional)"]
        DeathPenalty["Penalty for Ally Deaths (optional)"]
    end

    DamageToEnemy --> |"+"| TotalReward["Total Reward"]
    KillReward --> |"+"| TotalReward
    WinReward --> |"+"| TotalReward
    DamageToAlly --> |"-"| TotalReward
    DeathPenalty --> |"-"| TotalReward
```

The reward calculation parameters include:
- `reward_sparse`: Boolean, receive 1/-1 reward for winning/losing (simplifies reward)
- `reward_only_positive`: Boolean, whether to include penalties for damage taken
- `reward_death_value`: Float, reward for killing an enemy unit
- `reward_win`: Float, reward for winning the battle
- `reward_defeat`: Float, reward for losing the battle
- `reward_negative_scale`: Float, scaling factor for negative rewards

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:809-864](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:975-1033]()

## Advanced Features

### SMACv2 Extended Features

SMACv2 extends the original environment with additional features:

| Feature | Description |
|---------|-------------|
| Capability Modifiers | Stochastic attack probabilities and health levels |
| Conic Field of View | Directional vision for units |
| Random Start Positions | Configure random unit placements |
| Team Generation | Customize team compositions |
| Enemy Masking | Hide specific enemies from specific agents |

Sources: [onpolicy/envs/starcraft2/SMACv2_modified.py:1-54](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:249-275]()

### Reward Normalization

Value normalization is used to stabilize training by normalizing rewards:

```mermaid
flowchart TD
    subgraph "Value Normalization Process"
        RewardInput["Raw Environment Reward"]
        UpdateStats["Update Running Statistics (μ, σ)"]
        NormalizeValue["Normalize Value: (x - μ) / σ"]
        DenormalizeValue["Denormalize Value (for interpretation)"]
    end
    
    RewardInput --> UpdateStats
    UpdateStats --> NormalizeValue
    NormalizeValue --> DenormalizeValue
```

Sources: [onpolicy/algorithms/utils/popart.py:7-98]()

## Environment Lifecycle

The main interaction flow with the StarCraft II environment:

```mermaid
sequenceDiagram
    participant Runner as Runner
    participant Env as StarCraft2 Environment
    participant SC2 as StarCraft II Game
    
    Runner->>Env: Initialize environment
    Env->>SC2: _launch()
    SC2-->>Env: Game connection established
    
    Runner->>Env: reset()
    Env->>SC2: Reset game state
    SC2-->>Env: Initial state
    Env-->>Runner: observations, state, available_actions
    
    loop Training
        Runner->>Env: step(actions)
        Env->>SC2: Execute actions
        SC2-->>Env: Next state, rewards
        Env-->>Runner: observations, state, rewards, dones, infos, available_actions
    end
    
    Runner->>Env: close()
    Env->>SC2: Close connection
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:330-436](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:455-615]()

## Unit Types and Maps

The environment supports different map types and unit compositions:

| Map Type | Units | Description |
|----------|-------|-------------|
| MMM | Marines, Marauders, Medivacs | Combined arms with healing support |
| marines | Marines only | Homogeneous unit type |
| zealots | Zealots only | Melee units |
| stalkers_and_zealots | Stalkers and Zealots | Mixed Protoss units |
| bane | Zerglings and Banelings | Melee and explosive units |
| colossi_stalkers_zealots | Colossi, Stalkers, Zealots | Three Protoss unit types |

Units have different attributes including:
- Health and shields (for Protoss units)
- Attack range
- Sight range
- Cooldown time

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:28-46](), [onpolicy/envs/starcraft2/StarCraft2v2/starcraft2.py:28-46]()

## Usage Example

The StarCraft II environment can be used with the on-policy MARL framework as follows:

```python
# 1. Initialize the environment
env = StarCraft2Env(args)

# 2. Reset the environment
obs, state, available_actions = env.reset()

# 3. Agent-environment interaction loop
done = False
while not done:
    # Get actions from policy
    actions = policy.get_actions(obs, available_actions)
    
    # Execute actions in environment
    next_obs, next_state, rewards, dones, infos, next_available_actions = env.step(actions)
    
    # Store experience
    buffer.insert(obs, state, actions, rewards, next_obs, next_state, dones, available_actions)
    
    # Update for next iteration
    obs = next_obs
    state = next_state
    available_actions = next_available_actions
    done = all(dones)

# 4. Close environment when done
env.close()
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:381-436](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:455-615]()

---

# Page: Multi-Particle Environment (MPE)

# Multi-Particle Environment (MPE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/runner/separated/mpe_runner.py](onpolicy/runner/separated/mpe_runner.py)
- [onpolicy/runner/shared/mpe_runner.py](onpolicy/runner/shared/mpe_runner.py)
- [onpolicy/scripts/render/render_mpe.py](onpolicy/scripts/render/render_mpe.py)
- [onpolicy/scripts/render_mpe.sh](onpolicy/scripts/render_mpe.sh)

</details>



## Purpose and Scope

This document details the Multi-Particle Environment (MPE) implementation in the on-policy MARL framework. MPE provides a set of cooperative, competitive, and communication-based multi-agent scenarios for testing and developing multi-agent reinforcement learning algorithms. This page explains how MPE is structured, integrated, and utilized within the codebase.

For information about other supported environments like StarCraft II, see [StarCraft II Environment](#4.1) or [Other Environments](#4.3) for Hanabi and Google Research Football.

## 1. Overview of MPE

The Multi-Particle Environment (MPE) provides simple multi-agent physics-based scenarios that can be used to test various aspects of multi-agent reinforcement learning, including:

- Cooperative navigation
- Communication between agents
- Predator-prey dynamics
- Physical interaction between agents

MPE is implemented in the codebase as a wrapper around the OpenAI MPE environment, adapted for integration with the on-policy MARL framework.

```mermaid
graph TD
    subgraph "MPE Integration in On-Policy Framework"
        MPEEnv["MPEEnv Class"]
        SharedRunner["Shared MPE Runner"]
        SeparatedRunner["Separated MPE Runner"]
        Config["Configuration System"]
        
        Config --> |"scenario_name, num_agents"| MPEEnv
        MPEEnv --> SharedRunner
        MPEEnv --> SeparatedRunner
        
        SharedRunner --> |"Centralized Training"| PolicyUpdate["Policy Update"]
        SeparatedRunner --> |"Decentralized Training"| PolicyUpdate
    end
```

Sources: [onpolicy/runner/shared/mpe_runner.py](), [onpolicy/runner/separated/mpe_runner.py](), [onpolicy/scripts/render/render_mpe.py:15-25]()

## 2. Supported Scenarios

MPE includes multiple scenarios that can be specified via configuration. Some of the key scenarios include:

| Scenario Name | Description | Key Features |
|---------------|-------------|--------------|
| simple_spread | Agents cooperate to cover landmarks | Cooperative navigation |
| simple_speaker_listener | Communication between speaker and listener agents | Agent communication |
| simple_adversary | Adversarial scenario with competing agents | Competitive dynamics |
| simple_crypto | Agents must learn to communicate securely | Secure communication |
| simple_push | Agents interact physically to move objects | Physical interaction |
| simple_tag | Predator-prey scenario | Dynamic pursuit |

The scenario can be specified using the `--scenario_name` argument during runtime, along with related parameters like `--num_agents` and `--num_landmarks`.

Sources: [onpolicy/scripts/render_mpe.sh:3-5](), [onpolicy/scripts/render/render_mpe.py:35-39]()

## 3. MPE Environment Architecture

The MPE environment is structured to provide a standard interface for interaction with the MARL algorithms, while maintaining the specific characteristics of multi-agent particle-based physics.

```mermaid
classDiagram
    class MPEEnv {
        scenario
        world
        agents
        reset()
        step(actions)
        render()
        close()
    }
    
    class BaseRunner {
        envs
        eval_envs
        buffer
        run()
        warmup()
        collect()
        insert()
        compute()
        train()
    }
    
    class MPERunner {
        run()
        warmup()
        collect()
        insert()
        eval()
        render()
    }
    
    BaseRunner <|-- MPERunner
    MPERunner --> MPEEnv : uses
```

The environment handles:
- Initialization of agents and landmarks based on the scenario
- Physics simulation for agent movement and interactions
- Observation generation for each agent
- Reward calculation based on scenario-specific goals
- Episode termination conditions

Sources: [onpolicy/runner/shared/mpe_runner.py:11-13](), [onpolicy/runner/separated/mpe_runner.py:16-18]()

## 4. MPE Runners

The codebase provides two types of runners for MPE, supporting different training approaches:

### 4.1 Shared Policy Runner

The shared policy runner (`MPERunner` in the shared module) implements a centralized training approach where all agents share the same policy network, appropriate for homogeneous agent scenarios.

Key functionality:
- Collects experiences from all agents simultaneously
- Updates a single shared policy
- Handles observation and action conversion specific to MPE

```mermaid
sequenceDiagram
    participant Runner as "MPERunner (Shared)"
    participant Env as "MPE Environment"
    participant Policy as "Shared Policy"
    participant Buffer as "Replay Buffer"
    
    Runner->>Env: reset()
    Env-->>Runner: initial observations
    Runner->>Buffer: store initial observations
    
    loop Episode Steps
        Runner->>Policy: get_actions(obs)
        Policy-->>Runner: actions, values, states
        Runner->>Env: step(actions)
        Env-->>Runner: new_obs, rewards, dones, infos
        Runner->>Buffer: insert experiences
    end
    
    Runner->>Buffer: compute returns & advantages
    Runner->>Policy: update policy
```

Sources: [onpolicy/runner/shared/mpe_runner.py:16-80]()

### 4.2 Separated Policy Runner

The separated policy runner implements a decentralized training approach where each agent has its own distinct policy network, appropriate for heterogeneous agent scenarios like the speaker-listener scenario.

Key differences from shared runner:
- Maintains separate policies for each agent
- Handles agent-specific observation and action spaces
- Processes individual rewards and updates

Sources: [onpolicy/runner/separated/mpe_runner.py:20-80]()

## 5. Data Flow and Processing

### 5.1 Observation Handling

MPE environments provide observations specific to each agent. Depending on the training approach, these observations are processed differently:

- In centralized value function mode (`use_centralized_V=True`):
  - Individual agent observations are used for actor networks
  - Concatenated observations from all agents are used for critic networks

- In decentralized mode (`use_centralized_V=False`):
  - Each agent uses only its own observations for both actor and critic

Sources: [onpolicy/runner/shared/mpe_runner.py:85-93](), [onpolicy/runner/separated/mpe_runner.py:86-95]()

### 5.2 Action Processing

MPE agents can use different action spaces, which are processed in the runners:

- For `Discrete` action spaces, actions are converted to one-hot vectors
- For `MultiDiscrete` action spaces, each dimension is converted to one-hot and concatenated

This conversion is necessary to interface with the environment's action input format.

```mermaid
flowchart TD
    A["Agent Policy Output (action indices)"] --> B{"Action Space Type?"}
    B -->|"Discrete"| C["Convert to one-hot vector"]
    B -->|"MultiDiscrete"| D["For each dimension: \n Convert to one-hot"]
    D --> E["Concatenate all dimensions"]
    C --> F["Final Environment Action"]
    E --> F
```

Sources: [onpolicy/runner/shared/mpe_runner.py:111-121](), [onpolicy/runner/separated/mpe_runner.py:118-128]()

## 6. Reward Structure

MPE scenarios provide both team rewards and individual rewards. The runners track and log both types:

- Team rewards contribute to the overall policy gradient
- Individual rewards are logged for evaluation and analysis

For the shared policy setup, average episode rewards are calculated across all agents. For separated policies, rewards are tracked per agent.

Sources: [onpolicy/runner/shared/mpe_runner.py:62-75](), [onpolicy/runner/separated/mpe_runner.py:67-76]()

## 7. Training and Evaluation

### 7.1 Training Process

The training loop for MPE follows these steps:
1. Initialize the environment with a specified scenario
2. Collect experiences (observations, actions, rewards) for a fixed episode length
3. Compute returns and advantages
4. Update the policy (shared or separated)
5. Evaluate periodically if enabled
6. Save model checkpoints at specified intervals

Sources: [onpolicy/runner/shared/mpe_runner.py:16-79](), [onpolicy/runner/separated/mpe_runner.py:20-80]()

### 7.2 Evaluation

Evaluation in MPE is performed using separate evaluation environments:
1. Reset the evaluation environment
2. Run episodes with deterministic action selection (no exploration)
3. Track and log performance metrics
4. Return to training

Sources: [onpolicy/runner/shared/mpe_runner.py:141-183](), [onpolicy/runner/separated/mpe_runner.py:179-237]()

## 8. Visualization and Rendering

MPE environments can be rendered to visualize agent behavior:

- During training: Disabled by default for performance
- For evaluation: Can be enabled with `--use_render`
- For saved models: Using the render script

The render functionality supports both:
- Human-viewable rendering for real-time visualization
- RGB array output for saving videos or GIFs

```mermaid
flowchart TD
    A["Load Trained Model"] --> B["Initialize MPE Environment"]
    B --> C["Reset Environment"]
    C --> D["Get Agent Actions"]
    D --> E["Apply Actions"]
    E --> F["Render Frame"]
    F --> G{"Episode Done?"}
    G -->|"No"| D
    G -->|"Yes"| H{"More Episodes?"}
    H -->|"Yes"| C
    H -->|"No"| I["Save GIF/Video (if enabled)"]
```

Sources: [onpolicy/runner/shared/mpe_runner.py:185-248](), [onpolicy/runner/separated/mpe_runner.py:239-312](), [onpolicy/scripts/render_mpe.sh:1-17]()

## 9. Configuration Parameters

Key configuration parameters for MPE include:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `--scenario_name` | MPE scenario to use | simple_spread, simple_speaker_listener |
| `--num_agents` | Number of agents in the environment | 2, 3, 5 |
| `--num_landmarks` | Number of landmarks (scenario-specific) | 3 |
| `--episode_length` | Steps per episode | 25, 50, 100 |
| `--share_policy` | Whether to use shared policy across agents | True, False |
| `--use_centralized_V` | Whether to use centralized value function | True, False |

The parameters determine the specific MPE scenario and how it integrates with the MARL algorithms.

Sources: [onpolicy/scripts/render_mpe.sh:3-5](), [onpolicy/scripts/render/render_mpe.py:35-43]()

## 10. Integration with Algorithms

MPE environments are compatible with the following algorithms in the framework:

1. **MAPPO/RMAPPO**: Multi-Agent Proximal Policy Optimization (with or without RNN)
2. **IPPO**: Independent PPO (decentralized training)
3. **HAPPO/HATRPO**: Heterogeneous-Agent PPO/TRPO
4. **MAT**: Multi-Agent Transformer

Each algorithm can be selected using the `--algorithm_name` parameter, with algorithm-specific settings automatically configured.

Note that certain scenarios have specific requirements. For example, the `simple_speaker_listener` scenario cannot use shared policy due to the inherent difference in agent roles.

Sources: [onpolicy/scripts/render/render_mpe.py:50-65](), [onpolicy/scripts/render/render_mpe.py:64-65]()

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides technical documentation for the Hanabi and Google Research Football (GRF) environments supported in the on-policy MARL framework. For information about StarCraft II environments, see [StarCraft II Environment](#4.1), and for Multi-Particle Environments, see [Multi-Particle Environment (MPE)](#4.2).

## 1. Environment Integration Architecture

The Hanabi and GRF environments are integrated into the codebase following the same pattern as other supported environments, with environment-specific wrappers and dedicated runners.

```mermaid
graph TD
    Environment["Environment Base Class"] --> HanabiEnv["HanabiEnv"]
    Environment --> FootballEnv["FootballEnv"]
    
    HanabiEnv --> HanabiWrapper["Hanabi Learning Environment Wrapper"]
    FootballEnv --> GRFWrapper["Google Research Football Wrapper"]
    
    Runner["Base Runner"] --> SharedRunner["Shared Policy Runner"]
    Runner --> SeparatedRunner["Separated Policy Runner"]
    
    SharedRunner --> HanabiSharedRunner["HanabiRunner (Shared)"]
    SharedRunner --> FootballSharedRunner["FootballRunner (Shared)"]
    
    SeparatedRunner --> HanabiSeparatedRunner["HanabiRunner (Separated)"]
    SeparatedRunner --> FootballSeparatedRunner["FootballRunner (Separated)"]
    
    HanabiSharedRunner --> HanabiEnv
    FootballSharedRunner --> FootballEnv
    HanabiSeparatedRunner --> HanabiEnv
    FootballSeparatedRunner --> FootballEnv
```

Sources: [README.md:16-19]()

## 2. Hanabi Environment

Hanabi is a cooperative card game that requires coordination with limited communication, making it an excellent testbed for cooperative MARL algorithms.

### 2.1 Installation and Setup

The Hanabi environment requires a specific installation process:

```bash
pip install cffi
cd envs/hanabi
mkdir build & cd build
cmake ..
make -j
```

The environment is built as a wrapper around the DeepMind Hanabi Learning Environment with modifications to make it compatible with the on-policy algorithms.

Sources: [README.md:76-85]()

### 2.2 Environment Structure

```mermaid
graph TD
    HanabiEnv["HanabiEnv Class"] --> ObsSpace["Observation Space"]
    HanabiEnv --> ActSpace["Action Space"]
    HanabiEnv --> StateRep["State Representation"]
    
    ObsSpace --> CardFeatures["Card Features (Color/Rank)"]
    ObsSpace --> HintInfo["Hint Information"]
    ObsSpace --> BoardState["Board State"]
    
    ActSpace --> PlayCard["Play Card Actions"]
    ActSpace --> DiscardCard["Discard Card Actions"]
    ActSpace --> GiveHint["Give Hint Actions"]
    
    StateRep --> FullGameState["Full Game State"]
    StateRep --> AgentView["Agent-Specific Views"]
```

### 2.3 Runner Integration

The Hanabi environment has dedicated runners for both shared and separated policy training, located in:
- Shared: `onpolicy/runner/shared/hanabi_runner.py`
- Separated: `onpolicy/runner/separated/hanabi_runner.py`

These runners handle environment-specific logic for collecting experiences and training policies on Hanabi.

### 2.4 Models and Evaluation

Pre-trained Hanabi models are available through a Google Drive link mentioned in the README. The repository provides an evaluation script (`eval_hanabi_forward.sh`) for evaluating Hanabi policies over 100,000 trials to get statistically significant performance measurements.

Sources: [README.md:86]()

## 3. Google Research Football (GRF) Environment

GRF provides a multi-agent football (soccer) simulation environment where agents control players in a game, requiring coordination and strategic planning.

### 3.1 Installation

GRF requires installation from the Google Research Football repository:

```bash
# Follow installation instructions from the football repository
# as referenced in the README
```

Sources: [README.md:101-103]()

### 3.2 Environment Structure

```mermaid
graph TD
    FootballEnv["FootballEnv Class"] --> ObservationSpace["Observation Space"]
    FootballEnv --> ActionSpace["Action Space"]
    FootballEnv --> Rewards["Reward Function"]
    
    ObservationSpace --> PlayerFeatures["Player Features"]
    ObservationSpace --> BallFeatures["Ball Features"]
    ObservationSpace --> GameState["Game State"]
    
    PlayerFeatures --> Position["Position"]
    PlayerFeatures --> Orientation["Orientation"]
    PlayerFeatures --> TeamInfo["Team Information"]
    
    ActionSpace --> Movement["Movement Actions"]
    ActionSpace --> BallControl["Ball Control Actions"]
    ActionSpace --> SpecialActions["Special Actions"]
    
    Movement --> Directions["Directional Movement"]
    BallControl --> Pass["Pass Ball"]
    BallControl --> Shoot["Shoot Ball"]
    SpecialActions --> Slide["Slide Tackle"]
    SpecialActions --> Sprint["Sprint"]
    
    Rewards --> GoalReward["Goal-based Reward"]
    Rewards --> ProgressReward["Progress Rewards"]
```

### 3.3 Runner Integration

The GRF environment has dedicated runners for both shared and separated policy training, located in:
- Shared: `onpolicy/runner/shared/football_runner.py`
- Separated: `onpolicy/runner/separated/football_runner.py`

These runners handle the environment-specific logic for collecting experiences and training policies on the GRF environment.

## 4. Usage

### 4.1 Training Scripts

The repository includes dedicated training scripts for both environments:

| Environment | Script | Purpose |
|-------------|--------|---------|
| Hanabi | `train_hanabi.sh` | Train MAPPO/HAPPO/MAT on Hanabi |
| GRF | `train_football.sh` | Train MAPPO/HAPPO/MAT on Google Research Football |

### 4.2 Configuration

Both environments support specialized configuration parameters in the `config.py` file, allowing customization of:

- Number of agents
- Episode length
- Environment-specific parameters
- Reward scaling

### 4.3 Evaluation

For Hanabi, a dedicated evaluation script is provided:

```bash
./eval_hanabi_forward.sh
```

This script evaluates the trained policy over 100,000 trials, producing statistically significant performance measurements.

Sources: [README.md:115]()

## 5. Integration with Training Pipeline

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Runner as Environment Runner
    participant Env as Environment (Hanabi/GRF)
    participant Algo as Algorithm (MAPPO/HAPPO/MAT)
    participant Buffer as Replay Buffer

    Script->>Runner: Initialize runner
    Runner->>Env: Create environment
    Runner->>Algo: Initialize algorithm
    Runner->>Buffer: Create replay buffer
    
    loop Training Loop
        Runner->>Env: Reset environment
        
        loop Episode
            Runner->>Algo: Get actions
            Algo-->>Runner: Return actions
            Runner->>Env: Step environment
            Env-->>Runner: Return observations, rewards, dones
            Runner->>Buffer: Store experience
        end
        
        Runner->>Buffer: Compute returns & advantages
        Runner->>Algo: Update policy
        
        alt Evaluation interval
            Runner->>Env: Evaluate policy
        end
    end
```

Sources: [README.md:112-115]()

## 6. Environment-Specific Features

### 6.1 Hanabi Features

- Cooperative gameplay with limited communication
- Partial observability (cannot see own cards)
- Discrete action space
- Team-based rewards (single score for all agents)

### 6.2 GRF Features

- Complex spatial coordination
- Continuous state space
- Multiple controllable agents
- Sparse rewards (primarily goal-based)
- Competitive scenarios with opposing team

## 7. Code Structure

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Hanabi Environment | `onpolicy/envs/hanabi/` | Hanabi environment wrapper and integration |
| GRF Environment | `onpolicy/envs/football/` | GRF environment wrapper and integration |
| Hanabi Runner (Shared) | `onpolicy/runner/shared/hanabi_runner.py` | Runner for shared policy training on Hanabi |
| Hanabi Runner (Separated) | `onpolicy/runner/separated/hanabi_runner.py` | Runner for separated policy training on Hanabi |
| GRF Runner (Shared) | `onpolicy/runner/shared/football_runner.py` | Runner for shared policy training on GRF |
| GRF Runner (Separated) | `onpolicy/runner/separated/football_runner.py` | Runner for separated policy training on GRF |
| Training Scripts | `onpolicy/scripts/train_hanabi.sh`, `onpolicy/scripts/train_football.sh` | Scripts for training on respective environments |

Sources: [README.md:15-29]()

---

# Page: Training & Evaluation

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/scripts/eval/eval_hanabi.py](onpolicy/scripts/eval/eval_hanabi.py)
- [onpolicy/scripts/train/train_hanabi_forward.py](onpolicy/scripts/train/train_hanabi_forward.py)
- [onpolicy/scripts/train/train_mpe.py](onpolicy/scripts/train/train_mpe.py)
- [onpolicy/scripts/train/train_smac.py](onpolicy/scripts/train/train_smac.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide on how to train and evaluate multi-agent reinforcement learning models using the on-policy framework. It covers the training process, available scripts, configuration options, and evaluation methods. For specific training guides for individual environments, see [SMAC Training](#5.1), [MPE Training](#5.2), and [Visualization & Rendering](#5.3).

## Training Process Overview

The training process in this framework follows a standard reinforcement learning pipeline with environment interaction, experience collection, and policy updates. The framework supports multiple environments (StarCraft II, MPE, Hanabi, GRF) and algorithms (MAPPO, HAPPO, HATRPO, MAT).

### Training Workflow

```mermaid
sequenceDiagram
    participant "Training Script" as Script
    participant "Runner" as Runner
    participant "Environment" as Env
    participant "Algorithm" as Algorithm
    participant "Replay Buffer" as Buffer
    participant "Policy" as Policy

    Script->>Runner: Initialize with config
    Runner->>Env: Create environment
    Runner->>Algorithm: Initialize algorithm
    Runner->>Buffer: Create replay buffer
    
    Note over Runner: Training Loop Start
    
    Runner->>Env: Reset environment
    loop For each episode
        loop For each step
            Runner->>Policy: Get actions
            Policy-->>Runner: Actions, values, states
            Runner->>Env: Step(actions)
            Env-->>Runner: Next observations, rewards, dones
            Runner->>Buffer: Insert experience
        end
        
        Runner->>Buffer: Compute returns & advantages
        Runner->>Algorithm: Update policy
        Algorithm->>Policy: Update networks
        
        alt Evaluation interval
            Runner->>Env: Evaluate policy
        end
        
        alt Save interval
            Runner->>Runner: Save model
        end
    end
    
    Note over Runner: Training Loop End
```

Sources: [onpolicy/scripts/train/train_smac.py:214-242](), [onpolicy/scripts/train/train_mpe.py:139-159]()

## Training Scripts

The codebase provides separate training scripts for different environments, all following a similar structure but with environment-specific configurations.

### Available Training Scripts

| Environment | Script | Description |
|-------------|--------|-------------|
| StarCraft II | `train_smac.py` | Training for SMAC, SMACv2, and StarCraft2 environments |
| MPE | `train_mpe.py` | Training for Multi-Particle Environment scenarios |
| Hanabi | `train_hanabi_forward.py` | Training for Hanabi card game |
| GRF | `train_grf.py` | Training for Google Research Football (not shown in files) |

### Environment and Algorithm Selection

The training scripts automatically configure the appropriate environment and algorithm based on command-line arguments:

```mermaid
graph TD
    subgraph "Environment Selection"
        EnvSelect["--env_name parameter"]
        EnvSelect -->|"SMAC"| SMAC["SMAC Environment"]
        EnvSelect -->|"StarCraft2"| SC2["StarCraft2 Environment"]
        EnvSelect -->|"SMACv2"| SMACv2["SMACv2 Environment"]
        EnvSelect -->|"MPE"| MPE["Multi-Particle Environment"]
        EnvSelect -->|"Hanabi"| Hanabi["Hanabi Environment"]
        EnvSelect -->|"GRF"| GRF["Google Research Football"]
    end

    subgraph "Algorithm Selection"
        AlgoSelect["--algorithm_name parameter"]
        AlgoSelect -->|"rmappo"| RMAPPO["MAPPO with RNN"]
        AlgoSelect -->|"mappo"| MAPPO["MAPPO without RNN"]
        AlgoSelect -->|"ippo"| IPPO["Independent PPO"]
        AlgoSelect -->|"happo"| HAPPO["HAPPO Algorithm"]
        AlgoSelect -->|"hatrpo"| HATRPO["HATRPO Algorithm"]
        AlgoSelect -->|"mat"| MAT["Multi-Agent Transformer"]
    end

    subgraph "Training Mode"
        PolicySelect["--share_policy parameter"]
        PolicySelect -->|"True"| SharedPolicy["Shared Policy"]
        PolicySelect -->|"False"| SeparatedPolicy["Separated Policy"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:128-153](), [onpolicy/scripts/train/train_mpe.py:68-80](), [onpolicy/scripts/train/train_hanabi_forward.py:76-88]()

## Running Training

To train a model, you need to run the appropriate training script with the desired configuration parameters. The framework uses a common configuration system across all environments.

### Basic Training Command Structure

```
python onpolicy/scripts/train/train_<environment>.py --env_name <ENV> --algorithm_name <ALGO> [options]
```

### SMAC Training Example

```
python onpolicy/scripts/train/train_smac.py --env_name SMAC --map_name 3m --algorithm_name rmappo --experiment_name test --n_training_threads 1 --n_rollout_threads 8 --num_mini_batch 1 --episode_length 100 --num_env_steps 10000000 --ppo_epoch 5 --use_value_active_masks --use_eval --eval_interval 25
```

Sources: [onpolicy/scripts/train/train_smac.py:108-245]()

### MPE Training Example

```
python onpolicy/scripts/train/train_mpe.py --env_name MPE --scenario_name simple_spread --num_agents 3 --algorithm_name mappo --experiment_name test --n_training_threads 1 --n_rollout_threads 32 --num_mini_batch 1 --episode_length 25 --num_env_steps 20000000 --ppo_epoch 10 --use_ReLU --gain 0.01 --lr 7e-4 --critic_lr 7e-4 --use_eval
```

Sources: [onpolicy/scripts/train/train_mpe.py:53-159]()

## Configuration Parameters

### Common Parameters

| Parameter | Description |
|-----------|-------------|
| `--algorithm_name` | Algorithm to use (rmappo, mappo, ippo, happo, hatrpo, mat) |
| `--experiment_name` | Experiment name for logging |
| `--seed` | Random seed |
| `--cuda` | Whether to use CUDA |
| `--n_training_threads` | Number of training threads |
| `--n_rollout_threads` | Number of parallel environments for training |
| `--n_eval_rollout_threads` | Number of parallel environments for evaluation |
| `--num_env_steps` | Total environment steps to train for |
| `--episode_length` | Maximum episode length |
| `--share_policy` | Whether to use shared policies across agents |
| `--use_centralized_V` | Whether to use centralized value function |
| `--use_eval` | Whether to perform evaluation during training |
| `--eval_interval` | How often to evaluate |

### Environment-Specific Parameters

#### SMAC Parameters

| Parameter | Description |
|-----------|-------------|
| `--map_name` | SMAC map to use (e.g., 3m, 8m, 2s3z) |
| `--units` | Units configuration for SMACv2 (e.g., 10v10) |
| `--add_move_state` | Whether to add movement state to observations |
| `--add_local_obs` | Whether to add local observations |
| `--add_distance_state` | Whether to add distance information |

Sources: [onpolicy/scripts/train/train_smac.py:108-121]()

#### MPE Parameters

| Parameter | Description |
|-----------|-------------|
| `--scenario_name` | MPE scenario to use (e.g., simple_spread) |
| `--num_landmarks` | Number of landmarks in the environment |
| `--num_agents` | Number of agents |

Sources: [onpolicy/scripts/train/train_mpe.py:53-57]()

## Evaluation

The framework supports two evaluation approaches:

1. **In-training evaluation**: Controlled by the `--use_eval` flag, which periodically evaluates the current policy during training
2. **Standalone evaluation**: Using separate evaluation scripts to evaluate saved models

### Evaluation Configuration

```mermaid
graph TD
    subgraph "Evaluation Configuration"
        EvalConfig["Evaluation Parameters"]
        EvalConfig --> UseEval["--use_eval flag"]
        EvalConfig --> EvalInterval["--eval_interval"]
        EvalConfig --> EvalEpisodes["--eval_episodes"]
        EvalConfig --> EvalThreads["--n_eval_rollout_threads"]
    end

    subgraph "Evaluation Process"
        EvalProcess["Evaluation Execution"]
        UseEval -->|"True"| PeriodicEval["Periodic Evaluation"]
        UseEval -->|"False"| NoEval["No Evaluation"]
        
        PeriodicEval --> CreateEnv["Create Evaluation Environment"]
        CreateEnv --> RunEval["Run Evaluation Episodes"]
        RunEval --> LogResults["Log Results"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:212](), [onpolicy/scripts/train/train_mpe.py:140](), [onpolicy/scripts/eval/eval_hanabi.py:144-165]()

### Standalone Evaluation Example

For standalone evaluation (e.g., for Hanabi):

```
python onpolicy/scripts/eval/eval_hanabi.py --env_name Hanabi --hanabi_name Hanabi-Very-Small --num_agents 2 --algorithm_name mappo --experiment_name test --model_dir /path/to/model --use_eval --n_eval_rollout_threads 32
```

Sources: [onpolicy/scripts/eval/eval_hanabi.py:70-165]()

## Saving and Loading Models

During training, models are automatically saved at specified intervals (controlled by `--save_interval`). The saved models can be used for later evaluation or continued training.

### Model Save Location

Models are saved in the results directory with a structure based on environment, map/scenario, algorithm, and experiment name:

```
results/<env_name>/<map_name or scenario_name>/<algorithm_name>/<experiment_name>/run<N>/models/
```

Sources: [onpolicy/scripts/train/train_smac.py:168-199](), [onpolicy/scripts/train/train_mpe.py:99-128]()

## Training Output and Logging

The framework supports logging via TensorBoard and optionally Weights & Biases (wandb). Training metrics, including rewards, losses, and evaluation results, are automatically logged.

### Logging Configuration

| Parameter | Description |
|-----------|-------------|
| `--use_wandb` | Whether to use Weights & Biases for logging |
| `--user_name` | Username for wandb |

Sources: [onpolicy/scripts/train/train_smac.py:173-186](), [onpolicy/scripts/train/train_mpe.py:105-116]()

## Troubleshooting

Common issues and their solutions:

1. **CUDA out of memory**: Reduce `n_rollout_threads` or use smaller network sizes
2. **Slow training**: Increase `n_rollout_threads` or use more training threads
3. **Poor performance**: Adjust learning rates, PPO epochs, or environment-specific parameters
4. **NaN values in training**: Check learning rate or reduce clip parameter

Sources: [onpolicy/scripts/train/train_smac.py:156-166](), [onpolicy/scripts/train/train_mpe.py:86-96](), [onpolicy/scripts/train/train_hanabi_forward.py:91-101]()

---

# Page: SMAC Training

# SMAC Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/envs/starcraft2/SMACv2.py](onpolicy/envs/starcraft2/SMACv2.py)
- [onpolicy/envs/starcraft2/StarCraft2v2/distributions.py](onpolicy/envs/starcraft2/StarCraft2v2/distributions.py)
- [onpolicy/envs/starcraft2/StarCraft2v2/wrapper.py](onpolicy/envs/starcraft2/StarCraft2v2/wrapper.py)
- [onpolicy/runner/shared/smac_runner.py](onpolicy/runner/shared/smac_runner.py)
- [onpolicy/scripts/train/train_smac.py](onpolicy/scripts/train/train_smac.py)
- [onpolicy/scripts/train_smacv2_scripts/train_protoss_10v10.sh](onpolicy/scripts/train_smacv2_scripts/train_protoss_10v10.sh)

</details>



This document provides a detailed guide for training multi-agent reinforcement learning algorithms in the StarCraft Multi-Agent Challenge (SMAC) environment using the on-policy framework. This guide specifically focuses on the training process, command-line arguments, and environment configuration for SMAC. For information about other supported environments, see [MPE Training](#5.2) or [Other Environments](#4.3).

## 1. SMAC Environment Overview

SMAC is a popular multi-agent reinforcement learning benchmark based on StarCraft II. The framework supports several variants of the SMAC environment:

- **SMAC**: Original StarCraft Multi-Agent Challenge
- **SMACv2**: Updated version with support for capability distributions
- **StarCraft2**: A custom StarCraft II environment wrapper 
- **StarCraft2v2**: Modified version of SMACv2

```mermaid
flowchart LR
    subgraph "SMAC Environment Variants"
        SMAC["SMAC (Original)"]
        SMACv2["SMACv2 (Extended Capabilities)"]
        SC2["StarCraft2 (Custom Wrapper)"]
        SC2v2["StarCraft2v2 (Modified SMACv2)"]
    end
    
    subgraph "Environment Selection"
        Config["Command-line Arguments"] --> EnvSelect["--env_name Selection"]
        EnvSelect --> |"SMAC"| SMAC
        EnvSelect --> |"SMACv2"| SMACv2
        EnvSelect --> |"StarCraft2"| SC2
        EnvSelect --> |"StarCraft2v2"| SC2v2
    end
    
    subgraph "Map Selection"
        MapArg["--map_name Argument"] --> MapSelect["Select Map"]
        MapSelect --> MapEx1["3m (3 Marines)"]
        MapSelect --> MapEx2["8m (8 Marines)"]
        MapSelect --> MapEx3["2s3z (2 Stalkers, 3 Zealots)"]
        MapSelect --> MapExN["...other maps"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:50-94]()

## 2. Training Setup and Configuration

### 2.1 Command-line Arguments

The training process in SMAC is configured through command-line arguments. Key SMAC-specific arguments include:

| Argument | Description | Default |
|----------|-------------|---------|
| `--env_name` | Environment type (SMAC, SMACv2, etc.) | - |
| `--map_name` | StarCraft II map name (3m, 8m, 2s3z, etc.) | 3m |
| `--units` | Team composition for SMACv2 (e.g., 10v10) | 10v10 |
| `--algorithm_name` | Algorithm (rmappo, mappo, ippo, etc.) | - |
| `--seed` | Random seed for reproducibility | - |
| `--n_rollout_threads` | Number of parallel environments | 8 |
| `--episode_length` | Maximum timesteps per episode | 400 |
| `--num_env_steps` | Total timesteps for training | 20000000 |

Additional arguments control observation features and algorithm-specific parameters:

```
--add_move_state          # Include movement state in observations
--add_local_obs           # Include local observations
--add_distance_state      # Include distance information
--use_state_agent         # Use state representation for agents
--use_mustalive           # Consider only alive agents
```

Sources: [onpolicy/scripts/train/train_smac.py:108-124](), [onpolicy/scripts/train_smacv2_scripts/train_protoss_10v10.sh:1-16]()

### 2.2 Algorithm Selection

The training script supports multiple multi-agent reinforcement learning algorithms that can be selected via command-line arguments:

```mermaid
flowchart TD
    AlgoSelect["--algorithm_name Selection"]
    
    AlgoSelect --> |"rmappo"| RMAPPO["Recurrent MAPPO\n(use_recurrent_policy=True)"]
    AlgoSelect --> |"mappo"| MAPPO["MAPPO\n(use_recurrent_policy=False)"]
    AlgoSelect --> |"ippo"| IPPO["Independent PPO\n(use_centralized_V=False)"]
    AlgoSelect --> |"happo/hatrpo"| HAPPO["HAPPO/HATRPO\n(Separated Runner)"]
    AlgoSelect --> |"mat/mat_dec"| MAT["Multi-Agent Transformer"]
```

Sources: [onpolicy/scripts/train/train_smac.py:132-152]()

### 2.3 SMACv2 Distribution Configuration

For the SMACv2 environment, you can customize agent team compositions and positions using the distribution system:

```mermaid
flowchart LR
    subgraph "SMACv2 Distribution Configuration"
        Units["--units (e.g., 10v10)"] --> |"Parse"| DistConfig["Distribution Config"]
        MapName["--map_name"] --> |"Parse"| DistConfig
        
        DistConfig --> NumUnits["n_units & n_enemies"]
        DistConfig --> StartPos["start_positions (surrounded_and_reflect)"]
        DistConfig --> TeamGen["team_gen (weighted_teams)"]
        
        TeamGen --> |"protoss"| Protoss["stalker, zealot, colossus"]
        TeamGen --> |"zerg"| Zerg["zergling, baneling, hydralisk"]
        TeamGen --> |"terran"| Terran["marine, marauder, medivac"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:15-48](), [onpolicy/envs/starcraft2/StarCraft2v2/distributions.py:10-380]()

## 3. Training Process

### 3.1 Training Pipeline

The SMAC training process follows a standard reinforcement learning workflow:

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Runner as SMAC Runner
    participant Envs as SMAC Environments
    participant Algorithm as RL Algorithm
    participant Buffer as Replay Buffer
    
    Script->>Runner: Initialize with config
    Runner->>Envs: Create environments (make_train_env)
    
    Note over Runner: Training starts
    Runner->>Runner: warmup()
    
    loop For each episode
        loop For each step in episode
            Runner->>Runner: collect() - Get actions from policy
            Runner->>Envs: step(actions)
            Envs-->>Runner: Return obs, rewards, dones, infos
            Runner->>Runner: insert() - Store in buffer
        end
        
        Runner->>Runner: compute() - Calculate returns & advantages
        Runner->>Algorithm: train() - Update policy
        
        alt Every save_interval episodes
            Runner->>Runner: save() - Save model checkpoint
        end
        
        alt Every log_interval episodes
            Runner->>Runner: Log statistics (win rate, rewards)
        end
        
        alt Every eval_interval episodes
            Runner->>Runner: eval() - Evaluate policy
        end
    end
```

Sources: [onpolicy/runner/shared/smac_runner.py:16-97](), [onpolicy/scripts/train/train_smac.py:210-246]()

### 3.2 Environment Initialization

The training script creates vectorized environments for parallel data collection:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        MakeEnv["make_train_env()"] --> EnvType{Environment Type}
        
        EnvType --> |"StarCraft2"| SC2Env["StarCraft2Env"]
        EnvType --> |"StarCraft2v2"| SC2v2Env["SMACv2 (modified)"]
        EnvType --> |"SMAC"| SMACEnv["SMAC"]
        EnvType --> |"SMACv2"| SMACv2Env["SMACv2"]
        
        SC2Env & SC2v2Env & SMACEnv & SMACv2Env --> |"Vectorize"| VecEnv["Vectorized Environments"]
        
        VecEnv --> |"n_rollout_threads = 1"| DummyVecEnv["ShareDummyVecEnv"]
        VecEnv --> |"n_rollout_threads > 1"| SubprocVecEnv["ShareSubprocVecEnv"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:50-76](), [onpolicy/scripts/train/train_smac.py:79-105]()

### 3.3 Data Collection and Training

The training loop processes data collected from the environments using the selected algorithm:

1. **Warmup**: Initialize environments and buffer with initial observations
2. **Collection**: Sample actions from policy and interact with environments
3. **Buffer**: Store experiences in the replay buffer
4. **Compute**: Calculate returns and advantages
5. **Train**: Update the policy networks using PPO
6. **Evaluate**: Periodically test policy performance

Sources: [onpolicy/runner/shared/smac_runner.py:98-108](), [onpolicy/runner/shared/smac_runner.py:110-127](), [onpolicy/runner/shared/smac_runner.py:129-151]()

## 4. Monitoring and Evaluation

### 4.1 Performance Tracking

The SMAC training process tracks several metrics to monitor agent performance:

| Metric | Description |
|--------|-------------|
| Win Rate | Percentage of battles won |
| Episode Rewards | Total rewards accumulated during episodes |
| Dead Ratio | Percentage of agents that died during episodes |
| Value Loss | Loss of the value function |
| Policy Loss | Loss of the policy function |
| Entropy | Entropy of the policy distribution |

Progress is logged using either TensorBoard or Weights & Biases (wandb).

Sources: [onpolicy/runner/shared/smac_runner.py:66-88](), [onpolicy/runner/shared/smac_runner.py:153-159]()

### 4.2 Evaluation Process

The framework supports periodic evaluation of trained policies:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        EvalFunc["eval() Function"] --> ResetEnv["Reset Evaluation Environments"]
        ResetEnv --> EvalLoop["Evaluation Loop"]
        EvalLoop --> GetActions["Get Deterministic Actions"]
        GetActions --> StepEnv["Step Environment"]
        StepEnv --> CollectData["Collect Rewards & Win Status"]
        CollectData --> CheckDone{"Completed\neval_episodes?"}
        CheckDone --> |"No"| EvalLoop
        CheckDone --> |"Yes"| CalcMetrics["Calculate Metrics"]
        CalcMetrics --> LogResults["Log Evaluation Results"]
    end
```

Sources: [onpolicy/runner/shared/smac_runner.py:161-223]()

## 5. Example Training Commands

### 5.1 Basic SMAC Training

To train RMAPPO on a 3m (3 marines) scenario:

```bash
python train/train_smac.py --env_name SMAC --algorithm_name rmappo --experiment_name test \
  --map_name 3m --seed 1 --n_training_threads 1 --n_rollout_threads 8 \
  --num_mini_batch 1 --episode_length 100 --num_env_steps 10000000 \
  --ppo_epoch 5 --use_value_active_masks --use_eval
```

### 5.2 SMACv2 Training with Custom Team Composition

For training with Protoss units in a 10v10 scenario:

```bash
python train/train_smac.py --env_name StarCraft2v2 --algorithm_name rmappo --experiment_name test \
  --map_name 10gen_protoss --seed 1 --units 10v10 --n_training_threads 1 --n_rollout_threads 8 \
  --num_mini_batch 1 --episode_length 400 --num_env_steps 20000000 \
  --ppo_epoch 5 --use_value_active_masks --use_eval --eval_episodes 32
```

Sources: [onpolicy/scripts/train_smacv2_scripts/train_protoss_10v10.sh:1-16]()

## 6. Advanced Configuration Options

### 6.1 SMACv2 Distribution System

SMACv2 allows for rich environment configurations through its distribution system:

| Distribution Type | Description |
|-------------------|-------------|
| `weighted_teams` | Generate teams based on unit weights |
| `surrounded_and_reflect` | Position agents using surrounding or reflection patterns |
| `fixed` | Use predefined team compositions |
| `all_teams` | Generate all possible team combinations |
| `per_agent_uniform` | Generate per-agent attributes from uniform distributions |

Distribution configurations control:
- Team compositions (unit types and quantities)
- Starting positions (unit placement strategies)
- Unit capabilities (attributes that vary between runs)

Sources: [onpolicy/envs/starcraft2/StarCraft2v2/distributions.py:33-380](), [onpolicy/envs/starcraft2/StarCraft2v2/wrapper.py:6-48]()

### 6.2 Experiment Tracking

Training runs can be tracked using Weights & Biases:

```bash
python train/train_smac.py --env_name SMAC --algorithm_name rmappo --experiment_name test \
  --map_name 3m --seed 1 --n_rollout_threads 8 --num_env_steps 10000000 \
  --use_wandb --user_name your_username
```

Training results are saved to the `results` directory with the following structure:
```
results/
└── {env_name}/
    └── {map_name}/
        └── {algorithm_name}/
            └── {experiment_name}/
                └── run{run_number}/
                    └── models/
```

Sources: [onpolicy/scripts/train/train_smac.py:168-199](), [onpolicy/scripts/train/train_smac.py:250-254]()

---

# Page: MPE Training

# MPE Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/runner/separated/mpe_runner.py](onpolicy/runner/separated/mpe_runner.py)
- [onpolicy/runner/shared/mpe_runner.py](onpolicy/runner/shared/mpe_runner.py)
- [onpolicy/scripts/eval/eval_hanabi.py](onpolicy/scripts/eval/eval_hanabi.py)
- [onpolicy/scripts/train/train_hanabi_forward.py](onpolicy/scripts/train/train_hanabi_forward.py)
- [onpolicy/scripts/train/train_mpe.py](onpolicy/scripts/train/train_mpe.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to training agents in the Multi-Particle Environment (MPE) using the on-policy multi-agent reinforcement learning framework. It covers setting up the environment, configuring training parameters, and executing the training process. For training in StarCraft II environments, see [SMAC Training](#5.1).

## Overview of MPE

The Multi-Particle Environment (MPE) consists of various cooperative, competitive, and mixed scenarios where multiple agents interact in a 2D world. These environments serve as testbeds for multi-agent reinforcement learning algorithms, focusing on communication, coordination, and competition between agents.

### Key MPE Scenarios

| Scenario Name | Description | Key Features |
|---------------|-------------|-------------|
| simple_spread | Agents must cover all landmarks while avoiding collisions | Coordination |
| simple_speaker_listener | A speaker agent communicates with a listener to navigate | Communication |
| simple_adversary | Cooperative agents and adversaries competing for landmarks | Adversarial |
| simple_tag | Predator agents pursue prey agents | Pursuit/evasion |
| simple_world_comm | Complex environment with multiple elements | Communication + obstacles |

Sources: [onpolicy/scripts/train/train_mpe.py:53-57]()

## Training Pipeline

The MPE training pipeline follows a sequence of operations managed by specialized runner classes that handle either shared or separated policy training.

### MPE Training Flow

```mermaid
sequenceDiagram
    participant Script as "train_mpe.py"
    participant Runner as "MPERunner"
    participant Env as "MPE Environment"
    participant Policy as "Policy Network"
    participant Buffer as "Replay Buffer"

    Script->>Runner: Initialize with config
    Runner->>Env: Reset environment
    Note over Runner: Warmup completed
    
    loop For episodes
        opt Linear LR Decay
            Runner->>Policy: Decay learning rate
        end
        
        loop For steps in episode
            Runner->>Policy: Get actions
            Policy-->>Runner: Values, actions, log_probs, states
            Runner->>Env: Step(actions)
            Env-->>Runner: Next obs, rewards, dones, infos
            Runner->>Buffer: Insert experience
        end
        
        Runner->>Buffer: Compute returns
        Runner->>Policy: Update policy
        
        opt Save interval
            Runner->>Runner: Save model checkpoint
        end
        
        opt Log interval
            Runner->>Runner: Log training progress
        end
        
        opt Eval interval
            Runner->>Env: Evaluate policy
        end
    end
```

Sources: [onpolicy/runner/shared/mpe_runner.py:16-184](), [onpolicy/runner/separated/mpe_runner.py:20-81]()

## Setting Up MPE Training

To train agents in MPE, you need to create the appropriate environments and configure the training parameters.

### Environment Setup

```mermaid
graph TD
    A["train_mpe.py"] --> B["get_config()"]
    B --> C["parse_args()"]
    C --> D["Configuration"]
    
    D --> E["make_train_env()"]
    D --> F["make_eval_env()"]
    
    E --> G["MPEEnv"]
    F --> H["MPEEnv (eval)"]
    
    G --> I["DummyVecEnv/SubprocVecEnv"]
    H --> J["DummyVecEnv/SubprocVecEnv"]
    
    D --> K["Select Runner Type"]
    K --> |"share_policy=True"| L["Shared MPERunner"]
    K --> |"share_policy=False"| M["Separated MPERunner"]
    
    L --> N["runner.run()"]
    M --> N
```

Sources: [onpolicy/scripts/train/train_mpe.py:16-47](), [onpolicy/scripts/train/train_mpe.py:153-159]()

### Shared vs. Separated Training

The framework supports two approaches to multi-agent policy training:

1. **Shared Policy Training**: All agents share the same policy network, suitable for homogeneous agents
2. **Separated Policy Training**: Each agent has its own policy network, suitable for heterogeneous agents

This is controlled by the `share_policy` parameter:

```python
# Selected based on share_policy flag
if all_args.share_policy:
    from onpolicy.runner.shared.mpe_runner import MPERunner as Runner
else:
    from onpolicy.runner.separated.mpe_runner import MPERunner as Runner
```

Sources: [onpolicy/scripts/train/train_mpe.py:153-156]()

## Runner System

The MPERunner class is responsible for executing the training loop, collecting experiences, and updating policies.

### Shared vs. Separated Runner Differences

```mermaid
graph TD
    subgraph "Shared Runner"
        A1["One policy network"]
        B1["Central replay buffer"]
        C1["Single trainer"]
        A1 --> B1
        B1 --> C1
        C1 --> A1
    end
    
    subgraph "Separated Runner"
        A2["Multiple policy networks"]
        B2["Separate replay buffers"]
        C2["Multiple trainers"]
        A2 --> B2
        B2 --> C2
        C2 --> A2
    end
```

Sources: [onpolicy/runner/shared/mpe_runner.py:11-15](), [onpolicy/runner/separated/mpe_runner.py:16-19]()

### Key Runner Methods

| Method | Description |
|--------|-------------|
| `warmup()` | Initializes buffer with first observations |
| `collect()` | Samples actions from policy network |
| `insert()` | Adds experiences to replay buffer |
| `compute()` | Computes returns and advantages |
| `train()` | Updates policy using collected data |
| `eval()` | Evaluates current policy |
| `render()` | Visualizes agent behavior |

Sources: [onpolicy/runner/shared/mpe_runner.py:81-248](), [onpolicy/runner/separated/mpe_runner.py:82-312]()

## Experience Collection

The experience collection process in MPE differs slightly between shared and separated policy training.

### Shared Policy Collection

```mermaid
graph TD
    A["prep_rollout()"] --> B["policy.get_actions()"]
    B --> C["Process actions for environment"]
    C --> |"MultiDiscrete"| D["One-hot encode each dimension"]
    C --> |"Discrete"| E["One-hot encode actions"]
    D --> F["Return values, actions, etc."]
    E --> F
```

Sources: [onpolicy/runner/shared/mpe_runner.py:95-123]()

### Separated Policy Collection

```mermaid
graph TD
    A["For each agent"] --> B["prep_rollout()"]
    B --> C["policy.get_actions()"]
    C --> D["Process actions"]
    D --> |"MultiDiscrete"| E["One-hot encode each dimension"]
    D --> |"Discrete"| F["One-hot encode actions"]
    E --> G["Collect from all agents"]
    F --> G
    G --> H["Format for environment input"]
```

Sources: [onpolicy/runner/separated/mpe_runner.py:97-150]()

## Configuring and Running MPE Training

To train agents in MPE, you use the `train_mpe.py` script with appropriate parameters.

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--env_name` | Environment name (use "MPE") | - |
| `--scenario_name` | MPE scenario to use | simple_spread |
| `--num_agents` | Number of agents | 2 |
| `--num_landmarks` | Number of landmarks | 3 |
| `--algorithm_name` | Algorithm (mappo, rmappo, ippo) | - |
| `--seed` | Random seed | 1 |
| `--n_rollout_threads` | Number of parallel environments | 1 |
| `--num_env_steps` | Total environment steps | 10e6 |
| `--episode_length` | Maximum episode length | 25 |
| `--share_policy` | Whether agents share policy | True |
| `--use_centralized_V` | Use centralized value function | True |

Sources: [onpolicy/scripts/train/train_mpe.py:53-61](), [onpolicy/scripts/train/train_mpe.py:64-101]()

### Algorithm Selection

The script supports multiple algorithms:

```python
if all_args.algorithm_name == "rmappo":
    # Recurrent MAPPO
    all_args.use_recurrent_policy = True
    all_args.use_naive_recurrent_policy = False
elif all_args.algorithm_name == "mappo":
    # MAPPO (feed-forward)
    all_args.use_recurrent_policy = False 
    all_args.use_naive_recurrent_policy = False
elif all_args.algorithm_name == "ippo":
    # Independent PPO
    all_args.use_centralized_V = False
```

Sources: [onpolicy/scripts/train/train_mpe.py:68-81]()

### Example Command

```bash
python train_mpe.py --env_name MPE --scenario_name simple_spread --algorithm_name rmappo --num_agents 3 --num_landmarks 3 --seed 1 --n_rollout_threads 8 --num_env_steps 10000000 --episode_length 25 --share_policy True
```

## Training Results and Visualization

### Logging and Monitoring

During training, the framework logs various metrics:

- Average episode rewards
- Individual agent rewards
- Policy losses
- Value losses
- Gradient norms

These can be viewed through console logs or, if configured, through Weights & Biases (wandb).

Sources: [onpolicy/runner/shared/mpe_runner.py:50-75](), [onpolicy/runner/separated/mpe_runner.py:54-76]()

### Evaluation

The framework periodically evaluates the current policy to track progress:

```python
@torch.no_grad()
def eval(self, total_num_steps):
    eval_episode_rewards = []
    eval_obs = self.eval_envs.reset()
    
    # ... evaluation loop ...
    
    eval_average_episode_rewards = np.mean(eval_env_infos['eval_average_episode_rewards'])
    print("eval average episode rewards of agent: " + str(eval_average_episode_rewards))
```

Sources: [onpolicy/runner/shared/mpe_runner.py:141-183](), [onpolicy/runner/separated/mpe_runner.py:179-237]()

### Rendering Trained Policies

To visualize the behavior of trained agents, you can use the `render()` method:

```mermaid
graph TD
    A["runner.render()"] --> B["Reset environment"]
    B --> C["Loop through episodes"]
    C --> D["Get actions from policy"]
    D --> E["Step environment"]
    E --> F["Collect frames"]
    F --> G["Display or save as GIF"]
```

The method can either render to screen or save GIF animations for later viewing, controlled by the `--save_gifs` argument.

Sources: [onpolicy/runner/shared/mpe_runner.py:185-248](), [onpolicy/runner/separated/mpe_runner.py:239-312]()

## Performance Considerations

### Parallelization

The framework supports parallel environment execution through vectorized environments:

```python
if all_args.n_rollout_threads == 1:
    return DummyVecEnv([get_env_fn(0)])
else:
    return SubprocVecEnv([get_env_fn(i) for i in range(all_args.n_rollout_threads)])
```

Increasing `n_rollout_threads` can significantly speed up training by collecting experiences in parallel.

Sources: [onpolicy/scripts/train/train_mpe.py:28-31]()

### GPU Acceleration

The framework supports GPU acceleration when available:

```python
if all_args.cuda and torch.cuda.is_available():
    device = torch.device("cuda:0")
else:
    device = torch.device("cpu")
```

Using GPU acceleration can significantly speed up policy updates, especially for larger networks.

Sources: [onpolicy/scripts/train/train_mpe.py:86-96]()

## Conclusion

This document has covered the essentials of training agents in the Multi-Particle Environment using the on-policy MARL framework. It explained the training pipeline, configuration options, and key components involved in the training process, providing both high-level conceptual understanding and specific implementation details.

---

# Page: Visualization & Rendering

# Visualization & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/scripts/render/render_mpe.py](onpolicy/scripts/render/render_mpe.py)
- [onpolicy/scripts/render_mpe.sh](onpolicy/scripts/render_mpe.sh)

</details>



This page explains how to visualize trained agents and render their behaviors in supported environments. Visualization is a crucial tool for understanding agent policies, debugging behaviors, and creating demonstrations of trained agents. The codebase provides rendering capabilities for the Multi-Particle Environment (MPE), allowing users to generate visual representations or GIFs of trained agents interacting with their environment.

For information about training agents, see [Training & Evaluation](#5).

## 1. Overview of Rendering Capabilities

The on-policy MARL framework supports rendering capabilities primarily for the Multi-Particle Environment (MPE). Rendering allows users to:

1. Visualize trained agent policies in action
2. Generate GIF recordings of agent behaviors
3. Inspect multi-agent interactions in a visual format
4. Validate the effectiveness of trained policies

```mermaid
graph TD
    subgraph "Rendering System Architecture"
        A["Trained Model"] --> B["Rendering Script"]
        B --> C["Environment with Rendering"]
        C --> D["Visual Output"]
        D --> E["GIF/Video Generation"]
    end
```

Sources: [onpolicy/scripts/render/render_mpe.py:110-130]()

## 2. Rendering Multi-Particle Environment (MPE)

The codebase provides dedicated scripts for rendering trained agents in the MPE environment. The rendering process involves loading a previously trained model and running it in the environment with rendering enabled.

### 2.1 Rendering Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "render_mpe.py"
    participant Config as "Configuration"
    participant Env as "MPE Environment"
    participant Runner as "MPE Runner"
    participant Model as "Trained Policy"
    
    User->>Script: Execute with parameters
    Script->>Config: Parse arguments
    Script->>Env: Initialize with rendering enabled
    Script->>Model: Load from model_dir
    Script->>Runner: Initialize Runner
    Runner->>Model: Load policy networks
    Runner->>Env: Reset environment
    loop For each episode
        Runner->>Model: Get actions
        Model-->>Runner: Return actions
        Runner->>Env: Step with actions
        Env-->>Runner: Return observations, rewards
        Env->>Env: Render frame
        alt save_gifs=True
            Env->>Runner: Save frame
        end
    end
    alt save_gifs=True
        Runner->>User: Save GIF to results directory
    end
```

Sources: [onpolicy/scripts/render/render_mpe.py:45-134]()

### 2.2 Environment Setup for Rendering

The rendering system creates a special environment instance configured for visualization:

```mermaid
graph TD
    subgraph "Rendering Environment Setup"
        A["make_render_env()"] --> B{"n_rollout_threads == 1?"}
        B -->|Yes| C["DummyVecEnv"]
        B -->|No| D["SubprocVecEnv"]
        C --> E["MPEEnv with rendering"]
        D --> E
    end
```

Note: For rendering purposes, `n_rollout_threads` should always be set to 1.

Sources: [onpolicy/scripts/render/render_mpe.py:17-32]()

## 3. Configuration Parameters for Rendering

The rendering functionality can be customized through various configuration parameters:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `--save_gifs` | Enable saving rendered episodes as GIFs | - | Required for GIF generation |
| `--use_render` | Enable rendering | - | Must be set to True for visualization |
| `--model_dir` | Directory containing trained model | - | Required to load the model |
| `--scenario_name` | MPE scenario to render | "simple_spread" | Determines environment setup |
| `--num_agents` | Number of agents | 2 | Should match training configuration |
| `--num_landmarks` | Number of landmarks in the scenario | 3 | Only for applicable scenarios |
| `--render_episodes` | Number of episodes to render | 5 | Determines number of visualizations |
| `--episode_length` | Maximum length of each episode | 25 | Max steps per episode |
| `--seed` | Random seed | 1 | For reproducibility |
| `--algorithm_name` | Algorithm used for training | "rmappo" | Should match the trained model |
| `--experiment_name` | Name of the experiment | "check" | For organizing results |

Sources: [onpolicy/scripts/render_mpe.sh:1-17](), [onpolicy/scripts/render/render_mpe.py:34-43]()

## 4. Running the Rendering Script

### 4.1 Using the Bash Script

The repository provides a convenient bash script for rendering MPE scenarios:

```bash
# Example usage of render_mpe.sh
./onpolicy/scripts/render_mpe.sh
```

The script can be modified to change the scenario, number of agents, or other parameters.

Sources: [onpolicy/scripts/render_mpe.sh:1-17]()

### 4.2 Manual Python Execution

Alternatively, you can directly run the Python rendering script with custom parameters:

```bash
python onpolicy/scripts/render/render_mpe.py --save_gifs --share_policy --env_name MPE \
  --algorithm_name rmappo --experiment_name my_experiment \
  --scenario_name simple_speaker_listener --num_agents 2 --num_landmarks 3 \
  --seed 1 --n_training_threads 1 --n_rollout_threads 1 \
  --use_render --episode_length 25 --render_episodes 5 \
  --model_dir "path/to/your/trained/model"
```

Sources: [onpolicy/scripts/render_mpe.sh:13-16]()

## 5. Technical Implementation Details

### 5.1 Runner Selection Based on Policy Type

The rendering system selects the appropriate runner based on whether a shared or separated policy was used during training:

```mermaid
graph TD
    A["Runner Selection"] --> B{"share_policy?"}
    B -->|Yes| C["MPERunner from onpolicy.runner.shared.mpe_runner"]
    B -->|No| D["MPERunner from onpolicy.runner.separated.mpe_runner"]
    C --> E["runner.render()"]
    D --> E
```

Sources: [onpolicy/scripts/render/render_mpe.py:124-130]()

### 5.2 Rendering Output Directory Structure

Rendered GIFs and visualization outputs are stored in a structured directory:

```
results/
└── MPE/
    └── {scenario_name}/
        └── {algorithm_name}/
            └── {experiment_name}/
                └── run{n}/
                    └── renders/
                        └── episode_{n}.gif
```

Sources: [onpolicy/scripts/render/render_mpe.py:84-99]()

## 6. Limitations and Considerations

1. **Single Thread Requirement**: Rendering currently only supports using a single rollout thread (`n_rollout_threads=1`).
2. **Environment Support**: The provided scripts focus on the MPE environment. Other environments may have different rendering capabilities.
3. **Model Compatibility**: The model being loaded must match the environment and configuration settings.
4. **Scenario Limitations**: The `simple_speaker_listener` scenario cannot use shared policy, as enforced by the code.

Sources: [onpolicy/scripts/render/render_mpe.py:64-69]()

## 7. Future Extensions

While the current rendering capabilities are primarily focused on MPE environments, the modular design of the codebase suggests that similar rendering functionality could be implemented for other supported environments like StarCraft II, Hanabi, and Google Research Football.

Sources: [onpolicy/scripts/render/render_mpe.py:19-25]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/utils/act.py](onpolicy/algorithms/utils/act.py)
- [onpolicy/algorithms/utils/mlp.py](onpolicy/algorithms/utils/mlp.py)
- [onpolicy/algorithms/utils/util.py](onpolicy/algorithms/utils/util.py)
- [onpolicy/utils/shared_buffer.py](onpolicy/utils/shared_buffer.py)

</details>



## Purpose and Scope

This document describes the core utility components that form the foundation of the On-Policy Multi-Agent Reinforcement Learning (MARL) framework. These components handle essential functions like experience storage, action selection, and value normalization that are used by multiple algorithms and environments. For information about specific algorithms like MAPPO, please see [Algorithms](#3), and for environment-specific details, see [Environments](#4).

## Overview of Key Components

The codebase contains several essential utility components that provide critical functionality across different parts of the system:

```mermaid
graph TD
    classDef component fill:#fff,stroke:#333,stroke-width:2px
    
    A["SharedReplayBuffer"] --> |"Stores"| B["Experience Data"]
    A --> |"Computes"| C["Returns & Advantages"]
    
    D["ACTLayer"] --> |"Handles"| E["Action Selection"]
    D --> |"Provides"| F["Action Distributions"]
    
    G["ValueNorm"] --> |"Normalizes"| H["Value Functions"]
    G --> |"Stabilizes"| I["Training"]
    
    class A,D,G component
```

Sources: [onpolicy/utils/shared_buffer.py](). [onpolicy/algorithms/utils/act.py](). 

## Replay Buffer System

The replay buffer system is responsible for storing and managing training data, including observations, actions, rewards, and other necessary information for the reinforcement learning algorithms.

### Structure and Organization

```mermaid
classDiagram
    class SharedReplayBuffer {
        +episode_length
        +n_rollout_threads
        +num_agents
        +share_obs[]
        +obs[]
        +rnn_states[]
        +rnn_states_critic[]
        +value_preds[]
        +returns[]
        +actions[]
        +action_log_probs[]
        +rewards[]
        +masks[]
        +advantages[]
        +insert()
        +after_update()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator()
    }
    
    SharedReplayBuffer -- "Stores Experience Data"
    SharedReplayBuffer -- "Computes Returns & Advantages"
    SharedReplayBuffer -- "Generates Training Batches"
```

The buffer organizes data in a multi-dimensional structure with the following dimensions:
- Time steps (episode length)
- Environment instances (rollout threads)
- Agents
- Feature dimensions

Sources: [onpolicy/utils/shared_buffer.py:21-123]()

### Data Storage Format

The buffer uses a consistent format for storing different types of data:

| Data Type | Shape | Description |
|-----------|-------|-------------|
| share_obs | (T+1, N, M, ...) | Centralized observations for all agents |
| obs | (T+1, N, M, ...) | Local observations for each agent |
| actions | (T, N, M, act_shape) | Actions taken by agents |
| rewards | (T, N, M, 1) | Rewards received by agents |
| value_preds | (T+1, N, M, 1) | Value function predictions |
| returns | (T+1, N, M, 1) | Computed returns for training |
| masks | (T+1, N, M, 1) | Episode termination masks |
| rnn_states | (T+1, N, M, L, H) | RNN hidden states for actors |

*where T=time steps, N=environments, M=agents, L=layers, H=hidden size*

Sources: [onpolicy/utils/shared_buffer.py:45-87]()

### Return Computation

The buffer implements two methods for computing returns:
1. **Discounted sum of rewards**: Standard discounted return calculation
2. **Generalized Advantage Estimation (GAE)**: Computes advantages that balance bias-variance tradeoff

```mermaid
flowchart TD
    A["compute_returns()"] --> B{"use_gae?"}
    B -->|"Yes"| C["Calculate GAE"]
    B -->|"No"| D["Calculate discounted returns"]
    
    C --> E{"use_popart/use_valuenorm?"}
    E -->|"Yes"| F["Use normalized values"]
    E -->|"No"| G["Use raw values"]
    
    D --> H{"use_popart/use_valuenorm?"}
    H -->|"Yes"| I["Use normalized values"]
    H -->|"No"| J["Use raw values"]
```

Sources: [onpolicy/utils/shared_buffer.py:179-262]()

### Batch Generation

The buffer provides multiple batch generators for different network architectures:

1. **Feed Forward Generator**: For MLP-based policies
   - Flattens time and environment dimensions
   - Samples random mini-batches

2. **Recurrent Generator**: For RNN-based policies
   - Preserves sequential nature of data
   - Supports different sequence chunking strategies

3. **Transformer Generator**: Special generator for transformer-based architectures

Sources: [onpolicy/utils/shared_buffer.py:264-608]()

## Action Selection System

The action selection system handles the conversion of neural network outputs into actions in the environment, dealing with various action space types.

### Architecture

```mermaid
classDiagram
    class ACTLayer {
        -mixed_action
        -multi_discrete
        -action_type
        -action_out
        +forward()
        +get_probs()
        +evaluate_actions()
    }
    
    class Categorical {
        +probs
        +logits
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    class DiagGaussian {
        +mean
        +stddev
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    class Bernoulli {
        +probs
        +logits
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    ACTLayer --> Categorical : uses for discrete
    ACTLayer --> DiagGaussian : uses for continuous
    ACTLayer --> Bernoulli : uses for binary
```

Sources: [onpolicy/algorithms/utils/act.py:5-43]()

### Action Space Handling

The system supports multiple action space types:

| Action Space | Distribution | Example Environment |
|--------------|--------------|---------------------|
| Discrete | Categorical | SMAC, MPE (communication) |
| Box (continuous) | DiagGaussian | MuJoCo, MPE (movement) |
| MultiBinary | Bernoulli | Some custom environments |
| MultiDiscrete | Multiple Categorical | Complex control tasks |
| Mixed | DiagGaussian + Categorical | Environments with hybrid actions |

Sources: [onpolicy/algorithms/utils/act.py:20-42]()

### Action Selection Flow

```mermaid
flowchart TD
    A["Neural Network Output"] --> B["ACTLayer.forward()"]
    
    B --> C{"Action Space Type?"}
    
    C -->|"Discrete"| D["Categorical Distribution"]
    C -->|"Continuous"| E["Gaussian Distribution"]
    C -->|"Binary"| F["Bernoulli Distribution"]
    C -->|"MultiDiscrete"| G["Multiple Categorical Distributions"]
    C -->|"Mixed"| H["Gaussian + Categorical Distributions"]
    
    D --> I{"deterministic?"}
    E --> I
    F --> I
    G --> I
    H --> I
    
    I -->|"Yes"| J["Return distribution mode()"]
    I -->|"No"| K["Return distribution sample()"]
    
    J --> L["Return actions + log probs"]
    K --> L
```

Sources: [onpolicy/algorithms/utils/act.py:44-91]()

### Key Methods

The action selection system provides several key methods:

1. **forward()**: Computes actions and log probabilities
   - Handles deterministic vs. stochastic action selection
   - Returns both actions and their log probabilities

2. **get_probs()**: Returns action probabilities
   - Used for exploration strategies and analysis

3. **evaluate_actions()**: Evaluates log probabilities of given actions
   - Used during policy updates
   - Also computes entropy for exploration

Sources: [onpolicy/algorithms/utils/act.py:44-179]()

## Value Normalization

Value normalization helps stabilize training by normalizing the scale of value functions and advantages.

### Purpose and Benefits

Value normalization provides several important benefits:

1. Stabilizes training by keeping value estimates within a consistent range
2. Reduces the impact of reward scale differences across environments
3. Improves performance in environments with highly variable rewards
4. Makes hyperparameters more robust across different environments

### Implementation

The value normalizer maintains running statistics (mean and standard deviation) of the value function and uses them to normalize values:

```mermaid
flowchart TD
    A["Raw Value Predictions"] --> B["ValueNorm.normalize()"]
    B --> C["Update Running Mean/Std"]
    B --> D["Apply Normalization"]
    D --> E["Normalized Values"]
    
    F["Normalized Values"] --> G["ValueNorm.denormalize()"]
    G --> H["Apply Inverse Normalization"]
    H --> I["Original Scale Values"]
```

Sources: [onpolicy/utils/shared_buffer.py:190-197](), [onpolicy/utils/shared_buffer.py:236-240]()

## Neural Network Utilities

The codebase includes several utility components for building neural networks used in policies and value functions.

### MLP Architecture

```mermaid
classDiagram
    class MLPBase {
        -use_feature_normalization
        -use_orthogonal
        -use_ReLU
        -layer_N
        -hidden_size
        +forward()
    }
    
    class MLPLayer {
        -layer_N
        -fc1
        -fc2
        +forward()
    }
    
    MLPBase --> MLPLayer : uses
    MLPBase --> "LayerNorm" : optional
```

The MLPBase class provides a configurable MLP architecture with:
- Optional feature normalization
- Configurable activation functions (ReLU or Tanh)
- Orthogonal or Xavier initialization
- Configurable number of hidden layers

Sources: [onpolicy/algorithms/utils/mlp.py:6-58]()

### Utility Functions

Key utility functions in the codebase include:

1. **init()**: Initializes neural network modules with specified weight and bias initializers
2. **get_clones()**: Creates multiple copies of a module, used for parameter sharing
3. **check()**: Ensures inputs are in the correct tensor format

These utilities help maintain consistent initialization and simplify the implementation of network architectures throughout the codebase.

Sources: [onpolicy/algorithms/utils/util.py:7-18]()

## Integration with Training Pipeline

The components described above are used throughout the training pipeline:

```mermaid
flowchart TD
    A["Runner"] --> B["Initialize Components"]
    B --> C["SharedReplayBuffer"]
    B --> D["Policy Network"]
    
    E["Environment Interaction"] --> F["Get Actions via ACTLayer"]
    F --> G["Step Environment"]
    G --> H["Insert Experiences into Buffer"]
    
    I["Training"] --> J["Compute Returns/Advantages"]
    J --> K["Sample Training Batches"]
    K --> L["Update Policy Network"]
    
    M["Value Normalization"] --> N["Normalize Values for Advantage Computation"]
    M --> O["Denormalize for Loss Computation"]
```

The integration illustrates how these components work together to:
1. Collect and store experiences
2. Process experiences into training data
3. Generate training batches for policy updates
4. Normalize values for stable training

Sources: [onpolicy/utils/shared_buffer.py:90-123](), [onpolicy/algorithms/utils/act.py:44-91]()

---

# Page: Replay Buffer System

# Replay Buffer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/utils/shared_buffer.py](onpolicy/utils/shared_buffer.py)

</details>



## Purpose and Scope

The Replay Buffer System is a core component of the on-policy reinforcement learning framework, responsible for storing and managing experiences collected during environment interaction. This system enables efficient training by organizing agent experiences and computing necessary training signals like returns and advantages. This document covers the implementation and usage of the replay buffer system within the codebase, specifically focusing on the `SharedReplayBuffer` class.

For related components like value normalization techniques used alongside the replay buffer, see [Value Normalization](#6.2).

Sources: [onpolicy/utils/shared_buffer.py:21-23]()

## Buffer Architecture

The replay buffer architecture is designed to support multi-agent reinforcement learning with both shared (centralized) and separated (decentralized) policies. The main implementation is the `SharedReplayBuffer` class, which stores trajectories collected from multiple agents across multiple environments.

```mermaid
graph TD
    subgraph "Replay Buffer System"
        direction TB
        SharedBuffer["SharedReplayBuffer"]
        BufferData["Buffer Storage\n(numpy arrays)"]
        SharedBuffer -->|"stores in"| BufferData
        
        subgraph "Buffer Components"
            direction LR
            Observations["obs/share_obs"]
            Actions["actions"]
            Rewards["rewards"]
            Values["value_preds"]
            Returns["returns"]
            Advantages["advantages"]
            RNNStates["rnn_states/rnn_states_critic"]
            Masks["masks/bad_masks/active_masks"]
            ActionInfo["action_log_probs/available_actions"]
        end
        
        BufferData --- Observations
        BufferData --- Actions
        BufferData --- Rewards
        BufferData --- Values
        BufferData --- Returns
        BufferData --- Advantages
        BufferData --- RNNStates
        BufferData --- Masks
        BufferData --- ActionInfo
        
        Runner["Runner\n(data collection)"] -->|"insert()"| SharedBuffer
        SharedBuffer -->|"compute_returns()"| SharedBuffer
        SharedBuffer -->|"feed_forward_generator()\nrecurrent_generator()"| BatchGen["Mini-batch\nGenerator"]
        BatchGen -->|"yield batches"| Algorithm["Algorithm\n(policy update)"]
    end
```

The buffer is designed with a specific structure to handle episodic training across multiple parallel environments, supporting both recurrent and feed-forward policies.

Sources: [onpolicy/utils/shared_buffer.py:21-89]()

## Buffer Initialization and Structure

The `SharedReplayBuffer` is initialized with environment-specific dimensions and allocates storage for all necessary training data. It maintains trajectory information in a structured format to support efficient batch sampling during training.

### Key Buffer Components

| Component | Dimensions | Description |
|-----------|-----------|-------------|
| `share_obs` | `[T+1, N, M, *obs_shape]` | Centralized observations for all agents |
| `obs` | `[T+1, N, M, *obs_shape]` | Local observations for each agent |
| `actions` | `[T, N, M, act_shape]` | Actions taken by agents |
| `rewards` | `[T, N, M, 1]` | Rewards received by agents |
| `value_preds` | `[T+1, N, M, 1]` | Value function predictions |
| `returns` | `[T+1, N, M, 1]` | Computed returns (discounted sum of rewards) |
| `advantages` | `[T, N, M, 1]` | Advantage estimates (for policy gradient) |
| `rnn_states` | `[T+1, N, M, recurrent_N, hidden_size]` | RNN hidden states for actor |
| `rnn_states_critic` | `[T+1, N, M, recurrent_N, hidden_size]` | RNN hidden states for critic |
| `masks` | `[T+1, N, M, 1]` | Episode termination flags |
| `bad_masks` | `[T+1, N, M, 1]` | Flags for distinguishing true termination vs episode limits |
| `active_masks` | `[T+1, N, M, 1]` | Flags for active agents (for environments with agent death) |
| `available_actions` | `[T+1, N, M, action_space.n]` | Available actions mask (for discrete action spaces) |

Where:
- T: Episode length
- N: Number of parallel rollout threads (environments)
- M: Number of agents

Sources: [onpolicy/utils/shared_buffer.py:31-88]()

## Experience Collection

The buffer provides methods to insert new experiences during environment interaction. The main methods for this are:

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Buffer as "SharedReplayBuffer"
    participant Storage as "Buffer Arrays"
    
    Runner->>Buffer: "insert(share_obs, obs, rnn_states, ...)"
    Note over Buffer: Current step: self.step
    Buffer->>Storage: "Store data at position self.step"
    Buffer->>Buffer: "self.step = (self.step + 1) % self.episode_length"
    
    Runner->>Buffer: "compute_returns(next_value)"
    Note over Buffer: Computes discounted returns and advantages
    
    Runner->>Buffer: "after_update()"
    Note over Buffer: Copies last step data to first index
```

The buffer implements two insertion methods:
1. `insert()`: Standard insertion for most environments
2. `chooseinsert()`: Special insertion for turn-based environments like Hanabi

After policy updates, the `after_update()` method is called to prepare the buffer for the next collection phase by copying the last timestep data to the first index.

Sources: [onpolicy/utils/shared_buffer.py:90-177]()

## Return Computation

A critical function of the replay buffer is computing returns and advantages from collected rewards, which are used to update policy parameters. The `compute_returns()` method implements:

1. Standard discounted returns: `Rt = rt + γ * Rt+1`
2. Generalized Advantage Estimation (GAE): Calculates advantages using TD errors and an additional lambda parameter

The implementation handles various edge cases:
- Proper handling of episode termination vs time limits
- Support for PopArt or ValueNorm value normalization
- Special handling for the Multi-Agent Transformer (MAT) algorithm

```mermaid
flowchart TD
    Start[/"compute_returns\nStart"/] --> UseGAE{"_use_gae?"}
    
    UseGAE -->|"True"| GAE["Initialize GAE = 0"]
    UseGAE -->|"False"| NoGAE["Initialize returns[-1] = next_value"]
    
    GAE --> ReverseLoop1["Loop through steps in reverse"]
    NoGAE --> ReverseLoop2["Loop through steps in reverse"]
    
    ReverseLoop1 --> ComputeDelta["Compute delta\n(TD error)"]
    ComputeDelta --> UpdateGAE["Update GAE with\ndelta + γλGAE"]
    UpdateGAE --> StoreReturn1["returns[step] = GAE + value_preds[step]"]
    
    ReverseLoop2 --> UpdateReturn["returns[step] = γ*returns[step+1] + rewards[step]"]
    
    StoreReturn1 --> End[/"End"/]
    UpdateReturn --> End
```

Sources: [onpolicy/utils/shared_buffer.py:179-262]()

## Mini-batch Generation

The buffer provides several generator methods for creating training mini-batches:

1. `feed_forward_generator()`: For standard feed-forward policies
2. `recurrent_generator()`: For recurrent policies with chunked sequences
3. `naive_recurrent_generator()`: For recurrent policies without sequence chunking
4. `feed_forward_generator_transformer()`: Specialized for transformer policies

Each generator method reshapes and samples the stored data to create mini-batches suitable for the corresponding policy architecture, handling the complexities of multi-agent data.

### Sampling Process

The mini-batch generation process involves:
1. Reshaping buffer data to flatten episode, environment, and agent dimensions as needed
2. Creating a random permutation for sampling
3. Building mini-batches by selecting indices from the permutation
4. Yielding mini-batches with all necessary data components for policy updates

The batch sizes and data organization differ between feed-forward and recurrent architectures:

| Generator Type | Batch Organization | Sampling Approach |
|----------------|-------------------|------------------|
| Feed-forward | Flattens `[T, N, M, ...]` to `[T*N*M, ...]` | Random sampling across all transitions |
| Recurrent (naive) | Preserves `[T, N*M, ...]` for sequences | Samples across environments and agents |
| Recurrent (chunked) | Creates chunks of length L from `[T, N, M, ...]` | Samples chunks of sequential data |
| Transformer | Special handling for agent dimensions | Preserves agent relationships in batches |

Sources: [onpolicy/utils/shared_buffer.py:264-608]()

## Integration with Training Pipeline

The replay buffer integrates with the runner system for experience collection and with algorithms for policy updates. The typical usage flow is:

```mermaid
graph TD
    InitBuffer["Initialize SharedReplayBuffer\nwith environment dimensions"]
    
    subgraph "Experience Collection Phase"
        ResetEnv["Reset environment"]
        GetAction["Get actions from policy"]
        Step["Step environment"]
        Insert["Insert experience into buffer"]
        
        ResetEnv --> GetAction
        GetAction --> Step
        Step --> Insert
        Insert -->|"Repeat until\nepisode end"| GetAction
    end
    
    subgraph "Training Phase"
        ComputeReturns["Compute returns and advantages"]
        GetBatches["Generate mini-batches"]
        UpdatePolicy["Update policy with batches"]
        AfterUpdate["Prepare buffer for next iteration"]
        
        ComputeReturns --> GetBatches
        GetBatches --> UpdatePolicy
        UpdatePolicy --> AfterUpdate
    end
    
    InitBuffer --> ResetEnv
    Insert --> ComputeReturns
    AfterUpdate --> ResetEnv
```

This cycle repeats throughout the training process, with the buffer facilitating efficient data transfer between environment interaction and policy optimization.

Sources: [onpolicy/utils/shared_buffer.py:21-608]()

## Implementation Details and Optimizations

The replay buffer implementation includes several optimizations and design considerations:

1. **Memory Efficiency**: Uses NumPy arrays for efficient storage and operations on large batches
2. **Vectorization**: Supports parallel environments to increase data collection throughput
3. **Algorithm Flexibility**: Adapts to different algorithms and policy types
4. **Data Reshaping**: Contains helper functions like `_flatten()` and `_cast()` for efficient reshaping
5. **Special Handling**: Custom logic for specific environments like Hanabi and algorithms like MAT

Helper functions:
- `_flatten(T, N, x)`: Reshapes data from `[T, N, ...]` to `[T*N, ...]`
- `_cast(x)`: Transposes and reshapes data for specific use cases
- `_shuffle_agent_grid(x, y)`: Creates a grid of agent indices for sampling

Sources: [onpolicy/utils/shared_buffer.py:7-20](), [onpolicy/utils/shared_buffer.py:264-338]()

---

# Page: Value Normalization

# Value Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)

</details>



Value normalization is a technique used in the on-policy MARL framework to stabilize training by normalizing the value function outputs. It helps to reduce variance in learning updates, improves gradient flow, and makes training more robust across environments with different reward scales.

This document explains how value normalization is implemented and used in the codebase. For information about other utility components like replay buffers or action selection, see [Replay Buffer System](#6.1) and [Action Selection System](#6.3).

## Purpose and Functionality

Value normalization maintains a running estimate of the mean and variance of value function outputs, allowing the system to normalize these values to have zero mean and unit variance. This normalization process helps:

1. Stabilize training by keeping values within a reasonable range
2. Reduce the impact of varying reward scales across different environments
3. Improve gradient flow during backpropagation
4. Standardize the scale of value errors across different training phases

```mermaid
flowchart TD
    subgraph "Value Normalization System"
        A["Raw Value Estimates"] --> B["ValueNorm Component"]
        B --> C["Update Running Statistics"]
        B --> D["Normalize Values"]
        B --> E["Denormalize Values"]
        C --> F["Running Mean & Variance"]
        F --> D
        F --> E
        D --> G["Normalized Values"]
        E --> H["Denormalized Values"]
    end
```

Sources: [onpolicy/utils/valuenorm.py:1-80]()

## Implementation Details

The value normalization functionality is implemented in the `ValueNorm` class, which is a PyTorch module that maintains running statistics to normalize value estimates.

### ValueNorm Class Structure

```mermaid
classDiagram
    class ValueNorm {
        +input_shape
        +norm_axes
        +beta
        +epsilon
        +per_element_update
        +running_mean
        +running_mean_sq
        +debiasing_term
        +reset_parameters()
        +running_mean_var()
        +update(input_vector)
        +normalize(input_vector)
        +denormalize(input_vector)
    }
```

Sources: [onpolicy/utils/valuenorm.py:8-79]()

### Key Components

1. **Running Statistics**:
   - `running_mean`: Tracks the exponential moving average of value means
   - `running_mean_sq`: Tracks the exponential moving average of squared values
   - `debiasing_term`: Adjusts for initialization bias in the running estimates

2. **Core Methods**:
   - `update()`: Updates running statistics with new observations
   - `normalize()`: Transforms raw values to normalized space (zero mean, unit variance)
   - `denormalize()`: Transforms normalized values back to original scale

3. **Parameters**:
   - `beta`: Controls the decay rate for the running averages (default: 0.99999)
   - `norm_axes`: Specifies which dimensions to normalize across
   - `per_element_update`: Determines if decay rate should be adjusted based on batch size

Sources: [onpolicy/utils/valuenorm.py:11-24](), [onpolicy/utils/valuenorm.py:38-79]()

## Integration with MAPPO

Value normalization is integrated into the MAPPO algorithm through the `R_MAPPO` class. It affects how the value function loss is calculated and how advantages are computed for policy updates.

```mermaid
flowchart TD
    subgraph "MAPPO Training Pipeline"
        A["MAPPO Initialization"] --> B["Enable Value Normalization?"]
        B -->|"Yes"| C["Create ValueNorm Object"]
        B -->|"No"| D["No Value Normalization"]
        
        E["Value Loss Calculation"] --> F["Using Value Normalization?"]
        F -->|"Yes"| G["Update ValueNorm Statistics\nnormalize return_batch"]
        F -->|"No"| H["Use Raw Returns"]
        
        I["Advantage Computation"] --> J["Using Value Normalization?"]
        J -->|"Yes"| K["Denormalize Value Predictions"]
        J -->|"No"| L["Use Raw Value Predictions"]
    end
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:15-50](), [onpolicy/algorithms/r_mappo/r_mappo.py:52-89](), [onpolicy/algorithms/r_mappo/r_mappo.py:171-187]()

### Initialization

The value normalization component is conditionally initialized in the `R_MAPPO` constructor based on the `use_valuenorm` argument:

```python
if self._use_popart:
    self.value_normalizer = self.policy.critic.v_out
elif self._use_valuenorm:
    self.value_normalizer = ValueNorm(1, device=self.device)
else:
    self.value_normalizer = None
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:45-50]()

### Value Loss Calculation

During value loss calculation, if value normalization is enabled, the normalizer:
1. Updates its statistics with the current return batch
2. Normalizes returns when computing the error between returns and value predictions

```mermaid
flowchart TD
    A["Calculate Value Loss"] --> B["Is Value Normalization Enabled?"]
    B -->|"Yes"| C["Update ValueNorm with returns"]
    C --> D["Normalize returns"]
    D --> E["Compute error between normalized returns\nand value predictions"]
    B -->|"No"| F["Compute error between raw returns\nand value predictions"]
    E --> G["Apply loss function (MSE or Huber)"]
    F --> G
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:52-89]()

### Advantage Computation

When computing advantages for policy updates, the value normalizer's `denormalize` method is used to transform normalized value predictions back to their original scale:

```python
if self._use_popart or self._use_valuenorm:
    advantages = buffer.returns[:-1] - self.value_normalizer.denormalize(buffer.value_preds[:-1])
else:
    advantages = buffer.returns[:-1] - buffer.value_preds[:-1]
```

This ensures that advantages are computed in the same scale as the returns.

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:179-187]()

## Technical Implementation of ValueNorm

### Update Method

The `update` method modifies the running statistics with new observations using an exponential moving average approach:

```python
@torch.no_grad()
def update(self, input_vector):
    # Convert to tensor if needed
    if type(input_vector) == np.ndarray:
        input_vector = torch.from_numpy(input_vector)
    input_vector = input_vector.to(**self.tpdv)

    # Calculate batch statistics
    batch_mean = input_vector.mean(dim=tuple(range(self.norm_axes)))
    batch_sq_mean = (input_vector ** 2).mean(dim=tuple(range(self.norm_axes)))

    # Determine weight for update
    if self.per_element_update:
        batch_size = np.prod(input_vector.size()[:self.norm_axes])
        weight = self.beta ** batch_size
    else:
        weight = self.beta

    # Update running statistics
    self.running_mean.mul_(weight).add_(batch_mean * (1.0 - weight))
    self.running_mean_sq.mul_(weight).add_(batch_sq_mean * (1.0 - weight))
    self.debiasing_term.mul_(weight).add_(1.0 * (1.0 - weight))
```

Sources: [onpolicy/utils/valuenorm.py:38-55]()

### Normalization and Denormalization

The normalization process standardizes values, while denormalization reverses this transformation:

```mermaid
flowchart LR
    subgraph "Normalization Process"
        A["Raw Value"] --> B["Calculate Mean & Variance"]
        B --> C["Subtract Mean"]
        C --> D["Divide by Standard Deviation"]
        D --> E["Normalized Value"]
    end
    
    subgraph "Denormalization Process"
        F["Normalized Value"] --> G["Calculate Mean & Variance"]
        G --> H["Multiply by Standard Deviation"]
        H --> I["Add Mean"]
        I --> J["Original Value Scale"]
    end
```

Sources: [onpolicy/utils/valuenorm.py:57-79]()

## Trade-offs and Configuration

### Advantages

1. **Improved Stability**: By preventing value estimates from growing too large or small
2. **Faster Convergence**: More consistent value scales can help with faster and more stable learning
3. **Environment Agnostic**: Helps algorithms perform well across environments with different reward scales

### Considerations

1. **Computational Overhead**: Additional computation required for normalization and tracking statistics
2. **Hyperparameter Sensitivity**: The `beta` parameter affects how quickly the normalizer adapts to changes
3. **Initial Training Phase**: Statistics may not be reliable in the very early stages of training

### Configuration

Value normalization can be enabled in the configuration using the `use_valuenorm` parameter. Note that it cannot be used simultaneously with PopArt normalization (controlled by `use_popart`).

```python
# Example configuration
self._use_valuenorm = args.use_valuenorm

# Assertion to prevent simultaneous use with PopArt
assert (self._use_popart and self._use_valuenorm) == False, 
       "self._use_popart and self._use_valuenorm can not be set True simultaneously"
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:39-43]()

## Summary

Value normalization is a crucial technique in this MARL framework that helps stabilize training by standardizing value function outputs. The `ValueNorm` class provides a flexible implementation with running statistics that adapt to the data distribution over time. When integrated with MAPPO, it normalizes returns for value loss calculation and ensures advantages are computed in a consistent scale.

Sources: [onpolicy/utils/valuenorm.py:1-80](), [onpolicy/algorithms/r_mappo/r_mappo.py:45-50](), [onpolicy/algorithms/r_mappo/r_mappo.py:64-67](), [onpolicy/algorithms/r_mappo/r_mappo.py:179-182]()

---

# Page: Action Selection System

# Action Selection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/utils/act.py](onpolicy/algorithms/utils/act.py)
- [onpolicy/algorithms/utils/mlp.py](onpolicy/algorithms/utils/mlp.py)
- [onpolicy/algorithms/utils/util.py](onpolicy/algorithms/utils/util.py)

</details>



The Action Selection System in the on-policy repository is responsible for generating agent actions based on neural network outputs across various action space types. This system translates network outputs into probability distributions and samples actions from these distributions during training and evaluation. It also computes important metrics like action log probabilities and entropy that are critical for policy optimization algorithms.

For information about how actions are stored and managed in the replay buffer, see [Replay Buffer System](#6.1).

## 1. Action Space Support

The action selection system supports multiple action space types through specialized probability distributions:

| Action Space | Distribution | Description |
|--------------|--------------|-------------|
| Discrete | Categorical | For environments with a finite set of discrete actions |
| Continuous | DiagGaussian | For environments with continuous action space (e.g., MuJoCo) |
| Binary | Bernoulli | For environments with binary action choices |
| MultiDiscrete | Multiple Categorical | For environments with multiple discrete action dimensions |
| Mixed | DiagGaussian + Categorical | Combination of continuous and discrete actions |

Sources: [onpolicy/algorithms/utils/act.py:13-42]()

## 2. Architecture Overview

The action selection system is implemented through the `ACTLayer` class, which determines the appropriate probability distribution based on the action space.

```mermaid
classDiagram
    class ACTLayer {
        +mixed_action: bool
        +multi_discrete: bool
        +mujoco_box: bool
        +action_type: string
        +action_out: Distribution
        +action_outs: ModuleList
        +forward(x, available_actions, deterministic)
        +get_probs(x, available_actions)
        +evaluate_actions(x, action, available_actions, active_masks)
        +evaluate_actions_trpo(x, action, available_actions, active_masks)
    }
    
    class Distribution {
        <<interface>>
        +forward(x)
        +sample()
        +mode()
        +log_probs(action)
        +entropy()
        +probs
    }
    
    class Categorical {
        +forward(x, available_actions)
    }
    
    class DiagGaussian {
        +mean
        +stddev
    }
    
    class Bernoulli {
    }
    
    ACTLayer --> Distribution : uses
    Categorical --|> Distribution : implements
    DiagGaussian --|> Distribution : implements
    Bernoulli --|> Distribution : implements
```

Sources: [onpolicy/algorithms/utils/act.py:5-42]()

## 3. Initialization and Action Space Handling

The `ACTLayer` is initialized based on the provided action space type. It detects the type of action space and creates the appropriate distribution instances.

```mermaid
flowchart TD
    Init["ACTLayer.__init__()"] --> CheckType["Check action_space.__class__.__name__"]
    
    CheckType --> Discrete{"Discrete?"}
    CheckType --> Box{"Box?"}
    CheckType --> MultiBinary{"MultiBinary?"}
    CheckType --> MultiDiscrete{"MultiDiscrete?"}
    CheckType --> Mixed{"Mixed (else)?"}
    
    Discrete --> CreateCategorical["Create Categorical distribution"]
    Box --> CreateGaussian["Create DiagGaussian distribution"]
    MultiBinary --> CreateBernoulli["Create Bernoulli distribution"]
    MultiDiscrete --> CreateMultiCategorical["Create multiple Categorical distributions"]
    Mixed --> CreateMixed["Create DiagGaussian + Categorical distributions"]
```

### 3.1 Action Space Type Detection

The initialization process detects the action space type and sets corresponding flags:
- `mixed_action`: True for combined continuous and discrete actions
- `multi_discrete`: True for MultiDiscrete action spaces
- `mujoco_box`: True for continuous (Box) action spaces
- `action_type`: Stores the class name of the action space

Sources: [onpolicy/algorithms/utils/act.py:13-42]()

## 4. Action Selection Process

The action selection process follows a clear flow, with specialized handling for each action space type.

### 4.1 Forward Pass

The `forward` method computes actions and their log probabilities:

```mermaid
flowchart TD
    Forward["forward(x, available_actions, deterministic)"] --> CheckType["Check action space type"]
    
    CheckType --> IsMixed{"mixed_action?"}
    CheckType --> IsMultiDiscrete{"multi_discrete?"}
    CheckType --> IsMujocoBox{"mujoco_box?"}
    CheckType --> IsOther{"Other (Discrete/MultiBinary)"}
    
    IsMixed --> MixedProcess["Process each distribution separately"]
    IsMultiDiscrete --> MultiDiscreteProcess["Process each categorical distribution"]
    IsMujocoBox --> BoxProcess["Process DiagGaussian distribution"]
    IsOther --> OtherProcess["Process with available_actions support"]
    
    MixedProcess --> ConcatMixed["Concatenate actions and sum log probs"]
    MultiDiscreteProcess --> ConcatMulti["Concatenate actions and log probs"]
    
    ConcatMixed --> Return["Return actions, log_probs"]
    ConcatMulti --> Return
    BoxProcess --> Return
    OtherProcess --> Return
    
    subgraph "Action Sampling"
        SamplingLogic["If deterministic: action = distribution.mode()
Else: action = distribution.sample()"]
    end
```

The method handles different action spaces:
- For mixed action spaces, it processes each distribution separately and concatenates the results
- For multi-discrete action spaces, it processes each dimension separately
- For continuous (MuJoCo) actions, it uses the DiagGaussian distribution
- For other action spaces, it supports available action masking

Sources: [onpolicy/algorithms/utils/act.py:44-91]()

### 4.2 Deterministic vs. Stochastic Selection

The action selection can be:
- **Deterministic**: Returns the mode of the distribution (highest probability action)
- **Stochastic**: Samples from the distribution based on probabilities

This choice is controlled by the `deterministic` parameter, typically set to:
- `False` during training (exploration)
- `True` during evaluation (exploitation)

Sources: [onpolicy/algorithms/utils/act.py:50-51](), [onpolicy/algorithms/utils/act.py:60-61](), [onpolicy/algorithms/utils/act.py:73-74](), [onpolicy/algorithms/utils/act.py:83-84](), [onpolicy/algorithms/utils/act.py:88-89]()

## 5. Action Evaluation

The system provides methods to evaluate actions by computing log probabilities and entropy, which are essential for policy gradient algorithms.

### 5.1 Standard Evaluation

The `evaluate_actions` method computes:
- Log probabilities of actions
- Entropy of the action distribution

For active agents, entropy is computed using the active mask to properly weight agent contributions.

Sources: [onpolicy/algorithms/utils/act.py:115-178]()

### 5.2 TRPO-Specific Evaluation

For Trust Region Policy Optimization (TRPO), the system provides the `evaluate_actions_trpo` method that additionally returns:
- Action mean (μ)
- Action standard deviation (σ)
- All action probabilities

This additional information is used for the specialized trust region updates in HAPPO and HATRPO algorithms.

Sources: [onpolicy/algorithms/utils/act.py:180-235]()

## 6. Integration with Policy Architecture

The action selection system integrates with the policy network architecture as follows:

```mermaid
flowchart TD
    Agent["Agent"] --> PolicyNetwork["Policy Network"]
    PolicyNetwork --> BaseNetwork["Base Network (MLP/CNN/RNN)"]
    BaseNetwork --> ACTLayer["ACTLayer"]
    ACTLayer --> |"forward()"| ActionDistribution["Action Distribution"]
    ActionDistribution --> |"sample()/mode()"| Actions["Selected Actions"]
    ActionDistribution --> |"log_probs()"| LogProbs["Action Log Probabilities"]
    ActionDistribution --> |"entropy()"| Entropy["Distribution Entropy"]
    
    subgraph "Policy Training"
        LogProbs --> PolicyLoss["Policy Loss Computation"]
        Entropy --> EntropyBonus["Entropy Regularization"]
    end
```

The action selection system serves as the final layer in the policy network, converting feature representations into action probabilities and samples.

Sources: [onpolicy/algorithms/utils/act.py:5-235](), [onpolicy/algorithms/utils/mlp.py:33-58]()

## 7. Available Action Masking

For environments with variable action availability (e.g., StarCraft II), the system supports masking unavailable actions through the `available_actions` parameter in several methods:

- `forward`: Masks unavailable actions during action selection
- `get_probs`: Ensures probabilities are only calculated for available actions
- `evaluate_actions`: Correctly evaluates only available actions

This masking is particularly important for environments where not all actions are valid in all states.

Sources: [onpolicy/algorithms/utils/act.py:48-49](), [onpolicy/algorithms/utils/act.py:87](), [onpolicy/algorithms/utils/act.py:97-98](), [onpolicy/algorithms/utils/act.py:110](), [onpolicy/algorithms/utils/act.py:120-121](), [onpolicy/algorithms/utils/act.py:171]()

## 8. Probability Distribution Interface

All distribution implementations (Categorical, DiagGaussian, Bernoulli) follow a common interface with these key methods:

| Method | Purpose |
|--------|---------|
| `sample()` | Sample an action from the distribution |
| `mode()` | Return the most probable action (distribution mode) |
| `log_probs(action)` | Compute log probability of a given action |
| `entropy()` | Compute entropy of the distribution |
| `probs` | Get the probability distribution |

This consistent interface allows the action selection system to work with different distribution types interchangeably.

Sources: [onpolicy/algorithms/utils/act.py:1](), [onpolicy/algorithms/utils/act.py:59-62]()

## Summary

The Action Selection System serves as the bridge between neural network outputs and agent actions in the on-policy codebase. By supporting multiple action space types and providing both sampling and evaluation functionality, it enables the implementation of various policy gradient algorithms. The system's modular design with specialized handling for different action spaces allows it to work across diverse environments from discrete-action games to continuous-control robotics tasks.