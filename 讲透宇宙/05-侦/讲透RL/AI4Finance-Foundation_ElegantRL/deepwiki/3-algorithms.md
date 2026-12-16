<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)
- [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst)
- [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)
- [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst)
- [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst)
- [docs/source/algorithms/mappo.rst](docs/source/algorithms/mappo.rst)
- [docs/source/algorithms/matd3.rst](docs/source/algorithms/matd3.rst)
- [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)
- [docs/source/algorithms/qmix.rst](docs/source/algorithms/qmix.rst)
- [docs/source/algorithms/redq.rst](docs/source/algorithms/redq.rst)
- [docs/source/algorithms/rode.rst](docs/source/algorithms/rode.rst)
- [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst)
- [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst)
- [docs/source/algorithms/vdn.rst](docs/source/algorithms/vdn.rst)
- [docs/source/api/config.rst](docs/source/api/config.rst)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning algorithms implemented in ElegantRL. It covers both single-agent and multi-agent algorithms, their architectural relationships, and key extensions. For details on the training system that executes these algorithms, see [Training System](#4).

## Algorithm Categories

ElegantRL implements four main categories of reinforcement learning algorithms:

```mermaid
graph TD
    Algorithms["ElegantRL Algorithms"] --> ValueBased["Value-Based Algorithms"]
    Algorithms --> PolicyGradient["Policy Gradient Algorithms"]
    Algorithms --> ActorCritic["Actor-Critic Algorithms"]
    Algorithms --> MultiAgent["Multi-Agent Algorithms"]
    
    ValueBased --> DQN["DQN"]
    ValueBased --> DoubleDQN["Double DQN"]
    ValueBased --> D3QN["D3QN (Dueling DQN)"]
    
    PolicyGradient --> PPO["PPO"]
    PolicyGradient --> A2C["A2C"]
    
    ActorCritic --> DDPG["DDPG"]
    ActorCritic --> TD3["TD3"]
    ActorCritic --> SAC["SAC"]
    ActorCritic --> ModSAC["Modified SAC"]
    ActorCritic --> REDQ["REDQ"]
    
    MultiAgent --> MADDPG["MADDPG"]
    MultiAgent --> MAPPO["MAPPO"]
    MultiAgent --> MATD3["MATD3"]
    MultiAgent --> QMix["QMix"]
    MultiAgent --> VDN["VDN"]
    
    subgraph "H-term Extensions"
        SAC_H["SAC+H"]
        PPO_H["PPO+H"]
        DDPG_H["DDPG+H"]
    end
    
    SAC --> SAC_H
    PPO --> PPO_H
    DDPG --> DDPG_H
```

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/double_dqn.rst), [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst), [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst), [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst)

### Value-Based Algorithms

Value-based algorithms learn a value function that estimates the expected return for state-action pairs, primarily used for environments with discrete action spaces:

- **DQN (Deep Q-Network)**: Approximates Q-values using neural networks with experience replay and target networks for stability
- **Double DQN**: Addresses DQN's overestimation bias by decoupling action selection and evaluation
- **D3QN (Dueling Double DQN)**: Extends Double DQN with a dueling architecture that separates state value and action advantage calculation

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst), [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)

### Policy Gradient Algorithms

Policy gradient algorithms learn a policy directly by optimizing policy parameters through gradient ascent:

- **PPO (Proximal Policy Optimization)**: Uses a surrogate objective with clipped probability ratios to ensure stable updates
- **A2C (Advantage Actor-Critic)**: A synchronous version of A3C that combines policy gradients with value function estimation

Sources: [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst), [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)

### Actor-Critic Algorithms

Actor-critic algorithms combine value-based and policy gradient methods, using a critic to estimate values and an actor to optimize the policy:

- **DDPG (Deep Deterministic Policy Gradient)**: For continuous action spaces, using deterministic policies and off-policy learning
- **TD3 (Twin Delayed DDPG)**: Improves DDPG with twin critics, delayed policy updates, and target policy smoothing
- **SAC (Soft Actor-Critic)**: Maximizes both expected return and entropy for improved exploration
- **Modified SAC**: Dynamic adjustment of policy update frequency based on critic loss
- **REDQ (Randomized Ensembled Double Q-Learning)**: Uses ensemble critics and in-target minimization for improved sample efficiency

Sources: [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst), [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst), [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst), [docs/source/algorithms/redq.rst](docs/source/algorithms/redq.rst)

### Multi-Agent Algorithms

Multi-agent algorithms handle environments with multiple interacting agents:

- **MADDPG (Multi-Agent DDPG)**: Extends DDPG with centralized training and decentralized execution
- **MAPPO (Multi-Agent PPO)**: Adapts PPO for multi-agent settings with shared network parameters
- **MATD3 (Multi-Agent TD3)**: Applies TD3 improvements to multi-agent environments
- **QMix**: Value-based method with monotonic value function factorization
- **VDN (Value Decomposition Networks)**: Decomposes team value function into individual agent value functions

Sources: [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst), [docs/source/algorithms/mappo.rst](docs/source/algorithms/mappo.rst), [docs/source/algorithms/matd3.rst](docs/source/algorithms/matd3.rst), [docs/source/algorithms/qmix.rst](docs/source/algorithms/qmix.rst), [docs/source/algorithms/vdn.rst](docs/source/algorithms/vdn.rst)

## Agent Class Hierarchy

All algorithms in ElegantRL are implemented through a hierarchy of agent classes:

```mermaid
graph TD
    AgentBase["AgentBase"] --> AgentDQN["AgentDQN"]
    AgentBase --> AgentPPO["AgentPPO"]
    AgentBase --> AgentSAC["AgentSAC"]
    AgentBase --> AgentTD3["AgentTD3"]
    AgentBase --> AgentDDPG["AgentDDPG"]
    AgentBase --> AgentA2C["AgentA2C"]
    
    AgentDQN --> AgentDoubleDQN["AgentDoubleDQN"]
    AgentDoubleDQN --> AgentD3QN["AgentD3QN"]
    
    AgentSAC --> AgentModSAC["AgentModSAC"]
    AgentSAC --> AgentREDQ["AgentREDQ"]
    
    AgentBase --> MARLBase["Multi-Agent Base"]
    MARLBase --> AgentMADDPG["AgentMADDPG"]
    MARLBase --> AgentMAPPO["AgentMAPPO"]
    MARLBase --> AgentMATD3["AgentMATD3"]
    MARLBase --> AgentQMix["AgentQMix"]
    MARLBase --> AgentVDN["AgentVDN"]
```

The `AgentBase` class provides common functionality like initialization, action selection, and model saving/loading, which is inherited by all algorithm-specific agent classes.

Sources: All algorithm documentation files

## Common Features and Extensions

ElegantRL algorithms support various enhancements to improve performance:

| Feature | Description | Supported Algorithms |
|---------|-------------|---------------------|
| Experience Replay | Stores and reuses past experiences | DQN, Double DQN, DDPG, TD3, SAC, REDQ, MADDPG, QMix |
| Target Networks | Slowly updated networks for stable learning | All algorithms |
| Gradient Clipping | Prevents large parameter updates | All algorithms |
| Prioritized Experience Replay | Prioritizes samples based on TD error | DQN, Double DQN, DDPG, TD3, SAC |
| Dueling Architecture | Separates state value and action advantage | DQN, Double DQN |
| Generalized Advantage Estimation | Balances bias and variance in advantage estimation | PPO, A2C |
| H-term Stability Enhancement | Hamiltonian-term regularization for improved stability | SAC+H, PPO+H, DDPG+H |

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst), [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst), [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)

## Algorithm Integration with Training System

The algorithms are designed to work seamlessly with ElegantRL's training system:

```mermaid
flowchart LR
    Config["Arguments Class"] --> |"configures"| Training["train_agent Function"]
    
    subgraph "Training Loop"
        Training --> |"initializes"| Agent["Agent (Algorithm Implementation)"]
        Training --> |"initializes"| Environment["Environment"]
        Training --> |"initializes"| ReplayBuffer["Replay Buffer"]
        Training --> |"initializes"| Evaluator["Evaluator"]
        
        Agent --> |"selects actions"| Environment
        Environment --> |"provides states/rewards"| Agent
        Agent --> |"stores experiences"| ReplayBuffer
        ReplayBuffer --> |"provides samples"| Agent
        Agent --> |"updates networks"| Agent
        Evaluator --> |"evaluates performance"| Agent
    end
```

Each algorithm provides implementations for the following key methods:
- `select_action`: For choosing actions in the environment
- `update_net`: For updating the policy/value networks from experience
- `save_load_model`: For checkpoint management

Sources: [docs/source/api/config.rst](docs/source/api/config.rst)

## Algorithm Implementations

### Value-Based Algorithms Example: DQN

DQN uses a neural network to approximate Q-values with the following extensions:
- Experience replay
- Target network (soft update)
- Gradient clipping
- Optional dueling architecture
- Optional prioritized experience replay

Key code example:

```python
args = Arguments(env=build_env('CartPole-v0'), agent=AgentDQN())
args.cwd = 'demo_CartPole_DQN'
args.target_return = 195
args.agent.if_use_dueling = True  # Enable dueling network architecture
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/dqn.rst:24-40](docs/source/algorithms/dqn.rst)

### Actor-Critic Example: SAC

SAC maximizes both expected return and entropy with these features:
- Experience replay
- Target network
- Twin critics to reduce overestimation
- Learnable entropy coefficient
- Optional prioritized experience replay

Key code example:

```python
args = Arguments(env=build_env('Pendulum-v0'), agent=AgentSAC())
args.cwd = 'demo_Pendulum_SAC'
args.env.target_return = -200
args.reward_scale = 2 ** -2  # Reward scaling instead of clipping
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/sac.rst:24-37](docs/source/algorithms/sac.rst)

### On-Policy Example: PPO

PPO uses a surrogate objective with these features:
- Clipped probability ratio for stable updates
- Generalized Advantage Estimation
- Multiple epochs of optimization per data collection
- Support for both continuous and discrete action spaces

Key code example:

```python
args = Arguments(env=build_env('BipedalWalker-v3'), agent=AgentPPO())
args.cwd = 'demo_BipedalWalker_PPO'
args.env.target_return = 300
args.reward_scale = 2 ** -2
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/ppo.rst:24-37](docs/source/algorithms/ppo.rst)

### Multi-Agent Example: MADDPG

MADDPG extends DDPG to multi-agent settings with:
- Centralized training with decentralized execution
- Multiple agents with individual critics that observe global state
- Shared replay buffer for all agents

Key code snippet:

```python
def update_net(self, buffer, batch_size, repeat_times, soft_update_tau):
    buffer.update_now_len()
    self.batch_size = batch_size
    self.update_tau = soft_update_tau
    rewards, dones, actions, observations, next_obs = buffer.sample_batch(self.batch_size)
    for index in range(self.n_agents):
        self.update_agent(rewards, dones, actions, observations, next_obs, index)

    for agent in self.agents:
        self.soft_update(agent.cri_target, agent.cri, self.update_tau)
        self.soft_update(agent.act_target, agent.act, self.update_tau)
```

Sources: [docs/source/algorithms/maddpg.rst:17-29](docs/source/algorithms/maddpg.rst)

## H-term Stability Enhancement

The H-term (Hamiltonian-term) enhancement adds a regularization term to improve training stability. It's available for:
- SAC+H
- PPO+H
- DDPG+H

This extension is particularly useful for environments with complex dynamics or where standard algorithms exhibit instability.

Sources: Algorithm documentation files

## Algorithm Selection Guidelines

When choosing an algorithm for your specific task, consider:

1. **Action Space**:
   - Discrete: DQN, Double DQN, D3QN, Discrete PPO, Discrete A2C
   - Continuous: DDPG, TD3, SAC, PPO, A2C

2. **Sample Efficiency**:
   - Off-policy algorithms (DQN, DDPG, TD3, SAC, REDQ) are generally more sample-efficient
   - REDQ is specifically designed for high sample efficiency with UTD ratio >> 1

3. **Stability**:
   - TD3 and SAC tend to be more stable than DDPG
   - PPO is generally more stable than A2C
   - H-term variants provide additional stability in complex environments

4. **Multi-Agent Settings**:
   - Cooperative tasks: MAPPO, QMix, VDN
   - Mixed cooperative-competitive tasks: MADDPG, MATD3

Sources: All algorithm documentation files

---

