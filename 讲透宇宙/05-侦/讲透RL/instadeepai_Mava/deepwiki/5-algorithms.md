<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 5 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/q_learning/rec_iql.yaml](mava/configs/system/q_learning/rec_iql.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the multi-agent reinforcement learning (MARL) algorithms implemented in Mava. These algorithms enable training of cooperative multi-agent systems using JAX-based implementations. For information about environment integration, see [Environments](#4), and for distribution architectures, see [Distribution Architectures](#3.2).

## Algorithm Overview

Mava implements multiple state-of-the-art MARL algorithms following different learning paradigms:

1. **Independent Learning (IL)**: Agents learn individually without explicit coordination
2. **Centralized Training with Decentralized Execution (CTDE)**: Agents train with access to global information but act based only on local observations
3. **Heterogeneous Agent Learning**: Different types of agents with specialized policies

Each algorithm comes in various implementations based on:
- **Neural Network Type**: Feedforward (FF) or Recurrent (REC)
- **Distribution Architecture**: Anakin (for JAX environments) or Sebulba (for non-JAX environments)
- **Action Space**: Discrete or continuous

```mermaid
graph TD
    subgraph "Algorithm Families"
        direction LR
        MARL["Multi-Agent RL Algorithms"]
        PPO["Proximal Policy Optimization"]
        QL["Q-Learning"]
        SAC["Soft Actor-Critic"]
        MAT["Multi-Agent Transformer"]
        SABLE["State Attention By Local Embedding"]
    end
    
    MARL --> PPO & QL & SAC & MAT & SABLE
    
    subgraph "Learning Paradigms"
        IL["Independent Learning"]
        CTDE["Centralized Training\nDecentralized Execution"]
    end
    
    PPO --> IPPO["Independent PPO"] & MAPPO["Multi-Agent PPO"]
    QL --> IQL["Independent Q-Learning"] & QMIX["QMIX"]
    SAC --> ISAC["Independent SAC"] & MASAC["Multi-Agent SAC"] & HASAC["Hierarchical SAC"]
    MAT --> MAT_IMPL["MAT Implementation"]
    SABLE --> SABLE_IMPL["SABLE Implementation"]
    
    IPPO & IQL & ISAC --> IL
    MAPPO & QMIX & MASAC & HASAC & MAT_IMPL & SABLE_IMPL --> CTDE
    
    subgraph "Network Types"
        FF["Feedforward Networks"]
        REC["Recurrent Networks"]
    end
    
    IPPO & MAPPO --> FF_IPPO["FF-IPPO"] & REC_IPPO["REC-IPPO"]
    IPPO & MAPPO --> FF_MAPPO["FF-MAPPO"] & REC_MAPPO["REC-MAPPO"]
    IQL & QMIX --> REC_IQL["REC-IQL"] & REC_QMIX["REC-QMIX"]
    ISAC & MASAC & HASAC --> FF_ISAC["FF-ISAC"] & FF_MASAC["FF-MASAC"] & FF_HASAC["FF-HASAC"]
    SABLE_IMPL --> FF_SABLE["FF-SABLE"] & REC_SABLE["REC-SABLE"]
```

Sources: [README.md:86-103](), [mava/systems/q_learning/anakin/rec_qmix.py](), [mava/systems/sable/anakin/ff_sable.py](), [mava/systems/sable/anakin/rec_sable.py]()

## Algorithm Families

### Policy Gradient Algorithms

#### PPO (Proximal Policy Optimization)

PPO is an on-policy algorithm that uses clipped surrogate objectives to ensure stable policy updates. Mava implements:

- **FF-IPPO**: Feedforward network-based Independent PPO where agents learn separately
- **FF-MAPPO**: Feedforward network-based Multi-Agent PPO with centralized critics
- **REC-IPPO**: Recurrent network-based Independent PPO for partially observable environments
- **REC-MAPPO**: Recurrent network-based Multi-Agent PPO for partially observable environments

The core PPO update uses the clipped surrogate objective:

```mermaid
graph TB
    subgraph "PPO System Implementation"
        direction LR
        PPOInit["init()\nInitialize networks, optimizer, environment"]
        GetLearnerFn["get_learner_fn()\nCreate learning function"]
        LearnerSetup["learner_setup()\nSet up learning components"]
        RunExp["run_experiment()\nRun training loop"]
        
        subgraph "Learning Process"
            EnvStep["_env_step()\nCollect trajectories"]
            CalcGAE["calculate_gae()\nCompute advantages"]
            UpdateEpoch["_update_epoch()\nPerform PPO updates"]
            UpdateMinibatch["_update_minibatch()\nUpdate on minibatches"]
        end
        
        PPOInit --> GetLearnerFn
        GetLearnerFn --> LearnerSetup
        LearnerSetup --> RunExp
        
        RunExp --> EnvStep
        EnvStep --> CalcGAE
        CalcGAE --> UpdateEpoch
        UpdateEpoch --> UpdateMinibatch
    end
```

The key components in PPO implementations include:
- Actor network for policy representation
- Critic network for value estimation
- Advantage calculation using Generalized Advantage Estimation (GAE)
- Clipped surrogate objective for policy updates
- Value function clipping for critic updates

Sources: [mava/systems/ppo/anakin/ff_ippo.py](), [mava/systems/ppo/anakin/ff_mappo.py](), [mava/systems/ppo/anakin/rec_ippo.py](), [mava/systems/ppo/anakin/rec_mappo.py]()

### Value-Based Algorithms

#### Q-Learning

Mava implements two Q-learning variants:

- **REC-IQL**: Recurrent Independent Q-Learning where each agent learns its own Q-function independently
- **REC-QMIX**: Recurrent QMIX that uses a mixing network to combine per-agent Q-values while maintaining monotonicity

```mermaid
graph TD
    subgraph "Q-Learning Architecture"
        direction LR
        
        subgraph "REC-IQL"
            IQLNet["RecQNetwork\nIndependent Q-Values"]
            IQLTarget["Target Q-Network"]
            IQLBuffer["Experience Buffer"]
            IQLLoss["TD Loss"]
        end
        
        subgraph "REC-QMIX"
            QMIXNet["RecQNetwork\nPer-agent Q-Values"]
            QMIXTarget["Target Q-Network"]
            MixerNet["QMixingNetwork\nCombines Q-values"]
            MixerTarget["Target Mixer Network"]
            QMIXBuffer["Experience Buffer"]
            QMIXLoss["TD Loss"]
        end
        
        IQLNet --> IQLTarget
        IQLNet --> IQLLoss
        IQLTarget --> IQLLoss
        IQLBuffer --> IQLLoss
        
        QMIXNet --> QMIXTarget
        QMIXNet --> MixerNet
        QMIXTarget --> MixerTarget
        MixerNet --> QMIXLoss
        MixerTarget --> QMIXLoss
        QMIXBuffer --> QMIXLoss
    end
```

Key components in Q-learning implementations:
- Recurrent Q-networks for temporal dependencies
- Experience replay with trajectory sampling
- Target networks for stable learning
- Double Q-learning to reduce overestimation bias
- Monotonic mixing network in QMIX to ensure consistency between joint and local values

Sources: [mava/systems/q_learning/anakin/rec_iql.py](), [mava/systems/q_learning/anakin/rec_qmix.py](), [mava/systems/q_learning/types.py]()

### Actor-Critic Algorithms

#### SAC (Soft Actor-Critic)

Mava implements three SAC variants:

- **FF-ISAC**: Feedforward Independent SAC where each agent learns independently
- **FF-MASAC**: Feedforward Multi-Agent SAC with centralized critics
- **FF-HASAC**: Feedforward Hierarchical SAC with centralized training

```mermaid
graph TD
    subgraph "SAC System Architecture"
        direction LR
        
        subgraph "Components"
            Actor["Actor Network\nPolicy Distribution"]
            QNet1["Q-Network 1"]
            QNet2["Q-Network 2"]
            TargetQ1["Target Q-Network 1"]
            TargetQ2["Target Q-Network 2"]
            EntCoef["Entropy Coefficient α"]
        end
        
        subgraph "Learning Process"
            Sample["Sample from Buffer"]
            CalcLoss["Calculate Losses"]
            UpdateActor["Update Actor"]
            UpdateCritic["Update Critics"]
            UpdateAlpha["Update Entropy Coefficient"]
            UpdateTargets["Update Target Networks"]
        end
        
        Sample --> CalcLoss
        CalcLoss --> UpdateActor & UpdateCritic & UpdateAlpha
        UpdateActor & UpdateCritic --> UpdateTargets
        
        Actor --> CalcLoss
        QNet1 & QNet2 --> CalcLoss
        TargetQ1 & TargetQ2 --> CalcLoss
        EntCoef --> CalcLoss
    end
```

Key features of SAC implementations:
- Maximum entropy reinforcement learning framework
- Twin critics to mitigate overestimation bias
- Automatic entropy coefficient tuning
- Reparameterization trick for gradient propagation through stochastic actions
- Off-policy learning with experience replay

Sources: [mava/systems/sac/anakin/ff_isac.py](), [mava/systems/sac/anakin/ff_masac.py](), [mava/systems/sac/anakin/ff_hasac.py]()

### Transformer-Based Algorithms

#### MAT (Multi-Agent Transformer)

MAT uses transformer architectures to model agent interactions through self-attention mechanisms. Mava's implementation uses the Anakin architecture for JAX environments.

### Memory-Based Algorithms

#### SABLE (State Attention By Local Embedding)

SABLE is a memory-based algorithm that leverages retention networks for improved long-term dependencies. Mava implements two variants:

- **FF-SABLE**: Feedforward SABLE that processes observations in parallel
- **REC-SABLE**: Recurrent SABLE that maintains memory over time

```mermaid
graph TD
    subgraph "SABLE Architecture"
        direction LR
        
        subgraph "Components"
            Network["SableNetwork"]
            Encoder["Input Encoder"]
            Memory["Memory Module\nRetention Mechanism"]
            PolicyHead["Policy Head"]
            ValueHead["Value Head"]
        end
        
        subgraph "Training Loop"
            Rollout["Collect Trajectories"]
            ComputeAdvantages["Compute GAE"]
            UpdatePPO["PPO-style Updates"]
        end
        
        Encoder --> Memory
        Memory --> PolicyHead & ValueHead
        
        Rollout --> ComputeAdvantages
        ComputeAdvantages --> UpdatePPO
    end
```

Key features of SABLE:
- Retention-based memory mechanism for long-term dependencies
- Attention mechanisms for agent interaction modeling
- PPO-style policy updates
- Support for both feedforward and recurrent processing

Sources: [mava/systems/sable/anakin/ff_sable.py](), [mava/systems/sable/anakin/rec_sable.py](), [mava/configs/system/sable/ff_sable.yaml](), [mava/configs/system/sable/rec_sable.yaml]()

## Implementation Structure

The algorithm implementations are structured to separate the learning logic from the environment interaction:

```mermaid
graph TD
    subgraph "Algorithm Implementation Structure"
        direction LR
        
        Init["init()\nInitialize components"]
        MakeFns["make_update_fns()\nCreate update functions"]
        RunExp["run_experiment()\nTraining loop"]
        
        subgraph "Update Functions"
            ActionFn["Action Selection"]
            EnvStep["Environment Step"]
            UpdateFn["Parameter Update"]
            TrainFn["Training Step"]
        end
        
        subgraph "Components"
            Networks["Networks"]
            Optimizers["Optimizers"]
            Buffer["Experience Buffer"]
            Environment["Environment"]
            Logger["Logger"]
        end
        
        Init --> Networks & Optimizers & Buffer & Environment & Logger
        Init --> MakeFns
        MakeFns --> ActionFn & EnvStep & UpdateFn & TrainFn
        MakeFns --> RunExp
    end
```

Common implementation patterns across algorithms:
1. Initialization of networks, optimizers, environments, and logging
2. Creation of action selection and environment stepping functions
3. Creation of parameter update functions based on algorithm-specific losses
4. Training loop with evaluation and checkpointing

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:59-230](), [mava/systems/ppo/anakin/ff_ippo.py:45-292](), [mava/systems/sac/anakin/ff_isac.py:58-182]()

## Algorithm Hyperparameters

Each algorithm has specific hyperparameters that can be configured using Hydra. Below are some key hyperparameters for different algorithm families:

### PPO Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `actor_lr` | Learning rate for actor | 2.5e-4 |
| `critic_lr` | Learning rate for critic | 2.5e-4 |
| `gamma` | Discount factor | 0.99 |
| `gae_lambda` | GAE lambda parameter | 0.95 |
| `clip_eps` | PPO clipping parameter | 0.2 |
| `ent_coef` | Entropy coefficient | 0.01 |
| `vf_coef` | Value function coefficient | 0.5 |
| `max_grad_norm` | Maximum gradient norm | 0.5 |
| `ppo_epochs` | Number of PPO epochs per batch | 4 |
| `rollout_length` | Number of steps per rollout | 128 |
| `num_minibatches` | Number of minibatches | 2 |

### Q-Learning Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `q_lr` | Learning rate for Q-networks | 3e-4 |
| `buffer_size` | Replay buffer size | 1000 |
| `sample_batch_size` | Batch size for training | 32 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.01 |
| `eps_min` | Minimum exploration epsilon | 0.05 |
| `eps_decay` | Epsilon decay rate | 1e5 |
| `rollout_length` | Number of steps per rollout | 2 |
| `epochs` | Training epochs per batch | 2 |

### SAC Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `policy_lr` | Learning rate for policy | 3e-4 |
| `q_lr` | Learning rate for Q-networks | 3e-4 |
| `alpha_lr` | Learning rate for alpha | 3e-4 |
| `buffer_size` | Replay buffer size | 1e6 |
| `batch_size` | Batch size for training | 256 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.005 |
| `autotune` | Whether to auto-tune entropy coefficient | True |
| `target_entropy_scale` | Scale for target entropy | 1.0 |

Sources: [mava/configs/system/q_learning/rec_iql.yaml](), [mava/configs/system/sable/ff_sable.yaml](), [mava/configs/system/sable/rec_sable.yaml]()

## Algorithm Selection Guide

When choosing which algorithm to use in Mava, consider the following factors:

1. **Observation Type**:
   - Fully observable: Feedforward networks are sufficient
   - Partially observable: Recurrent networks (REC-variants) are recommended

2. **Action Space**:
   - Discrete: All algorithms support discrete actions
   - Continuous: PPO, SAC, MAT, and SABLE support continuous actions

3. **Learning Paradigm**:
   - Independent learning (simpler): IPPO, IQL, ISAC
   - Centralized training (better coordination): MAPPO, QMIX, MASAC, HASAC, MAT, SABLE

4. **Environment Type**:
   - JAX environments: Use Anakin architecture
   - Non-JAX environments: Use Sebulba architecture

```mermaid
flowchart TD
    Start["Choose Algorithm"] --> ObsType{"Observation Type?"}
    ObsType -->|"Fully Observable"| ActionType1{"Action Space?"}
    ObsType -->|"Partially Observable"| ActionType2{"Action Space?"}
    
    ActionType1 -->|"Discrete"| Paradigm1{"Learning Paradigm?"}
    ActionType1 -->|"Continuous"| Paradigm2{"Learning Paradigm?"}
    
    ActionType2 -->|"Discrete"| Paradigm3{"Learning Paradigm?"}
    ActionType2 -->|"Continuous"| Paradigm4{"Learning Paradigm?"}
    
    Paradigm1 -->|"Independent"| FF_IPPO["FF-IPPO"] & FF_IQL["Not Implemented"]
    Paradigm1 -->|"Centralized"| FF_MAPPO["FF-MAPPO"] & FF_QMIX["Not Implemented"] & MAT1["MAT"]
    
    Paradigm2 -->|"Independent"| FF_IPPO_C["FF-IPPO"] & FF_ISAC["FF-ISAC"]
    Paradigm2 -->|"Centralized"| FF_MAPPO_C["FF-MAPPO"] & FF_MASAC["FF-MASAC"] & FF_HASAC["FF-HASAC"] & MAT2["MAT"] & FF_SABLE["FF-SABLE"]
    
    Paradigm3 -->|"Independent"| REC_IPPO["REC-IPPO"] & REC_IQL["REC-IQL"]
    Paradigm3 -->|"Centralized"| REC_MAPPO["REC-MAPPO"] & REC_QMIX["REC-QMIX"] & MAT3["MAT"]
    
    Paradigm4 -->|"Independent"| REC_IPPO_C["REC-IPPO"]
    Paradigm4 -->|"Centralized"| REC_MAPPO_C["REC-MAPPO"] & MAT4["MAT"] & REC_SABLE["REC-SABLE"]
```

Sources: [README.md:86-103]()

## Performance Benchmarks

Mava's algorithms have been benchmarked across multiple environments including:
- Multi-Robot Warehouse (15 scenarios)
- Level-based Foraging (7 scenarios)
- StarCraft Multi-Agent Challenge (11 scenarios)
- Connector (4 scenarios)
- Multi-Agent Brax (5 scenarios)
- Multi-Particle Environments (3 scenarios)

Each algorithm was tuned using 40 trials with the TPE optimizer and benchmarked over 10 seeds per scenario.

For detailed performance results and hyperparameters, refer to the [SABLE paper](https://arxiv.org/abs/2410.01706) and the associated [website](https://sites.google.com/view/sable-marl).

Sources: [README.md:118-144]()

## Running Algorithms

To run an algorithm in Mava, you can use the following command structure:

```bash
python mava/systems/<algorithm_family>/<architecture>/<algorithm_variant>.py env=<environment>
```

For example, to run FF-IPPO on the robot warehouse environment:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware
```

You can override configurations using Hydra's command-line interface:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

Sources: [README.md:64-82]()

---

