# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)

</details>



This document provides a comprehensive overview of OfflineRL-Kit, a PyTorch-based offline reinforcement learning library designed for researchers and practitioners. The library implements state-of-the-art offline RL algorithms across both model-free and model-based paradigms, providing an elegant framework for training and evaluating policies on pre-collected datasets.

For specific algorithm implementations, see [Policy Implementations](#4). For training procedures and infrastructure, see [Training Infrastructure](#5). For practical usage examples, see [Examples and Tutorials](#6).

## Purpose and Scope

OfflineRL-Kit serves as a unified framework for offline reinforcement learning research, enabling users to:

- Train offline RL policies using pre-collected datasets from D4RL benchmarks
- Compare model-free and model-based approaches within a consistent codebase
- Extend existing algorithms or implement new ones using modular components
- Perform hyperparameter tuning and distributed training using Ray integration
- Visualize training progress and experimental results

The library focuses specifically on offline RL scenarios where policies must be learned from fixed datasets without environment interaction during training.

**Sources:** [README.md:7-18]()

## High-Level System Architecture

The following diagram illustrates the overall architecture of OfflineRL-Kit, showing how core components interact:

### System Architecture Overview

```mermaid
graph TB
    subgraph "External Dependencies"
        D4RL["D4RL Datasets"]
        GYM["OpenAI Gym Environments"]
        TORCH["PyTorch Backend"]
        RAY["Ray Tune"]
    end
    
    subgraph "OfflineRL-Kit Core (offlinerlkit/)"
        subgraph "Policy Layer"
            BASE_POL["BasePolicy"]
            MF_POLICIES["Model-Free Policies<br/>CQLPolicy, IQLPolicy, EDACPolicy<br/>TD3BCPolicy, BCPolicy, SACPolicy<br/>TD3Policy, MCQPolicy"]
            MB_POLICIES["Model-Based Policies<br/>MOPOPolicy, COMBOPolicy<br/>RAMBOPolicy, MOBILEPolicy"]
        end
        
        subgraph "Neural Network Modules"
            ACTOR["ActorProb"]
            CRITIC["Critic, EnsembleCritic"]
            DYNAMICS["EnsembleDynamics"]
            DISTRIBUTIONS["TanhDiagGaussian, DiagGaussian"]
        end
        
        subgraph "Training Infrastructure"
            MF_TRAINER["MFPolicyTrainer"]
            MB_TRAINER["MBPolicyTrainer"]
            BUFFER["ReplayBuffer"]
        end
        
        subgraph "Utilities"
            LOGGER["Logger"]
            SCALER["Scaler"]
            TERMINATION["TerminationFn"]
        end
    end
    
    subgraph "Examples and Scripts (run_example/)"
        RUN_CQL["run_cql.py"]
        RUN_RAMBO["run_rambo.py"]
        RUN_MOPO["run_mopo.py"]
        RUN_COMBO["run_combo.py"]
        OTHER_RUNS["run_*.py scripts"]
    end
    
    subgraph "Experiment Tools"
        TUNE_SCRIPTS["tune_example/"]
        PLOTTER["plotter.py"]
    end
    
    BASE_POL --> MF_POLICIES
    BASE_POL --> MB_POLICIES
    
    ACTOR --> MF_POLICIES
    CRITIC --> MF_POLICIES
    ACTOR --> MB_POLICIES
    CRITIC --> MB_POLICIES
    DYNAMICS --> MB_POLICIES
    DISTRIBUTIONS --> ACTOR
    
    MF_POLICIES --> MF_TRAINER
    MB_POLICIES --> MB_TRAINER
    BUFFER --> MF_TRAINER
    BUFFER --> MB_TRAINER
    
    LOGGER --> MF_TRAINER
    LOGGER --> MB_TRAINER
    SCALER --> MF_TRAINER
    SCALER --> MB_TRAINER
    
    D4RL --> BUFFER
    GYM --> MF_TRAINER
    GYM --> MB_TRAINER
    TORCH --> ACTOR
    TORCH --> CRITIC
    TORCH --> DYNAMICS
    
    RUN_CQL --> MF_POLICIES
    RUN_RAMBO --> MB_POLICIES
    RUN_MOPO --> MB_POLICIES
    RUN_COMBO --> MB_POLICIES
    OTHER_RUNS --> MF_POLICIES
    OTHER_RUNS --> MB_POLICIES
    
    RUN_CQL --> MF_TRAINER
    RUN_RAMBO --> MB_TRAINER
    RUN_MOPO --> MB_TRAINER
    RUN_COMBO --> MB_TRAINER
    OTHER_RUNS --> MF_TRAINER
    OTHER_RUNS --> MB_TRAINER
    
    RAY --> TUNE_SCRIPTS
    TUNE_SCRIPTS --> RUN_CQL
    TUNE_SCRIPTS --> RUN_RAMBO
    TUNE_SCRIPTS --> RUN_MOPO
    TUNE_SCRIPTS --> RUN_COMBO
    
    LOGGER --> PLOTTER
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [README.md:19-31]()

## Core Components

### Policy Implementations

The library implements a hierarchical policy structure with `BasePolicy` as the abstract base class. All policies inherit from this base and implement the core methods for action selection and learning.

| Category | Algorithms | Key Classes |
|----------|------------|-------------|
| Model-Free | CQL, IQL, EDAC, TD3+BC, MCQ, BC, SAC, TD3 | `CQLPolicy`, `IQLPolicy`, `EDACPolicy`, `TD3BCPolicy`, `MCQPolicy`, `BCPolicy`, `SACPolicy`, `TD3Policy` |
| Model-Based | MOPO, COMBO, RAMBO, MOBILE | `MOPOPolicy`, `COMBOPolicy`, `RAMBOPolicy`, `MOBILEPolicy` |

**Sources:** [offlinerlkit/policy/__init__.py:3-17](), [README.md:20-30]()

### Neural Network Modules

The library provides modular neural network components that can be composed to build different policy architectures:

- **Actor Networks**: `ActorProb` for probabilistic action selection
- **Critic Networks**: `Critic` for value estimation, `EnsembleCritic` for ensemble methods
- **Dynamics Models**: `EnsembleDynamics` for model-based approaches
- **Probability Distributions**: `TanhDiagGaussian`, `DiagGaussian` for action distributions

### Training Infrastructure

Two main trainer classes orchestrate the training process:

- **`MFPolicyTrainer`**: Handles model-free policy training with real data only
- **`MBPolicyTrainer`**: Manages model-based training including dynamics learning and synthetic data generation

**Sources:** [README.md:142-156]()

## Policy Architecture Hierarchy

The following diagram shows the inheritance hierarchy and composition relationships between policy classes:

### Policy Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base"
        BASE["BasePolicy<br/>(Abstract)"]
    end
    
    subgraph "Model-Free Implementations"
        BC["BCPolicy"]
        SAC["SACPolicy"] 
        TD3["TD3Policy"]
        CQL["CQLPolicy"]
        IQL["IQLPolicy"]
        MCQ["MCQPolicy"]
        TD3BC["TD3BCPolicy"]
        EDAC["EDACPolicy"]
    end
    
    subgraph "Model-Based Implementations"
        MOPO["MOPOPolicy"]
        MOBILE["MOBILEPolicy"]
        RAMBO["RAMBOPolicy"]
        COMBO["COMBOPolicy"]
    end
    
    subgraph "Neural Network Components"
        ACTOR_COMP["ActorProb"]
        CRITIC_COMP["Critic"]
        ENS_CRITIC["EnsembleCritic"]
        DYNAMICS_COMP["EnsembleDynamics"]
    end
    
    BASE --> BC
    BASE --> SAC
    BASE --> TD3
    BASE --> CQL
    BASE --> IQL
    BASE --> MCQ
    BASE --> TD3BC
    BASE --> EDAC
    BASE --> MOPO
    BASE --> MOBILE
    BASE --> RAMBO
    BASE --> COMBO
    
    CQL --> COMBO
    
    ACTOR_COMP --> BC
    ACTOR_COMP --> SAC
    ACTOR_COMP --> TD3
    ACTOR_COMP --> CQL
    ACTOR_COMP --> IQL
    ACTOR_COMP --> MCQ
    ACTOR_COMP --> TD3BC
    ACTOR_COMP --> EDAC
    
    CRITIC_COMP --> SAC
    CRITIC_COMP --> TD3
    CRITIC_COMP --> CQL
    CRITIC_COMP --> IQL
    CRITIC_COMP --> MCQ
    CRITIC_COMP --> TD3BC
    
    ENS_CRITIC --> EDAC
    
    DYNAMICS_COMP --> MOPO
    DYNAMICS_COMP --> MOBILE
    DYNAMICS_COMP --> RAMBO
    DYNAMICS_COMP --> COMBO
    
    ACTOR_COMP --> MOPO
    ACTOR_COMP --> MOBILE
    ACTOR_COMP --> RAMBO
    ACTOR_COMP --> COMBO
    
    CRITIC_COMP --> MOPO
    CRITIC_COMP --> MOBILE
    CRITIC_COMP --> RAMBO
    CRITIC_COMP --> COMBO
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/policy/model_based/combo.py:9-13]()

## Training Workflow

The training process differs between model-free and model-based approaches. The following diagram illustrates the data flow and training steps:

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Data Sources"
        D4RL_DATA["D4RL Offline Dataset<br/>qlearning_dataset()"]
        EVAL_ENV["Evaluation Environment<br/>gym.make()"]
    end
    
    subgraph "Data Management"
        REAL_BUFFER["ReplayBuffer<br/>(Real Data)"]
        FAKE_BUFFER["ReplayBuffer<br/>(Synthetic Data)<br/>Model-based only"]
    end
    
    subgraph "Model Components"
        ACTOR_NET["ActorProb<br/>+ MLP backbone"]
        CRITIC_NET["Critic<br/>+ MLP backbone"]
        DYNAMICS_NET["EnsembleDynamics<br/>Model-based only"]
    end
    
    subgraph "Training Loop"
        POLICY_UPDATE["Policy Learning<br/>policy.learn()"]
        DYNAMICS_UPDATE["Dynamics Learning<br/>dynamics.learn()<br/>Model-based only"]
        ROLLOUT["Synthetic Rollouts<br/>policy.rollout()<br/>Model-based only"]
        EVALUATION["Policy Evaluation<br/>eval_env.step()"]
    end
    
    subgraph "Experiment Management"
        LOGGER_SYS["Logger<br/>CSV, TensorBoard, Console"]
        CHECKPOINT["Model Checkpoints"]
    end
    
    D4RL_DATA --> REAL_BUFFER
    DYNAMICS_NET --> FAKE_BUFFER
    
    REAL_BUFFER --> POLICY_UPDATE
    FAKE_BUFFER --> POLICY_UPDATE
    REAL_BUFFER --> DYNAMICS_UPDATE
    
    ACTOR_NET --> POLICY_UPDATE
    CRITIC_NET --> POLICY_UPDATE
    DYNAMICS_NET --> DYNAMICS_UPDATE
    DYNAMICS_NET --> ROLLOUT
    
    POLICY_UPDATE --> ROLLOUT
    ROLLOUT --> FAKE_BUFFER
    
    ACTOR_NET --> EVALUATION
    EVAL_ENV --> EVALUATION
    
    POLICY_UPDATE --> LOGGER_SYS
    DYNAMICS_UPDATE --> LOGGER_SYS
    EVALUATION --> LOGGER_SYS
    LOGGER_SYS --> CHECKPOINT
```

**Sources:** [README.md:69-83](), [README.md:142-156](), [offlinerlkit/policy/model_based/combo.py:67-109]()

## Key Features and Capabilities

### Algorithm Support

OfflineRL-Kit provides comprehensive coverage of offline RL algorithms:

| Algorithm | Type | Key Innovation | Performance Highlights |
|-----------|------|----------------|----------------------|
| CQL | Model-Free | Conservative Q-learning with regularization | Strong baseline across tasks |
| IQL | Model-Free | Implicit Q-learning without explicit policy extraction | Robust to hyperparameters |
| EDAC | Model-Free | Ensemble diversification for uncertainty | High performance on complex tasks |
| RAMBO | Model-Based | Adversarial dynamics training | Robust to model errors |
| MOBILE | Model-Based | Bellman inconsistency penalties | State-of-the-art on locomotion |

### Experimental Infrastructure

The library includes comprehensive tools for research workflows:

- **Hyperparameter Tuning**: Integration with Ray Tune for distributed search
- **Logging System**: Multi-format logging (CSV, TensorBoard, JSON) with structured output
- **Visualization**: Built-in plotting utilities for comparing algorithm performance
- **Reproducibility**: Seed management and deterministic training procedures

### Extensibility Features

The modular design enables easy customization and extension:

- **Component Composition**: Mix and match actors, critics, and dynamics models
- **Policy Inheritance**: Extend `BasePolicy` to implement new algorithms
- **Custom Modules**: Replace neural network components while maintaining interfaces
- **Flexible Training**: Override trainer methods for custom training procedures

**Sources:** [README.md:11-18](), [README.md:32-46](), [README.md:158-180]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_example/run_bc.py](run_example/run_bc.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



This document provides installation instructions, basic usage patterns, and quick start examples for OfflineRL-Kit. It covers the essential steps to set up the framework and run your first offline reinforcement learning experiments.

For detailed information about specific algorithms, see [Policy Implementations](#4). For advanced training configurations and infrastructure, see [Training Infrastructure](#5). For comprehensive API documentation, see [API Reference](#8).

## Prerequisites and Dependencies

OfflineRL-Kit requires several external dependencies to function properly. The framework is built on PyTorch and integrates with the D4RL benchmark suite for offline RL datasets.

### Required Dependencies

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| MuJoCo | Physics simulation engine | Download from official site |
| mujoco-py | Python bindings for MuJoCo | pip install |
| D4RL | Offline RL benchmark datasets | git clone + pip install |
| PyTorch | Deep learning framework | pip install |
| Ray Tune | Hyperparameter tuning (optional) | pip install |

### Installation Flow

```mermaid
graph TD
    START["Start Installation"] --> MUJOCO["Install MuJoCo Engine"]
    MUJOCO --> MUJOCO_PY["Install mujoco-py"]
    MUJOCO_PY --> D4RL_CLONE["Clone D4RL Repository"]
    D4RL_CLONE --> D4RL_INSTALL["pip install -e . (D4RL)"]
    D4RL_INSTALL --> KIT_CLONE["Clone OfflineRL-Kit"]
    KIT_CLONE --> KIT_INSTALL["python setup.py install"]
    KIT_INSTALL --> VERIFY["Verify Installation"]
    VERIFY --> COMPLETE["Ready to Use"]
    
    style START fill:#e1f5fe
    style COMPLETE fill:#e8f5e8
```

**Installation Commands:**

```bash
# Step 1: Install D4RL
git clone https://github.com/Farama-Foundation/d4rl.git
cd d4rl
pip install -e .

# Step 2: Install OfflineRL-Kit
git clone https://github.com/yihaosun1124/OfflineRL-Kit.git
cd OfflineRL-Kit
python setup.py install
```

Sources: [README.md:49-63]()

## Basic Usage Workflow

The typical workflow for using OfflineRL-Kit involves five main components that work together to train offline RL policies.

### Core Components Interaction

```mermaid
graph LR
    ENV["gym.make()"] --> DATASET["qlearning_dataset()"]
    DATASET --> BUFFER["ReplayBuffer"]
    
    BUFFER --> TRAINER["MFPolicyTrainer / MBPolicyTrainer"]
    POLICY["Policy (CQL, IQL, etc.)"] --> TRAINER
    LOGGER["Logger"] --> TRAINER
    
    TRAINER --> TRAIN["policy_trainer.train()"]
    
    subgraph "Policy Components"
        ACTOR["Actor Networks"]
        CRITIC["Critic Networks"] 
        OPTIM["Optimizers"]
        ACTOR --> POLICY
        CRITIC --> POLICY
        OPTIM --> POLICY
    end
    
    style TRAINER fill:#f3e5f5
    style POLICY fill:#e1f5fe
```

### Standard Training Pipeline

| Step | Component | Primary Classes | Purpose |
|------|-----------|----------------|---------|
| 1 | Environment | `gym.make()` | Create evaluation environment |
| 2 | Dataset | `qlearning_dataset()` | Load offline dataset |
| 3 | Buffer | `ReplayBuffer` | Store and sample training data |
| 4 | Networks | `MLP`, `ActorProb`, `Critic` | Define neural network architectures |
| 5 | Policy | `CQLPolicy`, `IQLPolicy`, etc. | Implement RL algorithm |
| 6 | Logger | `Logger`, `make_log_dirs` | Track training progress |
| 7 | Trainer | `MFPolicyTrainer`, `MBPolicyTrainer` | Orchestrate training loop |

Sources: [run_example/run_cql.py:59-166](), [run_example/run_bc.py:35-94]()

## Quick Start Example

This example demonstrates training a Conservative Q-Learning (CQL) policy on a D4RL dataset. The complete implementation can be found in the run examples directory.

### Environment and Dataset Setup

```python
import gym
import d4rl
from offlinerlkit.utils.load_dataset import qlearning_dataset
from offlinerlkit.buffer import ReplayBuffer

# Create environment and load dataset
env = gym.make("hopper-medium-v2")
dataset = qlearning_dataset(env)

# Create replay buffer
buffer = ReplayBuffer(
    buffer_size=len(dataset["observations"]),
    obs_shape=env.observation_space.shape,
    obs_dtype=np.float32,
    action_dim=np.prod(env.action_space.shape),
    action_dtype=np.float32,
    device="cuda"
)
buffer.load_dataset(dataset)
```

### Network Architecture Setup

```python
from offlinerlkit.nets import MLP
from offlinerlkit.modules import ActorProb, Critic, TanhDiagGaussian

# Define network backbones
actor_backbone = MLP(input_dim=np.prod(env.observation_space.shape), 
                     hidden_dims=[256, 256, 256])
critic1_backbone = MLP(input_dim=np.prod(env.observation_space.shape) + action_dim, 
                       hidden_dims=[256, 256, 256])
critic2_backbone = MLP(input_dim=np.prod(env.observation_space.shape) + action_dim, 
                       hidden_dims=[256, 256, 256])

# Create actor and critics
dist = TanhDiagGaussian(latent_dim=actor_backbone.output_dim,
                        output_dim=action_dim,
                        unbounded=True,
                        conditioned_sigma=True)
actor = ActorProb(actor_backbone, dist, device)
critic1 = Critic(critic1_backbone, device)
critic2 = Critic(critic2_backbone, device)
```

### Policy and Training Setup

```python
from offlinerlkit.policy import CQLPolicy
from offlinerlkit.policy_trainer import MFPolicyTrainer
from offlinerlkit.utils.logger import Logger, make_log_dirs

# Create CQL policy
policy = CQLPolicy(
    actor, critic1, critic2,
    actor_optim, critic1_optim, critic2_optim,
    action_space=env.action_space,
    cql_weight=5.0,
    temperature=1.0
)

# Setup logging
log_dirs = make_log_dirs("hopper-medium-v2", "cql", 0, {})
logger = Logger(log_dirs, {
    "consoleout_backup": "stdout",
    "policy_training_progress": "csv",
    "tb": "tensorboard"
})

# Create trainer and train
trainer = MFPolicyTrainer(
    policy=policy,
    eval_env=env,
    buffer=buffer,
    logger=logger,
    epoch=1000,
    step_per_epoch=1000,
    batch_size=256
)

trainer.train()
```

Sources: [run_example/run_cql.py:61-82](), [run_example/run_cql.py:108-128](), [run_example/run_cql.py:152-165]()

## Key Configuration Patterns

### Model-Free vs Model-Based Setup

```mermaid
graph TB
    subgraph "Model-Free Configuration"
        MF_BUFFER["ReplayBuffer (Real Data)"]
        MF_POLICY["Model-Free Policy"]
        MF_TRAINER["MFPolicyTrainer"]
        
        MF_BUFFER --> MF_TRAINER
        MF_POLICY --> MF_TRAINER
    end
    
    subgraph "Model-Based Configuration" 
        MB_REAL["ReplayBuffer (Real Data)"]
        MB_FAKE["ReplayBuffer (Fake Data)"]
        MB_DYNAMICS["EnsembleDynamics"]
        MB_POLICY["Model-Based Policy"]
        MB_TRAINER["MBPolicyTrainer"]
        
        MB_REAL --> MB_TRAINER
        MB_FAKE --> MB_TRAINER
        MB_DYNAMICS --> MB_POLICY
        MB_POLICY --> MB_TRAINER
    end
    
    style MF_TRAINER fill:#bbf
    style MB_TRAINER fill:#bfb
```

### Common Hyperparameter Patterns

| Algorithm | Key Parameters | Typical Values |
|-----------|----------------|----------------|
| CQL | `cql_weight`, `temperature` | 5.0, 1.0 |
| IQL | `expectile`, `temperature` | 0.7, 3.0 |
| EDAC | `eta`, `num_critics` | 1.0, 50 |
| RAMBO | `adversarial_rollout_step`, `lambda_adv` | 1, 0.1 |

Sources: [run_example/run_cql.py:21-23]()

## Directory Structure and Examples

### Example Scripts Organization

```mermaid
graph TB
    ROOT["OfflineRL-Kit/"]
    
    subgraph "Example Scripts"
        RUN_EX["run_example/"]
        RUN_CQL["run_cql.py"]
        RUN_IQL["run_iql.py"] 
        RUN_RAMBO["run_rambo.py"]
        RUN_MOBILE["run_mobile.py"]
        OTHER["run_*.py files"]
    end
    
    subgraph "Tuning Examples"
        TUNE_EX["tune_example/"]
        TUNE_MOPO["tune_mopo.py"]
        TUNE_OTHER["tune_*.py files"]
    end
    
    subgraph "Core Library"
        CORE["offlinerlkit/"]
        POLICIES["policy/"]
        MODULES["modules/"] 
        TRAINERS["policy_trainer/"]
        UTILS["utils/"]
    end
    
    ROOT --> RUN_EX
    ROOT --> TUNE_EX
    ROOT --> CORE
    
    RUN_EX --> RUN_CQL
    RUN_EX --> RUN_IQL
    RUN_EX --> RUN_RAMBO
    RUN_EX --> RUN_MOBILE
    RUN_EX --> OTHER
    
    TUNE_EX --> TUNE_MOPO
    TUNE_EX --> TUNE_OTHER
    
    CORE --> POLICIES
    CORE --> MODULES
    CORE --> TRAINERS
    CORE --> UTILS
```

### Running Example Scripts

Each algorithm has a corresponding run script that demonstrates proper usage:

```bash
# Model-free algorithms
python run_example/run_cql.py --task hopper-medium-v2 --seed 0
python run_example/run_iql.py --task walker2d-medium-replay-v2
python run_example/run_edac.py --task halfcheetah-medium-expert-v2

# Model-based algorithms  
python run_example/run_rambo.py --task hopper-medium-v2
python run_example/run_mobile.py --task walker2d-medium-v2
python run_example/run_combo.py --task halfcheetah-medium-replay-v2
```

Sources: [README.md:186-200]()

## Hyperparameter Tuning

OfflineRL-Kit integrates with Ray Tune for distributed hyperparameter optimization:

```python
import ray
from ray import tune

ray.init()
config = {
    "real_ratio": tune.grid_search([0.05, 0.5]),
    "seed": tune.grid_search([0, 1, 2, 3])
}

analysis = tune.run(
    run_exp,
    name="tune_mopo",
    config=config,
    resources_per_trial={"gpu": 0.5}
)
```

Sources: [README.md:158-179]()

## Next Steps

Once you have successfully run your first experiment:

1. **Explore Algorithms**: Try different model-free and model-based algorithms - see [Policy Implementations](#4)
2. **Customize Networks**: Modify network architectures and hyperparameters - see [Neural Network Modules](#5.3)  
3. **Advanced Training**: Learn about dynamics models and ensemble methods - see [Training Infrastructure](#5)
4. **Visualization**: Plot and analyze results - see [Visualization and Plotting](#7.1)
5. **Production Use**: Scale up with Ray Tune and logging - see [Hyperparameter Tuning with Ray Tune](#6.2)

Sources: [README.md:1-250]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [offlinerlkit/policy_trainer/mb_policy_trainer.py](offlinerlkit/policy_trainer/mb_policy_trainer.py)

</details>



This document covers the fundamental concepts underlying OfflineRL-Kit's architecture, including offline reinforcement learning paradigms, policy hierarchies, training approaches, and data management. These concepts form the foundation for understanding how different algorithms are implemented and how they interact within the framework.

For specific algorithm implementations, see [Policy Implementations](#4). For detailed training infrastructure, see [Training Infrastructure](#5).

## Offline Reinforcement Learning Paradigm

Offline reinforcement learning differs from online RL by learning policies exclusively from pre-collected datasets without environment interaction during training. OfflineRL-Kit implements this paradigm through two primary approaches:

### Model-Free vs Model-Based Approaches

**Model-Free approaches** learn policies directly from the offline dataset without explicitly modeling environment dynamics. These methods focus on conservative policy updates to avoid distribution shift.

**Model-Based approaches** learn environment dynamics models from the offline data, then use these models to generate synthetic experience for policy training. This enables data augmentation but requires careful uncertainty estimation.

```mermaid
graph TB
    OfflineData["Offline Dataset<br/>(D4RL)"] 
    
    subgraph "Model-Free Path"
        MFBuffer["ReplayBuffer<br/>(Real Data Only)"]
        MFPolicy["Model-Free Policies<br/>CQLPolicy, IQLPolicy, EDACPolicy"]
        MFTrainer["MFPolicyTrainer"]
    end
    
    subgraph "Model-Based Path"
        RealBuffer["Real ReplayBuffer"]
        DynamicsModel["BaseDynamics<br/>EnsembleDynamics"]
        FakeBuffer["Fake ReplayBuffer<br/>(Synthetic Data)"]
        MBPolicy["Model-Based Policies<br/>RAMBOPolicy, MOBILEPolicy"]
        MBTrainer["MBPolicyTrainer"]
    end
    
    OfflineData --> MFBuffer
    OfflineData --> RealBuffer
    
    MFBuffer --> MFPolicy
    MFPolicy --> MFTrainer
    
    RealBuffer --> DynamicsModel
    DynamicsModel --> FakeBuffer
    RealBuffer --> MBPolicy
    FakeBuffer --> MBPolicy
    MBPolicy --> MBTrainer
```

Sources: [README.md:19-30](), [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/policy_trainer/mb_policy_trainer.py:16-49]()

## Policy Architecture Hierarchy

All policies in OfflineRL-Kit inherit from `BasePolicy`, which defines the core interface for action selection, learning, and evaluation. The hierarchy separates concerns between different algorithmic approaches while maintaining consistent interfaces.

### BasePolicy Interface

The `BasePolicy` class establishes the fundamental contract that all algorithms must implement:

```mermaid
classDiagram
    class BasePolicy {
        +train()
        +eval()
        +select_action(obs, deterministic) np.ndarray
        +learn(batch) Dict[str, float]
        +state_dict()
        +load_state_dict()
    }
    
    class ModelFreePolicy {
        +actor: nn.Module
        +critic: nn.Module
        +optimizers
    }
    
    class ModelBasedPolicy {
        +dynamics: BaseDynamics
        +rollout(init_obss, rollout_length) Tuple
        +update_dynamics(buffer) Dict
    }
    
    class CQLPolicy {
        +cql_weight: float
        +temperature: float
        +with_lagrange: bool
    }
    
    class RAMBOPolicy {
        +adversarial_dynamics: bool
        +robust_training: bool
    }
    
    BasePolicy <|-- ModelFreePolicy
    BasePolicy <|-- ModelBasedPolicy
    ModelFreePolicy <|-- CQLPolicy
    ModelBasedPolicy <|-- RAMBOPolicy
```

### Neural Network Components

Policies are composed of modular neural network components that can be mixed and matched:

| Component | Purpose | Used By |
|-----------|---------|---------|
| `ActorProb` | Stochastic policy with probability distributions | All continuous control policies |
| `Critic` | Q-function approximation | Actor-critic methods |
| `EnsembleCritic` | Multiple critics for uncertainty estimation | EDAC, ensemble methods |
| `EnsembleDynamics` | Environment dynamics modeling | Model-based policies |
| `TanhDiagGaussian` | Continuous action distributions | Most policies |

Sources: [offlinerlkit/policy/__init__.py:1-34](), [README.md:87-127]()

## Training Paradigms

OfflineRL-Kit implements two distinct training paradigms through specialized trainer classes that orchestrate the learning process.

### Model-Free Training (`MFPolicyTrainer`)

Model-free training operates solely on the original offline dataset, focusing on conservative policy updates to prevent extrapolation errors.

```mermaid
sequenceDiagram
    participant MFTrainer as "MFPolicyTrainer"
    participant Buffer as "ReplayBuffer"
    participant Policy as "Model-Free Policy"
    participant Env as "Evaluation Environment"
    
    MFTrainer->>Buffer: sample(batch_size)
    Buffer-->>MFTrainer: batch data
    MFTrainer->>Policy: learn(batch)
    Policy-->>MFTrainer: loss metrics
    
    Note over MFTrainer,Env: Periodic Evaluation
    MFTrainer->>Policy: eval()
    MFTrainer->>Env: rollout episodes
    Env-->>MFTrainer: performance metrics
```

### Model-Based Training (`MBPolicyTrainer`)

Model-based training alternates between dynamics model rollouts and policy updates using both real and synthetic data.

```mermaid
sequenceDiagram
    participant MBTrainer as "MBPolicyTrainer"
    participant RealBuffer as "Real ReplayBuffer"
    participant FakeBuffer as "Fake ReplayBuffer"
    participant Policy as "Model-Based Policy"
    
    Note over MBTrainer,Policy: Rollout Phase
    MBTrainer->>RealBuffer: sample(rollout_batch_size)
    MBTrainer->>Policy: rollout(init_obss, rollout_length)
    Policy-->>MBTrainer: synthetic_transitions
    MBTrainer->>FakeBuffer: add_batch(synthetic_transitions)
    
    Note over MBTrainer,Policy: Learning Phase
    MBTrainer->>RealBuffer: sample(real_batch_size)
    MBTrainer->>FakeBuffer: sample(fake_batch_size)
    MBTrainer->>Policy: learn({"real": real_batch, "fake": fake_batch})
    Policy-->>MBTrainer: loss metrics
```

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:51-118]()

## Data Management and Sampling

OfflineRL-Kit uses `ReplayBuffer` for data storage and sampling, with different configurations for model-free and model-based approaches.

### Real vs Fake Data Mixing

Model-based methods use a `real_ratio` parameter to control the proportion of real vs synthetic data in each training batch:

```mermaid
graph LR
    subgraph "Batch Composition"
        RealSample["Real Data<br/>(real_ratio × batch_size)"]
        FakeSample["Synthetic Data<br/>((1-real_ratio) × batch_size)"]
        MixedBatch["Combined Batch<br/>{'real': real_batch, 'fake': fake_batch}"]
    end
    
    RealBuffer["Real ReplayBuffer"] --> RealSample
    FakeBuffer["Fake ReplayBuffer"] --> FakeSample
    RealSample --> MixedBatch
    FakeSample --> MixedBatch
    MixedBatch --> PolicyUpdate["Policy.learn()"]
```

Key parameters:
- `real_ratio`: Fraction of real data in each batch (typically 0.05-0.5)
- `rollout_freq`: Steps between dynamics model rollouts
- `rollout_length`: Number of steps per rollout trajectory

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:74-78]()

## Conservative Learning Mechanisms

OfflineRL-Kit implements several conservative learning techniques to address distribution shift in offline settings.

### Conservative Q-Learning (CQL) Foundation

Many algorithms build upon CQL's conservative objective, which penalizes Q-values on out-of-distribution actions:

```mermaid
graph TB
    subgraph "CQL Conservative Loss"
        OODActions["Out-of-Distribution Actions<br/>π(a|s), random actions"]
        InDistActions["In-Distribution Actions<br/>Dataset actions"]
        
        LogSumExp["logsumexp(Q(s,a_ood))"]
        DatasetQ["Q(s,a_dataset)"]
        
        ConservativeLoss["Conservative Loss<br/>LogSumExp - DatasetQ"]
    end
    
    subgraph "Extensions"
        COMBO["COMBOPolicy<br/>CQL + Model-based rollouts"]
        Lagrange["Lagrange Multiplier<br/>Automatic penalty tuning"]
    end
    
    OODActions --> LogSumExp
    InDistActions --> DatasetQ
    LogSumExp --> ConservativeLoss
    DatasetQ --> ConservativeLoss
    
    ConservativeLoss --> COMBO
    ConservativeLoss --> Lagrange
```

### COMBO's Hybrid Approach

`COMBOPolicy` exemplifies the framework's modularity by inheriting from `CQLPolicy` and adding model-based rollout capabilities:

```python
# From offlinerlkit/policy/model_based/combo.py
class COMBOPolicy(CQLPolicy):
    def __init__(self, dynamics: BaseDynamics, ...):
        super().__init__(...)  # Inherits CQL functionality
        self.dynamics = dynamics  # Adds dynamics model
```

The `rho_s` parameter controls whether conservative penalties apply to model-generated data (`rho_s="model"`) or all data (`rho_s="mix"`).

Sources: [offlinerlkit/policy/model_based/combo.py:13-66](), [offlinerlkit/policy/model_based/combo.py:164-168]()

## Evaluation and Logging

The framework provides consistent evaluation and logging across all algorithms through standardized interfaces.

### Normalized Scoring

All trainers use D4RL's normalized scoring for consistent benchmarking:

```python
# From mb_policy_trainer.py:100-101
norm_ep_rew_mean = self.eval_env.get_normalized_score(ep_reward_mean) * 100
```

### Logging Structure

The `Logger` class maintains organized experiment records:

```
log/
└── task_name/
    └── algorithm_name/
        └── seed_X_timestamp_Y/
            ├── checkpoint/
            ├── model/
            ├── record/
            │   ├── policy_training_progress.csv
            │   ├── tb/ (tensorboard)
            │   └── consoleout_backup.txt
            └── result/
```

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:96-108](), [README.md:182-200]()

---

# Page: Policy Implementations

# Policy Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)

</details>



This document provides an overview of all policy implementations available in OfflineRL-Kit, covering both model-free and model-based offline reinforcement learning algorithms. The policy implementations serve as the core algorithmic components that learn from offline datasets without environment interaction during training.

For information about training these policies, see [Training Infrastructure](#5). For neural network modules used by policies, see [Neural Network Modules](#5.3). For dynamics models used in model-based policies, see [Dynamics Models](#5.4).

## Policy Architecture Overview

The following diagram illustrates the complete policy ecosystem and how different components interact:

```mermaid
graph TB
    subgraph "BasePolicy"
        BASE["BasePolicy<br/>(Abstract Base Class)"]
    end
    
    subgraph "Model-Free Policies"
        BC["BCPolicy<br/>offlinerlkit.policy.model_free.bc"]
        SAC["SACPolicy<br/>offlinerlkit.policy.model_free.sac"]
        TD3["TD3Policy<br/>offlinerlkit.policy.model_free.td3"]
        CQL["CQLPolicy<br/>offlinerlkit.policy.model_free.cql"]
        IQL["IQLPolicy<br/>offlinerlkit.policy.model_free.iql"]
        MCQ["MCQPolicy<br/>offlinerlkit.policy.model_free.mcq"]
        TD3BC["TD3BCPolicy<br/>offlinerlkit.policy.model_free.td3bc"]
        EDAC["EDACPolicy<br/>offlinerlkit.policy.model_free.edac"]
    end
    
    subgraph "Model-Based Policies"
        MOPO["MOPOPolicy<br/>offlinerlkit.policy.model_based.mopo"]
        MOBILE["MOBILEPolicy<br/>offlinerlkit.policy.model_based.mobile"]
        RAMBO["RAMBOPolicy<br/>offlinerlkit.policy.model_based.rambo"]
        COMBO["COMBOPolicy<br/>offlinerlkit.policy.model_based.combo"]
    end
    
    subgraph "Core Components"
        ACTOR["ActorProb<br/>offlinerlkit.modules.actor_module"]
        CRITIC["Critic<br/>offlinerlkit.modules.critic_module"]
        DYNAMICS["BaseDynamics<br/>offlinerlkit.dynamics"]
    end
    
    BASE --> BC
    BASE --> SAC
    BASE --> TD3
    BASE --> CQL
    BASE --> IQL
    BASE --> MCQ
    BASE --> TD3BC
    BASE --> EDAC
    BASE --> MOPO
    BASE --> MOBILE
    BASE --> RAMBO
    
    CQL --> COMBO
    
    ACTOR --> BC
    ACTOR --> SAC
    ACTOR --> TD3
    ACTOR --> CQL
    ACTOR --> IQL
    ACTOR --> MCQ
    ACTOR --> TD3BC
    ACTOR --> EDAC
    ACTOR --> MOPO
    ACTOR --> MOBILE
    ACTOR --> RAMBO
    ACTOR --> COMBO
    
    CRITIC --> SAC
    CRITIC --> TD3
    CRITIC --> CQL
    CRITIC --> IQL
    CRITIC --> MCQ
    CRITIC --> TD3BC
    CRITIC --> EDAC
    CRITIC --> MOPO
    CRITIC --> MOBILE
    CRITIC --> RAMBO
    CRITIC --> COMBO
    
    DYNAMICS --> MOPO
    DYNAMICS --> MOBILE
    DYNAMICS --> RAMBO
    DYNAMICS --> COMBO
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [README.md:19-30](), [offlinerlkit/policy/model_based/combo.py:9-13]()

## Algorithm Classification and Characteristics

The policies are categorized into two main paradigms based on their approach to offline learning:

| **Category** | **Algorithms** | **Key Characteristics** | **Dependencies** |
|--------------|----------------|-------------------------|------------------|
| **Model-Free** | BC, SAC, TD3, CQL, IQL, MCQ, TD3BC, EDAC | Learn directly from offline data without environment model | Actor, Critic networks |
| **Model-Based** | MOPO, MOBILE, RAMBO, COMBO | Learn dynamics model and generate synthetic rollouts | Actor, Critic, Dynamics networks |

### Model-Free Policy Implementations

Model-free policies learn value functions and policies directly from the offline dataset without modeling environment dynamics:

- **`BCPolicy`**: Behavioral Cloning - learns to imitate actions in the dataset
- **`SACPolicy`**: Soft Actor-Critic adapted for offline settings  
- **`TD3Policy`**: Twin Delayed Deep Deterministic Policy Gradient
- **`CQLPolicy`**: Conservative Q-Learning with distributional shift mitigation
- **`IQLPolicy`**: Implicit Q-Learning using implicit value learning
- **`MCQPolicy`**: Mildly Conservative Q-Learning
- **`TD3BCPolicy`**: TD3 enhanced with Behavioral Cloning regularization
- **`EDACPolicy`**: Ensemble-Diversified Actor-Critic with uncertainty estimation

### Model-Based Policy Implementations

Model-based policies learn environment dynamics models and use them to generate synthetic data or plan ahead:

- **`MOPOPolicy`**: Model-based Offline Policy Optimization with uncertainty-penalized rewards
- **`MOBILEPolicy`**: Model-Bellman Inconsistency Penalized approach with dynamics uncertainty
- **`RAMBOPolicy`**: Robust Adversarial Model-Based approach using adversarial training
- **`COMBOPolicy`**: Conservative Offline Model-Based optimization combining CQL with model rollouts

**Sources:** [README.md:20-30](), [offlinerlkit/policy/__init__.py:3-17]()

## Policy Inheritance and Component Structure

The following diagram shows the inheritance relationships and component dependencies:

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        BASE_POLICY["BasePolicy<br/>base_policy.py"]
        
        subgraph "Direct Inheritance"
            BC_IMPL["BCPolicy"]
            SAC_IMPL["SACPolicy"] 
            TD3_IMPL["TD3Policy"]
            CQL_IMPL["CQLPolicy"]
            IQL_IMPL["IQLPolicy"]
            MCQ_IMPL["MCQPolicy"]
            TD3BC_IMPL["TD3BCPolicy"]
            EDAC_IMPL["EDACPolicy"]
            MOPO_IMPL["MOPOPolicy"]
            MOBILE_IMPL["MOBILEPolicy"]
            RAMBO_IMPL["RAMBOPolicy"]
        end
        
        subgraph "Extended Inheritance"
            COMBO_IMPL["COMBOPolicy<br/>extends CQLPolicy"]
        end
    end
    
    subgraph "Required Components"
        ACTOR_COMP["actor: nn.Module"]
        CRITIC_COMP["critic1, critic2: nn.Module"]
        OPTIM_COMP["*_optim: torch.optim.Optimizer"]
        ACTION_SPACE["action_space: gym.spaces.Space"]
        DYNAMICS_COMP["dynamics: BaseDynamics"]
    end
    
    BASE_POLICY --> BC_IMPL
    BASE_POLICY --> SAC_IMPL
    BASE_POLICY --> TD3_IMPL
    BASE_POLICY --> CQL_IMPL
    BASE_POLICY --> IQL_IMPL
    BASE_POLICY --> MCQ_IMPL
    BASE_POLICY --> TD3BC_IMPL
    BASE_POLICY --> EDAC_IMPL
    BASE_POLICY --> MOPO_IMPL
    BASE_POLICY --> MOBILE_IMPL
    BASE_POLICY --> RAMBO_IMPL
    
    CQL_IMPL --> COMBO_IMPL
    
    ACTOR_COMP --> BC_IMPL
    ACTOR_COMP --> SAC_IMPL
    ACTOR_COMP --> TD3_IMPL
    ACTOR_COMP --> CQL_IMPL
    ACTOR_COMP --> IQL_IMPL
    ACTOR_COMP --> MCQ_IMPL
    ACTOR_COMP --> TD3BC_IMPL
    ACTOR_COMP --> EDAC_IMPL
    ACTOR_COMP --> MOPO_IMPL
    ACTOR_COMP --> MOBILE_IMPL
    ACTOR_COMP --> RAMBO_IMPL
    ACTOR_COMP --> COMBO_IMPL
    
    CRITIC_COMP --> SAC_IMPL
    CRITIC_COMP --> TD3_IMPL
    CRITIC_COMP --> CQL_IMPL
    CRITIC_COMP --> IQL_IMPL
    CRITIC_COMP --> MCQ_IMPL
    CRITIC_COMP --> TD3BC_IMPL
    CRITIC_COMP --> EDAC_IMPL
    CRITIC_COMP --> MOPO_IMPL
    CRITIC_COMP --> MOBILE_IMPL
    CRITIC_COMP --> RAMBO_IMPL
    CRITIC_COMP --> COMBO_IMPL
    
    OPTIM_COMP --> BC_IMPL
    OPTIM_COMP --> SAC_IMPL
    OPTIM_COMP --> TD3_IMPL
    OPTIM_COMP --> CQL_IMPL
    OPTIM_COMP --> IQL_IMPL
    OPTIM_COMP --> MCQ_IMPL
    OPTIM_COMP --> TD3BC_IMPL
    OPTIM_COMP --> EDAC_IMPL
    OPTIM_COMP --> MOPO_IMPL
    OPTIM_COMP --> MOBILE_IMPL
    OPTIM_COMP --> RAMBO_IMPL
    OPTIM_COMP --> COMBO_IMPL
    
    ACTION_SPACE --> SAC_IMPL
    ACTION_SPACE --> TD3_IMPL
    ACTION_SPACE --> CQL_IMPL
    ACTION_SPACE --> IQL_IMPL
    ACTION_SPACE --> MCQ_IMPL
    ACTION_SPACE --> TD3BC_IMPL
    ACTION_SPACE --> EDAC_IMPL
    ACTION_SPACE --> MOPO_IMPL
    ACTION_SPACE --> MOBILE_IMPL
    ACTION_SPACE --> RAMBO_IMPL
    ACTION_SPACE --> COMBO_IMPL
    
    DYNAMICS_COMP --> MOPO_IMPL
    DYNAMICS_COMP --> MOBILE_IMPL
    DYNAMICS_COMP --> RAMBO_IMPL
    DYNAMICS_COMP --> COMBO_IMPL
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:13](), [offlinerlkit/policy/model_free/bc.py:10-21]()

## Core Policy Interface

All policies implement the `BasePolicy` interface which defines the essential methods for policy interaction:

### Essential Methods

| **Method** | **Purpose** | **Parameters** | **Returns** |
|------------|-------------|----------------|-------------|
| `select_action()` | Choose action for given observation | `obs: np.ndarray, deterministic: bool` | `np.ndarray` |
| `learn()` | Update policy from batch data | `batch: Dict` | `Dict[str, float]` |
| `train()` | Set policy to training mode | None | None |
| `eval()` | Set policy to evaluation mode | None | None |

### Model-Based Extension

Model-based policies additionally implement:

| **Method** | **Purpose** | **Parameters** | **Returns** |
|------------|-------------|----------------|-------------|
| `rollout()` | Generate synthetic transitions | `init_obss: np.ndarray, rollout_length: int` | `Tuple[Dict, Dict]` |

**Sources:** [offlinerlkit/policy/model_free/bc.py:22-43](), [offlinerlkit/policy/model_based/combo.py:67-108]()

## Algorithm Implementation Characteristics

### Conservative Q-Learning (CQL) Features

The `CQLPolicy` serves as a foundation for several other algorithms and implements key conservative learning mechanisms:

```mermaid
graph LR
    subgraph "CQLPolicy Components"
        CQL_ACTOR["actor: ActorProb"]
        CQL_CRITIC1["critic1: Critic"]
        CQL_CRITIC2["critic2: Critic"]
        CQL_OPTIMS["actor_optim, critic1_optim, critic2_optim"]
    end
    
    subgraph "CQL Parameters"
        CQL_WEIGHT["cql_weight: float"]
        TEMPERATURE["temperature: float"]
        LAGRANGE["with_lagrange: bool"]
        MAX_Q_BACKUP["max_q_backup: bool"]
        DETERMINISTIC_BACKUP["deterministic_backup: bool"]
    end
    
    subgraph "Extensions"
        COMBO_EXTENDS["COMBOPolicy extends CQLPolicy"]
        DYNAMICS_ADD["+ dynamics: BaseDynamics"]
        ROLLOUT_ADD["+ rollout() method"]
    end
    
    CQL_ACTOR --> COMBO_EXTENDS
    CQL_CRITIC1 --> COMBO_EXTENDS
    CQL_CRITIC2 --> COMBO_EXTENDS
    CQL_OPTIMS --> COMBO_EXTENDS
    CQL_WEIGHT --> COMBO_EXTENDS
    TEMPERATURE --> COMBO_EXTENDS
    LAGRANGE --> COMBO_EXTENDS
    MAX_Q_BACKUP --> COMBO_EXTENDS
    DETERMINISTIC_BACKUP --> COMBO_EXTENDS
    
    COMBO_EXTENDS --> DYNAMICS_ADD
    COMBO_EXTENDS --> ROLLOUT_ADD
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:13-66]()

### Behavioral Cloning Simplicity

The `BCPolicy` demonstrates the simplest policy implementation, requiring only an actor network and optimizer:

- **Constructor parameters**: `actor: nn.Module, actor_optim: torch.optim.Optimizer`
- **Loss function**: Mean squared error between predicted and dataset actions
- **Update mechanism**: Single gradient step on actor parameters

**Sources:** [offlinerlkit/policy/model_free/bc.py:12-44]()

## Model-Based Policy Capabilities

Model-based policies enhance the base policy interface with dynamics modeling and synthetic data generation:

### Rollout Generation

The `rollout()` method in model-based policies generates synthetic transitions using learned dynamics:

- **Input**: Initial observations and rollout length
- **Process**: Iteratively predict next states using dynamics model
- **Output**: Dictionary of transitions and rollout statistics
- **Termination**: Early stopping when all trajectories terminate

### COMBO Policy Integration

The `COMBOPolicy` demonstrates sophisticated integration of conservative learning with model-based rollouts:

1. **Inherits from `CQLPolicy`**: Gains all conservative Q-learning capabilities
2. **Adds dynamics model**: `dynamics: BaseDynamics` parameter
3. **Mixed batch learning**: Combines real and synthetic data in `learn()` method  
4. **Rollout parameters**: `uniform_rollout` and `rho_s` for rollout behavior control

**Sources:** [offlinerlkit/policy/model_based/combo.py:67-241]()

## Usage Integration

Policies integrate with the training infrastructure through standardized interfaces:

```mermaid
graph LR
    subgraph "Policy Training Flow"
        POLICY_INIT["Policy.__init__()"]
        TRAINER_SETUP["MFPolicyTrainer/MBPolicyTrainer"]
        BATCH_SAMPLE["buffer.sample()"]
        POLICY_LEARN["policy.learn(batch)"]
        POLICY_EVAL["policy.select_action()"]
    end
    
    POLICY_INIT --> TRAINER_SETUP
    TRAINER_SETUP --> BATCH_SAMPLE
    BATCH_SAMPLE --> POLICY_LEARN
    POLICY_LEARN --> POLICY_EVAL
    POLICY_EVAL --> BATCH_SAMPLE
```

The policies are designed to work seamlessly with:

- **`MFPolicyTrainer`**: For model-free policy training orchestration
- **`MBPolicyTrainer`**: For model-based policy training with dynamics learning
- **`ReplayBuffer`**: For offline dataset management and sampling
- **`Logger`**: For experiment tracking and metrics collection

**Sources:** [README.md:65-156](), [offlinerlkit/policy/__init__.py:20-34]()

---

# Page: Model-Free Policies

# Model-Free Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



This page documents the model-free policy implementations in OfflineRL-Kit, which learn optimal behavior directly from offline datasets without explicitly modeling environment dynamics. Model-free policies form the foundation of the framework and include implementations of major offline reinforcement learning algorithms.

For model-based policies that learn explicit dynamics models, see [Model-Based Policies](#4.2). For training infrastructure details, see [Policy Trainers](#5.1).

## Overview

Model-free policies in OfflineRL-Kit operate directly on state-action pairs from offline datasets, learning value functions and policies without constructing explicit environment models. These policies address the distribution shift problem inherent in offline RL through various regularization and conservative estimation techniques.

The framework provides eight model-free policy implementations, all inheriting from `BasePolicy` and designed to work with the `MFPolicyTrainer` training infrastructure.

## Algorithm Taxonomy

### Model-Free Policy Class Hierarchy

```mermaid
graph TB
    BasePolicy["BasePolicy<br/>(base_policy.py)"]
    
    BCPolicy["BCPolicy<br/>Behavioral Cloning"]
    SACPolicy["SACPolicy<br/>Soft Actor-Critic"]
    TD3Policy["TD3Policy<br/>Twin Delayed DDPG"]
    CQLPolicy["CQLPolicy<br/>Conservative Q-Learning"]
    IQLPolicy["IQLPolicy<br/>Implicit Q-Learning"]
    MCQPolicy["MCQPolicy<br/>Model-Consistent Q-Learning"]
    TD3BCPolicy["TD3BCPolicy<br/>TD3 + Behavior Cloning"]
    EDACPolicy["EDACPolicy<br/>Ensemble-Diversified Actor-Critic"]
    
    BasePolicy --> BCPolicy
    BasePolicy --> SACPolicy
    BasePolicy --> TD3Policy
    BasePolicy --> CQLPolicy
    BasePolicy --> IQLPolicy
    BasePolicy --> MCQPolicy
    BasePolicy --> TD3BCPolicy
    BasePolicy --> EDACPolicy
    
    subgraph "Value-Based Methods"
        CQLPolicy
        IQLPolicy
        MCQPolicy
        EDACPolicy
    end
    
    subgraph "Policy Gradient Methods"
        BCPolicy
        SACPolicy
        TD3Policy
        TD3BCPolicy
    end
```

**Model-Free Policy Categories**

| Category | Algorithms | Key Characteristics |
|----------|------------|-------------------|
| Imitation Learning | `BCPolicy` | Direct action cloning, no value function |
| Actor-Critic | `SACPolicy`, `TD3Policy`, `TD3BCPolicy` | Online RL adapted for offline data |
| Conservative Methods | `CQLPolicy`, `IQLPolicy`, `EDACPolicy` | Explicit out-of-distribution penalty |
| Hybrid Approaches | `MCQPolicy` | Model-consistency constraints |

Sources: [offlinerlkit/policy/__init__.py:3-11]()

## Core Architecture Components

### Neural Network Modules

Model-free policies are built from standardized neural network components that provide consistent interfaces across algorithms.

```mermaid
graph LR
    subgraph "Neural Network Modules"
        ActorProb["ActorProb<br/>actor_backbone + distribution"]
        Critic["Critic<br/>critic_backbone → Q-value"]
        EnsembleCritic["EnsembleCritic<br/>Multiple critic networks"]
    end
    
    subgraph "Backbone Networks"
        MLP["MLP<br/>Multi-layer perceptron"]
        Encoder["Encoder<br/>State preprocessing"]
    end
    
    subgraph "Action Distributions"
        TanhDiagGaussian["TanhDiagGaussian<br/>Continuous actions"]
        DiagGaussian["DiagGaussian<br/>Unbounded Gaussian"]
    end
    
    MLP --> ActorProb
    MLP --> Critic
    MLP --> EnsembleCritic
    TanhDiagGaussian --> ActorProb
    DiagGaussian --> ActorProb
    
    subgraph "Policy Classes"
        SACPolicy --> ActorProb
        SACPolicy --> Critic
        CQLPolicy --> ActorProb
        CQLPolicy --> Critic
        EDACPolicy --> ActorProb
        EDACPolicy --> EnsembleCritic
    end
```

**Component Responsibilities**

- **`ActorProb`**: Combines backbone network with probability distribution for stochastic policies
- **`Critic`**: State-action value function approximation using MLP backbone
- **`EnsembleCritic`**: Multiple critic networks for uncertainty estimation (used in EDAC)
- **`TanhDiagGaussian`**: Bounded continuous action distribution with learned variance

Sources: [run_example/run_cql.py:79-94](), [offlinerlkit/modules]()

## Training Infrastructure Integration

### Policy Training Flow

```mermaid
graph TB
    Dataset["D4RL Dataset<br/>qlearning_dataset()"]
    Buffer["ReplayBuffer<br/>buffer.load_dataset()"]
    
    subgraph "Policy Construction"
        ActorNet["actor_backbone: MLP"]
        CriticNet["critic1_backbone: MLP<br/>critic2_backbone: MLP"]
        Distribution["dist: TanhDiagGaussian"]
        
        ActorNet --> ActorProb
        Distribution --> ActorProb
        CriticNet --> Critic1["critic1: Critic"]
        CriticNet --> Critic2["critic2: Critic"]
    end
    
    subgraph "Optimizers"
        ActorOptim["actor_optim: torch.optim.Adam"]
        CriticOptim["critic1_optim: torch.optim.Adam<br/>critic2_optim: torch.optim.Adam"]
    end
    
    subgraph "Policy Instance"
        PolicyClass["CQLPolicy<br/>(or other model-free policy)"]
    end
    
    Trainer["MFPolicyTrainer<br/>policy_trainer.train()"]
    
    Dataset --> Buffer
    ActorProb --> PolicyClass
    Critic1 --> PolicyClass
    Critic2 --> PolicyClass
    ActorOptim --> PolicyClass
    CriticOptim --> PolicyClass
    
    PolicyClass --> Trainer
    Buffer --> Trainer
    
    Trainer --> TrainingLoop["Training Loop<br/>batch sampling → policy.learn()"]
```

**Training Process Steps**

1. **Data Loading**: Offline dataset loaded into `ReplayBuffer` via `qlearning_dataset()`
2. **Network Construction**: MLP backbones created for actor and critic components
3. **Policy Instantiation**: Specific policy class (e.g., `CQLPolicy`) constructed with networks and optimizers
4. **Trainer Setup**: `MFPolicyTrainer` orchestrates training loop with evaluation
5. **Learning**: Repeated calls to `policy.learn(batch)` update network parameters

Sources: [run_example/run_cql.py:59-165]()

## Implementation Patterns

### Basic Policy Structure

All model-free policies follow a consistent implementation pattern exemplified by `BCPolicy`:

```python
# Common interface methods required by BasePolicy
def train(self) -> None          # Set networks to training mode
def eval(self) -> None           # Set networks to evaluation mode  
def select_action(obs, deterministic) -> np.ndarray  # Action selection
def learn(batch) -> Dict[str, float]                 # Parameter updates
```

**Key Implementation Details**

- **State Management**: `train()` and `eval()` methods control network dropout/batch norm behavior
- **Action Selection**: `select_action()` provides deterministic and stochastic action sampling
- **Learning Interface**: `learn()` method takes batch dictionary and returns loss metrics
- **Device Handling**: All tensors automatically moved to specified device (CPU/GPU)

Sources: [offlinerlkit/policy/model_free/bc.py:22-44]()

### Conservative Policy Extensions

Advanced policies like `CQLPolicy` extend the basic pattern with algorithm-specific components:

**Conservative Q-Learning Specific Features**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `cql_weight` | Conservative loss weighting | Default: 5.0 for D4RL tasks |
| `temperature` | Q-value regularization | Default: 1.0 |
| `with_lagrange` | Adaptive conservative weighting | Boolean flag |
| `num_repeat_actions` | Out-of-distribution sampling | Default: 10 |

**Algorithm-Specific Parameters**

- **Max Q-Backup**: Use maximum Q-value for target computation
- **Deterministic Backup**: Remove entropy term from target values  
- **Lagrange Multipliers**: Automatically tune conservative loss weight
- **Temperature Scaling**: Control conservative loss magnitude

Sources: [run_example/run_cql.py:41-48](), [offlinerlkit/policy/model_based/combo.py:13-65]()

## Algorithm Categories

### Value-Based Conservative Methods

**Conservative Q-Learning (CQL)**
- Penalizes Q-values for out-of-distribution actions
- Supports both fixed and adaptive conservative weighting
- Most widely used offline RL algorithm

**Implicit Q-Learning (IQL)**  
- Avoids explicit policy evaluation during training
- Uses quantile regression for value learning
- Robust to hyperparameter choices

**Ensemble-Diversified Actor-Critic (EDAC)**
- Uses ensemble of critics for uncertainty estimation
- Diversified sampling during training
- State-of-the-art performance on continuous control

### Policy Gradient Methods

**Behavioral Cloning (BC)**
- Direct supervised learning on state-action pairs
- Simplest baseline for offline learning
- No value function required

**Soft Actor-Critic (SAC) / Twin Delayed DDPG (TD3)**
- Online RL algorithms adapted for offline data
- Require careful hyperparameter tuning
- Often used as baselines

Sources: [offlinerlkit/policy/__init__.py:4-11]()

---

# Page: Conservative Q-Learning (CQL)

# Conservative Q-Learning (CQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



## Purpose and Scope

This document covers the Conservative Q-Learning (CQL) algorithm implementation in OfflineRL-Kit, a model-free offline reinforcement learning method that addresses distribution shift by learning conservative Q-functions. CQL prevents overestimation of out-of-distribution actions by adding a conservative regularization term to the standard Q-learning objective.

For information about model-based algorithms that build on CQL, see [COMBO - Conservative Offline Model-Based Policy Optimization](#4.2.4). For other model-free approaches, see [Other Model-Free Algorithms](#4.1.4).

## Algorithm Overview

Conservative Q-Learning addresses the core challenge in offline RL where the learned policy may select actions not well-covered by the offline dataset, leading to overoptimistic Q-value estimates. CQL adds a regularization term that penalizes Q-values at out-of-distribution actions while maintaining or boosting Q-values at actions from the dataset.

The key innovation is the conservative loss that forces Q-functions to be lower-bounded by the dataset distribution:

```
Conservative Loss = α * log Σ exp(Q(s,a)) - Q(s,a_dataset)
```

Where the first term encourages lower Q-values for all possible actions, and the second term prevents underestimation for dataset actions.

**Sources:** [run_example/run_cql.py:20-23](), [offlinerlkit/policy/model_based/combo.py:13-16]()

## Implementation Architecture

### Class Hierarchy and Dependencies

```mermaid
graph TB
    subgraph "CQL Policy Architecture"
        BasePolicy["BasePolicy<br/>(Abstract Base)"] 
        CQLPolicy["CQLPolicy<br/>(offlinerlkit.policy.model_free.cql)"]
        COMBOPolicy["COMBOPolicy<br/>(model_based.combo)"]
        
        subgraph "Neural Network Components"
            ActorProb["ActorProb<br/>(offlinerlkit.modules)"]
            Critic1["Critic<br/>(critic1)"]
            Critic2["Critic<br/>(critic2)"]
            TanhDiagGaussian["TanhDiagGaussian<br/>(distribution)"]
            MLP["MLP<br/>(backbone networks)"]
        end
        
        subgraph "Training Infrastructure"
            MFPolicyTrainer["MFPolicyTrainer<br/>(policy_trainer)"]
            ReplayBuffer["ReplayBuffer<br/>(buffer)"]
            Logger["Logger<br/>(utils.logger)"]
        end
    end
    
    BasePolicy --> CQLPolicy
    CQLPolicy --> COMBOPolicy
    
    MLP --> ActorProb
    TanhDiagGaussian --> ActorProb
    MLP --> Critic1
    MLP --> Critic2
    
    ActorProb --> CQLPolicy
    Critic1 --> CQLPolicy
    Critic2 --> CQLPolicy
    
    CQLPolicy --> MFPolicyTrainer
    ReplayBuffer --> MFPolicyTrainer
    Logger --> MFPolicyTrainer
```

**Sources:** [run_example/run_cql.py:11-17](), [offlinerlkit/policy/__init__.py:7](), [offlinerlkit/policy/model_based/combo.py:9,13]()

### CQL-Specific Components

```mermaid
graph LR
    subgraph "CQL Configuration Parameters"
        cql_weight["cql_weight<br/>(regularization strength)"]
        temperature["temperature<br/>(softmax temperature)"]
        max_q_backup["max_q_backup<br/>(backup method)"]
        deterministic_backup["deterministic_backup<br/>(backup type)"]
        with_lagrange["with_lagrange<br/>(lagrange multiplier)"]
        lagrange_threshold["lagrange_threshold<br/>(constraint target)"]
        num_repeat_actions["num_repeat_actions<br/>(sampling count)"]
    end
    
    subgraph "Conservative Loss Computation"
        conservative_loss["calc_conservative_loss()"]
        pi_values["calc_pi_values()"]
        random_values["calc_random_values()"]
        cat_q["cat_q<br/>(concatenated Q-values)"]
        logsumexp["torch.logsumexp()"]
    end
    
    cql_weight --> conservative_loss
    temperature --> logsumexp
    num_repeat_actions --> pi_values
    num_repeat_actions --> random_values
    pi_values --> cat_q
    random_values --> cat_q
    cat_q --> logsumexp
    logsumexp --> conservative_loss
```

**Sources:** [run_example/run_cql.py:41-48](), [offlinerlkit/policy/model_based/combo.py:31-40]()

## Configuration and Hyperparameters

### Core CQL Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `cql_weight` | 5.0 | Weight for conservative regularization term |
| `temperature` | 1.0 | Temperature for softmax in conservative loss |
| `max_q_backup` | False | Use max Q-backup instead of expectation |
| `deterministic_backup` | True | Use deterministic policy for target |
| `with_lagrange` | False | Enable Lagrange multiplier constraint |
| `lagrange_threshold` | 10.0 | Target value for Lagrange constraint |
| `num_repeat_actions` | 10 | Number of action samples for expectation |

### Standard SAC Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `actor_lr` | 1e-4 | Actor network learning rate |
| `critic_lr` | 3e-4 | Critic network learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.005 | Target network soft update rate |
| `alpha` | 0.2 | Entropy regularization coefficient |
| `auto_alpha` | True | Automatic entropy tuning |

**Sources:** [run_example/run_cql.py:26-56](), [offlinerlkit/policy/model_based/combo.py:28-40]()

## Training Process

### CQL Training Pipeline

```mermaid
graph TB
    subgraph "Training Setup"
        dataset["D4RL Dataset<br/>(qlearning_dataset)"]
        env["Gym Environment<br/>(evaluation)"]
        buffer["ReplayBuffer<br/>(offline data)"]
    end
    
    subgraph "Policy Components"
        actor_backbone["MLP<br/>(actor_backbone)"]
        critic_backbones["MLP<br/>(critic1/2_backbone)"]
        dist["TanhDiagGaussian<br/>(action distribution)"]
        actor["ActorProb"]
        critics["Critic1, Critic2"]
    end
    
    subgraph "CQL Policy Creation"
        cql_policy["CQLPolicy<br/>(main algorithm)"]
        optimizers["Actor/Critic Optimizers"]
        alpha_config["Alpha Configuration<br/>(entropy tuning)"]
    end
    
    subgraph "Training Loop"
        trainer["MFPolicyTrainer"]
        batch_sample["Sample Batch"]
        conservative_loss["Compute Conservative Loss"]
        policy_update["Update Actor/Critics"]
        evaluation["Environment Evaluation"]
    end
    
    dataset --> buffer
    buffer --> trainer
    env --> trainer
    
    actor_backbone --> actor
    critic_backbones --> critics
    dist --> actor
    
    actor --> cql_policy
    critics --> cql_policy
    optimizers --> cql_policy
    alpha_config --> cql_policy
    
    cql_policy --> trainer
    trainer --> batch_sample
    batch_sample --> conservative_loss
    conservative_loss --> policy_update
    policy_update --> evaluation
    evaluation --> trainer
```

**Sources:** [run_example/run_cql.py:59-165](), [offlinerlkit/policy/model_based/combo.py:110-241]()

### Conservative Loss Computation Flow

```mermaid
graph TB
    subgraph "Input Batch Processing"
        batch["Training Batch<br/>(obss, actions, rewards)"]
        repeat_actions["num_repeat_actions<br/>(expand for sampling)"]
        tmp_obss["Expanded Observations<br/>(batch_size * num_repeat)"]
    end
    
    subgraph "Q-Value Sampling"
        pi_actions["Policy Actions<br/>(current policy)"]
        random_actions["Random Actions<br/>(uniform sampling)"]
        next_pi_actions["Next Policy Actions<br/>(target computation)"]
        
        q_pi["Q(s, π(s))"]
        q_random["Q(s, a_random)"]
        q_next_pi["Q(s', π(s'))"]
    end
    
    subgraph "Conservative Loss"
        cat_q["Concatenated Q-values<br/>[q_pi, q_next_pi, q_random]"]
        logsumexp_term["log Σ exp(Q/temp) * temp"]
        dataset_q["Q(s, a_dataset)"]
        conservative_loss["cql_weight * (logsumexp - dataset_q)"]
    end
    
    subgraph "Final Loss"
        td_loss["TD Loss<br/>(standard critic loss)"]
        total_loss["TD Loss + Conservative Loss"]
    end
    
    batch --> repeat_actions
    repeat_actions --> tmp_obss
    
    tmp_obss --> pi_actions
    tmp_obss --> random_actions
    tmp_obss --> next_pi_actions
    
    pi_actions --> q_pi
    random_actions --> q_random
    next_pi_actions --> q_next_pi
    
    q_pi --> cat_q
    q_random --> cat_q
    q_next_pi --> cat_q
    
    cat_q --> logsumexp_term
    batch --> dataset_q
    logsumexp_term --> conservative_loss
    dataset_q --> conservative_loss
    
    batch --> td_loss
    td_loss --> total_loss
    conservative_loss --> total_loss
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:169-203]()

## Usage Examples

### Basic CQL Training

The primary entry point for CQL training is through the example script:

```bash
python run_example/run_cql.py --task hopper-medium-v2 --cql-weight 5.0
```

### Policy Instantiation

```python
# From run_cql.py training setup
policy = CQLPolicy(
    actor,
    critic1,
    critic2,
    actor_optim,
    critic1_optim,
    critic2_optim,
    action_space=env.action_space,
    tau=args.tau,
    gamma=args.gamma,
    alpha=alpha,
    cql_weight=args.cql_weight,
    temperature=args.temperature,
    max_q_backup=args.max_q_backup,
    deterministic_backup=args.deterministic_backup,
    with_lagrange=args.with_lagrange,
    lagrange_threshold=args.lagrange_threshold,
    cql_alpha_lr=args.cql_alpha_lr,
    num_repeart_actions=args.num_repeat_actions
)
```

### Integration with Model-Based Methods

CQL serves as the base class for COMBO (Conservative Offline Model-Based Policy Optimization), demonstrating its extensibility:

```python
# From combo.py
class COMBOPolicy(CQLPolicy):
    def __init__(self, dynamics, ...):
        super().__init__(...)  # Inherits CQL functionality
        self.dynamics = dynamics  # Adds model-based components
```

**Sources:** [run_example/run_cql.py:109-128](), [offlinerlkit/policy/model_based/combo.py:13-61]()

### Recommended Hyperparameters

For D4RL-Gym tasks, the suggested configuration is:
- `cql_weight`: 5.0 
- `temperature`: 1.0
- Standard SAC hyperparameters for actor/critic learning rates

For AntMaze environments, reward normalization is applied: `(rewards - 0.5) * 4.0`

**Sources:** [run_example/run_cql.py:20-23](), [run_example/run_cql.py:63-65]()

---

# Page: Implicit Q-Learning (IQL)

# Implicit Q-Learning (IQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_iql.py](run_example/run_iql.py)

</details>



## Purpose and Scope

This document covers the Implicit Q-Learning (IQL) algorithm implementation in OfflineRL-Kit, a model-free offline reinforcement learning method that learns policies without explicit policy improvement steps. IQL is designed to avoid distributional shift issues common in offline RL by using implicit policy extraction through advantage-weighted behavioral cloning.

For information about other model-free algorithms, see [Other Model-Free Algorithms](#4.1.4). For model-based approaches, see [Model-Based Policies](#4.2).

## Algorithm Overview

IQL addresses offline RL challenges by separating policy extraction from Q-function learning. Instead of using explicit policy improvement that can lead to out-of-distribution actions, IQL learns a value function and extracts the policy implicitly through advantage-weighted regression.

### Key Characteristics

| Characteristic | Description |
|---|---|
| **Policy Type** | Model-free, off-policy |
| **Network Architecture** | Four networks: Actor, Q-critic (×2), V-critic |
| **Key Innovation** | Implicit policy extraction via expectile regression |
| **Primary Use Case** | Offline RL with distributional shift mitigation |
| **Stability** | High - avoids explicit policy improvement |

## Implementation Architecture

### Network Components

IQL requires four distinct neural networks, each serving a specific purpose in the algorithm:

```mermaid
graph TB
    subgraph "IQL Network Architecture"
        OBS[("observations")]
        ACT[("actions")]
        
        subgraph "Actor Network"
            ACTOR["ActorProb(actor_backbone, DiagGaussian)"]
        end
        
        subgraph "Critic Networks"
            Q1["Critic(critic_q1_backbone)"]
            Q2["Critic(critic_q2_backbone)"]
            V["Critic(critic_v_backbone)"]
        end
        
        subgraph "Outputs"
            POLICY_ACT["Policy Actions"]
            Q1_VAL["Q1 Values"]
            Q2_VAL["Q2 Values"]
            V_VAL["V Values"]
        end
    end
    
    OBS --> ACTOR
    OBS --> V
    OBS --> Q1
    OBS --> Q2
    ACT --> Q1
    ACT --> Q2
    
    ACTOR --> POLICY_ACT
    Q1 --> Q1_VAL
    Q2 --> Q2_VAL
    V --> V_VAL
    
    subgraph "Key Parameters"
        EXPECTILE["expectile: 0.7"]
        TEMP["temperature: 3.0"]
        TAU["tau: 0.005"]
        GAMMA["gamma: 0.99"]
    end
```

**Sources:** [run_example/run_iql.py:106-120](), [run_example/run_iql.py:139-153]()

### Component Responsibilities

| Component | Input | Output | Purpose |
|---|---|---|---|
| `ActorProb` | observations | action distribution | Policy network for action selection |
| `Critic` (Q1/Q2) | observations + actions | Q-values | Twin Q-function approximation |
| `Critic` (V) | observations | state values | Value function for advantage estimation |

## Configuration and Hyperparameters

### Core IQL Parameters

The `IQLPolicy` constructor accepts several algorithm-specific parameters:

```mermaid
graph LR
    subgraph "IQL Configuration"
        subgraph "Network Parameters"
            ACTOR_NET["actor: ActorProb"]
            Q1_NET["critic_q1: Critic"]
            Q2_NET["critic_q2: Critic"]
            V_NET["critic_v: Critic"]
        end
        
        subgraph "Optimizers"
            ACTOR_OPT["actor_optim"]
            Q1_OPT["critic_q1_optim"]
            Q2_OPT["critic_q2_optim"]
            V_OPT["critic_v_optim"]
        end
        
        subgraph "Algorithm Parameters"
            EXPECT["expectile: float"]
            TEMP["temperature: float"]
            TAU_PARAM["tau: float"]
            GAMMA_PARAM["gamma: float"]
        end
        
        subgraph "Environment"
            ACTION_SPACE["action_space: gym.spaces.Space"]
        end
    end
    
    ACTOR_NET --> ACTOR_OPT
    Q1_NET --> Q1_OPT
    Q2_NET --> Q2_OPT
    V_NET --> V_OPT
```

**Sources:** [run_example/run_iql.py:139-153]()

### Recommended Hyperparameters

Based on the implementation comments and default values:

| Parameter | Recommended Value | Description |
|---|---|---|
| `expectile` | 0.7 | Expectile parameter for value function learning |
| `temperature` | 3.0 | Temperature for policy extraction |
| `tau` | 0.005 | Soft update coefficient for target networks |
| `gamma` | 0.99 | Discount factor |
| `actor_lr` | 3e-4 | Actor learning rate |
| `critic_q_lr` | 3e-4 | Q-critic learning rate |
| `critic_v_lr` | 3e-4 | V-critic learning rate |

**Sources:** [run_example/run_iql.py:21-22](), [run_example/run_iql.py:25-46]()

## Training Pipeline Integration

### Training Flow

IQL integrates with the standard OfflineRL-Kit training infrastructure through the `MFPolicyTrainer`:

```mermaid
graph TB
    subgraph "IQL Training Pipeline"
        subgraph "Data Preparation"
            DATASET["D4RL Dataset"]
            BUFFER["ReplayBuffer"]
            NORM["Reward Normalization"]
        end
        
        subgraph "Network Initialization"
            MLP_ACTOR["MLP(actor_backbone)"]
            MLP_Q1["MLP(critic_q1_backbone)"]
            MLP_Q2["MLP(critic_q2_backbone)"]
            MLP_V["MLP(critic_v_backbone)"]
            DIST["DiagGaussian"]
        end
        
        subgraph "Policy Construction"
            IQL_POLICY["IQLPolicy"]
        end
        
        subgraph "Training Orchestration"
            TRAINER["MFPolicyTrainer"]
            LOGGER["Logger"]
            SCHEDULER["LR Scheduler (optional)"]
        end
        
        subgraph "Environment"
            ENV["Gym Environment"]
        end
    end
    
    DATASET --> BUFFER
    DATASET --> NORM
    
    MLP_ACTOR --> IQL_POLICY
    MLP_Q1 --> IQL_POLICY
    MLP_Q2 --> IQL_POLICY
    MLP_V --> IQL_POLICY
    DIST --> IQL_POLICY
    
    IQL_POLICY --> TRAINER
    BUFFER --> TRAINER
    ENV --> TRAINER
    LOGGER --> TRAINER
    SCHEDULER --> TRAINER
```

**Sources:** [run_example/run_iql.py:85-192]()

### Data Processing

IQL includes specific data preprocessing steps for different environment types:

| Environment Type | Preprocessing | Implementation |
|---|---|---|
| AntMaze tasks | Reward shift by -1.0 | [run_example/run_iql.py:89-90]() |
| Locomotion tasks | Reward normalization | [run_example/run_iql.py:91-92]() |
| Other tasks | Standard loading | [run_example/run_iql.py:88]() |

### Network Initialization

The implementation uses orthogonal initialization for improved training stability:

```mermaid
graph LR
    subgraph "Network Initialization"
        NETWORKS["Actor + 3 Critics"]
        ORTHOGONAL["Orthogonal Weight Init"]
        ZERO_BIAS["Zero Bias Init"]
        
        NETWORKS --> ORTHOGONAL
        NETWORKS --> ZERO_BIAS
    end
```

**Sources:** [run_example/run_iql.py:122-126]()

## Usage Example

The basic usage pattern follows the standard OfflineRL-Kit structure:

1. **Environment and Dataset Setup**: Load environment and offline dataset
2. **Network Construction**: Create actor and critic backbones with `MLP`
3. **Policy Instantiation**: Create `IQLPolicy` with networks and hyperparameters  
4. **Training**: Use `MFPolicyTrainer` for training orchestration

The complete training script demonstrates this pattern in [run_example/run_iql.py:85-192]().

## Integration Points

IQL integrates with several framework components:

| Component | Integration Point | Purpose |
|---|---|---|
| `MFPolicyTrainer` | Training orchestration | Handles training loop and evaluation |
| `ReplayBuffer` | Data management | Stores and samples offline dataset |
| `Logger` | Experiment tracking | Records training progress and metrics |
| `ActorProb`/`Critic` | Neural networks | Provides policy and value function approximation |

**Sources:** [run_example/run_iql.py:11-17](), [offlinerlkit/policy/__init__.py:8]()

---

# Page: Ensemble-Diversified Actor-Critic (EDAC)

# Ensemble-Diversified Actor-Critic (EDAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)
- [run_example/run_edac.py](run_example/run_edac.py)

</details>



## Purpose and Scope

This document covers the implementation and usage of the Ensemble-Diversified Actor-Critic (EDAC) algorithm within OfflineRL-Kit. EDAC is a model-free offline reinforcement learning algorithm that uses an ensemble of critics with diversification regularization to address overestimation bias and improve policy learning from static datasets.

For general information about model-free policies, see [Model-Free Policies](#4.1). For training infrastructure details, see [Policy Trainers](#5.1).

## Algorithm Overview

EDAC builds upon Soft Actor-Critic (SAC) by introducing two key innovations:
1. **Ensemble of Critics**: Multiple Q-function networks that provide more robust value estimates
2. **Diversification Regularization**: A gradient penalty term that encourages diversity among critic predictions

The algorithm aims to reduce overestimation bias common in offline RL while maintaining policy performance through ensemble averaging and explicit diversification.

Sources: [offlinerlkit/policy/model_free/edac.py:10-13]()

## Core Components Architecture

The following diagram shows how EDAC integrates with the OfflineRL-Kit framework:

### EDAC Policy Integration

```mermaid
graph TB
    subgraph "OfflineRL-Kit Framework"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        MFPolicyTrainer["MFPolicyTrainer<br/>(Training Orchestration)"]
        ReplayBuffer["ReplayBuffer<br/>(Dataset Management)"]
    end
    
    subgraph "EDAC Implementation"
        EDACPolicy["EDACPolicy<br/>(Main Algorithm)"]
        ActorProb["ActorProb<br/>(Policy Network)"]
        EnsembleCritic["EnsembleCritic<br/>(Value Networks)"]
        TanhDiagGaussian["TanhDiagGaussian<br/>(Action Distribution)"]
    end
    
    subgraph "Neural Networks"
        ActorMLP["MLP<br/>(Actor Backbone)"]
        EnsembleLinear["EnsembleLinear<br/>(Parallel Critics)"]
    end
    
    subgraph "Training Script"
        RunEDAC["run_edac.py<br/>(Training Setup)"]
    end
    
    BasePolicy --> EDACPolicy
    EDACPolicy --> MFPolicyTrainer
    ReplayBuffer --> MFPolicyTrainer
    
    ActorProb --> EDACPolicy
    EnsembleCritic --> EDACPolicy
    TanhDiagGaussian --> ActorProb
    
    ActorMLP --> ActorProb
    EnsembleLinear --> EnsembleCritic
    
    RunEDAC --> EDACPolicy
    RunEDAC --> MFPolicyTrainer
    RunEDAC --> ActorProb
    RunEDAC --> EnsembleCritic
```

Sources: [offlinerlkit/policy/model_free/edac.py:10-53](), [run_example/run_edac.py:84-129]()

### EDAC Algorithm Flow

```mermaid
graph TB
    subgraph "EDAC Learning Step"
        BatchSample["Batch Sampling<br/>from ReplayBuffer"]
        
        subgraph "Actor Update"
            ActorForward["actforward()<br/>Generate actions + log_probs"]
            CriticEval["critics(obs, actions)<br/>Get Q-values from ensemble"]
            ActorLoss["Actor Loss<br/>-min(Q) + alpha * log_probs"]
            ActorOptim["actor_optim.step()"]
        end
        
        subgraph "Alpha Update (Optional)"
            AlphaLoss["Alpha Loss<br/>-(log_alpha * entropy_target)"]
            AlphaOptim["alpha_optim.step()"]
        end
        
        subgraph "Critic Update"
            TargetQ["Target Q Computation<br/>critics_old(next_obs, next_actions)"]
            CriticLoss["MSE Loss<br/>(qs - target_q)^2"]
            
            subgraph "Diversification (eta > 0)"
                GradCompute["Gradient Computation<br/>autograd.grad(qs, actions)"]
                GradNorm["Gradient Normalization"]
                DivLoss["Diversification Loss<br/>Pairwise gradient similarities"]
            end
            
            CriticOptim["critics_optim.step()"]
        end
        
        SoftUpdate["_sync_weight()<br/>Soft update target critics"]
    end
    
    BatchSample --> ActorForward
    ActorForward --> CriticEval
    CriticEval --> ActorLoss
    ActorLoss --> ActorOptim
    
    ActorForward --> AlphaLoss
    AlphaLoss --> AlphaOptim
    
    BatchSample --> TargetQ
    TargetQ --> CriticLoss
    CriticLoss --> GradCompute
    GradCompute --> GradNorm
    GradNorm --> DivLoss
    DivLoss --> CriticOptim
    CriticOptim --> SoftUpdate
```

Sources: [offlinerlkit/policy/model_free/edac.py:88-166]()

## Implementation Details

### EDACPolicy Class

The `EDACPolicy` class implements the core EDAC algorithm with the following key components:

| Component | Type | Description |
|-----------|------|-------------|
| `actor` | `ActorProb` | Policy network with probabilistic output |
| `critics` | `EnsembleCritic` | Ensemble of Q-function networks |
| `critics_old` | `EnsembleCritic` | Target critic networks for stable training |
| `_eta` | `float` | Diversification coefficient for gradient penalty |
| `_num_critics` | `int` | Number of critics in ensemble |

Sources: [offlinerlkit/policy/model_free/edac.py:15-53]()

### Key Methods

#### Actor Forward Pass
```python
def actforward(self, obs: torch.Tensor, deterministic: bool = False) -> Tuple[torch.Tensor, torch.Tensor]:
    # Returns action and log probability
```

#### Learning Step
```python
def learn(self, batch: Dict) -> Dict:
    # Main training logic with actor, critic, and diversification updates
```

#### Action Selection
```python
def select_action(self, obs: np.ndarray, deterministic: bool = False) -> np.ndarray:
    # Action selection for environment interaction
```

Sources: [offlinerlkit/policy/model_free/edac.py:66-87](), [offlinerlkit/policy/model_free/edac.py:88-166](), [offlinerlkit/policy/model_free/edac.py:79-86]()

### EnsembleCritic Module

The `EnsembleCritic` uses `EnsembleLinear` layers to efficiently compute multiple Q-values in parallel:

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs_dim` | `int` | Observation dimension |
| `action_dim` | `int` | Action dimension |
| `hidden_dims` | `List[int]` | Hidden layer dimensions |
| `num_ensemble` | `int` | Number of critics in ensemble |

The forward pass returns Q-values with shape `[num_ensemble, batch_size, 1]`.

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Hyperparameters and Configuration

### Key Hyperparameters

| Parameter | Default | Description | Environment-Specific Values |
|-----------|---------|-------------|----------------------------|
| `num_critics` | 50 | Number of critics in ensemble | 10 (locomotion), 50 (hopper) |
| `eta` | 1.0 | Diversification coefficient | 1.0 (most), 5.0 (expert) |
| `actor_lr` | 1e-4 | Actor learning rate | - |
| `critic_lr` | 3e-4 | Critic learning rate | - |
| `tau` | 0.005 | Soft update coefficient | - |
| `gamma` | 0.99 | Discount factor | - |
| `alpha` | 0.2 | Entropy regularization | Auto-tuned by default |

### Environment-Specific Recommendations

The training script includes suggested hyperparameters for different D4RL environments:

```python
# halfcheetah-medium-v2: num-critics=10, eta=1.0
# hopper-medium-v2: num-critics=50, eta=1.0
# walker2d-medium-v2: num-critics=10, eta=1.0
# halfcheetah-medium-expert-v2: num-critics=10, eta=5.0
# hopper-medium-expert-v2: num-critics=50, eta=1.0
# walker2d-medium-expert-v2: num-critics=10, eta=5.0
```

Sources: [run_example/run_edac.py:20-32]()

## Usage Example

### Basic Training Setup

The following shows the complete setup for training EDAC on a D4RL environment:

```python
# Create environment and load dataset
env = gym.make("hopper-medium-v2")
dataset = qlearning_dataset(env)

# Create neural networks
actor_backbone = MLP(input_dim=obs_dim, hidden_dims=[256, 256, 256])
dist = TanhDiagGaussian(latent_dim=actor_backbone.output_dim, output_dim=action_dim)
actor = ActorProb(actor_backbone, dist, device)

critics = EnsembleCritic(obs_dim, action_dim, [256, 256, 256], num_ensemble=50)

# Create policy
policy = EDACPolicy(
    actor=actor,
    critics=critics,
    actor_optim=actor_optim,
    critics_optim=critics_optim,
    eta=1.0
)

# Train with MFPolicyTrainer
trainer = MFPolicyTrainer(policy=policy, eval_env=env, buffer=buffer, logger=logger)
trainer.train()
```

Sources: [run_example/run_edac.py:84-166]()

### Command Line Usage

```bash
python run_example/run_edac.py --task hopper-medium-v2 --num-critics 50 --eta 1.0 --seed 1
```

Sources: [run_example/run_edac.py:35-61]()

## Diversification Mechanism

The core innovation of EDAC is the diversification regularization term that encourages critics to have different gradients:

### Gradient Penalty Computation

1. **Gradient Computation**: Compute gradients of each critic's Q-value with respect to actions
2. **Normalization**: Normalize gradients to unit length
3. **Similarity Matrix**: Compute pairwise cosine similarities between normalized gradients
4. **Penalty**: Add penalty proportional to off-diagonal similarities

The diversification loss is controlled by the `eta` parameter and is only active when `eta > 0`.

Sources: [offlinerlkit/policy/model_free/edac.py:136-149]()

---

# Page: Other Model-Free Algorithms

# Other Model-Free Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_example/run_bc.py](run_example/run_bc.py)
- [run_example/run_mcq.py](run_example/run_mcq.py)
- [run_example/run_td3bc.py](run_example/run_td3bc.py)

</details>



This page documents the remaining model-free algorithms in OfflineRL-Kit that are not covered in the dedicated sections for CQL, IQL, and EDAC. These algorithms include TD3BC (TD3 + Behavior Cloning), Behavioral Cloning (BC), and MCQ (Model-Consistent Q-Learning). For information about the core model-free algorithms CQL, IQL, and EDAC, see sections [4.1.1](#4.1.1), [4.1.2](#4.1.2), and [4.1.3](#4.1.3) respectively.

## Overview

The three algorithms covered in this section represent different approaches to offline reinforcement learning:

- **Behavioral Cloning (BC)**: A purely supervised learning approach that directly imitates the behavior policy
- **TD3BC**: Combines the TD3 actor-critic algorithm with a behavior cloning penalty term
- **MCQ**: Uses model-consistent value functions with behavior policy constraints

All three algorithms are implemented as policy classes that inherit from the base policy interface and can be trained using the `MFPolicyTrainer`.

## Algorithm Comparison

| Algorithm | Policy Type | Critics | Behavior Modeling | Key Innovation |
|-----------|-------------|---------|-------------------|----------------|
| BC | Deterministic | None | Direct imitation | Supervised learning |
| TD3BC | Deterministic | Dual Q-networks | BC penalty | Combines RL + imitation |
| MCQ | Stochastic | Dual Q-networks | VAE behavior policy | Model-consistent values |

## Behavioral Cloning (BC)

Behavioral Cloning is the simplest offline RL algorithm, treating the problem as supervised learning where the policy directly learns to imitate the actions in the dataset.

### Implementation

The `BCPolicy` class [offlinerlkit/policy/model_free/bc.py]() implements behavioral cloning using only an actor network. The policy minimizes the mean squared error between predicted and dataset actions:

```python
# Key components from run_example/run_bc.py
actor = Actor(actor_backbone, args.action_dim, max_action=args.max_action, device=args.device)
policy = BCPolicy(actor, actor_optim)
```

### Architecture

BC Policy Architecture:
```mermaid
graph TB
    subgraph "BCPolicy Components"
        OBS["Observation Input"]
        ACTOR["Actor Network<br/>(MLP backbone)"]
        ACTION["Action Output<br/>(deterministic)"]
        LOSS["MSE Loss<br/>vs dataset actions"]
    end
    
    OBS --> ACTOR
    ACTOR --> ACTION
    ACTION --> LOSS
    
    subgraph "Training Process"
        DATASET["Dataset Actions"]
        OPTIM["Adam Optimizer"]
    end
    
    DATASET --> LOSS
    LOSS --> OPTIM
    OPTIM --> ACTOR
```

Sources: [run_example/run_bc.py:62-68]()

### Usage Characteristics

- **Simplicity**: No value functions or complex RL objectives
- **Fast Training**: Pure supervised learning with simple MSE loss
- **Limited Performance**: Cannot improve beyond behavior policy quality
- **Hyperparameters**: Only requires actor learning rate and network architecture

## TD3BC (TD3 + Behavior Cloning)

TD3BC enhances the TD3 algorithm with a behavior cloning penalty term to prevent the policy from deviating too far from the behavior policy, addressing the distribution shift problem in offline RL.

### Implementation

The `TD3BCPolicy` class combines TD3's dual critic architecture with a behavior cloning penalty controlled by the `alpha` parameter:

```python
# Key components from run_example/run_td3bc.py
policy = TD3BCPolicy(
    actor, critic1, critic2,
    actor_optim, critic1_optim, critic2_optim,
    tau=args.tau, gamma=args.gamma, max_action=args.max_action,
    exploration_noise=GaussianNoise(sigma=args.exploration_noise),
    policy_noise=args.policy_noise, noise_clip=args.noise_clip,
    update_actor_freq=args.update_actor_freq,
    alpha=args.alpha,  # BC penalty weight (suggested: 2.5)
    scaler=scaler
)
```

### Architecture

TD3BC Policy Architecture:
```mermaid
graph TB
    subgraph "TD3BC Policy Components"
        OBS["Observation Input"]
        ACTOR["Actor Network<br/>(deterministic)"]
        CRITIC1["Critic1 Network<br/>(Q-function)"]
        CRITIC2["Critic2 Network<br/>(Q-function)"]
        
        TARGET_ACTOR["Target Actor"]
        TARGET_CRITIC1["Target Critic1"]
        TARGET_CRITIC2["Target Critic2"]
        
        BC_LOSS["BC Loss<br/>(MSE vs dataset)"]
        Q_LOSS["Critic Loss<br/>(Bellman error)"]
        ACTOR_LOSS["Actor Loss<br/>(Q-value + α*BC)"]
    end
    
    subgraph "Noise Components"
        POLICY_NOISE["Policy Noise<br/>(target smoothing)"]
        EXPLORATION_NOISE["Exploration Noise<br/>(training)"]
    end
    
    OBS --> ACTOR
    OBS --> CRITIC1
    OBS --> CRITIC2
    
    ACTOR --> TARGET_ACTOR
    CRITIC1 --> TARGET_CRITIC1
    CRITIC2 --> TARGET_CRITIC2
    
    TARGET_ACTOR --> POLICY_NOISE
    POLICY_NOISE --> Q_LOSS
    
    ACTOR --> EXPLORATION_NOISE
    EXPLORATION_NOISE --> BC_LOSS
    
    CRITIC1 --> Q_LOSS
    CRITIC2 --> Q_LOSS
    Q_LOSS --> ACTOR_LOSS
    BC_LOSS --> ACTOR_LOSS
```

Sources: [run_example/run_td3bc.py:97-113]()

### Key Hyperparameters

- `alpha`: Behavior cloning penalty weight (suggested: 2.5 for all D4RL tasks)
- `policy_noise`: Target policy smoothing noise (default: 0.2)
- `noise_clip`: Noise clipping range (default: 0.5)
- `update_actor_freq`: Actor update frequency (default: 2)

## MCQ (Model-Consistent Q-Learning)

MCQ addresses the overestimation problem in offline RL by using model-consistent value functions and constraining the policy to stay close to a learned behavior policy.

### Implementation

The `MCQPolicy` class uses a probabilistic actor with `TanhDiagGaussian` distribution and a VAE to model the behavior policy:

```python
# Key components from run_example/run_mcq.py
dist = TanhDiagGaussian(
    latent_dim=getattr(actor_backbone, "output_dim"),
    output_dim=args.action_dim, unbounded=True,
    conditioned_sigma=True, max_mu=args.max_action
)
actor = ActorProb(actor_backbone, dist, args.device)

behavior_policy = VAE(
    input_dim=np.prod(args.obs_shape), output_dim=args.action_dim,
    hidden_dim=750, latent_dim=args.action_dim*2,
    max_action=args.max_action, device=args.device
)

policy = MCQPolicy(
    actor, critic1, critic2, behavior_policy,
    actor_optim, critic1_optim, critic2_optim, behavior_policy_optim,
    tau=args.tau, gamma=args.gamma, alpha=alpha,
    lmbda=args.lmbda,  # model consistency weight
    num_sampled_actions=args.num_sampled_actions
)
```

### Architecture

MCQ Policy Architecture:
```mermaid
graph TB
    subgraph "MCQ Policy Components"
        OBS["Observation Input"]
        
        ACTOR["ActorProb<br/>(stochastic policy)"]
        DIST["TanhDiagGaussian<br/>(action distribution)"]
        
        CRITIC1["Critic1 Network"]
        CRITIC2["Critic2 Network"]
        
        VAE["VAE Behavior Policy<br/>(latent_dim = 2*action_dim)"]
        VAE_ENCODER["VAE Encoder"]
        VAE_DECODER["VAE Decoder"]
        
        ALPHA["Temperature α<br/>(auto-tuned)"]
    end
    
    subgraph "Loss Components"
        ACTOR_LOSS["Actor Loss<br/>(SAC + consistency)"]
        CRITIC_LOSS["Critic Loss<br/>(model-consistent)"]
        VAE_LOSS["VAE Loss<br/>(reconstruction + KL)"]
        ALPHA_LOSS["Alpha Loss<br/>(entropy target)"]
    end
    
    subgraph "Sampling Process"
        SAMPLE_ACTIONS["Sample Actions<br/>(num_sampled_actions)"]
        CONSISTENCY["Model Consistency<br/>(λ parameter)"]
    end
    
    OBS --> ACTOR
    OBS --> VAE
    ACTOR --> DIST
    DIST --> SAMPLE_ACTIONS
    
    VAE --> VAE_ENCODER
    VAE_ENCODER --> VAE_DECODER
    VAE_DECODER --> VAE_LOSS
    
    OBS --> CRITIC1
    OBS --> CRITIC2
    SAMPLE_ACTIONS --> CRITIC1
    SAMPLE_ACTIONS --> CRITIC2
    
    CRITIC1 --> CONSISTENCY
    CRITIC2 --> CONSISTENCY
    CONSISTENCY --> CRITIC_LOSS
    
    ALPHA --> ACTOR_LOSS
    CRITIC_LOSS --> ACTOR_LOSS
```

Sources: [run_example/run_mcq.py:94-119]()

### Key Hyperparameters

- `lmbda`: Model consistency weight (default: 0.9)
- `num_sampled_actions`: Number of actions sampled for consistency (default: 10)
- `behavior_policy_lr`: VAE learning rate (default: 1e-3)
- `auto_alpha`: Automatic entropy coefficient tuning

## Training Flow Comparison

Training Flow for All Three Algorithms:
```mermaid
graph TB
    subgraph "Common Training Setup"
        ENV["gym.make(task)"]
        DATASET["D4RL Dataset<br/>(qlearning_dataset)"]
        BUFFER["ReplayBuffer<br/>(load_dataset)"]
        TRAINER["MFPolicyTrainer"]
    end
    
    subgraph "BC Training"
        BC_ACTOR["Actor Network"]
        BC_POLICY["BCPolicy"]
        BC_LOSS["MSE Loss"]
    end
    
    subgraph "TD3BC Training"
        TD3BC_ACTOR["Actor + 2 Critics"]
        TD3BC_POLICY["TD3BCPolicy"]
        TD3BC_LOSS["Q-Loss + α*BC-Loss"]
        TD3BC_NOISE["GaussianNoise"]
    end
    
    subgraph "MCQ Training"
        MCQ_ACTOR["ActorProb + 2 Critics + VAE"]
        MCQ_POLICY["MCQPolicy"]
        MCQ_LOSS["SAC + Consistency Loss"]
        MCQ_SAMPLE["Action Sampling"]
    end
    
    ENV --> DATASET
    DATASET --> BUFFER
    
    BUFFER --> BC_POLICY
    BUFFER --> TD3BC_POLICY
    BUFFER --> MCQ_POLICY
    
    BC_ACTOR --> BC_POLICY
    BC_POLICY --> BC_LOSS
    
    TD3BC_ACTOR --> TD3BC_POLICY
    TD3BC_NOISE --> TD3BC_POLICY
    TD3BC_POLICY --> TD3BC_LOSS
    
    MCQ_ACTOR --> MCQ_POLICY
    MCQ_SAMPLE --> MCQ_POLICY
    MCQ_POLICY --> MCQ_LOSS
    
    BC_POLICY --> TRAINER
    TD3BC_POLICY --> TRAINER
    MCQ_POLICY --> TRAINER
```

Sources: [run_example/run_bc.py:35-94](), [run_example/run_td3bc.py:51-139](), [run_example/run_mcq.py:46-156]()

## Usage Examples

All three algorithms follow the standard OfflineRL-Kit training pattern:

1. **Environment and Dataset Setup**: Use D4RL datasets with gym environments
2. **Model Creation**: Initialize networks with MLP backbones
3. **Policy Instantiation**: Create algorithm-specific policy objects
4. **Training**: Use `MFPolicyTrainer` for orchestrated training

### Common Usage Pattern

```python
# Standard setup (common to all three)
env = gym.make(task)
dataset = qlearning_dataset(env)
buffer = ReplayBuffer(...)
buffer.load_dataset(dataset)

# Algorithm-specific policy creation
policy = AlgorithmPolicy(...)  # BC, TD3BC, or MCQ

# Training
trainer = MFPolicyTrainer(policy=policy, eval_env=env, buffer=buffer, ...)
trainer.train()
```

### Algorithm Selection Guidelines

- **Use BC** for quick baselines and when dataset quality is high
- **Use TD3BC** when you need better performance than BC but want deterministic policies  
- **Use MCQ** when you need stochastic policies and want to handle distribution shift carefully

Sources: [run_example/run_bc.py](), [run_example/run_td3bc.py](), [run_example/run_mcq.py]()

---

# Page: Model-Based Policies

# Model-Based Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/dynamics/ensemble_dynamics.py](offlinerlkit/dynamics/ensemble_dynamics.py)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_based/mopo.py](offlinerlkit/policy/model_based/mopo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)

</details>



This document covers the model-based offline reinforcement learning algorithms implemented in OfflineRL-Kit. Model-based policies learn explicit dynamics models and use them to generate synthetic experience for policy training. This page focuses on the policy implementations and their common patterns. For dynamics model implementations, see [Dynamics Models](#5.4). For training infrastructure specific to model-based algorithms, see [Policy Trainers](#5.1).

## Overview

Model-based offline RL algorithms address the distribution shift problem by learning explicit environment dynamics models from offline data. These models are then used to generate synthetic experience, enabling the policy to be trained on a larger, more diverse dataset while maintaining proximity to the offline data distribution.

The framework implements four main model-based algorithms:
- **MOPO** (`MOPOPolicy`) - Model-based Offline Policy Optimization
- **COMBO** (`COMBOPolicy`) - Conservative Offline Model-Based Policy Optimization  
- **MOBILE** (`MOBILEPolicy`) - Model-Bellman Inconsistency Penalized Offline RL
- **RAMBO** (`RAMBOPolicy`) - Robust Adversarial Model-Based Offline RL

All model-based policies share a common architectural pattern: they extend existing model-free algorithms and add dynamics-based rollout capabilities.

Sources: [offlinerlkit/policy/__init__.py:13-17]()

## Model-Based Architecture Pattern

### Class Hierarchy

```mermaid
graph TB
    BasePolicy["BasePolicy<br/>Abstract base class"]
    
    SACPolicy["SACPolicy<br/>Soft Actor-Critic"]
    CQLPolicy["CQLPolicy<br/>Conservative Q-Learning"]
    
    MOPOPolicy["MOPOPolicy<br/>MOPO algorithm"]
    COMBOPolicy["COMBOPolicy<br/>COMBO algorithm"]
    MOBILEPolicy["MOBILEPolicy<br/>MOBILE algorithm"]
    RAMBOPolicy["RAMBOPolicy<br/>RAMBO algorithm"]
    
    EnsembleDynamics["EnsembleDynamics<br/>Dynamics model"]
    
    BasePolicy --> SACPolicy
    BasePolicy --> CQLPolicy
    
    SACPolicy --> MOPOPolicy  
    CQLPolicy --> COMBOPolicy
    SACPolicy --> MOBILEPolicy
    SACPolicy --> RAMBOPolicy
    
    EnsembleDynamics --> MOPOPolicy
    EnsembleDynamics --> COMBOPolicy
    EnsembleDynamics --> MOBILEPolicy
    EnsembleDynamics --> RAMBOPolicy
```

Sources: [offlinerlkit/policy/model_based/mopo.py:9-13](), [offlinerlkit/policy/model_based/combo.py:9-13]()

### Training Data Flow

```mermaid
graph LR
    OfflineData["D4RL Offline Dataset<br/>Real transitions"]
    RealBuffer["Real Buffer<br/>ReplayBuffer"]
    
    DynamicsModel["EnsembleDynamics<br/>Learned environment model"]
    PolicyRollout["Policy Rollout<br/>rollout() method"]
    FakeBuffer["Fake Buffer<br/>Synthetic transitions"]
    
    MixedBatch["Mixed Batch<br/>real + fake data"]
    PolicyUpdate["Policy Update<br/>learn() method"]
    
    OfflineData --> RealBuffer
    RealBuffer --> DynamicsModel
    DynamicsModel --> PolicyRollout
    PolicyRollout --> FakeBuffer
    RealBuffer --> MixedBatch
    FakeBuffer --> MixedBatch
    MixedBatch --> PolicyUpdate
```

Sources: [offlinerlkit/policy/model_based/mopo.py:45-79](), [offlinerlkit/policy/model_based/combo.py:67-108]()

## Common Components

### Dynamics Integration

All model-based policies accept a `dynamics` parameter of type `BaseDynamics`. The ensemble dynamics model provides uncertainty estimates and is used for generating rollouts.

| Component | Type | Purpose |
|-----------|------|---------|
| `dynamics` | `BaseDynamics` | Environment model for rollouts |
| `rollout()` | Method | Generate synthetic trajectories |
| `step()` | Dynamics method | Single step prediction with uncertainty |

### Rollout Method Pattern

All model-based policies implement a `rollout` method with consistent signature:

```python
def rollout(
    self,
    init_obss: np.ndarray,
    rollout_length: int
) -> Tuple[Dict[str, np.ndarray], Dict]:
```

The method performs model-based rollouts using the current policy and learned dynamics, returning synthetic transitions and rollout statistics.

Sources: [offlinerlkit/policy/model_based/mopo.py:45-49](), [offlinerlkit/policy/model_based/combo.py:67-71]()

### Mixed Training Pattern

Model-based policies train on mixed batches containing both real and synthetic data:

```mermaid
graph TB
    BatchInput["Training Batch Input<br/>{real: real_batch, fake: fake_batch}"]
    
    RealBatch["real_batch<br/>Original offline data"]
    FakeBatch["fake_batch<br/>Model-generated data"]
    
    MixBatch["mix_batch<br/>Concatenated real + fake"]
    
    PolicyLoss["Policy Loss Computation<br/>Based on mixed data"]
    
    BatchInput --> RealBatch
    BatchInput --> FakeBatch
    RealBatch --> MixBatch
    FakeBatch --> MixBatch
    MixBatch --> PolicyLoss
```

Sources: [offlinerlkit/policy/model_based/mopo.py:82-84](), [offlinerlkit/policy/model_based/combo.py:111-115]()

## Dynamics Model Integration

### EnsembleDynamics Features

The `EnsembleDynamics` class provides several key capabilities for model-based RL:

| Feature | Method | Description |
|---------|--------|-------------|
| Forward prediction | `step()` | Single step with uncertainty sampling |
| Uncertainty modes | `__init__` parameter | `"aleatoric"`, `"pairwise-diff"`, `"ensemble_std"` |
| Penalty mechanism | `penalty_coef` | Reward penalty based on model uncertainty |
| Elite selection | `select_elites()` | Choose best performing ensemble members |

### Uncertainty-Based Penalties

Model-based policies can incorporate uncertainty penalties to discourage exploitation of model errors:

```python
# From EnsembleDynamics.step()
if self._penalty_coef:
    if self._uncertainty_mode == "aleatoric":
        penalty = np.amax(np.linalg.norm(std, axis=2), axis=0)
    elif self._uncertainty_mode == "pairwise-diff":
        # Pairwise difference between ensemble members
    elif self._uncertainty_mode == "ensemble_std":
        # Standard deviation across ensemble
    
    reward = reward - self._penalty_coef * penalty
```

Sources: [offlinerlkit/dynamics/ensemble_dynamics.py:56-72]()

## Algorithm-Specific Patterns

### MOPO (Model-based Offline Policy Optimization)

`MOPOPolicy` extends `SACPolicy` and implements the standard model-based approach without conservative constraints.

Key characteristics:
- Pure model-based extension of SAC
- Simple mixed training on real + synthetic data
- No additional conservatism beyond uncertainty penalties

Sources: [offlinerlkit/policy/model_based/mopo.py:13-16]()

### COMBO (Conservative Offline Model-Based Policy Optimization)

`COMBOPolicy` extends `CQLPolicy` and combines conservative Q-learning with model-based rollouts.

Key characteristics:
- Inherits CQL's conservative Q-function updates
- Supports different state distributions for conservatism (`rho_s` parameter)
- Can use uniform random rollouts for exploration (`uniform_rollout`)

Configuration options:
- `rho_s`: `"mix"` (default) or `"model"` for conservative loss computation
- `uniform_rollout`: Boolean for using random actions in rollouts

Sources: [offlinerlkit/policy/model_based/combo.py:13-16](), [offlinerlkit/policy/model_based/combo.py:38-41]()

### Conservative Loss with Model Data

COMBO can compute conservative losses using different data distributions:

```python
# Conservative loss can use model-generated data
if self._rho_s == "model":
    obss, actions, next_obss = fake_batch["observations"], \
        fake_batch["actions"], fake_batch["next_observations"]
```

Sources: [offlinerlkit/policy/model_based/combo.py:164-167]()

## Implementation Details

### Rollout Termination Handling

Model-based rollouts handle episode termination by masking terminated trajectories:

```python
nonterm_mask = (~terminals).flatten()
if nonterm_mask.sum() == 0:
    break
observations = next_observations[nonterm_mask]
```

This ensures rollouts stop early when all trajectories terminate, improving efficiency.

Sources: [offlinerlkit/policy/model_based/mopo.py:69-73](), [offlinerlkit/policy/model_based/combo.py:98-102]()

### Rollout Statistics

All rollout methods return statistics for monitoring:

```python
return rollout_transitions, \
    {"num_transitions": num_transitions, "reward_mean": rewards_arr.mean()}
```

These statistics help track rollout quality and sample efficiency during training.

Sources: [offlinerlkit/policy/model_based/mopo.py:78-79](), [offlinerlkit/policy/model_based/combo.py:107-108]()

---

# Page: RAMBO - Robust Adversarial Model-Based Offline RL

# RAMBO - Robust Adversarial Model-Based Offline RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/model_based/rambo.py](offlinerlkit/policy/model_based/rambo.py)
- [run_example/run_rambo.py](run_example/run_rambo.py)

</details>



## Purpose and Scope

This document covers the RAMBO (Robust Adversarial Model-Based Offline Reinforcement Learning) algorithm implementation in OfflineRL-Kit. RAMBO extends model-based offline RL by incorporating adversarial training of dynamics models to improve robustness against model errors. This page focuses specifically on the `RAMBOPolicy` class and its training infrastructure.

For general model-based policy concepts, see [Model-Based Policies](#4.2). For other model-based algorithms like MOPO, see [MOPO](#4.2.3), [MOBILE](#4.2.2), and [COMBO](#4.2.4).

## Algorithm Overview

RAMBO addresses the distribution shift problem in offline RL by training dynamics models adversarially. Instead of simply maximizing likelihood on the offline dataset, RAMBO alternates between:
1. Standard supervised learning on real data
2. Adversarial training where the dynamics model learns to generate challenging scenarios that reduce policy performance

This adversarial training makes the dynamics model more robust to the distribution shift between offline data and policy rollouts.

**Key Paper Reference**: [RAMBO-RL: Robust Adversarial Model-Based Offline Reinforcement Learning](https://arxiv.org/abs/2204.12581)

Sources: [offlinerlkit/policy/model_based/rambo.py:17-19]()

## Key Components and Architecture

### Class Hierarchy and Dependencies

```mermaid
graph TB
    subgraph "RAMBO Implementation"
        RAMBOPolicy["RAMBOPolicy"]
        MOPOPolicy["MOPOPolicy"]
        BasePolicy["BasePolicy"]
    end
    
    subgraph "Neural Network Components"
        ActorProb["ActorProb"]
        Critic1["Critic"]
        Critic2["Critic"]
        EnsembleDynamicsModel["EnsembleDynamicsModel"]
    end
    
    subgraph "Training Infrastructure"
        MBPolicyTrainer["MBPolicyTrainer"]
        EnsembleDynamics["EnsembleDynamics"]
        StandardScaler["StandardScaler"]
    end
    
    subgraph "Optimizers"
        ActorOptim["actor_optim"]
        Critic1Optim["critic1_optim"]
        Critic2Optim["critic2_optim"]
        DynamicsAdvOptim["dynamics_adv_optim"]
    end
    
    RAMBOPolicy --> MOPOPolicy
    MOPOPolicy --> BasePolicy
    
    RAMBOPolicy --> ActorProb
    RAMBOPolicy --> Critic1
    RAMBOPolicy --> Critic2
    RAMBOPolicy --> EnsembleDynamics
    RAMBOPolicy --> StandardScaler
    
    EnsembleDynamics --> EnsembleDynamicsModel
    
    RAMBOPolicy --> ActorOptim
    RAMBOPolicy --> Critic1Optim
    RAMBOPolicy --> Critic2Optim
    RAMBOPolicy --> DynamicsAdvOptim
    
    MBPolicyTrainer --> RAMBOPolicy
```

Sources: [offlinerlkit/policy/model_based/rambo.py:16](), [run_example/run_rambo.py:12-19]()

### Core RAMBO Components

| Component | Type | Purpose |
|-----------|------|---------|
| `dynamics` | `EnsembleDynamics` | Ensemble dynamics model for state transitions |
| `actor` | `ActorProb` | Policy network with stochastic output |
| `critic1`, `critic2` | `Critic` | Twin critic networks for Q-value estimation |
| `dynamics_adv_optim` | `torch.optim.Adam` | Optimizer for adversarial dynamics training |
| `adv_weight` | `float` | Weight balancing supervised vs adversarial loss |
| `adv_rollout_length` | `int` | Length of adversarial rollouts |
| `scaler` | `StandardScaler` | Observation normalization |

Sources: [offlinerlkit/policy/model_based/rambo.py:21-41]()

## Adversarial Training Mechanism

### Adversarial Loss Computation

The core innovation of RAMBO is its adversarial training mechanism implemented in `dynamics_step_and_forward`:

```mermaid
graph TB
    subgraph "Adversarial Training Step"
        InitObs["init_obss<br/>Real buffer sample"]
        PolicyAction["select_action()<br/>Generate actions with current policy"]
        DynamicsForward["dynamics.model()<br/>Forward through ensemble"]
        AdvantageComp["Advantage Calculation<br/>value - value_baseline"]
        AdvLoss["Adversarial Loss<br/>log_prob * advantage"]
        SLLoss["Supervised Loss<br/>MSE on real data"]
        TotalLoss["Total Loss<br/>adv_weight * adv_loss + sl_loss"]
    end
    
    InitObs --> PolicyAction
    PolicyAction --> DynamicsForward
    DynamicsForward --> AdvantageComp
    AdvantageComp --> AdvLoss
    AdvLoss --> TotalLoss
    SLLoss --> TotalLoss
    
    TotalLoss --> DynamicsUpdate["dynamics_adv_optim.step()"]
```

The adversarial loss encourages the dynamics model to generate transitions that lead to lower Q-values, making the model more conservative and robust.

Sources: [offlinerlkit/policy/model_based/rambo.py:129-207]()

### Advantage Calculation

The advantage computation uses the current policy and critics to evaluate the "quality" of generated transitions:

1. **Next Q-value**: `next_q = min(critic1(next_obs, next_actions), critic2(next_obs, next_actions))`
2. **Value estimate**: `value = rewards + gamma * next_q`
3. **Baseline**: `value_baseline = min(critic1(obs, actions), critic2(obs, actions))`
4. **Advantage**: `advantage = (value - value_baseline).normalized()`

Sources: [offlinerlkit/policy/model_based/rambo.py:164-181]()

## Configuration and Hyperparameters

### Key Hyperparameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `adv_weight` | `3e-4` | Balance between supervised and adversarial loss |
| `adv_rollout_length` | `5` | Length of adversarial rollouts |
| `adv_rollout_batch_size` | `256` | Batch size for adversarial training |
| `adv_train_steps` | `1000` | Number of adversarial training steps |
| `include_ent_in_adv` | `False` | Include entropy term in advantage calculation |

Sources: [offlinerlkit/policy/model_based/rambo.py:34-38](), [run_example/run_rambo.py:62-64]()

### Task-Specific Recommendations

The codebase includes task-specific hyperparameter suggestions:

```
halfcheetah-medium-v2: rollout-length=5, adv-weight=3e-4
hopper-medium-v2: rollout-length=5, adv-weight=3e-4  
walker2d-medium-v2: rollout-length=5, adv-weight=0
walker2d-medium-expert-v2: rollout-length=2, adv-weight=3e-4
```

Sources: [run_example/run_rambo.py:22-34]()

## Training Pipeline

### Complete Training Flow

```mermaid
graph TD
    subgraph "Initialization"
        CreateEnv["gym.make(task)"]
        LoadDataset["d4rl.qlearning_dataset()"]
        CreateNetworks["Actor, Critics, Dynamics"]
        CreateBuffers["Real & Fake ReplayBuffer"]
    end
    
    subgraph "Pretraining"
        BCPretrain["policy.pretrain()<br/>Behavioral Cloning"]
        DynamicsTrain["dynamics.train()<br/>Supervised Learning"]
    end
    
    subgraph "Main Training Loop"
        RolloutReal["Sample from real_buffer"]
        UpdateDynamicsAdv["update_dynamics()<br/>Adversarial training"]
        ModelRollout["rollout()<br/>Generate fake data"]
        UpdatePolicy["Policy updates<br/>SAC on real+fake data"]
    end
    
    CreateEnv --> LoadDataset
    LoadDataset --> CreateNetworks
    CreateNetworks --> CreateBuffers
    CreateBuffers --> BCPretrain
    BCPretrain --> DynamicsTrain
    DynamicsTrain --> RolloutReal
    RolloutReal --> UpdateDynamicsAdv
    UpdateDynamicsAdv --> ModelRollout
    ModelRollout --> UpdatePolicy
    UpdatePolicy --> RolloutReal
```

Sources: [run_example/run_rambo.py:83-245]()

### Training Steps Detail

1. **Environment Setup**: Create gym environment and load D4RL dataset
2. **Network Initialization**: Create actor, critics, and ensemble dynamics model
3. **Buffer Setup**: Initialize real buffer with offline data and empty fake buffer
4. **Pretraining**: 
   - Behavioral cloning on offline data [`pretrain()`]
   - Supervised dynamics training [`dynamics.train()`]
5. **Main Loop**: Alternating between adversarial dynamics updates and policy updates

Sources: [run_example/run_rambo.py:84-245]()

## Implementation Details

### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `pretrain()` | Behavioral cloning initialization | [rambo.py:67-93]() |
| `update_dynamics()` | Adversarial dynamics training | [rambo.py:95-127]() |
| `dynamics_step_and_forward()` | Core adversarial step | [rambo.py:129-207]() |
| `rollout()` | Generate synthetic trajectories | [rambo.py:209-243]() |
| `select_action()` | Action selection with scaling | [rambo.py:245-248]() |

### Optimizer Configuration

RAMBO uses separate optimizers for different components:
- `actor_optim`: Actor network updates
- `critic1_optim`, `critic2_optim`: Critic network updates  
- `dynamics_adv_optim`: Adversarial dynamics training
- `_bc_optim`: Behavioral cloning pretraining (temporary)

Sources: [run_example/run_rambo.py:113-115](), [run_example/run_rambo.py:164-167]()

### Data Flow

```mermaid
graph LR
    subgraph "Data Sources"
        RealBuffer["Real Buffer<br/>D4RL dataset"]
        FakeBuffer["Fake Buffer<br/>Model rollouts"]
    end
    
    subgraph "Processing"
        Scaler["StandardScaler<br/>Observation normalization"]
        DynamicsModel["EnsembleDynamicsModel<br/>State transition prediction"]
    end
    
    subgraph "Training"
        AdvTraining["Adversarial Training<br/>update_dynamics()"]
        PolicyTraining["Policy Training<br/>SAC updates"]
    end
    
    RealBuffer --> Scaler
    RealBuffer --> AdvTraining
    RealBuffer --> PolicyTraining
    
    Scaler --> DynamicsModel
    DynamicsModel --> FakeBuffer
    FakeBuffer --> PolicyTraining
    
    AdvTraining --> DynamicsModel
```

Sources: [run_example/run_rambo.py:129-148](), [offlinerlkit/policy/model_based/rambo.py:246-248]()

---

# Page: MOBILE - Model-Bellman Inconsistency Penalized Offline RL

# MOBILE - Model-Bellman Inconsistency Penalized Offline RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/model_based/mobile.py](offlinerlkit/policy/model_based/mobile.py)
- [run_example/run_mobile.py](run_example/run_mobile.py)

</details>



This document covers the MOBILE (Model-Bellman Inconsistency Penalized Offline Reinforcement Learning) algorithm implementation in OfflineRL-Kit. MOBILE addresses the distribution shift problem in model-based offline RL by penalizing actions that lead to high uncertainty in Q-value predictions across ensemble members.

For information about other model-based algorithms, see [RAMBO](#4.2.1), [MOPO](#4.2.3), and [COMBO](#4.2.4). For model-free approaches, see [Model-Free Policies](#4.1).

## Algorithm Overview

MOBILE tackles the challenge of model-based offline RL where the learned dynamics model may be inaccurate for out-of-distribution states encountered during policy improvement. The algorithm introduces a penalty term based on the inconsistency between Bellman estimates from different ensemble members.

```mermaid
graph TB
    subgraph "MOBILE Training Pipeline"
        RealData["Real Dataset<br/>(D4RL)"] --> DynamicsTrain["Dynamics Training<br/>EnsembleDynamicsModel"]
        DynamicsTrain --> DynamicsModel["Trained Dynamics<br/>ensemble_dynamics"]
        
        DynamicsModel --> Rollout["Model Rollouts<br/>rollout()"]
        Rollout --> FakeBuffer["Fake Buffer<br/>Generated Transitions"]
        
        RealData --> RealBuffer["Real Buffer<br/>Original Dataset"]
        
        subgraph "Policy Training Loop"
            RealBuffer --> MixBatch["Mixed Batch<br/>Real + Fake Data"]
            FakeBuffer --> MixBatch
            MixBatch --> ComputeLCB["Compute LCB Penalty<br/>compute_lcb()"]
            ComputeLCB --> CriticUpdate["Critic Update<br/>Q-learning with penalty"]
            CriticUpdate --> ActorUpdate["Actor Update<br/>Policy gradient"]
            ActorUpdate --> MixBatch
        end
        
        subgraph "Key Components"
            Actor["ActorProb<br/>Policy Network"]
            Critics["Critic Ensemble<br/>Q-networks"]
            Dynamics["EnsembleDynamics<br/>World Model"]
        end
        
        Actor --> ActorUpdate
        Critics --> CriticUpdate
        Dynamics --> Rollout
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:14-208](), [run_example/run_mobile.py:86-242]()

## Key Components

### MOBILEPolicy Class

The `MOBILEPolicy` class implements the core MOBILE algorithm, inheriting from `BasePolicy` and integrating dynamics models with uncertainty-aware policy training.

```mermaid
graph TB
    subgraph "MOBILEPolicy Architecture"
        MOBILEPolicy["MOBILEPolicy<br/>Main Policy Class"]
        
        subgraph "Neural Networks"
            Actor["actor: ActorProb<br/>Policy network"]
            Critics["critics: ModuleList<br/>Ensemble of Q-networks"]
            CriticsOld["critics_old: ModuleList<br/>Target networks"]
            Dynamics["dynamics: EnsembleDynamics<br/>World model"]
        end
        
        subgraph "Optimizers"
            ActorOptim["actor_optim<br/>Adam optimizer"]
            CriticsOptim["critics_optim<br/>Adam optimizer"]
            AlphaOptim["alpha_optim<br/>Temperature optimizer"]
        end
        
        subgraph "Key Methods"
            ComputeLCB["compute_lcb()<br/>Uncertainty penalty"]
            Rollout["rollout()<br/>Model-based data generation"]
            Learn["learn()<br/>Policy update"]
            ActForward["actforward()<br/>Action sampling"]
        end
        
        MOBILEPolicy --> Actor
        MOBILEPolicy --> Critics
        MOBILEPolicy --> CriticsOld
        MOBILEPolicy --> Dynamics
        
        Actor --> ActorOptim
        Critics --> CriticsOptim
        
        ComputeLCB --> Critics
        ComputeLCB --> CriticsOld
        Rollout --> Dynamics
        Learn --> ComputeLCB
        Learn --> ActorOptim
        Learn --> CriticsOptim
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:14-60]()

### Uncertainty Computation

The core innovation of MOBILE is the `compute_lcb` method that calculates penalties based on Q-value prediction variance across ensemble members:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Ensemble Sampling** | Sample next states from dynamics ensemble | [offlinerlkit/policy/model_based/mobile.py:135]() |
| **Q-value Prediction** | Compute Q-values for sampled states | [offlinerlkit/policy/model_based/mobile.py:140-141]() |
| **Variance Calculation** | Calculate standard deviation across ensemble | [offlinerlkit/policy/model_based/mobile.py:142]() |
| **Penalty Application** | Apply penalty only to fake (generated) data | [offlinerlkit/policy/model_based/mobile.py:157]() |

**Sources:** [offlinerlkit/policy/model_based/mobile.py:132-144]()

## Training Process

### Dynamics Model Training

MOBILE uses an ensemble of dynamics models to capture model uncertainty:

```mermaid
graph LR
    subgraph "Dynamics Training"
        Dataset["D4RL Dataset<br/>qlearning_dataset()"] --> Scaler["StandardScaler<br/>Data normalization"]
        Scaler --> EnsembleModel["EnsembleDynamicsModel<br/>7 ensemble members"]
        EnsembleModel --> Training["Dynamics Training<br/>dynamics.train()"]
        Training --> TrainedModel["Trained Dynamics<br/>Ready for rollouts"]
    end
```

**Sources:** [run_example/run_mobile.py:143-167](), [run_example/run_mobile.py:234-239]()

### Policy Training Loop

The policy training combines real and synthetic data with uncertainty-based penalties:

```mermaid
graph TB
    subgraph "Policy Training Step"
        MixedBatch["Mixed Batch<br/>Real + Fake data"] --> PenaltyComp["Penalty Computation<br/>compute_lcb()"]
        
        PenaltyComp --> TargetQ["Target Q Calculation<br/>rewards - penalty_coef * penalty"]
        TargetQ --> CriticLoss["Critic Loss<br/>MSE(Q, target_Q)"]
        CriticLoss --> CriticUpdate["Critic Update<br/>critics_optim.step()"]
        
        MixedBatch --> ActorForward["Actor Forward<br/>actforward()"]
        ActorForward --> ActorLoss["Actor Loss<br/>-min(Q) + alpha * log_prob"]
        ActorLoss --> ActorUpdate["Actor Update<br/>actor_optim.step()"]
        
        CriticUpdate --> SyncWeights["Sync Target Networks<br/>_sync_weight()"]
        ActorUpdate --> SyncWeights
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:146-197]()

## Configuration and Hyperparameters

### Key Hyperparameters

MOBILE requires careful tuning of several hyperparameters that vary significantly across different D4RL tasks:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `penalty_coef` | float | Coefficient for uncertainty penalty | 1.0 |
| `num_samples` | int | Number of ensemble samples for uncertainty | 10 |
| `rollout_length` | int | Length of model rollouts | 1 |
| `n_ensemble` | int | Number of dynamics ensemble members | 7 |
| `n_elites` | int | Number of elite ensemble members | 5 |
| `real_ratio` | float | Ratio of real to fake data in training | 0.05 |

**Sources:** [run_example/run_mobile.py:70-73](), [offlinerlkit/policy/model_based/mobile.py:29-32]()

### Task-Specific Recommendations

The implementation includes suggested hyperparameters for different D4RL environments:

```mermaid
graph TB
    subgraph "Hyperparameter Recommendations"
        subgraph "Random Tasks"
            HalfCheetahRandom["halfcheetah-random-v2<br/>rollout_length=5, penalty_coef=0.5"]
            HopperRandom["hopper-random-v2<br/>rollout_length=5, penalty_coef=5.0"]
            Walker2dRandom["walker2d-random-v2<br/>rollout_length=5, penalty_coef=2.0"]
        end
        
        subgraph "Medium Tasks"
            HalfCheetahMedium["halfcheetah-medium-v2<br/>rollout_length=5, penalty_coef=0.5"]
            HopperMedium["hopper-medium-v2<br/>rollout_length=5, penalty_coef=1.5"]
            Walker2dMedium["walker2d-medium-v2<br/>rollout_length=5, penalty_coef=0.5"]
        end
        
        subgraph "Medium-Expert Tasks"
            HalfCheetahME["halfcheetah-medium-expert-v2<br/>rollout_length=5, penalty_coef=2.0"]
            HopperME["hopper-medium-expert-v2<br/>rollout_length=5, penalty_coef=1.5"]
            Walker2dME["walker2d-medium-expert-v2<br/>rollout_length=1, penalty_coef=1.5"]
        end
    end
```

**Sources:** [run_example/run_mobile.py:23-37]()

## Usage Example

### Basic Training Script

To train a MOBILE policy, use the provided run script with appropriate hyperparameters:

```bash
python run_example/run_mobile.py \
    --task walker2d-medium-expert-v2 \
    --penalty-coef 1.5 \
    --rollout-length 1 \
    --seed 1
```

### Key Training Components

The training process involves several key components working together:

```mermaid
graph TB
    subgraph "Training Components Integration"
        RunScript["run_mobile.py<br/>Main training script"] --> PolicySetup["Policy Setup<br/>MOBILEPolicy creation"]
        
        PolicySetup --> NetworkInit["Network Initialization<br/>Actor, Critics, Dynamics"]
        NetworkInit --> BufferSetup["Buffer Setup<br/>Real + Fake buffers"]
        BufferSetup --> TrainerInit["Trainer Initialization<br/>MBPolicyTrainer"]
        
        TrainerInit --> DynamicsTraining["Dynamics Training<br/>dynamics.train()"]
        DynamicsTraining --> PolicyTraining["Policy Training<br/>policy_trainer.train()"]
        
        subgraph "Training Loop"
            Rollouts["Model Rollouts<br/>Generate fake data"]
            PolicyUpdate["Policy Updates<br/>Mixed batch training"]
            Evaluation["Environment Evaluation<br/>Performance monitoring"]
        end
        
        PolicyTraining --> Rollouts
        Rollouts --> PolicyUpdate
        PolicyUpdate --> Evaluation
        Evaluation --> Rollouts
    end
```

**Sources:** [run_example/run_mobile.py:86-242](), [offlinerlkit/policy_trainer/mb_policy_trainer.py]()

The MOBILE implementation demonstrates how model-based offline RL can be enhanced with uncertainty quantification to improve robustness and performance on various continuous control tasks.

---

# Page: MOPO - Model-based Offline Policy Optimization

# MOPO - Model-based Offline Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/dynamics/ensemble_dynamics.py](offlinerlkit/dynamics/ensemble_dynamics.py)
- [offlinerlkit/policy/model_based/mopo.py](offlinerlkit/policy/model_based/mopo.py)
- [run_example/run_mopo.py](run_example/run_mopo.py)

</details>



This document covers the implementation of the Model-based Offline Policy Optimization (MOPO) algorithm within OfflineRL-Kit. MOPO is a model-based offline reinforcement learning method that learns a dynamics model from offline data and uses it to generate synthetic transitions for policy training, while applying uncertainty-based penalties to mitigate model exploitation.

For information about other model-based approaches, see [RAMBO](#4.2.1), [MOBILE](#4.2.2), and [COMBO](#4.2.4). For the underlying SAC policy that MOPO extends, see the model-free policies documentation in [section 4.1](#4.1).

## Algorithm Overview

MOPO addresses the distribution shift problem in offline RL by learning an ensemble of dynamics models and using them to generate additional training data. The key innovation is applying uncertainty-based penalties to the rewards of model-generated transitions to discourage the policy from exploiting model errors.

The algorithm consists of three main phases:
1. **Dynamics Learning**: Train an ensemble of probabilistic dynamics models on the offline dataset
2. **Model Rollouts**: Generate synthetic transitions using the learned dynamics models
3. **Policy Training**: Train a SAC policy on a mixture of real and synthetic data with uncertainty penalties

## MOPO Architecture

### System Components

```mermaid
graph TB
    subgraph "MOPO Policy Training Pipeline"
        subgraph "Data Sources"
            REAL_DATA["Real Dataset<br/>(D4RL)"]
            REAL_BUFFER["ReplayBuffer<br/>(Real Data)"]
        end
        
        subgraph "Dynamics Model"
            ENS_DYN["EnsembleDynamics"]
            ENS_MODEL["EnsembleDynamicsModel<br/>(7 models, 5 elites)"]
            SCALER["StandardScaler"]
            TERM_FN["get_termination_fn()"]
        end
        
        subgraph "Policy Components"
            MOPO_POL["MOPOPolicy<br/>(extends SACPolicy)"]
            ACTOR["ActorProb"]
            CRITIC1["Critic"]
            CRITIC2["Critic"]
        end
        
        subgraph "Training Loop"
            ROLLOUT["rollout()<br/>Generate synthetic data"]
            FAKE_BUFFER["ReplayBuffer<br/>(Synthetic Data)"]
            MIX_BATCH["Mixed Batch<br/>(Real + Fake)"]
            SAC_UPDATE["SAC Policy Update"]
        end
        
        subgraph "Trainer"
            MB_TRAINER["MBPolicyTrainer"]
        end
    end
    
    REAL_DATA --> REAL_BUFFER
    REAL_BUFFER --> ENS_DYN
    
    ENS_MODEL --> ENS_DYN
    SCALER --> ENS_DYN
    TERM_FN --> ENS_DYN
    
    ENS_DYN --> MOPO_POL
    ACTOR --> MOPO_POL
    CRITIC1 --> MOPO_POL
    CRITIC2 --> MOPO_POL
    
    MOPO_POL --> ROLLOUT
    ROLLOUT --> FAKE_BUFFER
    REAL_BUFFER --> MIX_BATCH
    FAKE_BUFFER --> MIX_BATCH
    MIX_BATCH --> SAC_UPDATE
    SAC_UPDATE --> MOPO_POL
    
    MOPO_POL --> MB_TRAINER
    REAL_BUFFER --> MB_TRAINER
    FAKE_BUFFER --> MB_TRAINER
```

Sources: [run_example/run_mopo.py:1-222](), [offlinerlkit/policy/model_based/mopo.py:1-85](), [offlinerlkit/dynamics/ensemble_dynamics.py:1-227]()

### Class Hierarchy

```mermaid
graph TB
    subgraph "Policy Inheritance"
        BASE_POL["BasePolicy"]
        SAC_POL["SACPolicy"]
        MOPO_POL["MOPOPolicy"]
    end
    
    subgraph "Dynamics Components"
        BASE_DYN["BaseDynamics"]
        ENS_DYN["EnsembleDynamics"]
        ENS_MODEL["EnsembleDynamicsModel"]
    end
    
    subgraph "Neural Networks"
        ACTOR_PROB["ActorProb"]
        CRITIC["Critic"]
        MLP["MLP"]
        TANH_DIAG["TanhDiagGaussian"]
    end
    
    BASE_POL --> SAC_POL
    SAC_POL --> MOPO_POL
    BASE_DYN --> ENS_DYN
    
    MOPO_POL -.->|"uses"| ENS_DYN
    MOPO_POL -.->|"uses"| ACTOR_PROB
    MOPO_POL -.->|"uses"| CRITIC
    
    ENS_DYN -.->|"contains"| ENS_MODEL
    ACTOR_PROB -.->|"uses"| MLP
    ACTOR_PROB -.->|"uses"| TANH_DIAG
    CRITIC -.->|"uses"| MLP
```

Sources: [offlinerlkit/policy/model_based/mopo.py:13-44](), [offlinerlkit/dynamics/ensemble_dynamics.py:12-27]()

## Implementation Details

### MOPOPolicy Class

The `MOPOPolicy` class extends `SACPolicy` and adds model-based rollout capabilities:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Base Policy** | Inherits SAC policy training | [offlinerlkit/policy/model_based/mopo.py:13]() |
| **Dynamics Integration** | Uses `BaseDynamics` for model rollouts | [offlinerlkit/policy/model_based/mopo.py:20,43]() |
| **Rollout Method** | Generates synthetic transitions | [offlinerlkit/policy/model_based/mopo.py:45-80]() |
| **Mixed Training** | Combines real and fake data | [offlinerlkit/policy/model_based/mopo.py:81-84]() |

#### Key Methods

**Rollout Generation**
The `rollout()` method generates synthetic trajectories using the dynamics model:

```python
def rollout(self, init_obss: np.ndarray, rollout_length: int) -> Tuple[Dict[str, np.ndarray], Dict]
```

This method:
1. Starts from initial observations from the real dataset
2. Uses the current policy to select actions
3. Steps through the learned dynamics model
4. Terminates early if all trajectories reach terminal states
5. Returns rollout data and statistics

**Mixed Batch Learning**
The `learn()` method combines real and synthetic data:

```python
def learn(self, batch: Dict) -> Dict[str, float]:
    real_batch, fake_batch = batch["real"], batch["fake"]
    mix_batch = {k: torch.cat([real_batch[k], fake_batch[k]], 0) for k in real_batch.keys()}
    return super().learn(mix_batch)
```

Sources: [offlinerlkit/policy/model_based/mopo.py:45-84]()

### EnsembleDynamics Model

The dynamics model is the core component that enables MOPO's model-based approach:

#### Architecture

```mermaid
graph TB
    subgraph "Ensemble Dynamics Training"
        INPUT["Input: (obs, action)"]
        SCALER["StandardScaler.transform()"]
        ENSEMBLE["EnsembleDynamicsModel<br/>(7 models)"]
        OUTPUT["Output: (mean, logvar)"]
        
        subgraph "Training Process"
            TRAIN_DATA["Training Data"]
            HOLDOUT["Holdout Validation"]
            ELITE_SEL["Elite Selection<br/>(5 best models)"]
        end
    end
    
    subgraph "Uncertainty Estimation"
        ALEATORIC["Aleatoric Uncertainty<br/>(model variance)"]
        EPISTEMIC["Epistemic Uncertainty<br/>(ensemble disagreement)"]
        PENALTY["Uncertainty Penalty<br/>(penalty_coef * uncertainty)"]
    end
    
    subgraph "Step Function"
        SAMPLE["Sample from Distribution"]
        ELITE_IDX["Random Elite Selection"]
        NEXT_OBS["Next Observation"]
        REWARD["Reward - Penalty"]
        TERMINAL["Terminal Prediction"]
    end
    
    INPUT --> SCALER
    SCALER --> ENSEMBLE
    ENSEMBLE --> OUTPUT
    
    OUTPUT --> SAMPLE
    SAMPLE --> ELITE_IDX
    ELITE_IDX --> NEXT_OBS
    
    OUTPUT --> ALEATORIC
    OUTPUT --> EPISTEMIC
    ALEATORIC --> PENALTY
    EPISTEMIC --> PENALTY
    PENALTY --> REWARD
    
    TRAIN_DATA --> HOLDOUT
    HOLDOUT --> ELITE_SEL
```

Sources: [offlinerlkit/dynamics/ensemble_dynamics.py:28-74](), [offlinerlkit/dynamics/ensemble_dynamics.py:106-171]()

#### Uncertainty Modes

MOPO supports multiple uncertainty estimation modes for penalty calculation:

| Mode | Description | Implementation |
|------|-------------|----------------|
| **aleatoric** | Uses model's predictive variance | [offlinerlkit/dynamics/ensemble_dynamics.py:57-58]() |
| **pairwise-diff** | Measures ensemble disagreement | [offlinerlkit/dynamics/ensemble_dynamics.py:59-63]() |
| **ensemble_std** | Standard deviation across ensemble | [offlinerlkit/dynamics/ensemble_dynamics.py:64-66]() |

#### Training Process

The dynamics model training follows these steps:

1. **Data Preparation**: Split into train/holdout sets with 80/20 ratio
2. **Normalization**: Fit `StandardScaler` on training inputs
3. **Ensemble Training**: Train multiple models with different data subsets
4. **Elite Selection**: Choose best performing models based on holdout loss
5. **Early Stopping**: Stop training when no improvement for 5 epochs

Sources: [offlinerlkit/dynamics/ensemble_dynamics.py:106-171]()

## Training Pipeline

### MBPolicyTrainer Integration

The `MBPolicyTrainer` orchestrates the MOPO training process:

```mermaid
graph LR
    subgraph "Training Phases"
        PHASE1["1. Dynamics Training<br/>EnsembleDynamics.train()"]
        PHASE2["2. Policy Training Loop<br/>MBPolicyTrainer.train()"]
    end
    
    subgraph "Policy Training Steps"
        ROLLOUT_CHECK["Check rollout_freq"]
        GEN_ROLLOUTS["Generate Rollouts<br/>policy.rollout()"]
        UPDATE_BUFFER["Update fake_buffer"]
        SAMPLE_MIXED["Sample mixed batch<br/>(real_ratio)"]
        UPDATE_POLICY["Update Policy<br/>policy.learn()"]
    end
    
    PHASE1 --> PHASE2
    PHASE2 --> ROLLOUT_CHECK
    ROLLOUT_CHECK -->|"every 1000 steps"| GEN_ROLLOUTS
    GEN_ROLLOUTS --> UPDATE_BUFFER
    UPDATE_BUFFER --> SAMPLE_MIXED
    SAMPLE_MIXED --> UPDATE_POLICY
    UPDATE_POLICY --> ROLLOUT_CHECK
```

Sources: [run_example/run_mopo.py:214-218](), [offlinerlkit/policy_trainer.py]()

### Key Training Parameters

| Parameter | Purpose | Default | File Location |
|-----------|---------|---------|---------------|
| `rollout_freq` | Steps between rollout generation | 1000 | [run_example/run_mopo.py:60]() |
| `rollout_batch_size` | Number of initial states for rollouts | 50000 | [run_example/run_mopo.py:61]() |
| `rollout_length` | Maximum rollout trajectory length | 1-5 | [run_example/run_mopo.py:62]() |
| `penalty_coef` | Uncertainty penalty coefficient | 0.5-5.0 | [run_example/run_mopo.py:63]() |
| `real_ratio` | Fraction of real data in mixed batches | 0.05 | [run_example/run_mopo.py:65]() |
| `n_ensemble` | Number of dynamics models | 7 | [run_example/run_mopo.py:58]() |
| `n_elites` | Number of elite models | 5 | [run_example/run_mopo.py:59]() |

Sources: [run_example/run_mopo.py:25-74]()

## Configuration and Usage

### Environment-Specific Hyperparameters

The MOPO implementation includes suggested hyperparameters for different D4RL environments:

```python
# halfcheetah-medium-v2: rollout-length=5, penalty-coef=0.5
# hopper-medium-v2: rollout-length=5, penalty-coef=5.0
# walker2d-medium-v2: rollout-length=5, penalty-coef=0.5
# halfcheetah-medium-replay-v2: rollout-length=5, penalty-coef=0.5
# hopper-medium-replay-v2: rollout-length=5, penalty-coef=2.5
# walker2d-medium-replay-v2: rollout-length=1, penalty-coef=2.5
# halfcheetah-medium-expert-v2: rollout-length=5, penalty-coef=2.5
# hopper-medium-expert-v2: rollout-length=5, penalty-coef=5.0
# walker2d-medium-expert-v2: rollout-length=1, penalty-coef=2.5
```

### Basic Usage

To run MOPO training:

```bash
python run_example/run_mopo.py --task walker2d-medium-expert-v2 --penalty-coef 2.5 --rollout-length 1
```

### Component Initialization

The training script creates the necessary components in this order:

1. **Environment and Dataset**: Load D4RL environment and dataset
2. **Neural Networks**: Create actor, critics, and optimizers
3. **Dynamics Model**: Initialize `EnsembleDynamicsModel` and `EnsembleDynamics`
4. **Policy**: Create `MOPOPolicy` with dynamics and SAC components
5. **Buffers**: Set up real and fake `ReplayBuffer` instances
6. **Trainer**: Initialize `MBPolicyTrainer` with all components

Sources: [run_example/run_mopo.py:77-218]()

---

# Page: COMBO - Conservative Offline Model-Based Policy Optimization

# COMBO - Conservative Offline Model-Based Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_combo.py](run_example/run_combo.py)

</details>



This document covers the COMBO (Conservative Offline Model-Based Policy Optimization) algorithm implementation in OfflineRL-Kit. COMBO combines the conservative learning principles of CQL with model-based rollouts to improve offline reinforcement learning performance.

For information about the base CQL algorithm that COMBO extends, see [4.1.1](#4.1.1). For other model-based policies, see [4.2](#4.2).

## Overview

COMBO is a model-based offline RL algorithm that extends Conservative Q-Learning (CQL) by incorporating learned dynamics models to generate synthetic data. The algorithm addresses the distribution shift problem in offline RL by using both conservative Q-learning and model-based rollouts with uncertainty estimation.

The key innovation of COMBO is its combination of:
- **Conservative Q-Learning**: Prevents overestimation of out-of-distribution actions
- **Model-based rollouts**: Generates additional training data using learned dynamics
- **Hybrid data usage**: Trains on both real offline data and synthetic model-generated data

## Architecture and Components

```mermaid
graph TB
    subgraph "COMBO Policy Architecture"
        COMBOPolicy["COMBOPolicy"]
        CQLPolicy["CQLPolicy (Parent)"]
        
        subgraph "Model Components"
            Actor["ActorProb"]
            Critic1["Critic1"]
            Critic2["Critic2"]
            Dynamics["EnsembleDynamics"]
        end
        
        subgraph "Data Management"
            RealBuffer["ReplayBuffer (Real Data)"]
            FakeBuffer["ReplayBuffer (Fake Data)"]
        end
        
        subgraph "Training Process"
            Rollout["rollout()"]
            Learn["learn()"]
            MixBatch["Mixed Real + Fake Batches"]
        end
    end
    
    COMBOPolicy --> CQLPolicy
    COMBOPolicy --> Actor
    COMBOPolicy --> Critic1
    COMBOPolicy --> Critic2
    COMBOPolicy --> Dynamics
    
    Dynamics --> Rollout
    Rollout --> FakeBuffer
    RealBuffer --> MixBatch
    FakeBuffer --> MixBatch
    MixBatch --> Learn
    
    Actor --> Rollout
    Learn --> Actor
    Learn --> Critic1
    Learn --> Critic2
```

**COMBO Policy Class Hierarchy**
```mermaid
graph TB
    BasePolicy["BasePolicy"] --> CQLPolicy["CQLPolicy"]
    CQLPolicy --> COMBOPolicy["COMBOPolicy"]
    
    COMBOPolicy --> DynamicsIntegration["+ Dynamics Model Integration"]
    COMBOPolicy --> RolloutMechanism["+ Model-based Rollouts"]
    COMBOPolicy --> HybridLearning["+ Real/Fake Data Mixing"]
```

Sources: [offlinerlkit/policy/model_based/combo.py:13-17](), [offlinerlkit/policy/model_based/combo.py:18-66]()

## Core Components

### COMBOPolicy Class

The `COMBOPolicy` class inherits from `CQLPolicy` and adds model-based functionality through several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `dynamics` | `BaseDynamics` | Learned environment dynamics model |
| `_uniform_rollout` | `bool` | Whether to use uniform random actions during rollouts |
| `_rho_s` | `str` | State distribution type ("model" or "mix") for conservative loss |

The class constructor accepts all CQL parameters plus additional model-based specific parameters for controlling rollout behavior and conservative loss computation.

Sources: [offlinerlkit/policy/model_based/combo.py:18-66]()

### Dynamics Model Integration

COMBO uses an `EnsembleDynamics` model that wraps an `EnsembleDynamicsModel`. The dynamics model consists of:

- **Ensemble of neural networks**: Multiple dynamics models for uncertainty estimation
- **Termination function**: Environment-specific logic for episode termination
- **Scaler**: Input/output normalization for improved training stability

```mermaid
graph LR
    subgraph "Dynamics Model Pipeline"
        Input["State-Action Pair"] --> EnsembleModel["EnsembleDynamicsModel"]
        EnsembleModel --> Prediction["Next State + Reward + Terminal"]
        Prediction --> TerminationFn["Termination Function"]
        TerminationFn --> Output["Final Prediction"]
    end
```

Sources: [run_example/run_combo.py:133-156]()

## Rollout Mechanism

The `rollout()` method generates synthetic trajectories using the learned dynamics model:

```mermaid
graph TB
    InitObs["Initial Observations"] --> ActionSelection{"Action Selection"}
    ActionSelection --> UniformActions["Uniform Random Actions<br/>(if _uniform_rollout=True)"]
    ActionSelection --> PolicyActions["Policy Actions<br/>(if _uniform_rollout=False)"]
    
    UniformActions --> DynamicsStep["dynamics.step()"]
    PolicyActions --> DynamicsStep
    
    DynamicsStep --> NextObs["Next Observations"]
    DynamicsStep --> Rewards["Rewards"]
    DynamicsStep --> Terminals["Terminals"]
    
    NextObs --> TerminalCheck{"All Episodes<br/>Terminated?"}
    TerminalCheck --> Continue["Continue Rollout"]
    TerminalCheck --> Complete["Rollout Complete"]
    
    Continue --> ActionSelection
```

### Rollout Process Details

1. **Initialization**: Takes initial observations as starting states
2. **Action Generation**: Either uniform random actions or policy-generated actions
3. **Dynamics Prediction**: Uses `dynamics.step()` to predict next states, rewards, and termination
4. **Trajectory Building**: Accumulates transitions in `rollout_transitions` dictionary
5. **Termination Handling**: Continues only with non-terminal states

The method returns both the collected transitions and summary statistics including transition count and mean reward.

Sources: [offlinerlkit/policy/model_based/combo.py:67-108]()

## Learning Process

COMBO's `learn()` method implements a hybrid training approach that combines real and synthetic data:

### Data Mixing Strategy

```mermaid
graph TB
    subgraph "Input Data"
        RealBatch["Real Batch<br/>(from offline dataset)"]
        FakeBatch["Fake Batch<br/>(from model rollouts)"]
    end
    
    subgraph "Processing"
        MixBatch["Mixed Batch<br/>(real + fake)"]
        Conservative["Conservative Loss<br/>(uses _rho_s strategy)"]
    end
    
    subgraph "Updates"
        ActorUpdate["Actor Update"]
        CriticUpdate["Critic Update<br/>(with TD + Conservative loss)"]
    end
    
    RealBatch --> MixBatch
    FakeBatch --> MixBatch
    MixBatch --> ActorUpdate
    
    RealBatch --> Conservative
    FakeBatch --> Conservative
    Conservative --> CriticUpdate
```

### Conservative Loss Computation

The conservative loss computation in COMBO has a configurable state distribution strategy controlled by `_rho_s`:

- **"mix"**: Uses mixed real and fake data for conservative loss computation
- **"model"**: Uses only fake (model-generated) data for conservative loss

This allows COMBO to balance between leveraging model predictions and maintaining conservatism with respect to the real data distribution.

Sources: [offlinerlkit/policy/model_based/combo.py:110-241]()

## Configuration and Hyperparameters

### Key COMBO-Specific Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `rollout_length` | 5 | Number of steps in model-based rollouts |
| `rollout_freq` | 1000 | Frequency of generating new rollouts |
| `rollout_batch_size` | 50000 | Number of initial states for rollouts |
| `real_ratio` | 0.5 | Ratio of real vs fake data in training batches |
| `uniform_rollout` | False | Use random actions instead of policy actions |
| `rho_s` | "mix" | State distribution for conservative loss ("model" or "mix") |

### Environment-Specific Hyperparameters

The run script includes suggested hyperparameters for different D4RL environments:

```
halfcheetah-medium-v2: rollout-length=5, cql-weight=0.5
hopper-medium-v2: rollout-length=5, cql-weight=5.0
walker2d-medium-v2: rollout-length=1, cql-weight=5.0
halfcheetah-medium-replay-v2: rollout-length=5, cql-weight=0.5
hopper-medium-replay-v2: rollout-length=5, cql-weight=0.5
walker2d-medium-replay-v2: rollout-length=1, cql-weight=0.5
halfcheetah-medium-expert-v2: rollout-length=5, cql-weight=5.0
hopper-medium-expert-v2: rollout-length=5, cql-weight=5.0
walker2d-medium-expert-v2: rollout-length=1, cql-weight=5.0
```

Sources: [run_example/run_combo.py:25-37](), [run_example/run_combo.py:55-76]()

## Training Pipeline

```mermaid
graph TB
    subgraph "Initialization"
        LoadDataset["Load D4RL Dataset"]
        CreateNetworks["Create Actor/Critic Networks"]
        CreateDynamics["Create Dynamics Model"]
        CreateBuffers["Create Real/Fake Buffers"]
    end
    
    subgraph "Pre-training"
        TrainDynamics["Train Dynamics Model<br/>(on real data)"]
    end
    
    subgraph "Main Training Loop"
        GenerateRollouts["Generate Model Rollouts<br/>(every rollout_freq steps)"]
        StoreFakeData["Store in Fake Buffer"]
        SampleBatches["Sample Real + Fake Batches"]
        PolicyUpdate["COMBO Policy Update"]
        Evaluation["Environment Evaluation"]
    end
    
    LoadDataset --> CreateNetworks
    CreateNetworks --> CreateDynamics
    CreateDynamics --> CreateBuffers
    CreateBuffers --> TrainDynamics
    
    TrainDynamics --> GenerateRollouts
    GenerateRollouts --> StoreFakeData
    StoreFakeData --> SampleBatches
    SampleBatches --> PolicyUpdate
    PolicyUpdate --> Evaluation
    Evaluation --> GenerateRollouts
```

### Training Workflow

1. **Dynamics Pre-training**: Train the ensemble dynamics model on the entire offline dataset
2. **Rollout Generation**: Periodically generate synthetic trajectories using current policy and dynamics
3. **Mixed Training**: Train policy on combined real and synthetic data with conservative loss
4. **Evaluation**: Regularly evaluate policy performance in the actual environment

The training process is orchestrated by `MBPolicyTrainer` which handles the coordination between dynamics training, rollout generation, and policy updates.

Sources: [run_example/run_combo.py:87-236]()

## Usage Example

To train COMBO on a D4RL environment:

```python
# Create policy with dynamics model
policy = COMBOPolicy(
    dynamics=dynamics,
    actor=actor,
    critic1=critic1,
    critic2=critic2,
    # ... other CQL parameters
    uniform_rollout=False,
    rho_s="mix"
)

# Train with model-based trainer
trainer = MBPolicyTrainer(
    policy=policy,
    real_buffer=real_buffer,
    fake_buffer=fake_buffer,
    rollout_setting=(rollout_freq, rollout_batch_size, rollout_length),
    real_ratio=0.5
)
```

The complete example script demonstrates the full setup including dynamics model creation, buffer initialization, and training configuration.

Sources: [run_example/run_combo.py:161-236]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/buffer/buffer.py](offlinerlkit/buffer/buffer.py)
- [offlinerlkit/policy_trainer/mb_policy_trainer.py](offlinerlkit/policy_trainer/mb_policy_trainer.py)
- [offlinerlkit/utils/plotter.py](offlinerlkit/utils/plotter.py)
- [offlinerlkit/utils/termination_fns.py](offlinerlkit/utils/termination_fns.py)

</details>



This document covers the core infrastructure components that orchestrate policy training in OfflineRL-Kit. These components include policy trainers, data management systems, neural network modules, and supporting utilities. For specific policy algorithm implementations, see [Policy Implementations](#4). For configuration and experiment management tools, see [Utilities and Tools](#7).

## Training Architecture Overview

The training infrastructure in OfflineRL-Kit is designed around a modular architecture that separates concerns between data management, model components, and training orchestration. The system supports both model-free and model-based offline reinforcement learning paradigms.

```mermaid
graph TB
    subgraph "Training Infrastructure"
        subgraph "Data Layer"
            RealBuf["ReplayBuffer<br/>(Real Data)"]
            FakeBuf["ReplayBuffer<br/>(Generated Data)"]
            Dataset["D4RL Dataset<br/>Loading"]
        end
        
        subgraph "Model Components"
            Actor["Actor Networks<br/>ActorProb"]
            Critic["Critic Networks<br/>Critic, EnsembleCritic"]
            Dynamics["Dynamics Models<br/>EnsembleDynamics"]
        end
        
        subgraph "Training Orchestration"
            MFTrainer["MFPolicyTrainer<br/>Model-Free Training"]
            MBTrainer["MBPolicyTrainer<br/>Model-Based Training"]
        end
        
        subgraph "Policy Integration"
            BasePolicy["BasePolicy<br/>Abstract Interface"]
            MFPolicies["Model-Free Policies<br/>CQL, IQL, EDAC, etc."]
            MBPolicies["Model-Based Policies<br/>RAMBO, MOBILE, MOPO, COMBO"]
        end
        
        subgraph "Support Systems"
            Logger["Logger<br/>Experiment Tracking"]
            TermFns["Termination Functions<br/>Environment-Specific"]
            Plotter["Visualization Tools<br/>Result Plotting"]
        end
    end
    
    Dataset --> RealBuf
    Dynamics --> FakeBuf
    
    Actor --> MFPolicies
    Actor --> MBPolicies
    Critic --> MFPolicies
    Critic --> MBPolicies
    Dynamics --> MBPolicies
    
    BasePolicy --> MFPolicies
    BasePolicy --> MBPolicies
    
    MFPolicies --> MFTrainer
    MBPolicies --> MBTrainer
    
    RealBuf --> MFTrainer
    RealBuf --> MBTrainer
    FakeBuf --> MBTrainer
    
    Logger --> MFTrainer
    Logger --> MBTrainer
    TermFns --> Dynamics
    Plotter --> Logger
```

**Sources:** [offlinerlkit/policy_trainer/mb_policy_trainer.py:1-146](), [offlinerlkit/buffer/buffer.py:1-115]()

## Policy Trainers

Policy trainers are the central orchestration classes that manage the training loop, coordinate data sampling, and handle policy updates. The framework provides specialized trainers for model-free and model-based approaches.

### Model-Based Policy Trainer

The `MBPolicyTrainer` class handles the complex training dynamics required for model-based offline RL, including rollout generation, mixed real/fake data sampling, and dynamics model updates.

```mermaid
graph LR
    subgraph "MBPolicyTrainer Training Loop"
        Init["Initialization<br/>rollout_setting<br/>real_ratio"]
        Rollout["Generate Rollouts<br/>policy.rollout()"]
        RealSample["Sample Real Data<br/>real_buffer.sample()"]
        FakeSample["Sample Fake Data<br/>fake_buffer.sample()"]
        PolicyUpdate["Policy Learning<br/>policy.learn()"]
        DynUpdate["Dynamics Update<br/>policy.update_dynamics()"]
        Eval["Policy Evaluation<br/>_evaluate()"]
        
        Init --> Rollout
        Rollout --> RealSample
        RealSample --> FakeSample
        FakeSample --> PolicyUpdate
        PolicyUpdate --> DynUpdate
        DynUpdate --> Eval
        Eval --> Rollout
    end
    
    subgraph "Data Flow"
        RealBuffer["real_buffer<br/>ReplayBuffer"]
        FakeBuffer["fake_buffer<br/>ReplayBuffer"]
        Policy["policy<br/>BasePolicy"]
        
        RealBuffer --> RealSample
        FakeBuffer --> FakeSample
        Policy --> Rollout
        PolicyUpdate --> Policy
    end
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `rollout_setting` | `Tuple[int, int, int]` | Rollout frequency, batch size, and length |
| `real_ratio` | `float` | Proportion of real vs synthetic data in training batches |
| `dynamics_update_freq` | `int` | Frequency of dynamics model updates |

The trainer coordinates between real and synthetic data through mixed batch sampling:

- **Real data sampling**: `real_sample_size = int(self._batch_size * self._real_ratio)` [offlinerlkit/policy_trainer/mb_policy_trainer.py:74]()
- **Fake data sampling**: `fake_sample_size = self._batch_size - real_sample_size` [offlinerlkit/policy_trainer/mb_policy_trainer.py:75]()
- **Batch composition**: `batch = {"real": real_batch, "fake": fake_batch}` [offlinerlkit/policy_trainer/mb_policy_trainer.py:78]()

**Sources:** [offlinerlkit/policy_trainer/mb_policy_trainer.py:17-119]()

### Model-Free Policy Trainer

While not included in the provided files, the `MFPolicyTrainer` follows a simpler pattern focusing on direct policy learning from offline datasets without synthetic rollouts.

**Sources:** Inferred from system architecture

## Data Management and Buffers

The `ReplayBuffer` class provides efficient storage and sampling of transition data for both real offline datasets and synthetically generated rollouts.

### ReplayBuffer Implementation

```mermaid
graph TB
    subgraph "ReplayBuffer Structure"
        Memory["Memory Arrays<br/>observations<br/>next_observations<br/>actions<br/>rewards<br/>terminals"]
        Pointers["Buffer State<br/>_ptr: current position<br/>_size: current size<br/>_max_size: capacity"]
        Device["Device Management<br/>CPU/GPU tensors"]
    end
    
    subgraph "Core Operations"
        Add["add()<br/>Single transition"]
        AddBatch["add_batch()<br/>Multiple transitions"]
        Sample["sample()<br/>Random batch"]
        Load["load_dataset()<br/>D4RL loading"]
        Normalize["normalize_obs()<br/>Observation normalization"]
    end
    
    Memory --> Add
    Memory --> AddBatch
    Memory --> Sample
    Memory --> Load
    Memory --> Normalize
    Pointers --> Add
    Pointers --> AddBatch
    Device --> Sample
```

**Buffer Configuration:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `buffer_size` | `int` | Maximum number of transitions |
| `obs_shape` | `Tuple` | Observation dimensionality |
| `action_dim` | `int` | Action space dimensionality |
| `device` | `str` | Target device for tensor operations |

**Key Methods:**

- **Data Loading**: `load_dataset()` populates the buffer from D4RL datasets [offlinerlkit/buffer/buffer.py:72-86]()
- **Batch Sampling**: `sample()` returns PyTorch tensors on the specified device [offlinerlkit/buffer/buffer.py:96-106]()
- **Normalization**: `normalize_obs()` standardizes observations and returns statistics [offlinerlkit/buffer/buffer.py:88-94]()

**Sources:** [offlinerlkit/buffer/buffer.py:7-115]()

## Neural Network Modules

The training infrastructure supports modular neural network components that can be composed into different policy architectures. These modules are organized into distinct categories based on their function in the RL pipeline.

### Module Categories

```mermaid
graph TB
    subgraph "Actor Modules"
        ActorProb["ActorProb<br/>Stochastic Policy"]
        ActorDet["ActorDeterministic<br/>Deterministic Policy"]
    end
    
    subgraph "Critic Modules"
        Critic["Critic<br/>Single Q-function"]
        EnsembleCritic["EnsembleCritic<br/>Multiple Q-functions"]
        ValueCritic["ValueCritic<br/>State Value Function"]
    end
    
    subgraph "Dynamics Modules"
        EnsembleDynamics["EnsembleDynamics<br/>Model Ensemble"]
        OracleDynamics["OracleDynamics<br/>True Environment"]
        RNNDynamics["RNNDynamics<br/>Recurrent Models"]
    end
    
    subgraph "Distribution Modules"
        TanhDiag["TanhDiagGaussian<br/>Continuous Actions"]
        DiagGaussian["DiagGaussian<br/>Unbounded Actions"]
        Categorical["Categorical<br/>Discrete Actions"]
    end
    
    ActorProb --> TanhDiag
    ActorProb --> DiagGaussian
    ActorDet --> Critic
    EnsembleCritic --> EnsembleDynamics
```

**Sources:** Inferred from system architecture and policy implementations

## Environment Utilities

### Termination Functions

The framework provides environment-specific termination functions that determine episode boundaries during model-based rollouts. These functions are crucial for maintaining realistic episode dynamics in synthetic data generation.

```mermaid
graph LR
    subgraph "Termination Function Categories"
        Locomotion["Locomotion Tasks<br/>termination_fn_hopper<br/>termination_fn_walker2d<br/>termination_fn_halfcheetah"]
        Manipulation["Manipulation Tasks<br/>termination_fn_pen<br/>terminaltion_fn_door"]
        Navigation["Navigation Tasks<br/>termination_fn_point2denv<br/>termination_fn_ant"]
        General["General Tasks<br/>termination_fn_humanoid<br/>termination_fn_pendulum"]
    end
    
    subgraph "Function Resolution"
        GetTermFn["get_termination_fn(task)<br/>Task-based lookup"]
        ObsUnnorm["obs_unnormalization()<br/>Wrapper for normalized obs"]
    end
    
    Locomotion --> GetTermFn
    Manipulation --> GetTermFn
    Navigation --> GetTermFn
    General --> GetTermFn
    GetTermFn --> ObsUnnorm
```

**Environment-Specific Logic:**

- **Hopper**: Height > 0.7 and angle constraints [offlinerlkit/utils/termination_fns.py:18-30]()
- **Walker2d**: Height bounds (0.8-2.0) and angle limits [offlinerlkit/utils/termination_fns.py:63-75]()
- **Humanoid**: Z-coordinate bounds (1.0-2.0) [offlinerlkit/utils/termination_fns.py:97-104]()

**Sources:** [offlinerlkit/utils/termination_fns.py:1-150]()

## Visualization and Analysis Tools

### Result Plotting System

The `plotter.py` module provides comprehensive visualization capabilities for analyzing training progress and comparing algorithm performance.

```mermaid
graph TB
    subgraph "Plotting Pipeline"
        CSVMerge["merge_csv()<br/>Aggregate multiple runs"]
        DataConv["csv2numpy()<br/>Convert to arrays"]
        Smooth["smooth()<br/>Apply smoothing"]
        PlotFig["plot_figure()<br/>Generate matplotlib plots"]
    end
    
    subgraph "Data Sources"
        LogDir["Log Directories<br/>Multiple experiment runs"]
        CSVFiles["CSV Files<br/>policy_training_progress.csv"]
    end
    
    subgraph "Output Formats"
        MergedCSV["Merged CSV<br/>mean ± std statistics"]
        Figures["Figure Files<br/>PNG/PDF plots"]
    end
    
    LogDir --> CSVMerge
    CSVFiles --> CSVMerge
    CSVMerge --> MergedCSV
    CSVMerge --> DataConv
    DataConv --> Smooth
    Smooth --> PlotFig
    PlotFig --> Figures
```

**Key Features:**

- **Multi-run aggregation**: Combines results across multiple random seeds [offlinerlkit/utils/plotter.py:23-53]()
- **Statistical analysis**: Computes mean and standard deviation across runs [offlinerlkit/utils/plotter.py:46-48]()
- **Configurable smoothing**: Applies convolution-based smoothing to reduce noise [offlinerlkit/utils/plotter.py:64-67]()

**Sources:** [offlinerlkit/utils/plotter.py:1-136]()

---

# Page: Policy Trainers

# Policy Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy_trainer/mb_policy_trainer.py](offlinerlkit/policy_trainer/mb_policy_trainer.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



This document covers the training orchestration classes that coordinate the entire training process for offline reinforcement learning policies. Policy trainers handle the interaction between policies, data buffers, evaluation environments, and logging systems during training.

For information about specific policy implementations, see [Model-Free Policies](#4.1) and [Model-Based Policies](#4.2). For details about data management, see [Data Management and Buffers](#5.2).

## Overview

OfflineRL-Kit provides two main trainer classes that orchestrate the training process:

| Trainer Class | Purpose | Policy Types Supported | Key Features |
|---------------|---------|----------------------|--------------|
| `MFPolicyTrainer` | Model-free training | All model-free policies | Single real data buffer, simple training loop |
| `MBPolicyTrainer` | Model-based training | All model-based policies | Real + fake buffers, dynamics rollouts, model updates |

Both trainers follow a similar interface but handle different training paradigms based on whether the policy uses learned dynamics models.

## Training Architecture

```mermaid
graph TB
    subgraph "Policy Trainer Layer"
        MFT["MFPolicyTrainer"]
        MBT["MBPolicyTrainer"]
    end
    
    subgraph "Policy Layer"
        MFP["Model-Free Policies<br/>(CQL, IQL, EDAC, etc.)"]
        MBP["Model-Based Policies<br/>(RAMBO, MOBILE, MOPO, COMBO)"]
    end
    
    subgraph "Data Layer"
        RB["ReplayBuffer<br/>(Real Data)"]
        FB["ReplayBuffer<br/>(Fake Data)"]
    end
    
    subgraph "Environment Layer"
        ENV["gym.Env<br/>(Evaluation)"]
        DYN["Dynamics Models<br/>(Rollout Generation)"]
    end
    
    subgraph "Infrastructure Layer"
        LOG["Logger"]
        LRS["LR Scheduler"]
    end
    
    MFT --> MFP
    MBT --> MBP
    
    MFT --> RB
    MBT --> RB
    MBT --> FB
    
    MFT --> ENV
    MBT --> ENV
    MBT --> DYN
    
    MFT --> LOG
    MBT --> LOG
    MFT --> LRS
    MBT --> LRS
    
    DYN --> FB
    
    style MFT fill:#e1f5fe
    style MBT fill:#f3e5f5
```

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:17-33](), [run_example/run_cql.py:153-162]()

## Model-Free Policy Trainer

The `MFPolicyTrainer` class handles training for model-free offline RL algorithms. It provides a straightforward training loop that samples batches from a single replay buffer containing real offline data.

### Core Components

```mermaid
graph LR
    subgraph "MFPolicyTrainer"
        POLICY["policy: BasePolicy"]
        ENV["eval_env: gym.Env"]
        BUFFER["buffer: ReplayBuffer"]
        LOGGER["logger: Logger"]
        CONFIG["Training Config<br/>epoch, step_per_epoch<br/>batch_size, eval_episodes"]
    end
    
    subgraph "Training Loop"
        SAMPLE["Sample Batch"]
        LEARN["policy.learn()"]
        EVAL["Evaluate Policy"]
        LOG["Log Results"]
    end
    
    BUFFER --> SAMPLE
    SAMPLE --> LEARN
    POLICY --> LEARN
    LEARN --> EVAL
    ENV --> EVAL
    EVAL --> LOG
    LOGGER --> LOG
    CONFIG --> SAMPLE
    CONFIG --> EVAL
```

### Usage Pattern

The typical usage pattern for `MFPolicyTrainer` involves:

1. **Initialization**: Pass policy, environment, buffer, logger, and training configuration
2. **Training**: Call `train()` method which runs the complete training loop
3. **Evaluation**: Automatic policy evaluation at the end of each epoch
4. **Checkpointing**: Automatic model saving and logging

Example instantiation from [run_example/run_cql.py:153-162]():

```python
policy_trainer = MFPolicyTrainer(
    policy=policy,
    eval_env=env,
    buffer=buffer,
    logger=logger,
    epoch=args.epoch,
    step_per_epoch=args.step_per_epoch,
    batch_size=args.batch_size,
    eval_episodes=args.eval_episodes
)
```

Sources: [run_example/run_cql.py:153-162]()

## Model-Based Policy Trainer

The `MBPolicyTrainer` class orchestrates training for model-based offline RL algorithms. It manages the complex interaction between real data, synthetic data generated from learned dynamics models, and policy updates.

### Core Architecture

```mermaid
graph TB
    subgraph "Data Management"
        REAL["real_buffer: ReplayBuffer"]
        FAKE["fake_buffer: ReplayBuffer"]
        RATIO["real_ratio: float"]
    end
    
    subgraph "Rollout Generation"
        ROLLOUT_FREQ["rollout_freq"]
        ROLLOUT_BATCH["rollout_batch_size"]
        ROLLOUT_LEN["rollout_length"]
        INIT_OBS["Initial Observations"]
        DYNAMICS["policy.rollout()"]
    end
    
    subgraph "Training Process"
        SAMPLE_REAL["Sample Real Data"]
        SAMPLE_FAKE["Sample Fake Data"]
        COMBINE["Combine Batches"]
        LEARN["policy.learn()"]
        UPDATE_DYN["policy.update_dynamics()"]
    end
    
    REAL --> INIT_OBS
    INIT_OBS --> DYNAMICS
    DYNAMICS --> FAKE
    
    REAL --> SAMPLE_REAL
    FAKE --> SAMPLE_FAKE
    RATIO --> SAMPLE_REAL
    RATIO --> SAMPLE_FAKE
    SAMPLE_REAL --> COMBINE
    SAMPLE_FAKE --> COMBINE
    COMBINE --> LEARN
    
    REAL --> UPDATE_DYN
```

### Key Features

#### Rollout Generation
The trainer periodically generates synthetic rollouts using the policy's learned dynamics model [offlinerlkit/policy_trainer/mb_policy_trainer.py:63-72]():

- **Rollout Frequency**: Controlled by `_rollout_freq` parameter
- **Initial States**: Sampled from real buffer 
- **Rollout Length**: Configurable horizon for synthetic trajectories
- **Fake Buffer**: Stores generated synthetic transitions

#### Data Mixing
Training batches combine real and synthetic data [offlinerlkit/policy_trainer/mb_policy_trainer.py:74-79]():

- **Real Ratio**: Fraction of batch from real data (`_real_ratio`)
- **Fake Ratio**: Remaining fraction from synthetic data
- **Batch Structure**: `{"real": real_batch, "fake": fake_batch}`

#### Dynamics Updates
Optional periodic updates to the dynamics model [offlinerlkit/policy_trainer/mb_policy_trainer.py:86-89]():

- **Update Frequency**: Controlled by `_dynamics_update_freq`
- **Update Method**: Calls `policy.update_dynamics(real_buffer)`
- **Logging**: Captures dynamics training metrics

### Training Configuration

| Parameter | Type | Purpose |
|-----------|------|---------|
| `rollout_setting` | `Tuple[int, int, int]` | (frequency, batch_size, length) for rollouts |
| `real_ratio` | `float` | Proportion of real data in training batches |
| `dynamics_update_freq` | `int` | Steps between dynamics model updates |

### Training Loop

The `MBPolicyTrainer.train()` method [offlinerlkit/policy_trainer/mb_policy_trainer.py:51-118]() implements:

1. **Rollout Generation**: Generate synthetic data when `num_timesteps % rollout_freq == 0`
2. **Batch Sampling**: Mix real and fake data according to `real_ratio`
3. **Policy Learning**: Call `policy.learn()` with mixed batch
4. **Dynamics Updates**: Update dynamics model if configured
5. **Evaluation**: Assess policy performance on evaluation environment
6. **Logging**: Record training metrics and save checkpoints

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:17-146]()

## Training Workflow Comparison

```mermaid
graph TB
    subgraph "Model-Free Training (MFPolicyTrainer)"
        MF_START["Start Training"]
        MF_SAMPLE["Sample from Real Buffer"]
        MF_LEARN["Policy Learn"]
        MF_EVAL["Evaluate"]
        MF_LOG["Log & Save"]
        MF_END["End Epoch"]
        
        MF_START --> MF_SAMPLE
        MF_SAMPLE --> MF_LEARN
        MF_LEARN --> MF_EVAL
        MF_EVAL --> MF_LOG
        MF_LOG --> MF_END
    end
    
    subgraph "Model-Based Training (MBPolicyTrainer)"
        MB_START["Start Training"]
        MB_CHECK["Check Rollout Time?"]
        MB_ROLLOUT["Generate Rollouts"]
        MB_SAMPLE_REAL["Sample Real Data"]
        MB_SAMPLE_FAKE["Sample Fake Data"]
        MB_COMBINE["Combine Batches"]
        MB_LEARN["Policy Learn"]
        MB_DYN_CHECK["Update Dynamics?"]
        MB_DYN_UPDATE["Update Dynamics"]
        MB_EVAL["Evaluate"]
        MB_LOG["Log & Save"]
        MB_END["End Epoch"]
        
        MB_START --> MB_CHECK
        MB_CHECK -->|"Yes"| MB_ROLLOUT
        MB_CHECK -->|"No"| MB_SAMPLE_REAL
        MB_ROLLOUT --> MB_SAMPLE_REAL
        MB_SAMPLE_REAL --> MB_SAMPLE_FAKE
        MB_SAMPLE_FAKE --> MB_COMBINE
        MB_COMBINE --> MB_LEARN
        MB_LEARN --> MB_DYN_CHECK
        MB_DYN_CHECK -->|"Yes"| MB_DYN_UPDATE
        MB_DYN_CHECK -->|"No"| MB_EVAL
        MB_DYN_UPDATE --> MB_EVAL
        MB_EVAL --> MB_LOG
        MB_LOG --> MB_END
    end
```

## Evaluation Process

Both trainers implement policy evaluation [offlinerlkit/policy_trainer/mb_policy_trainer.py:120-146]():

1. **Environment Reset**: Initialize evaluation environment
2. **Deterministic Actions**: Use `policy.select_action(obs, deterministic=True)`
3. **Episode Collection**: Run multiple episodes (`eval_episodes` parameter)
4. **Metric Calculation**: Compute mean/std for rewards and episode lengths
5. **Normalized Scoring**: Use environment's `get_normalized_score()` method
6. **Performance Tracking**: Maintain rolling window of last 10 performance scores

The evaluation provides standardized metrics across different environments and enables comparison between algorithms.

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:120-146]()

---

# Page: Data Management and Buffers

# Data Management and Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/buffer/buffer.py](offlinerlkit/buffer/buffer.py)
- [offlinerlkit/utils/plotter.py](offlinerlkit/utils/plotter.py)
- [offlinerlkit/utils/termination_fns.py](offlinerlkit/utils/termination_fns.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



This document covers the data management infrastructure in OfflineRL-Kit, focusing on the `ReplayBuffer` implementation, dataset loading utilities, and data preprocessing components. This system handles offline dataset storage, sampling, and integration with policy training pipelines.

For information about policy trainers that consume this data, see [Policy Trainers](#5.1). For details about dynamics models that may generate synthetic data, see [Dynamics Models](#5.4).

## Buffer Architecture

The core data management component is the `ReplayBuffer` class, which provides efficient storage and sampling of offline reinforcement learning datasets.

```mermaid
graph TB
    subgraph "ReplayBuffer Internal Structure"
        BufferInit["ReplayBuffer.__init__()"]
        ObsArray["observations: np.ndarray"]
        NextObsArray["next_observations: np.ndarray"] 
        ActionArray["actions: np.ndarray"]
        RewardArray["rewards: np.ndarray"]
        TerminalArray["terminals: np.ndarray"]
        
        BufferInit --> ObsArray
        BufferInit --> NextObsArray
        BufferInit --> ActionArray
        BufferInit --> RewardArray
        BufferInit --> TerminalArray
    end
    
    subgraph "Data Operations"
        AddSingle["add()"]
        AddBatch["add_batch()"]
        LoadDataset["load_dataset()"]
        Sample["sample()"]
        SampleAll["sample_all()"]
        Normalize["normalize_obs()"]
    end
    
    subgraph "External Data Sources"
        D4RLDataset["D4RL Datasets"]
        QlearningDataset["qlearning_dataset()"]
    end
    
    D4RLDataset --> QlearningDataset
    QlearningDataset --> LoadDataset
    LoadDataset --> ObsArray
    LoadDataset --> NextObsArray
    LoadDataset --> ActionArray
    LoadDataset --> RewardArray
    LoadDataset --> TerminalArray
    
    AddSingle --> ObsArray
    AddBatch --> ObsArray
    
    ObsArray --> Sample
    NextObsArray --> Sample
    ActionArray --> Sample
    RewardArray --> Sample
    TerminalArray --> Sample
    
    ObsArray --> Normalize
    NextObsArray --> Normalize
    
    Sample --> "torch.Tensor"
    SampleAll --> "np.ndarray"
```

Sources: [offlinerlkit/buffer/buffer.py:1-115](), [run_example/run_cql.py:130-139]()

## ReplayBuffer Implementation

The `ReplayBuffer` class provides the fundamental data storage and retrieval mechanisms:

### Buffer Initialization

The buffer is initialized with fixed-size numpy arrays for each data component:

| Component | Array Shape | Data Type | Purpose |
|-----------|-------------|-----------|---------|
| `observations` | `(buffer_size,) + obs_shape` | `obs_dtype` | Current state observations |
| `next_observations` | `(buffer_size,) + obs_shape` | `obs_dtype` | Next state observations |
| `actions` | `(buffer_size, action_dim)` | `action_dtype` | Actions taken |
| `rewards` | `(buffer_size, 1)` | `np.float32` | Rewards received |
| `terminals` | `(buffer_size, 1)` | `np.float32` | Episode termination flags |

Sources: [offlinerlkit/buffer/buffer.py:8-32]()

### Data Loading and Storage

The buffer supports multiple data loading patterns:

- **Single transition**: `add()` method for adding individual transitions
- **Batch loading**: `add_batch()` method for adding multiple transitions
- **Dataset loading**: `load_dataset()` method for loading complete offline datasets

```mermaid
graph LR
    subgraph "Data Loading Methods"
        SingleAdd["add(obs, next_obs, action, reward, terminal)"]
        BatchAdd["add_batch(obss, next_obss, actions, rewards, terminals)"]
        DatasetLoad["load_dataset(dataset_dict)"]
    end
    
    subgraph "Storage Management"
        Pointer["_ptr: current position"]
        Size["_size: current buffer size"]
        MaxSize["_max_size: buffer capacity"]
    end
    
    subgraph "Buffer Arrays"
        Arrays["observations[], next_observations[], actions[], rewards[], terminals[]"]
    end
    
    SingleAdd --> Pointer
    BatchAdd --> Pointer
    DatasetLoad --> Arrays
    
    Pointer --> Size
    Size --> MaxSize
    
    Pointer --> Arrays
    Size --> Arrays
```

Sources: [offlinerlkit/buffer/buffer.py:34-86]()

## Dataset Integration

The buffer integrates with D4RL datasets through the dataset loading pipeline:

### D4RL Dataset Loading

```mermaid
graph TB
    subgraph "Dataset Loading Pipeline"
        GymEnv["gym.make(task_name)"]
        QlearningLoader["qlearning_dataset(env)"]
        DatasetDict["dataset: Dict[str, np.ndarray]"]
        BufferLoad["buffer.load_dataset(dataset)"]
        BufferArrays["ReplayBuffer internal arrays"]
    end
    
    subgraph "Data Processing"
        RewardMod["Reward modification<br/>(e.g., antmaze tasks)"]
        TypeConversion["Data type conversion"]
        Reshape["Array reshaping"]
    end
    
    GymEnv --> QlearningLoader
    QlearningLoader --> DatasetDict
    DatasetDict --> RewardMod
    RewardMod --> BufferLoad
    BufferLoad --> TypeConversion
    TypeConversion --> Reshape
    Reshape --> BufferArrays
    
    subgraph "Dataset Keys"
        ObsKey['"observations"']
        NextObsKey['"next_observations"']
        ActionsKey['"actions"']
        RewardsKey['"rewards"']
        TerminalsKey['"terminals"']
    end
    
    DatasetDict --> ObsKey
    DatasetDict --> NextObsKey
    DatasetDict --> ActionsKey
    DatasetDict --> RewardsKey
    DatasetDict --> TerminalsKey
```

Sources: [run_example/run_cql.py:61-66](), [offlinerlkit/buffer/buffer.py:72-86]()

## Data Preprocessing

### Observation Normalization

The buffer provides built-in observation normalization capabilities through the `normalize_obs()` method:

- Computes mean and standard deviation across the entire dataset
- Applies z-score normalization: `(obs - mean) / std`
- Returns normalization parameters for consistent processing during evaluation
- Applies same normalization to both current and next observations

Sources: [offlinerlkit/buffer/buffer.py:88-94]()

### Termination Functions

Environment-specific termination functions determine episode boundaries for different tasks:

| Environment | Termination Criteria | Function |
|-------------|---------------------|----------|
| HalfCheetah | Observation bounds check | `termination_fn_halfcheetah` |
| Hopper | Height, angle, finiteness | `termination_fn_hopper` |
| Walker2d | Height, angle ranges | `termination_fn_walker2d` |
| Ant | X-position bounds | `termination_fn_ant` |
| Humanoid | Z-position bounds | `termination_fn_humanoid` |

Sources: [offlinerlkit/utils/termination_fns.py:10-149]()

## Sampling Mechanisms

The buffer provides two primary sampling interfaces:

### Batch Sampling for Training

The `sample()` method provides random batch sampling with automatic device placement:

- Randomly samples `batch_size` transitions
- Converts numpy arrays to PyTorch tensors
- Moves tensors to specified device (CPU/GPU)
- Returns dictionary with standardized keys

### Complete Dataset Access

The `sample_all()` method provides access to the entire dataset:

- Returns numpy arrays for all stored transitions
- Useful for computing dataset statistics
- Supports full-batch operations

```mermaid
graph LR
    subgraph "Sampling Interface"
        SampleMethod["sample(batch_size)"]
        SampleAllMethod["sample_all()"]
    end
    
    subgraph "Random Sampling"
        RandomIndices["np.random.randint(0, _size, batch_size)"]
        IndexSelection["Array indexing with batch_indexes"]
    end
    
    subgraph "Output Format"
        TorchTensors["Dict[str, torch.Tensor]<br/>on specified device"]
        NumpyArrays["Dict[str, np.ndarray]<br/>copied data"]
    end
    
    SampleMethod --> RandomIndices
    RandomIndices --> IndexSelection
    IndexSelection --> TorchTensors
    
    SampleAllMethod --> NumpyArrays
```

Sources: [offlinerlkit/buffer/buffer.py:96-115]()

## Integration with Training Pipeline

The buffer serves as the central data interface between datasets and policy training:

```mermaid
graph TB
    subgraph "Training Integration"
        PolicyTrainer["MFPolicyTrainer / MBPolicyTrainer"]
        BufferSample["buffer.sample(batch_size)"]
        PolicyUpdate["policy.update(batch_data)"]
    end
    
    subgraph "Buffer Configuration"
        BufferCreate["ReplayBuffer(buffer_size, obs_shape, action_dim)"]
        DatasetLoad["buffer.load_dataset(dataset)"]
        NormApply["buffer.normalize_obs()"]
    end
    
    subgraph "Example Usage Pattern"
        TaskSetup["env = gym.make(task)<br/>dataset = qlearning_dataset(env)"]
        BufferInit["buffer = ReplayBuffer(len(dataset[observations])"]
        LoadData["buffer.load_dataset(dataset)"]
        TrainerInit["trainer = MFPolicyTrainer(buffer=buffer)"]
        Training["trainer.train()"]
    end
    
    TaskSetup --> BufferInit
    BufferInit --> LoadData
    LoadData --> TrainerInit
    TrainerInit --> Training
    
    Training --> BufferSample
    BufferSample --> PolicyUpdate
    
    BufferCreate --> DatasetLoad
    DatasetLoad --> NormApply
    NormApply --> PolicyTrainer
```

Sources: [run_example/run_cql.py:130-165](), [offlinerlkit/buffer/buffer.py:1-115]()

---

# Page: Neural Network Modules

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/dist_module.py](offlinerlkit/modules/dist_module.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)

</details>



This document covers the core neural network building blocks used to construct policies in OfflineRL-Kit. These modules provide the fundamental components for actors, critics, and probability distributions used across all policy implementations. For information about complete policy implementations that use these modules, see [Policy Implementations](#4). For details about ensemble dynamics models specifically, see [Dynamics Models](#5.4).

## Module Overview

OfflineRL-Kit provides several categories of neural network modules that serve as building blocks for constructing offline RL policies:

| Module Category | Classes | Purpose |
|-----------------|---------|---------|
| **Actor Modules** | `Actor`, `ActorProb` | Policy networks that output actions or action distributions |
| **Critic Modules** | `Critic`, `EnsembleCritic` | Value function networks for Q-learning and actor-critic methods |
| **Distribution Modules** | `DiagGaussian`, `TanhDiagGaussian` | Probability distributions for stochastic policies |
| **Distribution Wrappers** | `NormalWrapper`, `TanhNormalWrapper` | PyTorch distribution extensions with additional methods |

### Module Architecture

```mermaid
graph TB
    subgraph "Neural Network Modules"
        subgraph "Actor Networks"
            Actor["Actor<br/>(Deterministic)"]
            ActorProb["ActorProb<br/>(Stochastic)"]
        end
        
        subgraph "Critic Networks"
            Critic["Critic<br/>(Single Network)"]
            EnsembleCritic["EnsembleCritic<br/>(Multiple Networks)"]
        end
        
        subgraph "Distribution Modules"
            DiagGaussian["DiagGaussian<br/>(Unbounded Actions)"]
            TanhDiagGaussian["TanhDiagGaussian<br/>(Bounded Actions)"]
        end
        
        subgraph "Distribution Wrappers"
            NormalWrapper["NormalWrapper<br/>(Normal Distribution)"]
            TanhNormalWrapper["TanhNormalWrapper<br/>(Tanh-Squashed Normal)"]
        end
    end
    
    subgraph "PyTorch Base"
        TorchModule["torch.nn.Module"]
        TorchDist["torch.distributions.Normal"]
    end
    
    Actor --> TorchModule
    ActorProb --> TorchModule
    Critic --> TorchModule
    EnsembleCritic --> TorchModule
    DiagGaussian --> TorchModule
    TanhDiagGaussian --> DiagGaussian
    
    DiagGaussian --> NormalWrapper
    TanhDiagGaussian --> TanhNormalWrapper
    
    NormalWrapper --> TorchDist
    TanhNormalWrapper --> TorchDist
    
    ActorProb --> DiagGaussian
    ActorProb --> TanhDiagGaussian
```

Sources: [offlinerlkit/modules/__init__.py:1-16](), [offlinerlkit/modules/dist_module.py:1-114](), [offlinerlkit/modules/ensemble_critic_module.py:1-44]()

## Distribution Modules

Distribution modules provide stochastic policy outputs and handle the mathematical details of probability distributions for continuous action spaces.

### DiagGaussian

The `DiagGaussian` class creates a diagonal Gaussian distribution output layer for neural networks. It supports both bounded and unbounded action spaces.

**Key Features:**
- Outputs mean (`mu`) and standard deviation (`sigma`) parameters
- Supports conditional or fixed variance via `conditioned_sigma` parameter
- Optional action bounding with `max_mu` parameter
- Configurable sigma range with `sigma_min` and `sigma_max`

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `latent_dim` | int | - | Input feature dimension |
| `output_dim` | int | - | Output action dimension |
| `unbounded` | bool | `False` | Whether actions are unbounded |
| `conditioned_sigma` | bool | `False` | Whether sigma depends on input |
| `max_mu` | float | `1.0` | Maximum action value (if bounded) |
| `sigma_min` | float | `-5.0` | Minimum log standard deviation |
| `sigma_max` | float | `2.0` | Maximum log standard deviation |

Sources: [offlinerlkit/modules/dist_module.py:47-81]()

### TanhDiagGaussian

The `TanhDiagGaussian` class extends `DiagGaussian` to handle bounded continuous action spaces using tanh squashing. This is commonly used in SAC-based algorithms.

**Key Differences from DiagGaussian:**
- Returns `TanhNormalWrapper` instead of `NormalWrapper`
- Handles action bounds automatically through tanh transformation
- Accounts for Jacobian correction in log probability calculations

Sources: [offlinerlkit/modules/dist_module.py:83-114]()

### Distribution Wrappers

#### NormalWrapper

Extends `torch.distributions.Normal` with additional methods required by RL algorithms:

```python
class NormalWrapper(torch.distributions.Normal):
    def log_prob(self, actions):
        return super().log_prob(actions).sum(-1, keepdim=True)
    
    def entropy(self):
        return super().entropy().sum(-1)
    
    def mode(self):
        return self.mean
```

Sources: [offlinerlkit/modules/dist_module.py:6-15]()

#### TanhNormalWrapper

Extends `torch.distributions.Normal` for bounded action spaces with tanh squashing:

**Key Methods:**
- `log_prob(action, raw_action=None)`: Computes log probability with Jacobian correction
- `mode()`: Returns both squashed action and raw action
- `rsample()`: Samples with reparameterization trick
- `arctanh(x)`: Numerically stable inverse tanh function

Sources: [offlinerlkit/modules/dist_module.py:17-45]()

## Critic Modules

Critic modules implement value functions for Q-learning and actor-critic algorithms.

### EnsembleCritic

The `EnsembleCritic` class implements an ensemble of critic networks, commonly used in algorithms like EDAC, RAMBO, and other ensemble-based methods.

**Architecture:**
- Uses `EnsembleLinear` layers for parallel computation
- Concatenates observations and actions as input
- Returns values for all ensemble members simultaneously

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `obs_dim` | int | - | Observation space dimension |
| `action_dim` | int | - | Action space dimension |
| `hidden_dims` | List[int] | - | Hidden layer dimensions |
| `activation` | nn.Module | `nn.ReLU` | Activation function |
| `num_ensemble` | int | `10` | Number of ensemble members |
| `device` | str | `"cpu"` | Computing device |

**Output Shape:**
The forward method returns a tensor of shape `[num_ensemble, batch_size, 1]`, where each ensemble member produces a Q-value for each batch element.

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Module Integration Patterns

The following diagram shows how neural network modules integrate within policy implementations:

```mermaid
graph LR
    subgraph "Policy Integration"
        subgraph "Actor Usage"
            ObsInput["obs: torch.Tensor"]
            ActorNet["self.actor(obs)"]
            DistOutput["distribution"]
            ActionSample["action, log_prob"]
        end
        
        subgraph "Critic Usage"
            StateAction["obs + action"]
            CriticNet["self.critics(obs, action)"]
            QValues["q_values"]
        end
        
        subgraph "Distribution Flow"
            MuSigma["mu, sigma"]
            NormalDist["NormalWrapper/<br/>TanhNormalWrapper"]
            SampleMethod["rsample() / mode()"]
            LogProb["log_prob()"]
        end
    end
    
    ObsInput --> ActorNet
    ActorNet --> DistOutput
    DistOutput --> ActionSample
    
    StateAction --> CriticNet
    CriticNet --> QValues
    
    ActorNet --> MuSigma
    MuSigma --> NormalDist
    NormalDist --> SampleMethod
    NormalDist --> LogProb
    SampleMethod --> ActionSample
```

Sources: [offlinerlkit/policy/model_free/edac.py:66-86](), [offlinerlkit/policy/model_free/edac.py:95-103]()

### Usage Example from EDAC Policy

The EDAC policy demonstrates typical integration patterns:

**Actor Usage:**
```python
# Forward pass through actor network
dist = self.actor(obs)
if deterministic:
    squashed_action, raw_action = dist.mode()
else:
    squashed_action, raw_action = dist.rsample()
log_prob = dist.log_prob(squashed_action, raw_action)
```

**Critic Usage:**
```python
# Forward pass through ensemble critics
# qas shape: [num_critics, batch_size, 1]
qas = self.critics(obss, a)
actor_loss = -torch.min(qas, 0)[0].mean() + self._alpha * log_probs.mean()
```

Sources: [offlinerlkit/policy/model_free/edac.py:71-76](), [offlinerlkit/policy/model_free/edac.py:96-99]()

### Module Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        PyTorch["torch.nn.Module"]
        TorchDist["torch.distributions"]
        EnsembleLinear["offlinerlkit.nets.EnsembleLinear"]
    end
    
    subgraph "OfflineRL-Kit Modules"
        DistModules["Distribution Modules"]
        CriticModules["Critic Modules"]
        ActorModules["Actor Modules"]
    end
    
    subgraph "Policy Implementations"
        ModelFreePolicies["Model-Free Policies<br/>(CQL, IQL, EDAC, etc.)"]
        ModelBasedPolicies["Model-Based Policies<br/>(RAMBO, MOBILE, etc.)"]
    end
    
    PyTorch --> DistModules
    PyTorch --> CriticModules
    PyTorch --> ActorModules
    TorchDist --> DistModules
    EnsembleLinear --> CriticModules
    
    DistModules --> ActorModules
    ActorModules --> ModelFreePolicies
    ActorModules --> ModelBasedPolicies
    CriticModules --> ModelFreePolicies
    CriticModules --> ModelBasedPolicies
```

Sources: [offlinerlkit/modules/__init__.py:1-16](), [offlinerlkit/modules/ensemble_critic_module.py:7]()

---

# Page: Dynamics Models

# Dynamics Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/dynamics/ensemble_dynamics.py](offlinerlkit/dynamics/ensemble_dynamics.py)
- [offlinerlkit/dynamics/mujoco_oracle_dynamics.py](offlinerlkit/dynamics/mujoco_oracle_dynamics.py)
- [offlinerlkit/dynamics/rnn_dynamics.py](offlinerlkit/dynamics/rnn_dynamics.py)
- [offlinerlkit/policy/model_based/mopo.py](offlinerlkit/policy/model_based/mopo.py)

</details>



This page covers the neural network models and classes that learn and predict environment dynamics in OfflineRL-Kit. Dynamics models are essential components for model-based reinforcement learning algorithms, providing the ability to generate synthetic transitions and perform model-based rollouts.

For information about model-based policies that use these dynamics models, see [Model-Based Policies](#4.2). For training orchestration and policy trainers, see [Policy Trainers](#5.1).

## Overview

OfflineRL-Kit provides three main types of dynamics models:

| Type | Class | Purpose | Use Case |
|------|-------|---------|----------|
| Ensemble | `EnsembleDynamics` | Probabilistic ensemble modeling | Primary dynamics model for uncertainty quantification |
| Oracle | `MujocoOracleDynamics` | Ground-truth environment dynamics | Debugging and upper-bound evaluation |
| RNN | `RNNDynamics` | Sequential dynamics modeling | Temporal dependency modeling |

All dynamics models inherit from `BaseDynamics` and implement a common interface for stepping through the environment and training.

## Architecture Overview

```mermaid
graph TB
    subgraph "Dynamics Model Hierarchy"
        BaseDynamics["BaseDynamics<br/>(Abstract Base)"]
        
        EnsembleDynamics["EnsembleDynamics<br/>ensemble_dynamics.py"]
        MujocoOracleDynamics["MujocoOracleDynamics<br/>mujoco_oracle_dynamics.py"]
        RNNDynamics["RNNDynamics<br/>rnn_dynamics.py"]
        
        BaseDynamics --> EnsembleDynamics
        BaseDynamics --> RNNDynamics
    end
    
    subgraph "Supporting Components"
        StandardScaler["StandardScaler<br/>Input/Output Normalization"]
        EnsembleModel["EnsembleModel<br/>Neural Network Module"]
        TerminalFunction["terminal_fn<br/>Termination Detection"]
    end
    
    subgraph "Model-Based Policies"
        MOPOPolicy["MOPOPolicy"]
        RAMBOPolicy["RAMBOPolicy"]
        MOBILEPolicy["MOBILEPolicy"]
        COMBOPolicy["COMBOPolicy"]
    end
    
    EnsembleDynamics --> StandardScaler
    EnsembleDynamics --> EnsembleModel
    EnsembleDynamics --> TerminalFunction
    RNNDynamics --> StandardScaler
    
    EnsembleDynamics --> MOPOPolicy
    EnsembleDynamics --> RAMBOPolicy
    EnsembleDynamics --> MOBILEPolicy
    EnsembleDynamics --> COMBOPolicy
    
    MujocoOracleDynamics -.-> MOPOPolicy
```

**Sources:** [offlinerlkit/dynamics/ensemble_dynamics.py](), [offlinerlkit/dynamics/mujoco_oracle_dynamics.py](), [offlinerlkit/dynamics/rnn_dynamics.py](), [offlinerlkit/policy/model_based/mopo.py:43]()

## EnsembleDynamics

`EnsembleDynamics` is the primary dynamics model implementation, providing ensemble-based uncertainty quantification and probabilistic state transitions.

### Core Functionality

The `EnsembleDynamics` class implements several key methods:

- **`step()`**: Performs single-step prediction with uncertainty sampling [offlinerlkit/dynamics/ensemble_dynamics.py:28-74]()
- **`train()`**: Trains the ensemble model with validation-based early stopping [offlinerlkit/dynamics/ensemble_dynamics.py:106-171]()
- **`sample_next_obss()`**: Generates multiple next-state samples for planning [offlinerlkit/dynamics/ensemble_dynamics.py:76-94]()

### Uncertainty Quantification

The model supports three uncertainty modes for penalty-based conservative updates:

```mermaid
graph LR
    subgraph "Uncertainty Modes"
        Aleatoric["aleatoric<br/>Max norm of std"]
        PairwiseDiff["pairwise-diff<br/>Max pairwise difference"]
        EnsembleStd["ensemble_std<br/>Ensemble variance"]
    end
    
    subgraph "Penalty Application"
        RawReward["Raw Reward"]
        Penalty["Uncertainty Penalty"]
        AdjustedReward["Adjusted Reward"]
    end
    
    Aleatoric --> Penalty
    PairwiseDiff --> Penalty
    EnsembleStd --> Penalty
    
    RawReward --> AdjustedReward
    Penalty --> AdjustedReward
```

**Sources:** [offlinerlkit/dynamics/ensemble_dynamics.py:56-72]()

### Training Process

The training process implements validation-based early stopping with elite model selection:

```mermaid
graph TB
    DataSplit["Data Split<br/>Train/Holdout"]
    
    subgraph "Training Loop"
        TrainModels["Train Ensemble Models<br/>learn()"]
        ValidateModels["Validate on Holdout<br/>validate()"]
        CheckImprovement["Check Improvement<br/>>1% improvement"]
        UpdateSave["Update Saved Models<br/>update_save()"]
        IncrementCounter["Increment Counter"]
    end
    
    SelectElites["Select Elite Models<br/>select_elites()"]
    LoadBest["Load Best Models<br/>load_save()"]
    
    DataSplit --> TrainModels
    TrainModels --> ValidateModels
    ValidateModels --> CheckImprovement
    CheckImprovement -->|"Improved"| UpdateSave
    CheckImprovement -->|"No Improvement"| IncrementCounter
    UpdateSave --> TrainModels
    IncrementCounter --> TrainModels
    IncrementCounter -->|"Max epochs reached"| SelectElites
    SelectElites --> LoadBest
```

**Sources:** [offlinerlkit/dynamics/ensemble_dynamics.py:134-171]()

## MujocoOracleDynamics

`MujocoOracleDynamics` provides access to ground-truth environment dynamics by directly using the Mujoco simulator. This is useful for debugging and establishing upper bounds on model-based algorithm performance.

### Key Features

- **State Reconstruction**: Converts observations back to Mujoco state representation [offlinerlkit/dynamics/mujoco_oracle_dynamics.py:11-19]()
- **Perfect Transitions**: Uses actual environment physics for transition generation [offlinerlkit/dynamics/mujoco_oracle_dynamics.py:21-31]()
- **Single-Step Interface**: Provides the same `step()` interface as learned dynamics models

The oracle dynamics handle the complexity of converting between observation space and Mujoco's internal state representation, including position and velocity coordinates.

**Sources:** [offlinerlkit/dynamics/mujoco_oracle_dynamics.py]()

## RNNDynamics

`RNNDynamics` implements sequence-based dynamics modeling using recurrent neural networks, suitable for environments with temporal dependencies.

### Architecture

```mermaid
graph LR
    subgraph "Input Sequence"
        Obs1["obs[t-n]"]
        Action1["action[t-n]"]
        Obs2["obs[t-1]"]
        Action2["action[t-1]"]
        ObsCurr["obs[t]"]
        ActionCurr["action[t]"]
    end
    
    subgraph "RNN Processing"
        Concat["Concatenate<br/>obs + action"]
        Scale["StandardScaler<br/>Normalization"]
        RNN["RNN Model<br/>Forward Pass"]
        Prediction["Prediction<br/>delta_obs + reward"]
    end
    
    subgraph "Output"
        NextObs["next_obs[t+1]"]
        Reward["reward[t+1]"]
        Terminal["terminal[t+1]"]
    end
    
    Obs1 --> Concat
    Action1 --> Concat
    Obs2 --> Concat
    Action2 --> Concat
    ObsCurr --> Concat
    ActionCurr --> Concat
    
    Concat --> Scale
    Scale --> RNN
    RNN --> Prediction
    
    Prediction --> NextObs
    Prediction --> Reward
    NextObs --> Terminal
```

**Sources:** [offlinerlkit/dynamics/rnn_dynamics.py:25-43]()

## Integration with Model-Based Policies

Dynamics models integrate with model-based policies through the rollout mechanism. Here's how `MOPOPolicy` uses dynamics models:

```mermaid
graph TB
    subgraph "Rollout Process"
        InitObs["Initial Observations<br/>init_obss"]
        SelectAction["Select Actions<br/>policy.select_action()"]
        StepDynamics["Step Dynamics<br/>dynamics.step()"]
        CheckTerminal["Check Terminals<br/>terminal_fn"]
        UpdateObs["Update Observations"]
    end
    
    subgraph "Data Collection"
        CollectObs["Collect Observations"]
        CollectActions["Collect Actions"]
        CollectRewards["Collect Rewards"]
        CollectTerminals["Collect Terminals"]
    end
    
    subgraph "Training Data"
        RealBuffer["Real Buffer"]
        FakeBuffer["Fake Buffer"]
        MixedBatch["Mixed Batch"]
    end
    
    InitObs --> SelectAction
    SelectAction --> StepDynamics
    StepDynamics --> CheckTerminal
    CheckTerminal -->|"Continue"| UpdateObs
    CheckTerminal -->|"Terminal"| CollectObs
    UpdateObs --> SelectAction
    
    StepDynamics --> CollectObs
    SelectAction --> CollectActions
    StepDynamics --> CollectRewards
    CheckTerminal --> CollectTerminals
    
    CollectObs --> FakeBuffer
    CollectActions --> FakeBuffer
    CollectRewards --> FakeBuffer
    CollectTerminals --> FakeBuffer
    
    RealBuffer --> MixedBatch
    FakeBuffer --> MixedBatch
```

**Sources:** [offlinerlkit/policy/model_based/mopo.py:45-84]()

## Training Configuration

Dynamics models are typically configured with the following key parameters:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `penalty_coef` | Uncertainty penalty strength | 0.0-1.0 |
| `uncertainty_mode` | Type of uncertainty quantification | "aleatoric", "pairwise-diff", "ensemble_std" |
| `holdout_ratio` | Validation split ratio | 0.2 |
| `max_epochs_since_update` | Early stopping patience | 5 |
| `logvar_loss_coef` | Regularization strength | 0.01 |

The training process automatically handles data normalization through `StandardScaler` and implements sophisticated early stopping based on validation performance improvements.

**Sources:** [offlinerlkit/dynamics/ensemble_dynamics.py:113-114](), [offlinerlkit/dynamics/ensemble_dynamics.py:19-26]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_example/run_cql.py](run_example/run_cql.py)
- [run_example/run_rambo.py](run_example/run_rambo.py)

</details>



This page provides practical examples and step-by-step tutorials for using OfflineRL-Kit to train offline reinforcement learning policies. It covers running the provided example scripts, setting up hyperparameter tuning with Ray Tune, and understanding the core training workflow through detailed tutorials.

For detailed information about specific policy implementations, see [Policy Implementations](#4). For core concepts and architecture, see [Core Concepts](#3). For training infrastructure components, see [Training Infrastructure](#5).

## Running Training Examples

OfflineRL-Kit provides complete example scripts in the `run_example/` directory that demonstrate how to train different offline RL algorithms. Each script follows a consistent pattern for setting up environments, datasets, models, and training.

### Available Example Scripts

The library includes ready-to-run examples for all supported algorithms:

| Algorithm | Script | Key Features |
|-----------|--------|-------------|
| CQL | `run_example/run_cql.py` | Conservative Q-Learning with suggested hyperparameters |
| RAMBO | `run_example/run_rambo.py` | Robust adversarial model-based training |
| MOBILE | `run_example/run_mobile.py` | Model-Bellman inconsistency penalties |
| MOPO | `run_example/run_mopo.py` | Model-based policy optimization |
| COMBO | `run_example/run_combo.py` | Conservative model-based optimization |
| IQL | `run_example/run_iql.py` | Implicit Q-Learning |
| EDAC | `run_example/run_edac.py` | Ensemble-diversified actor-critic |
| TD3+BC | `run_example/run_td3_bc.py` | TD3 with behavior cloning |

### Basic Training Workflow

The following diagram illustrates the common training workflow used across all example scripts:

```mermaid
graph TD
    Args["get_args()"] --> Env["gym.make(task)"]
    Env --> Dataset["d4rl.qlearning_dataset()"]
    Dataset --> Buffer["ReplayBuffer"]
    
    Args --> Models["Actor/Critic Models"]
    Models --> Policy["Policy Instance"]
    
    Args --> Logger["Logger Setup"]
    
    Policy --> Trainer["PolicyTrainer"]
    Buffer --> Trainer
    Env --> Trainer
    Logger --> Trainer
    
    Trainer --> Train["trainer.train()"]
    
    Train --> Results["Training Results"]
```

**Training Script Architecture**

Sources: [run_example/run_cql.py:1-169](), [run_example/run_rambo.py:1-249]()

### Running a Training Example

To run any example script, use the following pattern:

```bash
cd OfflineRL-Kit
python run_example/run_cql.py --task hopper-medium-v2 --seed 0
```

Each script includes algorithm-specific hyperparameters. For example, RAMBO includes suggested hyperparameters in comments [run_example/run_rambo.py:22-34]():

```python
"""
suggested hypers

halfcheetah-medium-v2: rollout-length=5, adv-weight=3e-4
hopper-medium-v2: rollout-length=5, adv-weight=3e-4
walker2d-medium-v2: rollout-length=5, adv-weight=0
...
"""
```

Sources: [run_example/run_rambo.py:22-34](), [README.md:67-67]()

## Hyperparameter Tuning with Ray Tune

OfflineRL-Kit integrates with Ray Tune for distributed hyperparameter optimization. The `tune_example/` directory contains tuning scripts for each algorithm.

### Tune Integration Architecture

```mermaid
graph TD
    TuneScript["tune_example/tune_*.py"] --> RayInit["ray.init()"]
    TuneScript --> Config["Hyperparameter Config"]
    
    Config --> GridSearch["tune.grid_search()"]
    Config --> Resources["GPU/CPU Resources"]
    
    GridSearch --> TuneRun["tune.run()"]
    Resources --> TuneRun
    
    TuneRun --> RunExp["run_exp() function"]
    RunExp --> TrainingScript["Original training script"]
    
    TrainingScript --> Results["Distributed Results"]
```

**Ray Tune Integration Flow**

### Basic Tuning Setup

The tuning workflow follows this pattern [README.md:159-179]():

```python
ray.init()
# load default args
args = get_args()

config = {}
real_ratios = [0.05, 0.5]
seeds = list(range(2))
config["real_ratio"] = tune.grid_search(real_ratios)
config["seed"] = tune.grid_search(seeds)

analysis = tune.run(
    run_exp,
    name="tune_mopo",
    config=config,
    resources_per_trial={
        "gpu": 0.5
    }
)
```

### Configuring Hyperparameter Search

The tuning scripts allow you to specify:

- **Grid Search Parameters**: Use `tune.grid_search()` for discrete parameter values
- **Resource Allocation**: Set GPU/CPU resources per trial
- **Experiment Naming**: Organize results with descriptive names
- **Parallel Execution**: Run multiple trials simultaneously

Sources: [README.md:159-179](), [README.md:180-180]()

## Step-by-Step Training Tutorial

This section breaks down the complete training process using CQL as an example, showing how each component integrates.

### 1. Environment and Dataset Setup

```mermaid
graph LR
    GymEnv["gym.make(task)"] --> D4RLDataset["d4rl.qlearning_dataset()"]
    D4RLDataset --> ObsShape["args.obs_shape"]
    D4RLDataset --> ActionDim["args.action_dim"]
    D4RLDataset --> MaxAction["args.max_action"]
    
    D4RLDataset --> ReplayBuffer["ReplayBuffer.load_dataset()"]
```

**Environment and Dataset Configuration**

The first step involves creating the environment and loading the offline dataset [run_example/run_cql.py:60-68]():

```python
env = gym.make(args.task)
dataset = qlearning_dataset(env)
args.obs_shape = env.observation_space.shape
args.action_dim = np.prod(env.action_space.shape)
args.max_action = env.action_space.high[0]
```

### 2. Neural Network Architecture Setup

```mermaid
graph TD
    ObsDim["np.prod(obs_shape)"] --> ActorBackbone["MLP(input_dim, hidden_dims)"]
    ObsActionDim["obs_dim + action_dim"] --> CriticBackbone["MLP(input_dim, hidden_dims)"]
    
    ActorBackbone --> TanhDist["TanhDiagGaussian"]
    TanhDist --> ActorProb["ActorProb(backbone, dist)"]
    
    CriticBackbone --> Critic1["Critic(backbone)"]
    CriticBackbone --> Critic2["Critic(backbone)"]
    
    ActorProb --> Optimizers["Adam Optimizers"]
    Critic1 --> Optimizers
    Critic2 --> Optimizers
```

**Neural Network Component Architecture**

The neural network setup involves creating separate backbones for actor and critic networks [run_example/run_cql.py:78-94]():

```python
actor_backbone = MLP(input_dim=np.prod(args.obs_shape), hidden_dims=args.hidden_dims)
critic1_backbone = MLP(input_dim=np.prod(args.obs_shape) + args.action_dim, hidden_dims=args.hidden_dims)
critic2_backbone = MLP(input_dim=np.prod(args.obs_shape) + args.action_dim, hidden_dims=args.hidden_dims)
```

### 3. Policy Configuration

The policy integrates all components with algorithm-specific parameters [run_example/run_cql.py:108-128]():

```python
policy = CQLPolicy(
    actor,
    critic1,
    critic2,
    actor_optim,
    critic1_optim,
    critic2_optim,
    action_space=env.action_space,
    tau=args.tau,
    gamma=args.gamma,
    alpha=alpha,
    cql_weight=args.cql_weight,
    temperature=args.temperature,
    # ... additional CQL-specific parameters
)
```

### 4. Training Orchestration

```mermaid
graph TD
    Policy["CQLPolicy"] --> MFTrainer["MFPolicyTrainer"]
    Buffer["ReplayBuffer"] --> MFTrainer
    Env["eval_env"] --> MFTrainer
    Logger["Logger"] --> MFTrainer
    
    MFTrainer --> TrainLoop["trainer.train()"]
    
    TrainLoop --> PolicyUpdate["Policy Updates"]
    TrainLoop --> Evaluation["Environment Evaluation"]
    TrainLoop --> Logging["Metrics Logging"]
```

**Training Orchestration Flow**

The final step creates a trainer that orchestrates the entire training process [run_example/run_cql.py:152-165]():

```python
policy_trainer = MFPolicyTrainer(
    policy=policy,
    eval_env=env,
    buffer=buffer,
    logger=logger,
    epoch=args.epoch,
    step_per_epoch=args.step_per_epoch,
    batch_size=args.batch_size,
    eval_episodes=args.eval_episodes
)

policy_trainer.train()
```

### Model-Based vs Model-Free Examples

Model-based algorithms like RAMBO require additional dynamics model setup:

```mermaid
graph TD
    RealBuffer["ReplayBuffer(real_data)"] --> DynamicsModel["EnsembleDynamicsModel"]
    DynamicsModel --> EnsembleDynamics["EnsembleDynamics"]
    
    EnsembleDynamics --> FakeBuffer["ReplayBuffer(fake_data)"]
    EnsembleDynamics --> RAMBOPolicy["RAMBOPolicy"]
    
    RAMBOPolicy --> MBTrainer["MBPolicyTrainer"]
    RealBuffer --> MBTrainer
    FakeBuffer --> MBTrainer
```

**Model-Based Training Components**

Model-based algorithms include dynamics model training and fake data generation [run_example/run_rambo.py:150-175]():

```python
dynamics_model = EnsembleDynamicsModel(
    obs_dim=np.prod(args.obs_shape),
    action_dim=args.action_dim,
    hidden_dims=args.dynamics_hidden_dims,
    num_ensemble=args.n_ensemble,
    num_elites=args.n_elites,
    weight_decays=args.dynamics_weight_decay,
    device=args.device
)
```

Sources: [run_example/run_cql.py:60-165](), [run_example/run_rambo.py:150-175](), [README.md:69-156]()

## Logging and Result Management

All examples include comprehensive logging setup for experiment tracking:

```python
log_dirs = make_log_dirs(args.task, args.algo_name, args.seed, vars(args))
output_config = {
    "consoleout_backup": "stdout",
    "policy_training_progress": "csv",
    "tb": "tensorboard"
}
logger = Logger(log_dirs, output_config)
```

The logging system creates organized directory structures for experiments and supports multiple output formats including CSV, TensorBoard, and console output.

For detailed information about logging capabilities, see [Logging and Experiment Management](#7.2). For visualization tools, see [Visualization and Plotting](#7.1).

Sources: [run_example/run_cql.py:141-150](), [run_example/run_rambo.py:201-210](), [README.md:182-232]()

---

# Page: Running Training Examples

# Running Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_example/run_cql.py](run_example/run_cql.py)
- [run_example/run_mobile.py](run_example/run_mobile.py)
- [run_example/run_rambo.py](run_example/run_rambo.py)

</details>



## Purpose and Scope

This document explains how to use the training example scripts provided in the `run_example/` directory to train offline reinforcement learning policies using OfflineRL-Kit. These scripts serve as practical entry points that demonstrate the complete training pipeline for different algorithms.

For detailed information about the policy implementations themselves, see [Policy Implementations](#4). For information about the underlying training infrastructure components, see [Training Infrastructure](#5). For distributed hyperparameter optimization, see [Hyperparameter Tuning with Ray Tune](#6.2).

## Common Script Structure

All example scripts in the `run_example/` directory follow a standardized structure that provides a complete training pipeline from data loading to policy evaluation. The scripts are designed to be executed directly from the command line with customizable hyperparameters.

### Core Components

Every training example script contains these essential functions:

| Function | Purpose | Key Responsibilities |
|----------|---------|---------------------|
| `get_args()` | Argument parsing | Defines command-line arguments and default hyperparameters |
| `train(args)` | Main training loop | Orchestrates the complete training pipeline |

The `train()` function follows this sequence:
1. Environment and dataset creation
2. Random seed initialization  
3. Neural network module instantiation
4. Buffer creation and data loading
5. Policy instantiation
6. Logger setup
7. Trainer creation and execution

Sources: [run_example/run_cql.py:26-56](), [run_example/run_rambo.py:37-80](), [run_example/run_mobile.py:40-83]()

### Training Pipeline Flow

```mermaid
flowchart TD
    CLI["Command Line Execution"] --> ARGS["get_args()"]
    ARGS --> TRAIN["train(args)"]
    
    subgraph "Training Pipeline"
        ENV["gym.make(args.task)"] --> DATASET["d4rl.qlearning_dataset(env)"]
        DATASET --> SEED["Random Seed Setup"]
        SEED --> MODULES["Neural Network Creation"]
        MODULES --> BUFFER["ReplayBuffer Creation"]
        BUFFER --> POLICY["Policy Instantiation"]
        POLICY --> LOGGER["Logger Setup"]
        LOGGER --> TRAINER["PolicyTrainer Creation"]
        TRAINER --> EXECUTE["trainer.train()"]
    end
    
    TRAIN --> ENV
```

Sources: [run_example/run_cql.py:59-165](), [run_example/run_rambo.py:83-245](), [run_example/run_mobile.py:86-241]()

## Model-Free vs Model-Based Examples

The training examples are categorized into two distinct approaches based on their algorithmic foundation:

### Model-Free Training Examples

Model-free examples use the `MFPolicyTrainer` and work directly with real offline data without learning environment dynamics.

**Example: CQL Training**
- Script: `run_example/run_cql.py`
- Policy: `CQLPolicy`
- Trainer: `MFPolicyTrainer`
- Key components: Actor-critic networks with conservative Q-learning

```mermaid
flowchart LR
    subgraph "Model-Free Pipeline"
        D4RL["d4rl.qlearning_dataset()"] --> REAL_BUF["ReplayBuffer"]
        REAL_BUF --> CQL_POL["CQLPolicy"]
        CQL_POL --> MF_TRAINER["MFPolicyTrainer"]
        MF_TRAINER --> EVAL["Environment Evaluation"]
    end
    
    subgraph "Components"
        ACTOR["ActorProb"] --> CQL_POL
        CRITIC1["Critic (Q1)"] --> CQL_POL
        CRITIC2["Critic (Q2)"] --> CQL_POL
    end
```

Sources: [run_example/run_cql.py:59-169]()

### Model-Based Training Examples

Model-based examples use the `MBPolicyTrainer` and incorporate learned dynamics models for generating synthetic rollouts.

**Example: RAMBO Training**
- Script: `run_example/run_rambo.py`
- Policy: `RAMBOPolicy`
- Trainer: `MBPolicyTrainer`
- Key components: Ensemble dynamics model with adversarial training

```mermaid
flowchart LR
    subgraph "Model-Based Pipeline"
        D4RL_MB["d4rl.qlearning_dataset()"] --> REAL_BUF_MB["ReplayBuffer (Real)"]
        DYNAMICS["EnsembleDynamics"] --> FAKE_BUF["ReplayBuffer (Fake)"]
        REAL_BUF_MB --> RAMBO_POL["RAMBOPolicy"]
        FAKE_BUF --> RAMBO_POL
        RAMBO_POL --> MB_TRAINER["MBPolicyTrainer"]
        MB_TRAINER --> EVAL_MB["Environment Evaluation"]
    end
    
    subgraph "Components"
        ACTOR_MB["ActorProb"] --> RAMBO_POL
        CRITIC1_MB["Critic (Q1)"] --> RAMBO_POL
        CRITIC2_MB["Critic (Q2)"] --> RAMBO_POL
        ENS_DYN["EnsembleDynamicsModel"] --> DYNAMICS
    end
```

Sources: [run_example/run_rambo.py:83-245](), [run_example/run_mobile.py:86-241]()

## Command Line Usage

### Basic Execution

All example scripts can be executed directly with default hyperparameters:

```bash
python run_example/run_cql.py
python run_example/run_rambo.py  
python run_example/run_mobile.py
```

### Common Arguments

| Argument | Type | Purpose | Default |
|----------|------|---------|---------|
| `--task` | str | D4RL environment name | varies by script |
| `--seed` | int | Random seed | 0 or 1 |
| `--epoch` | int | Training epochs | 1000-3000 |
| `--batch-size` | int | Training batch size | 256 |
| `--device` | str | Compute device | auto-detect |

### Algorithm-Specific Arguments

**CQL-specific arguments:**
- `--cql-weight`: Conservative Q-learning weight (default: 5.0)
- `--temperature`: Temperature parameter (default: 1.0)
- `--with-lagrange`: Enable Lagrange multiplier constraint

**RAMBO-specific arguments:**
- `--rollout-length`: Model rollout length (default: 5)
- `--adv-weight`: Adversarial training weight (default: 3e-4)
- `--n-ensemble`: Number of dynamics models (default: 7)

**MOBILE-specific arguments:**
- `--penalty-coef`: Uncertainty penalty coefficient (varies by task)
- `--num-samples`: Number of uncertainty samples (default: 10)
- `--real-ratio`: Ratio of real vs synthetic data (default: 0.05)

Sources: [run_example/run_cql.py:26-56](), [run_example/run_rambo.py:37-80](), [run_example/run_mobile.py:40-83]()

## Suggested Hyperparameters

The example scripts include suggested hyperparameters for common D4RL tasks in their docstrings:

### RAMBO Hyperparameters
```
halfcheetah-medium-v2: rollout-length=5, adv-weight=3e-4
hopper-medium-v2: rollout-length=5, adv-weight=3e-4
walker2d-medium-v2: rollout-length=5, adv-weight=0
```

### MOBILE Hyperparameters  
```
hopper-medium-v2: rollout-length=5, penalty-coef=1.5, auto-alpha=False
walker2d-medium-expert-v2: rollout-length=1, penalty-coef=1.5
```

Sources: [run_example/run_rambo.py:22-34](), [run_example/run_mobile.py:23-37]()

## Component Instantiation Flow

### Neural Network Module Creation

All scripts follow a consistent pattern for creating neural network components:

```mermaid
flowchart TD
    subgraph "Actor Network"
        ACTOR_MLP["MLP(input_dim=obs_dim, hidden_dims=args.hidden_dims)"] --> DIST["TanhDiagGaussian"]
        DIST --> ACTOR_PROB["ActorProb(backbone, dist, device)"]
    end
    
    subgraph "Critic Networks"
        CRITIC1_MLP["MLP(input_dim=obs_dim+action_dim, hidden_dims=args.hidden_dims)"] --> CRITIC1_OBJ["Critic(backbone, device)"]
        CRITIC2_MLP["MLP(input_dim=obs_dim+action_dim, hidden_dims=args.hidden_dims)"] --> CRITIC2_OBJ["Critic(backbone, device)"]
    end
    
    subgraph "Model-Based Only"
        DYN_MODEL["EnsembleDynamicsModel(obs_dim, action_dim, ...)"] --> ENS_DYN["EnsembleDynamics(model, optim, scaler, term_fn)"]
    end
```

### Policy Integration

```mermaid
flowchart LR
    subgraph "Model-Free"
        ACTOR_MF["ActorProb"] --> CQL["CQLPolicy"]
        CRITIC1_MF["Critic"] --> CQL
        CRITIC2_MF["Critic"] --> CQL
        CQL --> MF_TRAIN["MFPolicyTrainer"]
    end
    
    subgraph "Model-Based"
        ACTOR_MB["ActorProb"] --> RAMBO["RAMBOPolicy"]
        CRITIC1_MB["Critic"] --> RAMBO
        CRITIC2_MB["Critic"] --> RAMBO
        DYNAMICS_MB["EnsembleDynamics"] --> RAMBO
        RAMBO --> MB_TRAIN["MBPolicyTrainer"]
    end
```

Sources: [run_example/run_cql.py:78-94](), [run_example/run_rambo.py:99-198](), [run_example/run_mobile.py:106-182]()

## Training Execution

### Model-Free Training Flow

For model-free algorithms like CQL, training proceeds directly without dynamics model pre-training:

1. Load D4RL dataset into `ReplayBuffer`
2. Create `CQLPolicy` with actor-critic networks
3. Initialize `MFPolicyTrainer`
4. Execute `policy_trainer.train()`

### Model-Based Training Flow

Model-based algorithms require additional dynamics training steps:

1. Load D4RL dataset into real `ReplayBuffer`
2. Create fake `ReplayBuffer` for synthetic data
3. Train `EnsembleDynamics` model on real data
4. Create model-based policy (e.g., `RAMBOPolicy`)
5. Initialize `MBPolicyTrainer` with rollout settings
6. Execute alternating dynamics updates and policy training

**RAMBO-specific pre-training:**
- Behavioral cloning pre-training: [run_example/run_rambo.py:233]()
- Dynamics model training: [run_example/run_rambo.py:237-243]()

**MOBILE-specific training:**
- Dynamics training with early stopping: [run_example/run_mobile.py:234-239]()

Sources: [run_example/run_cql.py:164-165](), [run_example/run_rambo.py:229-245](), [run_example/run_mobile.py:232-241]()

---

# Page: Hyperparameter Tuning with Ray Tune

# Hyperparameter Tuning with Ray Tune

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tune_example/tune_mopo.py](tune_example/tune_mopo.py)

</details>



This page covers the integration of Ray Tune with OfflineRL-Kit for distributed hyperparameter optimization across all supported algorithms. It explains the setup, configuration, and execution of hyperparameter tuning experiments using the Ray distributed computing framework.

For basic training examples without hyperparameter tuning, see [Running Training Examples](#6.1). For logging and experiment management concepts, see [Logging and Experiment Management](#7.2).

## Overview

OfflineRL-Kit provides built-in support for Ray Tune, enabling scalable hyperparameter search across multiple algorithm implementations. The framework supports grid search, random search, and advanced optimization strategies while managing computational resources efficiently.

Sources: [README.md:158-181](), [tune_example/tune_mopo.py:1-239]()

## Ray Tune Integration Architecture

The following diagram illustrates how Ray Tune integrates with OfflineRL-Kit's training pipeline:

```mermaid
graph TB
    subgraph "Ray Tune Framework"
        INIT["ray.init()"]
        CONFIG["config dictionary"]
        TUNE_RUN["tune.run()"]
        SCHEDULER["Trial Scheduler"]
        REPORTER["tune.report()"]
    end
    
    subgraph "OfflineRL-Kit Components"
        RUN_EXP["run_exp(config)"]
        GET_ARGS["get_args()"]
        POLICY_SETUP["Policy Setup"]
        TRAINER["MBPolicyTrainer / MFPolicyTrainer"]
        LOGGER["Logger"]
    end
    
    subgraph "Search Strategies"
        GRID["tune.grid_search()"]
        RANDOM["tune.choice() / tune.uniform()"]
        BAYESIAN["tune.suggest.*()"]
    end
    
    subgraph "Resources"
        GPU["GPU allocation"]
        CPU["CPU allocation"]
        MEMORY["Memory management"]
    end
    
    INIT --> TUNE_RUN
    CONFIG --> TUNE_RUN
    GRID --> CONFIG
    RANDOM --> CONFIG
    BAYESIAN --> CONFIG
    
    TUNE_RUN --> SCHEDULER
    SCHEDULER --> RUN_EXP
    RUN_EXP --> GET_ARGS
    GET_ARGS --> POLICY_SETUP
    POLICY_SETUP --> TRAINER
    TRAINER --> LOGGER
    TRAINER --> REPORTER
    REPORTER --> SCHEDULER
    
    GPU --> SCHEDULER
    CPU --> SCHEDULER
    MEMORY --> SCHEDULER
```

Sources: [tune_example/tune_mopo.py:222-239](), [README.md:159-180]()

## Core Components and Workflow

### Trial Execution Function

The `run_exp` function serves as the entry point for each hyperparameter trial. It follows this structure:

```mermaid
graph TB
    CONFIG_INPUT["config parameter"]
    MERGE_ARGS["Merge config with default args"]
    ENV_SETUP["Environment & Dataset Setup"]
    MODEL_CREATION["Neural Network Models"]
    POLICY_INIT["Policy Initialization"]
    BUFFER_SETUP["Buffer Configuration"]
    LOGGER_INIT["Logger Setup"]
    TRAINING["Policy Training"]
    RESULTS["tune.report()"]
    
    CONFIG_INPUT --> MERGE_ARGS
    MERGE_ARGS --> ENV_SETUP
    ENV_SETUP --> MODEL_CREATION
    MODEL_CREATION --> POLICY_INIT
    POLICY_INIT --> BUFFER_SETUP
    BUFFER_SETUP --> LOGGER_INIT
    LOGGER_INIT --> TRAINING
    TRAINING --> RESULTS
```

The `run_exp` function implementation handles configuration merging, component initialization, and results reporting back to Ray Tune.

Sources: [tune_example/tune_mopo.py:63-218]()

### Configuration Management

Ray Tune configurations are defined as dictionaries mapping parameter names to search strategies:

| Configuration Type | Ray Tune Function | Usage |
|-------------------|------------------|--------|
| Grid Search | `tune.grid_search(values)` | Exhaustive search over discrete values |
| Random Choice | `tune.choice(values)` | Random selection from discrete options |
| Uniform Sampling | `tune.uniform(low, high)` | Continuous uniform distribution |
| Log Uniform | `tune.loguniform(low, high)` | Log-scale uniform distribution |

The configuration dictionary structure used in trials:

```mermaid
graph LR
    subgraph "Config Dictionary"
        REAL_RATIO["real_ratio"]
        SEED["seed"]
        LEARNING_RATES["learning rates"]
        HIDDEN_DIMS["hidden_dims"]
        OTHER_PARAMS["other hyperparameters"]
    end
    
    subgraph "Search Strategies"
        GRID_SEARCH["tune.grid_search([0.05, 0.5])"]
        SEED_RANGE["tune.grid_search(range(2))"]
        LR_UNIFORM["tune.loguniform(1e-5, 1e-2)"]
    end
    
    REAL_RATIO --> GRID_SEARCH
    SEED --> SEED_RANGE
    LEARNING_RATES --> LR_UNIFORM
```

Sources: [tune_example/tune_mopo.py:226-230](), [README.md:165-169]()

## Resource Management

Ray Tune provides fine-grained control over computational resources allocation per trial:

### Resource Configuration

The `resources_per_trial` parameter in `tune.run()` specifies hardware allocation:

| Resource Type | Configuration | Description |
|--------------|---------------|-------------|
| GPU | `"gpu": 0.5` | Fraction of GPU per trial |
| CPU | `"cpu": 2` | Number of CPU cores |
| Memory | `"memory": 4000000000` | Memory in bytes |
| Custom Resources | `"custom_resource": 1` | User-defined resources |

### Trial Parallelization

```mermaid
graph TB
    subgraph "Ray Cluster"
        HEAD["Head Node"]
        WORKER1["Worker Node 1"]
        WORKER2["Worker Node 2"]
        WORKER3["Worker Node 3"]
    end
    
    subgraph "GPU Resources"
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU4["GPU 4"]
    end
    
    subgraph "Trials"
        TRIAL1["Trial 1: real_ratio=0.05, seed=0"]
        TRIAL2["Trial 2: real_ratio=0.05, seed=1"]
        TRIAL3["Trial 3: real_ratio=0.5, seed=0"]
        TRIAL4["Trial 4: real_ratio=0.5, seed=1"]
    end
    
    HEAD --> WORKER1
    HEAD --> WORKER2
    HEAD --> WORKER3
    
    WORKER1 --> GPU1
    WORKER2 --> GPU2
    WORKER3 --> GPU3
    HEAD --> GPU4
    
    GPU1 --> TRIAL1
    GPU2 --> TRIAL2
    GPU3 --> TRIAL3
    GPU4 --> TRIAL4
```

Sources: [tune_example/tune_mopo.py:236-238](), [README.md:175-178]()

## Implementation Details

### Argument Merging Process

The `run_exp` function merges Ray Tune configurations with default arguments:

1. Load default arguments via `get_args()`
2. Convert to dictionary with `vars(args)`
3. Update with trial-specific config values
4. Convert back to `argparse.Namespace`

This process preserves default values while allowing selective hyperparameter overrides.

Sources: [tune_example/tune_mopo.py:66-71]()

### Logger Integration

Ray Tune experiments integrate with OfflineRL-Kit's logging system:

- **Log Directory Structure**: `make_log_dirs()` creates trial-specific directories
- **Record Parameters**: Only tuned parameters are recorded in directory names
- **Output Configuration**: Standard logging outputs (CSV, TensorBoard, console)

The `record_params` mechanism ensures clean directory naming by filtering out non-essential parameters like random seeds.

Sources: [tune_example/tune_mopo.py:177-196]()

### Results Reporting

Training results are reported back to Ray Tune using `tune.report()`. The `MBPolicyTrainer.train()` and `MFPolicyTrainer.train()` methods return dictionaries containing:

- Final evaluation metrics
- Training statistics
- Convergence information

Sources: [tune_example/tune_mopo.py:217-218]()

## Example Usage Patterns

### Basic Grid Search Setup

The standard pattern for setting up hyperparameter tuning:

1. Initialize Ray with `ray.init()`
2. Load default arguments
3. Define search configuration
4. Execute `tune.run()` with resource specifications

### Advanced Search Strategies

For more sophisticated optimization, Ray Tune supports:

- **Bayesian Optimization**: Using `tune.suggest_bayesopt()`
- **Population-Based Training**: Using `PopulationBasedTraining` scheduler
- **Hyperband**: Using `HyperBandScheduler` for early stopping

Sources: [README.md:158-181](), [tune_example/tune_mopo.py:222-239]()

## File Structure and Dependencies

The Ray Tune integration relies on these key components:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Example Script | `tune_example/tune_mopo.py` | Complete MOPO tuning example |
| Policy Trainers | `offlinerlkit/policy_trainer/` | Training orchestration |
| Logger | `offlinerlkit/utils/logger.py` | Experiment tracking |
| Algorithms | `offlinerlkit/policy/` | Algorithm implementations |

The modular design allows easy adaptation of the tuning framework to any algorithm in OfflineRL-Kit by modifying the `run_exp` function and configuration parameters.

Sources: [tune_example/tune_mopo.py:14-23]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/buffer/buffer.py](offlinerlkit/buffer/buffer.py)
- [offlinerlkit/utils/plotter.py](offlinerlkit/utils/plotter.py)
- [offlinerlkit/utils/termination_fns.py](offlinerlkit/utils/termination_fns.py)
- [run_example/plotter.py](run_example/plotter.py)
- [setup.py](setup.py)

</details>



This document covers the utility components and tools provided by OfflineRL-Kit for visualization, data management, environment handling, and experiment support. These utilities complement the core policy implementations and training infrastructure by providing essential supporting functionality for research and development workflows.

For information about core policy training components, see [Training Infrastructure](#5). For logging and experiment tracking specifically, see [Logging and Experiment Management](#7.2).

## Overview

OfflineRL-Kit provides several categories of utilities that support the offline RL research workflow:

- **Visualization Tools**: Plotting utilities for training curves and result analysis
- **Data Management**: Buffer implementations and dataset handling utilities  
- **Environment Utilities**: Task-specific termination functions and environment helpers
- **Package Dependencies**: Core library dependencies and setup configuration

```mermaid
graph TB
    subgraph "OfflineRL-Kit Utilities"
        subgraph "Visualization & Plotting"
            PLOTTER_RUN["run_example/plotter.py"]
            PLOTTER_UTILS["offlinerlkit/utils/plotter.py"]
            MERGE_CSV["merge_csv()"]
            PLOT_FIGURE["plot_figure()"]
            SMOOTH["smooth()"]
        end
        
        subgraph "Data Management"
            REPLAY_BUFFER["ReplayBuffer"]
            LOAD_DATASET["load_dataset()"]
            NORMALIZE_OBS["normalize_obs()"]
            SAMPLE["sample()"]
        end
        
        subgraph "Environment Utils"
            TERM_FNS["termination_fns.py"]
            GET_TERM_FN["get_termination_fn()"]
            TASK_SPECIFIC["Task-specific functions"]
        end
        
        subgraph "Dependencies"
            SETUP_PY["setup.py"]
            TORCH_DEP["PyTorch"]
            MATPLOTLIB_DEP["matplotlib"]
            PANDAS_DEP["pandas"]
        end
    end
    
    subgraph "Core Training System"
        TRAINERS["Policy Trainers"]
        POLICIES["Policy Implementations"]
        EXPERIMENTS["Experiment Scripts"]
    end
    
    PLOTTER_RUN --> EXPERIMENTS
    PLOTTER_UTILS --> EXPERIMENTS
    REPLAY_BUFFER --> TRAINERS
    TERM_FNS --> POLICIES
    
    MERGE_CSV --> PLOTTER_RUN
    PLOT_FIGURE --> PLOTTER_RUN
    SMOOTH --> PLOTTER_RUN
    
    LOAD_DATASET --> REPLAY_BUFFER
    NORMALIZE_OBS --> REPLAY_BUFFER
    SAMPLE --> REPLAY_BUFFER
    
    GET_TERM_FN --> TERM_FNS
    TASK_SPECIFIC --> TERM_FNS
    
    TORCH_DEP --> SETUP_PY
    MATPLOTLIB_DEP --> SETUP_PY
    PANDAS_DEP --> SETUP_PY
```

Sources: [run_example/plotter.py:1-190](), [offlinerlkit/utils/plotter.py:1-136](), [offlinerlkit/buffer/buffer.py:1-115](), [offlinerlkit/utils/termination_fns.py:1-150](), [setup.py:1-25]()

## Visualization and Plotting

### Plotting Utilities

OfflineRL-Kit provides comprehensive plotting utilities for visualizing training progress and comparing algorithm performance. There are two main plotting modules with similar functionality:

| Component | Location | Purpose |
|-----------|----------|---------|
| `plotter.py` | `run_example/` | Standalone plotting script for experiment results |
| `plotter.py` | `offlinerlkit/utils/` | Utility module version with similar functionality |

#### Core Plotting Functions

The plotting utilities provide several key functions for data processing and visualization:

**Data Merging and Processing**:
- `merge_csv()`: Aggregates multiple CSV files from different experiment runs
- `csv2numpy()`: Converts CSV data to numpy arrays for plotting
- `smooth()`: Applies smoothing to noisy training curves

**Visualization**:
- `plot_figure()`: Creates matplotlib figures with error bars and multiple algorithm comparisons
- Predefined color scheme for consistent visualization across experiments

```mermaid
flowchart TD
    subgraph "Plotting Workflow"
        CSV_FILES["CSV Log Files<br/>policy_training_progress.csv"]
        MERGE_CSV["merge_csv()"]
        MERGED_DATA["Merged Statistics<br/>mean, std"]
        CSV2NUMPY["csv2numpy()"]
        NUMPY_DATA["NumPy Arrays<br/>x, y, error"]
        SMOOTH_FN["smooth()"]
        SMOOTHED["Smoothed Curves"]
        PLOT_FIGURE["plot_figure()"]
        MATPLOTLIB["matplotlib Figure"]
    end
    
    subgraph "Input Parameters"
        QUERY_X["query_x: 'timestep'"]
        QUERY_Y["query_y: 'eval/normalized_episode_reward'"]
        SMOOTH_RADIUS["smooth_radius: 10"]
        COLORS["color_list: COLORS"]
    end
    
    CSV_FILES --> MERGE_CSV
    MERGE_CSV --> MERGED_DATA
    MERGED_DATA --> CSV2NUMPY
    CSV2NUMPY --> NUMPY_DATA
    NUMPY_DATA --> SMOOTH_FN
    SMOOTH_FN --> SMOOTHED
    SMOOTHED --> PLOT_FIGURE
    PLOT_FIGURE --> MATPLOTLIB
    
    QUERY_X --> MERGE_CSV
    QUERY_Y --> MERGE_CSV
    SMOOTH_RADIUS --> SMOOTH_FN
    COLORS --> PLOT_FIGURE
```

Sources: [run_example/plotter.py:26-56](), [run_example/plotter.py:73-108](), [run_example/plotter.py:59-71]()

#### Command Line Interface

The standalone plotter supports extensive command-line configuration:

```bash
python run_example/plotter.py \
    --root-dir log \
    --task walker2d-medium-v2 \
    --algos cql iql edac \
    --query-file policy_training_progress.csv \
    --query-x timestep \
    --query-y eval/normalized_episode_reward \
    --xlabel "Training Steps" \
    --ylabel "Normalized Return" \
    --smooth 10 \
    --output-path results.png \
    --figsize 8 6 \
    --dpi 500
```

Key parameters include:
- `--root-dir`: Base directory containing experiment logs
- `--task`: Environment task name (e.g., `walker2d-medium-v2`)
- `--algos`: List of algorithm names to plot
- `--query-file`: CSV file to read from each experiment directory
- `--query-x/--query-y`: Column names for x and y axes
- `--smooth`: Smoothing radius for curve smoothing

Sources: [run_example/plotter.py:151-190]()

### Color Schemes and Styling

Both plotting utilities use a consistent color scheme for algorithm comparison:

| Color | Hex Code | Usage |
|-------|----------|-------|
| Blue | `#318DE9` | Primary algorithm |
| Orange | `#FF7D00` | Secondary algorithm |
| Red | `#E52B50` | Comparison baseline |
| Purple | `#8D6AB8` / `#7B68EE` | Additional algorithms |
| Green | `#00CD66` | Specialized variants |
| Yellow | `#FFD700` | Supplementary results |

The plotters automatically apply seaborn styling and support both individual plots and batch processing of multiple experiment directories.

Sources: [run_example/plotter.py:14-23](), [offlinerlkit/utils/plotter.py:11-20]()

## Data Management Utilities

### ReplayBuffer Implementation

The `ReplayBuffer` class provides efficient storage and sampling of offline datasets for training:

```mermaid
classDiagram
    class ReplayBuffer {
        -_max_size: int
        -_ptr: int
        -_size: int
        -observations: np.ndarray
        -next_observations: np.ndarray
        -actions: np.ndarray
        -rewards: np.ndarray
        -terminals: np.ndarray
        -device: torch.device
        +add(obs, next_obs, action, reward, terminal)
        +add_batch(obss, next_obss, actions, rewards, terminals)
        +load_dataset(dataset: Dict)
        +normalize_obs(eps: float)
        +sample(batch_size: int)
        +sample_all()
    }
    
    class TrainingDataflow {
        <<interface>>
        +load_d4rl_dataset()
        +preprocess_data()
        +sample_batch()
    }
    
    ReplayBuffer --> TrainingDataflow
```

#### Core Buffer Operations

**Data Loading**:
- `load_dataset()`: Loads complete offline datasets (e.g., from D4RL)
- `add()` / `add_batch()`: Incremental data addition
- Automatic type conversion and validation

**Data Preprocessing**:
- `normalize_obs()`: Standardizes observations with mean/std normalization
- Returns normalization parameters for consistent preprocessing

**Sampling**:
- `sample()`: Random batch sampling for training
- `sample_all()`: Complete dataset retrieval
- Automatic device placement (CPU/GPU)

Sources: [offlinerlkit/buffer/buffer.py:7-115]()

#### Buffer Configuration

The `ReplayBuffer` constructor requires specification of data dimensions and types:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `buffer_size` | `int` | Maximum number of transitions |
| `obs_shape` | `Tuple` | Observation dimensionality |
| `obs_dtype` | `np.dtype` | Observation data type |
| `action_dim` | `int` | Action space dimensionality |
| `action_dtype` | `np.dtype` | Action data type |
| `device` | `str` | Target device for tensors |

The buffer maintains circular storage with automatic pointer management and size tracking.

Sources: [offlinerlkit/buffer/buffer.py:8-32]()

## Environment Utilities

### Termination Functions

The framework provides environment-specific termination functions for accurate episode boundary detection during model-based rollouts:

```mermaid
graph TB
    subgraph "Termination Function System"
        GET_TERM_FN["get_termination_fn(task)"]
        
        subgraph "Locomotion Tasks"
            WALKER2D["termination_fn_walker2d()"]
            HOPPER["termination_fn_hopper()"]
            HALFCHEETAH["termination_fn_halfcheetah()"]
            ANT["termination_fn_ant()"]
            HUMANOID["termination_fn_humanoid()"]
        end
        
        subgraph "Manipulation Tasks"
            PEN["termination_fn_pen()"]
            DOOR["terminaltion_fn_door()"]
        end
        
        subgraph "Navigation Tasks"
            POINT2D["termination_fn_point2denv()"]
            POINT2DWALL["termination_fn_point2dwallenv()"]
        end
        
        subgraph "Control Tasks"
            PENDULUM["termination_fn_pendulum()"]
        end
        
        UNNORM["obs_unnormalization()"]
    end
    
    GET_TERM_FN --> WALKER2D
    GET_TERM_FN --> HOPPER
    GET_TERM_FN --> HALFCHEETAH
    GET_TERM_FN --> ANT
    GET_TERM_FN --> HUMANOID
    GET_TERM_FN --> PEN
    GET_TERM_FN --> DOOR
    GET_TERM_FN --> POINT2D
    GET_TERM_FN --> POINT2DWALL
    GET_TERM_FN --> PENDULUM
    
    UNNORM --> WALKER2D
    UNNORM --> HOPPER
    UNNORM --> HALFCHEETAH
    UNNORM --> ANT
    UNNORM --> HUMANOID
```

Sources: [offlinerlkit/utils/termination_fns.py:123-150]()

#### Task-Specific Termination Logic

Each environment implements custom termination conditions based on physical constraints:

**Locomotion Tasks**:
- **Walker2D**: Height (0.8-2.0), angle (-1.0-1.0), finite observations
- **Hopper**: Height > 0.7, angle < 0.2, finite observations
- **HalfCheetah**: Observation bounds (-100, 100)
- **Ant**: X-position (0.2-1.0), finite observations

**Manipulation Tasks**:
- **Pen**: Object height > 0.075
- **Door**: Never terminates (continuous task)

**Control Tasks**:
- **Pendulum**: Never terminates (continuous control)

Sources: [offlinerlkit/utils/termination_fns.py:63-76](), [offlinerlkit/utils/termination_fns.py:18-30](), [offlinerlkit/utils/termination_fns.py:10-16]()

#### Observation Unnormalization

The `obs_unnormalization()` wrapper enables termination functions to work with normalized observations:

```python
def obs_unnormalization(termination_fn, obs_mean, obs_std):
    def thunk(obs, act, next_obs):
        obs = obs*obs_std + obs_mean
        next_obs = next_obs*obs_std + obs_mean
        return termination_fn(obs, act, next_obs)
    return thunk
```

This allows model-based algorithms to use normalized observations while maintaining correct termination logic.

Sources: [offlinerlkit/utils/termination_fns.py:3-8]()

## Package Dependencies and Setup

### Core Dependencies

OfflineRL-Kit requires several key dependencies for functionality across domains:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Deep Learning** | `torch` | Neural network implementation |
| **Data Processing** | `numpy`, `pandas` | Numerical computation and data handling |
| **Visualization** | `matplotlib` | Plotting and figure generation |
| **Environment** | `gym>=0.15.4,<=0.24.1` | RL environment interface |
| **Logging** | `tensorboard`, `tqdm` | Experiment tracking and progress bars |
| **Optional** | `ray==1.13.0` | Distributed hyperparameter tuning |

### Package Configuration

The setup configuration defines the package structure and metadata:

```python
# Package identification
name='offlinerlkit'
version="0.0.1"
author='Yihao Sun'
maintainer='yihaosun1124'

# Auto-discovery of modules
packages=find_packages()

# Compatibility
platforms=["all"]
```

The package uses `find_packages()` for automatic module discovery, ensuring all utilities and tools are properly included in the installation.

Sources: [setup.py:3-24]()

### Installation and Usage

The utilities can be used directly after package installation:

```bash
# Install OfflineRL-Kit with dependencies
pip install -e .

# Use plotting utilities
python run_example/plotter.py --help

# Import utilities in code
from offlinerlkit.buffer import ReplayBuffer
from offlinerlkit.utils.termination_fns import get_termination_fn
```

All utilities integrate seamlessly with the core training infrastructure and can be used independently for custom research workflows.

Sources: [setup.py:1-25]()

---

# Page: Visualization and Plotting

# Visualization and Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_example/plotter.py](run_example/plotter.py)
- [setup.py](setup.py)

</details>



This document covers the visualization and plotting tools provided by OfflineRL-Kit for analyzing training progress and comparing algorithm performance. The primary tool is the `plotter.py` script which processes CSV log files generated during training and creates publication-ready plots with error bars and smoothing.

For information about the logging system that generates the data files used by these plotting tools, see [Logging and Experiment Management](#7.2).

## Overview

The OfflineRL-Kit plotting system is designed to aggregate training results across multiple runs and generate comparative visualizations. It processes CSV files containing training metrics, merges results from multiple seeds, computes statistics, and creates plots with confidence intervals.

```mermaid
graph TB
    subgraph "Training Phase"
        TRAINER["MFPolicyTrainer/MBPolicyTrainer"]
        LOGGER["Logger"]
        CSV_FILES["policy_training_progress.csv<br/>dynamics_training_progress.csv"]
    end
    
    subgraph "Log Directory Structure"
        ROOT["log/"]
        TASK["task/"]
        ALGO["algorithm/"]
        SEED1["seed_0&timestamp/record/"]
        SEED2["seed_1&timestamp/record/"]
        SEEDN["seed_N&timestamp/record/"]
    end
    
    subgraph "Plotting System"
        PLOTTER["plotter.py"]
        MERGE["merge_csv()"]
        SMOOTH["smooth()"]
        PLOT["plot_figure()"]
        OUTPUT["matplotlib figure"]
    end
    
    TRAINER --> LOGGER
    LOGGER --> CSV_FILES
    CSV_FILES --> SEED1
    CSV_FILES --> SEED2
    CSV_FILES --> SEEDN
    
    ROOT --> TASK
    TASK --> ALGO
    ALGO --> SEED1
    ALGO --> SEED2
    ALGO --> SEEDN
    
    SEED1 --> PLOTTER
    SEED2 --> PLOTTER
    SEEDN --> PLOTTER
    
    PLOTTER --> MERGE
    MERGE --> SMOOTH
    SMOOTH --> PLOT
    PLOT --> OUTPUT
```

Sources: [run_example/plotter.py:1-190](), [README.md:185-200]()

## Core Plotting Components

The plotting system consists of several key functions that handle data processing and visualization:

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "CSV Processing"
        CSV_INPUT["Multiple CSV files<br/>from different seeds"]
        MERGE_FUNC["merge_csv()"]
        MERGED_CSV["Merged CSV with<br/>mean and std columns"]
    end
    
    subgraph "Data Conversion"
        CSV2NUMPY["csv2numpy()"]
        ARRAYS["step, mean, std<br/>numpy arrays"]
    end
    
    subgraph "Data Smoothing"
        SMOOTH_FUNC["smooth()"]
        SMOOTHED["Smoothed curves<br/>with convolution"]
    end
    
    subgraph "Visualization"
        PLOT_FUNC["plot_figure()"]
        MPL_PLOT["Matplotlib figure<br/>with error bands"]
    end
    
    CSV_INPUT --> MERGE_FUNC
    MERGE_FUNC --> MERGED_CSV
    MERGED_CSV --> CSV2NUMPY
    CSV2NUMPY --> ARRAYS
    ARRAYS --> SMOOTH_FUNC
    SMOOTH_FUNC --> SMOOTHED
    SMOOTHED --> PLOT_FUNC
    PLOT_FUNC --> MPL_PLOT
```

Sources: [run_example/plotter.py:26-56](), [run_example/plotter.py:59-64](), [run_example/plotter.py:67-70](), [run_example/plotter.py:73-108]()

### Key Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `merge_csv()` | Aggregates results across multiple seeds | Directory path, query parameters | Merged CSV with statistics |
| `csv2numpy()` | Converts CSV data to numpy arrays | CSV file path | step, mean, std arrays |
| `smooth()` | Applies convolution smoothing to curves | Data array, radius | Smoothed array |
| `plot_figure()` | Creates matplotlib plots with error bands | Results dict, labels, styling | Matplotlib figure |

Sources: [run_example/plotter.py:26-56](), [run_example/plotter.py:59-64](), [run_example/plotter.py:67-70](), [run_example/plotter.py:73-108]()

## Command Line Interface

The plotter supports comprehensive command-line configuration for generating plots:

### Basic Usage

```bash
python run_example/plotter.py --algos "mopo" "cql" --task "hopper-medium-replay-v2"
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--root-dir` | Root directory containing log files | "log" |
| `--task` | Environment task name | "walker2d-medium-v2" |
| `--algos` | List of algorithm names to compare | ["mopo&penalty_coef=0.5&rollout_length=5"] |
| `--query-file` | CSV file to read from | "policy_training_progress.csv" |
| `--query-x` | X-axis column name | "timestep" |
| `--query-y` | Y-axis column name | "eval/normalized_episode_reward" |
| `--smooth` | Smoothing radius for curves | 10 |
| `--figsize` | Figure dimensions (width, height) | (8, 6) |
| `--dpi` | Figure resolution | 500 |
| `--output-path` | Save location for figure | "./1.png" |

Sources: [run_example/plotter.py:151-168](), [README.md:234-237]()

## Plot Styling and Customization

The plotting system provides several customization options for creating publication-ready figures:

### Color Scheme

The default color palette is defined as:
- Blue (`#318DE9`)
- Orange (`#FF7D00`) 
- Red (`#E52B50`)
- Purple (`#8D6AB8`)
- Green (`#00CD66`)
- Yellow (`#FFD700`)

Sources: [run_example/plotter.py:14-23]()

### Styling Features

- **Error bands**: Semi-transparent shaded regions showing standard deviation
- **Smoothing**: Configurable convolution-based curve smoothing
- **Seaborn style**: Clean, scientific plot appearance
- **Legend positioning**: Inside plot or outside for better readability
- **Customizable limits**: X and Y axis range configuration

Sources: [run_example/plotter.py:86-108](), [run_example/plotter.py:134](), [run_example/plotter.py:176]()

## Integration with Logging System

The plotting system integrates seamlessly with the OfflineRL-Kit logging infrastructure:

```mermaid
graph TB
    subgraph "Training Components"
        POLICY["Policy (CQL, RAMBO, etc.)"]
        TRAINER["PolicyTrainer"]
        LOGGER["Logger instance"]
    end
    
    subgraph "Log File Generation"
        LOGKV["logger.logkv()"]
        DUMPKV["logger.dumpkvs()"]
        CSV_OUTPUT["CSV files with metrics"]
    end
    
    subgraph "Directory Structure"
        TASK_DIR["log/task_name/"]
        ALGO_DIR["algorithm_name/"]
        SEED_DIR["seed_X&timestamp/record/"]
        PROGRESS_CSV["policy_training_progress.csv"]
    end
    
    subgraph "Plotting Pipeline"
        SCAN["Scan directory tree"]
        COLLECT["Collect matching CSV files"]
        AGGREGATE["Aggregate across seeds"]
        VISUALIZE["Generate plots"]
    end
    
    POLICY --> TRAINER
    TRAINER --> LOGGER
    LOGGER --> LOGKV
    LOGKV --> DUMPKV
    DUMPKV --> CSV_OUTPUT
    
    CSV_OUTPUT --> TASK_DIR
    TASK_DIR --> ALGO_DIR
    ALGO_DIR --> SEED_DIR
    SEED_DIR --> PROGRESS_CSV
    
    PROGRESS_CSV --> SCAN
    SCAN --> COLLECT
    COLLECT --> AGGREGATE
    AGGREGATE --> VISUALIZE
```

Sources: [run_example/plotter.py:26-56](), [README.md:185-232]()

## Data Processing Details

### CSV Merging Algorithm

The `merge_csv()` function implements a robust algorithm for combining results across multiple experimental runs:

1. **File Discovery**: Recursively searches directory tree for matching CSV files
2. **Data Validation**: Ensures consistent timestep alignment across runs
3. **Statistical Aggregation**: Computes mean and standard deviation for each timestep
4. **Output Generation**: Creates merged CSV with `_mean` and `_std` columns

Sources: [run_example/plotter.py:26-56]()

### Smoothing Implementation

The smoothing function uses convolution with a uniform kernel to reduce noise in training curves while preserving important trends:

```python
# Convolution-based smoothing with configurable radius
convkernel = np.ones(2 * radius + 1)
out = np.convolve(y, convkernel, mode='same') / np.convolve(np.ones_like(y), convkernel, mode='same')
```

Sources: [run_example/plotter.py:67-70]()

---

# Page: Logging and Experiment Management

# Logging and Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



This document covers the logging and experiment management system in OfflineRL-Kit, which provides comprehensive tracking of training progress, hyperparameters, and experimental results. The logging system supports multiple output formats including console output, CSV files, TensorBoard events, and JSON configurations, with a hierarchical directory structure for organizing experiments.

For information about visualization and plotting of logged results, see [Visualization and Plotting](#7.1).

## Overview

The OfflineRL-Kit logging system is designed to capture all aspects of offline reinforcement learning experiments in a structured and accessible manner. The system centers around the `Logger` class, which manages multiple output handlers and maintains a consistent directory structure across experiments.

```mermaid
graph TB
    subgraph "Logging System Architecture"
        MAKE_LOG["make_log_dirs()"] --> LOG_DIRS["Log Directory Structure"]
        LOG_DIRS --> LOGGER["Logger Class"]
        
        subgraph "Output Handlers"
            STDOUT["StdoutHandler<br/>Console Output"]
            CSV["CSVHandler<br/>Metrics Tracking"] 
            TB["TensorBoardHandler<br/>Training Curves"]
            JSON["JSONHandler<br/>Hyperparameters"]
        end
        
        LOGGER --> STDOUT
        LOGGER --> CSV
        LOGGER --> TB
        LOGGER --> JSON
        
        subgraph "Core Methods"
            LOGKV["logkv()<br/>Log Key-Value Pairs"]
            SETTIME["set_timestep()<br/>Set Current Step"]
            DUMP["dumpkvs()<br/>Write to Files"]
            HYPERPARAMS["log_hyperparameters()<br/>Save Config"]
        end
        
        LOGGER --> LOGKV
        LOGGER --> SETTIME
        LOGGER --> DUMP
        LOGGER --> HYPERPARAMS
    end
    
    subgraph "Training Integration"
        TRAINER["PolicyTrainer<br/>(MF/MB)"]
        POLICY["Policy Classes"]
    end
    
    TRAINER --> LOGGER
    POLICY --> LOGGER
```

**Sources:** [README.md:183-232](), [run_example/run_cql.py:142-150]()

## Core Components

### Logger Class

The `Logger` class is the central component that manages all logging operations. It accepts an output configuration dictionary that maps output file names to handler types.

| Handler Type | File Extension | Purpose |
|-------------|---------------|---------|
| `"stdout"` | `.txt` | Console output backup |
| `"csv"` | `.csv` | Training metrics and progress |
| `"tensorboard"` | `.tfevents` | TensorBoard visualization |
| `"json"` | `.json` | Hyperparameter storage |

### Directory Structure

The logging system creates a hierarchical directory structure that organizes experiments by task, algorithm, and seed:

```mermaid
graph TB
    ROOT["log/<br/>Root Directory"] --> TASK["task/<br/>Environment Name"]
    TASK --> ALGO["algo_name/<br/>Algorithm Identifier"]
    ALGO --> SEED["seed_X&timestamp_XXX/<br/>Individual Run"]
    
    SEED --> CHECKPOINT["checkpoint/<br/>Model Checkpoints"]
    SEED --> MODEL["model/<br/>Saved Models"]
    SEED --> RECORD["record/<br/>Log Files"]
    SEED --> RESULT["result/<br/>Final Results"]
    
    RECORD --> TB_DIR["tb/<br/>TensorBoard Events"]
    RECORD --> CONSOLE["consoleout_backup.txt"]
    RECORD --> PROGRESS["policy_training_progress.csv"]
    RECORD --> PARAMS["hyper_param.json"]
    
    subgraph "Model-Based Extensions"
        RECORD --> DYN_PROGRESS["dynamics_training_progress.csv"]
    end
```

**Sources:** [README.md:185-200]()

### Log Directory Creation

The `make_log_dirs` function creates the directory structure and returns paths for use by the Logger:

```mermaid
graph LR
    INPUT["make_log_dirs()"] --> PARAMS["task, algo_name, seed, config"]
    PARAMS --> TIMESTAMP["Generate Timestamp"]
    TIMESTAMP --> CREATE["Create Directory Tree"]
    CREATE --> RETURN["Return Log Paths"]
    
    subgraph "Directory Components"
        TASK_NAME["Task Name"]
        ALGO_NAME["Algorithm Name"] 
        SEED_NUM["Seed Number"]
        TIME_STAMP["Timestamp"]
    end
    
    TASK_NAME --> CREATE
    ALGO_NAME --> CREATE
    SEED_NUM --> CREATE
    TIME_STAMP --> CREATE
```

**Sources:** [run_example/run_cql.py:142](), [README.md:209]()

## Integration with Training Pipeline

The logging system integrates seamlessly with both model-free and model-based policy trainers:

```mermaid
graph TB
    subgraph "Training Pipeline Integration"
        ARGS["Command Line Arguments"] --> LOG_SETUP["Log Setup"]
        
        LOG_SETUP --> MAKE_DIRS["make_log_dirs(task, algo, seed, vars(args))"]
        MAKE_DIRS --> OUTPUT_CONFIG["Output Configuration Dictionary"]
        OUTPUT_CONFIG --> LOGGER_INIT["Logger(log_dirs, output_config)"]
        
        LOGGER_INIT --> LOG_HYPER["logger.log_hyperparameters(vars(args))"]
        
        subgraph "Training Loop"
            TRAINER_INIT["PolicyTrainer Initialization"]
            TRAIN_STEP["Training Step"]
            EVAL_STEP["Evaluation Step"]
            LOG_METRICS["Log Metrics"]
        end
        
        LOGGER_INIT --> TRAINER_INIT
        TRAINER_INIT --> TRAIN_STEP
        TRAIN_STEP --> EVAL_STEP
        EVAL_STEP --> LOG_METRICS
        LOG_METRICS --> TRAIN_STEP
        
        subgraph "Logging Operations"
            LOGKV_CALL["logger.logkv(key, value)"]
            SET_TIMESTEP["logger.set_timestep(step)"]
            DUMP_KVS["logger.dumpkvs()"]
        end
        
        LOG_METRICS --> LOGKV_CALL
        LOGKV_CALL --> SET_TIMESTEP
        SET_TIMESTEP --> DUMP_KVS
    end
```

**Sources:** [run_example/run_cql.py:142-150](), [README.md:201-232]()

## Output Handlers and Formats

### Standard Output Handler
Captures console output and saves it to `consoleout_backup.txt` for later review.

### CSV Handler
Records training metrics in CSV format for easy analysis. Common metrics include:
- `eval/normalized_episode_reward`
- `eval/episode_length`
- `policy/actor_loss`
- `policy/critic_loss`

### TensorBoard Handler
Creates `.tfevents` files in the `tb/` subdirectory for visualization with TensorBoard.

### JSON Handler
Stores hyperparameters and configuration in structured JSON format for reproducibility.

```mermaid
graph LR
    subgraph "Output Handler Flow"
        METRICS["Training Metrics"] --> LOGKV["logger.logkv()"]
        LOGKV --> BUFFER["Internal Buffer"]
        
        TIMESTEP["Current Step"] --> SETTIME["logger.set_timestep()"]
        SETTIME --> BUFFER
        
        BUFFER --> DUMP["logger.dumpkvs()"]
        
        DUMP --> CSV_OUT["CSV Files"]
        DUMP --> TB_OUT["TensorBoard Events"]
        DUMP --> STDOUT_OUT["Console Backup"]
        
        CONFIG["Hyperparameters"] --> JSON_OUT["JSON Files"]
    end
    
    subgraph "File Outputs"
        CSV_OUT --> PROGRESS_CSV["*_training_progress.csv"]
        TB_OUT --> TB_EVENTS["tb/*.tfevents"]
        STDOUT_OUT --> CONSOLE_TXT["consoleout_backup.txt"]
        JSON_OUT --> PARAMS_JSON["hyper_param.json"]
    end
```

**Sources:** [README.md:183-184](), [README.md:211-218](), [README.md:222-232]()

## Usage Example

The typical logging workflow in OfflineRL-Kit follows this pattern:

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant Logger as "Logger Instance"
    participant Handlers as "Output Handlers"
    participant Files as "Log Files"
    
    Script->>Logger: make_log_dirs(task, algo, seed, config)
    Script->>Logger: Logger(log_dirs, output_config)
    Script->>Logger: log_hyperparameters(vars(args))
    Logger->>Files: Write hyper_param.json
    
    loop Training Loop
        Script->>Logger: logkv("metric_name", value)
        Script->>Logger: set_timestep(current_step)
        Script->>Logger: dumpkvs()
        Logger->>Handlers: Process buffered data
        Handlers->>Files: Write to respective files
    end
```

Configuration example from training scripts:

| Output Key | Handler Type | Generated File |
|-----------|-------------|---------------|
| `"consoleout_backup"` | `"stdout"` | `consoleout_backup.txt` |
| `"policy_training_progress"` | `"csv"` | `policy_training_progress.csv` |
| `"dynamics_training_progress"` | `"csv"` | `dynamics_training_progress.csv` |
| `"tb"` | `"tensorboard"` | `tb/*.tfevents.*` |

**Sources:** [run_example/run_cql.py:144-148](), [README.md:211-216]()

## Model-Based Training Extensions

Model-based algorithms require additional logging for dynamics model training progress. The system supports separate CSV handlers for policy and dynamics training:

```mermaid
graph TB
    subgraph "Model-Based Logging"
        MB_TRAINER["MBPolicyTrainer"] --> POLICY_LOG["Policy Training Logs"]
        MB_TRAINER --> DYNAMICS_LOG["Dynamics Training Logs"]
        
        POLICY_LOG --> POLICY_CSV["policy_training_progress.csv"]
        DYNAMICS_LOG --> DYN_CSV["dynamics_training_progress.csv"]
        
        subgraph "Shared Components"
            CONSOLE_LOG["Console Output"]
            TB_LOG["TensorBoard Events"]
            HYPER_LOG["Hyperparameters"]
        end
        
        MB_TRAINER --> CONSOLE_LOG
        MB_TRAINER --> TB_LOG
        MB_TRAINER --> HYPER_LOG
    end
```

**Sources:** [README.md:214-215]()

## Benefits and Features

The logging system provides several key advantages:

1. **Structured Organization**: Hierarchical directory structure enables easy experiment comparison
2. **Multiple Formats**: Different output types serve different analysis needs
3. **Reproducibility**: Complete hyperparameter and configuration tracking
4. **Integration**: Seamless integration with policy trainers and Ray Tune
5. **Scalability**: Supports parallel experiment tracking for hyperparameter tuning

**Sources:** [README.md:16-17](), [README.md:183-184]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)

</details>



This page provides comprehensive API documentation for the OfflineRL-Kit framework, covering all public interfaces, classes, and modules. The API is organized into core policy implementations, neural network modules, training infrastructure, and utilities.

For detailed documentation of specific policy algorithms, see [Policy Implementations](#4). For training and infrastructure components, see [Training Infrastructure](#5). For configuration details and development setup, see [Configuration and Setup](#8.2).

## API Architecture Overview

OfflineRL-Kit follows a modular architecture where policies, neural network modules, and training components are designed as composable building blocks. The API is structured around three main concepts:

- **Policies**: Algorithm implementations that define how agents learn from offline data
- **Modules**: Neural network components (actors, critics, dynamics models) used to build policies  
- **Trainers**: Orchestration classes that manage the training process

## Core API Structure

```mermaid
graph TB
    subgraph "offlinerlkit.policy"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        
        subgraph "Model-Free Policies"
            BCPolicy["BCPolicy"]
            SACPolicy["SACPolicy"] 
            TD3Policy["TD3Policy"]
            CQLPolicy["CQLPolicy"]
            IQLPolicy["IQLPolicy"]
            MCQPolicy["MCQPolicy"]
            TD3BCPolicy["TD3BCPolicy"]
            EDACPolicy["EDACPolicy"]
        end
        
        subgraph "Model-Based Policies"
            MOPOPolicy["MOPOPolicy"]
            MOBILEPolicy["MOBILEPolicy"] 
            RAMBOPolicy["RAMBOPolicy"]
            COMBOPolicy["COMBOPolicy"]
        end
    end
    
    subgraph "offlinerlkit.modules"
        Actor["Actor"]
        ActorProb["ActorProb"]
        Critic["Critic"]
        EnsembleCritic["EnsembleCritic"]
        DiagGaussian["DiagGaussian"]
        TanhDiagGaussian["TanhDiagGaussian"]
        EnsembleDynamicsModel["EnsembleDynamicsModel"]
    end
    
    subgraph "offlinerlkit.policy_trainer"
        MFPolicyTrainer["MFPolicyTrainer"]
        MBPolicyTrainer["MBPolicyTrainer"]
    end
    
    BasePolicy --> BCPolicy
    BasePolicy --> SACPolicy
    BasePolicy --> TD3Policy
    BasePolicy --> CQLPolicy
    BasePolicy --> IQLPolicy
    BasePolicy --> MCQPolicy
    BasePolicy --> TD3BCPolicy
    BasePolicy --> EDACPolicy
    BasePolicy --> MOPOPolicy
    BasePolicy --> MOBILEPolicy
    BasePolicy --> RAMBOPolicy
    BasePolicy --> COMBOPolicy
    
    CQLPolicy --> COMBOPolicy
    
    Actor --> BCPolicy
    ActorProb --> SACPolicy
    ActorProb --> CQLPolicy
    ActorProb --> EDACPolicy
    
    Critic --> SACPolicy
    Critic --> CQLPolicy
    EnsembleCritic --> EDACPolicy
    
    EnsembleDynamicsModel --> MOPOPolicy
    EnsembleDynamicsModel --> MOBILEPolicy
    EnsembleDynamicsModel --> RAMBOPolicy
    EnsembleDynamicsModel --> COMBOPolicy
    
    MFPolicyTrainer --> BCPolicy
    MFPolicyTrainer --> SACPolicy
    MFPolicyTrainer --> CQLPolicy
    MFPolicyTrainer --> EDACPolicy
    
    MBPolicyTrainer --> MOPOPolicy
    MBPolicyTrainer --> MOBILEPolicy
    MBPolicyTrainer --> RAMBOPolicy
    MBPolicyTrainer --> COMBOPolicy
```

Sources: [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/modules/__init__.py:1-16]()

## Policy API Hierarchy

The policy system is built around the `BasePolicy` abstract class, with two main branches for model-free and model-based approaches.

```mermaid
graph TB
    subgraph "Policy Interface Hierarchy"
        BasePolicy["BasePolicy<br/>train(), eval(), select_action(), learn()"]
        
        subgraph "Model-Free Branch"
            BCPolicy_API["BCPolicy<br/>Simple behavioral cloning<br/>select_action(), learn()"]
            SACPolicy_API["SACPolicy<br/>Soft Actor-Critic<br/>actforward(), select_action(), learn()"]
            CQLPolicy_API["CQLPolicy<br/>Conservative Q-Learning<br/>calc_pi_values(), calc_random_values()"]
            EDACPolicy_API["EDACPolicy<br/>Ensemble-Diversified AC<br/>actforward(), _sync_weight()"]
        end
        
        subgraph "Model-Based Branch" 
            MOPOPolicy_API["MOPOPolicy<br/>Model-based optimization<br/>rollout(), dynamics integration"]
            COMBOPolicy_API["COMBOPolicy<br/>Conservative model-based<br/>rollout(), learn() with fake data"]
        end
        
        subgraph "Core Methods"
            TrainEval["train() / eval()<br/>Set training mode"]
            SelectAction["select_action(obs, deterministic)<br/>Action selection interface"]
            Learn["learn(batch)<br/>Update policy from batch"]
        end
    end
    
    BasePolicy --> BCPolicy_API
    BasePolicy --> SACPolicy_API  
    BasePolicy --> CQLPolicy_API
    BasePolicy --> EDACPolicy_API
    BasePolicy --> MOPOPolicy_API
    CQLPolicy_API --> COMBOPolicy_API
    BasePolicy --> MOPOPolicy_API
    
    TrainEval --> BasePolicy
    SelectAction --> BasePolicy
    Learn --> BasePolicy
```

Sources: [offlinerlkit/policy/model_free/bc.py:10-44](), [offlinerlkit/policy/model_based/combo.py:13-241](), [offlinerlkit/policy/model_free/edac.py:10-166]()

## Module API Components

Neural network modules provide the building blocks for constructing policies.

| Module Class | Purpose | Key Methods | Used By |
|--------------|---------|-------------|---------|
| `Actor` | Deterministic policy network | `forward(obs)` | TD3, DDPG variants |
| `ActorProb` | Stochastic policy with distributions | `forward(obs)`, distribution methods | SAC, CQL, model-based policies |
| `Critic` | Single Q-function network | `forward(obs, action)` | Most policies |
| `EnsembleCritic` | Ensemble of Q-functions | `forward(obs, action)` returns `[num_ensemble, batch, 1]` | EDAC |
| `DiagGaussian` | Diagonal Gaussian distribution | `rsample()`, `log_prob()`, `mode()` | Continuous action spaces |
| `TanhDiagGaussian` | Bounded Gaussian via tanh | `rsample()`, `log_prob()`, `mode()` | SAC-style policies |
| `EnsembleDynamicsModel` | Environment dynamics ensemble | `forward(obs, action)`, uncertainty estimation | Model-based methods |

Sources: [offlinerlkit/modules/__init__.py:1-16](), [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Key API Patterns

### Policy Construction Pattern

All policies follow a consistent constructor pattern requiring neural network modules and optimizers:

```python
# Example from BCPolicy
BCPolicy(
    actor: nn.Module,
    actor_optim: torch.optim.Optimizer
)

# Example from EDACPolicy  
EDACPolicy(
    actor: nn.Module,
    critics: nn.ModuleList,
    actor_optim: torch.optim.Optimizer,
    critics_optim: torch.optim.Optimizer,
    # ... algorithm-specific parameters
)
```

### Training Interface Pattern

All policies implement the same training interface:

- `train()` / `eval()`: Set training/evaluation mode
- `select_action(obs, deterministic)`: Action selection for evaluation
- `learn(batch)`: Update policy from data batch, returns loss dictionary

### Model-Based Extensions

Model-based policies extend this pattern with dynamics models and rollout capabilities:

```python
# Example from COMBOPolicy
def rollout(self, init_obss, rollout_length) -> Tuple[Dict, Dict]:
    # Generate synthetic transitions using dynamics model
    # Returns rollout_transitions, info_dict
```

Sources: [offlinerlkit/policy/model_free/bc.py:12-20](), [offlinerlkit/policy/model_free/edac.py:15-27](), [offlinerlkit/policy/model_based/combo.py:67-108]()

## Ensemble Architecture

The framework provides ensemble support for both critics and dynamics models to improve robustness and uncertainty estimation.

```mermaid
graph LR
    subgraph "Ensemble Components"
        EnsembleLinear["EnsembleLinear<br/>Parallel linear layers"]
        EnsembleCritic_Detail["EnsembleCritic<br/>num_ensemble critics<br/>output: [num_ensemble, batch, 1]"]
        EnsembleDynamicsModel_Detail["EnsembleDynamicsModel<br/>Multiple dynamics models<br/>Uncertainty estimation"]
    end
    
    subgraph "Usage in Policies"
        EDAC_Usage["EDACPolicy<br/>Uses ensemble critics<br/>Gradient diversity loss"]
        ModelBased_Usage["Model-Based Policies<br/>Use ensemble dynamics<br/>Uncertainty penalties"]
    end
    
    EnsembleLinear --> EnsembleCritic_Detail
    EnsembleLinear --> EnsembleDynamicsModel_Detail
    
    EnsembleCritic_Detail --> EDAC_Usage
    EnsembleDynamicsModel_Detail --> ModelBased_Usage
```

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44](), [offlinerlkit/policy/model_free/edac.py:52-53]()

## Import Structure

The API follows a hierarchical import structure for easy access to components:

```python
# Main policy imports
from offlinerlkit.policy import (
    BasePolicy, BCPolicy, CQLPolicy, EDACPolicy,
    MOPOPolicy, RAMBOPolicy, COMBOPolicy
)

# Neural network modules
from offlinerlkit.modules import (
    Actor, ActorProb, Critic, EnsembleCritic,
    DiagGaussian, TanhDiagGaussian, EnsembleDynamicsModel
)

# Training infrastructure
from offlinerlkit.policy_trainer import MFPolicyTrainer, MBPolicyTrainer
from offlinerlkit.buffer import ReplayBuffer
```

This organization allows users to import only the components they need while maintaining clear separation between different functional areas.

Sources: [offlinerlkit/policy/__init__.py:20-34](), [offlinerlkit/modules/__init__.py:8-16]()

---

# Page: Core Module APIs

# Core Module APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/dist_module.py](offlinerlkit/modules/dist_module.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)

</details>



This document provides comprehensive API reference for the core neural network modules and distribution components in OfflineRL-Kit. These modules form the building blocks for all policy implementations, providing standardized interfaces for actors, critics, dynamics models, and probability distributions.

For information about policy implementations that use these modules, see [Policy Implementations](#4). For training infrastructure that orchestrates these components, see [Training Infrastructure](#5).

## Module Architecture Overview

The core modules in OfflineRL-Kit are organized into several categories that work together to enable offline reinforcement learning algorithms. The following diagram shows the relationship between the main module categories and their corresponding code entities:

**Core Module Dependencies and Relationships**
```mermaid
graph TD
    subgraph "Distribution Modules (dist_module.py)"
        NormalWrapper["NormalWrapper"]
        TanhNormalWrapper["TanhNormalWrapper"]
        DiagGaussian["DiagGaussian"]
        TanhDiagGaussian["TanhDiagGaussian"]
    end
    
    subgraph "Actor Modules (actor_module.py)"
        Actor["Actor"]
        ActorProb["ActorProb"]
    end
    
    subgraph "Critic Modules"
        Critic["Critic (critic_module.py)"]
        EnsembleCritic["EnsembleCritic (ensemble_critic_module.py)"]
    end
    
    subgraph "Dynamics Modules (dynamics_module.py)"
        EnsembleDynamicsModel["EnsembleDynamicsModel"]
    end
    
    subgraph "Policy Implementations"
        BasePolicy["BasePolicy (base.py)"]
        EDACPolicy["EDACPolicy (edac.py)"]
        SACPolicy["SACPolicy (sac.py)"]
        ModelBasedPolicies["Model-Based Policies"]
    end
    
    NormalWrapper --> DiagGaussian
    TanhNormalWrapper --> TanhDiagGaussian
    DiagGaussian --> ActorProb
    TanhDiagGaussian --> ActorProb
    
    ActorProb --> EDACPolicy
    Actor --> EDACPolicy
    EnsembleCritic --> EDACPolicy
    Critic --> SACPolicy
    
    EnsembleDynamicsModel --> ModelBasedPolicies
    
    BasePolicy --> EDACPolicy
    BasePolicy --> SACPolicy
    BasePolicy --> ModelBasedPolicies
```

Sources: [offlinerlkit/modules/__init__.py:1-16](), [offlinerlkit/modules/dist_module.py:1-114](), [offlinerlkit/modules/ensemble_critic_module.py:1-44]()

## Distribution Modules

The distribution modules provide probabilistic building blocks for stochastic policies. These modules wrap PyTorch distributions with additional functionality needed for continuous control tasks.

**Distribution Module Class Hierarchy**
```mermaid
graph TD
    TorchNormal["torch.distributions.Normal"]
    
    subgraph "OfflineRL-Kit Wrappers"
        NormalWrapper["NormalWrapper"]
        TanhNormalWrapper["TanhNormalWrapper"]
    end
    
    subgraph "Distribution Layers"
        DiagGaussian["DiagGaussian"]
        TanhDiagGaussian["TanhDiagGaussian"]
    end
    
    TorchNormal --> NormalWrapper
    TorchNormal --> TanhNormalWrapper
    
    NormalWrapper --> DiagGaussian
    TanhNormalWrapper --> TanhDiagGaussian
    
    DiagGaussian --> TanhDiagGaussian
```

Sources: [offlinerlkit/modules/dist_module.py:6-114]()

### NormalWrapper

Extends `torch.distributions.Normal` with additional methods required for policy training:

| Method | Returns | Description |
|--------|---------|-------------|
| `log_prob(actions)` | `torch.Tensor` | Log probability summed over action dimensions |
| `entropy()` | `torch.Tensor` | Entropy summed over action dimensions |  
| `mode()` | `torch.Tensor` | Deterministic action (mean of distribution) |

Sources: [offlinerlkit/modules/dist_module.py:6-15]()

### TanhNormalWrapper

Extends `torch.distributions.Normal` for bounded action spaces using tanh squashing:

| Method | Returns | Description |
|--------|---------|-------------|
| `__init__(loc, scale, max_action)` | - | Initialize with location, scale, and maximum action bound |
| `log_prob(action, raw_action=None)` | `torch.Tensor` | Log probability with Jacobian correction for tanh transform |
| `mode()` | `Tuple[torch.Tensor, torch.Tensor]` | Returns `(squashed_action, raw_action)` |
| `rsample()` | `Tuple[torch.Tensor, torch.Tensor]` | Reparameterized sampling returning both forms |
| `arctanh(x)` | `torch.Tensor` | Numerically stable inverse hyperbolic tangent |

Sources: [offlinerlkit/modules/dist_module.py:17-45]()

### DiagGaussian

Neural network module that outputs a diagonal Gaussian distribution:

**Constructor Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `latent_dim` | `int` | - | Input feature dimension |
| `output_dim` | `int` | - | Action dimension |
| `unbounded` | `bool` | `False` | Whether to apply tanh to mean |
| `conditioned_sigma` | `bool` | `False` | Whether sigma depends on input |
| `max_mu` | `float` | `1.0` | Maximum value for mean after tanh |
| `sigma_min` | `float` | `-5.0` | Minimum log standard deviation |
| `sigma_max` | `float` | `2.0` | Maximum log standard deviation |

**Methods:**
- `forward(logits)` → `NormalWrapper`: Returns distribution given input features

Sources: [offlinerlkit/modules/dist_module.py:47-81]()

### TanhDiagGaussian

Extends `DiagGaussian` to produce tanh-squashed distributions for bounded action spaces:

- Inherits all parameters from `DiagGaussian`
- `forward(logits)` → `TanhNormalWrapper`: Returns tanh-wrapped distribution

Sources: [offlinerlkit/modules/dist_module.py:83-114]()

## Ensemble Critic Module

The `EnsembleCritic` class implements an ensemble of Q-function networks, commonly used in model-free algorithms like EDAC for uncertainty estimation and overestimation bias reduction.

**EnsembleCritic API**
```mermaid
graph LR
    Input["obs + actions"] --> EnsembleLinear1["EnsembleLinear Layer 1"]
    EnsembleLinear1 --> Activation1["Activation (ReLU)"]
    Activation1 --> EnsembleLinear2["EnsembleLinear Layer 2"]
    EnsembleLinear2 --> Activation2["Activation (ReLU)"]
    Activation2 --> EnsembleLinearN["EnsembleLinear Layer N"]
    EnsembleLinearN --> Output["Q-values [num_ensemble, batch_size, 1]"]
```

**Constructor Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `obs_dim` | `int` | - | Observation space dimension |
| `action_dim` | `int` | - | Action space dimension |
| `hidden_dims` | `Union[List[int], Tuple[int]]` | - | Hidden layer dimensions |
| `activation` | `nn.Module` | `nn.ReLU` | Activation function class |
| `num_ensemble` | `int` | `10` | Number of ensemble members |
| `device` | `str` | `"cpu"` | Device for computation |

**Methods:**
- `forward(obs, actions=None)` → `torch.Tensor`: Returns Q-values with shape `[num_ensemble, batch_size, 1]`

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Module Integration in Policies

The following diagram shows how these core modules integrate within a typical policy implementation, using EDAC as an example:

**EDAC Policy Module Integration**
```mermaid
graph TD
    subgraph "EDACPolicy Class Structure"
        Actor["self.actor: ActorProb"]
        Critics["self.critics: EnsembleCritic"]
        CriticsOld["self.critics_old: EnsembleCritic"]
        
        subgraph "Training Methods"
            ActForward["actforward()"]
            SelectAction["select_action()"]
            Learn["learn()"]
        end
        
        subgraph "Optimizers"
            ActorOptim["self.actor_optim"]
            CriticsOptim["self.critics_optim"]
        end
    end
    
    subgraph "Forward Pass Flow"
        Obs1["observations"] --> Actor
        Actor --> Dist["TanhDiagGaussian"]
        Dist --> Actions["actions, log_probs"]
        
        Obs2["observations"] --> Critics
        Actions --> Critics
        Critics --> QValues["Q-values [num_ensemble, batch_size, 1]"]
    end
    
    ActForward --> Actor
    SelectAction --> ActForward
    Learn --> ActForward
    Learn --> Critics
    
    ActorOptim --> Actor
    CriticsOptim --> Critics
```

Sources: [offlinerlkit/policy/model_free/edac.py:10-170]()

## Core Module Exports

The main module exports are defined in the package's `__init__.py`:

| Class | Module File | Purpose |
|-------|-------------|---------|
| `Actor` | `actor_module.py` | Deterministic policy networks |
| `ActorProb` | `actor_module.py` | Stochastic policy networks |
| `Critic` | `critic_module.py` | Single Q-function networks |
| `EnsembleCritic` | `ensemble_critic_module.py` | Ensemble Q-function networks |
| `DiagGaussian` | `dist_module.py` | Diagonal Gaussian distribution layer (unbounded) |
| `TanhDiagGaussian` | `dist_module.py` | Diagonal Gaussian distribution layer (bounded) |
| `EnsembleDynamicsModel` | `dynamics_module.py` | Ensemble dynamics models for model-based methods |

Sources: [offlinerlkit/modules/__init__.py:8-16]()

## Usage Patterns

### Typical Actor Network Construction
```python
# Example from policy implementations
actor = ActorProb(
    obs_dim=state_dim,
    action_dim=action_dim,
    hidden_dims=[256, 256],
    action_range=max_action,
    device=device
)
```

### Typical Critic Ensemble Construction  
```python
# Example from EDAC policy
critics = EnsembleCritic(
    obs_dim=state_dim,
    action_dim=action_dim,
    hidden_dims=[256, 256],
    num_ensemble=10,
    device=device
)
```

### Distribution Usage in Policies
The distribution modules are typically used within actor networks to sample actions and compute log probabilities, as shown in the `actforward` method pattern used across policies.

Sources: [offlinerlkit/policy/model_free/edac.py:66-77]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This document covers the repository structure, configuration files, installation procedures, and development environment setup for OfflineRL-Kit. It provides the technical foundation needed to understand how the codebase is organized and how to properly configure a development or deployment environment.

For information about using specific algorithms, see [Policy Implementations](#4). For training infrastructure details, see [Training Infrastructure](#5). For practical usage examples, see [Examples and Tutorials](#6).

## Repository Structure Overview

OfflineRL-Kit follows a modular architecture with clear separation between core library components, example scripts, and utility tools.

### Directory Organization

```mermaid
graph TB
    subgraph "OfflineRL-Kit Repository"
        ROOT["Root Directory"]
        
        subgraph "Core Library"
            CORE["offlinerlkit/"]
            POLICY_DIR["offlinerlkit/policy/"]
            MODULES_DIR["offlinerlkit/modules/"]
            UTILS_DIR["offlinerlkit/utils/"]
            TRAINER_DIR["offlinerlkit/policy_trainer/"]
            BUFFER_DIR["offlinerlkit/buffer/"]
        end
        
        subgraph "Example Scripts"
            RUN_DIR["run_example/"]
            RUN_CQL["run_example/run_cql.py"]
            RUN_RAMBO["run_example/run_rambo.py"]
            RUN_MOBILE["run_example/run_mobile.py"]
            PLOTTER["run_example/plotter.py"]
        end
        
        subgraph "Hyperparameter Tuning"
            TUNE_DIR["tune_example/"]
            TUNE_MOPO["tune_example/tune_mopo.py"]
        end
        
        subgraph "Configuration Files"
            SETUP["setup.py"]
            README["README.md"]
            LICENSE_FILE["LICENSE"]
            GITIGNORE[".gitignore"]
        end
        
        subgraph "Generated/Runtime Directories"
            LOG_DIR["log/"]
            BUILD_DIR["build/"]
            DIST_DIR["dist/"]
            EGG_INFO["*.egg-info/"]
        end
    end
    
    ROOT --> CORE
    ROOT --> RUN_DIR
    ROOT --> TUNE_DIR
    ROOT --> SETUP
    ROOT --> README
    ROOT --> LICENSE_FILE
    ROOT --> GITIGNORE
    
    CORE --> POLICY_DIR
    CORE --> MODULES_DIR
    CORE --> UTILS_DIR
    CORE --> TRAINER_DIR
    CORE --> BUFFER_DIR
    
    RUN_DIR --> RUN_CQL
    RUN_DIR --> RUN_RAMBO
    RUN_DIR --> RUN_MOBILE
    RUN_DIR --> PLOTTER
    
    TUNE_DIR --> TUNE_MOPO
    
    style CORE fill:#e1f5fe
    style RUN_DIR fill:#f3e5f5
    style TUNE_DIR fill:#e8f5e8
    style LOG_DIR fill:#fff3e0
```

**Sources:** [README.md:186-200](), [.gitignore:1-10]()

### Core Library Components

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `offlinerlkit/policy/` | Algorithm implementations | `CQLPolicy`, `RAMBOPolicy`, `MOBILEPolicy`, `MOPOPolicy` |
| `offlinerlkit/modules/` | Neural network building blocks | `ActorProb`, `Critic`, `EnsembleDynamics` |
| `offlinerlkit/utils/` | Utility functions | `Logger`, `make_log_dirs`, data processing |
| `offlinerlkit/policy_trainer/` | Training orchestration | `MFPolicyTrainer`, `MBPolicyTrainer` |
| `offlinerlkit/buffer/` | Data management | `ReplayBuffer`, dataset loading |

**Sources:** [README.md:67-156]()

## Installation and Dependencies

OfflineRL-Kit has a multi-step installation process that requires external dependencies before installing the core library.

### Installation Flow

```mermaid
graph LR
    subgraph "Prerequisites"
        MUJOCO["MuJoCo Engine<br/>Physics Simulator"]
        MUJOCO_PY["mujoco-py<br/>Python Bindings"]
    end
    
    subgraph "Dataset Library"
        D4RL["D4RL<br/>Offline RL Datasets"]
        D4RL_INSTALL["git clone + pip install"]
    end
    
    subgraph "OfflineRL-Kit"
        REPO["OfflineRL-Kit Repository"]
        SETUP_PY["setup.py"]
        INSTALL["python setup.py install"]
    end
    
    MUJOCO --> MUJOCO_PY
    MUJOCO_PY --> D4RL_INSTALL
    D4RL_INSTALL --> D4RL
    D4RL --> REPO
    REPO --> SETUP_PY
    SETUP_PY --> INSTALL
    
    style MUJOCO fill:#ffebee
    style D4RL fill:#e8f5e8
    style SETUP_PY fill:#e1f5fe
```

**Sources:** [README.md:48-63]()

### Installation Commands

The installation process follows this sequence:

1. **MuJoCo Setup**: Download and install MuJoCo engine from the official website, then install Python bindings
2. **D4RL Installation**:
   ```bash
   git clone https://github.com/Farama-Foundation/d4rl.git
   cd d4rl
   pip install -e .
   ```
3. **OfflineRL-Kit Installation**:
   ```bash
   git clone https://github.com/yihaosun1124/OfflineRL-Kit.git
   cd OfflineRL-Kit
   python setup.py install
   ```

**Sources:** [README.md:49-63]()

## Configuration Files and Build System

### Package Configuration

The repository uses `setup.py` for package configuration and installation. While the specific contents aren't visible in the provided files, the installation command [README.md:62]() indicates standard Python packaging.

### Version Control Configuration

The `.gitignore` file defines build artifacts and development files that should be excluded from version control:

| Pattern | Purpose |
|---------|---------|
| `**/__pycache__` | Python bytecode cache |
| `**/log` | Training logs and results |
| `**/build`, `**/dist` | Package build artifacts |
| `**/*.egg-info` | Python package metadata |
| `.idea/`, `**/.vscode` | IDE configuration files |

**Sources:** [.gitignore:1-10]()

### Logging Directory Structure

OfflineRL-Kit implements a hierarchical logging system that organizes experimental results:

```mermaid
graph TB
    subgraph "Log Directory Structure"
        LOG_ROOT["log/ (root)"]
        TASK_DIR["task_name/"]
        ALGO_DIR["algorithm_name/"]
        SEED_DIR["seed_X&timestamp_Y/"]
        
        subgraph "Experiment Artifacts"
            CHECKPOINT["checkpoint/"]
            MODEL["model/"]
            RECORD["record/"]
            RESULT["result/"]
        end
        
        subgraph "Record Contents"
            TB_DIR["record/tb/"]
            CONSOLE["record/consoleout_backup.txt"]
            PROGRESS["record/policy_training_progress.csv"]
            HYPERPARAMS["record/hyper_param.json"]
        end
    end
    
    LOG_ROOT --> TASK_DIR
    TASK_DIR --> ALGO_DIR
    ALGO_DIR --> SEED_DIR
    SEED_DIR --> CHECKPOINT
    SEED_DIR --> MODEL
    SEED_DIR --> RECORD
    SEED_DIR --> RESULT
    
    RECORD --> TB_DIR
    RECORD --> CONSOLE
    RECORD --> PROGRESS
    RECORD --> HYPERPARAMS
    
    style LOG_ROOT fill:#fff3e0
    style RECORD fill:#e8f5e8
```

**Sources:** [README.md:186-200]()

## Development Environment Setup

### Logger Configuration

The logger system requires specific configuration for different output formats:

```python
# Example logger configuration from training scripts
output_config = {
    "consoleout_backup": "stdout",
    "policy_training_progress": "csv", 
    "dynamics_training_progress": "csv",
    "tb": "tensorboard"
}
```

This configuration creates multiple output streams:
- Console output backup to text files
- Training progress tracking in CSV format  
- TensorBoard integration for visualization
- Hyperparameter logging in JSON format

**Sources:** [README.md:210-216]()

### Ray Tune Integration

For hyperparameter tuning, the framework integrates with Ray Tune:

```python
# Example Ray configuration
config = {}
config["real_ratio"] = tune.grid_search([0.05, 0.5])
config["seed"] = tune.grid_search(list(range(2)))

analysis = tune.run(
    run_exp,
    name="tune_mopo", 
    config=config,
    resources_per_trial={"gpu": 0.5}
)
```

**Sources:** [README.md:160-179]()

### Environment Dependencies

The framework requires specific external libraries:

| Dependency | Purpose | Installation Method |
|------------|---------|-------------------|
| MuJoCo | Physics simulation engine | Manual download + installation |
| mujoco-py | Python bindings for MuJoCo | `pip install` (version-dependent) |
| D4RL | Offline RL datasets | Git clone + pip install |
| Ray | Distributed hyperparameter tuning | Standard pip dependency |
| PyTorch | Deep learning framework | Standard pip dependency |

**Sources:** [README.md:49-55]()

## Build and Runtime Artifacts

### Generated Directories

During development and runtime, several directories are automatically created:

- `log/`: Contains experimental results and training logs [README.md:186]()
- `build/`: Package build artifacts (excluded from git) [.gitignore:5]()
- `dist/`: Distribution packages (excluded from git) [.gitignore:6]()  
- `*.egg-info/`: Python package metadata (excluded from git) [.gitignore:7]()

### License and Legal

The repository is distributed under the MIT License, providing permissive usage rights for research and commercial applications.

**Sources:** [LICENSE:1-22]()