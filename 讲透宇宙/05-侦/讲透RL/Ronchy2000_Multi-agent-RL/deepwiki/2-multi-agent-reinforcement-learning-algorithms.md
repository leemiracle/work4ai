<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 2 Multi-Agent Reinforcement Learning Algorithms · fetched 2026-12-07 -->

# Multi-Agent Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MADDPG_Continous/agents/Centralized/readme.md](MADDPG_Continous/agents/Centralized/readme.md)
- [MADDPG_Continous/agents/Independent/readme.md](MADDPG_Continous/agents/Independent/readme.md)
- [MADDPG_Continous/agents/maddpg/readme.md](MADDPG_Continous/agents/maddpg/readme.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides an overview of the production-ready multi-agent reinforcement learning (MARL) algorithms implemented in this repository. All four implementations target **continuous action spaces** and follow the **Centralized Training with Decentralized Execution (CTDE)** paradigm for cooperative and competitive multi-agent scenarios.

The algorithms covered are:
- **MADDPG** (Multi-Agent Deep Deterministic Policy Gradient) - see [2.1](#2.1)
- **MATD3** (Multi-Agent Twin Delayed DDPG) - see [2.2](#2.2)
- **HAPPO** (Heterogeneous-Agent Proximal Policy Optimization) - see [2.3](#2.3)
- **MAPPO** (Multi-Agent Proximal Policy Optimization) - see [2.4](#2.4)

For theoretical comparison of learning paradigms (Independent RL, Centralized RL, and CTDE), see [2.5](#2.5). For foundational single-agent RL concepts, see [4](#4). For environment details, see [5.2](#5.2).

Sources: [README.md:1-193](), [README_en.md:1-201]()

---

## Centralized Training with Decentralized Execution (CTDE)

All four MARL implementations follow the **CTDE paradigm**, which addresses the challenges of multi-agent environments by separating training and execution phases:

| Phase | Information Access | Network Architecture | Execution Mode |
|-------|-------------------|---------------------|----------------|
| **Training** | Full global information: all agent observations, actions, and rewards | Centralized critic with global state `Q(s_global, a_1, ..., a_n)` | Offline, has access to other agents' policies |
| **Execution** | Local observation only | Decentralized actor with local state `π(a_i \| o_i)` | Online, each agent acts independently |

**Key Advantage**: During training, critics can access global information to provide better value estimates and reduce environment non-stationarity. During execution, actors only need local observations, enabling distributed deployment without communication overhead.

**Implementation Pattern**: All four algorithms implement this through separate actor and critic network architectures, where critics receive concatenated observations and actions from all agents during training, while actors receive only the local agent's observation during both training and execution.

Sources: [MADDPG_Continous/README.md:1-253](), [MADDPG_Continous/agents/maddpg/readme.md:1-80](), [MADDPG_Continous/agents/Centralized/readme.md:1-30]()

---

## Algorithm Implementations Overview

The repository provides four MARL algorithms, each optimized for different scenarios:

| Algorithm | Base Algorithm | Key Enhancement | Target Scenario | Implementation Status | Code Location |
|-----------|---------------|-----------------|-----------------|----------------------|---------------|
| **MADDPG** | DDPG | Multi-agent CTDE extension | General cooperative/competitive | ✅ Complete (v1.0) | `MADDPG_Continous/agents/maddpg/` |
| **MATD3** | TD3 | Double Q-networks, delayed updates | Stable training, reduced overestimation | ✅ Complete (v1.0) | `MATD3_Continous/agents/` |
| **HAPPO** | PPO | Protection factor for heterogeneous agents | Different observation dimensions per agent | ✅ Complete (v0.95) | `HAPPO-MAPPO_Continous_Heterogeneous/` |
| **MAPPO** | PPO | Shared architecture for homogeneous agents | Identical agent capabilities | ✅ Complete (v0.95) | `MAPPO_Continous_Homogeneous/` |

**Common Features Across All Implementations**:
- Continuous action space support
- CTDE paradigm
- PettingZoo MPE environment integration (specifically `simple_tag_v3` for predator-prey tasks)
- PyTorch implementation
- Model checkpointing with timestamps
- Training/evaluation pipeline separation

Sources: [README.md:8-15](), [README_en.md:9-15](), [MADDPG_Continous/README.md:30-35](), [MATD3_Continous/readme.md:26-29]()

---

## Common Architecture Pattern

### MARL Training Pipeline

```mermaid
graph TB
    subgraph "Entry Points"
        MP["main_parameters.py<br/>Configuration"]
        MT["main_train.py<br/>Training Entry"]
        ME["main_evaluate.py<br/>Evaluation Entry"]
    end
    
    subgraph "Core Components"
        AGENT["Multi-Agent Controller<br/>MADDPG_agent / MATD3_agent / HAPPO_MPE / MAPPO_MPE"]
        INDIVIDUAL["Individual Agent<br/>DDPG_agent / TD3_agent"]
        ACTOR["Actor Network<br/>NN_actor / NN_actor_td3"]
        CRITIC["Critic Network<br/>NN_critic / NN_critic_td3"]
        BUFFER["Experience Buffer<br/>buffer.py / ReplayBuffer"]
    end
    
    subgraph "Environment"
        ENV["PettingZoo MPE<br/>simple_tag_v3"]
        CUSTOM["custom_agents_dynamics.py<br/>simple_tag_env.py"]
    end
    
    subgraph "Training Loop"
        RUNNER["Runner / MATD3_runner<br/>Runner_MAPPO_MPE"]
        INTERACT["Environment Interaction"]
        STORE["Store Transitions"]
        SAMPLE["Sample Batch"]
        UPDATE["Update Networks"]
    end
    
    MP --> MT
    MP --> ME
    MT --> RUNNER
    ME --> RUNNER
    
    RUNNER --> AGENT
    AGENT --> INDIVIDUAL
    INDIVIDUAL --> ACTOR
    INDIVIDUAL --> CRITIC
    INDIVIDUAL --> BUFFER
    
    AGENT --> ENV
    ENV --> CUSTOM
    
    RUNNER --> INTERACT
    INTERACT --> STORE
    STORE --> SAMPLE
    SAMPLE --> UPDATE
    UPDATE --> INDIVIDUAL
    
    style MP fill:#f9f9f9
    style AGENT fill:#e8f4f8
    style INDIVIDUAL fill:#e8f4f8
    style ENV fill:#fff4e6
    style RUNNER fill:#e8f8e8
```

**Code Entity Mapping**:

| Component | MADDPG | MATD3 | HAPPO/MAPPO |
|-----------|--------|-------|-------------|
| **Multi-Agent Controller** | `MADDPG_agent.py:MADDPG` class | `MATD3_agent.py:MATD3` class | `HAPPO_MPE.py:HAPPO_MPE` / `MAPPO_MPE.py:MAPPO_MPE` |
| **Individual Agent** | `DDPG_agent.py:DDPG` class | `TD3_agent.py:TD3` class | Integrated in controller |
| **Actor Network** | `NN_actor.py:Actor` class | `NN_actor_td3.py:Actor` class | `actor_net.py:Actor_RNN` |
| **Critic Network** | `NN_critic.py:Critic` class | `NN_critic_td3.py:Critic` class (×2) | `critic_net.py:Critic_RNN` |
| **Buffer** | `buffer.py:Buffer` class | `buffer.py:ReplayBuffer` class | `replay_buffer.py:ReplayBuffer` class |
| **Runner** | `runner.py:RUNNER` class | `MATD3_runner.py:MATD3_runner` class | `runner.py:Runner_MAPPO_MPE` class |

Sources: [MADDPG_Continous/README.md:39-66](), [MATD3_Continous/readme.md:32-65](), [README.md:80-155]()

---

## Algorithm-Specific Architectural Differences

### Network Architecture Comparison

```mermaid
graph LR
    subgraph "MADDPG"
        MADDPG_A["Actor<br/>π(a|o_i)"]
        MADDPG_C["Critic<br/>Q(o_all, a_all)"]
        MADDPG_TA["Target Actor<br/>π'(a|o_i)"]
        MADDPG_TC["Target Critic<br/>Q'(o_all, a_all)"]
    end
    
    subgraph "MATD3"
        MATD3_A["Actor<br/>π(a|o_i)"]
        MATD3_C1["Critic 1<br/>Q1(o_all, a_all)"]
        MATD3_C2["Critic 2<br/>Q2(o_all, a_all)"]
        MATD3_TA["Target Actor<br/>π'(a|o_i)"]
        MATD3_TC1["Target Critic 1<br/>Q1'(o_all, a_all)"]
        MATD3_TC2["Target Critic 2<br/>Q2'(o_all, a_all)"]
    end
    
    subgraph "HAPPO/MAPPO"
        PPO_A["Actor<br/>π(a|o_i)"]
        PPO_C["Critic<br/>V(o_all)"]
        PPO_OLD["Old Policy<br/>π_old(a|o_i)"]
    end
    
    MADDPG_A -.->|"Soft update"| MADDPG_TA
    MADDPG_C -.->|"Soft update"| MADDPG_TC
    
    MATD3_A -.->|"Delayed update"| MATD3_TA
    MATD3_C1 -.->|"Soft update"| MATD3_TC1
    MATD3_C2 -.->|"Soft update"| MATD3_TC2
    
    PPO_A -.->|"Copy every K episodes"| PPO_OLD
```

### Key Algorithmic Differences

| Feature | MADDPG | MATD3 | HAPPO/MAPPO |
|---------|--------|-------|-------------|
| **Policy Type** | Deterministic | Deterministic | Stochastic |
| **Critic Architecture** | Single Q-network | Double Q-networks (twin) | Value network V(s) |
| **Target Update** | Soft update (τ=0.01) | Soft update + delayed policy update | No target networks |
| **Exploration** | OU Noise / Gaussian noise | Gaussian noise with decay | Entropy regularization |
| **Advantage Estimation** | TD error | TD error with minimum of Q1, Q2 | Generalized Advantage Estimation (GAE) |
| **Policy Update** | Deterministic policy gradient | Deterministic policy gradient (delayed) | PPO clipped surrogate objective |
| **Update Frequency** | Every step | Critics: every step, Actor: every d steps | Multi-epoch updates per batch |

**TD3 Enhancements (MATD3 vs MADDPG)**:
1. **Double Q-learning**: Uses `min(Q1, Q2)` to compute target values, reducing overestimation bias
2. **Delayed policy updates**: Actor updates every `d=2` critic updates (default)
3. **Target policy smoothing**: Adds noise to target actions for regularization

**PPO Enhancements (HAPPO/MAPPO)**:
1. **Clipped objective**: Constrains policy updates with ratio clipping ε=0.2
2. **Multiple epochs**: K=15 epochs per data collection phase
3. **HAPPO protection factor**: Sequential agent updates with trust region constraints for heterogeneous agents

Sources: [MATD3_Continous/readme.md:79-87](), [README.md:126-151](), [README_en.md:134-160]()

---

## Network Input/Output Specifications

### MADDPG/MATD3 (Deterministic Policies)

```mermaid
graph LR
    subgraph "Actor Network"
        OBS_I["Local Observation<br/>o_i ∈ ℝ^d_obs"]
        ACTOR_NET["MLP: FC64->FC64<br/>Tanh activation"]
        ACTION["Action<br/>a_i ∈ [-1,1]^d_act"]
        
        OBS_I --> ACTOR_NET
        ACTOR_NET --> ACTION
    end
    
    subgraph "Critic Network"
        OBS_ALL["Global Observations<br/>[o_1,...,o_n] ∈ ℝ^(n×d_obs)"]
        ACT_ALL["All Actions<br/>[a_1,...,a_n] ∈ ℝ^(n×d_act)"]
        CRITIC_NET["MLP: FC64->FC64<br/>Linear output"]
        Q_VALUE["Q-value<br/>Q ∈ ℝ"]
        
        OBS_ALL --> CRITIC_NET
        ACT_ALL --> CRITIC_NET
        CRITIC_NET --> Q_VALUE
    end
```

**MADDPG Network Dimensions**:
- Actor input: `obs_dim` (e.g., 16 for adversary in `simple_tag_v3`)
- Actor output: `action_dim` (e.g., 5 for 2D movement + communication)
- Critic input: `obs_dim * n_agents + action_dim * n_agents`
- Critic output: 1 (Q-value scalar)

**MATD3 Additional Components**:
- Two identical critic networks (`NN_critic_td3.py:Critic` instantiated twice)
- Target value computed as: `y = r + γ * min(Q1'(s', a'), Q2'(s', a'))`

Sources: [MADDPG_Continous/agents/maddpg/readme.md:22-32](), [MATD3_Continous/readme.md:201-209]()

---

### HAPPO/MAPPO (Stochastic Policies)

```mermaid
graph LR
    subgraph "Actor Network (Policy)"
        OBS_LOCAL["Local Observation<br/>o_i"]
        RNN_ACTOR["GRU/LSTM (optional)<br/>Hidden state"]
        MLP_ACTOR["MLP: FC64->FC64"]
        MEAN["Action Mean μ"]
        STD["Action Std σ<br/>(learnable)"]
        DIST["Gaussian Distribution<br/>N(μ, σ)"]
        SAMPLE["Sampled Action a_i"]
        
        OBS_LOCAL --> RNN_ACTOR
        RNN_ACTOR --> MLP_ACTOR
        MLP_ACTOR --> MEAN
        MLP_ACTOR --> STD
        MEAN --> DIST
        STD --> DIST
        DIST --> SAMPLE
    end
    
    subgraph "Critic Network (Value)"
        OBS_GLOBAL["Global State<br/>[o_1,...,o_n]"]
        RNN_CRITIC["GRU/LSTM (optional)"]
        MLP_CRITIC["MLP: FC64->FC64"]
        VALUE["State Value V(s)"]
        
        OBS_GLOBAL --> RNN_CRITIC
        RNN_CRITIC --> MLP_CRITIC
        MLP_CRITIC --> VALUE
    end
```

**HAPPO Heterogeneous Support**:
- **Protection Factor Mechanism**: Computes trust region constraints per agent
- **Sequential Updates**: Updates agents one-by-one to maintain stability
- **Variable Observation Dimensions**: Each agent can have different `obs_dim`

**MAPPO Homogeneous Assumption**:
- All agents share identical observation and action space dimensions
- Enables parameter sharing optimizations (though not implemented in current version)
- Simpler trust region computation

Sources: [README.md:136-151](), [README_en.md:145-160]()

---

## Training Configuration

All algorithms share a similar parameter configuration structure through `main_parameters.py`:

| Parameter Category | Key Parameters | MADDPG/MATD3 Default | HAPPO/MAPPO Default |
|-------------------|----------------|---------------------|---------------------|
| **Environment** | `env_name` | `'simple_tag_v3'` | `'simple_tag_v3'` |
| | `n_agents` | Auto-detected | Auto-detected |
| **Training** | `episode_num` | 5000 | 5000 |
| | `batch_size` | 128 | Episode-based (≈1024) |
| | `buffer_size` | 10000 | Episode buffer |
| **Learning Rates** | `actor_lr` | 0.01 (MADDPG), 0.0002 (MATD3) | 0.0003 |
| | `critic_lr` | 0.01 (MADDPG), 0.002 (MATD3) | 0.001 |
| **Exploration** | `epsilon` | 0.1 (noise std) | 0.2 (entropy coefficient) |
| | `epsilon_decay` | Exponential decay | Fixed |
| **Target Networks** | `tau` | 0.01 (soft update rate) | N/A |
| | `target_update_freq` | 1 (MADDPG), 2 (MATD3) | N/A |
| **PPO-specific** | `clip_param` | N/A | 0.2 |
| | `ppo_epoch` | N/A | 15 |
| | `gae_lambda` | N/A | 0.95 |

**Common Configuration Pattern**:
```python
# Example from main_parameters.py structure
env_name = 'simple_tag_v3'
episode_num = 5000
seed = None  # or integer for reproducibility
device = 'cuda' if torch.cuda.is_available() else 'cpu'
```

Sources: [MADDPG_Continous/README.md:148-158](), [MATD3_Continous/readme.md:160-169]()

---

## Model Persistence Structure

All algorithms follow consistent model checkpoint organization:

```
Algorithm_Root/
├── models/
│   └── {algorithm}_models/
│       └── {timestamp}/  # e.g., "2025-09-21_19-46"
│           ├── agent_0_actor.pth
│           ├── agent_0_critic.pth  (or critic_1.pth, critic_2.pth for MATD3)
│           ├── agent_1_actor.pth
│           └── ...
```

**File Naming Conventions**:
- MADDPG: `{timestamp}_agent_{i}_actor.pth`, `{timestamp}_agent_{i}_critic.pth`
- MATD3: `{timestamp}_agent_{i}_actor.pth`, `{timestamp}_agent_{i}_critic_1.pth`, `{timestamp}_agent_{i}_critic_2.pth`
- HAPPO/MAPPO: Similar structure with additional `agent_{i}_old_actor.pth` for PPO old policy

**Model Loading**:
```python
# Common pattern across all implementations
checkpoint_path = f"models/{algorithm}_models/{timestamp}/"
actor.load_state_dict(torch.load(f"{checkpoint_path}/agent_{i}_actor.pth"))
critic.load_state_dict(torch.load(f"{checkpoint_path}/agent_{i}_critic.pth"))
```

Sources: [MADDPG_Continous/README.md:204-212](), [MATD3_Continous/readme.md:213-225]()

---

## Usage Workflow

### Training Pipeline

```mermaid
graph TD
    CONFIG["1. Configure Parameters<br/>main_parameters.py"]
    SETUP["2. Environment Setup<br/>get_env(env_name)<br/>setup_seed(seed)"]
    INIT["3. Initialize Algorithm<br/>MADDPG() / MATD3() /<br/>HAPPO_MPE() / MAPPO_MPE()"]
    TRAIN["4. Execute Training<br/>main_train.py"]
    COLLECT["5. Collect Experience<br/>Environment interaction"]
    STORE["6. Store Transitions<br/>buffer.add()"]
    UPDATE["7. Update Networks<br/>agent.learn()"]
    SAVE["8. Save Checkpoints<br/>torch.save()"]
    
    CONFIG --> SETUP
    SETUP --> INIT
    INIT --> TRAIN
    TRAIN --> COLLECT
    COLLECT --> STORE
    STORE --> UPDATE
    UPDATE --> COLLECT
    UPDATE --> SAVE
    
    PLOT["9. Visualize Results<br/>plot_rewards.py"]
    EVAL["10. Evaluate Policy<br/>main_evaluate.py"]
    
    SAVE --> PLOT
    SAVE --> EVAL
```

**Command Sequence**:
```bash
# 1. Configure (edit main_parameters.py)
# 2. Train
python main_train.py

# 3. Visualize (optional)
python plot/plot_rewards.py

# 4. Evaluate
python main_evaluate.py
```

Sources: [MADDPG_Continous/README.md:147-182](), [MATD3_Continous/readme.md:158-193]()

---

## Environment Integration

All algorithms integrate with **PettingZoo MPE** (Multi-Particle Environment) through a consistent interface:

### Environment Access Pattern

```mermaid
graph LR
    MAIN["main_train.py /<br/>main_evaluate.py"]
    GET_ENV["get_env(env_name)<br/>Environment Factory"]
    PZ["PettingZoo API<br/>env.reset()<br/>env.step(actions)"]
    CUSTOM["Custom Environment<br/>simple_tag_env.py<br/>custom_agents_dynamics.py"]
    OFFICIAL["Official MPE<br/>simple_tag_v3<br/>simple_spread_v3"]
    
    MAIN --> GET_ENV
    GET_ENV --> PZ
    PZ --> CUSTOM
    PZ --> OFFICIAL
    CUSTOM -.->|"Modified rewards<br/>Custom dynamics"| OFFICIAL
```

**Standard Environment Interface**:
```python
# Common pattern in all main_train.py files
env = get_env(env_name, render_mode=None)
observations, infos = env.reset()
for agent in env.agent_iter():
    observation = env.observe(agent)
    action = policy.get_action(observation)
    env.step(action)
```

**Custom Modifications** (located in `envs/` directories):
- `simple_tag_env.py`: Modified reward functions for predator-prey tasks
- `custom_agents_dynamics.py`: Custom physics parameters (damping, contact forces)

Sources: [MADDPG_Continous/README.md:183-200](), [MATD3_Continous/readme.md:67-78]()

---

## Summary

This repository provides **four production-ready MARL algorithms** optimized for continuous action spaces:

1. **MADDPG**: Foundational CTDE approach with single critic per agent
2. **MATD3**: Enhanced stability through double Q-networks and delayed updates  
3. **HAPPO**: Supports heterogeneous agents with different observation dimensions
4. **MAPPO**: Optimized for homogeneous agent scenarios

All implementations share:
- CTDE training paradigm
- Continuous action space support
- PettingZoo MPE environment compatibility
- Modular architecture (actor, critic, buffer, runner)
- Consistent training/evaluation pipelines

For algorithm-specific details, see the dedicated pages: [MADDPG](#2.1), [MATD3](#2.2), [HAPPO](#2.3), [MAPPO](#2.4). For paradigm comparisons, see [2.5](#2.5).

Sources: [README.md:1-193](), [README_en.md:1-201]()

---

