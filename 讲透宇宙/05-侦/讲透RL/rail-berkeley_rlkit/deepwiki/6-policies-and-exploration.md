<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 6 Policies and Exploration · fetched 2026-11-13 -->

# Policies and Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/her/her_td3_multiworld_sawyer_reach.py](examples/her/her_td3_multiworld_sawyer_reach.py)
- [rlkit/data_management/simple_replay_buffer.py](rlkit/data_management/simple_replay_buffer.py)
- [rlkit/exploration_strategies/base.py](rlkit/exploration_strategies/base.py)
- [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py](rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py)
- [rlkit/exploration_strategies/ou_strategy.py](rlkit/exploration_strategies/ou_strategy.py)
- [rlkit/torch/distributions.py](rlkit/torch/distributions.py)
- [rlkit/torch/smac/pearl.py](rlkit/torch/smac/pearl.py)

</details>



This document covers the policy implementations and exploration strategies used in RLkit. Policies are responsible for selecting actions in environments, while exploration strategies encourage agents to explore the state space effectively during training. For information about specific algorithm implementations that use these policies, see [Algorithm Implementations](#3).

## 1. Policy Architecture

In reinforcement learning, policies map observations to actions. RLkit provides several policy implementations with a flexible architecture that supports both deterministic and stochastic policies.

```mermaid
classDiagram
    class Policy {
        <<interface>>
        +get_action(observation)
        +reset()
    }
    
    class ExplorationPolicy {
        <<interface>>
        +get_action(observation)
        +reset()
    }
    
    class TorchPolicy {
        <<interface>>
        +forward(observation)
        +get_action(observation)
    }
    
    class MlpPolicy {
        +hidden_sizes
        +forward(observation)
    }
    
    class TanhMlpPolicy {
        +forward(observation)
        +get_actions(observation)
    }
    
    class PolicyWrappedWithExplorationStrategy {
        -exploration_strategy
        -policy
        -t
        +get_action(observation)
        +reset()
        +set_num_steps_total(t)
    }
    
    Policy <|-- ExplorationPolicy
    Policy <|-- TorchPolicy
    TorchPolicy <|-- MlpPolicy
    MlpPolicy <|-- TanhMlpPolicy
    ExplorationPolicy <|-- PolicyWrappedWithExplorationStrategy
```

Sources: [rlkit/exploration_strategies/base.py:28-46]()

### 1.1 Core Policy Types

RLkit implements several types of policies:

1. **Deterministic Policies**: Return a fixed action for a given state
2. **Stochastic Policies**: Return a distribution over actions
3. **MLP-Based Policies**: Implement neural networks with multi-layer perceptrons

The most common policy implementation in the examples is `TanhMlpPolicy`, which uses an MLP network followed by a tanh activation to bound the action space.

```python
# Example policy initialization from HER-TD3
policy = TanhMlpPolicy(
    input_size=obs_dim + goal_dim,
    output_size=action_dim,
    hidden_sizes=[400, 300],
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:63-67]()

## 2. Probability Distributions

RLkit provides custom probability distributions for use in stochastic policies. These distributions extend PyTorch's distribution classes with additional functionality needed for RL algorithms.

```mermaid
classDiagram
    class TorchDistribution {
        <<interface>>
        +sample()
        +log_prob(value)
        +entropy()
    }
    
    class Distribution {
        <<interface>>
        +sample_and_logprob()
        +rsample_and_logprob()
        +mle_estimate()
        +get_diagnostics()
    }
    
    class TorchDistributionWrapper {
        -distribution
        +sample()
        +rsample()
        +log_prob(value)
    }
    
    class Delta {
        -value
        +sample()
        +rsample()
        +mean
    }
    
    class TanhNormal {
        -normal_mean
        -normal_std
        -normal
        +sample()
        +rsample()
        +log_prob(value, pre_tanh_value)
    }
    
    class MultivariateDiagonalNormal {
        +get_diagnostics()
        +sample()
        +rsample()
    }
    
    TorchDistribution <|-- Distribution
    Distribution <|-- TorchDistributionWrapper
    Distribution <|-- Delta
    Distribution <|-- TanhNormal
    TorchDistributionWrapper <|-- MultivariateDiagonalNormal
```

Sources: [rlkit/torch/distributions.py:17-32](), [rlkit/torch/distributions.py:95-117](), [rlkit/torch/distributions.py:312-438]()

### 2.1 Key Distributions

The most important distributions in RLkit include:

1. **Delta**: A deterministic distribution that always returns the same value
   
2. **TanhNormal**: Represents a distribution where:
   - Z ~ Normal(mean, std)
   - X = tanh(Z)
   
   This distribution is widely used in algorithms like SAC, as it naturally bounds the action space to [-1, 1].

3. **MultivariateDiagonalNormal**: A multivariate normal with diagonal covariance matrix, commonly used in continuous action spaces.

Sources: [rlkit/torch/distributions.py:152-176]()

## 3. Exploration Strategies

Exploration strategies encourage agents to explore the state space by adding noise or randomness to the policy's actions. RLkit implements a flexible hierarchy of exploration strategies.

```mermaid
classDiagram
    class ExplorationStrategy {
        <<interface>>
        +get_action(t, observation, policy)
        +reset()
    }
    
    class RawExplorationStrategy {
        <<interface>>
        +get_action_from_raw_action(action)
        +get_action(t, policy, observation)
        +reset()
    }
    
    class OUStrategy {
        -mu
        -theta
        -sigma
        -state
        +reset()
        +evolve_state()
        +get_action_from_raw_action(action, t)
    }
    
    class GaussianAndEpsilonStrategy {
        -epsilon
        -max_sigma
        -min_sigma
        -decay_period
        +get_action_from_raw_action(action, t)
    }
    
    ExplorationStrategy <|-- RawExplorationStrategy
    RawExplorationStrategy <|-- OUStrategy
    RawExplorationStrategy <|-- GaussianAndEpsilonStrategy
```

Sources: [rlkit/exploration_strategies/base.py:6-26](), [rlkit/exploration_strategies/ou_strategy.py:7-59](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:6-32]()

### 3.1 Base Exploration Classes

1. **ExplorationStrategy**: The interface for all exploration strategies
2. **RawExplorationStrategy**: Modifies raw actions from policies

Sources: [rlkit/exploration_strategies/base.py:6-26]()

### 3.2 Specific Exploration Strategies

#### 3.2.1 Ornstein-Uhlenbeck Process (OU)

The OU strategy adds time-correlated noise following the stochastic differential equation:
```
dxt = theta*(mu - xt)*dt + sigma*dWt
```

This strategy is particularly useful for continuous control tasks as it produces temporally correlated exploration, which can be more effective than uncorrelated noise.

```python
# Key parameters:
# - mu: Mean of the OU process (typically 0)
# - theta: Rate of mean reversion
# - sigma: Scale of the noise
# - decay_period: Number of steps over which to decay noise
```

Sources: [rlkit/exploration_strategies/ou_strategy.py:7-59]()

#### 3.2.2 Gaussian and Epsilon Strategy

This strategy combines two common exploration approaches:
1. With probability `epsilon`, take a completely random action
2. With probability `1-epsilon`, add Gaussian noise to the policy's action

The Gaussian noise scales down over time according to the decay period, allowing for more exploration early in training and more exploitation later.

Sources: [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:6-32]()

## 4. Integration with RL Algorithms

Policies and exploration strategies are integrated into RL algorithms through a wrapper pattern using `PolicyWrappedWithExplorationStrategy`. This allows for separate evaluation and exploration policies.

```mermaid
flowchart TD
    subgraph "Training Loop"
        init["Initialize Networks"]
        create_policies["Create Policy and Exploration Policy"]
        collect["Collect Data with Exploration"]
        train["Train Policy"]
        evaluate["Evaluate without Exploration"]
        
        init --> create_policies
        create_policies --> collect
        collect --> train
        train --> evaluate
        evaluate --> collect
    end
    
    subgraph "Policy Creation"
        base_policy["Create Base Policy (e.g., TanhMlpPolicy)"]
        wrap["Wrap with Exploration Strategy"]
        exploration["Use for Exploration"]
        evaluation["Use Base Policy for Evaluation"]
        
        base_policy --> wrap
        wrap --> exploration
        base_policy --> evaluation
    end
```

### 4.1 Example Integration

The following example demonstrates how policies and exploration strategies are used together in the Hindsight Experience Replay (HER) implementation with TD3:

```python
# Create base policy
policy = TanhMlpPolicy(
    input_size=obs_dim + goal_dim,
    output_size=action_dim,
    hidden_sizes=[400, 300],
)

# Create exploration strategy
es = GaussianAndEpsilonStrategy(
    action_space=expl_env.action_space,
    max_sigma=.2,
    min_sigma=.2,  # constant sigma
    epsilon=.3,
)

# Wrap policy with exploration strategy
expl_policy = PolicyWrappedWithExplorationStrategy(
    exploration_strategy=es,
    policy=policy,
)

# Use exploration policy for data collection
expl_path_collector = GoalConditionedPathCollector(
    expl_env,
    expl_policy,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)

# Use base policy for evaluation
eval_path_collector = GoalConditionedPathCollector(
    eval_env,
    policy,  # Note: unwrapped policy
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:33-105]()

## 5. Advanced Policy Usage

### 5.1 Meta-Reinforcement Learning Policies

RLkit includes special policies for meta-reinforcement learning, such as those used in the PEARL algorithm. These policies condition on task embeddings learned from context data.

The PEARL policy differs from standard policies in that it:
1. Takes both observations and task embeddings as input
2. Learns to adapt to different tasks by using context information
3. Often involves more complex probabilistic modeling

Here's an example of how the PEARL policy is trained:

```python
# Training involves:
# 1. Inferring task embeddings from context
# 2. Using those embeddings to condition the policy
action_distrib, p_z, task_z_with_grad = self.agent(
    obs, context, return_latent_posterior_and_task_z=True,
)
new_actions, log_pi, pre_tanh_value = (
    action_distrib.rsample_logprob_and_pretanh()
)
```

Sources: [rlkit/torch/smac/pearl.py:168-187]()

### 5.2 Replay Buffers and Policy Interactions

Replay buffers store transitions (state, action, reward, next_state) generated by policies for later training. The interaction between policies and replay buffers is crucial for off-policy algorithms.

```python
# Simplified interaction flow:
# 1. Policy generates actions
# 2. Environment returns next states and rewards
# 3. Transitions are stored in replay buffer
# 4. Policy is trained on batches from the buffer

# Adding a sample to the replay buffer
self._observations[self._top] = observation
self._actions[self._top] = action
self._rewards[self._top] = reward
self._terminals[self._top] = terminal
self._next_obs[self._top] = next_observation
```

Sources: [rlkit/data_management/simple_replay_buffer.py:45-56]()

## 6. Summary

In RLkit, policies and exploration strategies form the core components that determine how an agent interacts with its environment:

1. **Policies** map observations to actions through various architectures (MLPs, probabilistic models)
2. **Exploration strategies** add controlled randomness to encourage state-space exploration
3. The combination of policies and exploration strategies allows for the balance between exploration and exploitation
4. Different RL algorithms use specific policies and exploration strategies suited to their needs

The modular design allows for easy swapping of components and experimentation with different configurations without changing the core algorithm structure.

---

