<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 3 Agent Implementations · fetched 2026-11-13 -->

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/agents/__init__.py](tensorforce/agents/__init__.py)
- [tensorforce/agents/a2c.py](tensorforce/agents/a2c.py)
- [tensorforce/agents/ac.py](tensorforce/agents/ac.py)
- [tensorforce/agents/double_dqn.py](tensorforce/agents/double_dqn.py)
- [tensorforce/agents/dpg.py](tensorforce/agents/dpg.py)
- [tensorforce/agents/dqn.py](tensorforce/agents/dqn.py)
- [tensorforce/agents/dueling_dqn.py](tensorforce/agents/dueling_dqn.py)
- [tensorforce/agents/ppo.py](tensorforce/agents/ppo.py)
- [tensorforce/agents/trpo.py](tensorforce/agents/trpo.py)
- [tensorforce/agents/vpg.py](tensorforce/agents/vpg.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning algorithms implemented in Tensorforce. It covers the agent class hierarchy, categorization of agents by algorithm type, and the specific parameters and configurations for each implementation. For information about the core Agent interface and its methods, see [Agent Architecture](#2.1).

## Agent Hierarchy

Tensorforce provides a variety of reinforcement learning algorithms, all implemented following a consistent inheritance structure. All agent implementations inherit from the `TensorforceAgent` class, which provides the core functionality and interface.

### Agent Class Inheritance Structure

```mermaid
classDiagram
    class "Agent" {
        +create(agent, environment, **kwargs)
        +initialize()
        +reset()
        +act(states)
        +observe(reward, terminal)
        +experience(states, actions, terminal, reward)
        +update()
        +save(directory, filename)
        +load(directory, filename)
    }
    
    class "TensorforceAgent" {
        -model
        +reset()
        +act(states)
        +observe(terminal, reward)
    }
    
    Agent <|-- "TensorforceAgent"
    
    "TensorforceAgent" <|-- "ValueBasedAgents"
    "ValueBasedAgents" <|-- "DQN"
    "ValueBasedAgents" <|-- "DoubleDQN"
    "ValueBasedAgents" <|-- "DuelingDQN"
    
    "TensorforceAgent" <|-- "PolicyGradientAgents"
    "PolicyGradientAgents" <|-- "VPG"
    "PolicyGradientAgents" <|-- "PPO"
    "PolicyGradientAgents" <|-- "TRPO"
    
    "TensorforceAgent" <|-- "ActorCriticAgents"
    "ActorCriticAgents" <|-- "AC"
    "ActorCriticAgents" <|-- "A2C"
    "ActorCriticAgents" <|-- "DPG"
```

Sources: [tensorforce/agents/__init__.py:15-73]()

## Agent Categories

Tensorforce implementations can be divided into three main categories based on their underlying algorithms:

```mermaid
graph TD
    subgraph "Agent Categories"
        A["TensorforceAgent"]
        A --> B["Value-Based Agents"]
        A --> C["Policy Gradient Agents"]
        A --> D["Actor-Critic Agents"]
        
        B --> B1["DeepQNetwork (DQN)"]
        B --> B2["DoubleDQN (DDQN)"]
        B --> B3["DuelingDQN"]
        
        C --> C1["VanillaPolicyGradient (VPG/REINFORCE)"]
        C --> C2["ProximalPolicyOptimization (PPO)"]
        C --> C3["TrustRegionPolicyOptimization (TRPO)"]
        
        D --> D1["ActorCritic (AC)"]
        D --> D2["AdvantageActorCritic (A2C)"]
        D --> D3["DeterministicPolicyGradient (DPG/DDPG)"]
    end
```

Sources: [tensorforce/agents/__init__.py:48-56]()

## Value-Based Agents

Value-based agents learn to estimate the value of each state-action pair (Q-value) and derive policies from these estimates. Tensorforce provides three main value-based agent implementations.

### DeepQNetwork (DQN)

The DQN agent is based on the seminal paper ["Human-level control through deep reinforcement learning"](https://www.nature.com/articles/nature14236) by DeepMind. It uses neural networks to approximate Q-values and experience replay for stable learning.

**Key features:**
- Experience replay buffer for off-policy learning
- Target network for stable updates
- Optional Huber loss for robustness to outliers
- Support for n-step temporal difference learning

**Example configuration parameters:**
```python
agent = DeepQNetwork(
    states=environment.states(),
    actions=environment.actions(),
    memory=10000,
    batch_size=64,
    learning_rate=1e-3,
    horizon=1,
    discount=0.99,
    target_update_weight=1.0,
    target_sync_frequency=100
)
```

Sources: [tensorforce/agents/dqn.py:22-230]()

### DoubleDQN (DDQN)

DoubleDQN extends the DQN algorithm to address the overestimation bias in Q-learning by using separate networks for action selection and action evaluation.

**Key features:**
- Reduces overestimation bias in Q-value estimation
- Uses the current network for action selection and target network for evaluation
- Otherwise shares the same architecture and features as DQN

Sources: [tensorforce/agents/double_dqn.py:22-233]()

### DuelingDQN

DuelingDQN introduces a novel network architecture that explicitly separates state value and action advantage estimation, which helps learn which states are valuable without having to learn the effect of every action for each state.

**Key features:**
- Separates state value and action advantage estimation
- Improves learning efficiency, especially for states with similar values
- Works particularly well in environments with many similar-valued actions

**Implementation note:** DuelingDQN requires integer action types.

Sources: [tensorforce/agents/dueling_dqn.py:22-234]()

## Policy Gradient Agents

Policy gradient agents directly learn a policy function mapping states to actions, optimizing it through gradient ascent on the expected return.

### VanillaPolicyGradient (VPG/REINFORCE)

VPG is one of the simplest policy gradient methods, directly using the REINFORCE algorithm to update policy parameters based on episode returns.

**Key features:**
- Episode-based updates
- Optional state-value baseline for variance reduction
- Simple and intuitive algorithm, but often with high variance

**Example configuration parameters:**
```python
agent = VanillaPolicyGradient(
    states=environment.states(),
    actions=environment.actions(),
    max_episode_timesteps=500,
    batch_size=16,
    learning_rate=1e-3,
    discount=0.99,
    baseline=dict(type='parametrized_state_value', network='auto'),
    baseline_optimizer=1e-3
)
```

Sources: [tensorforce/agents/vpg.py:22-246]()

### ProximalPolicyOptimization (PPO)

PPO is a modern policy gradient algorithm that uses a clipped surrogate objective to ensure stable policy updates, making it one of the most widely used RL algorithms.

**Key features:**
- Clipped surrogate objective for stable updates
- Multiple optimization steps for each batch of data
- Support for continuous and discrete action spaces
- Relatively robust to hyperparameter choices

**Example configuration parameters:**
```python
agent = ProximalPolicyOptimization(
    states=environment.states(),
    actions=environment.actions(),
    max_episode_timesteps=500,
    batch_size=16,
    learning_rate=1e-3,
    multi_step=10,
    subsampling_fraction=0.33,
    likelihood_ratio_clipping=0.25,
    discount=0.99
)
```

Sources: [tensorforce/agents/ppo.py:22-276]()

### TrustRegionPolicyOptimization (TRPO)

TRPO enforces a trust region constraint on policy updates to ensure that the new policy doesn't deviate too far from the old one, providing more stable learning.

**Key features:**
- Natural gradient updates
- KL-divergence constraint to enforce trust region
- Typically provides more stable learning than standard policy gradient methods
- More computationally intensive than PPO

**Example configuration parameters:**
```python
agent = TrustRegionPolicyOptimization(
    states=environment.states(),
    actions=environment.actions(),
    max_episode_timesteps=500,
    batch_size=16,
    learning_rate=1e-2,
    linesearch_iterations=10,
    discount=0.99
)
```

Sources: [tensorforce/agents/trpo.py:22-265]()

## Actor-Critic Agents

Actor-critic agents combine policy-based and value-based methods, learning both a policy (actor) and a value function (critic) to reduce variance in updates while maintaining the benefits of policy gradient methods.

### ActorCritic (AC)

The basic actor-critic implementation, with separate networks for the policy and value function.

**Key features:**
- Simple architecture with separate policy and value networks
- Can use n-step returns for reduced bias
- Foundation for more advanced actor-critic methods

**Example configuration parameters:**
```python
agent = ActorCritic(
    states=environment.states(),
    actions=environment.actions(),
    batch_size=64,
    learning_rate=1e-3,
    horizon=1,
    discount=0.99,
    critic='auto',
    critic_optimizer=1.0
)
```

Sources: [tensorforce/agents/ac.py:22-233]()

### AdvantageActorCritic (A2C)

A2C extends the basic actor-critic by using advantage estimates to reduce variance in policy gradient updates.

**Key features:**
- Uses advantage function to guide policy updates
- Flexible horizon settings for advantage estimation
- Can be extended to distributed settings (A3C)

**Example configuration parameters:**
```python
agent = AdvantageActorCritic(
    states=environment.states(),
    actions=environment.actions(),
    batch_size=64,
    learning_rate=1e-3,
    horizon=8,
    discount=0.99,
    critic='auto',
    critic_optimizer=1.0,
    advantage_processing=None
)
```

Sources: [tensorforce/agents/a2c.py:22-238]()

### DeterministicPolicyGradient (DPG/DDPG)

DPG learns a deterministic policy using a Q-value critic for policy evaluation, making it particularly suited for continuous action spaces.

**Key features:**
- Learns deterministic policies rather than stochastic policies
- Uses Q-function (critic) for policy evaluation
- Designed specifically for continuous action spaces
- Employs target networks and experience replay

**Example configuration parameters:**
```python
agent = DeterministicPolicyGradient(
    states=environment.states(),
    actions=environment.actions(),
    memory=10000,
    batch_size=64,
    learning_rate=1e-3,
    horizon=1,
    discount=0.99,
    critic='auto',
    critic_optimizer=1.0
)
```

**Implementation note:** DPG requires continuous action spaces.

Sources: [tensorforce/agents/dpg.py:22-234]()

## Agent Comparison

When selecting an agent, consider the following factors:

| Agent | Action Space | Sample Efficiency | Stability | Computational Complexity | Recommended Use Cases |
|-------|--------------|-------------------|-----------|--------------------------|----------------------|
| DQN | Discrete | Medium | Medium | Low | Environments with discrete action spaces |
| DoubleDQN | Discrete | Medium | High | Low | When value overestimation in DQN is a concern |
| DuelingDQN | Discrete | High | High | Low | Complex state spaces with similar actions |
| VPG | Both | Low | Low | Low | Simple environments, educational purposes |
| PPO | Both | Medium | High | Medium | General-purpose agent for most environments |
| TRPO | Both | Medium | Very High | High | When stability is critical, complex tasks |
| AC | Both | Medium | Medium | Low | Simple environments with continuous action spaces |
| A2C | Both | Medium | Medium | Low | When VPG is too unstable |
| DPG | Continuous | High | Medium | Medium | Complex continuous control tasks |

## Common Configuration Parameters

All Tensorforce agents share a common set of configuration parameters, although specific agents may have additional parameters.

### Required Parameters

```python
# Required for all agents
states = environment.states()      # State space specification
actions = environment.actions()    # Action space specification

# Required for specific agents
memory = 10000                     # For off-policy agents (DQN, DoubleDQN, DuelingDQN, DPG)
batch_size = 64                    # For all agents
max_episode_timesteps = 500        # For on-policy agents (VPG, PPO, TRPO)
```

### Network Configuration

```python
# Default: "auto" (automatically configured)
network = "auto"  # Or a custom network specification
```

### Memory and Update Configuration

```python
# Memory configuration (for off-policy agents)
memory = 10000                # Replay memory capacity

# Update configuration
update_frequency = 0.25       # Frequency of updates relative to batch_size
learning_rate = 1e-3          # Optimizer learning rate
```

### Reward Estimation Configuration

```python
# Reward estimation
horizon = 1                   # For n-step returns or GAE
discount = 0.99               # Discount factor
```

### Exploration Configuration

```python
# Exploration
exploration = 0.1             # Exploration parameter (e.g., epsilon for epsilon-greedy)
```

## Creating Agent Instances

Agents can be created directly or using the `Agent.create()` method:

```python
# Direct instantiation
from tensorforce.agents import ProximalPolicyOptimization
agent = ProximalPolicyOptimization(
    states=environment.states(),
    actions=environment.actions(),
    batch_size=16,
    # other parameters
)

# Using Agent.create()
from tensorforce import Agent
agent = Agent.create(
    agent='ppo',              # Agent name/key
    environment=environment,  # Environment instance
    batch_size=16,            # Agent-specific parameters
    # other parameters
)
```

Sources: [tensorforce/agents/__init__.py:49-55]()

---

