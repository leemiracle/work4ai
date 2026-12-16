# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



The MARL-Algorithms repository provides a comprehensive implementation of various Multi-Agent Reinforcement Learning (MARL) algorithms, specifically designed for the StarCraft II micromanagement environment (SMAC). This document introduces the repository, its purpose, supported algorithms, and high-level architecture.

For installation instructions, see [Installation and Requirements](#1.1). For detailed command-line arguments, see [Command-line Arguments](#1.2).

## Purpose and Scope

The repository implements state-of-the-art MARL algorithms in PyTorch to solve cooperative multi-agent tasks in the StarCraft II environment. It provides a flexible framework for training, evaluating, and comparing different MARL approaches with a focus on decentralized micromanagement scenarios.

Sources: [README.md:3-12]()

## Supported Algorithms

The repository implements the following algorithms:

| Algorithm | Type | Description | Paper |
|-----------|------|-------------|-------|
| IQL | Value-Based | Independent Q-Learning | [1511.08779](https://arxiv.org/abs/1511.08779) |
| VDN | Value-Decomposition | Value-Decomposition Networks | [1706.05296](https://arxiv.org/abs/1706.05296) |
| QMIX | Value-Decomposition | Monotonic Value Function Factorisation | [1803.11485](https://arxiv.org/abs/1803.11485) |
| QTRAN | Value-Decomposition | Learning to Factorize with Transformation | [1905.05408](https://arxiv.org/abs/1905.05408) |
| COMA | Policy Gradient | Counterfactual Multi-Agent Policy Gradients | [1705.08926](https://arxiv.org/abs/1705.08926) |
| MAVEN | Hierarchical | Multi-Agent Variational Exploration | [1910.07483](https://arxiv.org/abs/1910.07483) |
| CommNet | Communication | Learning Multiagent Communication with Backpropagation | [1605.07736](https://arxiv.org/abs/1605.07736) |
| G2ANet | Communication | Multi-Agent Game Abstraction via Graph Attention Network | [1911.10715](https://arxiv.org/abs/1911.10715) |
| REINFORCE | Policy Gradient | Used with CommNet and G2ANet | - |
| Central-V | Policy Gradient | Used with CommNet and G2ANet | - |

Note: CommNet and G2ANet require external training algorithms like Central-V or REINFORCE to function.

Sources: [README.md:3-22](), [README.md:54-54]()

## System Architecture

The system follows a modular architecture with clear separation between environment interaction, agent logic, and algorithm implementations.

### High-Level Architecture

```mermaid
graph TD
    A["main.py"] -->|"Entry Point"| B["StarCraft2Env"]
    A -->|"Configures"| C["common/arguments.py"]
    A -->|"Creates"| D["Runner"]
    
    D -->|"Orchestrates Training"| E["Agents/CommAgents"]
    D -->|"Collects Experience"| F["RolloutWorker/CommRolloutWorker"]
    D -->|"Stores Experience"| G["ReplayBuffer"]
    
    F -->|"Interacts with"| B
    F -->|"Gets Actions from"| E
    
    E -->|"Uses"| H["Policy Implementations"]
    
    H -->|"Value-Based"| H1["VDN/QMIX/IQL/QTRAN"]
    H -->|"Policy-Gradient"| H2["COMA/REINFORCE"]
    H -->|"Communication"| H3["CommNet/G2ANet"]
    H -->|"Hierarchical"| H4["MAVEN"]
    
    C -->|"Configures"| H
    C -->|"Configures"| E
    C -->|"Configures"| F
```

The main components of the system are:

1. **Entry Point**: `main.py` initializes the environment, processes command-line arguments, and creates the training runner.
2. **Environment**: StarCraft2Env provides the interface to the StarCraft II game.
3. **Runner**: Orchestrates the training and evaluation processes.
4. **Agents**: Handle agent-level logic and policy execution.
5. **RolloutWorker**: Collects experience by running episodes in the environment.
6. **ReplayBuffer**: Stores experiences for training.
7. **Policy Implementations**: The core algorithms that learn and make decisions.

Sources: [main.py:1-39]()

### Training Workflow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Args as "arguments.py"
    participant Env as "StarCraft2Env"
    participant Runner as "Runner"
    participant RW as "RolloutWorker"
    participant Agents as "Agents"
    participant Buffer as "ReplayBuffer"

    Main->>Args: Get configuration
    Main->>Env: Initialize environment
    Main->>Runner: Create Runner(env, args)
    
    loop Training Loop
        Runner->>RW: Generate episodes
        RW->>Env: Reset environment
        RW->>Agents: Get actions
        RW->>Env: Execute actions
        RW->>Buffer: Store experiences
        Runner->>Agents: Train on batches from Buffer
        Runner->>Agents: Evaluate periodically
    end
```

This diagram illustrates the training workflow:
1. Initialization of environment and configuration
2. Creation of the Runner component
3. Training loop where episodes are generated, experiences are collected and stored, and the agents are trained
4. Periodic evaluation to measure performance

Sources: [main.py:6-39]()

## Algorithm Relationships

```mermaid
graph TD
    A["MARL Algorithms"] --> B["Value-Based"]
    A --> C["Policy Gradient"]
    A --> D["Communication-Based"]
    A --> E["Hierarchical"]
    
    B --> B1["Independent Learning"]
    B --> B2["Value Decomposition"]
    
    B1 --> B1a["IQL"]
    
    B2 --> B2a["VDN"]
    B2 --> B2b["QMIX"]
    B2 --> B2c["QTRAN-base"]
    B2 --> B2d["QTRAN-alt"]
    
    C --> C1["COMA"]
    C --> C2["REINFORCE"]
    C --> C3["Central-V"]
    
    D --> D1["CommNet"]
    D --> D2["G2ANet"]
    
    D1 -.->|"Can be trained with"| C2
    D1 -.->|"Can be trained with"| C3
    D1 -.->|"Can be trained with"| C1
    
    D2 -.->|"Can be trained with"| C2
    D2 -.->|"Can be trained with"| C3
    D2 -.->|"Can be trained with"| C1
    
    E --> E1["MAVEN"]
```

This diagram shows the relationships between different algorithms implemented in the repository. The algorithms are categorized into:
- Value-Based methods (IQL, VDN, QMIX, QTRAN)
- Policy Gradient methods (COMA, REINFORCE, Central-V)
- Communication-Based methods (CommNet, G2ANet)
- Hierarchical methods (MAVEN)

Note that Communication-Based methods need to be paired with a training algorithm like REINFORCE, Central-V, or COMA.

Sources: [README.md:3-10](), [README.md:54-54]()

## Basic Usage

The repository can be used for both training and evaluation:

```shell
# For training with QMIX on map 3m
python main.py --map=3m --alg=qmix

# For evaluation only
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

For communication-based algorithms, specify both the communication method and the training algorithm:

```shell
# Using CommNet with REINFORCE
python main.py --map=3m --alg=reinforce+commnet

# Using G2ANet with Central-V
python main.py --map=3m --alg=central_v+g2anet
```

For comprehensive usage instructions, see [Usage Guide](#6) and its subpages.

Sources: [README.md:48-58](), [main.py:6-39]()

## Repository Organization

The repository is organized as follows:

- **Main Components**:
  - `main.py`: Entry point for training and evaluation
  - `runner.py`: Orchestrates the training and evaluation processes
  - `agent.py` and `comm_agent.py`: Agent implementations
  - `rollout.py` and `comm_rollout.py`: Episode generation and experience collection

- **Algorithm Implementations**:
  - Value-based methods (VDN, QMIX, IQL, QTRAN)
  - Policy gradient methods (COMA, REINFORCE)
  - Communication methods (CommNet, G2ANet)
  - Hierarchical methods (MAVEN)

- **Common Components**:
  - `common/arguments.py`: Command-line argument processing
  - `common/utils.py`: Utility functions
  - `common/replay_buffer.py`: Experience storage for training

For detailed explanations of specific components, see [System Architecture](#2).

Sources: [main.py:1-39](), [README.md:3-22]()

## Next Steps

To get started with the MARL-Algorithms repository:

1. Follow the [Installation and Requirements](#1.1) guide to set up your environment
2. Understand the available [Command-line Arguments](#1.2) for configuration
3. Learn about the [System Architecture](#2) and [Training Pipeline](#2.1)
4. Experiment with different [Algorithms](#5) on various StarCraft II maps

For practical examples, see [Training Models](#6.1) and [Evaluating Models](#6.2).

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for setting up the MARL-Algorithms repository and installing all necessary dependencies to run multi-agent reinforcement learning algorithms in the StarCraft II environment. For information about running the algorithms after installation, see [Command-line Arguments](#1.2) and [Training Models](#6.1).

## Overview

The MARL-Algorithms repository implements various multi-agent reinforcement learning algorithms for the StarCraft II micromanagement environment. This page will guide you through:

1. System requirements
2. Installing Python dependencies
3. Setting up StarCraft II and SMAC
4. Verifying your installation

## System Requirements

The codebase has the following system requirements:

- Python 3.6 or higher
- CPU with adequate processing power for reinforcement learning
- GPU (optional but recommended for faster training)
- Sufficient disk space for StarCraft II (~30GB)
- Operating systems: Windows, Linux, or macOS

## Installation Process

Below is the overall installation workflow:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Python Dependencies"]
    B --> C["Set Up StarCraft II"]
    C --> D["Install SMAC"]
    D --> E["Verify Installation"]
```

Sources: [README.md:24-30](), [requirements.txt:1-6]()

### 1. Clone the Repository

Start by cloning the MARL-Algorithms repository to your local machine:

```bash
git clone https://github.com/starry-sky6688/MARL-Algorithms.git
cd MARL-Algorithms
```

### 2. Install Python Dependencies

The required Python packages are listed in the `requirements.txt` file. You can install them using pip:

```bash
pip install -r requirements.txt
```

This will install the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| matplotlib | 3.5.3 | For plotting training results and visualizations |
| PySC2 | 4.0.0 | DeepMind's Python interface for StarCraft II |
| protobuf | 3.19.0 | Protocol buffers for serialization |
| SMAC | git+https://github.com/oxwhirl/smac.git | StarCraft Multi-Agent Challenge environment |
| torch | 1.12.1 | PyTorch for deep learning implementation |

Sources: [README.md:24-30](), [requirements.txt:1-6]()

### 3. Set Up StarCraft II

The algorithms run on the StarCraft II game, which needs to be installed separately. The SMAC package (installed above) will handle much of this process automatically, but here are the steps:

#### Automatic Installation via SMAC

When you first run a MARL algorithm, SMAC will attempt to download and install StarCraft II automatically if it's not already installed. This requires ~30GB of disk space.

#### Manual Installation (Alternative)

If you prefer to install StarCraft II manually or face issues with automatic installation:

1. Download StarCraft II from Blizzard's website
2. Install the game
3. Set the `SC2PATH` environment variable to point to your StarCraft II installation directory

## Dependency Relationships

The following diagram illustrates the relationship between the main components and their dependencies:

```mermaid
graph TD
    A["MARL-Algorithms Repository"] --> B["PyTorch (torch)"]
    A --> C["SMAC Environment"]
    C --> D["StarCraft II"]
    C --> E["PySC2"]
    A --> F["matplotlib"]
    E --> D
```

Sources: [README.md:24-30](), [requirements.txt:1-6]()

## Verifying Installation

To verify that everything is installed correctly, run a simple test with one of the algorithms:

```bash
python main.py --map=3m --alg=qmix --evaluate=True
```

This command will:
1. Download StarCraft II if not already installed
2. Set up the SMAC environment
3. Run a pre-trained QMIX model on the 3m map for evaluation

If the command runs without errors and you see the algorithm performance metrics, your installation is successful.

## CUDA Configuration

The repository supports GPU acceleration through CUDA. To enable CUDA:

1. Ensure you have a CUDA-compatible GPU
2. Install the appropriate CUDA toolkit version compatible with PyTorch 1.12.1
3. Use the `--cuda` flag when running algorithms

Sources: [README.md:38-44]()

## Troubleshooting

### Common Issues

1. **StarCraft II installation fails**: 
   - Check your internet connection
   - Ensure you have sufficient disk space
   - Try manual installation as described above

2. **CUDA errors**:
   - Verify that your GPU is CUDA-compatible
   - Make sure your CUDA version is compatible with PyTorch 1.12.1
   - Update your GPU drivers

3. **Import errors**:
   - Check that all dependencies are installed correctly
   - Verify Python version (3.6 or higher recommended)

If you encounter issues not covered here, please refer to the project's GitHub issues section or the documentation for individual components (SMAC, PySC2, etc.).

---

# Page: Command-line Arguments

# Command-line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/arguments.cpython-37.pyc](common/__pycache__/arguments.cpython-37.pyc)
- [common/arguments.py](common/arguments.py)

</details>



This document provides a comprehensive reference for all command-line arguments available in the MARL-Algorithms repository. These arguments allow users to configure the environment, select algorithms, and tune hyperparameters when training multi-agent reinforcement learning models for StarCraft II micromanagement tasks.

For information about installation and setup, see [Installation and Requirements](#1.1). For details about the training process, refer to [Training Pipeline](#2.1).

## 1. Argument Structure

The command-line arguments in this repository are organized hierarchically. The system first parses common arguments that apply to all algorithms, then loads additional algorithm-specific arguments based on the selected algorithm.

```mermaid
flowchart TD
    A["main.py"] -->|"Parses arguments"| B["get_common_args()"]
    B --> C{"Selected Algorithm"}
    C -->|"COMA"| D["get_coma_args()"]
    C -->|"VDN/QMIX/QTRAN"| E["get_mixer_args()"]
    C -->|"Central-V"| F["get_centralv_args()"]
    C -->|"Reinforce"| G["get_reinforce_args()"]
    C -->|"+CommNet"| H["get_commnet_args()"]
    C -->|"+G2ANet"| I["get_g2anet_args()"]
    C -->|"MAVEN"| J["get_mixer_args()"]
```

Sources: [common/arguments.py:9-36](), [common/arguments.py:40-65](), [common/arguments.py:69-110](), [common/arguments.py:114-139](), [common/arguments.py:143-162](), [common/arguments.py:166-171](), [common/arguments.py:174-177]()

## 2. Common Arguments

These arguments are common to all algorithms and defined in the `get_common_args()` function.

### Environment Settings

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--difficulty` | str | '7' | The difficulty level of the StarCraft II game |
| `--game_version` | str | 'latest' | The version of StarCraft II |
| `--map` | str | '5m_vs_6m' | The map to use (e.g., '3m', '5m_vs_6m') |
| `--seed` | int | 123 | Random seed for reproducibility |
| `--step_mul` | int | 8 | How many game steps to take per agent step |
| `--replay_dir` | str | '' | Absolute path to save replay files |

### Algorithm Selection and Training

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--alg` | str | 'reinforce+g2anet' | Algorithm to use (options listed below) |
| `--n_steps` | int | 2000000 | Total number of training steps |
| `--n_episodes` | int | 1 | Number of episodes to collect before training |
| `--last_action` | bool | True | Whether to use last action in agent observation |
| `--reuse_network` | bool | True | Whether to use a shared network for all agents |
| `--gamma` | float | 0.99 | Discount factor |
| `--optimizer` | str | "RMS" | Optimizer to use |

### Evaluation and Model Management

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--evaluate_cycle` | int | 5000 | Steps between evaluations |
| `--evaluate_epoch` | int | 32 | Number of episodes for each evaluation |
| `--model_dir` | str | './model' | Directory to save models |
| `--result_dir` | str | './result' | Directory to save results |
| `--load_model` | bool | False | Whether to load a pretrained model |
| `--evaluate` | bool | False | Whether to evaluate instead of train |
| `--cuda` | bool | False | Whether to use GPU for training |

Sources: [common/arguments.py:9-36]()

Available algorithms (`--alg` options):
- `vdn`: Value Decomposition Networks
- `qmix`: QMIX
- `qtran_base`: QTRAN Base version
- `qtran_alt`: QTRAN Alternative version
- `coma`: Counterfactual Multi-Agent
- `central_v`: Central Value function
- `reinforce`: REINFORCE
- `maven`: MAVEN
- `coma+commnet`: COMA with CommNet
- `central_v+commnet`: Central-V with CommNet
- `reinforce+commnet`: REINFORCE with CommNet
- `coma+g2anet`: COMA with G2ANet
- `central_v+g2anet`: Central-V with G2ANet
- `reinforce+g2anet`: REINFORCE with G2ANet

Sources: [common/arguments.py:18-21]()

## 3. Algorithm-Specific Arguments

### COMA Arguments

Arguments specific to the Counterfactual Multi-Agent (COMA) algorithm:

```mermaid
graph TD
    A["COMA Arguments"]
    A --> B["Network Parameters"]
    A --> C["Exploration Parameters"]
    A --> D["Training Parameters"]
    
    B --> B1["rnn_hidden_dim: 64"]
    B --> B2["critic_dim: 128"]
    B --> B3["lr_actor: 1e-4"]
    B --> B4["lr_critic: 1e-3"]
    
    C --> C1["epsilon: 0.5"]
    C --> C2["anneal_epsilon: 0.00064"]
    C --> C3["min_epsilon: 0.02"]
    C --> C4["epsilon_anneal_scale: 'episode'"]
    
    D --> D1["td_lambda: 0.8"]
    D --> D2["save_cycle: 5000"]
    D --> D3["target_update_cycle: 200"]
    D --> D4["grad_norm_clip: 10"]
```

Sources: [common/arguments.py:40-65]()

### VDN, QMIX, and QTRAN Arguments

Arguments for value decomposition methods (VDN, QMIX, QTRAN) defined in `get_mixer_args()`:

| Network Parameters | Value | Description |
|-------------------|-------|-------------|
| `rnn_hidden_dim` | 64 | Hidden dimensions for RNN |
| `qmix_hidden_dim` | 32 | Hidden dimensions for QMIX mixer network |
| `two_hyper_layers` | False | Whether to use two hyper-network layers |
| `hyper_hidden_dim` | 64 | Hidden dimensions for hyper-networks |
| `qtran_hidden_dim` | 64 | Hidden dimensions for QTRAN networks |
| `lr` | 5e-4 | Learning rate |

| Exploration Parameters | Value | Description |
|------------------------|-------|-------------|
| `epsilon` | 1.0 | Initial exploration rate |
| `min_epsilon` | 0.05 | Minimum exploration rate |
| `anneal_epsilon` | (Calculated) | Epsilon decay rate |
| `epsilon_anneal_scale` | 'step' | When to anneal epsilon (each step) |

| Training Parameters | Value | Description |
|--------------------|-------|-------------|
| `train_steps` | 1 | Number of training steps per epoch |
| `batch_size` | 32 | Batch size for training |
| `buffer_size` | 5000 | Size of experience replay buffer |
| `save_cycle` | 5000 | Steps between saving models |
| `target_update_cycle` | 200 | Steps between target network updates |
| `grad_norm_clip` | 10 | Gradient norm clipping value |

| QTRAN Parameters | Value | Description |
|------------------|-------|-------------|
| `lambda_opt` | 1 | QTRAN lambda for optimal actions |
| `lambda_nopt` | 1 | QTRAN lambda for non-optimal actions |

| MAVEN Parameters | Value | Description |
|------------------|-------|-------------|
| `noise_dim` | 16 | Dimension of noise input |
| `lambda_mi` | 0.001 | Weight for mutual information loss |
| `lambda_ql` | 1 | Weight for Q-learning loss |
| `entropy_coefficient` | 0.001 | Coefficient for entropy regularization |

Sources: [common/arguments.py:69-110]()

### Central-V Arguments

Arguments for the Central Value function (Central-V) algorithm:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `rnn_hidden_dim` | 64 | Hidden dimensions for RNN |
| `critic_dim` | 128 | Dimensions for critic network |
| `lr_actor` | 1e-4 | Learning rate for actor network |
| `lr_critic` | 1e-3 | Learning rate for critic network |
| `epsilon` | 0.5 | Initial exploration rate |
| `anneal_epsilon` | 0.00064 | Epsilon decay rate |
| `min_epsilon` | 0.02 | Minimum exploration rate |
| `epsilon_anneal_scale` | 'episode' | When to anneal epsilon (each episode) |
| `td_lambda` | 0.8 | Lambda for TD(λ) returns |
| `save_cycle` | 5000 | Steps between saving models |
| `target_update_cycle` | 200 | Steps between target network updates |
| `grad_norm_clip` | 10 | Gradient norm clipping value |

Sources: [common/arguments.py:114-139]()

### REINFORCE Arguments

Arguments for the REINFORCE algorithm:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `rnn_hidden_dim` | 64 | Hidden dimensions for RNN |
| `critic_dim` | 128 | Dimensions for critic network |
| `lr_actor` | 1e-4 | Learning rate for actor network |
| `lr_critic` | 1e-3 | Learning rate for critic network |
| `epsilon` | 0.5 | Initial exploration rate |
| `anneal_epsilon` | 0.00064 | Epsilon decay rate |
| `min_epsilon` | 0.02 | Minimum exploration rate |
| `epsilon_anneal_scale` | 'episode' | When to anneal epsilon (each episode) |
| `save_cycle` | 5000 | Steps between saving models |
| `grad_norm_clip` | 10 | Gradient norm clipping value |

Sources: [common/arguments.py:143-162]()

### Communication Network Arguments

#### CommNet Arguments

For the Communication Network (CommNet) extension:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `k` | 2 (for '3m' map) | Number of communication steps |
| `k` | 3 (for other maps) | Number of communication steps |

Sources: [common/arguments.py:166-171]()

#### G2ANet Arguments

For the Graph Attention Network (G2ANet) extension:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `attention_dim` | 32 | Dimension of attention vectors |
| `hard` | True | Whether to use hard attention |

Sources: [common/arguments.py:174-177]()

## 4. Argument Processing Flow

The following diagram illustrates how arguments are processed in the codebase:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Args as arguments.py
    participant Runner as Runner
    
    Main->>Args: Call get_common_args()
    Args-->>Main: Return common_args
    
    alt algorithm is COMA
        Main->>Args: get_coma_args(args)
    else algorithm contains CommNet
        Main->>Args: get_commnet_args(args)
    else algorithm contains G2ANet
        Main->>Args: get_g2anet_args(args)  
    else algorithm is VDN/QMIX/QTRAN/MAVEN
        Main->>Args: get_mixer_args(args)
    else algorithm is Central-V
        Main->>Args: get_centralv_args(args)
    else algorithm is REINFORCE
        Main->>Args: get_reinforce_args(args)
    end
    
    Args-->>Main: Return updated_args
    Main->>Runner: Create Runner with args
```

Sources: [common/arguments.py:9-177]()

## 5. Usage Examples

### Basic Usage

To train a QMIX agent on the 3m map:

```bash
python main.py --alg=qmix --map=3m
```

### Using GPU and Loading a Model

```bash
python main.py --alg=coma --map=5m_vs_6m --cuda=True --load_model=True
```

### Evaluation Mode

```bash
python main.py --alg=vdn --map=3m --evaluate=True --load_model=True
```

### Advanced Configuration

```bash
python main.py --alg=qmix --map=3m --n_steps=1000000 --buffer_size=10000 --batch_size=64 --lr=0.001 --epsilon=0.8
```

### Using Communication Networks

```bash
python main.py --alg=coma+commnet --map=3m
python main.py --alg=reinforce+g2anet --map=5m_vs_6m
```

## 6. Relationship to System Architecture

The command-line arguments directly influence the behavior of different components in the system:

```mermaid
graph TD
    A["Command-line Arguments"] --> B["Environment Configuration"]
    A --> C["Algorithm Selection"]
    A --> D["Network Architecture"]
    A --> E["Training Parameters"]
    A --> F["Evaluation Settings"]
    
    B --> G["StarCraft2Env"]
    C --> H["Agent Types"]
    C --> I["Policy Implementation"]
    D --> J["Network Dimensions"]
    E --> K["Learning Rates/Exploration"]
    F --> L["Evaluation Frequency"]
    
    H --> H1["Agents.py"]
    H --> H2["CommAgents.py"]
    I --> I1["VDN/QMIX/etc."]
    I --> I2["CommNet/G2ANet"]
```

Sources: [common/arguments.py:9-177]()

These command-line arguments form the foundation for configuring the entire MARL training system, allowing for flexible experimentation with different algorithms and hyperparameters.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [runner.py](runner.py)

</details>



This document describes the overall architecture of the MARL-Algorithms codebase, explaining the main components and their relationships. The system implements various multi-agent reinforcement learning algorithms for the StarCraft II micromanagement environment (SMAC).

For information about the training pipeline specifically, see [Training Pipeline](#2.1). For details on data flow between components, see [Data Flow](#2.2).

## Core Components Overview

The codebase is organized around several key components that interact to implement the MARL training process:

```mermaid
graph TD
    A["main.py"] -->|"Entry Point"| B["StarCraft2Env"]
    A -->|"Configures"| C["arguments.py"]
    A -->|"Creates"| D["Runner"]
    
    D -->|"Orchestrates Training"| E["Agents/CommAgents"]
    D -->|"Collects Experience"| F["RolloutWorker/CommRolloutWorker"]
    D -->|"Stores Experience"| G["ReplayBuffer"]
    
    F -->|"Interacts with"| B
    F -->|"Gets Actions from"| E
    
    E -->|"Uses"| H["Policy Implementations"]
    
    H -->|"Value-Based"| H1["VDN/QMIX/IQL/QTRAN"]
    H -->|"Policy-Gradient"| H2["COMA/REINFORCE"]
    H -->|"Communication"| H3["CommNet/G2ANet"]
    H -->|"Hierarchical"| H4["MAVEN"]
    
    C -->|"Configures"| H
    C -->|"Configures"| E
    C -->|"Configures"| F
```

Sources: [main.py:1-39](), [runner.py:1-96]()

## Main Entry Point

The system execution begins with `main.py`, which:

1. Processes command-line arguments using functions from `common/arguments.py`
2. Initializes the StarCraft II environment using the `StarCraft2Env` class
3. Extracts environment information (action space, observation space, etc.)
4. Creates a `Runner` instance to manage the training/evaluation process

```mermaid
graph LR
    A["main.py"] -->|"Parses Args"| B["get_common_args()"]
    A -->|"Algorithm-specific Args"| C["get_X_args()"]
    A -->|"Initializes"| D["StarCraft2Env"]
    A -->|"Creates"| E["Runner"]
    E -->|"Runs"| F["Training/Evaluation Loop"]
```

Sources: [main.py:6-39]()

## Runner

The `Runner` class serves as the central orchestrator in the system:

1. **Initialization**: Sets up the appropriate agent type (regular or communication-enabled) and rollout worker based on the algorithm
2. **Training Loop**: Manages the collection of episodes, storage in replay buffer, and agent training
3. **Evaluation**: Periodically evaluates the current policy
4. **Result Management**: Tracks win rates and rewards, plots performance metrics

```mermaid
graph TD
    A["Runner.__init__"] -->|"Creates"| B["Agents/CommAgents"]
    A -->|"Creates"| C["RolloutWorker/CommRolloutWorker"]
    A -->|"Creates"| D["ReplayBuffer"]
    
    E["Runner.run"] -->|"Manages"| F["Training Loop"]
    F -->|"Periodically Calls"| G["Runner.evaluate"]
    F -->|"Collects Episodes via"| H["RolloutWorker.generate_episode"]
    F -->|"Trains Agents via"| I["Agents.train"]
    
    G -->|"Evaluates Policy"| J["Generate Episodes with evaluate=True"]
    G -->|"Records"| K["Win Rates & Rewards"]
    
    L["Runner.plt"] -->|"Plots"| M["Performance Metrics"]
```

Sources: [runner.py:9-96]()

## Agent System

The system has two agent implementations:

1. **Agents**: For regular non-communicating algorithms (e.g., QMIX, VDN)
2. **CommAgents**: For communication-based algorithms (e.g., CommNet, G2ANet)

The agent class is responsible for:
- Maintaining the policy networks
- Processing observations to select actions
- Performing training updates on the policy

The selection between these implementations is done in the Runner initialization:

```python
if args.alg.find('commnet') > -1 or args.alg.find('g2anet') > -1:  # communication agent
    self.agents = CommAgents(args)
    self.rolloutWorker = CommRolloutWorker(env, self.agents, args)
else:  # no communication agent
    self.agents = Agents(args)
    self.rolloutWorker = RolloutWorker(env, self.agents, args)
```

Sources: [runner.py:13-18]()

## Rollout Workers

Rollout workers are responsible for interacting with the environment to generate episodes:

1. **RolloutWorker**: For regular non-communicating algorithms
2. **CommRolloutWorker**: For communication-based algorithms

The core functionality is in the `generate_episode` method, which:
- Resets the environment
- Collects agent observations
- Gets actions from agents
- Steps the environment forward
- Collects transitions data (states, observations, actions, rewards, etc.)

Sources: [runner.py:3](), [runner.py:13-18](), [runner.py:44](), [runner.py:73]()

## Experience Management

For off-policy algorithms (most value-based methods), experience is stored in a `ReplayBuffer`:

```mermaid
graph LR
    A["RolloutWorker.generate_episode"] -->|"Returns Episodes"| B["Runner.run"]
    B -->|"Stores in"| C["ReplayBuffer.store_episode"]
    B -->|"Samples from"| D["ReplayBuffer.sample"]
    D -->|"Returns mini-batch"| E["Agents.train"]
```

For on-policy algorithms (COMA, Central-V, REINFORCE), episodes are used directly for training without buffering:

```mermaid
graph LR
    A["RolloutWorker.generate_episode"] -->|"Returns Episodes"| B["Runner.run"]
    B -->|"Directly trains with"| C["Agents.train"]
```

Sources: [runner.py:19-21](), [runner.py:54-62]()

## Algorithm Implementations

The system supports multiple MARL algorithms categorized as:

| Category | Algorithms |
|----------|------------|
| Value-Based | VDN, QMIX, IQL, QTRAN-base, QTRAN-alt |
| Policy Gradient | COMA, REINFORCE |
| Communication-Based | CommNet, G2ANet |
| Hierarchical | MAVEN |

Each algorithm has its own implementation within the policy classes and is selected based on command-line arguments.

Sources: [README.md:3-11]()

## Configuration System

The system's configuration is managed through command-line arguments processed by functions in `common/arguments.py`:

1. `get_common_args()`: Basic parameters common to all algorithms
2. Algorithm-specific argument functions:
   - `get_coma_args()`
   - `get_mixer_args()`
   - `get_centralv_args()`
   - `get_reinforce_args()`
   - `get_commnet_args()`
   - `get_g2anet_args()`

The main entry point combines these arguments appropriately based on the selected algorithm.

Sources: [main.py:3](), [main.py:8-20]()

## Execution Flow

The overall execution flow of the system is as follows:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Args as arguments.py
    participant Env as StarCraft2Env
    participant Runner as Runner
    participant RW as RolloutWorker
    participant Agent as Agents
    participant Buffer as ReplayBuffer
    
    Main->>Args: Get arguments
    Main->>Env: Initialize environment
    Main->>Runner: Create runner
    
    loop Training Loop
        Runner->>RW: Generate episodes
        RW->>Env: Reset environment
        Env->>RW: Initial state/observation
        
        loop Episode Steps
            RW->>Agent: Get actions
            Agent->>RW: Return actions
            RW->>Env: Execute actions
            Env->>RW: Return rewards, next state/obs
        end
        
        RW->>Runner: Return episode data
        
        alt Off-policy algorithms
            Runner->>Buffer: Store episodes
            Runner->>Buffer: Sample mini-batch
            Buffer->>Runner: Return mini-batch
            Runner->>Agent: Train with mini-batch
        else On-policy algorithms
            Runner->>Agent: Train with episode data
        end
        
        Runner->>Runner: Periodically evaluate
    end
```

Sources: [main.py:6-39](), [runner.py:30-67]()

## Code Organization

The codebase is organized into several directories:

| Directory | Purpose |
|-----------|---------|
| `/agent/` | Agent implementations (Agents, CommAgents) |
| `/common/` | Shared utilities, argument handling, replay buffer |
| `/network/` | Neural network implementations for policies |
| `/policy/` | Algorithm-specific policy implementations |

The system follows a modular design where components can be replaced or extended to support new algorithms while maintaining the same overall architecture.

Sources: [runner.py:3-4]()

This architecture enables the implementation and comparison of various MARL algorithms within a unified framework, making it easier to understand the differences and similarities between approaches.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [runner.py](runner.py)

</details>



This document details the training pipeline in the MARL-Algorithms framework, from initialization through the training loop to evaluation. The training pipeline orchestrates the interactions between different components during the training of multi-agent reinforcement learning algorithms.

For information about the overall system architecture, see [System Architecture](#2). For details on data flow between components, see [Data Flow](#2.2).

## Overview

The training pipeline begins with the initialization of the environment and agents, proceeds through a loop of episode collection and agent training, and periodically evaluates performance. The entire process is coordinated by the `Runner` class.

```mermaid
flowchart TB
    subgraph "Initialization"
        A["main.py: Parse arguments"] --> B["Initialize StarCraft2Env"]
        B --> C["Create Runner instance"]
    end
    
    subgraph "Training Loop"
        D["Evaluate performance\n(periodically)"] --> E["Generate episodes"]
        E --> F["Process episode data"]
        F --> G["Train agents"]
        G --> D
    end
    
    subgraph "Evaluation"
        H["Generate evaluation episodes"] --> I["Calculate win rate"]
        I --> J["Visualize results"]
    end
    
    C --> D
```

Sources: [main.py:6-39](), [runner.py:9-29](), [runner.py:30-67](), [runner.py:69-77]()

## Initialization Phase

The training pipeline begins in `main.py`, which serves as the entry point for the framework.

1. **Argument Parsing**: Command-line arguments are parsed to configure the algorithm and environment.
2. **Environment Creation**: A StarCraft2 environment is initialized with the specified parameters.
3. **Runner Creation**: A `Runner` instance is created, which sets up the necessary components based on the algorithm type.

```mermaid
flowchart TD
    A["main.py: Parse arguments"] --> B{"Algorithm type?"}
    B -->|"COMA"| C["Get COMA args"]
    B -->|"central_v"| D["Get central_v args"]
    B -->|"reinforce"| E["Get reinforce args"]
    B -->|"Other (VDN, QMIX, etc.)"| F["Get mixer args"]
    
    C & D & E & F --> G["Initialize StarCraft2Env"]
    G --> H["Get environment info\n(n_agents, n_actions, etc.)"]
    H --> I{"Communication-based?"}
    
    I -->|"Yes\n(commnet, g2anet)"| J["Create Runner with\nCommAgents & CommRolloutWorker"]
    I -->|"No"| K["Create Runner with\nAgents & RolloutWorker"]
    
    J & K --> L{"On-policy?"}
    L -->|"No"| M["Initialize ReplayBuffer"]
    L -->|"Yes"| N["No ReplayBuffer needed"]
    
    M & N --> O["Runner initialization complete"]
```

Sources: [main.py:6-32](), [runner.py:9-29]()

The initialization process varies depending on the algorithm:

- Communication-based algorithms (CommNet, G2ANet) use `CommAgents` and `CommRolloutWorker`
- Non-communication algorithms use `Agents` and `RolloutWorker` 
- Off-policy algorithms require a `ReplayBuffer` for experience replay
- On-policy algorithms (COMA, central_v, reinforce) do not use replay buffers

## Training Loop

The training loop is managed by the `Runner.run()` method, which continues until a specified number of timesteps have been reached.

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Runner as Runner
    participant RolloutWorker as RolloutWorker
    participant Agents as Agents
    participant ReplayBuffer as ReplayBuffer

    Main->>Runner: runner.run(i)
    
    loop Until time_steps reaches n_steps
        alt Evaluation cycle reached
            Runner->>RolloutWorker: generate_episode(evaluate=True)
            RolloutWorker-->>Runner: episode_reward, win_tag
            Runner->>Runner: Update win_rates and episode_rewards
            Runner->>Runner: Plot and save results
        end
        
        loop n_episodes times
            Runner->>RolloutWorker: generate_episode()
            RolloutWorker-->>Runner: episode, steps
            Runner->>Runner: time_steps += steps
        end
        
        Runner->>Runner: Combine episodes into batch
        
        alt On-policy algorithm (COMA, central_v, reinforce)
            Runner->>Agents: train(episode_batch)
        else Off-policy algorithm
            Runner->>ReplayBuffer: store_episode(episode_batch)
            loop train_steps times
                Runner->>ReplayBuffer: sample(batch_size)
                ReplayBuffer-->>Runner: mini_batch
                Runner->>Agents: train(mini_batch)
            end
        end
    end
    
    Runner->>RolloutWorker: Final evaluation
    Runner->>Runner: Save final results
```

Sources: [runner.py:30-67]()

Key steps in the training loop:

1. **Periodic Evaluation**: Every `evaluate_cycle` timesteps, the algorithm's performance is evaluated.

2. **Episode Collection**: 
   - Multiple episodes are generated using the rollout worker
   - Episodes are collected into a batch for training

3. **Training**:
   - For on-policy algorithms (COMA, central_v, reinforce), agents are trained directly on the episode batch
   - For off-policy algorithms:
     - Episodes are stored in the replay buffer
     - Multiple mini-batches are sampled from the buffer for training

4. **Final Evaluation**: After reaching the specified number of timesteps, a final evaluation is performed

## Episode Generation

The `RolloutWorker` (or `CommRolloutWorker` for communication-based algorithms) is responsible for generating episodes by interacting with the environment.

```mermaid
flowchart TD
    A["RolloutWorker.generate_episode()"] --> B["Reset environment"]
    B --> C["Initialize episode data structures"]
    
    C --> D["Loop until episode ends"]
    
    subgraph "Episode Loop"
        D --> E{"Evaluation mode?"}
        E -->|"Yes"| F["Get actions with epsilon=0"]
        E -->|"No"| G["Get actions with exploration"]
        
        F & G --> H["Step environment with actions"]
        H --> I["Store transition in episode data"]
        I --> J{"Episode terminated?"}
        J -->|"No"| D
        J -->|"Yes"| K["End episode"]
    end
    
    K --> L["Return episode data, reward, win status, steps"]
```

Sources: [runner.py:3](), [runner.py:44-45](), [runner.py:73-74]()

## Agent Training

Depending on the algorithm type, training occurs differently:

### On-policy Training (COMA, central_v, reinforce)

For on-policy algorithms, agents train directly on the collected episodes:

```mermaid
flowchart LR
    A["Episode batch"] --> B["agents.train(episode_batch)"]
    B --> C["Update agent policies"]
```

Sources: [runner.py:54-56]()

### Off-policy Training (VDN, QMIX, etc.)

For off-policy algorithms, experiences are stored in a replay buffer and sampled for training:

```mermaid
flowchart LR
    A["Episode batch"] --> B["buffer.store_episode(episode_batch)"]
    B --> C["buffer.sample(batch_size)"]
    C --> D["agents.train(mini_batch)"]
    D --> E["Update agent networks"]
```

Sources: [runner.py:58-62]()

## Evaluation Process

Periodically during training and after training completes, the agents are evaluated:

```mermaid
flowchart TD
    A["Runner.evaluate()"] --> B["Set evaluation mode"]
    
    B --> C["Loop for evaluate_epoch times"]
    
    subgraph "Evaluation Loop"
        C --> D["generate_episode(evaluate=True)"]
        D --> E["Record episode_reward"]
        E --> F["Record win/loss"]
        F --> G{"More epochs?"}
        G -->|"Yes"| C
        G -->|"No"| H["Calculate statistics"]
    end
    
    H --> I["Return win_rate and average_episode_reward"]
    I --> J["Plot and save results"]
```

Sources: [runner.py:69-77](), [runner.py:79-96]()

During evaluation:
1. Episodes are generated with exploration disabled (epsilon=0)
2. Win rates and average episode rewards are calculated
3. Results are visualized through plots and saved to disk

## Visualization and Logging

The training pipeline includes functionality to visualize and log training progress:

```mermaid
flowchart TD
    A["Runner.plt()"] --> B["Create figure with two subplots"]
    
    B --> C["Plot win rates over time"]
    B --> D["Plot episode rewards over time"]
    
    C & D --> E["Save figure to disk"]
    E --> F["Save raw data (win rates, rewards)"]
```

Sources: [runner.py:79-96]()

The visualization includes:
- Win rate progress over training
- Episode reward progress over training
- Raw data saving for further analysis

## Component Relationship

The following diagram shows how the various classes interact during the training pipeline:

```mermaid
classDiagram
    class Runner {
        +env
        +agents
        +rolloutWorker
        +buffer
        +args
        +run()
        +evaluate()
        +plt()
    }
    
    class Agents {
        +train()
        +select_actions()
    }
    
    class CommAgents {
        +train()
        +select_actions()
    }
    
    class RolloutWorker {
        +generate_episode()
    }
    
    class CommRolloutWorker {
        +generate_episode()
    }
    
    class ReplayBuffer {
        +store_episode()
        +sample()
    }
    
    Runner --> Agents : manages
    Runner --> CommAgents : manages
    Runner --> RolloutWorker : uses
    Runner --> CommRolloutWorker : uses
    Runner --> ReplayBuffer : uses
    
    Agents <|-- CommAgents : extends
    RolloutWorker <|-- CommRolloutWorker : extends
```

Sources: [runner.py:9-29](), [runner.py:3-5]()

## Summary

The training pipeline in MARL-Algorithms provides a comprehensive framework for training multi-agent reinforcement learning algorithms on the StarCraft II environment. It handles:

1. Initialization of environments and agents
2. Collection of experiences through episode generation
3. Agent training using either on-policy or off-policy approaches
4. Periodic evaluation to measure performance
5. Visualization and logging of results

This pipeline is adaptable to different algorithm types, including value-based methods, policy gradient methods, and communication-based approaches.

Sources: [main.py:6-39](), [runner.py:9-96]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/rollout.py](common/rollout.py)
- [runner.py](runner.py)

</details>



This page details how data flows between different components during training and evaluation in the MARL-Algorithms system. It focuses on the capture, processing, and utilization of experience data throughout the reinforcement learning pipeline. For information about the overall training pipeline structure, see [Training Pipeline](#2.1).

## Overview of Data Flow

The MARL-Algorithms repository implements a data flow architecture that supports both communication-based and non-communication-based multi-agent reinforcement learning algorithms. At a high level, the data flows through several key components:

```mermaid
flowchart TD
    Env["StarCraft2Env"]
    RW["RolloutWorker/CommRolloutWorker"]
    RB["ReplayBuffer"]
    A["Agents/CommAgents"]
    
    Env -->|"states, observations,\nrewards, termination"| RW
    RW -->|"actions"| Env
    RW -->|"episode batch\n(experience)"| RB
    RB -->|"mini-batches"| A
    A -->|"get_actions"| RW
    
    subgraph "On-policy Algorithms"
        RW -->|"direct training\non episode batch"| A
    end
```

Sources: [common/rollout.py:7-142](), [common/rollout.py:144-266](), [runner.py:9-67]()

## Episode Data Structure

An episode contains all the data collected during an agent-environment interaction sequence. The system creates structured episode data with consistent formats to facilitate learning.

### Episode Components

```mermaid
classDiagram
    class Episode {
        o: [time_steps, n_agents, obs_shape]
        s: [time_steps, state_shape]
        u: [time_steps, n_agents, 1]
        r: [time_steps, 1]
        avail_u: [time_steps, n_agents, n_actions]
        o_next: [time_steps, n_agents, obs_shape]
        s_next: [time_steps, state_shape]
        avail_u_next: [time_steps, n_agents, n_actions]
        u_onehot: [time_steps, n_agents, n_actions]
        padded: [time_steps, 1]
        terminated: [time_steps, 1]
        z: [maven_z_dimension] (MAVEN only)
    }
```

| Field | Description |
|-------|-------------|
| `o` | Agent observations at each timestep |
| `s` | Global state at each timestep |
| `u` | Discrete actions taken by each agent |
| `r` | Rewards received after action execution |
| `avail_u` | Available actions for each agent at each timestep |
| `o_next` | Next observations after actions |
| `s_next` | Next global state after actions |
| `avail_u_next` | Available actions in the next timestep |
| `u_onehot` | One-hot encoded representation of actions |
| `padded` | Binary flags indicating whether timestep is padded (1) or real (0) |
| `terminated` | Binary flags indicating episode termination |
| `z` | Latent variables for exploration (MAVEN algorithm only) |

Sources: [common/rollout.py:118-136](), [common/rollout.py:245-256]()

## Episode Generation Process

The episode generation is handled by `RolloutWorker` (for non-communication algorithms) or `CommRolloutWorker` (for communication-based algorithms). This process captures the interaction between agents and the environment.

```mermaid
sequenceDiagram
    participant Runner
    participant RolloutWorker
    participant Env as StarCraft2Env
    participant Agents
    
    Runner->>RolloutWorker: generate_episode()
    RolloutWorker->>Env: reset()
    
    loop Until terminated or episode_limit reached
        RolloutWorker->>Env: get_obs()
        RolloutWorker->>Env: get_state()
        RolloutWorker->>Env: get_avail_agent_actions()
        
        loop For each agent
            RolloutWorker->>Agents: choose_action(obs, last_action, avail_action, epsilon)
            Agents-->>RolloutWorker: action
        end
        
        RolloutWorker->>Env: step(actions)
        Env-->>RolloutWorker: reward, terminated, info
        RolloutWorker->>RolloutWorker: Store timestep data (o,s,u,r,etc.)
    end
    
    RolloutWorker->>RolloutWorker: Process episode data (handle next states, padding)
    RolloutWorker-->>Runner: episode, episode_reward, win_tag, steps
```

Sources: [common/rollout.py:23-140](), [common/rollout.py:160-266]()

### Algorithm-Specific Data Collection

Different MARL algorithms require different data collection strategies:

1. **Standard Algorithms (VDN, QMIX, etc.)**: Individual agent observations and actions are collected sequentially through the environment.

2. **Communication Algorithms (CommNet, G2ANet)**: Additional data for inter-agent communication is collected:

```mermaid
flowchart TD
    subgraph "CommRolloutWorker"
        A["get_action_weights()"] -->|"All agents'\nobservations"| B["Agent policy outputs\naction weights"]
        B --> C["choose_action()\nfor each agent"]
    end
```

3. **MAVEN**: Additional latent variables (z) are sampled to encourage diverse exploration:

```mermaid
flowchart TD
    Z["z_policy(state)"] -->|"Generate latent\nprobabilities"| S["Sample maven_z"]
    S --> A["choose_action()\nwith maven_z"]
```

Sources: [common/rollout.py:41-49](), [common/rollout.py:181-195]()

## Data Storage and Training

After episodes are generated, data flows differently based on the algorithm type:

### On-Policy Algorithms

For on-policy algorithms (COMA, Central-V, REINFORCE), episode batches are used directly for training:

```mermaid
flowchart LR
    RW["RolloutWorker"] -->|"Episode Batch"| A["Agents.train()"]
```

### Off-Policy Algorithms

For off-policy algorithms (VDN, QMIX, QTRAN, etc.), episodes are stored in a replay buffer before training:

```mermaid
flowchart LR
    RW["RolloutWorker"] -->|"Episode Batch"| RB["ReplayBuffer.store_episode()"]
    RB -->|"Mini Batch"| A["Agents.train()"]
```

The training process uses batch sizes defined by `args.batch_size` and performs `args.train_steps` training iterations per episode collection cycle.

Sources: [runner.py:41-62]()

## Evaluation Data Flow

During evaluation, the data flow is similar to training but with some key differences:

1. The epsilon value for exploration is set to 0 (greedy action selection)
2. Episodes are generated with `evaluate=True` flag
3. No data is stored in the replay buffer
4. No training is performed on the collected data
5. Win rates and episode rewards are tracked and visualized

```mermaid
flowchart TD
    R["Runner.evaluate()"] -->|"Start evaluation"| RW["RolloutWorker"]
    RW -->|"generate_episode(evaluate=True)"| E["Environment"]
    E -->|"States, rewards, win_tags"| RW
    RW -->|"Episode results"| R
    R -->|"Calculate metrics"| M["Win rate, Episode rewards"]
```

Sources: [runner.py:69-77](), [common/rollout.py:37]()

## Data Padding and Processing

Episodes may have different lengths, but neural networks require consistent dimensions for batch processing. The system handles this through padding:

1. If an episode terminates before reaching `episode_limit`, the remaining timesteps are padded with zeros
2. A `padded` flag is set to 1 for padded timesteps (0 for real timesteps)
3. The `terminated` flag is set to 1 for all padded timesteps

This padding ensures consistent tensor dimensions across all episodes in a batch.

```mermaid
flowchart TD
    E["Episode Generation"] --> C["Check Episode Length"]
    C -->|"episode_length < episode_limit"| P["Pad remaining timesteps:\n- Zero observations/states\n- Set padded=1\n- Set terminated=1"]
    C -->|"episode_length = episode_limit"| N["No padding needed"]
    P --> F["Final Episode Batch"]
    N --> F
```

Sources: [common/rollout.py:104-117](), [common/rollout.py:231-243]()

## Data Transformation for Training

Before training, collected episode data undergoes several transformations:

1. **Batch Formation**: Multiple episodes are concatenated along the batch dimension
2. **Episode Concatenation**: For mini-batch sampling, episodes are sampled from the replay buffer
3. **Tensor Conversion**: Numpy arrays are converted to PyTorch tensors during training

```mermaid
flowchart LR
    E1["Episode 1"] --> C["Concatenate"]
    E2["Episode 2"] --> C
    E3["Episode 3"] --> C
    C --> EB["Episode Batch"]
    EB --> RB["Replay Buffer"]
    RB -->|"Sample"| MB["Mini Batch"]
    MB -->|"To Tensor"| T["Training Input"]
```

Sources: [runner.py:49-53]()

This comprehensive data flow system enables efficient training and evaluation of various multi-agent reinforcement learning algorithms within the MARL-Algorithms framework.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



The Agent System acts as the interface between environment interactions and policy decision-making in the MARL-Algorithms codebase. It provides a standardized way for different algorithms to select actions and learn from experience in multi-agent environments.

For information about the specific episode generation process, see [Episode Generation](#4).

## Agent System Overview

The codebase implements two main agent types:

1. **Regular Agents (`Agents` class)** - For non-communicating multi-agent algorithms (VDN, QMIX, IQL, etc.)
2. **Communication Agents (`CommAgents` class)** - For algorithms that enable explicit agent communication

```mermaid
graph TD
    subgraph "Agent System Architecture"
        Runner["Runner"] -->|"Uses"| Agent["Agents"]
        CommRunner["CommRunner"] -->|"Uses"| CommAgent["CommAgents"]
        
        RolloutWorker["RolloutWorker"] -->|"Gets actions from"| Agent
        CommRolloutWorker["CommRolloutWorker"] -->|"Gets actions from"| CommAgent
        
        Agent -->|"Uses"| Policy["Policy (VDN/QMIX/COMA/etc.)"]
        CommAgent -->|"Uses"| CommPolicy["Communication Policy"]
        
        Agent -->|"choose_action()"| ActionSelection["Action Selection"]
        Agent -->|"train()"| PolicyTraining["Policy Training"]
        
        CommAgent -->|"get_action_weights()"| WeightGeneration["Weight Generation"]
        CommAgent -->|"choose_action()"| CommActionSelection["Action Selection"]
    end
```

Sources: [agent/agent.py:7-127](), [agent/agent.py:131-210]()

## Regular Agents Class (`Agents`)

The `Agents` class serves as a wrapper for various MARL algorithm implementations, providing a common interface for action selection and training.

### Initialization

During initialization, the `Agents` class creates the appropriate policy implementation based on the algorithm specified:

```mermaid
graph TD
    subgraph "Agents Initialization"
        AgentsInit["Agents.__init__(args)"] -->|"If args.alg='vdn'"| VDN["VDN Policy"]
        AgentsInit -->|"If args.alg='qmix'"| QMIX["QMIX Policy"]
        AgentsInit -->|"If args.alg='coma'"| COMA["COMA Policy"]
        AgentsInit -->|"If args.alg='maven'"| MAVEN["MAVEN Policy"]
        AgentsInit -->|"If args.alg='qtran_alt'"| QtranAlt["QTRAN-Alt Policy"]
        AgentsInit -->|"If args.alg='qtran_base'"| QtranBase["QTRAN-Base Policy"]
        AgentsInit -->|"If args.alg='iql'"| IQL["IQL Policy"]
        AgentsInit -->|"If args.alg='central_v'"| CentralV["Central-V Policy"]
        AgentsInit -->|"If args.alg='reinforce'"| Reinforce["REINFORCE Policy"]
    end
```

Sources: [agent/agent.py:8-42]()

### Action Selection

The `choose_action` method selects actions based on:
- Current observation
- Last action taken (if using last_action option)
- Agent ID (if using reuse_network option)
- Available actions (defined by environment)
- Exploration rate (epsilon)
- Optional MAVEN latent variable (for MAVEN algorithm)

```mermaid
flowchart TD
    subgraph "Regular Agents Action Selection"
        chooseAction["choose_action()"] --> formatInputs["Format inputs:
        - observation
        - last_action (optional)
        - agent_id (if reuse_network)"]
        formatInputs --> getHiddenState["Get agent's hidden state"]
        getHiddenState --> callRNN["Call policy.eval_rnn()"]
        callRNN --> getQValues["Get Q-values/Action Probs"]
        
        getQValues --> isActorCritic{"Is Actor-Critic?
        (COMA/Central_V/REINFORCE)"}
        isActorCritic -->|"Yes"| softmaxSelection["Choose from softmax distribution"]
        isActorCritic -->|"No"| maskUnavailable["Mask unavailable actions"]
        
        maskUnavailable --> explorationCheck{"Random < epsilon?"}
        explorationCheck -->|"Yes"| randomAction["Choose random available action"]
        explorationCheck -->|"No"| greedyAction["Choose greedy action (argmax)"]
        
        softmaxSelection --> returnAction["Return action"]
        randomAction --> returnAction
        greedyAction --> returnAction
    end
```

Sources: [agent/agent.py:44-83](), [agent/agent.py:85-102]()

### Training Process

The `train` method processes experience batches and delegates training to the policy:

```mermaid
flowchart TD
    subgraph "Regular Agents Training"
        trainMethod["train(batch, train_step, epsilon)"] --> getMaxEpLen["Get max episode length
        from batch['terminated']"]
        getMaxEpLen --> truncateBatch["Truncate batch to max length"]
        truncateBatch --> callPolicyLearn["Call policy.learn()"]
        callPolicyLearn --> checkSaveInterval{"train_step % save_cycle == 0?"}
        checkSaveInterval -->|"Yes"| saveModel["Save policy model"]
        checkSaveInterval -->|"No"| finish["Finish training step"]
        saveModel --> finish
    end
```

Sources: [agent/agent.py:104-127](), [agent/agent.py:118-127]()

## Communication Agents Class (`CommAgents`)

The `CommAgents` class is specialized for algorithms that include explicit communication between agents.

### Initialization

Similar to `Agents`, but focused on communication-based algorithms:

```mermaid
graph TD
    subgraph "CommAgents Initialization"
        CommAgentsInit["CommAgents.__init__(args)"] -->|"If args.alg contains 'reinforce'"| Reinforce["REINFORCE Policy"]
        CommAgentsInit -->|"If args.alg contains 'coma'"| COMA["COMA Policy"]
        CommAgentsInit -->|"If args.alg contains 'central_v'"| CentralV["Central-V Policy"]
    end
```

Sources: [agent/agent.py:132-149]()

### Action Weight Generation

The key difference in `CommAgents` is the separation of weight generation and action selection:

```mermaid
flowchart TD
    subgraph "CommAgents Action Weight Generation"
        getActionWeights["get_action_weights(obs, last_action)"] --> formatInputs["Format inputs:
        - observation
        - last_action (if last_action)
        - agent_id (if reuse_network)"]
        formatInputs --> callRNN["Call policy.eval_rnn()"]
        callRNN --> getWeights["Get action weights"]
        getWeights --> reshapeWeights["Reshape weights to
        (n_agents, n_actions)"]
        reshapeWeights --> returnWeights["Return weights"]
    end
```

Sources: [agent/agent.py:171-187]()

### Action Selection

In `CommAgents`, action selection uses pre-computed weights rather than directly processing observations:

```mermaid
flowchart TD
    subgraph "CommAgents Action Selection"
        chooseAction["choose_action(weights, avail_actions, epsilon)"] --> applySoftmax["Apply softmax to weights"]
        applySoftmax --> applyEpsilon["Add exploration noise
        (epsilon / action_num)"]
        applyEpsilon --> maskUnavailable["Mask unavailable actions
        (set prob to 0)"]
        maskUnavailable --> sampleAction["Sample action from
        categorical distribution"]
        sampleAction --> returnAction["Return action"]
    end
```

Sources: [agent/agent.py:153-169]()

## Key Differences Between Agent Types

The table below summarizes the key differences between the two agent types:

| Feature | `Agents` | `CommAgents` |
|---------|----------|--------------|
| Algorithm Support | VDN, QMIX, IQL, COMA, QTRAN, MAVEN | Communication-based algorithms (variants of REINFORCE, COMA, Central_V) |
| Action Selection | Directly from observations | Two-step: first get weights, then select actions |
| Observation Processing | Processes observations per agent | Processes all agent observations together |
| State Management | Maintains hidden state per agent | Maintains shared hidden state |
| Use Case | Standard MARL algorithms | Algorithms with explicit communication mechanisms |

Sources: [agent/agent.py:7-127](), [agent/agent.py:131-210]()

## Data Flow

The agent system forms a critical part of the overall training pipeline:

```mermaid
sequenceDiagram
    participant Runner as "Runner/CommRunner"
    participant RW as "RolloutWorker/CommRolloutWorker"
    participant Agent as "Agents/CommAgents"
    participant Policy as "Policy Implementation"
    participant Env as "StarCraft II Environment"
    
    Runner->>RW: Generate episode
    loop For each step in episode
        RW->>Env: Get observations, available actions
        
        loop For each agent
            RW->>Agent: Request action(obs, avail_actions, epsilon)
            
            alt If CommAgents
                Agent->>Policy: get_action_weights(obs, last_action)
                Policy-->>Agent: Return action weights
                Agent->>Agent: choose_action(weights, avail_actions, epsilon)
            else If Agents
                Agent->>Policy: eval_rnn(inputs, hidden_state)
                Policy-->>Agent: Return Q-values/probs
                Agent->>Agent: Select action based on Q-values/probs
            end
            
            Agent-->>RW: Return selected action
        end
        
        RW->>Env: Execute joint action
        Env-->>RW: Return rewards, next observations, etc.
    end
    
    RW-->>Runner: Return completed episode
    Runner->>Agent: train(batch, train_step, epsilon)
    Agent->>Policy: learn(batch, max_episode_len, train_step, epsilon)
```

Sources: [agent/agent.py:44-83](), [agent/agent.py:153-169](), [agent/agent.py:171-187](), [agent/agent.py:118-127](), [agent/agent.py:203-210]()

## Implementation Considerations

1. **Hidden State Management**: Both agent types maintain hidden states for RNN-based policies, which persist across timesteps within an episode.

2. **Epsilon Exploration**: Both agent types support epsilon-greedy exploration, but implement it differently:
   - For value-based methods (`Agents`): Random action with probability epsilon
   - For policy gradient methods (both classes): Adding noise to the action probabilities

3. **Action Masking**: Both agent types handle action masking by setting probabilities/values of unavailable actions to zero or negative infinity.

4. **Episode Truncation**: During training, both agent types determine the maximum episode length in a batch to avoid processing padding transitions.

Sources: [agent/agent.py:56-72](), [agent/agent.py:78-82](), [agent/agent.py:104-116](), [agent/agent.py:189-201]()

---

# Page: Regular Agents

# Regular Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



## Purpose and Scope

This document details the implementation of non-communicating agents in the MARL-Algorithms repository. These regular agents serve as the foundation for implementing various multi-agent reinforcement learning algorithms that do not require communication between agents. For information about communication-enabled agents, see [Communication Agents](#3.2).

Regular agents support multiple algorithms including value-based methods (VDN, QMIX, IQL, QTRAN), policy gradient methods (COMA, REINFORCE), and hierarchical methods (MAVEN).

Sources: [agent/agent.py:6-128]()

## Overall Architecture

The `Agents` class implements the regular agents functionality, serving as a wrapper around various policy implementations. The class provides a common interface for action selection and training across different algorithms.

```mermaid
classDiagram
    class Agents {
        +policy
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +__init__(args)
        +choose_action(obs, last_action, agent_num, avail_actions, epsilon, maven_z)
        +_choose_action_from_softmax(inputs, avail_actions, epsilon)
        +_get_max_episode_len(batch)
        +train(batch, train_step, epsilon)
    }
    
    Agents --> "1" Policy : contains
    
    class Policy {
        <<interface>>
        +eval_rnn()
        +learn()
        +save_model()
    }
    
    Policy <|-- VDN
    Policy <|-- IQL
    Policy <|-- QMIX
    Policy <|-- COMA
    Policy <|-- QtranAlt
    Policy <|-- QtranBase
    Policy <|-- MAVEN
    Policy <|-- CentralV
    Policy <|-- Reinforce
```

Sources: [agent/agent.py:7-42]()

## Agent Initialization

During initialization, the `Agents` class creates the appropriate policy object based on the algorithm specified in the arguments.

```mermaid
flowchart TD
    A["Agents.__init__(args)"] --> B["Set basic properties:
    n_actions, n_agents, 
    state_shape, obs_shape"]
    
    B --> C["Check args.alg"]
    
    C -->|"alg = 'vdn'"| D1["Create VDN policy"]
    C -->|"alg = 'iql'"| D2["Create IQL policy"]
    C -->|"alg = 'qmix'"| D3["Create QMIX policy"]
    C -->|"alg = 'coma'"| D4["Create COMA policy"]
    C -->|"alg = 'qtran_alt'"| D5["Create QtranAlt policy"]
    C -->|"alg = 'qtran_base'"| D6["Create QtranBase policy"]
    C -->|"alg = 'maven'"| D7["Create MAVEN policy"]
    C -->|"alg = 'central_v'"| D8["Create CentralV policy"]
    C -->|"alg = 'reinforce'"| D9["Create Reinforce policy"]
    C -->|"other"| D10["Raise exception"]
    
    D1 --> E["Store args"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    D7 --> E
    D8 --> E
    D9 --> E
```

Sources: [agent/agent.py:8-42]()

## Action Selection

The `choose_action` method is responsible for selecting actions during both training and execution phases. It processes observation inputs and uses the policy's RNN to compute action values.

### Input Processing and Action Selection Flow

```mermaid
flowchart TD
    A["choose_action(obs, last_action, agent_num, avail_actions, epsilon, maven_z)"] --> B["Process inputs:
    - Copy observation
    - Create agent_id one-hot vector
    - Add last_action if args.last_action is True
    - Add agent_id if args.reuse_network is True"]
    
    B --> C["Get hidden state for agent_num"]
    C --> D["Convert inputs to torch tensors"]
    D --> E["Move to CUDA if args.cuda is True"]
    
    E --> F["Is algorithm MAVEN?"]
    F -->|"Yes"| G1["Process maven_z tensor"]
    G1 --> H1["policy.eval_rnn(inputs, hidden_state, maven_z)"]
    F -->|"No"| H2["policy.eval_rnn(inputs, hidden_state)"]
    
    H1 --> I["Update hidden state"]
    H2 --> I
    
    I --> J["Is policy gradient algorithm?
    (COMA, central_v, or reinforce)"]
    
    J -->|"Yes"| K1["_choose_action_from_softmax(q_value, avail_actions, epsilon)"]
    J -->|"No"| K2["Set unavailable actions to -inf
    Apply epsilon-greedy selection"]
    
    K1 --> L["Return selected action"]
    K2 --> L
```

Sources: [agent/agent.py:44-83]()

### Action Selection from Softmax (for Policy Gradient Algorithms)

For policy gradient methods like COMA and REINFORCE, actions are sampled from a probability distribution:

```mermaid
flowchart TD
    A["_choose_action_from_softmax(inputs, avail_actions, epsilon)"] --> B["Calculate number of available actions"]
    B --> C["Apply softmax to get action probabilities"]
    C --> D["Add epsilon exploration noise"]
    D --> E["Mask unavailable actions (set to 0)"]
    E --> F["Sample action using Categorical distribution"]
    F --> G["Return selected action"]
```

Sources: [agent/agent.py:85-102]()

## Training Process

The `train` method handles the training process by processing batches of experience and passing them to the policy's learning method.

```mermaid
flowchart TD
    A["train(batch, train_step, epsilon)"] --> B["Get maximum episode length from batch"]
    B --> C["Truncate batch to max episode length"]
    C --> D["Call policy.learn(batch, max_episode_len, train_step, epsilon)"]
    D --> E["Time to save model?
    (train_step > 0 and
    train_step % args.save_cycle == 0)"]
    E -->|"Yes"| F["policy.save_model(train_step)"]
    E -->|"No"| G["Return"]
    F --> G
```

Sources: [agent/agent.py:118-127]()

## Finding Maximum Episode Length

The `_get_max_episode_len` method determines the maximum length of episodes in a batch, which is necessary for proper batch processing during training.

```mermaid
flowchart TD
    A["_get_max_episode_len(batch)"] --> B["Extract terminated flags from batch"]
    B --> C["For each episode"]
    C --> D["For each timestep"]
    D --> E["Is episode terminated?"]
    E -->|"Yes"| F["Update max_episode_len if needed"]
    E -->|"No"| G["Continue to next timestep"]
    F --> H["Break inner loop"]
    G --> D
    H --> I["Continue to next episode"]
    I --> C
    
    C -->|"All episodes processed"| J["If max_episode_len still 0,
    set to args.episode_limit"]
    
    J --> K["Return max_episode_len"]
```

Sources: [agent/agent.py:104-116]()

## Integration with Policy Implementations

The `Agents` class acts as a wrapper around various policy implementations, providing a common interface for action selection and training. The specific policy implementation is determined by the `args.alg` parameter.

Below is a table of supported algorithms and their corresponding policy implementations:

| Algorithm | Policy Class | File Path |
|-----------|-------------|-----------|
| vdn | VDN | policy/vdn.py |
| iql | IQL | policy/iql.py |
| qmix | QMIX | policy/qmix.py |
| coma | COMA | policy/coma.py |
| qtran_alt | QtranAlt | policy/qtran_alt.py |
| qtran_base | QtranBase | policy/qtran_base.py |
| maven | MAVEN | policy/maven.py |
| central_v | CentralV | policy/central_v.py |
| reinforce | Reinforce | policy/reinforce.py |

Sources: [agent/agent.py:13-39]()

## System Context and Integration

The `Agents` class fits into the broader system as shown in the diagram below, handling action selection and training within the overall training pipeline.

```mermaid
flowchart TD
    subgraph "Main Training Loop"
        Runner["Runner"]
        RolloutWorker["RolloutWorker"]
        ReplayBuffer["ReplayBuffer"]
    end
    
    subgraph "Agent System"
        Agents["Agents (Regular Agents)"]
        Policies["Policy Implementations
        (VDN, QMIX, etc.)"]
    end
    
    subgraph "Environment"
        StarCraft2Env["StarCraft2Env"]
    end
    
    Runner -->|"orchestrates"| RolloutWorker
    RolloutWorker -->|"interacts with"| StarCraft2Env
    RolloutWorker -->|"gets actions from"| Agents
    RolloutWorker -->|"stores experiences in"| ReplayBuffer
    
    Runner -->|"trains"| Agents
    Agents -->|"uses"| Policies
    ReplayBuffer -->|"provides batches to"| Agents
```

Sources: [agent/agent.py:6-128]()

## Summary

The `Agents` class provides a unified interface for non-communicating agents in the MARL-Algorithms repository. It handles:

1. Initialization with different policy types based on the algorithm
2. Action selection during both training and execution
3. Processing of experience batches for training
4. Proper handling of episode termination and variable-length episodes

This implementation supports a wide range of algorithms, from value-based methods like VDN and QMIX to policy gradient methods like COMA and REINFORCE, as well as hierarchical approaches like MAVEN.

---

# Page: Communication Agents

# Communication Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



This page documents the Communication Agents component of the MARL-Algorithms repository, which provides specialized functionality for handling multi-agent reinforcement learning scenarios where agents can communicate with each other. Unlike regular agents documented in [Regular Agents](#3.1), Communication Agents support specific policy implementations designed for inter-agent communication.

## Overview

Communication Agents serve as an interface between communication-enabled policies (such as CommNet and G2ANet) and the environment. They handle the process of obtaining action probabilities from these policies and selecting actions based on these probabilities.

```mermaid
graph TD
    subgraph "CommAgents Class"
        CommInit["__init__(args)"]
        CommChoose["choose_action(weights, avail_actions, epsilon)"]
        CommWeights["get_action_weights(obs, last_action)"]
        CommTrain["train(batch, train_step, epsilon)"]
    end

    subgraph "Policy Implementations"
        REINFORCE["Reinforce"]
        COMA["COMA"]
        CENTRAL_V["CentralV"]
    end

    subgraph "External Components"
        Runner["Runner"]
        CommRolloutWorker["CommRolloutWorker"]
    end

    Runner --> CommAgents
    CommAgents --> CommRolloutWorker
    CommAgents --> REINFORCE
    CommAgents --> COMA
    CommAgents --> CENTRAL_V
    
    CommInit --> REINFORCE
    CommInit --> COMA
    CommInit --> CENTRAL_V
```

Sources: [agent/agent.py:131-150](), [agent/agent.py:152-187]()

## Initialization and Supported Algorithms

The `CommAgents` class is initialized with configuration arguments and supports the following policy types:

1. Reinforce-based policies - Policy gradient methods with communication
2. COMA (Counterfactual Multi-Agent) policies with communication 
3. Central V (Centralized Value Function) policies with communication

Unlike the regular `Agents` class which supports a wider range of algorithms (VDN, IQL, QMIX, etc.), the `CommAgents` class is specifically designed for communication-based policies.

```mermaid
flowchart TD
    A["CommAgents.__init__(args)"] --> B["Store configuration parameters\n(n_actions, n_agents, state_shape, obs_shape)"]
    B --> C{"Check algorithm type"}
    C -->|"Contains 'reinforce'"| D["Create Reinforce policy"]
    C -->|"Contains 'coma'"| E["Create COMA policy"]
    C -->|"Contains 'central_v'"| F["Create CentralV policy"]
    C -->|"Other"| G["Raise Exception\n'No such algorithm'"]
```

Sources: [agent/agent.py:131-150]()

## Action Selection Process

The action selection process in Communication Agents follows these steps:

1. The `get_action_weights` method processes observations and last actions to get action probabilities
2. The `choose_action` method selects actions based on these probabilities, accounting for exploration (epsilon) and action availability

This differs from regular Agents, which directly compute Q-values and select actions in a single step.

```mermaid
sequenceDiagram
    participant Runner
    participant CommRW as CommRolloutWorker
    participant CommAgents
    participant Policy as Communication Policy

    Runner->>CommRW: Generate episode
    loop For each timestep
        CommRW->>CommAgents: get_action_weights(obs, last_action)
        CommAgents->>Policy: eval_rnn(inputs, eval_hidden)
        Policy->>CommAgents: Return action weights
        CommAgents->>CommRW: Return weights for all agents
        
        loop For each agent
            CommRW->>CommAgents: choose_action(weights, avail_actions, epsilon)
            CommAgents->>CommAgents: Apply softmax & epsilon exploration
            CommAgents->>CommRW: Return selected action
        end
    end
```

Sources: [agent/agent.py:152-169](), [agent/agent.py:171-187]()

## Key Methods

### choose_action

The `choose_action` method takes the following parameters:
- `weights`: Neural network outputs representing action preferences
- `avail_actions`: Boolean mask of available actions
- `epsilon`: Exploration rate

It converts the weights to probabilities using softmax, applies epsilon-exploration, masks unavailable actions, and samples an action.

```
weights → softmax → add exploration noise → mask unavailable actions → sample action
```

Sources: [agent/agent.py:152-169]()

### get_action_weights

The `get_action_weights` method:
1. Processes observations and last actions for all agents
2. Optionally adds agent identification (one-hot encoding) if network reuse is enabled
3. Passes these inputs through the policy's RNN to get action weights
4. Reshapes the output to match the number of agents and actions

Sources: [agent/agent.py:171-187]()

## Training Process

The training process for Communication Agents follows these steps:

1. Calculate the maximum episode length in the batch
2. Trim batch data to this length
3. Pass the processed batch to the policy's learn method
4. Periodically save the model based on the save_cycle configuration

```mermaid
flowchart TD
    A["CommAgents.train(batch, train_step, epsilon)"] --> B["_get_max_episode_len(batch)"]
    B --> C["Trim batch to max_episode_len"]
    C --> D["policy.learn(batch, max_episode_len, train_step, epsilon)"]
    D --> E{"train_step > 0 and\ntrain_step % save_cycle == 0?"}
    E -->|"Yes"| F["policy.save_model(train_step)"]
    E -->|"No"| G["Return"]
    F --> G
```

Sources: [agent/agent.py:189-210]()

## Comparison with Regular Agents

| Feature | Communication Agents | Regular Agents |
|---------|---------------------|----------------|
| **Supported Algorithms** | Communication-based algorithms (Reinforce, COMA, Central_V with communication) | Wider range (VDN, IQL, QMIX, COMA, QTRAN, MAVEN) |
| **Action Selection** | Two-step process: get weights, then choose action | Single-step process combining both steps |
| **Network Input** | Processes all agents together | Processes each agent individually |
| **State Maintenance** | Single shared hidden state | Individual hidden states per agent |

Sources: [agent/agent.py:7-43](), [agent/agent.py:131-150]()

## Integration with Other Components

Communication Agents integrate with the following components:

1. **Runner**: Controls the overall training loop and calls the CommAgents' training method
2. **CommRolloutWorker**: Collects episodes by interacting with the environment using CommAgents
3. **Communication Policies**: Implements the algorithms that enable inter-agent communication

For information about how CommRolloutWorker differs from regular RolloutWorker, see [CommRolloutWorker](#4.2).

For details on the communication network algorithms, see [Communication Networks](#5.5).

Sources: [agent/agent.py:131-210]()

---

# Page: Episode Generation

# Episode Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/rollout.cpython-37.pyc](common/__pycache__/rollout.cpython-37.pyc)
- [common/rollout.py](common/rollout.py)

</details>



## Purpose and Scope

This document explains how episodes are generated for training and evaluation in the MARL-Algorithms codebase. Episode generation is the process by which agents interact with the environment to collect experience data, which is then used for training or evaluating multi-agent reinforcement learning algorithms. 

Two implementations are available in the codebase: `RolloutWorker` for standard multi-agent settings and `CommRolloutWorker` for communication-based multi-agent settings. For details about these specific classes, see [RolloutWorker](#4.1) and [CommRolloutWorker](#4.2).

## Overview of Episode Generation

Episode generation is a fundamental component of the reinforcement learning pipeline, where agents interact with the environment over multiple timesteps, collecting observations, taking actions, and receiving rewards.

```mermaid
flowchart TD
    subgraph "Episode Generation Process"
        A["Initialize Environment"] -->|"Reset"| B["Get Observations & State"]
        B --> C["Select Actions"]
        C --> D["Execute Actions in Environment"]
        D --> E["Collect Rewards & Next State"]
        E --> F["Check Termination"]
        F -->|"Not Terminated"| B
        F -->|"Terminated or\nMax Steps Reached"| G["Process Episode Data"]
        G --> H["Return Completed Episode"]
    end
```

Sources: [common/rollout.py:7-140](), [common/rollout.py:144-266]()

## Worker Classes

Two worker classes handle episode generation based on the agent type:

```mermaid
classDiagram
    class "RolloutWorker" {
        +env
        +agents
        +episode_limit
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +epsilon
        +anneal_epsilon
        +min_epsilon
        +__init__(env, agents, args)
        +generate_episode(episode_num, evaluate)
    }
    
    class "CommRolloutWorker" {
        +env
        +agents
        +episode_limit
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +epsilon
        +anneal_epsilon
        +min_epsilon
        +__init__(env, agents, args)
        +generate_episode(episode_num, evaluate)
    }
```

Sources: [common/rollout.py:7-22](), [common/rollout.py:144-158]()

## Episode Structure and Data Collection

During episode generation, the following data is collected at each timestep:

| Data | Description |
|------|-------------|
| `o` | Agent observations |
| `s` | Global environment state |
| `u` | Agent actions (as indices) |
| `u_onehot` | One-hot encoded actions |
| `r` | Rewards |
| `avail_u` | Available actions for each agent |
| `terminated` | Episode termination flag |
| `padded` | Padding indicator (for fixed-length episodes) |

After collection, these sequences are processed to create standard episode transitions (`o` → `o_next`, `s` → `s_next`, etc.) and padded to the episode limit.

Sources: [common/rollout.py:24-140](), [common/rollout.py:161-266]()

## Standard Episode Generation with RolloutWorker

`RolloutWorker` handles episode generation for standard multi-agent settings where agents act independently.

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant RW as "RolloutWorker"
    participant Env as "Environment"
    participant Agents as "Agents"
    
    Runner->>RW: generate_episode(evaluate)
    activate RW
    
    RW->>Env: reset()
    
    loop Until Termination or Episode Limit
        RW->>Env: get_obs()
        RW->>Env: get_state()
        
        loop For each agent
            RW->>Env: get_avail_agent_actions(agent_id)
            RW->>Agents: choose_action(obs, last_action, agent_id, avail_action, epsilon)
            Agents-->>RW: action
        end
        
        RW->>Env: step(actions)
        Env-->>RW: reward, terminated, info
        
        RW->>RW: Store o, s, u, r, etc.
    end
    
    RW->>RW: Process episode data
    RW-->>Runner: episode, episode_reward, win_tag, step
    deactivate RW
```

Sources: [common/rollout.py:23-140]()

## Communication-based Episode Generation with CommRolloutWorker

`CommRolloutWorker` is used for algorithms where agents can communicate, such as CommNet and G2ANet.

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant CRW as "CommRolloutWorker"
    participant Env as "Environment"
    participant Agents as "Agents"
    
    Runner->>CRW: generate_episode(evaluate)
    activate CRW
    
    CRW->>Env: reset()
    
    loop Until Termination or Episode Limit
        CRW->>Env: get_obs()
        CRW->>Env: get_state()
        
        CRW->>Agents: get_action_weights(obs, last_action)
        Agents-->>CRW: weights
        
        loop For each agent
            CRW->>Env: get_avail_agent_actions(agent_id)
            CRW->>Agents: choose_action(weights[agent_id], avail_action, epsilon)
            Agents-->>CRW: action
        end
        
        CRW->>Env: step(actions)
        Env-->>CRW: reward, terminated, info
        
        CRW->>CRW: Store o, s, u, r, etc.
    end
    
    CRW->>CRW: Process episode data
    CRW-->>Runner: episode, episode_reward, win_tag, step
    deactivate CRW
```

Sources: [common/rollout.py:160-266]()

## Key Differences Between Worker Types

The main architectural difference between `RolloutWorker` and `CommRolloutWorker` is how they obtain actions:

```mermaid
flowchart TD
    subgraph "RolloutWorker"
        A1["Get Individual Observations"] --> B1["For each agent"]
        B1 --> C1["Choose action based on\nindividual observation"]
    end
    
    subgraph "CommRolloutWorker"
        A2["Get All Observations"] --> B2["Get action weights\nfor all agents"]
        B2 --> C2["For each agent"]
        C2 --> D2["Choose action based on\naction weights"]
    end
```

Sources: [common/rollout.py:55-70](), [common/rollout.py:181-195]()

## Episode Data Format

The episode data returned by both worker types has a standardized structure:

```mermaid
flowchart TD
    subgraph "Episode Dictionary"
        A["o: Observations"] 
        B["s: States"]
        C["u: Actions"]
        D["r: Rewards"] 
        E["avail_u: Available Actions"]
        F["o_next: Next Observations"]
        G["s_next: Next States"]
        H["avail_u_next: Next Available Actions"]
        I["u_onehot: One-hot Encoded Actions"]
        J["padded: Padding Indicators"]
        K["terminated: Termination Flags"]
        L["z: MAVEN Latent Variable (if applicable)"]
    end
```

All data is structured as `[batch_size=1, episode_length, dimension]` for easy integration with replay buffers and training loops.

Sources: [common/rollout.py:118-132](), [common/rollout.py:245-259]()

## Special Features

### Epsilon-greedy Exploration

Both worker types implement epsilon-greedy exploration with optional annealing:

- `epsilon`: Probability of taking a random action
- `anneal_epsilon`: Amount to decrease epsilon after each episode or step
- `min_epsilon`: Minimum exploration rate

```mermaid
flowchart TD
    A["Set initial epsilon"] -->|"If evaluate = True"| B["epsilon = 0"]
    A -->|"If evaluate = False"| C["Use current epsilon"]
    C --> D{"epsilon_anneal_scale?"}
    D -->|"episode"| E["Decrease epsilon after each episode"]
    D -->|"step"| F["Decrease epsilon after each step"]
```

Sources: [common/rollout.py:36-39](), [common/rollout.py:84-85](), [common/rollout.py:172-174](), [common/rollout.py:211-212]()

### MAVEN Support

`RolloutWorker` includes support for MAVEN, which uses a latent variable `z` for exploration:

```mermaid
flowchart TD
    A["Check if alg = 'maven'"] -->|"Yes"| B["Get state from environment"]
    B --> C["Compute z_prob using z_policy"]
    C --> D["Sample maven_z from z_prob"]
    D --> E["Pass maven_z to choose_action"]
    A -->|"No"| F["Standard action selection"]
```

Sources: [common/rollout.py:42-49](), [common/rollout.py:58-60]()

### Padding for Fixed-length Episodes

Both worker types pad episode data to the episode limit, ensuring consistent tensor dimensions for batch processing:

```mermaid
flowchart TD
    A["Episode ends"] --> B["Get final observation and state"]
    B --> C["Create o_next, s_next from shifted sequences"]
    C --> D["For step < episode_limit"]
    D --> E["Pad with zeros"]
    E --> F["Set padded flag to 1"]
    F --> G["Set terminated flag to 1"]
```

Sources: [common/rollout.py:104-116](), [common/rollout.py:231-243]()

## Interaction with Other System Components

Episode generation is a bridge between the environment and learning algorithms:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Runner"] -->|"Call"| B["RolloutWorker/\nCommRolloutWorker"]
        B -->|"Get Actions"| C["Agents/\nCommAgents"]
        B -->|"Interact"| D["StarCraft2Env"]
        B -->|"Return Episode"| A
        A -->|"Store"| E["ReplayBuffer"]
        A -->|"Train"| C
    end
```

Sources: [common/rollout.py:7-266]()

---

# Page: RolloutWorker

# RolloutWorker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/rollout.py](common/rollout.py)

</details>



## Purpose and Scope

The RolloutWorker is a core component responsible for generating episodes in the MARL-Algorithms framework. It handles environment interaction, action selection, and episode data collection specifically for non-communicating agents. This document details the implementation, functionality, and usage of the RolloutWorker class.

For information about the implementation for communicating agents, see [CommRolloutWorker](#4.2).

Sources: [common/rollout.py:7-21]()

## System Context

The RolloutWorker sits between the environment and agents, facilitating their interaction and collecting experience data that will be used for training. It is typically instantiated and managed by the Runner component, which orchestrates the overall training process.

```mermaid
graph TD
    A["Runner"] -->|"Creates and controls"| B["RolloutWorker"]
    B -->|"Interacts with"| C["Environment"]
    B -->|"Gets actions from"| D["Agents"]
    B -->|"Returns episodes to"| A
    E["ReplayBuffer"] -->|"Stores episodes from"| A
```

Sources: [common/rollout.py:7-21]()

## Class Structure

The RolloutWorker class is initialized with the following components:

```mermaid
classDiagram
    class RolloutWorker {
        +env
        +agents
        +episode_limit
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +epsilon
        +anneal_epsilon
        +min_epsilon
        +generate_episode()
    }
```

### Constructor Parameters

| Parameter | Description |
|-----------|-------------|
| `env` | The StarCraft II environment instance |
| `agents` | Agent instance that provides action selection functionality |
| `args` | Configuration arguments containing various parameters |

### Key Attributes

| Attribute | Description |
|-----------|-------------|
| `episode_limit` | Maximum number of steps per episode |
| `n_actions` | Number of actions available to each agent |
| `n_agents` | Number of agents in the environment |
| `state_shape` | Shape of the global state representation |
| `obs_shape` | Shape of individual agent observations |
| `epsilon` | Current exploration rate |
| `anneal_epsilon` | Rate at which epsilon decreases |
| `min_epsilon` | Minimum value for epsilon |

Sources: [common/rollout.py:7-21]()

## Episode Generation Process

The `generate_episode` method is the primary function of the RolloutWorker, responsible for creating complete episodes by interacting with the environment and agents.

```mermaid
sequenceDiagram
    participant RW as "RolloutWorker"
    participant Env as "Environment"
    participant Agents as "Agents"
    
    RW->>Env: reset()
    RW->>Agents: init_hidden(1)
    
    loop Until terminated or episode_limit reached
        RW->>Env: get_obs()
        RW->>Env: get_state()
        
        loop For each agent
            RW->>Env: get_avail_agent_actions(agent_id)
            RW->>Agents: choose_action(obs, last_action, agent_id, avail_action, epsilon)
            RW->>RW: Process and store action
        end
        
        RW->>Env: step(actions)
        RW->>RW: Store obs, state, actions, rewards, etc.
        RW->>RW: Update epsilon if needed
    end
    
    RW->>RW: Handle final observation
    RW->>RW: Pad episode data if needed
    RW->>RW: Format episode data
```

### Key Steps in Episode Generation

1. **Initialization**:
   - Reset the environment
   - Initialize the hidden state of the agents' policies
   - Set exploration rate (epsilon)

2. **Episode Loop**:
   - Collect observations and state from the environment
   - For each agent:
     - Get available actions
     - Choose an action based on the agent's policy
     - Convert action to one-hot encoding
   - Execute actions in the environment
   - Store observations, states, actions, rewards, etc.
   - Update epsilon if using step-based annealing

3. **Post-Processing**:
   - Handle the final observation and state
   - Create next-step data by shifting observations and states
   - Pad episode data to the episode limit if the episode ended early
   - Format data into a dictionary with the proper structure

4. **Special Cases**:
   - Handle MAVEN algorithm's latent variable (z) sampling if applicable
   - Save replay if in evaluation mode and specified

Sources: [common/rollout.py:23-140]()

## Epsilon-Greedy Exploration

The RolloutWorker implements epsilon-greedy exploration, where agents select random actions with probability epsilon and greedy actions with probability (1-epsilon).

### Epsilon Annealing

Epsilon can be annealed (gradually reduced) in two ways:

1. **Episode-based annealing**: Epsilon is reduced after each episode
   ```python
   if self.args.epsilon_anneal_scale == 'episode':
       epsilon = epsilon - self.anneal_epsilon if epsilon > self.min_epsilon else epsilon
   ```

2. **Step-based annealing**: Epsilon is reduced after each step within an episode
   ```python
   if self.args.epsilon_anneal_scale == 'step':
       epsilon = epsilon - self.anneal_epsilon if epsilon > self.min_epsilon else epsilon
   ```

During evaluation, epsilon is set to 0 to ensure deterministic, greedy action selection.

Sources: [common/rollout.py:37-39](), [common/rollout.py:84-85]()

## Episode Data Structure

The RolloutWorker returns episodes in a structured dictionary format that contains all necessary information for training:

```mermaid
graph TD
    A["Episode Dictionary"] --> B["o: Observations"]
    A --> C["s: States"]
    A --> D["u: Actions"]
    A --> E["r: Rewards"]
    A --> F["avail_u: Available Actions"]
    A --> G["o_next: Next Observations"]
    A --> H["s_next: Next States"]
    A --> I["avail_u_next: Next Available Actions"]
    A --> J["u_onehot: One-hot Actions"]
    A --> K["padded: Padding Indicators"]
    A --> L["terminated: Termination Indicators"]
    A --> M["z: MAVEN Latent Variable (if applicable)"]
```

### Episode Padding

For episodes that terminate before reaching the episode limit, the RolloutWorker pads the remaining steps with zeros for observations, states, and actions, and ones for termination and padding indicators. This ensures that all episodes have the same length for batch processing during training.

```python
# Padding example for observations
for i in range(step, self.episode_limit):
    o.append(np.zeros((self.n_agents, self.obs_shape)))
    # Similar for other data types...
    padded.append([1.])  # Indicates this step is padded
    terminate.append([1.])  # Indicates this step is terminated
```

Sources: [common/rollout.py:105-116](), [common/rollout.py:118-137]()

## Special Handling for MAVEN

If the MAVEN algorithm is being used, the RolloutWorker has special handling to sample a latent variable z that conditions the agents' policies:

```python
if self.args.alg == 'maven':
    state = self.env.get_state()
    state = torch.tensor(state, dtype=torch.float32)
    if self.args.cuda:
        state = state.cuda()
    z_prob = self.agents.policy.z_policy(state)
    maven_z = one_hot_categorical.OneHotCategorical(z_prob).sample()
    maven_z = list(maven_z.cpu())
```

This latent variable is then included in the returned episode data:

```python
if self.args.alg == 'maven':
    episode['z'] = np.array([maven_z.copy()])
```

Sources: [common/rollout.py:42-49](), [common/rollout.py:135-136]()

## RolloutWorker vs CommRolloutWorker

The main difference between RolloutWorker and CommRolloutWorker is in how actions are selected:

| RolloutWorker | CommRolloutWorker |
|---------------|-------------------|
| Each agent chooses an action individually based on its own observation | Agents get action weights from a centralized policy that considers all observations |
| Suitable for non-communicating MARL algorithms | Designed for algorithms with communication between agents |
| Used with algorithms like VDN, QMIX, QTRAN | Used with algorithms like CommNet and G2ANet |

Sources: [common/rollout.py:7](), [common/rollout.py:143]()

## Usage Example

The RolloutWorker is typically used by the Runner to generate episodes for both training and evaluation:

```python
# Example usage (simplified)
rollout_worker = RolloutWorker(env, agents, args)

# Generate episode for training
episode, episode_reward, win_tag, step = rollout_worker.generate_episode(evaluate=False)

# Generate episode for evaluation
eval_episode, eval_reward, eval_win, eval_step = rollout_worker.generate_episode(episode_num=0, evaluate=True)
```

Sources: [common/rollout.py:23-140]()

---

# Page: CommRolloutWorker

# CommRolloutWorker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/rollout.py](common/rollout.py)

</details>



The `CommRolloutWorker` class is a specialized component for generating episodes in multi-agent reinforcement learning (MARL) that facilitates communication between agents. It is specifically designed for communication-based algorithms such as CommNet and G2ANet, where agents share information during action selection. For non-communication algorithms, see [RolloutWorker](#4.1).

## Purpose and Function

`CommRolloutWorker` is responsible for:

1. Interfacing with the StarCraft II environment
2. Collecting experiences (observations, actions, rewards, etc.)
3. Facilitating communication between agents during action selection
4. Handling exploration via epsilon-greedy policy
5. Formatting episode data for the replay buffer

## Class Structure and Initialization

```mermaid
classDiagram
    class CommRolloutWorker {
        -env: StarCraft2Env
        -agents: CommAgents
        -episode_limit: int
        -n_actions: int
        -n_agents: int
        -state_shape: tuple
        -obs_shape: tuple
        -args: object
        -epsilon: float
        -anneal_epsilon: float
        -min_epsilon: float
        +__init__(env, agents, args)
        +generate_episode(episode_num, evaluate)
    }
```

Sources: [common/rollout.py:144-158]()

The constructor initializes the worker with:
- Environment reference
- Communication-enabled agents
- Configuration parameters including episode limits, action space, exploration rates, etc.

## Episode Generation Process

The `generate_episode` method is the core functionality, generating experiences through environment interaction:

```mermaid
sequenceDiagram
    participant CRW as "CommRolloutWorker"
    participant Env as "StarCraft2Env"
    participant Agents as "CommAgents"
    
    CRW->>Env: reset()
    CRW->>Agents: policy.init_hidden(1)
    
    loop Until terminated or episode_limit reached
        CRW->>Env: get_obs()
        CRW->>Env: get_state()
        
        CRW->>Agents: get_action_weights(obs, last_action)
        
        loop For each agent_id
            CRW->>Env: get_avail_agent_actions(agent_id)
            CRW->>Agents: choose_action(weights[agent_id], avail_action, epsilon)
            CRW->>CRW: Update actions, actions_onehot, last_action
        end
        
        CRW->>Env: step(actions)
        CRW->>CRW: Store episode data (o, s, u, r, etc.)
        CRW->>CRW: Update epsilon if step-based annealing
    end
    
    CRW->>CRW: Process final observation and state
    CRW->>CRW: Pad episode if needed
    CRW->>CRW: Format and return episode data
```

Sources: [common/rollout.py:160-266]()

## Key Features

### 1. Communication-Based Action Selection

The most significant difference between `CommRolloutWorker` and regular `RolloutWorker` is the action selection mechanism:

```mermaid
graph TD
    subgraph "RolloutWorker"
        RW1["For each agent_id"] --> RW2["Get avail_action"]
        RW2 --> RW3["choose_action(obs[agent_id], last_action[agent_id], agent_id, avail_action, epsilon)"]
    end
    
    subgraph "CommRolloutWorker"
        CRW1["get_action_weights(obs, last_action)"] --> CRW2["For each agent_id"]
        CRW2 --> CRW3["Get avail_action"]
        CRW3 --> CRW4["choose_action(weights[agent_id], avail_action, epsilon)"]
    end
```

Sources: [common/rollout.py:181-195]()

The key distinction:
- `RolloutWorker`: Each agent independently selects actions based on its own observation
- `CommRolloutWorker`: First calculates action weights for all agents together through the `get_action_weights` method, enabling information sharing before individual action selection

### 2. Epsilon-Greedy Exploration

`CommRolloutWorker` implements epsilon-greedy exploration with annealing options:

- Epsilon is set to 0 during evaluation
- During training, epsilon decreases over time:
  - If `epsilon_anneal_scale == 'episode'`: Decreases after each episode
  - If `epsilon_anneal_scale == 'step'`: Decreases after each timestep

Sources: [common/rollout.py:172-174](), [common/rollout.py:211-212]()

### 3. Episode Data Structure

The `generate_episode` method returns a dictionary with the following components:

| Key | Description | Structure |
|-----|-------------|-----------|
| `o` | Observations | [1, episode_length, n_agents, obs_shape] |
| `s` | States | [1, episode_length, state_shape] |
| `u` | Actions (indices) | [1, episode_length, n_agents, 1] |
| `r` | Rewards | [1, episode_length, 1] |
| `avail_u` | Available actions | [1, episode_length, n_agents, n_actions] |
| `o_next` | Next observations | [1, episode_length, n_agents, obs_shape] |
| `s_next` | Next states | [1, episode_length, state_shape] |
| `avail_u_next` | Next available actions | [1, episode_length, n_agents, n_actions] |
| `u_onehot` | One-hot encoded actions | [1, episode_length, n_agents, n_actions] |
| `padded` | Padding indicators | [1, episode_length, 1] |
| `terminated` | Termination indicators | [1, episode_length, 1] |

Sources: [common/rollout.py:245-259]()

### 4. Episode Padding

If an episode terminates before reaching the maximum episode length, the remaining timesteps are padded with zeros and marked with padding indicators:

```python
# if step < self.episode_limit, padding
for i in range(step, self.episode_limit):
    o.append(np.zeros((self.n_agents, self.obs_shape)))
    u.append(np.zeros([self.n_agents, 1]))
    # ... other fields padded similarly
    padded.append([1.])  # Padding indicator
    terminate.append([1.])
```

Sources: [common/rollout.py:232-243]()

## Integration with Overall MARL System

`CommRolloutWorker` fits into the broader MARL system as follows:

```mermaid
graph TD
    Main["main.py"] --> Runner["Runner"]
    Runner --> RW["RolloutWorker"]
    Runner --> CRW["CommRolloutWorker"]
    CRW --> CommAgents["CommAgents"]
    CommAgents --> CommNet["CommNet Algorithm"]
    CommAgents --> G2ANet["G2ANet Algorithm"]
    CRW --> ReplayBuffer["ReplayBuffer"]
    ReplayBuffer --> Train["Training Process"]
```

Sources: [common/rollout.py:144-266]()

## Return Values

The `generate_episode` method returns a tuple containing:
1. The formatted episode data (dictionary)
2. Total episode reward (scalar)
3. Win status (boolean)
4. Episode length (integer)

These values are used by the Runner for training, evaluation, and logging purposes.

Sources: [common/rollout.py:266]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



## Purpose and Scope

This page provides a technical overview of all multi-agent reinforcement learning (MARL) algorithms implemented in the MARL-Algorithms repository. It explains algorithm categorizations, their underlying principles, and how they're integrated into the codebase. For implementation details about how agents use these algorithms within the training pipeline, see [Agent System](#3). For information on episode generation using these algorithms, see [Episode Generation](#4).

## Algorithm Categorization

The repository implements several MARL algorithms that can be categorized based on their fundamental approach to the multi-agent problem:

```mermaid
graph TD
    MARL["MARL Algorithms"]
    VD["Value Decomposition Methods"]
    PG["Policy Gradient Methods"]
    T["Transformation Methods"]
    H["Hierarchical Methods"]
    C["Communication Methods"]
    IL["Independent Learning Methods"]
    
    MARL --> VD
    MARL --> PG
    MARL --> T
    MARL --> H
    MARL --> C
    MARL --> IL
    
    VD --> VDN["VDN"]
    VD --> QMIX["QMIX"]
    
    PG --> COMA["COMA"]
    PG --> R["REINFORCE"]
    PG --> CV["Central-V"]
    
    T --> QB["QTRAN-base"]
    T --> QA["QTRAN-alt"]
    
    H --> MAVEN["MAVEN"]
    
    C --> CN["CommNet"]
    C --> G2A["G2ANet"]
    
    IL --> IQL["IQL"]
```

Sources: [README.md:3-10](), [agent/agent.py:13-39]()

## Algorithm Selection and Initialization

The codebase has two primary agent classes that handle algorithm selection and initialization:

1. `Agents` - For standard (non-communicating) agents
2. `CommAgents` - For agents that can communicate

Algorithm selection occurs in the `__init__` method of these classes. Based on the `args.alg` value, a specific policy class is imported and initialized:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant Agents as "agent/agent.py"
    participant Policy as "policy/*.py"
    
    main->>Agents: initialize with args.alg
    
    alt args.alg = "vdn"
        Agents->>Policy: import VDN from policy.vdn
    else args.alg = "qmix"
        Agents->>Policy: import QMIX from policy.qmix
    else args.alg = "iql"
        Agents->>Policy: import IQL from policy.iql
    else args.alg = "coma"
        Agents->>Policy: import COMA from policy.coma
    else args.alg = "qtran_alt"
        Agents->>Policy: import QtranAlt from policy.qtran_alt
    else args.alg = "qtran_base"
        Agents->>Policy: import QtranBase from policy.qtran_base
    else args.alg = "maven"
        Agents->>Policy: import MAVEN from policy.maven
    else args.alg = "central_v"
        Agents->>Policy: import CentralV from policy.central_v
    else args.alg = "reinforce"
        Agents->>Policy: import Reinforce from policy.reinforce
    end
    
    Policy->>Agents: return policy instance
```

Sources: [agent/agent.py:7-42](), [agent/agent.py:131-148]()

## Value Decomposition Methods

Value decomposition methods address the multi-agent credit assignment problem by decomposing the team value function into individual agent value functions.

### VDN (Value Decomposition Networks)

VDN uses a simple additive decomposition of the team Q-value function:

```
Q_tot = Σ Q_i
```

Where `Q_tot` is the joint action-value function and `Q_i` is the action-value function for agent i.

### QMIX

QMIX extends VDN by using a mixing network that combines individual Q-values in a way that ensures the argmax of the joint action-value function is consistent with the argmax of individual agent Q-values:

```
Q_tot = f(Q_1, Q_2, ..., Q_n)
```

Where `f` is a monotonic function ensuring:

```
∂Q_tot/∂Q_i ≥ 0
```

This monotonicity constraint allows for decentralized execution while maintaining centralized training benefits.

Sources: [README.md:4-5](), [agent/agent.py:14-20]()

## Independent Learning Methods

### IQL (Independent Q-Learning)

IQL treats each agent as an independent learner with its own Q-function, ignoring other agents:

```
Q_i(s, a_i) = r + γ * max_a'_i Q_i(s', a'_i)
```

While computationally simple, IQL can struggle with the non-stationarity of the environment from each agent's perspective.

Sources: [README.md:4](), [agent/agent.py:16-18]()

## Policy Gradient Methods

Policy gradient methods learn a parameterized policy directly rather than learning value functions.

### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA uses a centralized critic with a counterfactual advantage function:

```
A(s, a, i) = Q(s, a) - Σ_a'_i π_i(a'_i|τ_i) * Q(s, (a_-i, a'_i))
```

Where `a_-i` represents actions of all agents except agent i.

### REINFORCE

The repository implements REINFORCE as a baseline policy gradient method:

```
∇θ J(θ) = E[∇θ log πθ(a|s) * R]
```

### Central-V

Central-V is a variant of actor-critic methods with a centralized value function:

```
∇θ J(θ) = E[∇θ log πθ(a|s) * (R - V(s))]
```

Both REINFORCE and Central-V are used as training algorithms for communication methods.

Sources: [README.md:6](), [README.md:9-10](), [agent/agent.py:22-24](), [agent/agent.py:37-39]()

## Transformation-based Methods

### QTRAN

QTRAN addresses limitations of VDN and QMIX by using transformation functions to represent a broader class of joint action-value functions.

#### QTRAN-base

The base implementation uses a combination of three loss functions to learn factorized Q-values.

#### QTRAN-alt

The alternative implementation uses different optimization functions to achieve the same goal.

Sources: [README.md:6](), [agent/agent.py:25-30]()

## Hierarchical Methods

### MAVEN

MAVEN introduces a hierarchical approach using latent variables to coordinate multi-agent exploration:

```
π(a|s) = Σ_z p(z) * π(a|s, z)
```

Where `z` is a latent variable that influences exploration policies.

The repository uses a specialized implementation that requires additional parameters when choosing actions, notably `maven_z`.

Sources: [README.md:7](), [agent/agent.py:31-33](), [agent/agent.py:66-70]()

## Communication Methods

Communication methods allow agents to share information during execution.

### CommNet

CommNet implements a simple neural network where agents' hidden states are averaged and shared:

```
c_i = 1/(n-1) * Σ_{j≠i} h_j
```

Where `c_i` is the communication vector for agent i and `h_j` is the hidden state of agent j.

### G2ANet (Graph Attention Network)

G2ANet extends CommNet with a graph attention mechanism to selectively focus on relevant messages from other agents.

Unlike standard algorithms, CommNet and G2ANet require an external training algorithm (either REINFORCE, Central-V, or COMA).

Sources: [README.md:7-9](), [agent/agent.py:138-147]()

## Usage

To use a specific algorithm in training, specify it through the command-line arguments:

```bash
python main.py --map=3m --alg=qmix
```

For communication algorithms, specify both the communication method and the training algorithm:

```bash
python main.py --map=3m --alg=reinforce+commnet
python main.py --map=3m --alg=central_v+g2anet
```

The following table summarizes all available algorithms and their combinations:

| Category | Algorithm(s) | Command Argument |
|----------|--------------|-----------------|
| Value Decomposition | VDN | `--alg=vdn` |
| Value Decomposition | QMIX | `--alg=qmix` |
| Independent Learning | IQL | `--alg=iql` |
| Policy Gradient | COMA | `--alg=coma` |
| Transformation | QTRAN-base | `--alg=qtran_base` |
| Transformation | QTRAN-alt | `--alg=qtran_alt` |
| Hierarchical | MAVEN | `--alg=maven` |
| Communication | CommNet + REINFORCE | `--alg=reinforce+commnet` |
| Communication | CommNet + Central-V | `--alg=central_v+commnet` |
| Communication | CommNet + COMA | `--alg=coma+commnet` |
| Communication | G2ANet + REINFORCE | `--alg=reinforce+g2anet` |
| Communication | G2ANet + Central-V | `--alg=central_v+g2anet` |
| Communication | G2ANet + COMA | `--alg=coma+g2anet` |

Sources: [README.md:48-54](), [agent/agent.py:138-147]()

---

# Page: Value Decomposition Methods

# Value Decomposition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/arguments.cpython-36.pyc](common/__pycache__/arguments.cpython-36.pyc)
- [policy/__pycache__/qmix.cpython-36.pyc](policy/__pycache__/qmix.cpython-36.pyc)
- [policy/__pycache__/vdn.cpython-36.pyc](policy/__pycache__/vdn.cpython-36.pyc)
- [policy/qmix.py](policy/qmix.py)
- [policy/vdn.py](policy/vdn.py)

</details>



This page documents the value decomposition methods implemented in the MARL-Algorithms repository. Value decomposition approaches are a family of algorithms that decompose a centralized value function into individual agent value functions, allowing for decentralized execution with centralized training. The repository implements two primary value decomposition methods: VDN (Value Decomposition Network) and QMIX.

For information about QTRAN, which is another value decomposition method that addresses the limitations of VDN and QMIX, see [QTRAN Algorithms](#5.2).

## Overview of Value Decomposition

Value decomposition methods attempt to learn a centralized action-value function $Q_{tot}$ that represents the team's overall performance while maintaining individual agent-specific action-value functions $Q_i$ for decentralized execution. The key difference between these methods is how they combine the individual Q-values into the team Q-value.

```mermaid
flowchart TD
    subgraph "Value Decomposition Framework"
        A["Individual Agent Q-Values (Qi)"] --> B["Mixing Function"]
        B --> C["Team Q-Value (Qtot)"]
        D["State Information"] -.-> B
    end
    
    subgraph "VDN Approach"
        A1["Q1"] --> B1["Simple Sum"]
        A2["Q2"] --> B1
        A3["Qn"] --> B1
        B1 --> C1["Qtot = ∑Qi"]
    end
    
    subgraph "QMIX Approach"
        A4["Q1"] --> B2["Monotonic Mixing Network"]
        A5["Q2"] --> B2
        A6["Qn"] --> B2
        D2["State Input"] --> B2
        B2 --> C2["Qtot = fmix(Q1,...,Qn, state)"]
    end
```

Sources: [policy/vdn.py:7-176](), [policy/qmix.py:7-175]()

## Key Characteristics

| Method | Mixing Function | State Conditioned | Monotonicity Constraint | Implementation |
|--------|----------------|-------------------|-------------------------|----------------|
| VDN    | Simple Summation | No | Naturally Enforced | [policy/vdn.py]() |
| QMIX   | Neural Network | Yes | Explicitly Enforced | [policy/qmix.py]() |

Sources: [policy/vdn.py:93-94](), [policy/qmix.py:93-94]()

## Network Architecture

Both VDN and QMIX use a similar underlying network architecture for individual agents, with the main difference being in how they combine the individual Q-values.

```mermaid
flowchart TD
    subgraph "Agent Network (RNN)"
        A1["Agent Observations"] --> B1["RNN Network"]
        C1["Last Action (optional)"] --> B1
        D1["Agent ID (optional)"] --> B1
        B1 --> E1["Agent Q-Values"]
    end
    
    subgraph "VDN Mixing Network"
        F1["Agent Q-Values"] --> G1["Simple Summation"]
        G1 --> H1["Team Q-Value"]
    end
    
    subgraph "QMIX Mixing Network"
        F2["Agent Q-Values"] --> G2["Hypernetwork-based Mixing"]
        I2["Global State"] --> G2
        G2 --> H2["Team Q-Value"]
    end
```

Sources: [policy/vdn.py:21-24](), [policy/qmix.py:21-24]()

## Implementation Details

### Common Implementation Features

Both VDN and QMIX implementations share several common features:

1. **Network Components**:
   - Individual agent networks (RNN-based)
   - Target networks for stable learning
   - Mixing networks (VDNNet or QMixNet)

2. **Input Processing**:
   - Optional inclusion of last action 
   - Optional inclusion of agent ID for parameter sharing
   - Batched processing for efficient training

3. **Learning Process**:
   - Experience batch processing
   - Target Q-value computation
   - TD-error minimization
   - Target network updates

Sources: [policy/vdn.py:8-59](), [policy/qmix.py:8-56]()

### VDN Implementation

VDN (Value Decomposition Network) implements a simple approach where the team Q-value is just the sum of individual agent Q-values:

$Q_{tot} = \sum_{i=1}^{n} Q_i$

Key implementation details:
- Uses `VDNNet` which simply sums individual agent Q-values
- No state information required for mixing
- Naturally enforces monotonicity constraint

```mermaid
sequenceDiagram
    participant VDN as "VDN Class"
    participant RNN as "Agent RNN"
    participant VDNNet as "VDN Mixing Network"
    
    VDN->>RNN: Process agent observations
    RNN-->>VDN: Return individual Q-values
    VDN->>VDNNet: Forward individual Q-values
    VDNNet-->>VDN: Return summed Q-value
    VDN->>VDN: Calculate TD error
    VDN->>VDN: Update networks
```

The key method is `learn()` which:
1. Processes batches of experience
2. Gets Q-values from the RNN networks
3. Uses the `eval_vdn_net` to sum the individual Q-values
4. Calculates target Q-values and TD error
5. Updates the networks

Sources: [policy/vdn.py:60-112](), [policy/vdn.py:93-94]()

### QMIX Implementation

QMIX extends VDN by using a state-dependent mixing network that ensures monotonicity:

$\frac{\partial Q_{tot}}{\partial Q_i} \geq 0$

Key implementation details:
- Uses `QMixNet` which takes state information as input
- Ensures monotonic relationship between individual and team Q-values
- Allows more complex value function representation than VDN

```mermaid
sequenceDiagram
    participant QMIX as "QMIX Class"
    participant RNN as "Agent RNN"
    participant QMixNet as "QMIX Mixing Network"
    
    QMIX->>RNN: Process agent observations
    RNN-->>QMIX: Return individual Q-values
    QMIX->>QMixNet: Forward individual Q-values and state
    QMixNet-->>QMIX: Return mixed Q-value
    QMIX->>QMIX: Calculate TD error
    QMIX->>QMIX: Update networks
```

The key difference from VDN is in lines 93-94 of [policy/qmix.py]():
```
q_total_eval = self.eval_qmix_net(q_evals, s)
q_total_target = self.target_qmix_net(q_targets, s_next)
```

Note how the state `s` is passed to the mixing network, unlike in VDN.

Sources: [policy/qmix.py:58-110](), [policy/qmix.py:93-94]()

## Training Process

The training process for both VDN and QMIX follows a similar pattern:

```mermaid
flowchart TD
    A["Collect Experience"] --> B["Sample Batches"]
    B --> C["Process Batch & Initialize Hidden States"]
    C --> D["Compute Individual Agent Q-Values"]
    D --> E["Mix Q-Values (Sum or Network)"]
    E --> F["Compute Target Values"]
    F --> G["Calculate TD Error"]
    G --> H["Update Networks"]
    H --> I["Update Target Networks (Periodically)"]
    I --> A
```

The training algorithm uses standard Q-learning with experience replay and target networks:

1. Initialize agent networks and mixing networks
2. For each training step:
   - Sample batched episodes from the replay buffer
   - Compute agent Q-values using the RNN networks
   - Compute team Q-values using the mixing network
   - Calculate targets using the target networks
   - Compute TD error and update the networks
   - Periodically update target networks

Sources: [policy/vdn.py:60-112](), [policy/qmix.py:58-110]()

## Get Q-Values Implementation

Both algorithms use a similar approach to extract Q-values from agent observations:

```mermaid
flowchart LR
    A["Batch of Episodes"] --> B["_get_inputs()"]
    B --> C["Process Observations"]
    C --> D["Add Last Action (Optional)"]
    D --> E["Add Agent ID (Optional)"]
    E --> F["Reshape Inputs"]
    F --> G["RNN Forward Pass"]
    G --> H["Reshape Q-Values"]
    H --> I["Return Q-Values"]
```

Key methods involved:
- `get_q_values()`: Processes observations for each timestep in the episode
- `_get_inputs()`: Prepares inputs for the RNN by adding optional features
- RNN forward pass: Computes Q-values from processed inputs

Sources: [policy/vdn.py:114-164](), [policy/qmix.py:112-162]()

## Practical Usage Notes

When using these value decomposition methods:

1. **Choosing between methods**:
   - VDN is simpler and may be easier to train
   - QMIX is more expressive and can represent a broader class of value functions
   - QMIX typically performs better in complex coordination tasks

2. **Configuration**:
   - Both methods can be selected via the `--alg` parameter:
     - Use `--alg vdn` for VDN
     - Use `--alg qmix` for QMIX (default)

3. **Implementation considerations**:
   - Both methods support parameter sharing across agents
   - Both methods use experience replay for stable learning
   - QMIX requires global state information, VDN does not

Sources: [policy/vdn.py:7-176](), [policy/qmix.py:7-175]()

---

# Page: QTRAN Algorithms

# QTRAN Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy/__pycache__/qtran_alt.cpython-37.pyc](policy/__pycache__/qtran_alt.cpython-37.pyc)
- [policy/__pycache__/qtran_base.cpython-37.pyc](policy/__pycache__/qtran_base.cpython-37.pyc)
- [policy/qtran_alt.py](policy/qtran_alt.py)
- [policy/qtran_base.py](policy/qtran_base.py)

</details>



## Purpose and Scope

This document details the QTRAN algorithms implemented in the MARL-Algorithms repository. QTRAN (Q-value TRANsformation) is a value-based factorization method that addresses the limitations of monotonicity constraints in other algorithms like VDN and QMIX (covered in [Value Decomposition Methods](#5.1)). This page explains both variants implemented in the codebase: QTRAN-base and QTRAN-alt, including their architecture, components, and how they differ.

## Overview of QTRAN

QTRAN is designed to factorize the joint action-value function without assuming monotonicity or additivity. This enables learning optimal value functions in scenarios where algorithms like VDN and QMIX would fail due to their structural constraints.

```mermaid
graph TD
    subgraph "QTRAN Algorithm Structure"
        A["Individual Agent Networks"]
        B["Joint Action-Value Network"]
        C["State-Value Network"]
        
        A -->|"Local Q-values"| D["Factorized Decision Making"]
        B -->|"Joint Q-values"| E["Loss Calculation"]
        C -->|"State Values"| E
        
        E -->|"Updates"| A
        E -->|"Updates"| B
        E -->|"Updates"| C
        
        F["QTRAN-base"] --> B
        G["QTRAN-alt"] --> B
    end
```

Sources: [policy/qtran_base.py](). [policy/qtran_alt.py]().

### Key Principles

QTRAN employs three key networks:

1. **Individual Agent Networks**: RNN-based networks that produce local Q-values for each agent
2. **Joint Action-Value Network**: Estimates the true joint action-value function
3. **State-Value Network**: Computes the state-value function

The algorithm uses three loss components to ensure the factorized representation leads to the optimal joint policy:

- **TD Loss (L_td)**: Standard temporal difference loss for learning the joint Q-function
- **Opt Loss (L_opt)**: Ensures consistency between the sum of individual optimal Q-values and the joint Q-value
- **Non-opt Loss (L_nopt)**: Enforces constraints on non-optimal actions

Sources: [policy/qtran_base.py:144-147](). [policy/qtran_alt.py:170-172]().

## Implementation Architecture

The repository includes two QTRAN variants:

```mermaid
classDiagram
    class QtranBase {
        +eval_rnn
        +target_rnn
        +eval_joint_q
        +target_joint_q
        +v
        +learn()
        +get_qtran()
        +_get_individual_q()
    }
    
    class QtranAlt {
        +eval_rnn
        +target_rnn
        +eval_joint_q
        +target_joint_q
        +v
        +learn()
        +get_qtran()
        +_get_individual_q()
    }
    
    class RNN {
        +forward()
    }
    
    class QtranQBase {
        +forward()
    }
    
    class QtranQAlt {
        +forward()
    }
    
    class QtranV {
        +forward()
    }
    
    QtranBase --> RNN : "uses"
    QtranBase --> QtranQBase : "uses"
    QtranBase --> QtranV : "uses"
    
    QtranAlt --> RNN : "uses"
    QtranAlt --> QtranQAlt : "uses"
    QtranAlt --> QtranV : "uses"
```

Sources: [policy/qtran_base.py:25-31](). [policy/qtran_alt.py:23-28]().

### Network Components

Both QTRAN variants utilize:

1. **Individual Networks (RNN)**: Process local observations to produce individual Q-values
   - Inputs: Agent observations, last actions (optional), agent IDs (if network reuse enabled)
   - Outputs: Local Q-values for each action

2. **Joint Q-Networks**: Estimate the joint action-value function
   - Inputs: Global state, hidden states from RNNs, joint actions
   - Outputs: Joint Q-value

3. **Value Network**: Estimates the state value
   - Inputs: Global state, hidden states from RNNs
   - Outputs: State value

Sources: [policy/qtran_base.py:23-31](). [policy/qtran_alt.py:23-28]().

## QTRAN-base Algorithm

QTRAN-base implements the original QTRAN approach with the following characteristics:

```mermaid
flowchart TD
    subgraph "QTRAN-base Training Flow"
        A["Process Batch Data"]
        B["Get Individual Q-values"]
        C["Calculate Local Optimal Actions"]
        D["Compute Joint Q-values"]
        E["Compute State Values"]
        F["Calculate TD Loss"]
        G["Calculate Opt Loss"]
        H["Calculate Non-opt Loss"]
        I["Update Networks"]
        
        A --> B
        B --> C
        B --> D
        A --> E
        C --> D
        D --> F
        E --> F
        E --> G
        C --> G
        B --> G
        B --> H
        D --> H
        E --> H
        F --> I
        G --> I
        H --> I
    end
```

Sources: [policy/qtran_base.py:71-154]().

### Key Functions

- **get_qtran**: Calculates the joint Q-values and state values
  ```python
  # Returns joint Q-values and state values for given states and actions
  def get_qtran(self, batch, hidden_evals, hidden_targets, local_opt_actions, hat=False):
      # ...
      return q_evals, q_targets, v
  ```

- **Loss Calculation**:
  - **L_td**: `joint_q_evals - (r + gamma * joint_q_targets)`
  - **L_opt**: `(q_sum_opt - joint_q_hat_opt + v)²`
  - **L_nopt**: `max(0, q_sum_nopt - joint_q_evals + v)²`

Sources: [policy/qtran_base.py:111-142](). [policy/qtran_base.py:218-247]().

### Implementation Details

In QTRAN-base:
- The joint Q-function produces a single scalar output for the entire team
- L_nopt is clamped to be at most 0 (using `nopt_error.clamp(max=0)`)
- The sum of individual Q-values is calculated directly

Sources: [policy/qtran_base.py:133-142]().

## QTRAN-alt Algorithm

QTRAN-alt provides an alternative formulation that is computationally more efficient and potentially more stable.

```mermaid
flowchart TD
    subgraph "QTRAN-alt Training Flow"
        A["Process Batch Data"]
        B["Get Individual Q-values"]
        C["Calculate Local Optimal Actions"]
        D["Compute Joint Q-values"]
        E["Compute State Values"]
        F["Calculate TD Loss"]
        G["Calculate Opt Loss"]
        H["Calculate Non-opt Loss with Agent-wise Constraints"]
        I["Update Networks"]
        
        A --> B
        B --> C
        B --> D
        A --> E
        C --> D
        D --> F
        E --> F
        E --> G
        C --> G
        B --> G
        B --> H
        D --> H
        E --> H
        F --> I
        G --> I
        H --> I
    end
```

Sources: [policy/qtran_alt.py:68-177]().

### Key Differences from QTRAN-base

1. **Network Architecture**:
   - Uses `QtranQAlt` instead of `QtranQBase`
   - Joint Q-function produces Q-values for each agent (not just a single team value)

2. **Loss Calculation**:
   - **L_nopt**: Implements a counterfactual approach that considers other agents' actions
   - Calculates constraints per-agent rather than for the entire team

3. **Implementation**:
   - Handles dimensional operations differently (more reshaping and expansion)
   - Creates counterfactual joint action representations

Sources: [policy/qtran_alt.py:134-167]().

### Counterfactual Reasoning

QTRAN-alt employs counterfactual reasoning by:
1. Computing the sum of Q-values from each agent's perspective
2. Calculating the sum of other agents' Q-values for their chosen actions
3. Combining these with the current agent's Q-values for all possible actions

This allows for a more nuanced constraint on the joint Q-function.

Sources: [policy/qtran_alt.py:146-158]().

## Training Process

Both QTRAN variants follow a similar training process:

1. Process batch data into tensors
2. Calculate individual Q-values for each agent using RNNs
3. Determine locally optimal actions
4. Compute joint Q-values and state values
5. Calculate TD, opt, and non-opt losses
6. Combine losses with weighting parameters (`lambda_opt` and `lambda_nopt`)
7. Update networks via backpropagation
8. Periodically update target networks

The total loss is calculated as:
```
loss = l_td + args.lambda_opt * l_opt + args.lambda_nopt * l_nopt
```

Sources: [policy/qtran_base.py:145-150](). [policy/qtran_alt.py:170-176]().

## Network Update Mechanism

```mermaid
sequenceDiagram
    participant Learn as "learn()"
    participant IndividualQ as "_get_individual_q()"
    participant QTRAN as "get_qtran()"
    participant Loss as "Loss Calculation"
    participant Optimizer as "optimizer"
    participant Target as "Target Networks"
    
    Learn->>IndividualQ: Get individual Q-values
    IndividualQ-->>Learn: Return Q-values and hidden states
    Learn->>QTRAN: Calculate joint Q and V values
    QTRAN-->>Learn: Return joint Q and V
    Learn->>Loss: Calculate l_td, l_opt, l_nopt
    Loss-->>Learn: Return combined loss
    Learn->>Optimizer: zero_grad(), backward(), step()
    
    alt Update Cycle
        Learn->>Target: Update target networks
    end
```

Sources: [policy/qtran_base.py:147-154](). [policy/qtran_alt.py:173-180]().

## Usage and Configuration

To use QTRAN algorithms in this codebase:

1. Select the algorithm using the `--alg` argument:
   - `qtran_base` for QTRAN-base
   - `qtran_alt` for QTRAN-alt

2. Configure hyperparameters:
   - `lambda_opt`: Weight for the opt loss component
   - `lambda_nopt`: Weight for the non-opt loss component

3. Other relevant parameters:
   - `rnn_hidden_dim`: Hidden dimension for the RNN networks
   - `target_update_cycle`: Frequency of target network updates
   - `lr`: Learning rate

Sources: [policy/qtran_base.py:62-64](). [policy/qtran_alt.py:59-61]().

## Comparison Table

| Feature | QTRAN-base | QTRAN-alt |
|---------|------------|-----------|
| Joint Q-Network | `QtranQBase` | `QtranQAlt` |
| Q-Output Structure | Single team Q-value | Per-agent Q-values |
| Non-opt Loss | Clamped team constraint | Counterfactual agent-wise constraints |
| Computational Cost | Lower | Higher |
| State Processing | Direct | Expanded with agent IDs |
| Action Selection | Decentralized | Decentralized |

Sources: [policy/qtran_base.py](). [policy/qtran_alt.py]().

## Summary

QTRAN algorithms provide a way to overcome the limitations of monotonic value factorization methods like VDN and QMIX, allowing for more flexible joint action-value function representation. The codebase implements two variants:

1. **QTRAN-base**: The original formulation with simpler constraints
2. **QTRAN-alt**: An alternative formulation with improved counterfactual reasoning

Both variants share the core idea of transforming the joint action-value function to enable factorization while preserving optimality. The key difference lies in how they implement the non-optimality constraints and structure their joint Q-networks.

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/coma/8m/critic_params.pkl](model/coma/8m/critic_params.pkl)
- [model/coma/8m/rnn_params.pkl](model/coma/8m/rnn_params.pkl)
- [policy/__pycache__/coma.cpython-36.pyc](policy/__pycache__/coma.cpython-36.pyc)
- [policy/coma.py](policy/coma.py)

</details>



This page documents the policy gradient methods implemented in the MARL-Algorithms repository. Policy gradient methods work by directly optimizing policy parameters to maximize expected returns, unlike value-based methods which learn value functions and derive policies from them. In this implementation, the focus is on COMA (Counterfactual Multi-Agent Policy Gradients) and its variants.

For information about value decomposition methods like VDN and QMIX, see [Value Decomposition Methods](#5.1). For QTRAN algorithms, see [QTRAN Algorithms](#5.2).

## 1. COMA Overview

COMA (Counterfactual Multi-Agent Policy Gradients) is a policy gradient algorithm designed specifically for multi-agent settings. It addresses the credit assignment problem by using a centralized critic to compute a counterfactual baseline. This baseline helps determine the contribution of each agent's action to the team's success.

Key features of COMA:
- Actor-critic architecture with decentralized actors and a centralized critic
- Counterfactual advantage function to address multi-agent credit assignment
- Compatible with different actor network structures (RNN, CommNet, G2ANet)

```mermaid
flowchart TD
    subgraph "COMA Architecture"
        A["Agent Observations"] --> B["Decentralized Actors"]
        B --> C["Actions"]
        
        D["Global State"] --> E["Centralized Critic"]
        A --> E
        C --> E
        
        E --> F["Q-Values"]
        F --> G["Advantages"]
        G --> H["Policy Update"]
        H --> B
    end
```

Sources: [policy/coma.py:10-307]()

## 2. COMA Implementation

The COMA implementation consists of several key components that work together to implement the algorithm. The main class is `COMA` defined in `policy/coma.py`.

### 2.1 Architecture Components

```mermaid
classDiagram
    class COMA {
        -eval_rnn
        -eval_critic
        -target_critic
        +__init__(args)
        +learn(batch, max_episode_len, train_step, epsilon)
        +_train_critic(batch, max_episode_len, train_step)
        +_get_action_prob(batch, max_episode_len, epsilon)
        +_get_q_values(batch, max_episode_len)
        +save_model(train_step)
    }
    
    class RNN {
        +forward(inputs, hidden_state)
    }
    
    class CommNet {
        +forward(inputs, hidden_state)
    }
    
    class G2ANet {
        +forward(inputs, hidden_state)
    }
    
    class ComaCritic {
        +forward(inputs)
    }
    
    COMA --> RNN : "uses for basic COMA"
    COMA --> CommNet : "uses for COMA+commnet"
    COMA --> G2ANet : "uses for COMA+g2anet"
    COMA --> ComaCritic : "uses for centralized critic"
```

Sources: [policy/coma.py:10-42]()

### 2.2 Actor Network

The actor network in COMA takes observations as input and outputs action probabilities. Depending on the configuration, the actor can be one of:

1. **Basic RNN**: Standard recurrent neural network for basic COMA
2. **CommNet**: Communication network for COMA+commnet
3. **G2ANet**: Graph attention network for COMA+g2anet

The actor network is selected during initialization based on the `args.alg` parameter:

```
if self.args.alg == 'coma':
    self.eval_rnn = RNN(actor_input_shape, args)
elif self.args.alg == 'coma+commnet':
    self.eval_rnn = CommNet(actor_input_shape, args)
elif self.args.alg == 'coma+g2anet':
    self.eval_rnn = G2ANet(actor_input_shape, args)
```

The inputs to the actor network include:
- Agent observations
- Last actions (optional, if `args.last_action` is True)
- Agent IDs (optional, if `args.reuse_network` is True)

Sources: [policy/coma.py:26-37](), [policy/coma.py:209-230]()

### 2.3 Critic Network

The COMA critic is a centralized value function that evaluates the actions of all agents. It computes Q-values that are used to derive advantages for policy updates. The critic takes as input:

- Global state
- Agent observations
- Agent IDs
- Current actions of all agents
- Previous actions of all agents

The input shape is calculated in the `_get_critic_input_shape` method:

```mermaid
flowchart LR
    subgraph "Critic Input Components"
        A["Global State"] --> F["Critic Input"]
        B["Agent Observations"] --> F
        C["Agent IDs"] --> F
        D["Current Actions of All Agents"] --> F
        E["Previous Actions of All Agents"] --> F
    end
```

Sources: [policy/coma.py:40-41](), [policy/coma.py:76-86]()

### 2.4 Learning Process

The COMA learning process follows these steps:

```mermaid
sequenceDiagram
    participant A as "COMA.learn()"
    participant C as "_train_critic()"
    participant P as "_get_action_prob()"
    participant U as "Actor Update"
    
    Note over A: Process batch of experience
    A->>C: Train critic & get Q-values
    C-->>A: Return Q-values
    A->>P: Get action probabilities
    P-->>A: Return probabilities
    
    Note over A: Calculate advantages
    A->>A: Q-taken = gather selected actions' Q-values
    A->>A: Calculate baseline (expected Q under current policy)
    A->>A: Advantage = Q-taken - baseline
    
    A->>U: Update actor using policy gradient
    Note over U: loss = -(advantage * log_probability)
```

The learning process involves:

1. **Training the critic**: The critic is trained to predict Q-values using TD(λ) targets.
2. **Calculating advantages**: The advantage is calculated as the difference between the Q-value of the taken action and a counterfactual baseline (the expected Q-value under the current policy).
3. **Updating the actor**: The actor is updated using policy gradient with the calculated advantages.

Sources: [policy/coma.py:88-125](), [policy/coma.py:267-300]()

## 3. COMA Variants

The implementation supports three variants of COMA, which differ primarily in the actor network architecture.

### 3.1 Basic COMA

The basic COMA uses a standard RNN for the actor network. Each agent makes decisions based on its own observations without explicit communication with other agents.

### 3.2 COMA+CommNet

COMA+CommNet enhances COMA by using a CommNet architecture for the actor network. CommNet enables communication between agents by sharing hidden states, allowing for more coordinated behavior.

### 3.3 COMA+G2ANet

COMA+G2ANet uses a Graph Attention Network (G2ANet) for the actor network. G2ANet applies an attention mechanism to the communication between agents, allowing agents to selectively focus on information from other agents that is most relevant to their decision-making.

```mermaid
flowchart TD
    subgraph "COMA Variants"
        A["COMA"] --> B["Basic COMA"]
        A --> C["COMA+CommNet"]
        A --> D["COMA+G2ANet"]
        
        B --> E["RNN Actor"]
        C --> F["CommNet Actor"]
        D --> G["G2ANet Actor"]
        
        E --> H["No Communication"]
        F --> I["Broadcast Communication"]
        G --> J["Attention-based Communication"]
    end
```

Sources: [policy/coma.py:26-37]()

## 4. Implementation Details

### 4.1 Action Selection

Action selection in COMA uses a softmax policy. The action probabilities are calculated by:

1. Getting actor network outputs
2. Applying softmax to convert outputs to probabilities
3. Applying epsilon-greedy exploration
4. Masking unavailable actions

The relevant method is `_get_action_prob`:

```python
# Get network outputs
outputs, self.eval_hidden = self.eval_rnn(inputs, self.eval_hidden)
outputs = outputs.view(episode_num, self.n_agents, -1)
# Apply softmax
prob = torch.nn.functional.softmax(outputs, dim=-1)
# Apply epsilon-greedy
action_prob = ((1 - epsilon) * action_prob + torch.ones_like(action_prob) * epsilon / action_num)
# Mask unavailable actions
action_prob[avail_actions == 0] = 0.0
```

Sources: [policy/coma.py:232-261]()

### 4.2 Advantage Calculation

COMA uses a counterfactual advantage function to address the credit assignment problem. The advantage is calculated as:

```
advantage = q_taken - baseline
```

where:
- `q_taken` is the Q-value of the action actually taken
- `baseline` is the expected Q-value under the current policy: `(q_values * action_prob).sum(dim=3)`

This counterfactual baseline helps determine the contribution of each agent's action to the team's success.

Sources: [policy/coma.py:111-113]()

### 4.3 Policy Update

The policy is updated using the policy gradient theorem. The loss function is:

```
loss = - ((advantage * log_pi_taken) * mask).sum() / mask.sum()
```

where:
- `advantage` is the counterfactual advantage
- `log_pi_taken` is the log probability of the action taken
- `mask` is used to ignore padded experiences

Sources: [policy/coma.py:114-118]()

### 4.4 Optimizers and Hyperparameters

The implementation uses RMSprop optimizers for both the actor and critic networks. Key hyperparameters include:

| Parameter | Description |
|-----------|-------------|
| `lr_actor` | Learning rate for the actor network |
| `lr_critic` | Learning rate for the critic network |
| `grad_norm_clip` | Gradient norm clipping value |
| `target_update_cycle` | Frequency of target network updates |
| `rnn_hidden_dim` | Dimension of the RNN hidden state |
| `epsilon` | Exploration parameter for epsilon-greedy |

Sources: [policy/coma.py:67-70](), [policy/coma.py:295-299]()

### 4.5 Model Saving

The trained model can be saved using the `save_model` method. The actor and critic networks are saved separately:

```python
torch.save(self.eval_critic.state_dict(), self.model_dir + '/' + num + '_critic_params.pkl')
torch.save(self.eval_rnn.state_dict(),  self.model_dir + '/' + num + '_rnn_params.pkl')
```

Sources: [policy/coma.py:302-307]()

---

# Page: MAVEN

# MAVEN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [network/__pycache__/maven_net.cpython-37.pyc](network/__pycache__/maven_net.cpython-37.pyc)
- [network/maven_net.py](network/maven_net.py)
- [policy/__pycache__/maven.cpython-37.pyc](policy/__pycache__/maven.cpython-37.pyc)
- [policy/maven.py](policy/maven.py)

</details>



## Purpose and Overview

This document provides a detailed explanation of MAVEN (Multi-Agent Variational Exploration), a hierarchical reinforcement learning algorithm implemented in the MARL-Algorithms repository. MAVEN addresses the challenge of efficient exploration in cooperative multi-agent settings by introducing a latent space that conditions the policies of all agents.

MAVEN leverages hierarchical control where a latent variable z is shared across agents, enabling coordinated exploration while maintaining decentralized execution. The algorithm integrates elements from both QMIX (see [Value Decomposition Methods](#5.1)) and variational information maximization.

## Core Concepts

MAVEN introduces several key innovations to multi-agent reinforcement learning:

1. **Shared Latent Space**: A latent variable z that conditions the policies of all agents
2. **Hierarchical Control**: A high-level policy selects z for an episode, while low-level policies execute actions
3. **Mutual Information Objective**: Encourages diversity in exploration by maximizing mutual information between z and trajectories
4. **Integration with QMIX**: Uses QMIX's value function factorization for decentralized execution

```mermaid
flowchart TB
    subgraph "MAVEN Framework"
        A["Hierarchical Policy (z_policy)"] -->|"Outputs z"| B["Agent Policies (eval_rnn)"]
        B -->|"Generate actions"| C["Environment"]
        C -->|"State, rewards"| D["Experience Buffer"]
        D -->|"Batched experiences"| E["MAVEN Training"]
        E -->|"Update"| A
        E -->|"Update"| B
        E -->|"Update"| F["Mutual Information Network (mi_net)"]
        E -->|"Update"| G["QMIX Network (eval_qmix_net)"]
    end
```

Sources: [policy/maven.py:9-72](), [network/maven_net.py:7-18]()

## Network Architecture

MAVEN consists of four primary neural network components:

### 1. Hierarchical Policy (z_policy)

This component selects the latent variable z at the beginning of each episode, which will condition the behavior of all agents throughout the episode.

```python
# From network/maven_net.py
class HierarchicalPolicy(nn.Module):
    def __init__(self, args):
        self.fc_1 = nn.Linear(args.state_shape, 128)
        self.fc_2 = nn.Linear(128, args.noise_dim)
    
    def forward(self, state):
        # Outputs probability distribution over z values
```

### 2. Bootstrapped RNN (eval_rnn/target_rnn)

This network takes the observation, previous action, and latent variable z to output action Q-values for each agent. It uses a GRU cell for temporal processing and hypernetworks to condition on z.

```python
# From network/maven_net.py
class BootstrappedRNN(nn.Module):
    def __init__(self, input_shape, args):
        self.fc = nn.Linear(input_shape, args.rnn_hidden_dim)
        self.rnn = nn.GRUCell(args.rnn_hidden_dim, args.rnn_hidden_dim)
        self.hyper_w = nn.Linear(args.noise_dim + args.n_agents, args.rnn_hidden_dim * args.n_actions)
        self.hyper_b = nn.Linear(args.noise_dim + args.n_agents, args.n_actions)
```

### 3. QMIX Network (eval_qmix_net/target_qmix_net)

Implements QMIX's value function factorization to enable centralized training with decentralized execution.

### 4. Variational Distribution Network (mi_net)

This network approximates the variational distribution q(z|τ) used in the mutual information objective.

```python
# From network/maven_net.py
class VarDistribution(nn.Module):
    def __init__(self, args):
        self.GRU = nn.GRU(args.n_agents * args.n_actions + args.state_shape, 64)
        self.fc_1 = nn.Linear(64, 32)
        self.fc_2 = nn.Linear(32, args.noise_dim)
```

```mermaid
flowchart LR
    subgraph "MAVEN Networks"
        A["HierarchicalPolicy"] -->|"select"| Z["Latent variable z"]
        Z -->|"conditions"| B["BootstrappedRNN"]
        B -->|"agent Q-values"| D["QMixNet"]
        
        subgraph "Observation Path"
            obs["Observation"] -->|"input"| B
            prev_action["Previous Action"] -->|"input"| B
            agent_id["Agent ID"] -->|"input"| B
        end
        
        subgraph "MI Calculation"
            traj["Trajectory information"] -->|"input"| E["VarDistribution (mi_net)"]
            Z --->|"true z"| MI["MI Loss"]
            E -->|"predicted z"| MI
        end
    end
```

Sources: [network/maven_net.py:7-66](), [policy/maven.py:24-33]()

## Initialization and Setup

The MAVEN class initializes all the required networks and sets up the training process:

```python
# Initialization in MAVEN
def __init__(self, args):
    # Network components
    self.z_policy = HierarchicalPolicy(args)  # choose z
    self.eval_rnn = BootstrappedRNN(input_shape, args)  # choose action for each agent
    self.target_rnn = BootstrappedRNN(input_shape, args)
    self.eval_qmix_net = QMixNet(args)  # mix the q value
    self.target_qmix_net = QMixNet(args)
    self.mi_net = VarDistribution(args)  # get q(z|sigma(tau))
```

Key parameters include:
- `noise_dim`: Dimension of the latent variable z
- `rnn_hidden_dim`: Hidden dimension of the RNN
- `lambda_mi`: Weight for the mutual information loss
- `lambda_ql`: Weight for the Q-learning loss
- `entropy_coefficient`: Weight for the entropy bonus

Sources: [policy/maven.py:10-72]()

## Training Process

The training process in MAVEN involves minimizing a combination of three losses:

### 1. Q-Learning Loss (QL Loss)

This is similar to the standard QMIX loss, minimizing the temporal difference error between current Q-values and target Q-values:

```python
# Q-Learning Loss calculation
q_total_eval = self.eval_qmix_net(q_evals, s)
q_total_target = self.target_qmix_net(q_targets, s_next)
targets = r + self.args.gamma * q_total_target * (1 - terminated)
td_error = (q_total_eval - targets.detach())
ql_loss = (masked_td_error ** 2).sum() / mask.sum()
```

### 2. Mutual Information Loss (MI Loss)

This loss maximizes the mutual information between the latent variable z and the trajectories, encouraging diverse exploration:

```python
# MI Loss calculation
mi_prob = self.mi_net(inputs)  # predicts z from trajectory
mi_loss = f.cross_entropy(mi_prob, class_z)
```

### 3. Reinforcement Learning Loss (RL Loss)

This loss trains the hierarchical policy to select z values that maximize returns:

```python
# RL Loss calculation
z_prob = self.z_policy(s[:, 0, :])
z_returns = r.sum(dim=1)
rl_loss = - (z_prob_taken * (z_returns + self.args.entropy_coefficient * entropy)).mean()
```

The combined loss is then used to update all networks:

```python
# Combined loss (note: in the code, RL loss appears to be commented out)
loss = self.args.lambda_mi * mi_loss + self.args.lambda_ql * ql_loss
```

```mermaid
sequenceDiagram
    participant EP as "Episode Generation"
    participant ZP as "z_policy (Hierarchical)"
    participant RNN as "eval_rnn (Agent Policy)"
    participant QMix as "eval_qmix_net"
    participant MI as "mi_net (MI Network)"
    
    EP->>ZP: State at episode start
    ZP->>EP: Latent variable z
    loop Each timestep
        EP->>RNN: Observations, z
        RNN->>EP: Actions
        EP->>EP: Execute actions, observe rewards
    end
    EP->>+MI: Trajectory data
    MI->>-EP: MI Loss
    EP->>+QMix: Agent Q-values, states
    QMix->>-EP: QL Loss
    EP->>ZP: Update based on returns
```

Sources: [policy/maven.py:74-171]()

## Action Selection and Execution

During execution, MAVEN follows these steps:

1. The hierarchical policy (`z_policy`) selects a latent variable z at the beginning of each episode
2. This z is provided to all agents' policies (`eval_rnn`)
3. Each agent selects actions based on their local observations and the shared z
4. The `get_q_values` method processes batches of experiences to compute Q-values

### Key Methods

1. **`learn(batch, max_episode_len, train_step)`**: The main training method that processes a batch of experiences and updates all networks.

2. **`get_q_values(batch, max_episode_len)`**: Computes Q-values for each agent across a batch of episodes.

3. **`_get_inputs(batch, transition_idx)`**: Processes observations and actions into inputs for the RNN.

4. **`init_hidden(episode_num)`**: Initializes hidden states for both eval and target RNNs.

Sources: [policy/maven.py:74-229]()

## Integration with MARL Framework

MAVEN integrates with the overall MARL framework as follows:

```mermaid
flowchart TB
    subgraph "MARL Framework Integration"
        M["main.py"] -->|"creates"| R["Runner"]
        R -->|"creates"| MA["MAVEN Agent"]
        R -->|"creates"| RW["RolloutWorker"]
        
        RW -->|"generates episodes"| E["StarCraft2Env"]
        RW -->|"get actions"| MA
        
        subgraph "MAVEN Components"
            direction TB
            MA -->|"contains"| ZP["z_policy (HierarchicalPolicy)"]
            MA -->|"contains"| RNN["eval_rnn (BootstrappedRNN)"]
            MA -->|"contains"| QM["eval_qmix_net (QMixNet)"]
            MA -->|"contains"| MIN["mi_net (VarDistribution)"]
        end
        
        MA -->|"learn from"| RB["ReplayBuffer"]
        RW -->|"stores experience"| RB
    end
```

Sources: [policy/maven.py:9-72]()

## Key Parameters and Configuration

To use MAVEN effectively, several parameters need to be configured:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `noise_dim` | Dimension of the latent variable z | Varies |
| `lambda_mi` | Weight for the mutual information loss | Set in args |
| `lambda_ql` | Weight for the Q-learning loss | Set in args |
| `entropy_coefficient` | Weight for the entropy bonus in RL loss | Set in args |
| `rnn_hidden_dim` | Dimension of the RNN hidden state | Set in args |
| `target_update_cycle` | Frequency of target network updates | Set in args |

Sources: [policy/maven.py:157-158](), [policy/maven.py:168-170]()

## Summary

MAVEN enhances multi-agent exploration through a hierarchical structure with a shared latent space. By conditioning all agents on the same latent variable, it enables coordinated exploration while maintaining the benefits of QMIX's value function factorization. The mutual information objective ensures diverse exploration behaviors, addressing a key challenge in cooperative multi-agent reinforcement learning.

---

# Page: Communication Networks

# Communication Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



This page documents the communication-based multi-agent reinforcement learning algorithms implemented in the repository: CommNet and G2ANet. These algorithms enable agents to share information with each other, enhancing coordination in complex cooperative tasks. Unlike value decomposition methods (covered in [Value Decomposition Methods](#5.1)) or policy gradient approaches (covered in [Policy Gradient Methods](#5.3)), communication networks focus on explicit information exchange between agents during the decision-making process.

## Overview of Communication-Based Algorithms

The repository implements two communication network architectures:

1. **CommNet** - A simple communication mechanism that averages hidden states across agents
2. **G2ANet** - A more sophisticated approach using graph attention networks for selective communication

Both algorithms require an external training algorithm (REINFORCE, COMA, or Central-V) to function. This is reflected in how they are named in the codebase, e.g., `reinforce+commnet` or `central_v+g2anet`.

Sources: [README.md:7-10]()

## System Architecture for Communication Networks

The following diagram illustrates how communication networks integrate with the overall system:

```mermaid
graph TD
    subgraph "Training Configuration"
        A["main.py"] -->|"creates"| B["CommAgent"]
        A -->|"creates"| C["CommRolloutWorker"]
        A -->|"configures"| D["Policy (REINFORCE/COMA/Central-V)"]
    end
    
    subgraph "Communication Components"
        B -->|"uses"| E["CommNet/G2ANet"]
        D -->|"integrated with"| E
    end
    
    subgraph "Episode Generation"
        C -->|"gets actions from"| B
        C -->|"interacts with"| F["StarCraft2Env"]
        C -->|"generates"| G["Episodes"]
    end
    
    subgraph "Training Flow"
        G -->|"stored in"| H["ReplayBuffer"]
        H -->|"sampled by"| B
        B -->|"trains"| D
    end
```

Sources: [agent/agent.py:131-151]()

## Communication Agents Implementation

Unlike regular agents, communication-based agents require special handling. The repository implements this through the `CommAgents` class, which differs from the standard `Agents` class.

```mermaid
classDiagram
    class CommAgents {
        +__init__(args)
        +choose_action(weights, avail_actions, epsilon)
        +get_action_weights(obs, last_action)
        +_get_max_episode_len(batch)
        +train(batch, train_step, epsilon)
    }
    
    class PolicyInterface {
        +eval_rnn(inputs, hidden)
        +learn(batch, max_episode_len, train_step, epsilon)
        +save_model(train_step)
    }
    
    CommAgents --> PolicyInterface : uses
```

Key differences from regular agents:
- Uses communication-enabled policy networks
- Has a specialized method `get_action_weights` for processing network outputs
- Only supports policy gradient methods (REINFORCE, COMA, Central-V)

Sources: [agent/agent.py:131-210]()

## CommNet Algorithm

CommNet (Communication Network) enables communication between agents through a simple mechanism of averaging and broadcasting hidden states.

### Architecture

```mermaid
graph TD
    subgraph "For each agent i"
        A["Agent i Observation"] -->|"input"| B["Individual Network"]
        B -->|"produces"| C["Hidden State hi"]
        C -->|"sends to"| D["Communication Module"]
    end
    
    subgraph "Communication"
        D -->|"averages all"| E["c = mean(h1...hn)"]
        E -->|"broadcasts to"| F["All Agents"]
    end
    
    subgraph "Action Selection"
        F -->|"combined with"| G["Individual Hidden State"]
        G -->|"produces"| H["Action Probabilities"]
    end
```

The key operation in CommNet is computing the mean of all agents' hidden states, which serves as a communication vector that is fed back to each agent.

Sources: [README.md:7](), [README.md:19]()

## G2ANet Algorithm

G2ANet (Graph Attention Network) extends CommNet by using attention mechanisms to selectively focus on important information from other agents.

### Architecture

```mermaid
graph TD
    subgraph "For each agent i"
        A["Agent i Observation"] -->|"input"| B["Individual Network"]
        B -->|"produces"| C["Hidden State hi"]
    end
    
    subgraph "Hard Attention Module"
        C -->|"computes importance"| D["Agent-level Selection"]
        D -->|"filters"| E["Selected Agent States"]
    end
    
    subgraph "Soft Attention Module"
        E -->|"computes weights"| F["Information-level Selection"]
        F -->|"produces"| G["Weighted Communication Vector"]
    end
    
    subgraph "Action Selection"
        G -->|"combined with"| H["Individual Hidden State"]
        H -->|"produces"| I["Action Probabilities"]
    end
```

G2ANet employs two attention mechanisms:
1. **Hard Attention** - Determines which agents to communicate with
2. **Soft Attention** - Determines how much weight to give to information from each selected agent

This enables more selective and efficient communication than CommNet's all-to-all averaging approach.

Sources: [README.md:8](), [README.md:21]()

## Integration with Training Algorithms

Communication networks require an external training algorithm. In this repository, three options are available:

| Training Algorithm | Description | Combined Format |
|-------------------|-------------|-----------------|
| REINFORCE | A policy gradient algorithm with simple returns | `reinforce+commnet`, `reinforce+g2anet` |
| Central-V | A centralized value function algorithm | `central_v+commnet`, `central_v+g2anet` |
| COMA | Counterfactual Multi-Agent policy gradients | `coma+commnet`, `coma+g2anet` |

The initialization of the policy is handled in the `CommAgents` class, which determines which training algorithm to use based on the provided arguments:

```python
if alg.find('reinforce') > -1:
    from policy.reinforce import Reinforce
    self.policy = Reinforce(args)
elif alg.find('coma') > -1:
    from policy.coma import COMA
    self.policy = COMA(args)
elif alg.find('central_v') > -1:
    from policy.central_v import CentralV
    self.policy = CentralV(args)
```

Sources: [agent/agent.py:138-146](), [README.md:9-10]()

## Action Selection Process

The action selection process for communication-based agents follows these steps:

```mermaid
sequenceDiagram
    participant MainLoop as "Main Loop"
    participant CommAgent as "CommAgents"
    participant Policy as "Policy Network"
    participant Env as "Environment"
    
    MainLoop->>CommAgent: get_action_weights(obs, last_action)
    CommAgent->>Policy: eval_rnn(inputs, hidden)
    Policy-->>CommAgent: weights, new_hidden
    CommAgent-->>MainLoop: action_weights
    
    MainLoop->>CommAgent: choose_action(weights, avail_actions, epsilon)
    CommAgent->>CommAgent: Apply softmax and epsilon-exploration
    CommAgent-->>MainLoop: selected_action
    
    MainLoop->>Env: step(selected_action)
    Env-->>MainLoop: next_obs, reward, done
```

The `get_action_weights` method processes observations and returns action weights, which are then passed to `choose_action` to select an action using softmax and epsilon-greedy exploration.

Sources: [agent/agent.py:153-186]()

## Usage

To use communication-based algorithms, specify the algorithm in the format `[training_algorithm]+[communication_network]`:

```bash
python main.py --map=3m --alg=reinforce+commnet
python main.py --map=3m --alg=central_v+g2anet
```

The key difference from regular algorithms is the need to specify both the training algorithm and the communication network architecture.

Sources: [README.md:53-54]()

## Performance Considerations

According to the repository's results, communication-based algorithms can perform well on cooperative tasks but have different characteristics:

- They typically require more computation than non-communication algorithms due to the additional message passing
- G2ANet tends to be more efficient than CommNet due to its selective attention mechanism
- They often work best on scenarios requiring complex coordination between agents

The repository includes benchmark results on different StarCraft II scenarios showing the relative performance of these algorithms.

Sources: [README.md:65-72]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide provides comprehensive instructions for using the MARL-Algorithms repository. It covers basic usage, training models, evaluating trained agents, and visualizing results. For algorithm-specific details, see [Algorithms](#5), and for system architecture information, see [System Architecture](#2).

## Basic Usage Overview

The MARL-Algorithms repository provides implementations of various multi-agent reinforcement learning algorithms for StarCraft II micromanagement tasks. The basic usage flow is illustrated below:

```mermaid
flowchart TD
    A["Initialize Environment\n(main.py)"] --> B["Configure Algorithm\n(arguments.py)"]
    B --> C{"Training or\nEvaluation?"}
    C -->|"Training"| D["Run Training\n(runner.run())"]
    C -->|"Evaluation"| E["Evaluate Model\n(runner.evaluate())"]
    D --> F["Save Model\n(saved_model/)"]
    F --> E
    E --> G["View Results\n(result/)"]
```

**Diagram: Basic Usage Workflow**

Sources: [main.py:6-39](), [README.md:48-56]()

## Command-Line Usage

The primary entry point for the codebase is `main.py`. Here's how to use it for basic operations:

### Training a Model

To train a model with default parameters:

```bash
python main.py --map=3m --alg=qmix
```

This command trains a QMIX agent on the 3m StarCraft II map. The training results and model will be saved automatically.

### Evaluating a Model

To load and evaluate a previously trained model:

```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

This loads the trained QMIX model for the 3m map and evaluates its performance.

Sources: [README.md:48-56](), [main.py:33-38]()

## Algorithm Selection

The repository supports multiple MARL algorithms that can be selected using the `--alg` parameter. Algorithm selection and configuration is handled as shown below:

```mermaid
flowchart TD
    A["main.py"] --> B{"Algorithm Type?"}
    B -->|"coma"| C["get_coma_args()"]
    B -->|"central_v"| D["get_centralv_args()"]
    B -->|"reinforce"| E["get_reinforce_args()"]
    B -->|"mixer-based"| F["get_mixer_args()"]
    
    C --> G{"Communication?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"commnet"| H["get_commnet_args()"]
    G -->|"g2anet"| I["get_g2anet_args()"]
    G -->|"no communication"| J["Final Configuration"]
    
    H --> J
    I --> J
    
    J --> K["Create Runner"]
```

**Diagram: Algorithm Selection and Configuration Flow**

Note that CommNet and G2ANet require external training algorithms, so they are typically used with a base algorithm like `reinforce+commnet` or `central_v+g2anet`.

Sources: [main.py:7-20](), [README.md:3-10]()

## Training Models

### Configuration Options

The training process can be customized with various command-line arguments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--alg` | Algorithm to use | qmix |
| `--map` | StarCraft II map | 3m |
| `--difficulty` | Game difficulty | 7 (VeryHard) |
| `--seed` | Random seed | 123 |
| `--n_steps` | Total time steps | 2000000 |
| `--n_episodes` | Number of episodes | 1 |
| `--last_action` | Whether to use last action in observation | True |
| `--reuse_network` | Whether to reuse network | True |

For a complete list of command-line options, see [Command-line Arguments](#1.2).

### Algorithm-specific Training

Different algorithms may require specific parameters. Here are examples of training commands for various algorithms:

1. Training with QMIX:
   ```bash
   python main.py --map=3m --alg=qmix
   ```

2. Training with COMA:
   ```bash
   python main.py --map=3m --alg=coma
   ```

3. Training with CommNet using REINFORCE:
   ```bash
   python main.py --map=3m --alg=reinforce+commnet
   ```

4. Training with G2ANet using Central-V:
   ```bash
   python main.py --map=3m --alg=central_v+g2anet
   ```

Sources: [README.md:53-54](), [main.py:7-20]()

## Evaluating Models

### Basic Evaluation

To evaluate a trained model:

```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

This loads the model from the default save location and evaluates it on the specified map.

### Understanding Evaluation Results

When evaluating a model, the system will output:
- Win rate: The percentage of episodes where agents successfully complete the mission
- Episode rewards: The cumulative rewards obtained in each episode

Example output:
```
The win rate of qmix is 0.85
```

Sources: [main.py:35-37](), [README.md:56]()

## Visualizing Results

### Result Directory Structure

Training and evaluation results are saved in the `./result` directory. The results include:

- Training curves (win rate over time)
- Evaluation metrics
- Performance comparisons (when running multiple algorithms)

### Replay Functionality

To save and view StarCraft II replays of your agent's behavior:

1. Set the `replay_dir` parameter to an absolute path in `./common/arguments.py`
2. Run evaluation with replay saving enabled
3. Access the saved replays in your specified directory

Example:
```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True --save_replay=True
```

Sources: [README.md:74-76](), [README.md:62-63]()

## Batch Training and Evaluation

The repository supports running multiple training runs for statistical analysis. The main.py file is configured to run 8 independent training sessions by default:

```python
for i in range(8):
    # Set up arguments and environment
    # ...
    runner = Runner(env, args)
    if not args.evaluate:
        runner.run(i)
    else:
        win_rate, _ = runner.evaluate()
        # ...
```

You can modify the loop to adjust the number of runs or remove it entirely for a single training session.

Sources: [main.py:7-38]()

## Common Usage Patterns

### Typical Training and Evaluation Workflow

```mermaid
flowchart TD
    A["Setup Environment\nand Parameters"] --> B["Train Model\n(runner.run())"]
    B --> C["Save Model"]
    C --> D["Load Model\n(--load_model=True)"]
    D --> E["Evaluate Model\n(--evaluate=True)"]
    E --> F["Visualize Results\n(./result/)"]
    E --> G["View Replays\n(replay_dir)"]
```

**Diagram: Typical Training and Evaluation Workflow**

Sources: [main.py:6-39](), [README.md:48-56](), [README.md:74-76]()

## Troubleshooting

### Common Issues and Solutions

1. **Environment Setup Issues**:
   - Ensure all dependencies are installed via `pip install -r requirements.txt`
   - Verify StarCraft II is properly installed

2. **Training Problems**:
   - For out-of-memory errors, reduce batch size
   - For poor performance, try different hyperparameters or algorithms

3. **Evaluation Issues**:
   - If model loading fails, check that the model path exists
   - If replays aren't saving, ensure the replay directory is an absolute path

For more details on the codebase structure, see [System Architecture](#2) and [Agent System](#3).

Sources: [README.md:24-30](), [README.md:74-76]()

---

# Page: Training Models

# Training Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [common/arguments.py](common/arguments.py)
- [main.py](main.py)

</details>



This document provides a comprehensive guide to training multi-agent reinforcement learning (MARL) models using the MARL-Algorithms repository. It covers how to start training, configure different algorithms, and monitor the training process. For information on evaluating trained models, see [Evaluating Models](#6.2).

## Overview of the Training Process

Training MARL models in this repository follows a standardized workflow that begins with configuring algorithm parameters and ends with trained model checkpoints. The following diagram illustrates the high-level training process:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Initialize Environment"]
    B --> C["Create Runner Instance"]
    C --> D["Training Loop"]
    D --> E["Save Model Checkpoints"]
    
    D --> F["Periodic Evaluation"]
    F --> D
    
    subgraph "Training Loop"
        G["Generate Episodes"] --> H["Store Experience"]
        H --> I["Update Network Parameters"]
        I --> G
    end
```

Sources: [main.py:6-39](), [README.md:48-54]()

## Basic Command-Line Usage

To start training a model, use the `main.py` script with appropriate command-line arguments:

```
python main.py --map=3m --alg=qmix
```

This command will train a QMIX agent on the "3m" StarCraft II map. The repository will automatically load the appropriate algorithm-specific parameters.

### Core Training Arguments

The following table lists the most important command-line arguments for training:

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--alg` | Algorithm to use | `reinforce+g2anet` | `--alg=qmix` |
| `--map` | StarCraft II map | `5m_vs_6m` | `--map=3m` |
| `--n_steps` | Total training steps | 2,000,000 | `--n_steps=1000000` |
| `--n_episodes` | Episodes before training update | 1 | `--n_episodes=4` |
| `--seed` | Random seed | 123 | `--seed=456` |
| `--evaluate_cycle` | Steps between evaluations | 5000 | `--evaluate_cycle=10000` |
| `--save_cycle` | Steps between model saves | 5000 | `--save_cycle=10000` |

Sources: [common/arguments.py:9-36](), [README.md:50-51]()

## Training Pipeline

The training pipeline consists of several critical components that work together:

```mermaid
flowchart TB
    M["main.py"] -- "1. Parse Arguments" --> A["Arguments"]
    A -- "2. Configure Algorithm" --> AA["Algorithm Arguments"]
    AA -- "3. Create Environment" --> E["StarCraft2Env"]
    E -- "4. Initialize" --> R["Runner"]
    
    subgraph "Training Loop"
        R -- "5. Generate Episodes" --> RW["RolloutWorker"]
        RW -- "6. Collect Experiences" --> B["ReplayBuffer"]
        B -- "7. Sample Batches" --> AG["Agents"]
        AG -- "8. Update Policy" --> AG
        AG -- "9. Return Updated Policy" --> R
    end
    
    R -- "10. Save Checkpoints" --> S["Model Saved to Disk"]
```

Sources: [main.py:6-39](), [common/arguments.py:9-177]()

## Supported Algorithms

The following algorithms are supported, each with different options for training:

### Value-Based Methods
- **IQL** (Independent Q-Learning)
- **VDN** (Value Decomposition Networks)
- **QMIX** (Q-Mix)
- **QTRAN** (QTRAN-base and QTRAN-alt)

### Policy Gradient Methods
- **COMA** (Counterfactual Multi-Agent Policy Gradients)
- **REINFORCE**

### Communication-Based Methods
- **CommNet** (with COMA, Central-V, or REINFORCE)
- **G2ANet** (with COMA, Central-V, or REINFORCE)

### Hierarchical Methods
- **MAVEN** (Multi-Agent Variational Exploration)

Sources: [README.md:3-22](), [common/arguments.py:18-21]()

## Algorithm-Specific Configuration

Each algorithm requires specific arguments. The system automatically loads the appropriate parameters based on the selected algorithm:

```mermaid
graph TD
    A["get_common_args()"] --> B["Common Arguments"]
    
    B --> C["Algorithm Type Check"]
    
    C -- "COMA" --> D["get_coma_args()"]
    C -- "Central-V" --> E["get_centralv_args()"]
    C -- "REINFORCE" --> F["get_reinforce_args()"]
    C -- "VDN/QMIX/QTRAN/MAVEN" --> G["get_mixer_args()"]
    
    C -- "CommNet" --> H["get_commnet_args()"]
    C -- "G2ANet" --> I["get_g2anet_args()"]
    
    D --> J["Runner"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: [main.py:7-32](), [common/arguments.py:38-177]()

### Value-Based Methods Configuration

Value-based methods (VDN, QMIX, QTRAN, IQL) share common parameters defined in `get_mixer_args()`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `rnn_hidden_dim` | Hidden dimension of RNN | 64 |
| `qmix_hidden_dim` | Hidden dimension for QMIX | 32 |
| `lr` | Learning rate | 5e-4 |
| `batch_size` | Training batch size | 32 |
| `buffer_size` | Replay buffer size | 5000 |
| `target_update_cycle` | Steps to update target network | 200 |

Sources: [common/arguments.py:68-110]()

### Policy Gradient Methods Configuration

COMA and REINFORCE use separate configuration functions:

- **COMA**: Uses `get_coma_args()` with parameters like critic network dimension and TD-lambda
- **REINFORCE**: Uses `get_reinforce_args()` with policy network parameters

Sources: [common/arguments.py:39-65](), [common/arguments.py:142-162]()

### Communication Methods Configuration

Communication-based methods need to be paired with a base algorithm and have additional parameters:

- **CommNet**: Requires k-hops parameter (k=2 for 3m map, k=3 for other maps)
- **G2ANet**: Uses attention mechanisms with dimension=32

Sources: [common/arguments.py:165-177](), [README.md:53-54]()

## Starting a Training Run

The main entry point for training is `main.py`, which processes arguments, sets up the environment, and initiates training:

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant Args as arguments.py
    participant Env as StarCraft2Env
    participant Runner
    
    User->>Main: python main.py --alg=qmix --map=3m
    Main->>Args: get_common_args()
    Main->>Args: get_algorithm_specific_args()
    Main->>Env: Create environment(map_name, difficulty, etc.)
    Env->>Main: Return env_info
    Main->>Runner: Create Runner(env, args)
    Main->>Runner: runner.run(i)
    Runner->>Main: Return after training completes
```

Sources: [main.py:6-39]()

### Multiple Training Runs

By default, the system executes 8 separate training runs with different random seeds for statistical reliability:

```python
for i in range(8):
    # Setup environment and arguments
    runner = Runner(env, args)
    if not args.evaluate:
        runner.run(i)  # i is used as part of the run identification
    else:
        win_rate, _ = runner.evaluate()
        # ...
```

To perform a single training run, you can modify the code or add early breaks for testing.

Sources: [main.py:7-39](), [README.md:62-63]()

## Monitoring Training Progress

During training, the system periodically evaluates the model and saves checkpoints:

1. **Evaluation**: Every `evaluate_cycle` steps (default: 5000), the model is evaluated for `evaluate_epoch` episodes
2. **Checkpoints**: Models are saved every `save_cycle` steps (default: 5000) to the directory specified by `model_dir`
3. **Results**: Training curves and statistics are saved to the directory specified by `result_dir`

Sources: [common/arguments.py:28-31](), [README.md:62-73]()

## Example Workflows

Here are some common training workflows:

### Training QMIX on 3m map
```
python main.py --alg=qmix --map=3m --n_steps=1000000 --seed=123
```

### Training COMA with CommNet on 8m map
```
python main.py --alg=coma+commnet --map=8m --n_steps=2000000
```

### Training MAVEN with customized parameters
```
python main.py --alg=maven --map=2s3z --n_steps=2000000 --buffer_size=10000 --batch_size=64
```

Sources: [README.md:50-54](), [common/arguments.py:9-36]()

## Tips for Effective Training

1. **Resource Management**:
   - Use `--cuda=True` to enable GPU acceleration if available
   - Adjust batch sizes based on available memory

2. **Hyperparameter Tuning**:
   - Different maps may require different learning rates
   - Adjust epsilon decay for exploration strategy
   - Consider longer training for complex scenarios

3. **Monitoring and Debugging**:
   - Check win rates during periodic evaluations
   - Ensure replay buffer is large enough for your training steps
   - Monitor gradient norms to detect potential instabilities

Sources: [common/arguments.py:9-177](), [README.md:62-73]()

## Next Steps

After successfully training models, you can:
- Evaluate model performance - See [Evaluating Models](#6.2)
- Visualize training progress - See [Visualizing Results](#6.3)
- Modify algorithms for custom requirements

---

# Page: Evaluating Models

# Evaluating Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runner.py](runner.py)

</details>



This document provides a comprehensive guide on evaluating trained multi-agent reinforcement learning (MARL) models using the MARL-Algorithms repository. It covers how to run evaluations on trained models, interpret the results, and visualize model performance. For information about training models, see [Training Models](#6.1).

## 1. Evaluation Overview

Model evaluation in MARL-Algorithms refers to the process of testing a trained agent's performance in the StarCraft II environment without updating the model parameters. The framework provides built-in functionality to:

1. Run evaluation episodes with trained agents
2. Calculate performance metrics such as win rate and episode rewards
3. Visualize results through automated plotting
4. Save evaluation data for further analysis

```mermaid
flowchart TD
    A["Trained Model"] --> B["Evaluation Process"]
    B --> C["Metrics Calculation"]
    C --> D["Win Rate"]
    C --> E["Episode Rewards"]
    D --> F["Result Visualization"]
    E --> F
    F --> G["Save Results"]
```

Sources: [runner.py:69-77]()

## 2. Running Model Evaluation

### 2.1 Evaluation During Training

By default, model evaluation occurs automatically during training at regular intervals defined by the `evaluate_cycle` parameter. The `Runner` class handles this periodic evaluation.

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant runner as "Runner"
    participant worker as "RolloutWorker"
    participant env as "StarCraft2Env"
    
    main->>runner: Create Runner instance
    main->>runner: Call run()
    loop Training Loop
        runner->>runner: Check if time to evaluate
        alt Time to evaluate
            runner->>runner: Call evaluate()
            loop evaluate_epoch times
                runner->>worker: generate_episode(evaluate=True)
                worker->>env: Reset environment
                worker->>env: Step through episode
                env->>worker: Return rewards, win status
                worker->>runner: Return episode results
            end
            runner->>runner: Calculate win rate & avg rewards
            runner->>runner: Store metrics
            runner->>runner: Plot results
        end
        runner->>runner: Continue training
    end
```

Sources: [runner.py:30-67]()

### 2.2 Running Standalone Evaluation

To evaluate a pre-trained model without training:

1. Use the command-line flags `--evaluate=True --load_model=True`
2. Specify the model path with `--model_dir=path/to/model`

Example command:
```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True --model_dir=./model/qmix/3m
```

This will load the trained model and run evaluation episodes without performing any training updates.

Sources: [README.md:56-57]()

## 3. Evaluation Metrics

The MARL-Algorithms framework focuses on two primary evaluation metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Win Rate | Percentage of episodes won | `win_number / evaluate_epoch` |
| Episode Reward | Average reward accumulated per episode | `total_episode_rewards / evaluate_epoch` |

These metrics provide different perspectives on agent performance:
- **Win Rate**: Directly measures task completion success
- **Episode Reward**: Measures overall efficiency and strategy quality

Sources: [runner.py:69-77]()

## 4. Evaluation Implementation

The evaluation process is primarily implemented in the `evaluate` method of the `Runner` class:

```mermaid
classDiagram
    class Runner {
        +rolloutWorker
        +agents
        +args
        +win_rates[]
        +episode_rewards[]
        +run(num)
        +evaluate()
        +plt(num)
    }
    
    class RolloutWorker {
        +env
        +agents
        +generate_episode(episode_idx, evaluate)
    }
    
    Runner --> RolloutWorker: uses
    
    note for Runner "evaluate() runs multiple episodes\nand calculates statistics"
    note for RolloutWorker "generate_episode() collects\na single evaluation episode"
```

The evaluation process works as follows:

1. The `evaluate()` method in `Runner` runs multiple episodes using the trained policy
2. For each episode, `rolloutWorker.generate_episode()` is called with `evaluate=True` flag
3. When `evaluate=True`, the agents use a greedy policy (no exploration)
4. Win status and rewards are collected for each episode
5. The method returns the average win rate and episode reward across all evaluation episodes

Sources: [runner.py:69-77]()

## 5. Interpreting Evaluation Results

### 5.1 Win Rate

Win rate is the most direct measure of agent performance in StarCraft II. It represents the percentage of evaluation episodes where the agents successfully defeated all enemy units. 

- **Higher win rates** indicate better-performing policies
- A **win rate of 100%** means the agent won all evaluation episodes
- **Fluctuating win rates** may indicate policy instability or high variance in performance

### 5.2 Episode Rewards

Episode rewards represent the cumulative rewards collected during an episode. In StarCraft II environments:

- Rewards are typically granted for damaging and defeating enemy units
- Higher rewards generally correlate with more efficient strategies
- Even if win rates are similar, higher episode rewards usually indicate better policies

Sources: [runner.py:69-77]()

## 6. Visualizing Evaluation Performance

The MARL-Algorithms framework automatically generates visualizations of evaluation metrics through the `plt()` method of the `Runner` class.

### 6.1 Generated Plots

The framework generates composite plots showing:

1. Win rate over training steps (top subplot)
2. Average episode reward over training steps (bottom subplot)

These plots are saved to the results directory as PNG files:
```
[result_dir]/[algorithm]/[map]/plt_[run_number].png
```

Example plot structure:

```mermaid
graph TD
    subgraph "Evaluation Plot"
        A["Win Rate Plot<br>X-axis: Step number * evaluate_cycle<br>Y-axis: Win rate (0-100%)"]
        B["Episode Reward Plot<br>X-axis: Step number * evaluate_cycle<br>Y-axis: Average episode reward"]
    end
```

### 6.2 Saving Numerical Results

Raw numerical data is also saved as NumPy files for further analysis:

- Win rates: `[result_dir]/[algorithm]/[map]/win_rates_[run_number].npy`
- Episode rewards: `[result_dir]/[algorithm]/[map]/episode_rewards_[run_number].npy`

Sources: [runner.py:79-96]()

## 7. Advanced Evaluation Options

### 7.1 Adjusting Evaluation Parameters

Several command-line arguments control the evaluation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--evaluate_epoch` | Number of episodes per evaluation | 20 |
| `--evaluate_cycle` | Number of training steps between evaluations | 5000 |
| `--evaluate` | Run in evaluation mode only | False |
| `--load_model` | Load a pre-trained model | False |
| `--model_dir` | Directory containing saved models | ./model |
| `--result_dir` | Directory for saving evaluation results | ./result |

### 7.2 Saving Replay Files

To save StarCraft II replay files during evaluation for visual inspection:

1. Ensure `replay_dir` is an absolute path in `arguments.py`
2. Replay files will be saved during evaluation episodes

```
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True --save_replay=True
```

The replay files can be viewed using the StarCraft II client to visually inspect agent behavior.

Sources: [README.md:75-76]()

## 8. Comparing Different Algorithms

The repository is designed to facilitate comparison between different MARL algorithms. To compare performance:

1. Run evaluations for each algorithm using the same map and difficulty settings
2. Compare the generated win rate and episode reward plots
3. For comprehensive comparison, run multiple independent evaluations per algorithm

The README shows examples of comparing algorithms on different maps, with results aggregated over 8 independent runs.

Sources: [README.md:61-72]()

---

# Page: Visualizing Results

# Visualizing Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runner.py](runner.py)

</details>



This page explains how to visualize and interpret training progress and performance metrics in the MARL-Algorithms repository. Performance metrics are automatically tracked during training and can be visualized as plots to monitor algorithm effectiveness.

For information about training models, see [Training Models](#6.1). For evaluating trained models, see [Evaluating Models](#6.2).

## 1. Visualization System Overview

The MARL-Algorithms repository automatically generates visualizations during the training process, saving both graphical plots and raw numerical data. These visualizations help track algorithm performance over time and facilitate comparison between different algorithms.

```mermaid
flowchart TD
    A["Runner.run()"] -->|"every evaluate_cycle steps"| B["Runner.evaluate()"]
    B -->|"returns win_rate, episode_reward"| C["Append to metrics lists"]
    C --> D["Runner.plt()"]
    D -->|"Generate plots"| E["win_rates + episode_rewards plot"]
    D -->|"Save data"| F["win_rates_{run_num}.npy\nepisode_rewards_{run_num}.npy"]
    D -->|"Save image"| G["plt_{run_num}.png"]
```

Sources: [runner.py:9-96]()

## 2. Generated Visualizations

During training, the system creates the following visualization artifacts:

1. **Plot images** (`plt_{run_num}.png`): These PNG files contain dual-panel plots showing win rates and episode rewards over time.
2. **Raw data files**: 
   - `win_rates_{run_num}.npy`: NumPy array of win rates at each evaluation point
   - `episode_rewards_{run_num}.npy`: NumPy array of episode rewards at each evaluation point

All files are saved to a directory structure based on the algorithm and map: `{result_dir}/{algorithm}/{map}/`.

```mermaid
flowchart LR
    A["result_dir/"] --> B["algorithm/"]
    B --> C["map/"]
    C --> D["plt_0.png"]
    C --> E["win_rates_0.npy"]
    C --> F["episode_rewards_0.npy"]
    C --> G["..."]
```

Sources: [runner.py:25-28](), [runner.py:79-96]()

## 3. Default Plot Structure

Each generated plot (`plt_{run_num}.png`) contains two subplots:

1. **Win Rate Plot** (top): Shows the percentage of evaluation episodes won over time
2. **Episode Rewards Plot** (bottom): Shows the average episode reward over time

The x-axis represents training steps, where each tick is `evaluate_cycle` steps apart (configurable through command-line arguments).

```mermaid
graph TD
    subgraph "Plot Structure"
        A["plt_{run_num}.png"]
        A --> B["Win Rate Plot"]
        A --> C["Episode Reward Plot"]
        
        subgraph "Win Rate Plot"
            B1["X-axis: steps*evaluate_cycle"]
            B2["Y-axis: win_rates (0-100%)"]
        end
        
        subgraph "Episode Reward Plot"
            C1["X-axis: steps*evaluate_cycle"]
            C2["Y-axis: episode_rewards"]
        end
    end
```

Sources: [runner.py:79-96]()

## 4. Generating Visualizations

Visualizations are automatically generated during training at intervals determined by the `evaluate_cycle` parameter. The process works as follows:

1. During training, the `Runner.run()` method periodically evaluates the agent performance
2. After each evaluation, win rates and episode rewards are recorded
3. The `Runner.plt()` method is called to create and save visualizations
4. The process repeats until training is complete

You don't need to manually generate visualizations, as they are created automatically at regular intervals during training.

Sources: [runner.py:30-67]()

## 5. Visualization Configuration

You can customize the visualization process through several command-line arguments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `evaluate_cycle` | Number of training steps between evaluations | Depends on algorithm |
| `evaluate_epoch` | Number of episodes to run during each evaluation | Typically 20 |
| `result_dir` | Directory to save results | `./result` |

Example:
```
python main.py --alg=qmix --map=3m --evaluate_cycle=5000 --evaluate_epoch=32 --result_dir=./my_results
```

This would run the QMIX algorithm on the 3m map, evaluate every 5000 steps using 32 episodes per evaluation, and save results to `./my_results/qmix/3m/`.

Sources: [runner.py:30-40](), [README.md:48-58]()

## 6. Interpreting Results

### 6.1 Win Rate Plots

The win rate plot shows the percentage of episodes won during evaluation. This is the primary metric for judging algorithm performance in SMAC environments:

- **X-axis**: Training steps (in multiples of `evaluate_cycle`)
- **Y-axis**: Win rate (0-100%)
- **Interpretation**: Higher values indicate better performance. Stable or increasing win rates suggest successful learning.

### 6.2 Episode Rewards Plots

The episode rewards plot shows the average total reward accumulated during evaluation episodes:

- **X-axis**: Training steps (in multiples of `evaluate_cycle`)
- **Y-axis**: Average episode reward
- **Interpretation**: Higher values generally indicate better performance, though the scale and interpretation can vary by environment.

Sources: [runner.py:79-96](), [README.md:60-73]()

## 7. Example Visualizations

The repository's README shows example visualizations for different MARL algorithms running on several SMAC maps:

1. 3m map (3 Marines vs 3 Marines)
2. 8m map (8 Marines vs 8 Marines)
3. 2s3z map (2 Stalkers and 3 Zealots vs 2 Stalkers and 3 Zealots)

These visualizations compare the performance of various algorithms, including IQL, QMIX, VDN, COMA, QTRAN, CommNet, and others. The plots typically show win rates over training steps, allowing researchers to identify which algorithms perform best on specific maps.

Sources: [README.md:60-73]()

## 8. Advanced Usage

### 8.1 Comparing Multiple Algorithm Runs

To compare multiple algorithms or runs:

1. Train different algorithms with the same evaluation settings
2. Locate the result files in their respective directories
3. Use standard data analysis tools (Python with matplotlib, numpy) to load and plot the saved `.npy` files

Example Python code for comparison (not included in the repository):

```python
import numpy as np
import matplotlib.pyplot as plt

# Load data from different algorithm runs
qmix_winrates = np.load('./result/qmix/3m/win_rates_0.npy')
vdn_winrates = np.load('./result/vdn/3m/win_rates_0.npy')
coma_winrates = np.load('./result/coma/3m/win_rates_0.npy')

# Create comparison plot
plt.figure(figsize=(10, 6))
plt.plot(qmix_winrates, label='QMIX')
plt.plot(vdn_winrates, label='VDN')
plt.plot(coma_winrates, label='COMA')
plt.xlabel('Evaluation Step')
plt.ylabel('Win Rate (%)')
plt.legend()
plt.title('Algorithm Comparison on 3m Map')
plt.savefig('./algorithm_comparison.png')
```

### 8.2 Creating Custom Visualizations

The raw data saved in `.npy` files can be used to create custom visualizations beyond the default plots:

- Performance across multiple runs (with error bars)
- Correlation between win rates and episode rewards
- Comparative analysis against baseline algorithms
- Learning curve smoothing for clearer trend visualization

Sources: [runner.py:93-95]()

## 9. Troubleshooting

If visualizations aren't appearing as expected:

1. Check that training has run for enough steps to trigger an evaluation
2. Verify the `result_dir` exists and is writable
3. Ensure matplotlib is correctly installed (`pip install matplotlib`)
4. Check for error messages during the training process

If plots show poor performance:

1. Consider adjusting hyperparameters
2. Try a different algorithm
3. Run for more training steps
4. Check if the environment is too challenging for the current setup