<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 3 Reinforcement Learning Agents · fetched 2026-11-13 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent_test.py](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent_test.py)
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py](tf_agents/agents/categorical_dqn/categorical_dqn_agent.py)
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent_test.py](tf_agents/agents/categorical_dqn/categorical_dqn_agent_test.py)
- [tf_agents/agents/ddpg/ddpg_agent.py](tf_agents/agents/ddpg/ddpg_agent.py)
- [tf_agents/agents/ddpg/ddpg_agent_test.py](tf_agents/agents/ddpg/ddpg_agent_test.py)
- [tf_agents/agents/dqn/dqn_agent.py](tf_agents/agents/dqn/dqn_agent.py)
- [tf_agents/agents/dqn/dqn_agent_test.py](tf_agents/agents/dqn/dqn_agent_test.py)
- [tf_agents/agents/ppo/ppo_agent.py](tf_agents/agents/ppo/ppo_agent.py)
- [tf_agents/agents/ppo/ppo_agent_test.py](tf_agents/agents/ppo/ppo_agent_test.py)
- [tf_agents/agents/ppo/ppo_policy.py](tf_agents/agents/ppo/ppo_policy.py)
- [tf_agents/agents/ppo/ppo_policy_test.py](tf_agents/agents/ppo/ppo_policy_test.py)
- [tf_agents/agents/ppo/ppo_utils.py](tf_agents/agents/ppo/ppo_utils.py)
- [tf_agents/agents/ppo/ppo_utils_test.py](tf_agents/agents/ppo/ppo_utils_test.py)
- [tf_agents/agents/reinforce/reinforce_agent.py](tf_agents/agents/reinforce/reinforce_agent.py)
- [tf_agents/agents/reinforce/reinforce_agent_test.py](tf_agents/agents/reinforce/reinforce_agent_test.py)
- [tf_agents/agents/sac/examples/v2/train_eval_rnn.py](tf_agents/agents/sac/examples/v2/train_eval_rnn.py)
- [tf_agents/agents/sac/sac_agent.py](tf_agents/agents/sac/sac_agent.py)
- [tf_agents/agents/sac/sac_agent_test.py](tf_agents/agents/sac/sac_agent_test.py)
- [tf_agents/agents/td3/td3_agent.py](tf_agents/agents/td3/td3_agent.py)
- [tf_agents/agents/td3/td3_agent_test.py](tf_agents/agents/td3/td3_agent_test.py)
- [tf_agents/agents/tf_agent.py](tf_agents/agents/tf_agent.py)
- [tf_agents/agents/tf_agent_test.py](tf_agents/agents/tf_agent_test.py)
- [tf_agents/networks/categorical_q_network.py](tf_agents/networks/categorical_q_network.py)
- [tf_agents/networks/categorical_q_network_test.py](tf_agents/networks/categorical_q_network_test.py)
- [tf_agents/policies/categorical_q_policy.py](tf_agents/policies/categorical_q_policy.py)
- [tf_agents/policies/categorical_q_policy_test.py](tf_agents/policies/categorical_q_policy_test.py)
- [tf_agents/policies/q_policy.py](tf_agents/policies/q_policy.py)

</details>



This page provides an overview of the various reinforcement learning (RL) agent implementations available in TF-Agents. It covers the core concepts behind each agent type and explains the inheritance hierarchy, key components, and relationships between different agent implementations. For detailed information about specific agent categories, see [Value-Based Agents](#3.1), [Policy-Gradient Agents](#3.2), [Actor-Critic Agents](#3.3), and [Offline RL Agents](#3.4).

## Agent Architecture

All RL agents in TF-Agents inherit from the abstract base class `TFAgent` which provides common functionality and standardized interfaces. Each agent implements specific reinforcement learning algorithms while following the same overall structure.

```mermaid
classDiagram
    direction TB
    class TFAgent {
        <<abstract>>
        +initialize()
        +train(experience, weights)
        +loss(experience, weights)
        +preprocess_sequence(experience)
        #_initialize()
        #_train(experience, weights)
        #_loss(experience, weights)
        #_preprocess_sequence(experience)
    }
    
    TFAgent <|-- DqnAgent
    TFAgent <|-- SacAgent
    TFAgent <|-- PPOAgent
    TFAgent <|-- ReinforceAgent
    TFAgent <|-- TD3Agent
    TFAgent <|-- DdpgAgent
    TFAgent <|-- BehavioralCloningAgent
    TFAgent <|-- CategoricalDqnAgent
    
    DqnAgent <|-- DdqnAgent
    DqnAgent <|-- D3qnAgent
    
    class DqnAgent {
        +q_network
        +target_q_network
        +epsilon_greedy
    }
    
    class SacAgent {
        +actor_network
        +critic_network_1
        +critic_network_2
        +target_critic_network_1
        +target_critic_network_2
        +alpha
    }
    
    class PPOAgent {
        +actor_net
        +value_net
        +importance_ratio_clipping
        +lambda_value
        +value_pred_loss_coef
    }
    
    class ReinforceAgent {
        +actor_network
        +value_network
        +advantage_fn
        +normalize_returns
    }
    
    class TD3Agent {
        +actor_network
        +critic_network_1
        +critic_network_2
        +target_policy_noise
    }
    
    class DdpgAgent {
        +actor_network
        +critic_network
        +target_actor_network
        +target_critic_network
    }
    
    class BehavioralCloningAgent {
        +cloning_network
        +loss_fn
    }
    
    class CategoricalDqnAgent {
        +categorical_q_network
        +num_atoms
        +min_q_value
        +max_q_value
    }
```

Sources: 
- [tf_agents/agents/tf_agent.py:40-566](tf_agents/agents/tf_agent.py:40-566)
- [tf_agents/agents/dqn/dqn_agent.py:82-645](tf_agents/agents/dqn/dqn_agent.py:82-645)
- [tf_agents/agents/sac/sac_agent.py:61-745](tf_agents/agents/sac/sac_agent.py:61-745)
- [tf_agents/agents/ppo/ppo_agent.py:114-807](tf_agents/agents/ppo/ppo_agent.py:114-807)
- [tf_agents/agents/reinforce/reinforce_agent.py:121-230](tf_agents/agents/reinforce/reinforce_agent.py:121-230)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:65-350](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:65-350)

## Base Agent Structure

The `TFAgent` class provides the foundation for all agents with a standardized interface. It defines:

1. **Common Properties**:
   - `time_step_spec`: Expected format of TimeStep tuples from the environment
   - `action_spec`: Format of actions that can be handled by the environment
   - `policy`: The main policy used for evaluation
   - `collect_policy`: Policy used for collecting experience
   - `train_sequence_length`: Required batch time dimension for training

2. **Core Methods**:
   - `initialize()`: Sets up the agent, typically copying initial weights to target networks
   - `train(experience, weights)`: Main method to train from collected experience
   - `loss(experience, weights)`: Returns loss calculations without applying gradients
   - `preprocess_sequence(experience)`: Prepares experience data for training

All concrete agent implementations override the protected `_train`, `_loss`, and `_initialize` methods to implement their specific learning algorithms.

Sources:
- [tf_agents/agents/tf_agent.py:40-566](tf_agents/agents/tf_agent.py:40-566)

## Agent-Environment Interaction Loop

```mermaid
flowchart LR
    subgraph "Core RL Loop"
        Agent[("Agent\n(DQN, PPO, SAC, etc.)")]
        Policy["Policy"]
        Environment["Environment"]
        Experience["Experience\n(Trajectories)"]
        Loss["Loss Calculation"]
        
        Environment -- "observation, reward\n(TimeStep)" --> Policy
        Policy -- "action\n(PolicyStep)" --> Environment
        Environment -- "observation, reward, action\n(Trajectory)" --> Experience
        Experience -- "batched experience" --> Agent
        Agent -- "updates" --> Policy
        Agent -- "computes" --> Loss
        Loss -- "gradients" --> Agent
    end
```

Sources:
- [tf_agents/agents/tf_agent.py:40-200](tf_agents/agents/tf_agent.py:40-200)
- [tf_agents/agents/dqn/dqn_agent.py:400-450](tf_agents/agents/dqn/dqn_agent.py:400-450)
- [tf_agents/agents/ppo/ppo_agent.py:400-500](tf_agents/agents/ppo/ppo_agent.py:400-500)

## Value-Based Agents

Value-based agents learn a value function that estimates the expected return from being in a state and following a policy. These agents are typically used for discrete action spaces.

### DQN Agent

The Deep Q-Network (DQN) agent implements Q-learning with neural networks. It uses experience replay and target networks to stabilize training.

Key properties:
- Uses Q-Network to estimate action values
- Employs epsilon-greedy exploration
- Maintains a target network for stable learning
- Supports n-step updates for faster learning

```python
agent = dqn_agent.DqnAgent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    q_network=q_network,
    optimizer=optimizer,
    n_step_update=1,
    target_update_tau=1.0,
    target_update_period=100,
    gamma=0.99,
    epsilon_greedy=0.1
)
```

DQN has two notable variants:
- **DDQN** (Double DQN): Uses the online network to select actions and the target network to evaluate them, reducing overestimation bias
- **D3QN** (Dueling DQN): Uses a network architecture that separately estimates state values and action advantages

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:82-299](tf_agents/agents/dqn/dqn_agent.py:82-299)
- [tf_agents/agents/dqn/dqn_agent.py:648-700](tf_agents/agents/dqn/dqn_agent.py:648-700)
- [tf_agents/agents/dqn/dqn_agent.py:703-753](tf_agents/agents/dqn/dqn_agent.py:703-753)

### Categorical DQN Agent

The Categorical DQN agent (also known as C51) represents the value distribution rather than just the expected value. It divides the value range into a fixed number of atoms and learns a probability distribution over these atoms.

Key properties:
- Extends DQN with a distributional perspective
- Uses a fixed set of supports (atoms) to represent the value distribution
- Performs distributional Bellman updates

Sources:
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:50-200](tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:50-200)

## Policy Gradient Agents

Policy gradient agents learn a policy directly by computing the gradient of the expected return with respect to the policy parameters.

### REINFORCE Agent

REINFORCE implements a basic policy gradient algorithm that uses Monte Carlo returns to update the policy.

Key properties:
- Uses full episode returns to update the policy
- Optionally uses a value network to reduce variance via baselines
- Can normalize returns across episodes
- Supports entropy regularization to encourage exploration

```python
agent = reinforce_agent.ReinforceAgent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    actor_network=actor_network,
    optimizer=optimizer,
    value_network=value_network,
    normalize_returns=True,
    entropy_regularization=0.1,
    gamma=0.99
)
```

Sources:
- [tf_agents/agents/reinforce/reinforce_agent.py:121-230](tf_agents/agents/reinforce/reinforce_agent.py:121-230)

### PPO Agent

Proximal Policy Optimization (PPO) is a policy gradient method that constrains policy updates to improve training stability. PPO in TF-Agents implements both clipped surrogate objective and adaptive KL penalty approaches.

Key properties:
- Uses importance sampling to reuse experience
- Clips the importance ratio to bound policy changes
- Optionally uses Generalized Advantage Estimation (GAE)
- Can apply KL divergence penalties to limit policy updates

```python
agent = ppo_agent.PPOAgent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    optimizer=optimizer,
    actor_net=actor_net,
    value_net=value_net,
    importance_ratio_clipping=0.2,
    lambda_value=0.95,
    discount_factor=0.99,
    entropy_regularization=0.0,
    use_gae=True,
    use_td_lambda_return=True
)
```

PPO has two specialized implementations in TF-Agents:
- `PPOClipAgent`: Focuses exclusively on using importance ratio clipping
- `PPOKLPenaltyAgent`: Focuses on using KL divergence penalties

Sources:
- [tf_agents/agents/ppo/ppo_agent.py:114-350](tf_agents/agents/ppo/ppo_agent.py:114-350)
- [tf_agents/agents/ppo/ppo_agent.py:400-550](tf_agents/agents/ppo/ppo_agent.py:400-550)
- [tf_agents/agents/ppo/ppo_policy.py:40-150](tf_agents/agents/ppo/ppo_policy.py:40-150)

## Actor-Critic Agents

Actor-critic agents combine policy gradient methods with value-based methods. They learn both a policy (actor) and a value function (critic).

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        Actor["Actor Network\n(Policy)"]
        Critic["Critic Network\n(Value Function)"]
        State["State/Observation"]
        Action["Action"]
        Value["Value/Q-Value"]
        TargetNetworks["Target Networks"]
        
        State --> Actor
        Actor --> Action
        State --> Critic
        Action --> Critic
        Critic --> Value
        Actor -.-> TargetNetworks
        Critic -.-> TargetNetworks
        TargetNetworks -.-> Critic
    end
```

### DDPG Agent

Deep Deterministic Policy Gradient (DDPG) is an off-policy actor-critic algorithm designed for continuous action spaces.

Key properties:
- Maintains separate actor and critic networks
- Uses target networks for stable learning
- Employs Ornstein-Uhlenbeck noise for exploration
- Well-suited for continuous control tasks

Sources:
- [tf_agents/agents/ddpg/ddpg_agent.py:50-200](tf_agents/agents/ddpg/ddpg_agent.py:50-200)

### TD3 Agent

Twin Delayed Deep Deterministic policy gradient (TD3) extends DDPG by addressing function approximation errors.

Key properties:
- Uses two critic networks to reduce overestimation bias
- Delays policy updates to reduce variance
- Adds noise to target actions for smoothing
- Generally more stable than DDPG

```python
agent = td3_agent.Td3Agent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    actor_network=actor_network,
    critic_network=critic_network,
    actor_optimizer=actor_optimizer,
    critic_optimizer=critic_optimizer,
    exploration_noise_std=0.1,
    target_update_tau=0.005,
    target_update_period=2,
    actor_update_period=2,
    target_policy_noise=0.2,
    target_policy_noise_clip=0.5
)
```

Sources:
- [tf_agents/agents/td3/td3_agent.py:50-250](tf_agents/agents/td3/td3_agent.py:50-250)

### SAC Agent

Soft Actor-Critic (SAC) is an off-policy actor-critic algorithm that incorporates entropy maximization for exploration.

Key properties:
- Maximizes policy entropy along with expected return
- Uses automatic temperature tuning to balance exploration and exploitation
- Employs two critics to reduce overestimation bias
- State-of-the-art performance on many continuous control tasks

```python
agent = sac_agent.SacAgent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    actor_network=actor_network,
    critic_network=critic_network,
    actor_optimizer=actor_optimizer,
    critic_optimizer=critic_optimizer,
    alpha_optimizer=alpha_optimizer,
    target_update_tau=0.005,
    target_update_period=1,
    gamma=0.99,
    reward_scale_factor=1.0
)
```

Sources:
- [tf_agents/agents/sac/sac_agent.py:61-200](tf_agents/agents/sac/sac_agent.py:61-200)
- [tf_agents/agents/sac/sac_agent.py:250-350](tf_agents/agents/sac/sac_agent.py:250-350)

## Imitation Learning Agents

### Behavioral Cloning Agent

Behavioral Cloning learns a policy directly from expert demonstrations without reinforcement signals.

Key properties:
- Simplest form of imitation learning
- Trains using supervised learning on expert demonstration data
- Can use different loss functions depending on action space
- Doesn't require reward signals

```python
agent = behavioral_cloning_agent.BehavioralCloningAgent(
    time_step_spec=env.time_step_spec(),
    action_spec=env.action_spec(),
    cloning_network=cloning_network,
    optimizer=optimizer,
    epsilon_greedy=0.1
)
```

Sources:
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:65-150](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:65-150)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:222-325](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:222-325)

## Agent Creation and Usage Pattern

All TF-Agents reinforcement learning agents follow a common initialization and usage pattern:

```mermaid
flowchart LR
    subgraph "Agent Creation and Training"
        direction TB
        Specs["Define specs:\n- time_step_spec\n- action_spec"]
        Networks["Create networks:\n- actor/q_network\n- critic/value_network"]
        Agent["Create agent instance"]
        Initialize["Initialize agent"]
        Driver["Create driver for\ndata collection"]
        ReplayBuffer["Setup replay buffer"]
        Training["Train agent using\ncollected experience"]
        
        Specs --> Networks
        Networks --> Agent
        Agent --> Initialize
        Initialize --> Driver
        Driver --> ReplayBuffer
        ReplayBuffer --> Training
    end
```

Common steps for all agents:

1. Define the time step and action specifications
2. Create the necessary networks (actor/q-network, critic/value network)
3. Create the agent instance with appropriate hyperparameters
4. Initialize the agent to copy weights to target networks
5. Set up a replay buffer and collection driver
6. Collect experience and train the agent
7. Evaluate the agent's performance

Sources:
- [tf_agents/agents/tf_agent.py:125-200](tf_agents/agents/tf_agent.py:125-200)
- [tf_agents/agents/dqn/dqn_agent.py:95-140](tf_agents/agents/dqn/dqn_agent.py:95-140)
- [tf_agents/agents/ppo/ppo_agent.py:117-187](tf_agents/agents/ppo/ppo_agent.py:117-187)
- [tf_agents/agents/sac/sac_agent.py:64-120](tf_agents/agents/sac/sac_agent.py:64-120)

## Agent Selection Guide

| Agent | Action Space | Sample Efficiency | Stability | Suitable Tasks |
|-------|--------------|-------------------|-----------|----------------|
| DQN   | Discrete     | Medium            | Good      | Atari games, simple discrete control |
| Categorical DQN | Discrete | Medium | Good | Tasks with multi-modal returns |
| REINFORCE | Both | Low | Low | Simple tasks, educational purposes |
| PPO | Both | Medium | High | Robotics, continuous control, general purpose |
| DDPG | Continuous | Medium | Medium | Continuous control |
| TD3 | Continuous | Medium | High | Continuous control with high precision |
| SAC | Continuous | High | High | Complex continuous control tasks |
| Behavioral Cloning | Both | N/A (offline) | Depends on data | Learning from demonstrations |

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:16-23](tf_agents/agents/dqn/dqn_agent.py:16-23)
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:16-24](tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:16-24)
- [tf_agents/agents/reinforce/reinforce_agent.py:16-20](tf_agents/agents/reinforce/reinforce_agent.py:16-20)
- [tf_agents/agents/ppo/ppo_agent.py:16-57](tf_agents/agents/ppo/ppo_agent.py:16-57)
- [tf_agents/agents/ddpg/ddpg_agent.py:16-20](tf_agents/agents/ddpg/ddpg_agent.py:16-20)
- [tf_agents/agents/td3/td3_agent.py:16-25](tf_agents/agents/td3/td3_agent.py:16-25)
- [tf_agents/agents/sac/sac_agent.py:16-20](tf_agents/agents/sac/sac_agent.py:16-20)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:16-25](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py:16-25)

---

