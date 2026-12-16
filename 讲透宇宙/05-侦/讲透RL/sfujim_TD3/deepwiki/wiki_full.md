# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the TD3 (Twin Delayed Deep Deterministic Policy Gradients) repository, a PyTorch implementation designed for reproducing research results in continuous control reinforcement learning. The repository implements three related actor-critic algorithms and provides a complete experimental framework for systematic evaluation across multiple MuJoCo environments.

This overview covers the high-level architecture, key algorithms, and experimental capabilities of the codebase. For detailed algorithm implementations, see [Algorithm Implementations](#2). For specific training procedures and experiment management, see [Training and Experimentation](#3). For practical usage instructions, see [Getting Started](#5).

## System Architecture

The TD3 repository implements a modular research platform centered around systematic algorithm comparison and reproducible experimentation. The system consists of four main layers: experiment orchestration, algorithm implementations, supporting infrastructure, and data persistence.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Experiment Orchestration"
        A[run_experiments.sh] --> B[main.py]
        B --> C["Policy Selection Logic"]
    end
    
    subgraph "Algorithm Implementations"
        D[TD3.py] --> E["TD3 Class"]
        F[DDPG.py] --> G["DDPG Class"]
        H[OurDDPG.py] --> I["OurDDPG Class"]
    end
    
    subgraph "Supporting Infrastructure"
        J[utils.py] --> K["ReplayBuffer Class"]
        L["Device Management"] --> M["torch.cuda availability"]
    end
    
    subgraph "Environment Interface"
        N["OpenAI Gym"] --> O["gym.make()"]
        O --> P["MuJoCo Environments"]
    end
    
    subgraph "Data Persistence"
        Q[learning_curves/] --> R["Environment Directories"]
        R --> S["Algorithm Result Files"]
        S --> T["NumPy Arrays (.npy)"]
    end
    
    A --> D
    A --> F  
    A --> H
    B --> N
    B --> J
    C --> E
    C --> G
    C --> I
    E --> K
    G --> K
    I --> K
    B --> Q
```

**Sources:** [README.md:1-40](), [run_experiments.sh](), [main.py](), [TD3.py](), [DDPG.py](), [OurDDPG.py](), [utils.py]()

### Core Algorithm Relationships

The repository implements three related actor-critic algorithms that share common foundations but differ in their specific enhancements and target use cases.

```mermaid
graph TD
    subgraph "Base Algorithm Foundation"
        A["Actor-Critic Architecture"] --> B["Deep Deterministic Policy Gradients"]
    end
    
    subgraph "Implementation Variants"
        C["DDPG.py"] --> D["Reference DDPG Implementation"]
        E["OurDDPG.py"] --> F["Paper-Specific DDPG Variant"]
        G["TD3.py"] --> H["Twin Delayed DDPG"]
    end
    
    subgraph "TD3 Enhancements"
        H --> I["Twin Critic Networks"]
        H --> J["Delayed Policy Updates"]
        H --> K["Target Policy Smoothing"]
    end
    
    subgraph "Shared Components"
        L["Actor Network"] --> M["policy_net"]
        N["Critic Network"] --> O["critic_net"]
        P["Target Networks"] --> Q["target updates"]
    end
    
    B --> C
    B --> E
    B --> G
    
    D --> L
    D --> N
    D --> P
    
    F --> L
    F --> N
    F --> P
    
    I --> N
    J --> L
    K --> L
```

**Sources:** [TD3.py](), [DDPG.py](), [OurDDPG.py](), [README.md:18-19]()

## Key System Components

### Algorithm Implementations

The repository provides three distinct algorithm implementations, each serving different research and comparison purposes:

| Algorithm | File | Purpose | Key Features |
|-----------|------|---------|--------------|
| **TD3** | `TD3.py` | Primary algorithm implementation | Twin critics, delayed updates, target smoothing |
| **DDPG** | `DDPG.py` | Baseline comparison | Standard DDPG implementation for hyperparameter comparison |
| **OurDDPG** | `OurDDPG.py` | Paper-specific variant | Modified DDPG as used in TD3 paper comparisons |

### Training Infrastructure

The training system implements a comprehensive pipeline for reproducible experimentation:

- **Orchestration:** `run_experiments.sh` manages systematic execution across multiple environments and random seeds
- **Training Loop:** `main.py` handles environment interaction, policy updates, and evaluation protocols
- **Replay Buffer:** `utils.py` provides efficient experience storage and sampling for off-policy learning
- **Evaluation:** Standardized 10-episode evaluation runs every 5000 timesteps

### Environment Support

The system supports eight MuJoCo continuous control environments through OpenAI Gym:

**Continuous Control Environments:**
- HalfCheetah-v2, Hopper-v2, Walker2d-v2, Ant-v2, Humanoid-v2

**Classic Control Environments:**
- InvertedPendulum-v2, InvertedDoublePendulum-v2, Reacher-v2

## Experimental Framework

### Training and Evaluation Pipeline

```mermaid
flowchart TD
    A["main.py execution"] --> B["Environment initialization"]
    B --> C["Agent instantiation"]
    C --> D["ReplayBuffer creation"]
    
    D --> E["Training loop start"]
    E --> F{"Timestep < start_timesteps?"}
    F -->|"Yes"| G["Random action sampling"]
    F -->|"No"| H["Policy action + noise"]
    
    G --> I["env.step()"]
    H --> I
    I --> J["replay_buffer.add()"]
    J --> K["agent.train()"]
    K --> L{"Timestep % eval_freq == 0?"}
    
    L -->|"Yes"| M["Evaluation episode"]
    L -->|"No"| N{"Timestep < max_timesteps?"}
    
    M --> O["10 episodes no exploration"]
    O --> P["Average reward calculation"]
    P --> Q["np.save() to learning_curves/"]
    Q --> N
    
    N -->|"Yes"| E
    N -->|"No"| R["Training complete"]
```

**Sources:** [main.py](), [utils.py](), [README.md:25-26]()

### Data Organization and Results

The system generates systematic experimental data with the following structure:

- **Evaluation Protocol:** 201 data points per experiment (every 5000 timesteps over 1M timesteps)
- **Data Format:** NumPy arrays storing average rewards from 10-episode evaluations
- **Organization:** Results stored in `learning_curves/` directory with environment-specific subdirectories
- **Reproducibility:** Fixed random seeds and standardized evaluation procedures

## Research Capabilities

The TD3 repository is designed as a complete research platform with several key capabilities:

1. **Algorithm Comparison:** Three implementations enable systematic comparison of DDPG variants and TD3 improvements
2. **Reproducible Experiments:** Automated experiment execution with fixed seeds and standardized protocols
3. **Comprehensive Evaluation:** Eight diverse MuJoCo environments test algorithm performance across different control tasks
4. **Data Analysis:** Structured result storage enables statistical analysis and learning curve visualization
5. **Extensibility:** Modular design supports integration of new algorithms and environments

The system prioritizes experimental rigor and reproducibility, making it well-suited for reinforcement learning research, algorithm development, and performance benchmarking in continuous control domains.

**Sources:** [README.md:1-40](), [run_experiments.sh](), [main.py](), system architecture diagrams

---

# Page: Algorithm Implementations

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG.py](DDPG.py)
- [OurDDPG.py](OurDDPG.py)
- [TD3.py](TD3.py)

</details>



This document provides an overview of the three reinforcement learning algorithms implemented in this repository and their relationships. The codebase contains implementations of Twin Delayed Deep Deterministic Policy Gradients (TD3) and two variants of Deep Deterministic Policy Gradients (DDPG) for comparison and research purposes.

For detailed implementation specifics of TD3, see [TD3 Algorithm](#2.1). For information about the DDPG variants, see [DDPG Variants](#2.2). For practical usage and training details, see [Training and Experimentation](#3).

## Algorithm Relationships and Architecture

The repository implements three actor-critic algorithms that share common architectural patterns but differ in their specific enhancements and hyperparameters. All algorithms follow the off-policy reinforcement learning paradigm with experience replay.

### Algorithm Hierarchy

```mermaid
graph TD
    A["DDPG Foundation"] --> B["DDPG.py"]
    A --> C["OurDDPG.py"] 
    A --> D["TD3.py"]
    
    E["Actor-Critic Pattern"] --> A
    F["Experience Replay"] --> A
    G["Target Networks"] --> A
    
    H["Twin Critics"] --> D
    I["Delayed Policy Updates"] --> D
    J["Target Policy Smoothing"] --> D
    
    K["Paper-specific Tuning"] --> C
    L["Baseline Implementation"] --> B
```

Sources: [TD3.py:1-171](), [OurDDPG.py:1-116](), [DDPG.py:1-117]()

## Implementation Comparison

The three algorithms share the same core components but implement different enhancements and use different hyperparameters:

| Component | TD3.py | OurDDPG.py | DDPG.py |
|-----------|--------|------------|---------|
| **Actor Network** | 256-256 hidden layers | 256-256 hidden layers | 400-300 hidden layers |
| **Critic Network** | Twin critics (Q1, Q2) | Single critic | Single critic |
| **Learning Rate** | 3e-4 (both networks) | 3e-4 (both networks) | 1e-4 (actor), default (critic) |
| **Batch Size** | 256 | 256 | 64 |
| **Target Update** | τ = 0.005 | τ = 0.005 | τ = 0.001 |
| **Policy Updates** | Delayed (policy_freq=2) | Every step | Every step |
| **Target Smoothing** | Yes (policy_noise=0.2) | No | No |

Sources: [TD3.py:18-20](), [TD3.py:35-43](), [OurDDPG.py:18-20](), [OurDDPG.py:35-37](), [DDPG.py:19-21](), [DDPG.py:36-38]()

## Network Architectures

### Actor Networks

All three implementations use similar actor network architectures with ReLU activations and tanh output scaling:

```mermaid
graph LR
    A["State Input"] --> B["Linear Layer"]
    B --> C["ReLU"]
    C --> D["Linear Layer"] 
    D --> E["ReLU"]
    E --> F["Linear Layer"]
    F --> G["Tanh + Scaling"]
    G --> H["Action Output"]
    
    I["TD3: 256-256"] --> B
    J["OurDDPG: 256-256"] --> B
    K["DDPG: 400-300"] --> B
```

The `Actor` class in each file implements the `forward` method that processes states through two hidden layers and outputs actions scaled by `max_action`.

Sources: [TD3.py:14-28](), [OurDDPG.py:14-28](), [DDPG.py:15-29]()

### Critic Networks

The critic architectures differ significantly, with TD3 implementing twin critics while the DDPG variants use single critics:

```mermaid
graph TD
    A["State + Action"] --> B{"Implementation"}
    
    B --> C["TD3: Twin Critics"]
    B --> D["OurDDPG: Single Critic"]
    B --> E["DDPG: Single Critic"]
    
    C --> F["Q1 Network: 256-256-1"]
    C --> G["Q2 Network: 256-256-1"]
    
    D --> H["Q Network: 256-256-1"]
    E --> I["Q Network: 400-300-1"]
    
    F --> J["min(Q1, Q2)"]
    G --> J
    H --> K["Q Value"]
    I --> L["Q Value"]
```

The TD3 `Critic` class implements both `forward` (returns Q1, Q2) and `Q1` (returns only Q1) methods, while DDPG variants only implement `forward`.

Sources: [TD3.py:31-66](), [OurDDPG.py:31-43](), [DDPG.py:32-44]()

## Class Structure and Interfaces

All three algorithms implement the same interface pattern for integration with the training pipeline:

### Common Interface Methods

```mermaid
classDiagram
    class AlgorithmInterface {
        +select_action(state)
        +train(replay_buffer, batch_size)
        +save(filename)
        +load(filename)
    }
    
    class TD3 {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
        +int total_it
        +float policy_freq
    }
    
    class DDPG_Our {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
    }
    
    class DDPG_Base {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
    }
    
    AlgorithmInterface <|-- TD3
    AlgorithmInterface <|-- DDPG_Our
    AlgorithmInterface <|-- DDPG_Base
```

Sources: [TD3.py:68-171](), [OurDDPG.py:46-116](), [DDPG.py:47-117]()

## Key Algorithmic Differences

### TD3 Enhancements

TD3 implements three key improvements over DDPG:

1. **Twin Critics**: Uses two critic networks and takes the minimum Q-value for target computation [TD3.py:121-123]()
2. **Delayed Policy Updates**: Updates the actor only every `policy_freq` steps [TD3.py:137]()
3. **Target Policy Smoothing**: Adds clipped noise to target actions [TD3.py:112-118]()

### Training Loop Differences

The training methods show the core algorithmic differences:

- **TD3**: Implements delayed policy updates with `self.total_it % self.policy_freq == 0` check
- **OurDDPG/DDPG**: Update both actor and critic every training step
- **TD3**: Uses `torch.min(target_Q1, target_Q2)` for target computation
- **DDPG variants**: Use single critic target values

Sources: [TD3.py:104-153](), [OurDDPG.py:65-97](), [DDPG.py:66-98]()

## Hyperparameter Configuration

Each implementation uses different hyperparameter settings optimized for their respective purposes:

### TD3 Configuration
- Designed for robust performance across environments
- Higher batch size (256) for stable learning
- Policy noise (0.2) and noise clipping (0.5) for exploration
- Delayed updates (policy_freq=2) for stability

### OurDDPG Configuration  
- Re-tuned version used in TD3 paper comparisons
- Same network architecture as TD3 for fair comparison
- Standard DDPG algorithm without TD3 enhancements

### DDPG Configuration
- Baseline implementation with original paper settings
- Larger network architecture (400-300 vs 256-256)
- Lower learning rates and smaller batch size
- Weight decay in critic optimizer

Sources: [TD3.py:69-78](), [OurDDPG.py:47](), [DDPG.py:48-55]()

---

# Page: TD3 Algorithm

# TD3 Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TD3.py](TD3.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the Twin Delayed Deep Deterministic Policy Gradients (TD3) algorithm implementation in [TD3.py](). TD3 is the primary reinforcement learning algorithm in this repository, representing an enhanced version of DDPG with three key improvements designed to address overestimation bias and training instability.

For information about the DDPG baseline implementations, see [DDPG Variants](#2.2). For the overall training pipeline that orchestrates TD3 experiments, see [Training Pipeline](#3.1).

## Algorithm Architecture

TD3 implements an actor-critic architecture with several enhancements over standard DDPG. The algorithm consists of two main neural network components and a training procedure that incorporates three key stabilization techniques.

### Core Components Overview

```mermaid
graph TB
    subgraph "Network Architecture"
        A["Actor"] --> B["Actor.forward()"]
        C["Critic"] --> D["Critic.forward()"]
        C --> E["Critic.Q1()"]
    end
    
    subgraph "Target Networks"
        F["actor_target"] --> G["Target Policy"]
        H["critic_target"] --> I["Target Q-values"]
    end
    
    subgraph "TD3 Enhancements"
        J["Twin Critics"] --> K["Q1, Q2 Networks"]
        L["Delayed Updates"] --> M["policy_freq=2"]
        N["Target Smoothing"] --> O["policy_noise=0.2"]
    end
    
    subgraph "Training Loop"
        P["TD3.train()"] --> Q["Critic Update"]
        P --> R["Actor Update (Delayed)"]
        P --> S["Target Network Update"]
    end
    
    A --> F
    C --> H
    J --> D
    L --> R
    N --> G
    
    Q --> D
    R --> B
    S --> F
    S --> H
```

**Sources:** [TD3.py:14-171]()

## Network Architectures

### Actor Network

The `Actor` class implements the policy network that maps states to deterministic actions. The architecture uses a three-layer fully connected network with ReLU activations and tanh output scaling.

| Component | Configuration |
|-----------|---------------|
| Input Layer | `state_dim` → 256 |
| Hidden Layer | 256 → 256 |
| Output Layer | 256 → `action_dim` |
| Activation | ReLU (hidden), tanh (output) |
| Output Scaling | `max_action * tanh(output)` |

```mermaid
graph LR
    A["state"] --> B["Linear(state_dim, 256)"]
    B --> C["ReLU"]
    C --> D["Linear(256, 256)"]
    D --> E["ReLU"]
    E --> F["Linear(256, action_dim)"]
    F --> G["tanh"]
    G --> H["* max_action"]
    H --> I["action"]
```

The `forward` method in [TD3.py:25-28]() ensures actions are bounded within the environment's action space using tanh activation followed by scaling by `max_action`.

**Sources:** [TD3.py:14-28]()

### Twin Critic Networks

The `Critic` class implements the twin Q-networks that estimate state-action values. Unlike standard DDPG, TD3 maintains two separate Q-networks (Q1 and Q2) to reduce overestimation bias.

| Network | Architecture |
|---------|-------------|
| Q1 | `(state_dim + action_dim)` → 256 → 256 → 1 |
| Q2 | `(state_dim + action_dim)` → 256 → 256 → 1 |
| Input | Concatenated state-action pairs |
| Activation | ReLU (all layers) |

```mermaid
graph TB
    subgraph "Input Processing"
        A["state"] --> C["torch.cat([state, action], 1)"]
        B["action"] --> C
    end
    
    subgraph "Q1 Network"
        C --> D["l1: Linear(state+action, 256)"]
        D --> E["ReLU"]
        E --> F["l2: Linear(256, 256)"]
        F --> G["ReLU"] 
        G --> H["l3: Linear(256, 1)"]
        H --> I["q1"]
    end
    
    subgraph "Q2 Network"
        C --> J["l4: Linear(state+action, 256)"]
        J --> K["ReLU"]
        K --> L["l5: Linear(256, 256)"]
        L --> M["ReLU"]
        M --> N["l6: Linear(256, 1)"]
        N --> O["q2"]
    end
    
    I --> P["return q1, q2"]
    O --> P
```

The `forward` method in [TD3.py:46-56]() returns both Q-values simultaneously, while the `Q1` method in [TD3.py:59-65]() provides access to only the first critic for actor training.

**Sources:** [TD3.py:31-66]()

## Training Process and Key Improvements

### TD3 Enhancement Implementation

TD3 incorporates three critical improvements over DDPG to address training instability and overestimation bias:

| Enhancement | Implementation | Purpose |
|-------------|----------------|---------|
| **Twin Critics** | Two Q-networks, minimum used for target | Reduce overestimation bias |
| **Delayed Policy Updates** | Actor updated every `policy_freq` steps | Reduce policy-value coupling |
| **Target Policy Smoothing** | Noise added to target actions | Smooth value estimates |

### Training Loop Details

The `train` method in [TD3.py:104-153]() implements the complete TD3 training procedure:

```mermaid
graph TD
    A["TD3.train()"] --> B["Sample replay_buffer"]
    B --> C["Target Action Computation"]
    
    subgraph "Target Policy Smoothing"
        C --> D["actor_target(next_state)"]
        D --> E["+ clipped_noise"]
        E --> F["clamp(-max_action, max_action)"]
    end
    
    subgraph "Twin Critic Target"
        F --> G["critic_target(next_state, next_action)"]
        G --> H["target_Q = min(target_Q1, target_Q2)"]
        H --> I["target_Q = reward + discount * target_Q"]
    end
    
    subgraph "Critic Update"
        I --> J["current_Q1, current_Q2 = critic(state, action)"]
        J --> K["critic_loss = MSE(Q1, target) + MSE(Q2, target)"]
        K --> L["critic_optimizer.step()"]
    end
    
    subgraph "Delayed Actor Update"
        L --> M["total_it % policy_freq == 0?"]
        M -->|"Yes"| N["actor_loss = -critic.Q1(state, actor(state)).mean()"]
        M -->|"No"| O["Skip Actor Update"]
        N --> P["actor_optimizer.step()"]
        P --> Q["Update Target Networks"]
    end
```

### Hyperparameter Configuration

The `__init__` method in [TD3.py:69-96]() establishes the default hyperparameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `discount` | 0.99 | Discount factor for future rewards |
| `tau` | 0.005 | Soft update rate for target networks |
| `policy_noise` | 0.2 | Standard deviation for target policy smoothing |
| `noise_clip` | 0.5 | Clipping range for target noise |
| `policy_freq` | 2 | Frequency of delayed policy updates |
| Learning Rate | 3e-4 | Adam optimizer learning rate (both networks) |

**Sources:** [TD3.py:104-153](), [TD3.py:69-96]()

## Implementation Details

### Action Selection

The `select_action` method in [TD3.py:99-101]() provides deterministic action selection for policy evaluation:

```python
# Converts state to tensor, passes through actor network, returns numpy array
state = torch.FloatTensor(state.reshape(1, -1)).to(device)
return self.actor(state).cpu().data.numpy().flatten()
```

### Model Persistence

The TD3 class provides complete model serialization through `save` and `load` methods:

- `save` method [TD3.py:155-160](): Saves actor, critic, and optimizer states
- `load` method [TD3.py:163-170](): Restores models and recreates target networks

```mermaid
graph LR
    subgraph "Save Operation"
        A["TD3.save()"] --> B["critic.state_dict()"]
        A --> C["critic_optimizer.state_dict()"]
        A --> D["actor.state_dict()"]
        A --> E["actor_optimizer.state_dict()"]
    end
    
    subgraph "Load Operation"
        F["TD3.load()"] --> G["Load States"]
        G --> H["copy.deepcopy(critic)"]
        G --> I["copy.deepcopy(actor)"]
        H --> J["critic_target"]
        I --> K["actor_target"]
    end
```

### Device Management

The implementation automatically detects and utilizes CUDA when available through the global `device` variable defined in [TD3.py:8](), ensuring efficient GPU acceleration for neural network operations.

**Sources:** [TD3.py:99-101](), [TD3.py:155-170](), [TD3.py:8]()

---

# Page: DDPG Variants

# DDPG Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG.py](DDPG.py)
- [OurDDPG.py](OurDDPG.py)

</details>



This document covers the two Deep Deterministic Policy Gradients (DDPG) implementations provided in the repository for comparison with the main TD3 algorithm. These variants serve as baseline implementations to demonstrate the improvements achieved by TD3's enhancements.

For detailed information about the TD3 algorithm itself, see [TD3 Algorithm](#2.1). For the training pipeline that orchestrates these algorithms, see [Training Pipeline](#3.1).

## Overview

The repository includes two DDPG variants that implement the actor-critic reinforcement learning algorithm with different architectural and hyperparameter configurations:

| Implementation | File | Purpose |
|---|---|---|
| Baseline DDPG | `DDPG.py` | Standard DDPG implementation for general comparison |
| Paper-Specific DDPG | `OurDDPG.py` | Re-tuned variant optimized for TD3 paper experiments |

Both implementations follow the same algorithmic structure but differ significantly in network architectures, hyperparameters, and optimization settings.

**Sources:** [DDPG.py:10-12](), [OurDDPG.py:10-11]()

## Implementation Architecture

```mermaid
graph TD
    subgraph "DDPG Baseline (DDPG.py)"
        A[Actor] --> B["state_dim -> 400 -> 300 -> action_dim"]
        C[Critic] --> D["state -> 400, concat action -> 300 -> 1"]
        E[DDPG] --> F["lr=1e-4, tau=0.001, batch=64"]
    end
    
    subgraph "Paper-Specific DDPG (OurDDPG.py)"
        G[Actor] --> H["state_dim -> 256 -> 256 -> action_dim"]
        I[Critic] --> J["concat(state,action) -> 256 -> 256 -> 1"]
        K[DDPG] --> L["lr=3e-4, tau=0.005, batch=256"]
    end
    
    subgraph "Common Interface"
        M[select_action] --> N["state -> action"]
        O[train] --> P["replay_buffer -> loss updates"]
        Q[save/load] --> R["model persistence"]
    end
    
    A --> M
    G --> M
    C --> O
    I --> O
    E --> Q
    K --> Q
```

Both implementations provide identical public interfaces through the `select_action`, `train`, `save`, and `load` methods, ensuring interchangeability in the training pipeline.

**Sources:** [DDPG.py:15-44](), [OurDDPG.py:14-43](), [DDPG.py:47-116](), [OurDDPG.py:46-115]()

## Network Architecture Differences

### Actor Networks

```mermaid
graph LR
    subgraph "Baseline DDPG Actor"
        A1["state"] --> B1["Linear(state_dim, 400)"]
        B1 --> C1["ReLU"]
        C1 --> D1["Linear(400, 300)"]
        D1 --> E1["ReLU"]
        E1 --> F1["Linear(300, action_dim)"]
        F1 --> G1["tanh * max_action"]
    end
    
    subgraph "OurDDPG Actor"
        A2["state"] --> B2["Linear(state_dim, 256)"]
        B2 --> C2["ReLU"]
        C2 --> D2["Linear(256, 256)"]
        D2 --> E2["ReLU"]
        E2 --> F2["Linear(256, action_dim)"]
        F2 --> G2["tanh * max_action"]
    end
```

The baseline DDPG uses larger hidden layers (400, 300) following the original paper specifications, while OurDDPG uses uniform 256-unit layers for computational efficiency.

**Sources:** [DDPG.py:19-21](), [OurDDPG.py:18-20]()

### Critic Networks

```mermaid
graph TD
    subgraph "Baseline DDPG Critic"
        A1["state"] --> B1["Linear(state_dim, 400)"]
        B1 --> C1["ReLU"]
        C1 --> D1["concat with action"]
        A1_action["action"] --> D1
        D1 --> E1["Linear(400+action_dim, 300)"]
        E1 --> F1["ReLU"]
        F1 --> G1["Linear(300, 1)"]
    end
    
    subgraph "OurDDPG Critic"
        A2["state"] --> B2["concat with action"]
        A2_action["action"] --> B2
        B2 --> C2["Linear(state_dim+action_dim, 256)"]
        C2 --> D2["ReLU"]
        D2 --> E2["Linear(256, 256)"]
        E2 --> F2["ReLU"]
        F2 --> G2["Linear(256, 1)"]
    end
```

The key architectural difference lies in action integration: baseline DDPG processes state through the first layer before concatenating with action, while OurDDPG concatenates state and action immediately.

**Sources:** [DDPG.py:36-38](), [DDPG.py:41-44](), [OurDDPG.py:35-37](), [OurDDPG.py:40-43]()

## Hyperparameter Comparison

| Parameter | Baseline DDPG | OurDDPG | Impact |
|---|---|---|---|
| Actor Learning Rate | `1e-4` | `3e-4` | Higher learning rate for faster policy updates |
| Critic Learning Rate | `1e-4` | `3e-4` | Higher learning rate for faster value updates |
| Weight Decay | `1e-2` | None | Regularization vs. capacity |
| Target Update Rate (`tau`) | `0.001` | `0.005` | Faster target network updates |
| Batch Size | `64` | `256` | Larger batches for stable gradients |
| Discount Factor | `0.99` | `0.99` | Identical future reward weighting |

**Sources:** [DDPG.py:48-58](), [OurDDPG.py:47-57](), [DDPG.py:66](), [OurDDPG.py:65]()

## Training Implementation

Both implementations follow identical training procedures with the same algorithmic steps:

```mermaid
flowchart TD
    A["replay_buffer.sample(batch_size)"] --> B["state, action, next_state, reward, not_done"]
    B --> C["target_Q = critic_target(next_state, actor_target(next_state))"]
    C --> D["target_Q = reward + discount * target_Q * not_done"]
    D --> E["current_Q = critic(state, action)"]
    E --> F["critic_loss = MSE(current_Q, target_Q)"]
    F --> G["critic_optimizer.step()"]
    G --> H["actor_loss = -critic(state, actor(state)).mean()"]
    H --> I["actor_optimizer.step()"]
    I --> J["Soft update target networks"]
```

The training loop updates critic and actor networks simultaneously, followed by soft updates to target networks using the respective `tau` values.

**Sources:** [DDPG.py:66-98](), [OurDDPG.py:65-97]()

## Usage Context

### Baseline DDPG (`DDPG.py`)
- **Purpose**: Reference implementation for general DDPG comparison
- **Characteristics**: Conservative hyperparameters, weight regularization
- **Note**: Explicitly marked as "Not the implementation used in the TD3 paper"
- **Use Case**: Baseline comparison for academic benchmarking

### OurDDPG (`OurDDPG.py`)
- **Purpose**: Paper-specific implementation optimized for TD3 experiments
- **Characteristics**: Aggressive hyperparameters, larger batch sizes
- **Note**: "Re-tuned version" designed for fair TD3 comparison
- **Use Case**: Direct comparison baseline in TD3 evaluation

Both variants can be selected through the training pipeline's `--policy` parameter, allowing researchers to compare TD3 performance against different DDPG baselines.

**Sources:** [DDPG.py:12](), [OurDDPG.py:10]()

---

# Page: Training and Experimentation

# Training and Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [run_experiments.sh](run_experiments.sh)

</details>



This document covers the training infrastructure, experiment management, and data collection systems that enable reproducible reinforcement learning research in the TD3 repository. It explains how training runs are orchestrated, how policies are evaluated, and how experimental results are systematically collected and stored.

For detailed implementation of the core training loop, see [Training Pipeline](#3.1). For automated experiment orchestration across multiple environments and seeds, see [Experiment Management](#3.2). For information about result storage formats and data organization, see [Results and Data Format](#3.3).

## System Architecture Overview

The training and experimentation system consists of three main components that work together to enable systematic reinforcement learning research:

### Training System Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["main.py CLI"] --> ARGS["argparse.ArgumentParser"]
        ARGS --> CONFIG["args namespace"]
    end
    
    subgraph "Policy Selection System"
        CONFIG --> POLICY_SELECT["Policy Selection Logic"]
        POLICY_SELECT --> TD3_INIT["TD3.TD3(**kwargs)"]
        POLICY_SELECT --> DDPG_INIT["DDPG.DDPG(**kwargs)"]
        POLICY_SELECT --> OURDDPG_INIT["OurDDPG.DDPG(**kwargs)"]
    end
    
    subgraph "Training Infrastructure"
        ENV_SETUP["gym.make(args.env)"] --> REPLAY["utils.ReplayBuffer"]
        REPLAY --> TRAINING_LOOP["Training Loop (t=0 to max_timesteps)"]
        TD3_INIT --> TRAINING_LOOP
        DDPG_INIT --> TRAINING_LOOP
        OURDDPG_INIT --> TRAINING_LOOP
    end
    
    subgraph "Evaluation System"
        TRAINING_LOOP --> EVAL_CHECK["(t + 1) % args.eval_freq == 0"]
        EVAL_CHECK --> EVAL_POLICY["eval_policy()"]
        EVAL_POLICY --> RESULTS_SAVE["np.save('./results/{file_name}')"]
    end
```

Sources: [main.py:35-153]()

### Core Training Components

The training system is built around several key components that handle different aspects of the reinforcement learning process:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `main.py` | [main.py:35-153]() | Main training orchestration and command-line interface |
| `eval_policy()` | [main.py:13-32]() | Policy evaluation with fixed seed environments |
| `ReplayBuffer` | [utils.py]() via [main.py:102]() | Experience storage for off-policy learning |
| Policy classes | [TD3.py](), [DDPG.py](), [OurDDPG.py]() | Algorithm implementations |
| `run_experiments.sh` | [run_experiments.sh:1-49]() | Automated experiment orchestration |

## Training Loop Implementation

The core training process follows a structured loop that balances exploration, learning, and evaluation:

### Training Loop Flow

```mermaid
flowchart TD
    START["Training Start"] --> INIT_EVAL["evaluations = [eval_policy()]"]
    INIT_EVAL --> RESET_ENV["state, done = env.reset(), False"]
    RESET_ENV --> TIMESTEP_LOOP["for t in range(max_timesteps)"]
    
    TIMESTEP_LOOP --> ACTION_SELECT{"t < start_timesteps?"}
    ACTION_SELECT -->|"Yes"| RANDOM_ACTION["action = env.action_space.sample()"]
    ACTION_SELECT -->|"No"| POLICY_ACTION["action = policy.select_action() + noise"]
    
    RANDOM_ACTION --> ENV_STEP["next_state, reward, done = env.step(action)"]
    POLICY_ACTION --> ENV_STEP
    
    ENV_STEP --> BUFFER_ADD["replay_buffer.add(state, action, next_state, reward, done_bool)"]
    BUFFER_ADD --> TRAIN_CHECK{"t >= start_timesteps?"}
    
    TRAIN_CHECK -->|"Yes"| POLICY_TRAIN["policy.train(replay_buffer, batch_size)"]
    TRAIN_CHECK -->|"No"| EPISODE_CHECK
    POLICY_TRAIN --> EPISODE_CHECK
    
    EPISODE_CHECK{"done?"} -->|"Yes"| EPISODE_RESET["Reset episode variables"]
    EPISODE_CHECK -->|"No"| EVAL_CHECK
    EPISODE_RESET --> EVAL_CHECK
    
    EVAL_CHECK{"(t + 1) % eval_freq == 0?"} -->|"Yes"| EVAL_RUN["eval_policy()"]
    EVAL_CHECK -->|"No"| CONTINUE_CHECK
    
    EVAL_RUN --> SAVE_RESULTS["np.save(f'./results/{file_name}', evaluations)"]
    SAVE_RESULTS --> MODEL_SAVE_CHECK{"save_model?"}
    MODEL_SAVE_CHECK -->|"Yes"| SAVE_MODEL["policy.save(f'./models/{file_name}')"]
    MODEL_SAVE_CHECK -->|"No"| CONTINUE_CHECK
    SAVE_MODEL --> CONTINUE_CHECK
    
    CONTINUE_CHECK{"t < max_timesteps?"} -->|"Yes"| TIMESTEP_LOOP
    CONTINUE_CHECK -->|"No"| END["Training Complete"]
```

Sources: [main.py:107-153]()

## Command-Line Interface

The system provides extensive configuration options through command-line arguments, enabling flexible experimentation:

### Key Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--policy` | "TD3" | Algorithm selection (TD3, DDPG, OurDDPG) |
| `--env` | "HalfCheetah-v2" | OpenAI Gym environment name |
| `--seed` | 0 | Random seed for reproducibility |
| `--start_timesteps` | 25000 | Initial random exploration period |
| `--eval_freq` | 5000 | Evaluation interval in timesteps |
| `--max_timesteps` | 1000000 | Total training duration |
| `--batch_size` | 256 | Training batch size |
| `--save_model` | False | Enable model checkpointing |

Sources: [main.py:37-52]()

The command-line interface supports both individual training runs and integration with automated experiment scripts. Environment-specific parameters are automatically configured based on the selected environment type.

## Policy Evaluation System

The evaluation system provides standardized performance measurement across all algorithms and environments:

### Evaluation Process

```mermaid
graph TD
    EVAL_START["eval_policy() called"] --> EVAL_ENV["eval_env = gym.make(env_name)"]
    EVAL_ENV --> SEED_SET["eval_env.seed(seed + 100)"]
    SEED_SET --> INIT_VARS["avg_reward = 0, episode_count = 0"]
    
    INIT_VARS --> EPISODE_LOOP["for _ in range(eval_episodes=10)"]
    EPISODE_LOOP --> EPISODE_RESET["state, done = eval_env.reset(), False"]
    EPISODE_RESET --> STEP_LOOP["while not done"]
    
    STEP_LOOP --> SELECT_ACTION["action = policy.select_action(state)"]
    SELECT_ACTION --> ENV_STEP["state, reward, done = eval_env.step(action)"]
    ENV_STEP --> REWARD_ACCUM["avg_reward += reward"]
    REWARD_ACCUM --> STEP_LOOP
    
    STEP_LOOP --> EPISODE_COMPLETE["Episode Complete"]
    EPISODE_COMPLETE --> MORE_EPISODES{"More episodes?"}
    MORE_EPISODES -->|"Yes"| EPISODE_LOOP
    MORE_EPISODES -->|"No"| CALC_AVG["avg_reward /= eval_episodes"]
    
    CALC_AVG --> PRINT_RESULT["Print evaluation result"]
    PRINT_RESULT --> RETURN_REWARD["return avg_reward"]
```

Sources: [main.py:13-32]()

The evaluation system ensures consistent performance measurement by:
- Using a fixed seed offset (`seed + 100`) for deterministic evaluation environments
- Running exactly 10 episodes per evaluation
- Using pure exploitation (no exploration noise) during evaluation
- Averaging rewards across all evaluation episodes

## Experiment Orchestration

The automated experiment system runs comprehensive evaluations across multiple environments and random seeds:

### Experiment Structure

```mermaid
graph TB
    SCRIPT_START["run_experiments.sh execution"] --> SEED_LOOP["for i in 0 to 9"]
    
    SEED_LOOP --> CONTINUOUS_ENVS["Continuous Control Environments"]
    CONTINUOUS_ENVS --> HALFCHEETAH["HalfCheetah-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> HOPPER["Hopper-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> WALKER["Walker2d-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> ANT["Ant-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> HUMANOID["Humanoid-v3 (seed=$i)"]
    
    SEED_LOOP --> CLASSIC_ENVS["Classic Control Environments"]
    CLASSIC_ENVS --> INV_PENDULUM["InvertedPendulum-v2 (seed=$i, start_timesteps=1000)"]
    CLASSIC_ENVS --> INV_DOUBLE["InvertedDoublePendulum-v2 (seed=$i, start_timesteps=1000)"]
    CLASSIC_ENVS --> REACHER["Reacher-v2 (seed=$i, start_timesteps=1000)"]
    
    HALFCHEETAH --> RESULTS_SAVE["Results saved to ./results/"]
    HOPPER --> RESULTS_SAVE
    WALKER --> RESULTS_SAVE
    ANT --> RESULTS_SAVE
    HUMANOID --> RESULTS_SAVE
    INV_PENDULUM --> RESULTS_SAVE
    INV_DOUBLE --> RESULTS_SAVE
    REACHER --> RESULTS_SAVE
```

Sources: [run_experiments.sh:5-49]()

The orchestration script generates 80 total experiments (8 environments × 10 seeds) and automatically handles environment-specific parameter adjustments, such as reduced `start_timesteps` for simpler control tasks.

## Data Collection and Storage

The system implements systematic data collection for scientific analysis and reproducibility:

### Results Storage Pattern

Training results are automatically saved at regular intervals following a structured naming convention:

- **File naming**: `{policy}_{environment}_{seed}.npy` (e.g., `TD3_HalfCheetah-v3_0.npy`)
- **Storage location**: `./results/` directory
- **Data format**: NumPy arrays containing evaluation scores
- **Update frequency**: Every `eval_freq` timesteps (default: 5000)

The evaluation data structure contains exactly 201 data points per experiment (initial evaluation plus 200 evaluations at 5000-timestep intervals over 1 million timesteps), enabling standardized performance analysis across different algorithms and environments.

Sources: [main.py:149-152](), [main.py:55](), [main.py:105]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This document explains the core training pipeline implemented in `main.py`, which orchestrates the entire reinforcement learning training process. It covers the command-line interface, environment initialization, the main training loop, policy evaluation, and data persistence mechanisms that enable reproducible RL experiments.

For information about the specific algorithm implementations used by this pipeline, see [Algorithm Implementations](#2). For details about automated experiment orchestration across multiple runs, see [Experiment Management](#3.2).

## Overview and Configuration

The training pipeline is controlled through a comprehensive command-line interface that accepts 13 different parameters to configure all aspects of the training process. The main entry point processes these arguments and initializes the appropriate components based on the selected configuration.

### Command-Line Interface

The pipeline accepts the following key configuration parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--policy` | TD3 | Algorithm selection (TD3, DDPG, OurDDPG) |
| `--env` | HalfCheetah-v2 | OpenAI Gym environment name |
| `--seed` | 0 | Random seed for reproducibility |
| `--start_timesteps` | 25000 | Initial random exploration period |
| `--eval_freq` | 5000 | Evaluation frequency in timesteps |
| `--max_timesteps` | 1000000 | Total training timesteps |
| `--batch_size` | 256 | Training batch size |
| `--expl_noise` | 0.1 | Exploration noise standard deviation |

**Training Pipeline Configuration Flow**
```mermaid
flowchart TD
    A["argparse.ArgumentParser()"] --> B["Command Line Arguments"]
    B --> C["args.parse_args()"]
    C --> D["file_name = f'{policy}_{env}_{seed}'"]
    D --> E["Directory Creation"]
    E --> F["./results/"]
    E --> G["./models/"]
    F --> H["Environment Setup"]
    G --> H
    H --> I["gym.make(args.env)"]
    I --> J["Seed Configuration"]
    J --> K["env.seed(args.seed)"]
    J --> L["torch.manual_seed(args.seed)"]
    J --> M["np.random.seed(args.seed)"]
```

Sources: [main.py:37-76]()

## Environment and Agent Initialization

The initialization phase establishes the training environment, extracts dimensional parameters, and instantiates the appropriate policy based on the selected algorithm. This phase ensures reproducible experiments through systematic seeding.

**Initialization Pipeline**
```mermaid
flowchart TD
    A["gym.make(args.env)"] --> B["Environment Seeding"]
    B --> C["state_dim = env.observation_space.shape[0]"]
    B --> D["action_dim = env.action_space.shape[0]"]
    B --> E["max_action = env.action_space.high[0]"]
    
    C --> F["kwargs Dictionary"]
    D --> F
    E --> F
    F --> G["args.discount"]
    F --> H["args.tau"]
    
    F --> I{"Policy Selection"}
    I -->|"TD3"| J["TD3.TD3(**kwargs)"]
    I -->|"OurDDPG"| K["OurDDPG.DDPG(**kwargs)"]
    I -->|"DDPG"| L["DDPG.DDPG(**kwargs)"]
    
    J --> M["ReplayBuffer Initialization"]
    K --> M
    L --> M
    M --> N["utils.ReplayBuffer(state_dim, action_dim)"]
```

The TD3 policy receives additional parameters for target policy smoothing, including `policy_noise` and `noise_clip` scaled by `max_action`, and the `policy_freq` parameter for delayed updates.

Sources: [main.py:66-102]()

## Main Training Loop

The core training loop implements a standard off-policy RL training procedure with distinct exploration and exploitation phases, periodic evaluation, and experience replay.

**Training Loop Structure**
```mermaid
flowchart TD
    A["for t in range(max_timesteps)"] --> B{"t < start_timesteps?"}
    B -->|"Yes"| C["action = env.action_space.sample()"]
    B -->|"No"| D["action = policy.select_action(state) + noise"]
    
    C --> E["Environment Step"]
    D --> E
    E --> F["next_state, reward, done = env.step(action)"]
    F --> G["replay_buffer.add(state, action, next_state, reward, done_bool)"]
    
    G --> H["state = next_state"]
    H --> I["episode_reward += reward"]
    I --> J{"t >= start_timesteps?"}
    
    J -->|"Yes"| K["policy.train(replay_buffer, batch_size)"]
    J -->|"No"| L{"done?"}
    K --> L
    
    L -->|"Yes"| M["Episode Reset"]
    L -->|"No"| N{"(t + 1) % eval_freq == 0?"}
    
    M --> O["env.reset()"]
    O --> P["Print Episode Stats"]
    P --> N
    
    N -->|"Yes"| Q["eval_policy()"]
    N -->|"No"| R["Continue Loop"]
    Q --> S["Save Results"]
    S --> R
```

The training loop implements several key mechanisms:

- **Exploration Phase**: Random actions for the first `start_timesteps` to populate the replay buffer
- **Exploitation Phase**: Policy-generated actions with Gaussian exploration noise
- **Experience Storage**: All transitions stored in replay buffer regardless of phase
- **Learning**: Policy training begins only after sufficient data collection
- **Episode Management**: Proper episode termination and environment reset handling

Sources: [main.py:112-152]()

## Policy Evaluation System

The evaluation system provides unbiased performance measurement through deterministic policy evaluation on a separate environment instance with a fixed seed offset.

**Evaluation Process Flow**
```mermaid
flowchart TD
    A["eval_policy(policy, env_name, seed, eval_episodes=10)"] --> B["eval_env = gym.make(env_name)"]
    B --> C["eval_env.seed(seed + 100)"]
    C --> D["avg_reward = 0.0"]
    
    D --> E["for _ in range(eval_episodes)"]
    E --> F["state, done = eval_env.reset(), False"]
    F --> G["while not done:"]
    
    G --> H["action = policy.select_action(np.array(state))"]
    H --> I["state, reward, done = eval_env.step(action)"]
    I --> J["avg_reward += reward"]
    J --> K{"Episode Complete?"}
    
    K -->|"No"| G
    K -->|"Yes"| L{"All Episodes Done?"}
    L -->|"No"| F
    L -->|"Yes"| M["avg_reward /= eval_episodes"]
    
    M --> N["Print Results"]
    N --> O["return avg_reward"]
```

Key evaluation characteristics:
- **Deterministic Actions**: No exploration noise during evaluation
- **Fixed Seed**: Evaluation environment uses `seed + 100` for consistency
- **Multiple Episodes**: Default 10 episodes per evaluation for statistical reliability
- **Separate Environment**: Independent environment instance prevents training data contamination

Sources: [main.py:13-32]()

## Data Persistence and Model Management

The pipeline implements systematic data persistence for both training results and trained models, enabling experiment reproducibility and analysis.

### Results Storage

Training progress is continuously saved as NumPy arrays containing evaluation scores:

```mermaid
flowchart LR
    A["evaluations = [initial_eval]"] --> B["Training Loop"]
    B --> C["Periodic Evaluation"]
    C --> D["evaluations.append(eval_score)"]
    D --> E["np.save(f'./results/{file_name}', evaluations)"]
    E --> F["learning_curves/ Directory"]
```

The `file_name` follows the pattern `{policy}_{env}_{seed}`, ensuring unique identification for each experiment configuration.

### Model Checkpointing

When `save_model` is enabled, the pipeline saves model parameters at each evaluation point:

```mermaid
flowchart LR
    A["args.save_model"] --> B{"Model Saving Enabled?"}
    B -->|"Yes"| C["policy.save(f'./models/{file_name}')"]
    B -->|"No"| D["Skip Model Save"]
    C --> E["Model Persistence"]
```

The system also supports model loading through the `load_model` parameter, enabling training continuation or inference from pre-trained models.

Sources: [main.py:60-64](), [main.py:98-100](), [main.py:149-152]()

## Training Lifecycle Management

The pipeline implements comprehensive episode and timestep tracking with proper environment reset handling:

| Variable | Purpose |
|----------|---------|
| `episode_reward` | Accumulates reward within current episode |
| `episode_timesteps` | Counts steps in current episode |
| `episode_num` | Global episode counter |
| `t` | Global timestep counter |

The `done_bool` calculation handles infinite horizon environments by setting the terminal flag to 0 when episodes end due to time limits rather than true termination conditions, following standard RL practice for continuous control tasks.

Sources: [main.py:107-146]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_experiments.sh](run_experiments.sh)

</details>



This document covers the automated experiment orchestration system that enables systematic and reproducible reinforcement learning research across multiple environments and random seeds. The experiment management system is responsible for coordinating training runs, ensuring reproducibility, and organizing experimental configurations.

For information about the training pipeline itself, see [Training Pipeline](#3.1). For details about how results are stored and organized, see [Results and Data Format](#3.3).

## Orchestration System Overview

The experiment management system is centered around the `run_experiments.sh` script, which serves as the primary orchestration tool for running systematic experiments. This script implements a comprehensive experimental design that executes the TD3 algorithm across multiple environments with different random seeds to ensure statistical reliability.

### Experiment Execution Flow

```mermaid
flowchart TD
    A["run_experiments.sh"] --> B["Loop: i=0 to 9"]
    B --> C["Environment Sequence"]
    
    C --> D["HalfCheetah-v3"]
    C --> E["Hopper-v3"] 
    C --> F["Walker2d-v3"]
    C --> G["Ant-v3"]
    C --> H["Humanoid-v3"]
    C --> I["InvertedPendulum-v2"]
    C --> J["InvertedDoublePendulum-v2"]
    C --> K["Reacher-v2"]
    
    D --> L["python main.py --policy TD3 --env HalfCheetah-v3 --seed $i"]
    E --> M["python main.py --policy TD3 --env Hopper-v3 --seed $i"]
    F --> N["python main.py --policy TD3 --env Walker2d-v3 --seed $i"]
    G --> O["python main.py --policy TD3 --env Ant-v3 --seed $i"]
    H --> P["python main.py --policy TD3 --env Humanoid-v3 --seed $i"]
    I --> Q["python main.py --policy TD3 --env InvertedPendulum-v2 --seed $i --start_timesteps 1000"]
    J --> R["python main.py --policy TD3 --env InvertedDoublePendulum-v2 --seed $i --start_timesteps 1000"]
    K --> S["python main.py --policy TD3 --env Reacher-v2 --seed $i --start_timesteps 1000"]
    
    L --> T["Training Results"]
    M --> T
    N --> T
    O --> T
    P --> T
    Q --> T
    R --> T
    S --> T
    
    T --> U["learning_curves/ directory"]
```

Sources: [run_experiments.sh:1-50]()

## Environment Configuration

The experiment management system organizes environments into two distinct categories based on their training requirements and characteristics.

### Environment Categories and Parameters

| Environment Category | Environments | Special Parameters | Line References |
|---------------------|--------------|-------------------|----------------|
| **Continuous Control** | HalfCheetah-v3, Hopper-v3, Walker2d-v3, Ant-v3, Humanoid-v3 | Default parameters | [run_experiments.sh:7-30]() |
| **Classic Control** | InvertedPendulum-v2, InvertedDoublePendulum-v2, Reacher-v2 | `--start_timesteps 1000` | [run_experiments.sh:32-49]() |

### Environment-Specific Configuration Logic

```mermaid
graph TD
    A["Environment Selection"] --> B{"Environment Type?"}
    
    B -->|"Continuous Control"| C["Standard Configuration"]
    B -->|"Classic Control"| D["Modified Configuration"]
    
    C --> E["HalfCheetah-v3<br/>Hopper-v3<br/>Walker2d-v3<br/>Ant-v3<br/>Humanoid-v3"]
    D --> F["InvertedPendulum-v2<br/>InvertedDoublePendulum-v2<br/>Reacher-v2"]
    
    E --> G["--policy TD3<br/>--seed $i<br/>Default start_timesteps"]
    F --> H["--policy TD3<br/>--seed $i<br/>--start_timesteps 1000"]
    
    G --> I["main.py execution"]
    H --> I
```

Sources: [run_experiments.sh:7-49]()

The differentiation between continuous control and classic control environments reflects their different complexity levels and training requirements. Classic control environments require fewer initial random timesteps (`start_timesteps 1000`) compared to the default value used for continuous control environments.

## Reproducibility and Seeding Strategy

The experiment management system implements a systematic seeding strategy to ensure reproducible results and enable statistical analysis of algorithm performance.

### Seeding Implementation

```mermaid
graph LR
    A["Seed Loop: i=0 to 9"] --> B["10 Random Seeds"]
    B --> C["8 Environments per Seed"]
    C --> D["80 Total Experiments"]
    
    D --> E["Statistical Reliability"]
    D --> F["Reproducible Results"]
    D --> G["Performance Variance Analysis"]
    
    subgraph "Seed Values"
        H["seed=0"] 
        I["seed=1"]
        J["seed=2"]
        K["..."]
        L["seed=9"]
    end
    
    B --> H
    B --> I  
    B --> J
    B --> K
    B --> L
```

Sources: [run_experiments.sh:5-6]()

The systematic use of seeds 0 through 9 enables:

- **Statistical Analysis**: Multiple runs per environment allow for mean and variance calculations
- **Reproducibility**: Fixed seed values ensure identical results across different execution environments  
- **Performance Evaluation**: Consistent comparison across different algorithm implementations
- **Research Validation**: Results can be independently verified by other researchers

## Integration with Training Pipeline

The experiment management system serves as a high-level orchestrator that interfaces with the core training pipeline through the `main.py` entry point.

### Command Generation and Execution

```mermaid
sequenceDiagram
    participant S as "run_experiments.sh"
    participant M as "main.py"
    participant T as "Training Pipeline"
    participant R as "Results Storage"
    
    loop "For each seed (0-9)"
        loop "For each environment (8 total)"
            S->>M: "python main.py --policy TD3 --env ENV --seed SEED [--start_timesteps 1000]"
            M->>T: "Initialize training with parameters"
            T->>T: "Execute training loop"
            T->>R: "Save learning curves"
            R-->>M: "Training complete"
            M-->>S: "Return to shell"
        end
    end
```

Sources: [run_experiments.sh:7-49]()

### Parameter Mapping

The experiment management system translates high-level experimental design into specific command-line arguments:

- `--policy "TD3"`: Specifies the algorithm implementation to use
- `--env`: Environment name (e.g., "HalfCheetah-v3", "InvertedPendulum-v2")  
- `--seed`: Random seed value for reproducibility
- `--start_timesteps`: Modified exploration period for classic control environments

This systematic parameter mapping ensures consistent experimental conditions while accommodating environment-specific requirements. The experiment management system abstracts the complexity of running multiple experiments while maintaining full control over the training parameters passed to the underlying training pipeline.

Sources: [run_experiments.sh:7-49]()

---

# Page: Results and Data Format

# Results and Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [learning_curves/Ant/TD3_Ant-v1_0.npy](learning_curves/Ant/TD3_Ant-v1_0.npy)
- [learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy](learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy)
- [learning_curves/Hopper/TD3_Hopper-v1_0.npy](learning_curves/Hopper/TD3_Hopper-v1_0.npy)

</details>



This document explains how training results are stored, organized, and formatted in the TD3 repository. It covers the NumPy array data format, directory structure, and how evaluation data is generated during training. For information about the training process that generates these results, see [Training Pipeline](#3.1). For details about experiment orchestration, see [Experiment Management](#3.2).

## Data Format Specification

All training results are stored as NumPy binary arrays (`.npy` files) containing evaluation rewards collected during training. Each experiment produces exactly 201 data points representing policy performance evaluations.

### NumPy Array Structure

```
Array Properties:
- Shape: (201,)  
- Data Type: float64
- Format: NumPy binary (.npy)
- Size: ~1.6KB per file
```

The arrays contain sequential evaluation scores where each value represents the average reward over 10 evaluation episodes at specific training checkpoints.

**Data Generation Pattern**
```mermaid
flowchart TD
    A["Training Start"] --> B["Initial Evaluation<br/>(timestep 0)"]
    B --> C["Training Phase<br/>(5000 timesteps)"]
    C --> D["Evaluation Checkpoint<br/>(every 5000 steps)"]
    D --> E["10 Episodes<br/>No Exploration"]
    E --> F["Average Reward<br/>Recorded"]
    F --> G{"200 Evaluations<br/>Complete?"}
    G -->|No| C
    G -->|Yes| H["Final Array<br/>(201 points)"]
    
    style H fill:#e8f5e8
```

Sources: [learning_curves/Ant/TD3_Ant-v1_0.npy:1-15](), [learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy:1-15](), [learning_curves/Hopper/TD3_Hopper-v1_0.npy:1-15]()

## File Organization Structure

Results are organized hierarchically by environment, algorithm, and random seed to enable systematic analysis and comparison.

### Directory Hierarchy

```mermaid
graph TD
    A["learning_curves/"] --> B["Environment Directories"]
    B --> C["Ant/"]
    B --> D["HalfCheetah/"]  
    B --> E["Hopper/"]
    B --> F["Walker2d/"]
    B --> G["Humanoid/"]
    B --> H["InvertedPendulum/"]
    B --> I["InvertedDoublePendulum/"]
    B --> J["Reacher/"]
    
    C --> K["TD3_Ant-v1_0.npy"]
    C --> L["TD3_Ant-v1_1.npy"]
    C --> M["TD3_Ant-v1_9.npy"]
    
    D --> N["TD3_HalfCheetah-v1_0.npy"]
    D --> O["TD3_HalfCheetah-v1_1.npy"]
    D --> P["TD3_HalfCheetah-v1_9.npy"]
    
    style A fill:#f3e5f5
    style K fill:#e8f5e8
    style N fill:#e8f5e8
```

### File Naming Convention

Files follow the pattern: `{ALGORITHM}_{ENVIRONMENT}_{SEED}.npy`

| Component | Description | Example Values |
|-----------|-------------|----------------|
| `ALGORITHM` | RL algorithm name | `TD3`, `DDPG`, `OurDDPG` |
| `ENVIRONMENT` | OpenAI Gym environment ID | `Ant-v1`, `HalfCheetah-v1` |
| `SEED` | Random seed index | `0`, `1`, `2`, ..., `9` |

**Complete File Examples:**
- `TD3_Ant-v1_0.npy` - TD3 on Ant environment, seed 0
- `TD3_HalfCheetah-v1_5.npy` - TD3 on HalfCheetah environment, seed 5
- `DDPG_Hopper-v1_9.npy` - DDPG on Hopper environment, seed 9

Sources: [learning_curves/Ant/TD3_Ant-v1_0.npy](), [learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy](), [learning_curves/Hopper/TD3_Hopper-v1_0.npy]()

## Data Interpretation and Timeline

Each array contains 201 evaluation points collected at regular intervals during training, providing a complete learning curve for analysis.

### Evaluation Timeline

```mermaid
gantt
    title "Evaluation Data Collection Timeline"
    dateFormat X
    axisFormat %s
    
    section "Training Progress"
    "Initial Eval" : 0, 1
    "Evaluation 1" : 5000, 5001  
    "Evaluation 2" : 10000, 10001
    "Evaluation 50" : 250000, 250001
    "Evaluation 100" : 500000, 500001
    "Evaluation 150" : 750000, 750001
    "Final Eval" : 1000000, 1000001
```

**Evaluation Schedule:**
- **Point 0:** Initial evaluation (timestep 0)
- **Points 1-200:** Every 5,000 training timesteps
- **Total Duration:** 1,000,000 timesteps
- **Evaluation Method:** 10 episodes without exploration noise

### Sample Data Analysis

Typical learning curves show different patterns across environments:

| Environment | Initial Score | Peak Performance | Learning Pattern |
|-------------|---------------|------------------|------------------|
| Ant | ~860 | ~2,800-3,200 | Steady improvement |
| HalfCheetah | ~-500 | ~9,000-12,000 | Rapid initial gains |
| Hopper | ~400 | ~3,500-3,800 | Plateau with spikes |

Sources: [learning_curves/Ant/TD3_Ant-v1_0.npy:2-15](), [learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy:2-13](), [learning_curves/Hopper/TD3_Hopper-v1_0.npy:2-18]()

## Integration with Training System

The results storage system integrates with the training pipeline to provide systematic data collection and reproducible experimental records.

### Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Training Process"
        A["main.py"] --> B["train() function"]
        B --> C["Evaluation Loop"]
        C --> D["eval_policy()"]
    end
    
    subgraph "Data Collection"
        D --> E["10 Episodes<br/>Average Reward"]
        E --> F["evaluations list"]
        F --> G["np.array()"]
    end
    
    subgraph "Storage System"  
        G --> H["learning_curves/<br/>directory"]
        H --> I["{algorithm}_{env}_{seed}.npy"]
        I --> J["np.save()"]
    end
    
    style A fill:#fff3e0
    style F fill:#e1f5fe
    style I fill:#e8f5e8
```

### Storage Implementation

The training system accumulates evaluation results in memory and saves them as NumPy arrays upon completion:

```python
# Conceptual data flow (not actual code)
evaluations = []  # Accumulates 201 evaluation scores
for timestep in range(0, max_timesteps, eval_freq):
    avg_reward = eval_policy(policy, env, episodes=10)
    evaluations.append(avg_reward)

# Final save operation  
np.save(f"learning_curves/{env_name}/{algorithm}_{env_name}_{seed}.npy", 
        np.array(evaluations))
```

This creates a complete experimental record enabling:
- **Reproducibility:** Fixed evaluation protocol across all experiments
- **Comparison:** Standardized format for algorithm benchmarking  
- **Analysis:** Statistical evaluation across multiple seeds
- **Visualization:** Direct plotting of learning curves

Sources: [learning_curves/Ant/TD3_Ant-v1_0.npy:1](), [learning_curves/HalfCheetah/TD3_HalfCheetah-v1_0.npy:1](), [learning_curves/Hopper/TD3_Hopper-v1_0.npy:1]()

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This page documents the utility classes and supporting infrastructure that enable the core reinforcement learning training functionality in the TD3 repository. These components provide essential services like experience storage, device management, and data handling that are used by all algorithm implementations.

For information about the main algorithm implementations that use these components, see [Algorithm Implementations](#2). For details about how these components integrate into the training process, see [Training Pipeline](#3.1).

## Overview

The supporting components in this repository provide the foundational infrastructure required for off-policy reinforcement learning. The primary component is the experience replay buffer, which stores and samples training data for the TD3, DDPG, and OurDDPG algorithms.

## ReplayBuffer Implementation

The `ReplayBuffer` class in [utils.py:5-40]() implements a circular buffer for storing and sampling experience tuples used in off-policy reinforcement learning algorithms. This buffer is essential for breaking temporal correlations in training data and enabling stable learning.

### Buffer Architecture

```mermaid
graph TD
    A["ReplayBuffer"] --> B["state[max_size, state_dim]"]
    A --> C["action[max_size, action_dim]"]
    A --> D["next_state[max_size, state_dim]"]
    A --> E["reward[max_size, 1]"]
    A --> F["not_done[max_size, 1]"]
    
    G["ptr: insertion_pointer"] --> H["Circular Buffer Logic"]
    I["size: current_fill_level"] --> H
    J["max_size: buffer_capacity"] --> H
    
    H --> K["add(state, action, next_state, reward, done)"]
    H --> L["sample(batch_size)"]
    
    M["device: torch.device"] --> N["CUDA Detection"]
    N --> O["Tensor Placement"]
    
    L --> P["Random Batch Sampling"]
    P --> Q["PyTorch Tensors"]
    Q --> O
```

Sources: [utils.py:5-40]()

### Data Storage and Management

The buffer maintains five synchronized arrays to store complete experience transitions:

| Array | Dimensions | Purpose |
|-------|------------|---------|
| `state` | `[max_size, state_dim]` | Current environment states |
| `action` | `[max_size, action_dim]` | Actions taken by the agent |
| `next_state` | `[max_size, state_dim]` | Resulting environment states |
| `reward` | `[max_size, 1]` | Rewards received from environment |
| `not_done` | `[max_size, 1]` | Terminal state indicators (inverted) |

The buffer uses a circular indexing scheme implemented in [utils.py:27-28]() where the `ptr` variable tracks the insertion position and wraps around when reaching `max_size`.

Sources: [utils.py:11-15](), [utils.py:27-28]()

### Experience Addition and Sampling

```mermaid
graph LR
    A["add(state, action, next_state, reward, done)"] --> B["Store at ptr position"]
    B --> C["ptr = (ptr + 1) % max_size"]
    C --> D["size = min(size + 1, max_size)"]
    
    E["sample(batch_size)"] --> F["Generate random indices"]
    F --> G["Extract batch data"]
    G --> H["Convert to PyTorch tensors"]
    H --> I["Move to device (CPU/CUDA)"]
    I --> J["Return tensor tuple"]
```

Sources: [utils.py:20-28](), [utils.py:31-40]()

The `add` method stores new experience tuples by:
1. Storing each component at the current `ptr` position [utils.py:21-25]()
2. Converting the `done` flag to `not_done` for training convenience [utils.py:25]()
3. Advancing the pointer with circular wrapping [utils.py:27]()
4. Updating the size counter up to the maximum capacity [utils.py:28]()

The `sample` method provides random batch sampling by:
1. Generating random indices within the current buffer size [utils.py:32]()
2. Extracting the corresponding data from all arrays [utils.py:34-39]()
3. Converting NumPy arrays to PyTorch tensors on the appropriate device [utils.py:35-39]()

## Device Management

The buffer automatically handles device placement for PyTorch tensors through the device detection mechanism in [utils.py:17]():

```python
self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
```

This ensures that sampled batches are automatically placed on GPU when available, enabling efficient neural network training without manual device management in the algorithm implementations.

Sources: [utils.py:17](), [utils.py:35-39]()

## Integration with Training Pipeline

```mermaid
graph TD
    A["Training Loop"] --> B["Environment Interaction"]
    B --> C["ReplayBuffer.add()"]
    C --> D["Experience Storage"]
    
    E["Agent Training"] --> F["ReplayBuffer.sample()"]
    F --> G["Batch Tensors"]
    G --> H["Neural Network Updates"]
    
    I["Algorithm Implementations"] --> J["TD3.train()"]
    I --> K["DDPG.train()"]
    I --> L["OurDDPG.train()"]
    
    J --> F
    K --> F
    L --> F
    
    M["Device Management"] --> N["CUDA Detection"]
    N --> O["Automatic Tensor Placement"]
    O --> G
```

Sources: [utils.py:5-40]()

The `ReplayBuffer` serves as the central data management component that bridges environment interaction with algorithm training. Each algorithm implementation creates a buffer instance and uses it to:

1. Store experience tuples collected during environment interaction
2. Sample random batches for training neural networks
3. Maintain temporal decorrelation essential for stable off-policy learning

The buffer's capacity of 1 million transitions (default `max_size=int(1e6)` in [utils.py:6]()) provides sufficient storage for extensive training while maintaining memory efficiency through the circular buffer design.

Sources: [utils.py:6](), [utils.py:20-40]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the utility classes and supporting infrastructure components that enable the core reinforcement learning functionality in the TD3 repository. The primary focus is on the `ReplayBuffer` implementation and device management utilities that support off-policy learning algorithms.

For information about how these utilities integrate with the training process, see [Training Pipeline](#3.1). For details about the specific algorithms that use these utilities, see [Algorithm Implementations](#2).

## ReplayBuffer Class Architecture

The `ReplayBuffer` class implements a circular experience replay buffer that stores and samples experience tuples for off-policy reinforcement learning algorithms. This component is essential for TD3, DDPG, and OurDDPG implementations as it enables learning from past experiences.

### ReplayBuffer Internal Structure

```mermaid
classDiagram
    class ReplayBuffer {
        +int max_size
        +int ptr
        +int size
        +ndarray state
        +ndarray action
        +ndarray next_state
        +ndarray reward
        +ndarray not_done
        +torch.device device
        +__init__(state_dim, action_dim, max_size)
        +add(state, action, next_state, reward, done)
        +sample(batch_size)
    }
    
    ReplayBuffer --> "uses" torch_device["torch.device"]
    ReplayBuffer --> "stores" numpy_arrays["NumPy Arrays"]
    
    note for ReplayBuffer "Circular buffer with\ndefault capacity 1M transitions"
    note for torch_device "Auto-detects CUDA/CPU"
    note for numpy_arrays "Pre-allocated for efficiency"
```

The `ReplayBuffer` class is implemented as a circular buffer with pre-allocated NumPy arrays for memory efficiency. It automatically handles device selection between CUDA and CPU based on availability.

**Sources:** [utils.py:5-18]()

### Experience Storage Schema

The replay buffer stores five components of each experience tuple:

| Component | Data Type | Shape | Purpose |
|-----------|-----------|-------|---------|
| `state` | `np.float32` | `(max_size, state_dim)` | Current state observations |
| `action` | `np.float32` | `(max_size, action_dim)` | Actions taken in current state |
| `next_state` | `np.float32` | `(max_size, state_dim)` | Resulting state after action |
| `reward` | `np.float32` | `(max_size, 1)` | Immediate reward received |
| `not_done` | `np.float32` | `(max_size, 1)` | Terminal state indicator (inverted) |

The `not_done` flag is stored as `1.0 - done` to facilitate direct multiplication in Bellman equation calculations without requiring additional boolean operations during training.

**Sources:** [utils.py:11-15](), [utils.py:20-25]()

## Memory Management Strategy

The `ReplayBuffer` implements a circular buffer strategy to maintain a fixed memory footprint while enabling continuous experience collection throughout training.

### Circular Buffer Implementation

```mermaid
flowchart TD
    A["add(s, a, s', r, done)"] --> B["Store at ptr index"]
    B --> C["ptr = (ptr + 1) % max_size"]
    C --> D["size = min(size + 1, max_size)"]
    D --> E["Buffer full?"]
    E -->|Yes| F["Overwrite oldest experience"]
    E -->|No| G["Expand buffer size"]
    F --> H["Experience stored"]
    G --> H
    
    I["sample(batch_size)"] --> J["Generate random indices"]
    J --> K["ind = np.random.randint(0, size, batch_size)"]
    K --> L["Extract batch data"]
    L --> M["Convert to torch.FloatTensor"]
    M --> N["Transfer to device"]
    N --> O["Return batch tuple"]
```

The circular buffer uses a pointer (`ptr`) that wraps around when it reaches `max_size`, ensuring the buffer never exceeds its allocated memory. The `size` attribute tracks the actual number of stored experiences up to the maximum capacity.

**Sources:** [utils.py:27-28](), [utils.py:31-32]()

### Sampling Strategy

The buffer implements uniform random sampling from stored experiences. This approach ensures that all stored experiences have equal probability of being selected for training, which is appropriate for off-policy algorithms like TD3 and DDPG.

```mermaid
graph LR
    A["Stored Experiences"] --> B["np.random.randint(0, size, batch_size)"]
    B --> C["Random Index Selection"]
    C --> D["Batch Assembly"]
    D --> E["Device Transfer"]
    E --> F["Return Tensors"]
    
    subgraph "Tensor Conversion"
        G["NumPy Arrays"] --> H["torch.FloatTensor"]
        H --> I["GPU/CPU Transfer"]
    end
    
    D --> G
```

**Sources:** [utils.py:31-39]()

## Device Management

The `ReplayBuffer` automatically detects and configures the appropriate compute device (CUDA GPU or CPU) during initialization. This device selection is then used for all tensor operations during sampling.

### Automatic Device Detection

```mermaid
graph TD
    A["ReplayBuffer.__init__()"] --> B["torch.cuda.is_available()"]
    B -->|True| C["self.device = 'cuda'"]
    B -->|False| D["self.device = 'cpu'"]
    C --> E["All tensors use GPU"]
    D --> F["All tensors use CPU"]
    
    G["sample() method"] --> H["Convert to FloatTensor"]
    H --> I["tensor.to(self.device)"]
    I --> J["Return device-appropriate tensors"]
```

The device selection occurs once during buffer initialization and is consistently applied to all sampled batches. This ensures that the replay buffer output tensors are always on the same device as the neural networks that will process them.

**Sources:** [utils.py:17](), [utils.py:35-39]()

## Integration with Training Pipeline

The `ReplayBuffer` serves as a critical component in the training pipeline, interfacing with all three algorithm implementations (TD3, DDPG, OurDDPG) to provide experience replay functionality.

### Algorithm Integration Pattern

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "RL Agent"
    participant Buffer as "ReplayBuffer"
    participant Networks as "Neural Networks"
    
    Env->>Agent: state, reward, done
    Agent->>Buffer: add(state, action, next_state, reward, done)
    
    Note over Agent: Training step
    Agent->>Buffer: sample(batch_size)
    Buffer->>Agent: batch_tensors
    Agent->>Networks: forward(batch_tensors)
    Networks->>Agent: loss_values
    Agent->>Networks: backward()
```

The replay buffer is instantiated once per training session and shared across all training iterations. Each algorithm follows the same pattern of adding experiences after environment interaction and sampling batches for network updates.

**Sources:** [utils.py:20-28](), [utils.py:31-39]()

### Default Configuration

The `ReplayBuffer` uses sensible defaults for continuous control tasks:

- **Buffer Size**: 1,000,000 transitions (1e6)
- **Sampling**: Uniform random without replacement
- **Memory Layout**: Contiguous NumPy arrays for cache efficiency
- **Device**: Automatic CUDA/CPU detection

These defaults are appropriate for the MuJoCo continuous control environments tested in the repository and can be modified through the constructor parameters if needed for different environments or experimental setups.

**Sources:** [utils.py:6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page provides a practical guide for setting up and running experiments with the TD3 (Twin Delayed Deep Deterministic Policy Gradients) repository. It covers installation requirements, basic usage patterns, command-line interface options, and how to interpret the experimental outputs.

For detailed information about the algorithm implementations, see [Algorithm Implementations](#2). For comprehensive documentation of the training pipeline and experiment management, see [Training and Experimentation](#3).

## Prerequisites and Dependencies

The TD3 repository requires specific versions of key dependencies to ensure reproducibility and compatibility with the research results.

### System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.7 | Base runtime environment |
| PyTorch | 1.2 | Neural network training and inference |
| OpenAI Gym | Latest | Environment interface and API |
| MuJoCo | Latest | Physics simulation for continuous control |
| NumPy | Latest | Data processing and result storage |

### Environment Setup

The system is designed to work with MuJoCo continuous control environments through the OpenAI Gym interface. Ensure MuJoCo is properly installed and licensed before proceeding with experiments.

Sources: [README.md:6]()

## Quick Start Guide

The repository provides two primary usage patterns: running complete experimental suites for research reproducibility, or executing single environment experiments for development and testing.

### Complete Experimental Suite

For reproducing the paper results across all environments and seeds:

```bash
./run_experiments.sh
```

This command executes the full experimental protocol with 10 random seeds across 8 different MuJoCo environments, generating comprehensive comparative data.

### Single Environment Experiments

For targeted experimentation on specific environments:

```bash
python main.py --env HalfCheetah-v2
```

This approach allows for focused testing and hyperparameter exploration on individual environments.

### Basic Workflow Diagram

```mermaid
flowchart TD
    A["User Input"] --> B{"Experiment Type?"}
    B -->|"Full Suite"| C["./run_experiments.sh"]
    B -->|"Single Environment"| D["python main.py"]
    
    C --> E["run_experiments.sh"]
    E --> F["Multiple main.py calls"]
    F --> G["8 environments × 10 seeds"]
    
    D --> H["main.py"]
    H --> I["Single experiment"]
    
    G --> J["learning_curves/*.npy"]
    I --> J
    J --> K["Results Analysis"]
    
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style J fill:#e8f5e8
```

Sources: [README.md:9-16](), [main.py:35-53]()

## Command Line Interface

The `main.py` script provides extensive configuration options through command-line arguments, enabling fine-tuned control over training parameters and experimental conditions.

### Core Configuration Arguments

```mermaid
graph TB
    subgraph "Algorithm Selection"
        A["--policy"] --> B["TD3 (default)"]
        A --> C["DDPG"]
        A --> D["OurDDPG"]
    end
    
    subgraph "Environment Configuration"
        E["--env"] --> F["HalfCheetah-v2 (default)"]
        E --> G["Ant-v2, Hopper-v2, etc."]
        H["--seed"] --> I["Random seed (default: 0)"]
    end
    
    subgraph "Training Parameters"
        J["--max_timesteps"] --> K["1e6 (default)"]
        L["--start_timesteps"] --> M["25e3 (default)"]
        N["--eval_freq"] --> O["5e3 (default)"]
        P["--batch_size"] --> Q["256 (default)"]
    end
    
    subgraph "Algorithm-Specific"
        R["--policy_noise"] --> S["0.2 (TD3 only)"]
        T["--noise_clip"] --> U["0.5 (TD3 only)"]
        V["--policy_freq"] --> W["2 (TD3 only)"]
    end
    
    style B fill:#e8f5e8
    style K fill:#f0f0f0
    style S fill:#fff3e0
```

### Argument Reference Table

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--policy` | str | "TD3" | Algorithm selection: TD3, DDPG, or OurDDPG |
| `--env` | str | "HalfCheetah-v2" | OpenAI Gym environment name |
| `--seed` | int | 0 | Random seed for reproducibility |
| `--start_timesteps` | int | 25000 | Initial random exploration steps |
| `--eval_freq` | int | 5000 | Evaluation frequency in timesteps |
| `--max_timesteps` | int | 1000000 | Maximum training timesteps |
| `--expl_noise` | float | 0.1 | Gaussian exploration noise standard deviation |
| `--batch_size` | int | 256 | Training batch size |
| `--discount` | float | 0.99 | Reward discount factor |
| `--tau` | float | 0.005 | Target network update rate |
| `--policy_noise` | float | 0.2 | Target policy smoothing noise (TD3) |
| `--noise_clip` | float | 0.5 | Target policy noise clipping range (TD3) |
| `--policy_freq` | int | 2 | Delayed policy update frequency (TD3) |
| `--save_model` | flag | False | Enable model saving |
| `--load_model` | str | "" | Model file to load ("default" for auto-naming) |

Sources: [main.py:37-52]()

## Understanding Experimental Outputs

The system generates structured outputs in multiple formats to support both immediate monitoring and post-experiment analysis.

### File Organization Structure

```mermaid
graph TD
    A["Repository Root"] --> B["results/"]
    A --> C["models/"]
    A --> D["learning_curves/"]
    
    B --> E["{policy}_{env}_{seed}.npy"]
    C --> F["{policy}_{env}_{seed}"]
    D --> G["Environment Directories"]
    
    G --> H["Algorithm-specific Files"]
    H --> I["Seed-indexed Results"]
    
    E --> J["Evaluation Arrays"]
    J --> K["201 Data Points"]
    K --> L["Average Rewards"]
    
    style E fill:#e8f5e8
    style K fill:#f0f0f0
```

### Data Format Specification

Each experiment generates a NumPy array containing exactly **201 evaluation points**:

- **Index 0**: Initial random policy performance (unused in paper)
- **Indices 1-200**: Policy evaluations every 5,000 timesteps
- **Each evaluation**: Average reward over 10 episodes with no exploration
- **Total coverage**: 1,000,000 timesteps of training

### Evaluation Process Flow

```mermaid
sequenceDiagram
    participant T as "Training Loop"
    participant E as "eval_policy()"
    participant G as "Gym Environment"
    participant S as "Storage"
    
    T->>E: Every 5000 timesteps
    E->>G: Create eval environment
    G->>G: Set seed + 100
    
    loop 10 episodes
        E->>G: Reset environment
        loop Until episode done
            E->>G: Select action (no noise)
            G->>E: Return state, reward
        end
    end
    
    E->>E: Calculate average reward
    E->>T: Return performance
    T->>S: Append to evaluations list
    S->>S: Save as {policy}_{env}_{seed}.npy
```

### Example Output Files

```
results/
├── TD3_HalfCheetah-v2_0.npy    # Seed 0 results
├── TD3_HalfCheetah-v2_1.npy    # Seed 1 results
└── TD3_Ant-v2_0.npy            # Different environment

models/                          # Optional, if --save_model used
├── TD3_HalfCheetah-v2_0         # Model parameters
└── TD3_HalfCheetah-v2_0_actor   # Actor network
```

Sources: [README.md:25](), [main.py:13-32](), [main.py:148-152]()

## Common Usage Patterns

### Development and Testing

```bash
# Quick test on simple environment
python main.py --env InvertedPendulum-v2 --max_timesteps 100000

# Test different algorithm
python main.py --policy DDPG --env HalfCheetah-v2

# Save trained model
python main.py --env Hopper-v2 --save_model

# Load and continue training
python main.py --env Hopper-v2 --load_model default
```

### Hyperparameter Exploration

```bash
# Modify exploration noise
python main.py --env Walker2d-v2 --expl_noise 0.2

# Adjust TD3-specific parameters
python main.py --policy TD3 --policy_noise 0.1 --policy_freq 3

# Change evaluation frequency
python main.py --env Ant-v2 --eval_freq 10000
```

### Reproducibility Testing

```bash
# Test specific seed
python main.py --env HalfCheetah-v2 --seed 42

# Multiple seeds for statistics
for seed in {0..4}; do
    python main.py --env Hopper-v2 --seed $seed
done
```

Sources: [main.py:35-153]()

## Next Steps

After running initial experiments, explore the following areas for deeper understanding:

- **Algorithm Details**: See [TD3 Algorithm](#2.1) for implementation specifics and [DDPG Variants](#2.2) for comparison algorithms
- **Training Pipeline**: See [Training Pipeline](#3.1) for detailed training loop mechanics
- **Experiment Management**: See [Experiment Management](#3.2) for automated experiment orchestration
- **Results Analysis**: See [Results and Data Format](#3.3) for comprehensive output interpretation
- **Supporting Infrastructure**: See [Utilities and Infrastructure](#4.1) for ReplayBuffer and other components

The modular design of the repository allows for incremental exploration of these components based on your specific research or development needs.

Sources: [README.md:1-39]()