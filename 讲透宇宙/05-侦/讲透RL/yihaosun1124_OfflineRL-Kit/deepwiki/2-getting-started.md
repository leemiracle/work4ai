<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 2 Getting Started · fetched 2026-11-13 -->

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

