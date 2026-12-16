<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · page 4 Reinforcement Learning · fetched 2026-11-17 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/rl/actor_critic.py](trax/rl/actor_critic.py)
- [trax/rl/actor_critic_joint.py](trax/rl/actor_critic_joint.py)
- [trax/rl/actor_critic_joint_test.py](trax/rl/actor_critic_joint_test.py)
- [trax/rl/actor_critic_test.py](trax/rl/actor_critic_test.py)
- [trax/rl/atari_test.py](trax/rl/atari_test.py)
- [trax/rl/configs/light_cartpole.gin](trax/rl/configs/light_cartpole.gin)
- [trax/rl/distributions.py](trax/rl/distributions.py)
- [trax/rl/distributions_test.py](trax/rl/distributions_test.py)
- [trax/rl/rl_layers.py](trax/rl/rl_layers.py)
- [trax/rl/task.py](trax/rl/task.py)
- [trax/rl/task_test.py](trax/rl/task_test.py)
- [trax/rl/training.py](trax/rl/training.py)
- [trax/rl/training_test.py](trax/rl/training_test.py)

</details>



## Overview

This document covers the reinforcement learning (RL) capabilities in Trax, a deep learning library focused on clear code and speed. Trax's RL system provides implementations of standard reinforcement learning algorithms, abstractions for creating new algorithms, and utilities for training agents in various environments.

The RL system in Trax is designed for research flexibility while maintaining production-quality implementations of common algorithms like Policy Gradient, Advantage Actor-Critic (A2C), Proximal Policy Optimization (PPO), and Deep Q-Networks (DQN).

For information about the general Trax architecture, see [Core Architecture](#2). For model-specific documentation, see [Models](#3).

## RL System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Main Components"
        A["RLTask"] --> B["Agent"]
        B --> C1["PolicyAgent"]
        B --> C2["ValueAgent"]
        C1 --> D1["PolicyGradient"]
        C1 --> D2["LoopPolicyAgent"]
        D2 --> E1["ExpertIteration"]
        C1 --> F1["ActorCriticAgent"]
        F1 --> G1["A2C"]
        F1 --> G2["PPO"]
        F1 --> G3["SamplingAWR"]
        B --> F2["ActorCriticJointAgent"]
        F2 --> H1["PPOJoint"]
        F2 --> H2["A2CJoint"]
        F2 --> H3["AWRJoint"]
        C2 --> I["DQN"]
    end

    subgraph "Supporting Components"
        J["Distribution"] --> J1["Categorical"]
        J --> J2["Gaussian"]
        K["Trajectory"]
        L["TimeStepBatch"]
        M["RL Layers"]
    end

    A -.-> K
    B -.-> J
    B -.-> M
```

**Diagram: Trax RL System Components**

Sources: [trax/rl/training.py:45-283](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/actor_critic.py:41-436](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py), [trax/rl/actor_critic_joint.py:33-168](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py), [trax/rl/task.py:346-646](https://github.com/google/trax/blob/master/trax/rl/task.py)

### Data Flow in RL Training

```mermaid
sequenceDiagram
    participant Task as RLTask
    participant Agent as Agent
    participant Environment as Environment
    participant Model as Policy/Value Model
    participant Trainer as Trainer

    Task->>Environment: create/wrap
    Agent->>Task: initialize(task)
    
    loop Training Epochs
        Agent->>Task: collect_trajectories(policy)
        Task->>Environment: play episodes
        Environment->>Task: observations, rewards, dones
        Task->>Task: calculate_returns(gamma)
        Task->>Agent: trajectories
        
        Agent->>Agent: create training batches
        Agent->>Trainer: train_epoch(batches)
        Trainer->>Model: update weights
        Agent->>Task: evaluate policy
    end
```

**Diagram: RL Training Flow**

Sources: [trax/rl/training.py:207-279](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/task.py:588-646](https://github.com/google/trax/blob/master/trax/rl/task.py)

## Core Components

### RLTask

The `RLTask` class is the foundation for interfacing with reinforcement learning environments. It wraps a Gym environment or a DeepMind suite environment and provides methods for collecting trajectories, calculating returns, and managing trajectory data.

Key capabilities:
- Environment creation and wrapping
- Trajectory collection with customizable policies
- Return calculation with discounting
- Trajectory batching for training
- Trajectory slicing and streaming for minibatch learning

```python
# Example of RLTask instantiation
task = RLTask(
    env="CartPole-v0",      # Gym environment id
    initial_trajectories=1000,  # Initial random trajectories
    gamma=0.99,             # Discount factor
    max_steps=200           # Maximum episode length
)
```

Sources: [trax/rl/task.py:346-453](https://github.com/google/trax/blob/master/trax/rl/task.py), [trax/rl/configs/light_cartpole.gin:65-70](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

### Trajectory

The `Trajectory` class represents a sequence of interactions with an environment, storing observations, actions, rewards, and other information. It provides methods for extending, calculating returns, and converting to numpy arrays for training.

Key features:
- Storage of timestep information (observations, actions, rewards, etc.)
- Methods for extending with new timesteps
- Return calculation with discounting
- Conversion to numpy arrays for training
- Utilities for trajectory slicing and prefixing/suffixing

Sources: [trax/rl/task.py:77-237](https://github.com/google/trax/blob/master/trax/rl/task.py)

### TimeStepBatch

The `TimeStepBatch` is a named tuple that stores batches of timestep information, which can be used for training agents. It includes:

- `observation`: Observations from the environment
- `action`: Actions taken by the agent
- `reward`: Rewards received
- `done`: Whether the episode ended
- `mask`: Padding mask for variable-length trajectories
- `dist_inputs`: Parameters of the policy distribution
- `env_info`: Additional environment information
- `return_`: Discounted returns

Sources: [trax/rl/task.py:30-54](https://github.com/google/trax/blob/master/trax/rl/task.py)

## Agent Base Classes

### Agent

The `Agent` class is the base class for all reinforcement learning agents in Trax. It provides common functionality for interacting with environments, collecting trajectories, and managing training.

Key methods and properties:
- `policy`: Method for sampling actions from the agent's policy
- `train_epoch`: Method for training the agent for one epoch
- `run`: Method for running the agent for multiple epochs
- `collect_trajectories`: Method for collecting trajectories using the agent's policy

Sources: [trax/rl/training.py:45-282](https://github.com/google/trax/blob/master/trax/rl/training.py)

### PolicyAgent

`PolicyAgent` extends the `Agent` class for policy-based methods. It manages a policy model that is trained to maximize expected returns.

Key attributes:
- `policy_model`: Neural network model for the policy
- `policy_optimizer`: Optimizer for training the policy
- `policy_batch_size`: Batch size for policy training
- `policy_train_steps_per_epoch`: Number of training steps per epoch

Methods:
- `policy_batches_stream`: Creates batches for policy training
- `policy_loss`: Computes the policy loss

Sources: [trax/rl/training.py:285-412](https://github.com/google/trax/blob/master/trax/rl/training.py)

### ValueAgent

`ValueAgent` extends the `Agent` class for value-based methods. It manages a value function model that approximates the expected returns.

Key attributes:
- `value_model`: Neural network model for the value function
- `value_optimizer`: Optimizer for training the value function
- `value_batch_size`: Batch size for value function training
- `value_train_steps_per_epoch`: Number of training steps per epoch

Methods:
- `value_batches_stream`: Creates batches for value function training
- `value_loss`: Computes the value function loss

Sources: [trax/rl/training.py:768-936](https://github.com/google/trax/blob/master/trax/rl/training.py)

## Actor-Critic Implementations

### ActorCriticAgent

The `ActorCriticAgent` class extends `PolicyAgent` to implement actor-critic methods, which use both a policy (actor) and a value function (critic) model.

Key attributes:
- `value_model`: Neural network model for the value function
- `policy_model`: Neural network model for the policy function
- `advantage_estimator`: Method for estimating advantages

The agent coordinates the training of both models, often sharing parameters between them for efficiency.

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

```mermaid
graph TD
    subgraph "ActorCriticAgent Structure"
        A["ActorCriticAgent"] --> B["Policy Network"]
        A --> C["Value Network"]
        D["Trajectory Batch Stream"] --> E["Policy Batches"]
        D --> F["Value Batches"]
        E --> B
        F --> C
        G["Advantage Estimator"] --> E
        C --> G
    end
```

**Diagram: Actor-Critic Agent Architecture**

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

### AdvantageBasedActorCriticAgent

This class extends `ActorCriticAgent` to provide a base for advantage-based actor-critic methods like A2C and PPO. It adds:

- Advantage normalization options
- Advantage estimation methods
- Support for different advantage calculation algorithms (TD-λ, Monte Carlo)

Sources: [trax/rl/actor_critic.py:478-596](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py)

### Specific Actor-Critic Implementations

1. **A2C (Advantage Actor-Critic)**
   - Implements synchronous advantage actor-critic
   - Uses policy gradients with a baseline value function
   - Supports various advantage estimators like TD-λ

2. **PPO (Proximal Policy Optimization)**
   - Implements PPO with clipped objective function
   - Adds trust region optimization through probability ratio clipping
   - Supports entropy regularization for exploration

3. **AWR (Advantage Weighted Regression)**
   - Implements AWR with weighted policy updates
   - Uses an exponential transformation of advantages as weights
   - Supports various batch preparation strategies

Sources: [trax/rl/actor_critic.py:41-446](https://github.com/google/trax/blob/master/trax/rl/actor_critic.py), [trax/rl/configs/light_cartpole.gin:102-138](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

## Policy-Based Implementations

### PolicyGradient

The `PolicyGradient` class implements the basic policy gradient algorithm (REINFORCE), which updates a policy model based on the returns of collected trajectories.

Key features:
- Monte Carlo return estimation
- Simple baseline for variance reduction
- Advantage normalization for stable learning

Sources: [trax/rl/training.py:563-607](https://github.com/google/trax/blob/master/trax/rl/training.py), [trax/rl/configs/light_cartpole.gin:76-82](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

### ExpertIteration

The `ExpertIteration` class implements a form of policy iteration where an expert policy (often a more computationally intensive or better-performing variant of the policy being trained) is used to provide demonstrations. The agent then learns to mimic the expert's behavior on successful trajectories.

Key features:
- Expert policy for generating demonstrations
- Filtering trajectories based on performance
- Quantile-based filtering of trajectories

Sources: [trax/rl/training.py:635-708](https://github.com/google/trax/blob/master/trax/rl/training.py)

## Joint Actor-Critic Implementations

Joint actor-critic agents use a single network to represent both the policy and value functions, often sharing parameters between them.

### ActorCriticJointAgent

The base class for joint actor-critic agents, managing a single network with multiple outputs for both policy and value estimation.

Key methods and attributes:
- `joint_model`: Neural network producing both policy and value outputs
- `joint_loss`: Loss function combining policy and value losses
- `batches_stream`: Method for generating training batches

Sources: [trax/rl/actor_critic_joint.py:33-194](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

### PPOJoint

Implements PPO using a joint policy-value network. Features:
- Clipped surrogate objective
- Value function loss
- Entropy regularization
- Advantage normalization

Sources: [trax/rl/actor_critic_joint.py:208-456](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

### A2CJoint

Implements A2C using a joint policy-value network. Features:
- Policy gradient with value baseline
- Entropy regularization
- Advantage normalization

Sources: [trax/rl/actor_critic_joint.py:458-582](https://github.com/google/trax/blob/master/trax/rl/actor_critic_joint.py)

## Distributions and Action Sampling

The RL system includes implementations of probability distributions for sampling actions in different types of environments.

### Distribution Base Class

The `Distribution` abstract class defines the interface for all probability distributions used in RL:
- `sample`: Samples actions from the distribution
- `log_prob`: Computes the log probability of actions
- `n_inputs`: The number of parameters required by the distribution

Sources: [trax/rl/distributions.py:26-69](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

### Categorical Distribution

Used for discrete action spaces (e.g., Gym's `Discrete` and `MultiDiscrete` spaces):
- Parameterized by logits
- Supports temperature-based sampling
- Handles multi-discrete action spaces

Sources: [trax/rl/distributions.py:71-114](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

### Gaussian Distribution

Used for continuous action spaces (e.g., Gym's `Box` space):
- Parameterized by mean and standard deviation
- Supports fixed, shared, or per-dimension standard deviations
- Includes temperature scaling for exploration

Sources: [trax/rl/distributions.py:117-195](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

```mermaid
graph TD
    subgraph "Action Distribution System"
        A["Distribution<br>Abstract Base Class"] --> B["Categorical<br>for Discrete Actions"]
        A --> C["Gaussian<br>for Continuous Actions"]
        
        D["create_distribution()"] --> E["gym.spaces.Discrete"]
        D --> F["gym.spaces.MultiDiscrete"]
        D --> G["gym.spaces.Box"]
        
        E --> B
        F --> B
        G --> C
    end
```

**Diagram: Distribution Classes**

Sources: [trax/rl/distributions.py:26-215](https://github.com/google/trax/blob/master/trax/rl/distributions.py)

## Training Loop and Integration

Trax's RL system integrates with the Trax training infrastructure for model updates. This integration happens through the `Trainer` class and specialized policy and value tasks.

### Agent Training Loop

```mermaid
graph TB
    subgraph "Agent.run()"
        A["Initialize Agent"] --> B["Collect Trajectories"]
        B --> C["Create Training Batches"]
        C --> D["Train Policy/Value Models"]
        D --> E["Evaluate Agent"]
        E --> F["Save Checkpoint"]
        F --> G["Next Epoch?"]
        G -->|Yes| B
        G -->|No| H["End Training"]
    end
```

**Diagram: Agent Training Loop**

Sources: [trax/rl/training.py:207-279](https://github.com/google/trax/blob/master/trax/rl/training.py)

### Configuration with Gin

Trax's RL system uses Gin for configuration, allowing for flexible experiment specification without code changes:

```python
# Sample Gin configuration for PPO
PPO.value_model = @trax.models.Value
PPO.value_optimizer = @trax.optimizers.Adam
PPO.value_batch_size = 32
PPO.value_train_steps_per_epoch = 10
PPO.policy_model = @trax.models.Policy
PPO.policy_optimizer = @trax.optimizers.Adam
PPO.policy_batch_size = 32
PPO.advantage_estimator = @trax.rl.advantages.td_lambda
PPO.n_trajectories_per_epoch = 50
```

Sources: [trax/rl/configs/light_cartpole.gin:84-102](https://github.com/google/trax/blob/master/trax/rl/configs/light_cartpole.gin)

## Common Usage Patterns

### Basic Training Loop

```python
# 1. Create an RL task
task = RLTask("CartPole-v0", initial_trajectories=100, max_steps=200)

# 2. Create an agent
agent = PPO(
    task,
    policy_model=models.Policy,
    value_model=models.Value,
    policy_optimizer=optimizers.Adam,
    value_optimizer=optimizers.Adam,
    policy_batch_size=32,
    value_batch_size=32,
    n_trajectories_per_epoch=10
)

# 3. Train the agent
agent.run(n_epochs=100)
```

### Custom Policy and Value Networks

```python
# Define a custom body function
def custom_body(mode):
    return tl.Serial(
        tl.Dense(64), 
        tl.Relu(), 
        tl.Dense(64), 
        tl.Relu()
    )

# Create policy and value models with the custom body
policy_model = functools.partial(models.Policy, body=custom_body)
value_model = functools.partial(models.Value, body=custom_body)

# Create the agent with custom models
agent = ActorCriticAgent(
    task,
    policy_model=policy_model,
    value_model=value_model,
    # Other parameters...
)
```

## Conclusion

Trax's reinforcement learning system provides a comprehensive set of tools for implementing and training RL agents. The modular design allows for easy extension and experimentation with different algorithms, models, and environments.

The key strengths of the system include:
- Clean separation of environment interaction, agent logic, and model training
- Support for both discrete and continuous action spaces
- Implementations of popular algorithms like PPO, A2C, and DQN
- Integration with Trax's fast neural network training infrastructure
- Flexible configuration through Gin

Researchers and practitioners can use this system as a foundation for developing and evaluating new reinforcement learning algorithms and applications.

---

