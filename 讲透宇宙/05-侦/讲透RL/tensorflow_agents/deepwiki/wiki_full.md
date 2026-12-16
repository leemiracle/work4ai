# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb](docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb)
- [docs/tutorials/1_dqn_tutorial.ipynb](docs/tutorials/1_dqn_tutorial.ipynb)
- [docs/tutorials/2_environments_tutorial.ipynb](docs/tutorials/2_environments_tutorial.ipynb)
- [docs/tutorials/3_policies_tutorial.ipynb](docs/tutorials/3_policies_tutorial.ipynb)
- [docs/tutorials/4_drivers_tutorial.ipynb](docs/tutorials/4_drivers_tutorial.ipynb)
- [docs/tutorials/5_replay_buffers_tutorial.ipynb](docs/tutorials/5_replay_buffers_tutorial.ipynb)
- [docs/tutorials/6_reinforce_tutorial.ipynb](docs/tutorials/6_reinforce_tutorial.ipynb)
- [docs/tutorials/7_SAC_minitaur_tutorial.ipynb](docs/tutorials/7_SAC_minitaur_tutorial.ipynb)
- [docs/tutorials/8_networks_tutorial.ipynb](docs/tutorials/8_networks_tutorial.ipynb)
- [docs/tutorials/9_c51_tutorial.ipynb](docs/tutorials/9_c51_tutorial.ipynb)
- [docs/tutorials/bandits_tutorial.ipynb](docs/tutorials/bandits_tutorial.ipynb)
- [docs/tutorials/per_arm_bandits_tutorial.ipynb](docs/tutorials/per_arm_bandits_tutorial.ipynb)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



TF-Agents is a reliable, scalable, and easy-to-use TensorFlow library designed specifically for Reinforcement Learning (RL) and Contextual Bandits problems. It offers a comprehensive set of components that facilitate the implementation, deployment, and testing of RL algorithms.

This page provides a high-level overview of the TF-Agents library, explaining its core components, architecture, and typical usage patterns. For more detailed information about specific components, please refer to their respective wiki pages.

## Purpose and Scope

TF-Agents aims to make reinforcement learning more accessible and practical by providing:

- Well-tested, modular components that can be easily modified and extended
- Implementation of standard RL algorithms like DQN, PPO, SAC, and more
- Support for both Python and TensorFlow execution
- Tools for training, evaluation, and deployment
- Integration with standard environments like OpenAI Gym

## Core Architecture

TF-Agents is built around several key abstractions that work together to implement reinforcement learning algorithms.

```mermaid
graph TD
    subgraph "Core RL Loop"
        Agent["Agent"] --> Policy["Policy"]
        Agent --> ReplayBuffer["Replay Buffer"]
        
        Policy --> Network["Network"]
        Driver["Driver"] --> Environment["Environment"]
        Driver --> Policy
        Driver --> Observer["Observer"]
        
        Observer --> ReplayBuffer
        
        Environment --> TimeStep["TimeStep"]
        Policy --> TimeStep
        Policy --> PolicyStep["PolicyStep"]
        
        TensorSpec["Specs"] --> Environment
        TensorSpec --> Network
        TensorSpec --> Agent
        
        Trajectory["Data Structures"] --> ReplayBuffer
    end
    
    style Agent fill:#fff,stroke:#333,stroke-width:2px
    style Policy fill:#fff,stroke:#333,stroke-width:2px
    style Network fill:#fff,stroke:#333,stroke-width:2px
    style Driver fill:#fff,stroke:#333,stroke-width:2px
    style Environment fill:#fff,stroke:#333,stroke-width:2px
    style ReplayBuffer fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [setup.py](setup.py), [README.md](README.md), [docs/overview.md](docs/overview.md)

### Key Components

#### Agents

Agents are the core entities in TF-Agents that implement specific reinforcement learning algorithms. Each agent contains a policy and learning mechanisms.

```mermaid
graph TD
    TFAgent["TFAgent"] --> SacAgent["SacAgent"]
    TFAgent --> DdpgAgent["DdpgAgent"]
    TFAgent --> PpoAgent["PPOAgent"]
    TFAgent --> DqnAgent["DqnAgent"]
    TFAgent --> ReinforceAgent["ReinforceAgent"]
    TFAgent --> CqlSacAgent["CqlSacAgent"]
    
    TFAgent --> BanditAgent["BanditAgent"]
    BanditAgent --> GreedyRewardPredictionAgent["GreedyRewardPredictionAgent"]
    BanditAgent --> NeuralLinUCBAgent["NeuralLinUCBAgent"]
    
    style TFAgent fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/1_dqn_tutorial.ipynb](docs/tutorials/1_dqn_tutorial.ipynb), [docs/tutorials/6_reinforce_tutorial.ipynb](docs/tutorials/6_reinforce_tutorial.ipynb), [docs/tutorials/7_SAC_minitaur_tutorial.ipynb](docs/tutorials/7_SAC_minitaur_tutorial.ipynb)

#### Environments

Environments represent the problem to be solved. They provide observations and rewards in response to agent actions.

```mermaid
graph TD
    PyEnvironment["PyEnvironment"] --> PyEnvironmentWrapper["PyEnvironmentBaseWrapper"]
    PyEnvironment --> RandomPyEnvironment["RandomPyEnvironment"]
    
    PyEnvironmentWrapper --> TimeLimit["TimeLimit"]
    PyEnvironmentWrapper --> ActionRepeat["ActionRepeat"]
    PyEnvironmentWrapper --> OtherWrappers["Other Wrappers"]
    
    PyEnvironment --> BatchedPyEnvironment["BatchedPyEnvironment"]
    PyEnvironment --> ParallelPyEnvironment["ParallelPyEnvironment"]
    
    TFEnvironment["TFEnvironment"] --> TFPyEnvironment["TFPyEnvironment"]
    
    PyEnvironment --> GymWrapper["GymWrapper"]
    
    TFPyEnvironment --> PyEnvironment
    
    style PyEnvironment fill:#fff,stroke:#333,stroke-width:2px
    style TFEnvironment fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/2_environments_tutorial.ipynb](docs/tutorials/2_environments_tutorial.ipynb)

#### Policies

Policies define how agents select actions based on observations from the environment.

```mermaid
graph TD
    TFPolicy["TFPolicy"] --> QPolicy["QPolicy"]
    TFPolicy --> EpsilonGreedyPolicy["EpsilonGreedyPolicy"]
    TFPolicy --> GreedyPolicy["GreedyPolicy"]
    TFPolicy --> RandomTFPolicy["RandomTFPolicy"]
    TFPolicy --> PPOPolicy["PPOPolicy"]
    
    PyPolicy["PyPolicy"] --> PyTFEagerPolicy["PyTFEagerPolicy"]
    PyTFEagerPolicy --> SavedModelPyTFEagerPolicy["SavedModelPyTFEagerPolicy"]
    
    PolicySaver["PolicySaver"] --> SavedModel["SavedModel"]
    
    style TFPolicy fill:#fff,stroke:#333,stroke-width:2px
    style PolicySaver fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/3_policies_tutorial.ipynb](docs/tutorials/3_policies_tutorial.ipynb), [docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb](docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb)

#### Networks

Networks are neural network models that learn to predict actions, values, or action distributions based on observations.

```mermaid
graph TD
    Network["Network"] --> EncodingNetwork["EncodingNetwork"]
    Network --> DistributionNetwork["DistributionNetwork"]
    
    EncodingNetwork --> QNetwork["QNetwork"]
    EncodingNetwork --> ActorNetwork["ActorNetwork"]
    EncodingNetwork --> CriticNetwork["CriticNetwork"]
    EncodingNetwork --> ValueNetwork["ValueNetwork"]
    
    QNetwork --> CategoricalQNetwork["CategoricalQNetwork"]
    
    ActorNetwork --> ActorDistributionNetwork["ActorDistributionNetwork"]
    
    style Network fill:#fff,stroke:#333,stroke-width:2px
    style EncodingNetwork fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/8_networks_tutorial.ipynb](docs/tutorials/8_networks_tutorial.ipynb), [docs/tutorials/9_c51_tutorial.ipynb](docs/tutorials/9_c51_tutorial.ipynb)

#### Replay Buffers

Replay buffers store experience data (observations, actions, rewards) that agents can sample for training.

```mermaid
graph TD
    ReplayBuffer["ReplayBuffer"] --> TFUniformReplayBuffer["TFUniformReplayBuffer"]
    ReplayBuffer --> ReverbReplayBuffer["ReverbReplayBuffer"]
    
    Observer["Observer"] --> ReverbAddEpisodeObserver["ReverbAddEpisodeObserver"]
    Observer --> ReverbAddTrajectoryObserver["ReverbAddTrajectoryObserver"]
    
    ReverbReplayBuffer --> ReverbServer["Reverb Server"]
    ReverbAddEpisodeObserver --> ReverbServer
    ReverbAddTrajectoryObserver --> ReverbServer
    
    ReverbReplayBuffer --> Dataset["tf.data.Dataset"]
    TFUniformReplayBuffer --> Dataset
    
    style ReplayBuffer fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/5_replay_buffers_tutorial.ipynb](docs/tutorials/5_replay_buffers_tutorial.ipynb)

#### Drivers

Drivers manage the interaction between an agent's policy and the environment, collecting data for training.

```mermaid
graph TD
    Driver["Driver"] --> PyDriver["PyDriver"]
    Driver --> TFDriver["TFDriver"]
    
    PyDriver --> DynamicStepDriver["DynamicStepDriver"]
    PyDriver --> DynamicEpisodeDriver["DynamicEpisodeDriver"]
    
    TFDriver --> TFDynamicStepDriver["TFDynamicStepDriver"]
    TFDriver --> TFDynamicEpisodeDriver["TFDynamicEpisodeDriver"]
    
    style Driver fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/tutorials/4_drivers_tutorial.ipynb](docs/tutorials/4_drivers_tutorial.ipynb)

## Data Flow in TF-Agents

The following diagram illustrates how data flows between the different components during training:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Pol as Policy
    participant Drv as Driver
    participant Obs as Observer
    participant RB as Replay Buffer
    participant Agt as Agent
    
    Env->>Pol: TimeStep(observation)
    Pol->>Drv: PolicyStep(action)
    Drv->>Env: action
    Env->>Drv: TimeStep(next_observation, reward)
    Drv->>Obs: Trajectory
    Obs->>RB: add_batch(Trajectory)
    
    loop Training
        Agt->>RB: get_next()
        RB->>Agt: sample batch
        Agt->>Agt: train(experience)
        Agt->>Pol: update policy
    end
```

Sources: [docs/tutorials/1_dqn_tutorial.ipynb](docs/tutorials/1_dqn_tutorial.ipynb), [docs/tutorials/7_SAC_minitaur_tutorial.ipynb](docs/tutorials/7_SAC_minitaur_tutorial.ipynb)

## Core Data Structures

TF-Agents uses several key data structures to represent the information flowing through the system:

### TimeStep

A `TimeStep` contains information about the current state of the environment:

```
TimeStep(step_type, reward, discount, observation)
```

- `step_type`: FIRST, MID, or LAST step in an episode
- `observation`: The observation from the environment
- `reward`: The reward for the previous action (None for FIRST)
- `discount`: The discount factor to apply to future rewards

### PolicyStep

A `PolicyStep` contains the output of a policy:

```
PolicyStep(action, state, info)
```

- `action`: The action to take in the environment
- `state`: Internal state for stateful policies (e.g., RNN states)
- `info`: Additional information (e.g., log probabilities)

### Trajectory

A `Trajectory` combines information from a `TimeStep` and a `PolicyStep`:

```
Trajectory(step_type, observation, action, policy_info, 
           next_step_type, reward, discount)
```

This represents a transition from one state to another.

Sources: [docs/tutorials/1_dqn_tutorial.ipynb](docs/tutorials/1_dqn_tutorial.ipynb), [docs/tutorials/2_environments_tutorial.ipynb](docs/tutorials/2_environments_tutorial.ipynb), [docs/tutorials/3_policies_tutorial.ipynb](docs/tutorials/3_policies_tutorial.ipynb)

## Supported Algorithms

TF-Agents includes implementations of several popular reinforcement learning algorithms:

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| DQN | Deep Q-Network | Discrete action spaces |
| DDPG | Deep Deterministic Policy Gradient | Continuous action spaces |
| TD3 | Twin Delayed DDPG | Improved DDPG |
| SAC | Soft Actor-Critic | Continuous action spaces with exploration |
| PPO | Proximal Policy Optimization | General purpose, stable learning |
| REINFORCE | Policy Gradient | Simple policy gradient method |
| C51/Rainbow | Categorical DQN | Distributional RL |
| CQL | Conservative Q-Learning | Offline RL |

TF-Agents also provides a suite of multi-armed bandit algorithms:

| Algorithm | Description | 
|-----------|-------------|
| Neural ε-Greedy | Neural network with exploration |
| Neural LinUCB | Linear UCB with neural network |
| Thompson Sampling | Bayesian approach using dropout |

Sources: [README.md](README.md), [docs/tutorials/9_c51_tutorial.ipynb](docs/tutorials/9_c51_tutorial.ipynb), [docs/tutorials/bandits_tutorial.ipynb](docs/tutorials/bandits_tutorial.ipynb), [docs/tutorials/per_arm_bandits_tutorial.ipynb](docs/tutorials/per_arm_bandits_tutorial.ipynb)

## Installation and Versions

TF-Agents can be installed via pip:

```
pip install tf-agents[reverb]
```

For using TF-Agents with TensorFlow:

```
export TF_USE_LEGACY_KERAS=1  # Use keras-2
```

The library has both stable releases and nightly builds. Current stable version: 0.20.0

Sources: [setup.py](setup.py), [tf_agents/version.py](tf_agents/version.py), [README.md](README.md), [docs/overview.md](docs/overview.md)

## Getting Started

To get started with TF-Agents, you would typically:

1. Create an environment
2. Define a network
3. Create an agent with the network
4. Create a replay buffer
5. Create a driver to collect experience
6. Train the agent by sampling from the replay buffer

The [DQN tutorial](docs/tutorials/1_dqn_tutorial.ipynb) provides a complete example of this workflow.

## Summary

TF-Agents provides a comprehensive set of tools for reinforcement learning research and applications. Its modular design makes it easy to swap out components and experiment with different algorithms, environments, and network architectures. The library supports both TensorFlow and Python implementations, offering flexibility for development and deployment.

For more information on specific components, please refer to their respective wiki pages.

Sources: [README.md](README.md), [docs/overview.md](docs/overview.md)

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/data_converter.py](tf_agents/agents/data_converter.py)
- [tf_agents/agents/data_converter_test.py](tf_agents/agents/data_converter_test.py)
- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)
- [tf_agents/trajectories/policy_step.py](tf_agents/trajectories/policy_step.py)
- [tf_agents/trajectories/time_step.py](tf_agents/trajectories/time_step.py)
- [tf_agents/trajectories/time_step_test.py](tf_agents/trajectories/time_step_test.py)
- [tf_agents/trajectories/trajectory.py](tf_agents/trajectories/trajectory.py)
- [tf_agents/trajectories/trajectory_test.py](tf_agents/trajectories/trajectory_test.py)
- [tf_agents/typing/types.py](tf_agents/typing/types.py)
- [tf_agents/utils/value_ops.py](tf_agents/utils/value_ops.py)
- [tf_agents/utils/value_ops_test.py](tf_agents/utils/value_ops_test.py)

</details>



This page provides a high-level explanation of the fundamental abstractions in TF-Agents. Understanding these core concepts is essential for implementing reinforcement learning solutions using the library. For detailed information about specific components, see their dedicated pages linked throughout this document.

## Reinforcement Learning Overview

TF-Agents implements the standard reinforcement learning framework, where an agent learns to interact with an environment by selecting actions that maximize cumulative rewards. The following diagram illustrates this basic loop:

```mermaid
flowchart LR
    Agent --> Policy
    Policy -- "action" --> Environment
    Environment -- "observation, reward" --> Agent
```

The reinforcement learning process involves continuous interaction between an agent and environment, with data flowing between components in a specific format.

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/policy_step.py:31-76]()
- [tf_agents/trajectories/trajectory.py:36-124]()

## Core Data Structures

TF-Agents uses three primary data structures to represent the flow of information in reinforcement learning:

```mermaid
graph TD
    TimeStep["TimeStep
    - step_type
    - observation
    - reward
    - discount"] --> Trajectory["Trajectory
    - step_type
    - observation
    - action
    - policy_info
    - next_step_type
    - reward
    - discount"]
    
    PolicyStep["PolicyStep
    - action
    - state
    - info"] --> Trajectory
```

### TimeStep

A `TimeStep` represents the output from an environment at each point of interaction. It encapsulates:

- `step_type`: Indicates whether the step is the first, a middle step, or the last step in an episode (`FIRST`, `MID`, or `LAST`)
- `observation`: The agent's view of the environment state
- `reward`: Scalar reward value received from the previous action (zero for first steps)
- `discount`: Factor for weighting future rewards (typically zero for terminal states)

```python
# Example of a TimeStep structure
TimeStep(
    step_type=StepType.MID,
    observation=array([0.24, -0.31, 0.18, 0.42]),
    reward=1.0,
    discount=0.99
)
```

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/time_step_test.py:31-132]()

### PolicyStep

A `PolicyStep` is returned when a policy is asked to select an action. It contains:

- `action`: The selected action to take in the environment
- `state`: (Optional) Internal policy state, particularly important for stateful policies like RNNs
- `info`: Additional information like action log probabilities

```python
# Example of a PolicyStep structure
PolicyStep(
    action=array([1]),
    state=(),
    info=PolicyInfo(log_probability=array([-0.693]))
)
```

Sources:
- [tf_agents/trajectories/policy_step.py:31-76]()

### Trajectory

A `Trajectory` represents a sequence of aligned time steps with actions and policy information. It contains:

- `step_type`: Type of current step
- `observation`: Current observation
- `action`: Action taken at current step
- `policy_info`: Additional policy information
- `next_step_type`: Type of the next step
- `reward`: Reward received after taking the action
- `discount`: Discount factor for the next step

```python
# Example of a Trajectory structure
Trajectory(
    step_type=array([1, 1, 1]),  # MID steps
    observation=array([[0.2, 0.3], [0.1, 0.5], [0.4, 0.1]]),
    action=array([0, 1, 0]),
    policy_info=(),
    next_step_type=array([1, 1, 2]),  # Last step is LAST
    reward=array([1.0, 0.0, 2.0]),
    discount=array([0.9, 0.9, 0.0])
)
```

Sources:
- [tf_agents/trajectories/trajectory.py:36-124]()
- [tf_agents/trajectories/trajectory_test.py:33-106]()

## System Components and Interactions

TF-Agents organizes reinforcement learning into modular components that interact to form a complete system:

```mermaid
graph TD
    Agent["Agent
    (SAC, PPO, DQN, etc.)"] --> Policy["Policy
    (Greedy, Epsilon-Greedy, etc.)"]
    Agent --> ReplayBuffer["Replay Buffer
    (Uniform, Reverb)"]
    
    Policy --> Network["Networks
    (Q-Network, Actor-Critic, etc.)"]
    Driver["Driver
    (Step, Episode)"] --> Environment["Environment
    (Py, TF, Gym)"]
    Driver --> Policy
    Driver --> Observer["Observer"]
    
    Observer --> ReplayBuffer
    
    Environment --> TimeStep["TimeStep"]
    Policy --> TimeStep
    Policy --> PolicyStep["PolicyStep"]
    
    Spec["Specs System
    (TensorSpec, ArraySpec)"] --> Environment
    Spec --> Network
    Spec --> Agent
    
    Trajectory["Trajectory"] --> ReplayBuffer
```

### Environments

Environments define the tasks that agents learn to solve. They:
- Accept actions from agents
- Transition to new states based on these actions
- Provide observations and rewards back to the agent

TF-Agents provides several environment implementations and wrappers:

- `PyEnvironment`: Base class for Python environments
- `TFEnvironment`: TensorFlow-compatible environments
- `GymWrapper`: Integration with OpenAI Gym environments

Various environment wrappers modify environment behavior:
- `TimeLimit`: Ends episodes after a specified number of steps
- `ActionRepeat`: Repeats actions multiple times
- `FlattenObservationsWrapper`: Flattens nested observations

Sources:
- [tf_agents/environments/wrappers.py:45-96]()
- [tf_agents/environments/wrappers.py:98-134]()
- [tf_agents/environments/gym_wrapper.py:153-292]()

### Agents

Agents implement reinforcement learning algorithms that learn policies to maximize rewards. TF-Agents includes several agent implementations:

- Value-based: DQN, Categorical DQN
- Policy-gradient: REINFORCE, PPO
- Actor-critic: SAC, DDPG, TD3
- Offline RL: CQL-SAC

Each agent:
- Defines loss functions and optimization procedures
- Updates policies based on experience
- Manages training and evaluation

### Policies

Policies define how agents select actions based on observations. Common policy types include:

- `GreedyPolicy`: Always selects highest-value action
- `EpsilonGreedyPolicy`: Usually selects best action, occasionally explores randomly
- `BoltzmannPolicy`: Samples actions based on their relative values
- `PPOPolicy`: Uses clipped importance sampling for stable policy gradient updates

Sources:
- [tf_agents/trajectories/policy_step.py:31-76]()

### Networks

Networks are the neural networks that power policies and value functions:

- `EncodingNetwork`: Processes observations into features
- `QNetwork`: Estimates action values for DQN-type algorithms
- `ActorNetwork`: Outputs actions or action distributions
- `CriticNetwork`: Estimates state-action values
- `ValueNetwork`: Estimates state values

### Replay Buffers

Replay buffers store experience for agent training:

- `TFUniformReplayBuffer`: Simple buffer with uniform sampling
- `ReverbReplayBuffer`: Integration with Google's Reverb for efficient storage and prioritized sampling

### Drivers

Drivers manage the interaction between agents and environments:

- `DynamicEpisodeDriver`: Collects complete episodes
- `DynamicStepDriver`: Collects a specified number of steps

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Pol as Policy
    participant Drv as Driver
    participant Obs as Observer
    participant RB as Replay Buffer
    participant Agt as Agent
    
    Env->>Pol: TimeStep(observation)
    Note over Pol: Policy selects action
    Pol->>Drv: PolicyStep(action)
    Drv->>Env: action
    Note over Env: Environment transitions
    Env->>Drv: TimeStep(next_observation, reward)
    Drv->>Obs: Trajectory
    Obs->>RB: add_batch(Trajectory)
    
    loop Training
        Agt->>RB: get_next()
        RB->>Agt: sample batch
        Note over Agt: Agent updates networks
        Agt->>Pol: update policy
    end
```

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/policy_step.py:31-76]()
- [tf_agents/trajectories/trajectory.py:36-124]()

### Specs System

The specs system describes the shapes, dtypes, and valid ranges of tensors:

- `ArraySpec`: For numpy arrays
- `TensorSpec`: For TensorFlow tensors
- `BoundedArraySpec` and `BoundedTensorSpec`: For values with min/max bounds

These specs are used to validate inputs and outputs throughout the system and for automatic tensor conversion.

Sources:
- [tf_agents/typing/types.py:42-133]()

## Typical Workflow Example

Below is a simplified example of how these components work together in a typical reinforcement learning scenario:

1. **Environment Setup**: Create an environment that conforms to the `PyEnvironment` or `TFEnvironment` interface
2. **Network Construction**: Create networks for your agent (e.g., Q-network, actor-critic networks)
3. **Agent Creation**: Instantiate an agent with the networks and appropriate hyperparameters
4. **Replay Buffer Setup**: Create a replay buffer to store experience
5. **Driver Configuration**: Configure a driver to collect experience
6. **Training Loop**:
   - Driver collects experience from the environment via the policy
   - Experience is stored in the replay buffer
   - Agent samples from the buffer and updates its networks
   - Process repeats until convergence

This modular design allows users to customize individual components while maintaining interoperability with the rest of the system.

| Component | Purpose | Examples |
|-----------|---------|----------|
| Environment | Defines the RL problem | CartPole, MountainCar, custom environments |
| Policy | Selects actions | Greedy, ε-greedy, stochastic policies |
| Agent | Implements RL algorithm | DQN, PPO, SAC, DDPG |
| Network | Powers learning | Dense networks, CNNs, RNNs |
| Replay Buffer | Stores experience | Uniform, prioritized replay |
| Driver | Manages interaction | Episode-based, step-based collection |

Sources:
- [tf_agents/environments/test_envs.py:32-65]()
- [tf_agents/environments/test_envs.py:78-117]()

Understanding these core concepts provides the foundation needed to build effective reinforcement learning systems with TF-Agents. For more detailed information on each component, refer to their dedicated pages.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/environments/batched_py_environment.py](tf_agents/environments/batched_py_environment.py)
- [tf_agents/environments/batched_py_environment_test.py](tf_agents/environments/batched_py_environment_test.py)
- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/parallel_py_environment.py](tf_agents/environments/parallel_py_environment.py)
- [tf_agents/environments/parallel_py_environment_test.py](tf_agents/environments/parallel_py_environment_test.py)
- [tf_agents/environments/py_environment.py](tf_agents/environments/py_environment.py)
- [tf_agents/environments/py_environment_test.py](tf_agents/environments/py_environment_test.py)
- [tf_agents/environments/random_py_environment.py](tf_agents/environments/random_py_environment.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/tf_py_environment.py](tf_agents/environments/tf_py_environment.py)
- [tf_agents/environments/tf_py_environment_test.py](tf_agents/environments/tf_py_environment_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)

</details>



This document provides a comprehensive overview of the environment system in TF-Agents. Environments are a fundamental component of reinforcement learning that define the interface between the agent and the external world. They provide observations to the agent, receive actions from the agent, and determine the resulting state transitions, rewards, and episode terminations.

For information about using environments with agents, see [Agents](#2.1). For details on policies that determine agent behavior within environments, see [Policies](#2.3).

## Environment Architecture

The TF-Agents environment system is built around a set of abstract base classes that define consistent interfaces for different types of environments. This ensures that agents can interact with various environments in a standardized way.

```mermaid
graph TD
    subgraph "Core Environment Hierarchy"
        PyEnvironment["PyEnvironment\n(Abstract Base Class)"]
        TFEnv["TFEnvironment\n(TensorFlow Environments)"]
        BatchedPyEnv["BatchedPyEnvironment\n(Multiple environments as one)"]
        ParallelPyEnv["ParallelPyEnvironment\n(Multiple environments in parallel)"]
        ProcessPyEnv["ProcessPyEnvironment\n(Single env in separate process)"]
        Wrappers["PyEnvironmentBaseWrapper\n(Base class for wrappers)"]
        
        PyEnvironment --> TFPyEnv["TFPyEnvironment\n(PyEnvironment as TFEnvironment)"]
        PyEnvironment --> BatchedPyEnv
        PyEnvironment --> Wrappers
        BatchedPyEnv -.-> TFPyEnv
        ParallelPyEnv --> ProcessPyEnv
        ProcessPyEnv -.-> PyEnvironment
        TFPyEnv --> TFEnv
    end

    subgraph "Common Wrappers"
        Wrappers --> TimeLimit["TimeLimit\nLimit episode steps"]
        Wrappers --> ActionRepeat["ActionRepeat\nRepeat actions multiple times"]
        Wrappers --> FlattenObservations["FlattenObservationsWrapper\nFlatten nested observations"]
        Wrappers --> HistoryWrapper["HistoryWrapper\nAdd history to observations"]
        Wrappers --> ActionClipWrapper["ActionClipWrapper\nClip actions to spec"]
    end

    subgraph "External Integration"
        GymWrapper["GymWrapper\n(OpenAI Gym integration)"]
        PyEnvironment --> GymWrapper
    end
```

Sources:
- [tf_agents/environments/py_environment.py:38-363](tf_agents/environments/py_environment.py)
- [tf_agents/environments/tf_py_environment.py:68-388](tf_agents/environments/tf_py_environment.py)
- [tf_agents/environments/wrappers.py:45-1018](tf_agents/environments/wrappers.py)
- [tf_agents/environments/batched_py_environment.py:41-224](tf_agents/environments/batched_py_environment.py)
- [tf_agents/environments/parallel_py_environment.py:47-504](tf_agents/environments/parallel_py_environment.py)
- [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py)

### Core Environment Interface

The foundation of the environment system is the `PyEnvironment` abstract base class, which defines the essential interface for all environments:

```mermaid
graph LR
    Agent["Agent"] -- "step(action)" --> Environment["Environment"]
    Environment -- "TimeStep(observation, reward, discount, step_type)" --> Agent
    
    subgraph "TimeStep Structure"
        StepType["step_type: FIRST, MID, or LAST"]
        Reward["reward: float value"]
        Discount["discount: float in [0,1]"]
        Observation["observation: numpy array or nested structure"]
    end
    
    subgraph "Environment Methods"
        Reset["reset(): Begin new episode"]
        Step["step(action): Take action, return TimeStep"]
        ObsSpec["observation_spec(): Define observation shape/type"]
        ActionSpec["action_spec(): Define action shape/type"]
        CurrentTimeStep["current_time_step(): Get current state"]
    end
```

Sources:
- [tf_agents/environments/py_environment.py:38-363](tf_agents/environments/py_environment.py)

The main methods that environments must implement are:

1. `reset()`: Starts a new episode and returns the first `TimeStep`
2. `step(action)`: Applies an action to the environment and returns the resulting `TimeStep`
3. `observation_spec()`: Returns the specification for the observations
4. `action_spec()`: Returns the specification for the actions

The `TimeStep` is a data structure containing:
- `step_type`: The type of step (FIRST for beginning of episodes, MID for middle steps, LAST for terminal steps)
- `reward`: The reward received after taking the action (0 for initial steps)
- `discount`: The discount factor applied to future rewards (typically 1.0, except 0 for terminal states)
- `observation`: The observation of the environment state

## Python Environments

The `PyEnvironment` class is the foundation for environments in TF-Agents. It provides a standard interface that all Python-based environments implement.

```python
class PyEnvironment(object):
  def reset(self) -> TimeStep:
    """Starts a new sequence and returns the first TimeStep."""
    # Implementation calls _reset() which subclasses must override
    
  def step(self, action) -> TimeStep:
    """Updates environment according to action and returns a TimeStep."""
    # Implementation calls _step(action) which subclasses must override
    
  def observation_spec(self) -> ArraySpec:
    """Defines the observations provided by the environment."""
    # Must be implemented by subclasses
    
  def action_spec(self) -> ArraySpec:
    """Defines the actions that should be provided to step()."""
    # Must be implemented by subclasses
```

Key features of `PyEnvironment`:

- The `reset()` and `step()` methods are final and cannot be overridden. Subclasses must override `_reset()` and `_step()` instead.
- The environment automatically handles episode transitions through `step()` by calling `reset()` when needed.
- It tracks the current time step internally.
- Supports batched environments with the `batched` property and `batch_size` property.

Sources:
- [tf_agents/environments/py_environment.py:38-363](tf_agents/environments/py_environment.py)

### Environment Specs

Environments define their input and output interfaces using "specs" that describe the shape, type, and valid ranges of the action and observation spaces:

```mermaid
graph TD
    subgraph "Environment Specs"
        ActionSpec["action_spec()\nDefines valid actions"]
        ObservationSpec["observation_spec()\nDefines observation structure"]
        TimeStepSpec["time_step_spec()\nDefines complete TimeStep structure"]
        RewardSpec["reward_spec()\nDefines reward structure"]
        DiscountSpec["discount_spec()\nDefines discount structure"]
    end
    
    subgraph "Spec Types"
        ArraySpec["ArraySpec\nShape and dtype"]
        BoundedArraySpec["BoundedArraySpec\nShape, dtype, min, max"]
        TensorSpec["TensorSpec\nTensorFlow equivalent of ArraySpec"]
        BoundedTensorSpec["BoundedTensorSpec\nTensorFlow equivalent of BoundedArraySpec"]
    end
    
    ActionSpec --> BoundedArraySpec
    ObservationSpec --> ArraySpec
    TimeStepSpec --> ObservationSpec
    TimeStepSpec --> RewardSpec
    TimeStepSpec --> DiscountSpec
```

Sources:
- [tf_agents/environments/py_environment.py:120-176](tf_agents/environments/py_environment.py)

## TF-Agents Environment Types

TF-Agents provides several environment types to suit different needs:

### TFPyEnvironment

`TFPyEnvironment` is a wrapper that converts a Python environment to a TensorFlow environment, making it compatible with TensorFlow-based agents:

```python
# Example: Wrapping a Gym environment for use with TF-Agents
env = gym_wrapper.GymWrapper(gym.make('CartPole-v1'))
tf_env = tf_py_environment.TFPyEnvironment(env)
```

Key features:
- Converts Python arrays to TensorFlow tensors
- Supports batched environments
- Properly handles thread safety for parallel calls
- Supports optional isolation for handling thread-unsafe environments

Sources:
- [tf_agents/environments/tf_py_environment.py:68-388](tf_agents/environments/tf_py_environment.py)

### BatchedPyEnvironment

`BatchedPyEnvironment` allows treating multiple environments as a single batched environment:

```python
envs = [MyEnvironment() for _ in range(num_envs)]
batched_env = batched_py_environment.BatchedPyEnvironment(envs)
```

Key features:
- Combines multiple environments into a single environment with a batch dimension
- Supports parallel execution via multithreading
- Simplifies training on multiple environments simultaneously

Sources:
- [tf_agents/environments/batched_py_environment.py:41-224](tf_agents/environments/batched_py_environment.py)

### ParallelPyEnvironment

`ParallelPyEnvironment` runs multiple environments in parallel processes:

```python
# Using environment constructors to create parallel environments
env_constructors = [lambda: MyEnvironment() for _ in range(num_envs)]
parallel_env = parallel_py_environment.ParallelPyEnvironment(env_constructors)
```

Key features:
- Spawns environments in separate processes for true parallelism
- Avoids GIL limitations in Python
- Supports serialized or parallel environment startup
- Uses inter-process communication for sending actions and receiving observations

Sources:
- [tf_agents/environments/parallel_py_environment.py:47-504](tf_agents/environments/parallel_py_environment.py)

## Environment Wrappers

TF-Agents provides a wide range of environment wrappers that modify or enhance the behavior of environments. All wrappers inherit from `PyEnvironmentBaseWrapper`, which forwards calls to the wrapped environment:

```mermaid
graph TD
    subgraph "Wrapper Categories"
        TimeManagement["Time Management"]
        ObservationModification["Observation Modification"]
        ActionModification["Action Modification"]
        RewardModification["Reward Modification"]
        Monitoring["Monitoring"]
    end
    
    TimeManagement --> TimeLimit["TimeLimit\nLimits episode length"]
    TimeManagement --> FixedLength["FixedLength\nFixes episode length"]
    
    ObservationModification --> FlattenObservations["FlattenObservationsWrapper\nFlattens nested observations"]
    ObservationModification --> ObservationFilter["ObservationFilterWrapper\nFilters observation dimensions"]
    ObservationModification --> HistoryWrapper["HistoryWrapper\nAdds history to observations"]
    
    ActionModification --> ActionRepeat["ActionRepeat\nRepeats actions"]
    ActionModification --> ActionClip["ActionClipWrapper\nClips actions to bounds"]
    ActionModification --> ActionDiscretize["ActionDiscretizeWrapper\nDiscretizes continuous actions"]
    ActionModification --> ActionOffset["ActionOffsetWrapper\nOffsets actions"]
    ActionModification --> FlattenAction["FlattenActionWrapper\nFlattens nested actions"]
    ActionModification --> OneHotAction["OneHotActionWrapper\nConverts to one-hot format"]
    
    Monitoring --> RunStats["RunStats\nTracks episode statistics"]
    Monitoring --> PerformanceProfiler["PerformanceProfiler\nProfiles environment performance"]
```

Sources:
- [tf_agents/environments/wrappers.py:45-1018](tf_agents/environments/wrappers.py)

Common environment wrappers include:

1. **TimeLimit**: Limits the maximum number of steps in an episode
   ```python
   env = wrappers.TimeLimit(env, max_steps=100)
   ```

2. **ActionRepeat**: Repeats the same action multiple times
   ```python
   env = wrappers.ActionRepeat(env, times=4)
   ```

3. **FlattenObservationsWrapper**: Flattens nested observation structures into a single array
   ```python
   env = wrappers.FlattenObservationsWrapper(env)
   ```

4. **HistoryWrapper**: Adds observation and action history to the environment's observations
   ```python
   env = wrappers.HistoryWrapper(env, history_length=4)
   ```

5. **ActionClipWrapper**: Clips actions to their valid ranges
   ```python
   env = wrappers.ActionClipWrapper(env)
   ```

Sources:
- [tf_agents/environments/wrappers.py:98-247](tf_agents/environments/wrappers.py) (TimeLimit)
- [tf_agents/environments/wrappers.py:250-295](tf_agents/environments/wrappers.py) (ActionRepeat)
- [tf_agents/environments/wrappers.py:715-938](tf_agents/environments/wrappers.py) (FlattenObservationsWrapper)
- [tf_agents/environments/wrappers.py:1021-1121](tf_agents/environments/wrappers.py) (HistoryWrapper)
- [tf_agents/environments/wrappers.py:647-672](tf_agents/environments/wrappers.py) (ActionClipWrapper)

## Gym Integration

TF-Agents provides seamless integration with OpenAI Gym environments through the `GymWrapper` class:

```mermaid
graph LR
    GymEnv["gym.Env\n(OpenAI Gym)"] -- "wrapped by" --> GymWrapper["GymWrapper"]
    GymWrapper -- "implements" --> PyEnvironment["PyEnvironment"]
    GymWrapper -- "uses" --> SpecConversion["spec_from_gym_space()\nConverts gym spaces to TF-Agents specs"]
    
    subgraph "Conversion Mapping"
        Discrete["gym.spaces.Discrete"] -- "converts to" --> BoundedArraySpec["BoundedArraySpec\n(min=0, max=n-1)"]
        Box["gym.spaces.Box"] -- "converts to" --> BoundedArraySpec2["BoundedArraySpec\n(with min/max bounds)"]
        MultiBinary["gym.spaces.MultiBinary"] -- "converts to" --> BoundedArraySpec3["BoundedArraySpec\n(min=0, max=1)"]
        MultiDiscrete["gym.spaces.MultiDiscrete"] -- "converts to" --> BoundedArraySpec4["BoundedArraySpec\n(min=0, max=nvec-1)"]
        Dict["gym.spaces.Dict"] -- "converts to" --> DictSpec["Dict of specs"]
        Tuple["gym.spaces.Tuple"] -- "converts to" --> TupleSpec["Tuple of specs"]
    end
```

Sources:
- [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper.py:37-150](tf_agents/environments/gym_wrapper.py) (spec_from_gym_space)

The `GymWrapper` provides these key features:

1. Converts Gym spaces to TF-Agents specs using `spec_from_gym_space()`
2. Handles automatic type conversion between Gym and TF-Agents
3. Translates between Gym's step returns (observation, reward, done, info) and TF-Agents' TimeStep structure
4. Provides access to the underlying Gym environment via the `gym` property

Example usage:
```python
import gym
from tf_agents.environments import gym_wrapper

# Create an OpenAI Gym environment
gym_env = gym.make('CartPole-v1')

# Wrap it for use with TF-Agents
tf_agents_env = gym_wrapper.GymWrapper(gym_env)

# Can now use this environment with TF-Agents
time_step = tf_agents_env.reset()
for _ in range(100):
    action = my_policy.action(time_step)
    time_step = tf_agents_env.step(action)
    if time_step.is_last():
        time_step = tf_agents_env.reset()
```

Sources:
- [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py)

## Environment Lifecycle

The environment follows a specific lifecycle during interaction with an agent:

```mermaid
stateDiagram-v2
    [*] --> Reset: env.reset()
    Reset --> First: returns TimeStep(FIRST)
    First --> Mid: env.step(action)
    Mid --> Mid: env.step(action) if not terminal
    Mid --> Last: env.step(action) if terminal
    Last --> First: env.reset() or auto-reset on next step
    
    state "TimeStep.step_type = StepType.FIRST" as First {
        First_Reward: reward = 0.0
        First_Discount: discount = 1.0
    }
    
    state "TimeStep.step_type = StepType.MID" as Mid {
        Mid_Reward: reward = environment specific
        Mid_Discount: discount = environment specific (usually 1.0)
    }
    
    state "TimeStep.step_type = StepType.LAST" as Last {
        Last_Reward: reward = environment specific
        Last_Discount: discount = 0.0 (typically)
    }
```

Sources:
- [tf_agents/environments/py_environment.py:179-240](tf_agents/environments/py_environment.py)

Key points in the environment lifecycle:

1. **Initialization**: When an environment is created, no episode is active yet.
2. **Reset**: Calling `reset()` starts a new episode and returns the initial observation with `StepType.FIRST`.
3. **Stepping**: Calling `step(action)` applies the action and returns the next observation, reward, and step type.
4. **Episode End**: When an episode ends (e.g., task completion or failure), the environment returns a `TimeStep` with `StepType.LAST`.
5. **Auto-Reset**: By default, calling `step()` after receiving a `StepType.LAST` will automatically reset the environment and start a new episode.

## Creating Custom Environments

To create a custom environment in TF-Agents, you need to subclass `PyEnvironment` and implement the required methods:

```python
class MyEnvironment(py_environment.PyEnvironment):
    def __init__(self):
        # Initialize your environment state
        self._state = 0
        # Define action and observation specs
        self._action_spec = array_spec.BoundedArraySpec(
            shape=(), dtype=np.int32, minimum=0, maximum=1, name='action')
        self._observation_spec = array_spec.BoundedArraySpec(
            shape=(1,), dtype=np.int32, minimum=0, name='observation')
        super(MyEnvironment, self).__init__()

    def action_spec(self):
        return self._action_spec

    def observation_spec(self):
        return self._observation_spec

    def _reset(self):
        self._state = 0
        return ts.restart(np.array([self._state], dtype=np.int32))

    def _step(self, action):
        # Update state based on action
        self._state += 1
        
        # Check if episode is done
        if self._state >= 10:
            return ts.termination(
                np.array([self._state], dtype=np.int32), reward=1.0)
        else:
            return ts.transition(
                np.array([self._state], dtype=np.int32), reward=0.0, discount=1.0)
```

Examples of built-in test environments include:

1. **CountingEnv**: Simple environment that counts steps and episodes
2. **RandomPyEnvironment**: Generates random observations following a given spec, useful for testing agents

Sources:
- [tf_agents/environments/test_envs.py:32-75](tf_agents/environments/test_envs.py) (CountingEnv)
- [tf_agents/environments/random_py_environment.py:35-356](tf_agents/environments/random_py_environment.py) (RandomPyEnvironment)

## Common Usage Patterns

### Basic Environment Interaction

```python
# Create the environment
env = my_environment.MyEnvironment()

# Reset to get the initial time step
time_step = env.reset()

# Run a few steps
while not time_step.is_last():
    # Select an action (e.g., random action)
    action = np.random.randint(0, 2)
    
    # Apply the action and get the next time step
    time_step = env.step(action)
    
    # Print the observation, reward
    print(f"Observation: {time_step.observation}, Reward: {time_step.reward}")
```

### Using Environment Wrappers

Environment wrappers can be composed to modify behavior:

```python
# Create base environment
env = my_environment.MyEnvironment()

# Apply wrappers
# 1. Limit episodes to 100 steps
env = wrappers.TimeLimit(env, 100)
# 2. Repeat each action 4 times
env = wrappers.ActionRepeat(env, 4)
# 3. Add observation history
env = wrappers.HistoryWrapper(env, history_length=3)
```

### Converting to TensorFlow Environment

```python
# Create and wrap a Python environment
py_env = my_environment.MyEnvironment()
env = tf_py_environment.TFPyEnvironment(py_env)

# Now use with TensorFlow-based agents
observation_tensor = env.reset().observation
action_tensor = my_tf_policy(observation_tensor)
next_time_step = env.step(action_tensor)
```

### Using Batched Environments

```python
# Create multiple environment instances
envs = [my_environment.MyEnvironment() for _ in range(8)]

# Option 1: Batch environments in the same process
batched_env = batched_py_environment.BatchedPyEnvironment(envs)

# Option 2: Run environments in parallel processes
env_constructors = [lambda: my_environment.MyEnvironment() for _ in range(8)]
parallel_env = parallel_py_environment.ParallelPyEnvironment(env_constructors)

# Interact with batched environment
time_step = parallel_env.reset()
action = np.ones((8, 1), dtype=np.int32)  # Same action for all environments
next_time_step = parallel_env.step(action)
```

Sources:
- [tf_agents/environments/parallel_py_environment_test.py:134-152](tf_agents/environments/parallel_py_environment_test.py)
- [tf_agents/environments/batched_py_environment_test.py:157-183](tf_agents/environments/batched_py_environment_test.py)
- [tf_agents/environments/tf_py_environment_test.py:248-270](tf_agents/environments/tf_py_environment_test.py)

## Summary

TF-Agents' environment architecture provides a flexible, extensible foundation for reinforcement learning. Key components include:

1. **PyEnvironment**: The base class that defines the core environment interface
2. **Environment Wrappers**: Classes that modify or extend environment behavior
3. **TFPyEnvironment**: A bridge between Python environments and TensorFlow
4. **Batched/Parallel Environments**: Support for efficient multi-environment execution
5. **Gym Integration**: Compatibility with the popular OpenAI Gym ecosystem

These components allow researchers and engineers to create, customize, and efficiently use environments for reinforcement learning tasks.

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/boltzmann_policy.py](tf_agents/policies/boltzmann_policy.py)
- [tf_agents/policies/boltzmann_policy_test.py](tf_agents/policies/boltzmann_policy_test.py)
- [tf_agents/policies/epsilon_greedy_policy.py](tf_agents/policies/epsilon_greedy_policy.py)
- [tf_agents/policies/epsilon_greedy_policy_test.py](tf_agents/policies/epsilon_greedy_policy_test.py)
- [tf_agents/policies/greedy_policy.py](tf_agents/policies/greedy_policy.py)
- [tf_agents/policies/py_tf_policy.py](tf_agents/policies/py_tf_policy.py)
- [tf_agents/policies/py_tf_policy_test.py](tf_agents/policies/py_tf_policy_test.py)
- [tf_agents/policies/q_policy_test.py](tf_agents/policies/q_policy_test.py)
- [tf_agents/policies/random_tf_policy.py](tf_agents/policies/random_tf_policy.py)
- [tf_agents/policies/random_tf_policy_test.py](tf_agents/policies/random_tf_policy_test.py)
- [tf_agents/policies/tf_py_policy.py](tf_agents/policies/tf_py_policy.py)
- [tf_agents/policies/tf_py_policy_test.py](tf_agents/policies/tf_py_policy_test.py)
- [tf_agents/utils/session_utils.py](tf_agents/utils/session_utils.py)

</details>



This document explains the Policy system in TensorFlow Agents (TF-Agents), which defines how agents select actions based on observations from an environment. Policies are a fundamental component in reinforcement learning, representing the decision-making logic that maps observations to actions.

For information about implementing specific reinforcement learning algorithms, see [Reinforcement Learning Agents](#3). For details on how to deploy trained policies, see [Policy Saving and Loading](#6.2).

## Policy Overview

In TF-Agents, a policy defines how an agent behaves in an environment. Given a time step from the environment (containing an observation), a policy produces an action step consisting of:

1. The action to take
2. A policy state (if the policy is stateful)
3. Optional policy info (auxiliary data)

```mermaid
flowchart LR
    subgraph "Policy System"
        Time["TimeStep"] --> Policy["Policy"]
        Policy --> PolicyStep["PolicyStep"]
        PolicyStep --> Action["action"]
        PolicyStep --> State["state"]
        PolicyStep --> Info["info"]
    end
```

Sources: [tf_agents/policies/tf_policy.py](), [tf_agents/policies/py_policy.py]()

## Policy Hierarchy

TF-Agents implements policies in both TensorFlow and Python, with conversion methods between them. The core policy classes form a hierarchy:

```mermaid
classDiagram
    class TFPolicy {
        +action(time_step, policy_state) PolicyStep
        +distribution(time_step, policy_state) PolicyStep
        +get_initial_state(batch_size) PolicyState
        +variables() List~Variable~
    }
    
    class PyPolicy {
        +action(time_step, policy_state) PolicyStep
        +get_initial_state(batch_size) PolicyState
    }
    
    RandomTFPolicy --|> TFPolicy
    GreedyPolicy --|> TFPolicy
    EpsilonGreedyPolicy --|> TFPolicy
    BoltzmannPolicy --|> TFPolicy
    QPolicy --|> TFPolicy
    
    TFPyPolicy --|> TFPolicy
    PyTFPolicy --|> PyPolicy
    
    TFPyPolicy ..> PyPolicy : wraps
    PyTFPolicy ..> TFPolicy : wraps
```

Sources: [tf_agents/policies/tf_policy.py](), [tf_agents/policies/py_policy.py](), [tf_agents/policies/py_tf_policy.py](), [tf_agents/policies/tf_py_policy.py]()

## Common Policy Types

TF-Agents provides several standard policy implementations:

### Random Policy

`RandomTFPolicy` selects actions randomly according to the action specification. This is useful for exploration or as a baseline.

```python
random_policy = RandomTFPolicy(
    time_step_spec=time_step_spec,
    action_spec=action_spec
)
```

Sources: [tf_agents/policies/random_tf_policy.py]()

### Greedy Policy

`GreedyPolicy` wraps another policy and makes it deterministic by always taking the highest-probability action.

```python
greedy_policy = GreedyPolicy(policy)
```

Sources: [tf_agents/policies/greedy_policy.py]()

### Epsilon-Greedy Policy

`EpsilonGreedyPolicy` implements the epsilon-greedy exploration strategy, taking a random action with probability epsilon and following a greedy policy otherwise.

```python
epsilon_greedy = EpsilonGreedyPolicy(
    policy=greedy_policy,
    epsilon=0.1  # 10% random actions
)
```

Sources: [tf_agents/policies/epsilon_greedy_policy.py]()

### Boltzmann Policy

`BoltzmannPolicy` applies temperature scaling to the action distribution, controlling the exploration-exploitation trade-off.

```python
boltzmann_policy = BoltzmannPolicy(
    policy=policy,
    temperature=0.5  # Lower temperature = more greedy
)
```

Sources: [tf_agents/policies/boltzmann_policy.py]()

## Policy Implementation Details

### Policy Interface

Both `TFPolicy` and `PyPolicy` share a common interface, with TensorFlow and NumPy implementations respectively:

```mermaid
sequenceDiagram
    participant E as Environment
    participant P as Policy
    participant A as Agent
    
    E->>P: time_step (observation)
    Note over P: policy.action(time_step)
    P->>E: action_step (action)
    E->>P: next_time_step (reward, next_obs)
    Note over P: (Training mode)
    P->>A: experience
    A->>P: update policy
```

Sources: [tf_agents/policies/tf_policy.py](), [tf_agents/policies/py_policy.py]()

### TFPolicy

The `TFPolicy` class serves as the base for all TensorFlow-based policies. Its main methods include:

- **action:** Returns a PolicyStep with the chosen action
- **distribution:** Returns a PolicyStep with a distribution over actions
- **update:** Updates policy parameters from another policy
- **get_initial_state:** Returns the policy's initial state

```python
# Example policy usage:
time_step = ...  # From environment
policy_state = policy.get_initial_state(batch_size)
action_step = policy.action(time_step, policy_state)
next_time_step = environment.step(action_step.action)
```

Sources: [tf_agents/policies/tf_policy.py]()

### PyPolicy

The `PyPolicy` class provides the Python implementation of the policy interface, suitable for environments that don't require TensorFlow:

```python
# Example Python policy usage:
time_step = ...  # From environment
policy_state = policy.get_initial_state(batch_size)
action_step = policy.action(time_step, policy_state)
next_time_step = environment.step(action_step.action)
```

Sources: [tf_agents/policies/py_policy.py]()

## Policy Step Structure

When a policy takes an action, it returns a `PolicyStep` tuple containing:

| Component | Purpose |
|-----------|---------|
| `action`  | The action to take in the environment |
| `state`   | Internal policy state (for stateful policies) |
| `info`    | Optional information, such as log probabilities, Q-values, etc. |

```mermaid
classDiagram
    class PolicyStep {
        +action
        +state
        +info
    }
    
    class PolicyInfo {
        +log_probability
        +predicted_rewards
        +bandit_policy_type
        +chosen_arm_features
    }
    
    PolicyStep o-- PolicyInfo : info
```

Sources: [tf_agents/trajectories/policy_step.py]()

## Policy Conversion

TF-Agents provides bidirectional conversion between TensorFlow and Python policies:

### PyTFPolicy

`PyTFPolicy` wraps a TensorFlow policy and exposes it as a Python policy. This is useful for using TF policies in Python environments.

```python
tf_policy = QPolicy(...)
py_tf_policy = PyTFPolicy(tf_policy)
```

Sources: [tf_agents/policies/py_tf_policy.py:37-255]()

### TFPyPolicy

`TFPyPolicy` wraps a Python policy and exposes it as a TensorFlow policy. This allows using Python policies in TensorFlow environments.

```python
py_policy = RandomPyPolicy(...)
tf_py_policy = TFPyPolicy(py_policy)
```

Sources: [tf_agents/policies/tf_py_policy.py:37-188]()

## Policy Creation and Usage

Policies can be created directly or derived from other policies:

```mermaid
flowchart TB
    subgraph "Policy Creation Flow"
        Net["Network\n(Q-Network, Actor Network, etc.)"] --> Base["Base Policy\n(QPolicy, ActorPolicy, etc.)"]
        Base --> Greedy["GreedyPolicy\n(deterministic actions)"]
        Base --> Stochastic["Stochastic Policies"]
        Greedy --> EGreedy["EpsilonGreedyPolicy\n(exploration)"]
        Stochastic --> Boltzmann["BoltzmannPolicy\n(temperature-based)"]
    end
```

Sources: [tf_agents/policies/greedy_policy.py](), [tf_agents/policies/epsilon_greedy_policy.py](), [tf_agents/policies/boltzmann_policy.py]()

### Example: Creating an Epsilon-Greedy Policy

```python
# Create a Q-Network
q_net = q_network.QNetwork(
    input_tensor_spec=observation_spec,
    action_spec=action_spec
)

# Create a Q-Policy using the network
q_policy = q_policy.QPolicy(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    q_network=q_net
)

# Wrap with GreedyPolicy
greedy_policy = greedy_policy.GreedyPolicy(q_policy)

# Add exploration with EpsilonGreedyPolicy
epsilon_greedy = epsilon_greedy_policy.EpsilonGreedyPolicy(
    greedy_policy,
    epsilon=0.1
)
```

Sources: [tf_agents/policies/q_policy_test.py:67-102](), [tf_agents/policies/epsilon_greedy_policy_test.py:84-131]()

## Action Masking

TF-Agents policies support action masking to constrain the action space. This is useful for environments where some actions are invalid in certain states:

```python
# Create policy with action constraints
policy = RandomTFPolicy(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    observation_and_action_constraint_splitter=lambda observation: (
        observation, mask
    )
)
```

Sources: [tf_agents/policies/random_tf_policy.py:137-166](), [tf_agents/policies/q_policy_test.py:194-229]()

## Policy State Management

Some policies maintain internal state. The state is initialized using `get_initial_state` and updated through the policy's `action` method:

```python
# Initialize policy state
policy_state = policy.get_initial_state(batch_size=32)

# Get action and updated state
action_step = policy.action(time_step, policy_state)
next_policy_state = action_step.state

# Use updated state for the next step
next_action_step = policy.action(next_time_step, next_policy_state)
```

Sources: [tf_agents/policies/tf_policy.py](), [tf_agents/policies/py_tf_policy.py:204-215]()

## Session Management

When using TensorFlow 1.x style sessions, the `PyTFPolicy` class inherits from `SessionUser`, which helps manage TensorFlow sessions:

```python
policy = PyTFPolicy(tf_policy)

# Option 1: Set the session explicitly
policy.session = tf.compat.v1.Session()

# Option 2: Use a session context manager
with tf.compat.v1.Session() as session:
    # The session is automatically set
    action_step = policy.action(time_step)
```

Sources: [tf_agents/policies/py_tf_policy.py:50-102](), [tf_agents/utils/session_utils.py:26-130]()

## Conclusion

Policies are a central component in TF-Agents, representing the decision-making process of reinforcement learning agents. The framework provides a rich set of built-in policies and the flexibility to create custom policies through inheritance and composition.

The policy hierarchy supports both TensorFlow and Python implementations, with conversion mechanisms between them. This flexibility allows for seamless integration with different types of environments and deployment scenarios.

---

# Page: Networks

# Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/encoding_network.py](tf_agents/networks/encoding_network.py)
- [tf_agents/networks/encoding_network_test.py](tf_agents/networks/encoding_network_test.py)
- [tf_agents/networks/network.py](tf_agents/networks/network.py)
- [tf_agents/networks/network_test.py](tf_agents/networks/network_test.py)
- [tf_agents/networks/q_network.py](tf_agents/networks/q_network.py)
- [tf_agents/networks/q_network_test.py](tf_agents/networks/q_network_test.py)
- [tf_agents/networks/q_rnn_network.py](tf_agents/networks/q_rnn_network.py)
- [tf_agents/networks/q_rnn_network_test.py](tf_agents/networks/q_rnn_network_test.py)
- [tf_agents/utils/nest_utils.py](tf_agents/utils/nest_utils.py)
- [tf_agents/utils/nest_utils_test.py](tf_agents/utils/nest_utils_test.py)
- [tf_agents/utils/numpy_storage.py](tf_agents/utils/numpy_storage.py)
- [tf_agents/utils/numpy_storage_test.py](tf_agents/utils/numpy_storage_test.py)
- [tf_agents/utils/tensor_normalizer.py](tf_agents/utils/tensor_normalizer.py)
- [tf_agents/utils/tensor_normalizer_test.py](tf_agents/utils/tensor_normalizer_test.py)

</details>



The Networks subsystem in TF-Agents provides neural network building blocks for reinforcement learning agents. These networks are extensions of TensorFlow Keras layers with additional functionality specific to reinforcement learning, such as explicit state handling, input/output validation, and standardized interfaces for agents and policies.

For information about how networks connect to other components like agents and policies, see [Core Concepts](#2) and [Policies](#2.3).

## Network Base Class

The foundation of all networks in TF-Agents is the `Network` base class, which extends `tf.keras.layers.Layer` with RL-specific functionality.

```mermaid
classDiagram
    class "tf.keras.layers.Layer" {
        +call()
        +build()
    }
    class "Network" {
        +input_tensor_spec
        +state_spec
        +create_variables()
        +get_initial_state()
        +copy()
    }
    class "DistributionNetwork" {
        +output_spec
    }
    class "EncodingNetwork" {
        +preprocessing_layers
        +conv_layers
        +fc_layers
    }
    class "QNetwork" {
        +encoder
        +q_value_layer
    }
    class "QRnnNetwork" {
        +lstm_encoding
        +q_projection
    }
    
    "tf.keras.layers.Layer" <|-- "Network"
    "Network" <|-- "DistributionNetwork"
    "Network" <|-- "EncodingNetwork"
    "EncodingNetwork" <|-- "QNetwork"
    "Network" <|-- "QRnnNetwork"
```

Sources: [tf_agents/networks/network.py:110-491](), [tf_agents/networks/encoding_network.py:83-359](), [tf_agents/networks/q_network.py:43-158](), [tf_agents/networks/q_rnn_network.py:30-124]()

### Key Features of the Network Class

- **State Handling**: Networks explicitly model, create, and update state, which is critical for recurrent networks.
- **Spec Validation**: Networks validate inputs and outputs against provided specs.
- **Variable Creation**: Networks provide standard methods to create and initialize variables.
- **Copying**: Networks can be copied to create new instances with the same structure but different weights.

```python
# Network instance creation example
network = Network(
    input_tensor_spec=observation_spec,
    state_spec=(),  # Empty tuple means stateless network
    name='my_network'
)

# Creating variables
output_spec = network.create_variables()

# Getting initial state
batch_size = 32
initial_state = network.get_initial_state(batch_size)

# Making a copy of the network
network_copy = network.copy()
```

Sources: [tf_agents/networks/network.py:147-491]()

## Network Call Flow

Networks in TF-Agents follow a standardized call pattern that handles state, step type, and training mode.

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Network as "Network"
    participant Layers as "Network Layers"
    
    Agent->>Network: __call__(observation, step_type, network_state)
    Network->>Network: Validate inputs against specs
    Network->>Layers: Forward pass through layers
    Layers-->>Network: Output tensors
    Network->>Network: Validate outputs against specs
    Network-->>Agent: (outputs, new_network_state)
```

Sources: [tf_agents/networks/network.py:357-451]()

## Common Network Types

### EncodingNetwork

The `EncodingNetwork` is a versatile feed-forward network that can handle preprocessing, convolutions, and fully connected layers.

```mermaid
flowchart TD
    input["Input Tensors"] --> preproc["Preprocessing Layers (Optional)"]
    preproc --> combiner["Preprocessing Combiner (Optional)"]
    combiner --> convs["Convolutional Layers (Optional)"]
    convs --> flatten["Flatten Layer"]
    flatten --> fc["Fully Connected Layers (Optional)"]
    fc --> dropout["Dropout Layers (Optional)"]
    dropout --> output["Network Output"]
```

Key parameters for `EncodingNetwork`:
- `preprocessing_layers`: Optional processing for different observations
- `preprocessing_combiner`: Optional layer to combine processed observations
- `conv_layer_params`: Optional list of convolution layer parameters
- `fc_layer_params`: Optional list of fully connected layer parameters
- `dropout_layer_params`: Optional list of dropout parameters
- `activation_fn`: Activation function for convolutional and fully connected layers

Sources: [tf_agents/networks/encoding_network.py:83-359]()

### QNetwork

The `QNetwork` is used in value-based methods like DQN to approximate action-value functions.

```mermaid
flowchart TD
    input["Input Observations"] --> encoder["EncodingNetwork"]
    encoder --> q_layer["Q-Value Layer"]
    q_layer --> output["Q-Values per Action"]
```

The `QNetwork` uses an `EncodingNetwork` internally to process observations, followed by a dense layer that outputs Q-values for each possible action.

Sources: [tf_agents/networks/q_network.py:43-158]()

### QRnnNetwork

The `QRnnNetwork` extends Q-learning to include recurrent layers, enabling memory-based decision making.

```mermaid
flowchart TD
    input["Input Observations"] --> preproc["Preprocessing"]
    preproc --> conv["Conv Layers (Optional)"]
    conv --> fc_input["FC Input Layers"]
    fc_input --> lstm["LSTM Layers"]
    lstm --> fc_output["FC Output Layers"]
    fc_output --> q_proj["Q-Value Projection"]
    q_proj --> output["Q-Values per Action"]
```

The `QRnnNetwork` combines preprocessing, convolutional, and fully connected layers with LSTM layers to maintain state across timesteps.

Sources: [tf_agents/networks/q_rnn_network.py:30-124]()

## Network State Management

Networks in TF-Agents explicitly handle state, which is crucial for recurrent networks and environments that require memory.

```mermaid
flowchart TD
    subgraph "Network State Lifecycle"
        init["get_initial_state(batch_size)"] --> state["network_state"]
        state --> call["network(observation, step_type, network_state)"]
        call --> new_state["new_network_state"]
        new_state --> next["Next Timestep"]
        next --> call
    end
```

The `state_spec` property of a network defines the structure and data types of the network's state. The `get_initial_state` method creates an initial state based on the spec and batch size.

Sources: [tf_agents/networks/network.py:465-491]()

## Input and Output Validation

Networks validate inputs and outputs against tensor specs to ensure correct shapes and data types.

```python
# Example of input validation in the Network.__call__ method
if self.input_tensor_spec is not None:
    nest_utils.assert_matching_dtypes_and_inner_shapes(
        inputs,
        self.input_tensor_spec,
        allow_extra_fields=True,
        caller=self,
        tensors_name="`inputs`",
        specs_name="`input_tensor_spec`",
    )
```

The validation uses utility functions from `nest_utils.py` to check that tensors match their corresponding specs, including handling nested structures.

Sources: [tf_agents/networks/network.py:398-406](), [tf_agents/utils/nest_utils.py:387-469]()

## Creating Network Variables

Networks need to create variables before they can be used. The `create_variables` method handles this process:

```mermaid
flowchart TD
    create["create_variables()"] --> sample["Generate sample input"]
    sample --> initial["Get initial state"]
    initial --> call["Make a dummy call through network"]
    call --> track["Track created variables"]
    track --> spec["Return output spec"]
```

The `create_variables` method also returns an output spec that describes the network's output structure, which is useful for connecting networks to other components.

Sources: [tf_agents/networks/network.py:188-252]()

## Distribution Networks

For stochastic policies, the `DistributionNetwork` class outputs probability distributions rather than deterministic values.

```mermaid
flowchart TD
    input["Input Observations"] --> network["DistributionNetwork"]
    network --> dist["Distribution Parameters"]
    dist --> output["TensorFlow Probability Distribution"]
```

Distribution networks are used for policy gradient methods where the policy outputs a probability distribution over actions rather than a deterministic action.

Sources: [tf_agents/networks/network.py:494-505]()

## Preprocessing and Feature Combinations

Networks can apply preprocessing to observations and combine multiple input features.

```mermaid
flowchart TD
    subgraph "Preprocessing Flow"
        obs1["Observation 1"] --> pre1["Preprocessing Layer 1"]
        obs2["Observation 2"] --> pre2["Preprocessing Layer 2"]
        pre1 --> combine["Combiner (e.g., Concatenate, Add)"]
        pre2 --> combine
        combine --> network["Network Layers"]
    end
```

This is particularly useful for environments with multiple observation types or complex feature engineering requirements.

Sources: [tf_agents/networks/encoding_network.py:83-359]()

## Copying Networks

Networks provide a `copy` method that creates a new instance with the same architecture but uninitialized weights:

```python
# Creating a copy of a network
original_network = QNetwork(input_tensor_spec, action_spec)
copied_network = original_network.copy()

# Copies do not share weights
original_network.create_variables()
copied_network.create_variables()  # Creates new, independent variables
```

This is useful for creating target networks in algorithms like DQN where a delayed copy of the main network is needed.

Sources: [tf_agents/networks/network.py:341-355]()

## Normalizing Network Inputs

TF-Agents provides utilities for normalizing network inputs, which can improve training stability.

```python
# Using a tensor normalizer
normalizer = EMATensorNormalizer(tensor_spec)
normalized_obs = normalizer.normalize(observation)
normalizer.update(observation)  # Update normalization statistics
```

The `tensor_normalizer.py` module provides classes for tracking observation statistics and normalizing inputs.

Sources: [tf_agents/utils/tensor_normalizer.py:46-205]()

## Network Usage in Agents

Networks are core components used by agents to approximate value functions and policies:

```mermaid
flowchart TD
    subgraph "Agent Architecture"
        obs["Observations"] --> q_net["Q-Network"]
        q_net --> q_values["Q-Values"]
        q_values --> action["Action Selection"]
        
        exp["Experience"] --> target["Target Q-Network"]
        target --> target_q["Target Q-Values"]
        target_q --> loss["Loss Calculation"]
        q_values --> loss
        loss --> update["Network Update"]
        update --> q_net
    end
```

This diagram shows how networks are used in a typical DQN agent, with both a main Q-network and a target network.

Sources: [tf_agents/networks/q_network.py:43-158]()

## Conclusion

The Networks system in TF-Agents provides a powerful and flexible foundation for building neural network architectures suited to reinforcement learning tasks. By extending Keras layers with RL-specific functionality, Networks make it easier to implement complex algorithms while maintaining a clean interface with other components like agents and policies.

---

# Page: Replay Buffers

# Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/mask_splitter_network.py](tf_agents/networks/mask_splitter_network.py)
- [tf_agents/networks/mask_splitter_network_test.py](tf_agents/networks/mask_splitter_network_test.py)
- [tf_agents/replay_buffers/replay_buffer.py](tf_agents/replay_buffers/replay_buffer.py)
- [tf_agents/replay_buffers/replay_buffer_test.py](tf_agents/replay_buffers/replay_buffer_test.py)
- [tf_agents/replay_buffers/reverb_replay_buffer.py](tf_agents/replay_buffers/reverb_replay_buffer.py)
- [tf_agents/replay_buffers/reverb_replay_buffer_test.py](tf_agents/replay_buffers/reverb_replay_buffer_test.py)
- [tf_agents/replay_buffers/reverb_utils.py](tf_agents/replay_buffers/reverb_utils.py)
- [tf_agents/replay_buffers/reverb_utils_test.py](tf_agents/replay_buffers/reverb_utils_test.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py](tf_agents/replay_buffers/tf_uniform_replay_buffer.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py](tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py)
- [tf_agents/train/utils/replay_buffer_utils.py](tf_agents/train/utils/replay_buffer_utils.py)
- [tf_agents/train/utils/test_utils.py](tf_agents/train/utils/test_utils.py)
- [tf_agents/utils/common.py](tf_agents/utils/common.py)
- [tf_agents/utils/common_test.py](tf_agents/utils/common_test.py)
- [tf_agents/utils/session_utils_test.py](tf_agents/utils/session_utils_test.py)

</details>



Replay buffers are an essential component in reinforcement learning, particularly for off-policy algorithms. They store experiences (observations, actions, rewards, etc.) that an agent encounters during interactions with an environment, allowing these experiences to be reused for training. This document explains the replay buffer implementations available in TF-Agents, their functionality, and how to use them effectively.

For information about how replay buffers interact with drivers, see [Drivers](#2.6).

## Core Concepts

Replay buffers in TF-Agents serve several critical purposes:

1. **Data Efficiency**: Experiences can be reused multiple times for training.
2. **Breaking Correlations**: Sampling random batches helps break temporal correlations in the training data.
3. **Stabilizing Learning**: Storing and replaying past experiences helps stabilize the learning process.

The following diagram illustrates the core components of the replay buffer system in TF-Agents:

```mermaid
graph TD
    subgraph "Replay Buffer System"
        ReplayBuffer["ReplayBuffer (Abstract Base Class)"]
        TFUniformReplayBuffer["TFUniformReplayBuffer"]
        ReverbReplayBuffer["ReverbReplayBuffer"]
        
        ReplayBuffer --> TFUniformReplayBuffer
        ReplayBuffer --> ReverbReplayBuffer
        
        RB_Ops["Core Operations:
        - add_batch
        - get_next
        - as_dataset
        - clear"]
        
        ReplayBuffer --- RB_Ops
    end
    
    subgraph "Reverb Extensions"
        ReverbServer["Reverb Server"]
        ReverbObservers["Observers:
        - ReverbAddEpisodeObserver
        - ReverbAddTrajectoryObserver
        - ReverbTrajectorySequenceObserver"]
        
        ReverbReplayBuffer --- ReverbServer
        ReverbServer --- ReverbObservers
    end
    
    Driver["Driver"] --> ReverbObservers
    ReplayBuffer --> Agent["Agent (Training)"]
```

Sources:
- [tf_agents/replay_buffers/replay_buffer.py:31-295]()
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:47-532]()
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-142]()
- [tf_agents/replay_buffers/reverb_utils.py:34-507]()

## Base Interface

All replay buffers in TF-Agents inherit from the abstract `ReplayBuffer` class, which defines the standard interface:

```mermaid
classDiagram
    class ReplayBuffer {
        +data_spec
        +capacity
        +stateful_dataset
        +add_batch(items) : operation
        +get_next(sample_batch_size, num_steps, time_stacked) : data, info
        +as_dataset(sample_batch_size, num_steps, ...) : tf.data.Dataset
        +clear() : operation
        +num_frames() : int
    }
    
    class TFUniformReplayBuffer {
        +batch_size
        +max_length
        +_data_table
        +_id_table
        +_add_batch()
        +_get_next()
        +_as_dataset()
    }
    
    class ReverbReplayBuffer {
        +table_name
        +sequence_length
        +py_client
        +tf_client
        +_add_batch()
        +_get_next()
        +_as_dataset()
    }
    
    ReplayBuffer <|-- TFUniformReplayBuffer
    ReplayBuffer <|-- ReverbReplayBuffer
```

Sources:
- [tf_agents/replay_buffers/replay_buffer.py:31-295]()
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:47-103]()
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-52]()

### Key Methods

The main methods defined by the `ReplayBuffer` interface are:

1. **`add_batch(items)`** - Adds a batch of items to the replay buffer.
2. **`get_next(sample_batch_size=None, num_steps=None, time_stacked=True)`** - Retrieves a batch of experience samples.
3. **`as_dataset(sample_batch_size=None, num_steps=None, ...)`** - Creates a TensorFlow dataset for training.
4. **`clear()`** - Resets the replay buffer contents.

Sources:
- [tf_agents/replay_buffers/replay_buffer.py:72-267]()

## TFUniformReplayBuffer

`TFUniformReplayBuffer` is a native TensorFlow implementation that provides uniform random sampling from stored experiences. It's designed for in-memory storage with fixed capacity.

### Storage Structure

The `TFUniformReplayBuffer` organizes storage in blocks, where each block can store up to `max_length` frames for each batch dimension.

```mermaid
graph TD
    subgraph "TFUniformReplayBuffer Storage"
        subgraph "Block 1"
            B1E1["Episode 1 Frames"]
            B1E2["Episode 2 Frames"]
            B1More["..."]
            B1Total["Total: max_length frames"]
            
            B1E1 --> B1E2 --> B1More --> B1Total
        end
        
        subgraph "Block 2"
            B2E1["Episode 1 Frames"]
            B2E2["Episode 2 Frames"]
            B2More["..."]
            B2Total["Total: max_length frames"]
            
            B2E1 --> B2E2 --> B2More --> B2Total
        end
        
        subgraph "Block batch_size"
            BfE1["Episode 1 Frames"]
            BfE2["Episode 2 Frames"]
            BfMore["..."]
            BfTotal["Total: max_length frames"]
            
            BfE1 --> BfE2 --> BfMore --> BfTotal
        end
        
        Dots["..."]
        
        Block1 --> Dots
        Dots --> "Block batch_size"
    end
    
    TotalCapacity["Total Capacity = batch_size * max_length"]
```

Sources:
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:62-95]()

### Adding Data

When adding data to the `TFUniformReplayBuffer`:

1. Data is added batch-wise using the `add_batch()` method
2. Each element of the batch is stored in a separate block/segment
3. When a block fills up, the oldest data in that block is overwritten

### Sampling Data

The `get_next()` method samples experiences randomly from the buffer:

1. Random IDs are generated within the valid range of stored experiences
2. These IDs are used to retrieve the corresponding experiences
3. For multi-step samples, consecutive experiences are returned

Sources:
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:183-310]()

### Usage Example

```python
# Create a replay buffer
replay_buffer = TFUniformReplayBuffer(
    data_spec=agent.collect_data_spec,
    batch_size=1,
    max_length=1000)

# Add data to the buffer
replay_buffer.add_batch(trajectory)

# Sample data from the buffer
experience, info = replay_buffer.get_next(sample_batch_size=32)

# Create a dataset for training
dataset = replay_buffer.as_dataset(
    sample_batch_size=32,
    num_steps=2,
    num_parallel_calls=3).prefetch(3)
```

Sources:
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:41-167]()
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:211-267]()
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:312-367]()

## ReverbReplayBuffer

`ReverbReplayBuffer` integrates with [Reverb](https://github.com/deepmind/reverb), Google DeepMind's data storage system optimized for machine learning. Reverb provides more sophisticated sampling strategies and better performance for large-scale RL applications.

### Key Features

1. **Flexible Sampling Strategies**: Support for uniform, prioritized, and FIFO sampling.
2. **Sequence-based Sampling**: Can easily sample sequences of consecutive timesteps.
3. **Distributed Operation**: Can work across multiple workers/machines.
4. **Server-Client Architecture**: Separate server process manages the data.

```mermaid
graph TD
    subgraph "ReverbReplayBuffer System"
        RPB["ReverbReplayBuffer"]
        RServer["Reverb Server"]
        Tables["Tables (e.g., uniform, prioritized)"]
        
        RPB -- "Uses" --> RServer
        RServer -- "Contains" --> Tables
        
        PYClient["Python Client"]
        TFClient["TensorFlow Client"]
        
        RPB -- "Creates" --> PYClient
        RPB -- "Creates" --> TFClient
        
        PYClient -- "Writes to" --> RServer
        TFClient -- "Reads from" --> RServer
    end
    
    subgraph "Observers"
        EpisodeObs["ReverbAddEpisodeObserver"]
        TrajObs["ReverbAddTrajectoryObserver"]
        SeqObs["ReverbTrajectorySequenceObserver"]
        
        EpisodeObs -- "Writes" --> PYClient
        TrajObs -- "Writes" --> PYClient
        SeqObs -- "Writes" --> PYClient
    end
    
    Driver["Driver"] -- "Uses" --> Observers
    Agent["Agent"] -- "Samples from" --> RPB
```

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-142]()
- [tf_agents/replay_buffers/reverb_utils.py:34-141]()
- [tf_agents/replay_buffers/reverb_utils.py:270-541]()

### Observers

Since `ReverbReplayBuffer` doesn't support the `add_batch()` method directly, TF-Agents provides observer classes to collect and add experiences:

1. **`ReverbAddEpisodeObserver`**: Writes entire episodes to Reverb
2. **`ReverbAddTrajectoryObserver`**: Writes fixed-length trajectories 
3. **`ReverbTrajectorySequenceObserver`**: Similar to trajectory observer, but doesn't cut sequences at episode boundaries

Sources:
- [tf_agents/replay_buffers/reverb_utils.py:34-268]()
- [tf_agents/replay_buffers/reverb_utils.py:270-507]()

### Table Types

Reverb supports different table types with various sampling strategies:

| Table Type | Sampler | Use Case |
|------------|---------|----------|
| Queue | FIFO | For on-policy algorithms |
| Uniform | Uniform | Standard off-policy RL |
| Prioritized | Prioritized | For prioritized experience replay |

Sources:
- [tf_agents/replay_buffers/reverb_utils_test.py:43-195]()

### Usage Example

```python
# Create a Reverb table
table = reverb.Table(
    'uniform_table',
    max_size=1000000,
    sampler=reverb.selectors.Uniform(),
    remover=reverb.selectors.Fifo(),
    rate_limiter=reverb.rate_limiters.MinSize(1))

# Create a Reverb server
server = reverb.Server([table])

# Create a ReverbReplayBuffer
replay_buffer = ReverbReplayBuffer(
    data_spec=agent.collect_data_spec,
    table_name='uniform_table',
    sequence_length=2,
    local_server=server)

# Create an observer for collecting data
observer = ReverbAddTrajectoryObserver(
    replay_buffer.py_client,
    'uniform_table',
    sequence_length=2)

# Then use a Driver with this observer to collect experiences
driver = py_driver.PyDriver(
    env, policy, observers=[observer], max_steps=100)

# Sample data as a dataset for training
dataset = replay_buffer.as_dataset(
    sample_batch_size=32,
    num_steps=2,
    num_parallel_calls=4)
```

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer.py:53-142]()
- [tf_agents/replay_buffers/reverb_utils.py:56-141]()
- [tf_agents/replay_buffers/reverb_utils_test.py:76-142]()
- [tf_agents/train/utils/replay_buffer_utils.py:56-189]()

## Utility Functions

TF-Agents provides several utility functions to simplify working with replay buffers:

1. **`get_reverb_buffer`**: Creates a ReverbReplayBuffer with default settings
2. **`get_reverb_buffer_and_observer`**: Creates both a ReverbReplayBuffer and an observer

These utilities make it easier to set up a Reverb-based replay system with fewer lines of code.

```python
from tf_agents.train.utils import replay_buffer_utils

# Create a replay buffer and observer in one line
replay_buffer, observer = replay_buffer_utils.get_reverb_buffer_and_observer(
    data_spec=agent.collect_data_spec,
    sequence_length=2,
    replay_capacity=1000000)
```

Sources:
- [tf_agents/train/utils/replay_buffer_utils.py:56-189]()

## Considerations for Choosing a Replay Buffer

### TFUniformReplayBuffer

**Pros:**
- Simple to use with minimal dependencies
- Works well for smaller-scale problems
- Fully integrated with TensorFlow

**Cons:**
- Limited to in-process, in-memory storage
- Only supports uniform sampling

### ReverbReplayBuffer

**Pros:**
- Flexible sampling strategies (uniform, prioritized)
- Better performance for large-scale training
- Support for distributed training
- Separate server process allows for more complex setups

**Cons:**
- More complex to set up
- Requires additional dependencies (Reverb)
- Requires observers for adding data

Sources:
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:47-532]()
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-142]()

## Integration with TF-Agents

Replay buffers are typically used within the standard TF-Agents training loop:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Pol as Policy
    participant Drv as Driver
    participant Obs as Observer
    participant RB as Replay Buffer
    participant Agt as Agent
    
    Env->>Pol: TimeStep(observation)
    Pol->>Drv: PolicyStep(action)
    Drv->>Env: action
    Env->>Drv: TimeStep(next_observation, reward)
    
    Note over Drv,Obs: For TFUniformReplayBuffer
    Drv->>RB: add_batch(Trajectory)
    
    Note over Drv,Obs: For ReverbReplayBuffer
    Drv->>Obs: Trajectory
    Obs->>RB: Write through client
    
    loop Training
        Agt->>RB: get_next() or as_dataset()
        RB->>Agt: sample batch
        Agt->>Agt: train(experience)
        Agt->>Pol: update policy
    end
```

Sources:
- [tf_agents/utils/common.py:689-713]()
- [tf_agents/replay_buffers/reverb_utils.py:34-268]()

## Performance Tips

1. **Batch Size**: Use appropriate batch sizes for sampling to optimize training speed
2. **Prefetch**: Use dataset prefetch to overlap computation and data fetching
3. **Parallel Calls**: Increase `num_parallel_calls` for faster dataset processing
4. **Buffer Size**: For TFUniformReplayBuffer, choose an appropriate `max_length` to balance memory usage and sample diversity
5. **Reverb Server**: For ReverbReplayBuffer, consider running the Reverb server on a separate machine for large-scale training

Sources:
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:312-367]()
- [tf_agents/replay_buffers/reverb_replay_buffer.py:210-327]()

## Common Patterns

### Experience Collection with Reverb

```python
# Create a replay buffer and observer
replay_buffer, observer = replay_buffer_utils.get_reverb_buffer_and_observer(
    data_spec=agent.collect_data_spec,
    sequence_length=2,
    replay_capacity=1000000)

# Create a driver with the observer
driver = py_driver.PyDriver(
    env, collect_policy, observers=[observer], max_steps=collect_steps_per_iteration)

# Collect experience
initial_time_step = env.reset()
driver.run(initial_time_step)
```

### Training from Replay Buffer

```python
# Create a dataset from the replay buffer
dataset = replay_buffer.as_dataset(
    sample_batch_size=batch_size,
    num_steps=2,
    num_parallel_calls=3).prefetch(3)

# Create an iterator
iterator = iter(dataset)

# Training loop
for _ in range(num_iterations):
    experience, _ = next(iterator)
    train_loss = agent.train(experience)
```

Sources:
- [tf_agents/train/utils/replay_buffer_utils.py:126-189]()
- [tf_agents/replay_buffers/reverb_utils_test.py:240-267]()
- [tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py:459-487]()

---

# Page: Drivers

# Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/drivers/driver.py](tf_agents/drivers/driver.py)
- [tf_agents/drivers/dynamic_episode_driver.py](tf_agents/drivers/dynamic_episode_driver.py)
- [tf_agents/drivers/dynamic_episode_driver_test.py](tf_agents/drivers/dynamic_episode_driver_test.py)
- [tf_agents/drivers/dynamic_step_driver.py](tf_agents/drivers/dynamic_step_driver.py)
- [tf_agents/drivers/dynamic_step_driver_test.py](tf_agents/drivers/dynamic_step_driver_test.py)
- [tf_agents/drivers/py_driver.py](tf_agents/drivers/py_driver.py)
- [tf_agents/drivers/py_driver_test.py](tf_agents/drivers/py_driver_test.py)
- [tf_agents/drivers/test_utils.py](tf_agents/drivers/test_utils.py)
- [tf_agents/drivers/test_utils_test.py](tf_agents/drivers/test_utils_test.py)
- [tf_agents/drivers/tf_driver.py](tf_agents/drivers/tf_driver.py)
- [tf_agents/drivers/tf_driver_test.py](tf_agents/drivers/tf_driver_test.py)

</details>



Drivers in TF-Agents are components that manage the interaction between policies and environments, forming a core part of the reinforcement learning loop. They are responsible for collecting experience data by running policies in environments for a specified number of steps or episodes, and distributing the collected trajectories to observers like replay buffers and metrics.

For information about other components that interact with drivers, see [Policies](#2.3), [Environments](#2.2), and [Replay Buffers](#2.5).

## Driver Architecture

The `Driver` class is the abstract base class for all driver implementations in TF-Agents. It defines the common interface and basic functionality shared by all drivers.

```mermaid
graph TD
    subgraph "Driver Hierarchy"
        Driver["Driver (Abstract Base Class)"] --> DynamicStepDriver["DynamicStepDriver"]
        Driver --> DynamicEpisodeDriver["DynamicEpisodeDriver"]
        Driver --> PyDriver["PyDriver"]
        Driver --> TFDriver["TFDriver"]
    end
    
    subgraph "Driver Dependencies"
        Driver --> |has_a| Policy["Policy"]
        Driver --> |has_a| Environment["Environment"]
        Driver --> |has_many| Observer["Observers"]
        Driver --> |has_many| TransitionObserver["Transition Observers"]
    end
```

Sources: [tf_agents/drivers/driver.py:28-85]()

## Core Driver Types

TF-Agents provides four main types of drivers, each designed for different use cases:

| Driver Type | Environment Type | Policy Type | Control Flow | Use Case |
|-------------|-----------------|------------|--------------|----------|
| DynamicStepDriver | TF Environment | TF Policy | tf.while_loop | Collect fixed number of steps |
| DynamicEpisodeDriver | TF Environment | TF Policy | tf.while_loop | Collect fixed number of episodes |
| PyDriver | Python Environment | Python Policy | Python loop | Python-based data collection |
| TFDriver | TF Environment | TF Policy | tf.function | Alternative to dynamic drivers |

### DynamicStepDriver

`DynamicStepDriver` takes a fixed number of steps in a TensorFlow environment using a TensorFlow policy, implemented with a `tf.while_loop`. It only counts transitions that result in an actual step in the environment, excluding reset steps.

```python
driver = DynamicStepDriver(
    env=tf_env,
    policy=policy,
    observers=[replay_buffer.add_batch],
    num_steps=collect_steps_per_iteration)
```

Sources: [tf_agents/drivers/dynamic_step_driver.py:48-224]()

### DynamicEpisodeDriver

`DynamicEpisodeDriver` runs until a specified number of episodes are completed in a TensorFlow environment, also using a `tf.while_loop`.

```python
driver = DynamicEpisodeDriver(
    env=tf_env,
    policy=policy,
    observers=[replay_buffer.add_batch],
    num_episodes=collect_episodes_per_iteration)
```

Sources: [tf_agents/drivers/dynamic_episode_driver.py:45-259]()

### PyDriver

`PyDriver` runs a Python policy in a Python environment, making it suitable for environments that don't have TensorFlow implementations.

```python
driver = PyDriver(
    env=py_env,
    policy=py_policy,
    observers=[replay_buffer.add_batch],
    max_steps=max_steps,
    max_episodes=max_episodes)
```

Sources: [tf_agents/drivers/py_driver.py:33-146]()

### TFDriver

`TFDriver` is similar to the dynamic drivers but uses `tf.function` directly rather than a `tf.while_loop` for control flow.

```python
driver = TFDriver(
    env=tf_env,
    policy=tf_policy,
    observers=[replay_buffer.add_batch],
    max_steps=max_steps,
    max_episodes=max_episodes)
```

Sources: [tf_agents/drivers/tf_driver.py:35-134]()

## Experience Collection Flow

The following diagram illustrates how data flows through a driver during execution:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Pol as Policy
    participant Drv as Driver
    participant Obs as Observer
    
    Drv->>Env: reset() or current_time_step()
    Env->>Drv: time_step
    
    loop until termination condition
        Drv->>Pol: action(time_step, policy_state)
        Pol->>Drv: action_step
        Drv->>Env: step(action)
        Env->>Drv: next_time_step
        
        Drv->>Drv: trajectory.from_transition(time_step, action_step, next_time_step)
        Drv->>Obs: observer(trajectory)
        
        Note over Drv: Update time_step and policy_state
        Drv->>Drv: time_step = next_time_step
    end
```

Sources: [tf_agents/drivers/dynamic_step_driver.py:117-174](), [tf_agents/drivers/py_driver.py:100-146]()

## TensorFlow Driver Implementation

The TensorFlow-based drivers (`DynamicStepDriver` and `DynamicEpisodeDriver`) use a structured approach for their implementation:

```mermaid
graph TD
    subgraph "TensorFlow Driver Implementation"
        run["run()"] --> _run["_run()"]
        _run --> init["Initialize counter, time_step, policy_state"]
        init --> while_loop["tf.while_loop()"]
        
        while_loop --> |condition| loop_condition["_loop_condition_fn()"]
        while_loop --> |body| loop_body["_loop_body_fn()"]
        
        loop_body --> action["policy.action(time_step, policy_state)"]
        action --> step["env.step(action)"]
        step --> trajectory["trajectory.from_transition()"]
        trajectory --> update_observers["Call all observers"]
        update_observers --> update_counters["Update step/episode counters"]
        update_counters --> return_vars["Return updated variables"]
    end
```

The drivers are built on two key functions:

1. `_loop_condition_fn`: Determines when to stop the loop based on the number of steps or episodes
2. `_loop_body_fn`: Performs one iteration of the driver's operation, including:
   - Getting an action from the policy
   - Stepping the environment
   - Creating a trajectory
   - Notifying observers
   - Updating counters

Sources: [tf_agents/drivers/dynamic_step_driver.py:100-174](), [tf_agents/drivers/dynamic_episode_driver.py:102-177]()

## Observers

Observers are a crucial part of the driver architecture, allowing for flexible data processing. There are two types of observers:

1. **Trajectory Observers**: Process complete `Trajectory` objects
2. **Transition Observers**: Process tuples of `(time_step, action_step, next_time_step)`

Common uses for observers include:

- Adding data to replay buffers
- Computing metrics
- Visualizing agent behavior
- Logging statistics

TF-Agents testing utilities include several observer implementations:

```python
# Observer that counts steps
num_steps_observer = NumStepsObserver()

# Observer that counts episodes
num_episodes_observer = NumEpisodesObserver()

# Add trajectory to a replay buffer
replay_buffer_observer = replay_buffer.add_batch
```

Sources: [tf_agents/drivers/test_utils.py:212-285]()

## Example Usage

### Collecting Training Data

```python
# Create environment and policy
env = tf_py_environment.TFPyEnvironment(suite_gym.load('CartPole-v0'))
policy = random_tf_policy.RandomTFPolicy(env.time_step_spec(), env.action_spec())

# Create replay buffer
replay_buffer = tf_uniform_replay_buffer.TFUniformReplayBuffer(
    data_spec=policy.trajectory_spec,
    batch_size=env.batch_size,
    max_length=10000)

# Create and run driver to collect data
driver = DynamicStepDriver(
    env,
    policy,
    observers=[replay_buffer.add_batch],
    num_steps=200)

initial_time_step = env.reset()
driver.run(initial_time_step)
```

### Evaluating Agent Performance

```python
# Create metrics
avg_return = tf_metrics.AverageReturnMetric()
avg_episode_length = tf_metrics.AverageEpisodeLengthMetric()

# Create driver for evaluation
eval_driver = DynamicEpisodeDriver(
    env,
    eval_policy,
    observers=[avg_return, avg_episode_length],
    num_episodes=10)

# Run evaluation
eval_driver.run()
print(f"Average return: {avg_return.result().numpy()}")
print(f"Average episode length: {avg_episode_length.result().numpy()}")
```

## Integration with Bandit Environments

Drivers include special handling for bandit environments, which typically have episodes of length 1:

```python
if self._is_bandit_env:
    # For Bandits we create episodes of length 1.
    # Since the `next_time_step` is always of type LAST we need to replace
    # the step type of the current `time_step` to FIRST.
    batch_size = tf.shape(input=time_step.discount)
    time_step = time_step._replace(
        step_type=tf.fill(batch_size, ts.StepType.FIRST)
    )
```

This ensures that bandit environments generate proper trajectories despite their single-step nature.

Sources: [tf_agents/drivers/dynamic_step_driver.py:138-145](), [tf_agents/drivers/dynamic_episode_driver.py:147-154]()

## Driver Role in TF-Agents Architecture

Drivers form a critical link in the TF-Agents reinforcement learning loop:

```mermaid
graph TD
    subgraph "TF-Agents Reinforcement Learning Loop"
        Agent["Agent (e.g., DQN, SAC)"] --> |creates| Policy["Policy"]
        Policy --> |used_by| Driver["Driver"]
        Driver --> |interacts_with| Environment["Environment"]
        Driver --> |notifies| Observer["Observers"]
        Observer --> |adds_data_to| ReplayBuffer["Replay Buffer"]
        ReplayBuffer --> |provides_training_data_to| Agent
    end
```

By orchestrating the interaction between policies and environments, drivers facilitate both data collection for training and evaluation of agent performance, completing the reinforcement learning feedback loop.

Sources: [tf_agents/drivers/driver.py:28-85]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/data_converter.py](tf_agents/agents/data_converter.py)
- [tf_agents/agents/data_converter_test.py](tf_agents/agents/data_converter_test.py)
- [tf_agents/trajectories/policy_step.py](tf_agents/trajectories/policy_step.py)
- [tf_agents/trajectories/time_step.py](tf_agents/trajectories/time_step.py)
- [tf_agents/trajectories/time_step_test.py](tf_agents/trajectories/time_step_test.py)
- [tf_agents/trajectories/trajectory.py](tf_agents/trajectories/trajectory.py)
- [tf_agents/trajectories/trajectory_test.py](tf_agents/trajectories/trajectory_test.py)
- [tf_agents/typing/types.py](tf_agents/typing/types.py)
- [tf_agents/utils/value_ops.py](tf_agents/utils/value_ops.py)
- [tf_agents/utils/value_ops_test.py](tf_agents/utils/value_ops_test.py)

</details>



This document provides a detailed explanation of the core data structures used in TF-Agents for representing reinforcement learning concepts. These data structures form the foundation for how agents, environments, policies, and other components interact and exchange information. For information about how these data structures are used with specific specs, see [Specs System](#2.8).

## Overview of Core Data Structures

TF-Agents employs several key data structures to represent different aspects of the reinforcement learning process:

```mermaid
graph TD
    subgraph "Core Data Structures"
        TimeStep["TimeStep"]
        PolicyStep["PolicyStep"]
        Trajectory["Trajectory"]
        Transition["Transition"]
    end
    
    TimeStep --> |"used to create"| Trajectory
    TimeStep --> |"used in"| Transition
    PolicyStep --> |"used in"| Transition
    PolicyStep --> |"used to create"| Trajectory
    Trajectory --> |"can convert to"| Transition
    Transition --> |"can convert to"| Trajectory
```

Sources: [tf_agents/trajectories/time_step.py](), [tf_agents/trajectories/policy_step.py](). [tf_agents/trajectories/trajectory.py]()

## TimeStep

The `TimeStep` is a named tuple that represents a single step within an environment. It captures the observation, reward, discount factor, and step type at a specific point in time.

```mermaid
classDiagram
    class TimeStep {
        +step_type: StepType
        +observation: NestedSpecTensorOrArray
        +reward: NestedSpecTensorOrArray
        +discount: SpecTensorOrArray
        +is_first(): Bool
        +is_mid(): Bool
        +is_last(): Bool
    }
    
    class StepType {
        +FIRST: 0
        +MID: 1
        +LAST: 2
    }
    
    TimeStep --> StepType: uses
```

Sources: [tf_agents/trajectories/time_step.py:54-98]()

The `TimeStep` structure contains:

| Field | Description |
|-------|-------------|
| `step_type` | Enum value indicating position in episode: FIRST (0), MID (1), or LAST (2) |
| `observation` | The observation from the environment (can be nested tensors/arrays) |
| `reward` | The reward received after the previous action (can be nested tensors/arrays) |
| `discount` | Discount factor for future rewards (between 0 and 1) |

Helper methods:
- `is_first()`: Returns true if this is the first step in an episode
- `is_mid()`: Returns true if this is a middle step in an episode
- `is_last()`: Returns true if this is the final step in an episode

Factory functions for creating TimeStep instances:
- `restart(observation, batch_size, reward_spec)`: Creates a TimeStep with FIRST step_type
- `transition(observation, reward, discount)`: Creates a TimeStep with MID step_type
- `termination(observation, reward)`: Creates a TimeStep with LAST step_type and zero discount
- `truncation(observation, reward, discount)`: Creates a TimeStep with LAST step_type and specified discount

Sources: [tf_agents/trajectories/time_step.py:135-412]()

## PolicyStep

The `PolicyStep` is a named tuple that encapsulates the output of a policy when asked to generate an action based on an observation.

```mermaid
classDiagram
    class PolicyStep {
        +action: ActionType
        +state: NestedSpecTensorOrArray
        +info: NestedSpecTensorOrArray
        +replace(**kwargs): PolicyStep
    }
    
    class PolicyInfo {
        +log_probability: Float
    }
    
    PolicyStep --> PolicyInfo: may contain
```

Sources: [tf_agents/trajectories/policy_step.py:31-77]()

The `PolicyStep` structure contains:

| Field | Description |
|-------|-------------|
| `action` | The action to take, which can be either a concrete action or a distribution over actions |
| `state` | The state of the policy (e.g., RNN state) to feed back into the next policy call |
| `info` | Additional information from the policy (e.g., log probabilities) |

Utility functions:
- `replace(**kwargs)`: Creates a new PolicyStep with specified fields replaced
- `set_log_probability(info, log_probability)`: Helper to add log probability to info
- `get_log_probability(info, default_log_probability)`: Helper to extract log probability from info

Sources: [tf_agents/trajectories/policy_step.py:97-134]()

## Trajectory

The `Trajectory` is a named tuple that represents a sequence of aligned time steps, connecting observations with actions and their consequences.

```mermaid
classDiagram
    class Trajectory {
        +step_type: SpecTensorOrArray
        +observation: NestedSpecTensorOrArray
        +action: NestedSpecTensorOrArray
        +policy_info: NestedSpecTensorOrArray
        +next_step_type: SpecTensorOrArray
        +reward: NestedSpecTensorOrArray
        +discount: SpecTensorOrArray
        +is_first(): Bool
        +is_mid(): Bool
        +is_last(): Bool
        +is_boundary(): Bool
        +replace(**kwargs): Trajectory
    }
```

Sources: [tf_agents/trajectories/trajectory.py:36-124]()

The `Trajectory` structure contains:

| Field | Description |
|-------|-------------|
| `step_type` | Step type of the current time step (FIRST, MID, LAST) |
| `observation` | Observation from the current time step |
| `action` | Action taken at the current time step |
| `policy_info` | Policy information related to the action |
| `next_step_type` | Step type of the next time step |
| `reward` | Reward received after taking the action |
| `discount` | Discount factor for future rewards |

Helper methods:
- `is_first()`: Returns true if step_type is FIRST
- `is_mid()`: Returns true if step_type is MID and next_step_type is MID
- `is_last()`: Returns true if next_step_type is LAST
- `is_boundary()`: Returns true if step_type is LAST (episode boundary)
- `replace(**kwargs)`: Creates a new Trajectory with specified fields replaced

Factory functions for creating Trajectory instances:
- `first(observation, action, policy_info, reward, discount)`: Creates a Trajectory from FIRST to MID
- `mid(observation, action, policy_info, reward, discount)`: Creates a Trajectory from MID to MID
- `last(observation, action, policy_info, reward, discount)`: Creates a Trajectory from MID to LAST
- `single_step(observation, action, policy_info, reward, discount)`: Creates a Trajectory from FIRST to LAST
- `boundary(observation, action, policy_info, reward, discount)`: Creates a Trajectory from LAST to FIRST
- `from_episode(observation, action, policy_info, reward, discount=None)`: Creates a Trajectory from tensors representing a full episode
- `from_transition(time_step, action_step, next_time_step)`: Creates a Trajectory from a Transition

Sources: [tf_agents/trajectories/trajectory.py:262-647]()

## Transition

The `Transition` is a named tuple that represents a state-action-state transition in an MDP (Markov Decision Process).

```mermaid
classDiagram
    class Transition {
        +time_step: TimeStep
        +action_step: PolicyStep
        +next_time_step: TimeStep
        +replace(**kwargs): Transition
    }
    
    Transition --> TimeStep: contains
    Transition --> PolicyStep: contains
```

Sources: [tf_agents/trajectories/trajectory.py:128-195]()

The `Transition` structure contains:

| Field | Description |
|-------|-------------|
| `time_step` | The initial time step (S) |
| `action_step` | The action step (A) |
| `next_time_step` | The resulting next time step (S') |

Helper methods:
- `replace(**kwargs)`: Creates a new Transition with specified fields replaced

Functions for converting between Trajectory and Transition:
- `to_transition(trajectory, next_trajectory=None)`: Converts a Trajectory to a Transition
- `to_n_step_transition(trajectory, gamma)`: Creates an n-step Transition with discounted rewards
- `to_transition_spec(trajectory_spec)`: Creates a Transition spec from a Trajectory spec

Sources: [tf_agents/trajectories/trajectory.py:650-875]()

## Data Flow in Reinforcement Learning

The following diagram illustrates how these data structures are used in the reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Agent
    participant Policy as Policy
    
    Env->>Agent: TimeStep(observation)
    Agent->>Policy: observation
    Policy->>Agent: PolicyStep(action, state, info)
    Agent->>Env: action
    Env->>Agent: TimeStep(next_observation, reward)
    
    Note over Agent: Agent creates Trajectory from<br/>TimeStep + PolicyStep + next TimeStep
    
    Agent->>Agent: Learn from Trajectory/Transition
```

Sources: [tf_agents/trajectories/trajectory.py:614-647](), [tf_agents/trajectories/time_step.py:54-98](), [tf_agents/trajectories/policy_step.py:31-77]()

## Types and Utilities

TF-Agents defines various type aliases and utility functions to work with these data structures:

```mermaid
graph TD
    subgraph "Types System"
        TimeStep["TimeStep type alias"]
        PolicyStep["PolicyStep type alias"]
        Trajectory["Trajectory type alias"]
        Tensor["Tensor type alias"]
        Array["Array type alias"]
        TensorOrArray["TensorOrArray type alias"]
        NestedTensor["NestedTensor type alias"]
        NestedArray["NestedArray type alias"]
    end
    
    TimeStep --> Tensor
    TimeStep --> Array
    PolicyStep --> Tensor
    PolicyStep --> Array
    Trajectory --> Tensor
    Trajectory --> Array
    TensorOrArray --> Tensor
    TensorOrArray --> Array
    NestedTensor --> Tensor
    NestedArray --> Array
```

Sources: [tf_agents/typing/types.py:103-106]()

The library includes various utility functions to work with these data structures:

### Experience Conversion

The `experience_to_transitions` function converts a Trajectory experience to Transitions:

```python
def experience_to_transitions(experience: Trajectory, squeeze_time_dim: bool) -> Transition
```

Sources: [tf_agents/trajectories/trajectory.py:898-909]()

### N-Step Returns

The `discounted_return` function computes discounted returns for sequences of rewards:

```python
def discounted_return(rewards, discounts, final_value=None, time_major=True, provide_all_returns=True)
```

This is especially useful for calculating target values in TD learning.

Sources: [tf_agents/utils/value_ops.py:21-99]()

### Generalized Advantage Estimation

The `generalized_advantage_estimation` function implements GAE for computing advantages:

```python
def generalized_advantage_estimation(values, final_value, discounts, rewards, td_lambda=1.0, time_major=True)
```

This is used in policy gradient methods like PPO.

Sources: [tf_agents/utils/value_ops.py:102-164]()

## Data Converters

TF-Agents provides data converters to make it easier to work with different data structures:

```mermaid
graph TD
    subgraph "Data Converters"
        DataContext["DataContext"]
        AsTrajectory["AsTrajectory"]
        AsTransition["AsTransition"]
        AsNStepTransition["AsNStepTransition"]
        AsHalfTransition["AsHalfTransition"]
    end
    
    DataContext --> AsTrajectory
    DataContext --> AsTransition
    DataContext --> AsNStepTransition
    DataContext --> AsHalfTransition
    
    AsTrajectory --> Trajectory["Trajectory"]
    AsTransition --> Transition["Transition"]
    AsNStepTransition --> Transition
    AsHalfTransition --> Transition
```

Sources: [tf_agents/agents/data_converter.py:68-574]()

The `DataContext` class stores specifications needed for data conversion operations. The data converters facilitate moving between different representations, validating data, and pruning unnecessary information:

- `AsTrajectory`: Converts other data types to Trajectory
- `AsTransition`: Converts other data types to Transition
- `AsNStepTransition`: Creates n-step Transitions with discounted rewards
- `AsHalfTransition`: Creates a special type of Transition for particular algorithms

Sources: [tf_agents/agents/data_converter.py:293-574]()

## Reinforcement Learning Data Structure Relationships

This diagram shows how the core data structures in TF-Agents relate to common reinforcement learning concepts:

```mermaid
graph TD
    subgraph "Reinforcement Learning Concepts"
        State["State (S)"]
        Action["Action (A)"]
        Reward["Reward (R)"]
        NextState["Next State (S')"]
        Discount["Discount (γ)"]
        Episode["Episode"]
    end
    
    subgraph "TF-Agents Data Structures"
        TS["TimeStep"]
        PS["PolicyStep"]
        TR["Trajectory"]
        TN["Transition"]
    end
    
    State --> TS
    Action --> PS
    Reward --> TS
    NextState --> TS
    Discount --> TS
    
    TS --> TR
    PS --> TR
    TS --> TN
    PS --> TN
    
    Episode --> TR
```

Sources: [tf_agents/trajectories/time_step.py](), [tf_agents/trajectories/policy_step.py](), [tf_agents/trajectories/trajectory.py]()

This diagram illustrates how TF-Agents data structures map to the components of the standard reinforcement learning formulation where an agent interacts with an environment by taking actions based on observations, receiving rewards, and transitioning to new states.

---

# Page: Specs System

# Specs System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/tf_policy.py](tf_agents/policies/tf_policy.py)
- [tf_agents/policies/tf_policy_test.py](tf_agents/policies/tf_policy_test.py)
- [tf_agents/specs/distribution_spec.py](tf_agents/specs/distribution_spec.py)
- [tf_agents/specs/distribution_spec_test.py](tf_agents/specs/distribution_spec_test.py)
- [tf_agents/specs/tensor_spec.py](tf_agents/specs/tensor_spec.py)
- [tf_agents/specs/tensor_spec_test.py](tf_agents/specs/tensor_spec_test.py)

</details>



The Specs System in TF-Agents provides a fundamental framework for describing the shape, data type, and constraints of tensors used throughout the reinforcement learning pipeline. It allows different components to communicate expectations about data formats, validate inputs and outputs, and generate appropriate initial values or samples.

This page covers the core specification classes and utility functions that make up the Specs System. For information about how these specs are used by other components, see [Environments](#2.2), [Policies](#2.3), and [Networks](#2.4).

## Key Concepts

The Specs System is built around several key specification classes that describe different types of data structures:

```mermaid
classDiagram
    class "TensorSpec" {
        +shape: TensorShape
        +dtype: DType
        +name: str
    }
    
    class "BoundedTensorSpec" {
        +shape: TensorShape
        +dtype: DType
        +name: str
        +minimum: Tensor
        +maximum: Tensor
    }
    
    class "ArraySpec" {
        +shape: tuple
        +dtype: np.dtype
        +name: str
    }
    
    class "BoundedArraySpec" {
        +shape: tuple
        +dtype: np.dtype
        +name: str
        +minimum: np.ndarray
        +maximum: np.ndarray
    }
    
    class "DistributionSpec" {
        +builder: Callable
        +input_params_spec: TensorSpec
        +sample_spec: TensorSpec
        +distribution_parameters: dict
    }
    
    "TensorSpec" <|-- "BoundedTensorSpec"
    "ArraySpec" <|-- "BoundedArraySpec"
```

Sources: [tf_agents/specs/tensor_spec.py:41-42](), [tf_agents/specs/distribution_spec.py:29-97]()

## Spec Types

### TensorSpec and BoundedTensorSpec

`TensorSpec` is the basic specification for TensorFlow tensors, describing shape, dtype, and an optional name. `BoundedTensorSpec` extends this with minimum and maximum values, which is especially useful for action spaces in reinforcement learning.

```python
# Example of creating TensorSpec and BoundedTensorSpec
observation_spec = tf.TensorSpec([4], tf.float32, name='observations')
action_spec = tensor_spec.BoundedTensorSpec([2], tf.float32, -1.0, 1.0, name='actions')
```

TF-Agents directly uses TensorFlow's built-in `tf.TensorSpec` and `BoundedTensorSpec` classes.

Sources: [tf_agents/specs/tensor_spec.py:41-42]()

### ArraySpec and BoundedArraySpec

`ArraySpec` and `BoundedArraySpec` serve the same purpose as their tensor counterparts but for NumPy arrays instead of TensorFlow tensors. These are typically used in environments that operate with NumPy rather than TensorFlow.

Sources: [tf_agents/specs/tensor_spec.py:29]()

### DistributionSpec

`DistributionSpec` describes a TensorFlow Probability distribution. This is commonly used when dealing with stochastic policies that output probability distributions over actions rather than deterministic actions.

```python
# Example of using DistributionSpec
from tensorflow_probability import distributions as tfd
input_param_spec = tensor_spec.TensorSpec((3,), dtype=tf.float32)
sample_spec = tensor_spec.TensorSpec((1,), dtype=tf.int32)
categorical_spec = distribution_spec.DistributionSpec(
    tfd.Categorical, 
    input_param_spec, 
    sample_spec=sample_spec,
    logits=[0.2, 0.3, 0.5], 
    validate_args=True
)
```

Sources: [tf_agents/specs/distribution_spec.py:29-97]()

## Spec System in Context

The following diagram illustrates how specs are used across the TF-Agents infrastructure:

```mermaid
graph TD
    subgraph "Environment"
        EnvironmentSpec["Environment Specs"]
        ObsSpec["Observation Spec"]
        ActionSpec["Action Spec"]
        
        EnvironmentSpec --> ObsSpec
        EnvironmentSpec --> ActionSpec
    end
    
    subgraph "Policy"
        PolicyStateSpec["Policy State Spec"]
        InfoSpec["Info Spec"]
        TFPolicy["TFPolicy Class"]
        
        TFPolicy --> PolicyStateSpec
        TFPolicy --> InfoSpec
    end
    
    subgraph "Networks"
        NetworkInputSpec["Network Input Spec"]
        NetworkOutputSpec["Network Output Spec"]
    end
    
    subgraph "Data Structures"
        TimeStepSpec["TimeStep Spec"]
        TrajectorySpec["Trajectory Spec"]
        PolicyStepSpec["PolicyStep Spec"]
    end
    
    TimeStepSpec --> ObsSpec
    ActionSpec --> NetworkInputSpec
    ObsSpec --> NetworkInputSpec
    NetworkOutputSpec --> ActionSpec
    
    TFPolicy --> TimeStepSpec
    TFPolicy --> ActionSpec
    
    TrajectorySpec --> TimeStepSpec
    TrajectorySpec --> PolicyStepSpec
    PolicyStepSpec --> ActionSpec
    PolicyStepSpec --> InfoSpec
    PolicyStepSpec --> PolicyStateSpec
```

Sources: [tf_agents/policies/tf_policy.py:116-180](), [tf_agents/policies/tf_policy.py:218-226]()

## Core Functionality

The Specs System provides a rich set of utility functions for working with specs:

### Type Checking

Functions to determine properties of specs:

```python
is_bounded(spec)  # Check if a spec has minimum and maximum values
is_discrete(spec)  # Check if a spec represents discrete values (integers)
is_continuous(spec)  # Check if a spec represents continuous values (floating-point)
```

Sources: [tf_agents/specs/tensor_spec.py:45-63]()

### Conversion Between Specs

Functions to convert between different types of specs:

```python
from_spec(spec)  # Convert an ArraySpec to a TensorSpec
to_array_spec(tensor_spec)  # Convert a TensorSpec to an ArraySpec
```

Sources: [tf_agents/specs/tensor_spec.py:66-115]()

### Sampling

Generate random values that conform to a spec:

```python
sample_bounded_spec(spec, seed=None, outer_dims=None)  # Sample from a BoundedSpec
sample_spec_nest(structure, seed=None, outer_dims=())  # Sample from a nest of specs
```

Sources: [tf_agents/specs/tensor_spec.py:235-433]()

### Zero Initialization

Create zero tensors that conform to a spec:

```python
zero_spec_nest(specs, outer_dims=None)  # Create zero tensors for a nest of specs
```

Sources: [tf_agents/specs/tensor_spec.py:436-469]()

### Dimension Manipulation

Add or remove dimensions from specs:

```python
add_outer_dims_nest(specs, outer_dims)  # Add outer dimensions to a nest of specs
add_outer_dim(specs, dim=None)  # Add a single outer dimension
remove_outer_dims_nest(specs, num_outer_dims)  # Remove outer dimensions
```

Sources: [tf_agents/specs/tensor_spec.py:472-588]()

### Serialization

Save and load specs:

```python
to_proto(spec)  # Convert a spec to a protobuf
from_proto(spec_proto)  # Create a spec from a protobuf
to_pbtxt_file(output_path, spec)  # Save a spec to a file
from_pbtxt_file(spec_path)  # Load a spec from a file
```

Sources: [tf_agents/specs/tensor_spec.py:591-632]()

## Usage in Policies

The Specs System plays a crucial role in defining and validating policies. The `TFPolicy` class, which is the base class for all TensorFlow policies in TF-Agents, relies heavily on specs:

```mermaid
sequenceDiagram
    participant User
    participant TFPolicy as "TFPolicy"
    participant ActionMethod as "action()"
    participant ValidationUtils as "nest_utils"
    
    User->>TFPolicy: Create policy with specs
    Note over TFPolicy: Stores time_step_spec, action_spec, policy_state_spec, info_spec
    
    User->>ActionMethod: Call with time_step, policy_state
    
    alt validate_args is True
        ActionMethod->>ValidationUtils: prune_extra_keys(time_step_spec, time_step)
        ActionMethod->>ValidationUtils: prune_extra_keys(policy_state_spec, policy_state)
        ActionMethod->>ValidationUtils: assert_same_structure(time_step, time_step_spec)
        ActionMethod->>ValidationUtils: assert_same_structure(policy_state, policy_state_spec)
    end
    
    ActionMethod->>TFPolicy: _action(time_step, policy_state, seed)
    
    alt validate_args is True
        ActionMethod->>ValidationUtils: assert_same_structure(step.action, action_spec)
        ActionMethod->>ValidationUtils: assert_same_structure(step, policy_step_spec)
        ActionMethod->>ActionMethod: Check dtype compatibility
    end
    
    ActionMethod->>User: Return PolicyStep
```

Sources: [tf_agents/policies/tf_policy.py:276-381]()

## Common Usage Patterns

### Creating and Using Specs

```python
# Define observation and action specs
observation_spec = tensor_spec.TensorSpec([4], tf.float32, name='observations')
action_spec = tensor_spec.BoundedTensorSpec([2], tf.float32, -1.0, 1.0, name='actions')

# Create a time step spec from observation spec
time_step_spec = ts.time_step_spec(observation_spec)

# Create a policy using these specs
policy = MyPolicy(time_step_spec, action_spec)
```

### Initializing States

```python
# Get initial policy state for a batch of 32 environments
batch_size = 32
initial_state = policy.get_initial_state(batch_size)
```

Under the hood, this calls `tensor_spec.zero_spec_nest()` to create appropriately shaped zero tensors.

Sources: [tf_agents/policies/tf_policy.py:630-643]()

### Sampling from Specs

```python
# Sample random actions according to the action spec
random_actions = tensor_spec.sample_spec_nest(action_spec, outer_dims=[batch_size])
```

### Validating Data Against Specs

Policies automatically validate inputs and outputs against their specs when `validate_args=True`:

```python
# This will raise an error if time_step doesn't match time_step_spec
policy_step = policy.action(time_step)
```

Sources: [tf_agents/policies/tf_policy.py:312-379]()

## Conclusion

The Specs System is a fundamental building block in TF-Agents that enables different components to communicate their requirements and validate their inputs and outputs. By providing a standardized way to describe tensors, it simplifies the implementation of reinforcement learning algorithms and helps prevent errors due to shape or type mismatches.

Understanding the Specs System is essential for working with TF-Agents, whether you're implementing custom environments, policies, or networks.

---

# Page: Reinforcement Learning Agents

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

# Page: Value-Based Agents

# Value-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py](tf_agents/agents/categorical_dqn/categorical_dqn_agent.py)
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent_test.py](tf_agents/agents/categorical_dqn/categorical_dqn_agent_test.py)
- [tf_agents/agents/dqn/dqn_agent.py](tf_agents/agents/dqn/dqn_agent.py)
- [tf_agents/agents/dqn/dqn_agent_test.py](tf_agents/agents/dqn/dqn_agent_test.py)
- [tf_agents/networks/categorical_q_network.py](tf_agents/networks/categorical_q_network.py)
- [tf_agents/networks/categorical_q_network_test.py](tf_agents/networks/categorical_q_network_test.py)
- [tf_agents/networks/encoding_network.py](tf_agents/networks/encoding_network.py)
- [tf_agents/networks/encoding_network_test.py](tf_agents/networks/encoding_network_test.py)
- [tf_agents/networks/q_network.py](tf_agents/networks/q_network.py)
- [tf_agents/networks/q_network_test.py](tf_agents/networks/q_network_test.py)
- [tf_agents/networks/q_rnn_network.py](tf_agents/networks/q_rnn_network.py)
- [tf_agents/networks/q_rnn_network_test.py](tf_agents/networks/q_rnn_network_test.py)
- [tf_agents/policies/categorical_q_policy.py](tf_agents/policies/categorical_q_policy.py)
- [tf_agents/policies/categorical_q_policy_test.py](tf_agents/policies/categorical_q_policy_test.py)
- [tf_agents/policies/q_policy.py](tf_agents/policies/q_policy.py)

</details>



This document provides a comprehensive overview of value-based reinforcement learning agents in the TensorFlow Agents (TF-Agents) library. Value-based methods learn to estimate the expected return (value) of states or state-action pairs, using these estimates to derive optimal policies. For policy-gradient methods, see [Policy-Gradient Agents](#3.2), and for actor-critic methods, see [Actor-Critic Agents](#3.3).

## Overview of Value-Based Methods

Value-based reinforcement learning methods focus on estimating value functions (Q-functions) that predict the expected cumulative reward from taking specific actions in specific states. The TF-Agents library implements several value-based agents:

1. **DQN (Deep Q-Network)** - The classic algorithm combining Q-learning with deep neural networks
2. **Double DQN (DDQN)** - An extension that addresses overestimation bias in standard DQN
3. **Dueling DQN (D3QN)** - Using a specialized network architecture that separates state value and action advantage
4. **Categorical DQN (C51)** - A distributional approach that learns the full distribution of returns

```mermaid
graph TD
    subgraph "Value-Based Agents in TF-Agents"
        DQN["DqnAgent"] --> Base["TFAgent Base Class"]
        DDQN["DdqnAgent"] --> DQN
        D3QN["D3qnAgent"] --> DQN
        CatDQN["CategoricalDqnAgent"] --> DQN
    end
    
    subgraph "Policy Types"
        QPolicy["QPolicy"]
        EpsilonGreedy["EpsilonGreedyPolicy"]
        Boltzmann["BoltzmannPolicy"]
        Greedy["GreedyPolicy"] 
        CatQPolicy["CategoricalQPolicy"]
    end
    
    subgraph "Network Types"
        QNet["QNetwork"]
        CatQNet["CategoricalQNetwork"]
    end
    
    DQN --> QNet
    DQN --> |"uses"| QPolicy
    DDQN --> QNet
    D3QN --> QNet
    CatDQN --> CatQNet
    CatDQN --> |"uses"| CatQPolicy
    
    QPolicy --> |"wrapped by"| EpsilonGreedy
    QPolicy --> |"wrapped by"| Boltzmann
    QPolicy --> |"wrapped by"| Greedy
    CatQPolicy --> |"wrapped by"| EpsilonGreedy
    CatQPolicy --> |"wrapped by"| Boltzmann
    CatQPolicy --> |"wrapped by"| Greedy
```

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:16-26]()
- [tf_agents/agents/dqn/dqn_agent.py:82-90]()
- [tf_agents/agents/dqn/dqn_agent.py:649-657]()
- [tf_agents/agents/dqn/dqn_agent.py:704-712]()
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:16-23]()
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:50-52]()

## Core Components

Value-based agents in TF-Agents share several key components:

### Q-Networks

Q-networks approximate the action-value function (Q-function), which estimates the expected return for taking a specific action in a specific state. TF-Agents offers several types of Q-networks:

1. **QNetwork** - Standard feed-forward network that outputs a Q-value for each action
2. **CategoricalQNetwork** - Outputs a probability distribution over a fixed set of values for each action
3. **QRnnNetwork** - Recurrent Q-network for partially observable environments

```mermaid
graph TD
    subgraph "Q-Network Hierarchy in TF-Agents"
        QNet["QNetwork"] --> Network["Network Base Class"]
        CatQNet["CategoricalQNetwork"] --> Network
        QRnnNet["QRnnNetwork"] --> LSTMEnc["LSTMEncodingNetwork"]
        LSTMEnc --> Network
    end
    
    subgraph "Internal Components"
        EncodingNetwork["EncodingNetwork"]
        PreprocessingLayers["Preprocessing Layers"]
        Dense["Dense Layers"]
        Conv["Conv Layers (Optional)"]
    end
    
    QNet --> EncodingNetwork
    QNet --> QValueLayer["Q-Value Layer"]
    
    CatQNet --> |"uses"| QNet
    CatQNet --> Reshape["Reshape to [batch, actions, atoms]"]
    
    EncodingNetwork --> PreprocessingLayers
    EncodingNetwork --> Conv
    EncodingNetwork --> Dense
```

Sources:
- [tf_agents/networks/q_network.py:42-44]()
- [tf_agents/networks/categorical_q_network.py:34-36]()
- [tf_agents/networks/q_rnn_network.py:30-32]()
- [tf_agents/networks/encoding_network.py:83-85]() 

### Policies

Value-based agents use various policies derived from Q-values:

1. **QPolicy** - Base policy used by DQN, converts Q-values to a categorical distribution
2. **CategoricalQPolicy** - Used by Categorical DQN, handles distributional Q-values
3. **Wrapper Policies**:
   - **EpsilonGreedyPolicy** - Selects random actions with probability ε
   - **BoltzmannPolicy** - Samples actions from a softmax distribution over Q-values
   - **GreedyPolicy** - Always selects the highest-value action

Sources:
- [tf_agents/policies/q_policy.py:38-40]() 
- [tf_agents/policies/categorical_q_policy.py:38-40]()

## DQN Agent

The DQN Agent is the foundational value-based agent in TF-Agents, implementing the Deep Q-Network algorithm.

### DQN Algorithm Overview

DQN uses a neural network to approximate the Q-function, combines Q-learning with experience replay and a target network to stabilize training.

```mermaid
flowchart TD
    subgraph "DQN Training Loop"
        CollectData["Collect Experience"] --> SampleBatch["Sample Batch from Replay Buffer"]
        SampleBatch --> ComputeQValues["Compute Q-Values from Current Network"]
        ComputeQValues --> ComputeTargetQValues["Compute Target Q-Values from Target Network"]
        ComputeTargetQValues --> ComputeTDTargets["Compute TD Targets: rewards + γ * max(target_Q)"]
        ComputeTDTargets --> ComputeTDLoss["Compute TD Loss"]
        ComputeTDLoss --> UpdateQNetwork["Update Q-Network"]
        UpdateQNetwork --> UpdateTargetNetwork["Periodically Update Target Network"]
        UpdateTargetNetwork --> CollectData
    end
```

### Key Implementation Details

The DQN agent in TF-Agents supports several advanced features:

1. **N-step Updates** - Compute returns over multiple steps for more efficient learning
2. **Various Exploration Strategies** - Epsilon-greedy or Boltzmann exploration
3. **Target Network Updates** - Soft or hard updates with configurable frequencies
4. **Custom TD Loss Functions** - Support for different loss functions like Huber loss
5. **Observation and Action Constraint Support** - Can handle constrained action spaces

#### Core Methods

- **_loss** - Calculates TD loss by comparing estimated Q-values with target values
- **_compute_q_values** - Extracts Q-values for selected actions 
- **_compute_next_q_values** - Computes target Q-values using target network
- **_train** - Updates networks using computed gradients

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:82-90]()
- [tf_agents/agents/dqn/dqn_agent.py:462-579]()
- [tf_agents/agents/dqn/dqn_agent.py:410-449]()
- [tf_agents/agents/dqn/dqn_agent.py:604-645]()

## Double DQN Agent

Double DQN addresses the overestimation bias found in standard DQN by decoupling action selection from action evaluation.

### Algorithm Differences

In standard DQN, the target Q-value is computed as:
```
target_Q = rewards + γ * max(target_Q-values)
```

In Double DQN, it becomes:
```
best_actions = argmax(online_Q-values)
target_Q = rewards + γ * target_Q-values[best_actions]
```

### Implementation Details

The Double DQN agent extends the base DQN agent by overriding the `_compute_next_q_values` method:

```mermaid
flowchart LR
    subgraph "Double DQN Action Evaluation"
        OnlineQNet["Online Q-Network"] --> BestActions["Select Best Actions"]
        BestActions --> TargetQValues["Evaluate with Target Network"]
        TargetQValues --> TDTargets["Compute TD Targets"]
    end
```

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:649-657]()
- [tf_agents/agents/dqn/dqn_agent.py:659-700]()

## Dueling DQN Agent

Dueling DQN (D3QN) introduces a specialized network architecture that separates the state value function and the action advantage function.

### Algorithm Differences

The D3QN architecture computes:
1. A state value function V(s) for each state 
2. An advantage function A(s,a) for each action
3. Combines them to get Q-values: Q(s,a) = V(s) + A(s,a) - mean(A(s,·))

### Implementation Details

Like Double DQN, the D3QN agent primarily differs in the `_compute_next_q_values` method, using both networks to compute next action values.

Sources:
- [tf_agents/agents/dqn/dqn_agent.py:704-712]()
- [tf_agents/agents/dqn/dqn_agent.py:714-753]()

## Categorical DQN Agent

Categorical DQN (C51) represents the Q-function as a probability distribution over a fixed set of values rather than a single expected value.

### Distributional Value Representation

Instead of estimating E[Z], where Z is the return, Categorical DQN estimates the entire distribution of Z using a fixed set of "atoms" (discrete values).

```mermaid
flowchart TD
    subgraph "Categorical DQN Distribution"
        Input["State Input"] --> CatQNet["Categorical Q-Network"]
        CatQNet --> LogitsPerAction["Logits for Each Action"]
        LogitsPerAction --> ProbsPerAtom["Probabilities per Atom"]
        ProbsPerAtom --> ValueDist["Value Distribution"]
        
        subgraph "51 Atoms (Default)"
            MinQ["min_q_value (e.g., -10)"] --- Middle["..."] --- MaxQ["max_q_value (e.g., +10)"]
        end
        
        ValueDist --> ExpectedQ["Expected Q = Σ(prob_i * atom_i)"]
        ValueDist --> FullDistribution["Full Distribution for Better Decision-making"]
    end
```

### Key Implementation Details

Categorical DQN extends the base DQN agent with the following main differences:

1. **CategoricalQNetwork** - Outputs a distribution over atoms for each action
2. **Distribution Projection** - Projects the Bellman update onto the fixed set of atoms 
3. **Loss Function** - Uses cross-entropy loss instead of mean squared error
4. **CategoricalQPolicy** - Policy that uses distributional Q-values for action selection

Sources:
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:50-52]()
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py:271-518]()
- [tf_agents/networks/categorical_q_network.py:34-36]()
- [tf_agents/policies/categorical_q_policy.py:38-40]()

## Usage Example

Here's how to create and train a DQN agent in TF-Agents:

```python
# Create the environment
train_env = tf_py_environment.TFPyEnvironment(suite_gym.load('CartPole-v0'))
eval_env = tf_py_environment.TFPyEnvironment(suite_gym.load('CartPole-v0')) 

# Create the Q-network
q_net = q_network.QNetwork(
    train_env.observation_spec(),
    train_env.action_spec(),
    fc_layer_params=(100, 50)
)

# Create the agent
agent = dqn_agent.DqnAgent(
    train_env.time_step_spec(),
    train_env.action_spec(),
    q_network=q_net,
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    td_errors_loss_fn=common.element_wise_huber_loss,
    train_step_counter=tf.Variable(0)
)
agent.initialize()

# Create policies
eval_policy = agent.policy
collect_policy = epsilon_greedy_policy.EpsilonGreedyPolicy(
    agent.policy, epsilon=0.1)

# Create replay buffer
replay_buffer = tf_uniform_replay_buffer.TFUniformReplayBuffer(
    agent.collect_data_spec,
    batch_size=train_env.batch_size,
    max_length=100000)

# Collect and train
# [Collection and training code follows]
```

## Comparison of Value-Based Agents

| Agent Type | Key Feature | Main Advantage | Implementation Differences |
|------------|-------------|---------------|----------------------------|
| DQN | Standard Q-learning with neural networks | Foundation for all other value-based agents | Base implementation |
| Double DQN | Separates action selection and evaluation | Reduces overestimation bias | Overrides `_compute_next_q_values` |
| Dueling DQN | Separates state value and action advantage | Better policy evaluation | Specialized network architecture and `_compute_next_q_values` |
| Categorical DQN | Learns distribution of returns | More robust learning, especially with multi-modal returns | Completely different network output and loss function |

Sources:
- [tf_agents/agents/dqn/dqn_agent.py]()
- [tf_agents/agents/categorical_dqn/categorical_dqn_agent.py]()

## Networks Used by Value-Based Agents

Value-based agents rely on different network architectures depending on the algorithm:

### QNetwork

The standard network for DQN, DDQN, and D3QN, it outputs a Q-value for each action using an encoding network followed by a dense layer.

```mermaid
flowchart LR
    subgraph "QNetwork Architecture"
        Input["Input Observation"] --> PreProcessing["Preprocessing (Optional)"]
        PreProcessing --> EncodingNet["Encoding Network"]
        EncodingNet --> Conv["Conv Layers (Optional)"]
        Conv --> FC["FC Layers"]
        FC --> QValues["Q-Values Output"]
    end
```

Sources:
- [tf_agents/networks/q_network.py:42-44]()
- [tf_agents/networks/q_network.py:46-158]()

### QRnnNetwork

Used for partially observable environments, adds recurrent layers to maintain state information.

Sources:
- [tf_agents/networks/q_rnn_network.py:30-32]()
- [tf_agents/networks/q_rnn_network.py:33-124]()

### CategoricalQNetwork 

Used by Categorical DQN, outputs a distribution over atoms for each action.

```mermaid
flowchart LR
    subgraph "CategoricalQNetwork Architecture"
        Input["Input Observation"] --> QNetwork["QNetwork"]
        QNetwork --> Logits["Flat Logits"]
        Logits --> Reshape["Reshape [batch, actions, atoms]"]
        Reshape --> AtomLogits["Atom Logits per Action"]
    end
```

Sources:
- [tf_agents/networks/categorical_q_network.py:34-36]()
- [tf_agents/networks/categorical_q_network.py:37-144]()

## Summary

Value-based agents in TF-Agents provide a comprehensive set of implementations for modern deep Q-learning algorithms. The library offers flexibility in network architecture, exploration strategies, and algorithm variants to address different reinforcement learning challenges. The modular design allows for easy extension and customization of these algorithms.

---

# Page: Policy-Gradient Agents

# Policy-Gradient Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/ppo/ppo_agent.py](tf_agents/agents/ppo/ppo_agent.py)
- [tf_agents/agents/ppo/ppo_agent_test.py](tf_agents/agents/ppo/ppo_agent_test.py)
- [tf_agents/agents/ppo/ppo_policy.py](tf_agents/agents/ppo/ppo_policy.py)
- [tf_agents/agents/ppo/ppo_policy_test.py](tf_agents/agents/ppo/ppo_policy_test.py)
- [tf_agents/agents/ppo/ppo_utils.py](tf_agents/agents/ppo/ppo_utils.py)
- [tf_agents/agents/ppo/ppo_utils_test.py](tf_agents/agents/ppo/ppo_utils_test.py)

</details>



This document provides a comprehensive overview of policy-gradient reinforcement learning agents in TF-Agents. Policy-gradient methods are a family of reinforcement learning algorithms that directly optimize the policy function by estimating the gradient of expected rewards with respect to the policy parameters. This page focuses on REINFORCE and PPO (Proximal Policy Optimization) implementations in TF-Agents.

For information about value-based methods like DQN, see [Value-Based Agents](#3.1). For actor-critic methods that combine aspects of both value-based and policy-gradient approaches, see [Actor-Critic Agents](#3.3).

## Policy Gradient Methods: Overview

Policy gradient methods directly optimize the policy parameters by performing gradient ascent on the expected return. Unlike value-based methods that learn a value function and derive a policy, policy gradient methods learn the policy directly, which offers several advantages:

- Can learn stochastic policies
- Better convergence properties in certain environments
- Naturally handle continuous action spaces
- Can learn in partially observable environments

```mermaid
flowchart TD
    subgraph "Policy Gradient Approach"
        PG_Policy["Policy Network\nπ(a|s; θ)"] --> PG_Action["Action\nSampling"]
        PG_Action --> PG_Environment["Environment"]
        PG_Environment --> PG_Reward["Reward r"]
        PG_Reward --> PG_UpdatePolicy["Update Policy\nθ = θ + α∇J(θ)"]
        PG_UpdatePolicy --> PG_Policy
    end

    style PG_Policy fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PG_Environment fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PG_UpdatePolicy fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:16-57](). This file contains a docstring explaining how policy gradients work, particularly focusing on the PPO algorithm.

## REINFORCE Algorithm

The REINFORCE algorithm (also known as vanilla policy gradient) is the simplest policy gradient method. It updates policy parameters using the gradient:

$$\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta} [\nabla_\theta \log \pi_\theta(a|s) \cdot G_t]$$

Where:
- $\pi_\theta$ is the policy parameterized by $\theta$
- $G_t$ is the return (cumulative discounted reward) from time step $t$

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm"
        direction TB
        Init["Initialize policy parameters θ"] --> Collect["Collect trajectory using policy πθ"]
        Collect --> Calculate["Calculate returns Gt for each time step t"]
        Calculate --> Update["Update policy: θ = θ + α∇θlog π(at|st)Gt"]
        Update --> Converged{"Converged?"}
        Converged -->|"No"| Collect
        Converged -->|"Yes"| Done["Done"]
    end
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Calculate fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Update fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:100-150]()

## PPO (Proximal Policy Optimization)

PPO improves upon vanilla policy gradient methods by ensuring that policy updates are not too large, which helps maintain stability during training. TF-Agents implements a comprehensive PPO agent with several features.

### PPO Algorithm Overview

PPO uses a clipped surrogate objective function to constrain policy updates:

$$L^{CLIP}(\theta) = \hat{E}_t [\min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t)]$$

Where:
- $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is the importance sampling ratio
- $\hat{A}_t$ is the estimated advantage
- $\epsilon$ is the clipping parameter

```mermaid
flowchart TD
    subgraph "PPO Algorithm"
        direction TB
        Init["Initialize actor network and value network"] --> Collect["Collect trajectories using current policy"]
        Collect --> ComputeAdvantages["Compute advantages using value network"]
        ComputeAdvantages --> OptimizePolicy["Optimize surrogate objective with clipping"]
        OptimizePolicy --> UpdateValue["Update value function"]
        UpdateValue --> Converged{"Converged?"}
        Converged -->|"No"| Collect
        Converged -->|"Yes"| Done["Done"]
    end
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ComputeAdvantages fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OptimizePolicy fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:16-57](), [tf_agents/agents/ppo/ppo_agent.py:481-615]()

### PPO Implementation in TF-Agents

TF-Agents provides a flexible implementation of PPO with several options for customization:

```mermaid
classDiagram
    class PPOAgent {
        -actor_net: Network
        -value_net: Network
        -importance_ratio_clipping: float
        -lambda_value: float
        -discount_factor: float
        -entropy_regularization: float
        -use_gae: bool
        -use_td_lambda_return: bool
        +compute_advantages()
        +compute_return_and_advantage()
        +get_loss()
        +train()
    }
    
    class PPOPolicy {
        -actor_network: Network
        -value_network: Network
        -observation_normalizer: TensorNormalizer
        +action()
        +distribution()
        +apply_value_network()
    }
    
    PPOAgent --> PPOPolicy: uses
    
    class PPOUtils {
        +make_trajectory_mask()
        +make_timestep_mask()
        +nested_kl_divergence()
        +get_distribution_params()
    }
    
    PPOAgent --> PPOUtils: uses
    PPOPolicy --> PPOUtils: uses
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:114-431](), [tf_agents/agents/ppo/ppo_policy.py:40-310](), [tf_agents/agents/ppo/ppo_utils.py:35-267]()

#### PPOAgent Components

The `PPOAgent` class is the main implementation of the PPO algorithm:

```mermaid
flowchart TD
    subgraph "PPOAgent Components"
        Actor["Actor Network\nPolicy Distribution"] --> PPOAgent["PPOAgent"]
        Value["Value Network\nValue Estimation"] --> PPOAgent
        PPOAgent --> Losses["Loss Components\n- Policy Gradient Loss\n- Value Estimation Loss\n- Entropy Loss\n- KL Penalty"]
        PPOAgent --> Advantages["Advantage Calculation\n- GAE\n- TD-Lambda Returns"]
        PPOAgent --> Training["Training Process\n- Multiple Epochs\n- Clipping\n- Normalization"]
    end
    
    style Actor fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Value fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Advantages fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Training fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:114-431]()

The key components of the `PPOAgent` include:

1. **Actor Network**: Generates policy distributions over actions
2. **Value Network**: Estimates the value function for advantage computation
3. **Advantage Estimation**: Supports both GAE and regular advantage calculation
4. **Training Process**: Implements the PPO algorithm with clipping and multiple epochs

#### Key PPOAgent Parameters

The `PPOAgent` constructor takes many parameters for customizing the algorithm:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `importance_ratio_clipping` | PPO clipping parameter (epsilon) | 0.0 |
| `lambda_value` | Lambda parameter for TD-lambda computation | 0.95 |
| `discount_factor` | Discount factor for returns | 0.99 |
| `entropy_regularization` | Coefficient for entropy regularization | 0.0 |
| `num_epochs` | Number of epochs for policy updates | 25 |
| `use_gae` | Whether to use Generalized Advantage Estimation | False |
| `use_td_lambda_return` | Whether to use TD-lambda returns | False |
| `normalize_rewards` | Whether to normalize rewards | True |
| `normalize_observations` | Whether to normalize observations | True |
| `kl_cutoff_factor` | Used for KL divergence cutoff | 2.0 |
| `initial_adaptive_kl_beta` | Initial value for adaptive KL penalty | 1.0 |
| `adaptive_kl_target` | Target KL divergence for adaptive penalty | 0.01 |

Sources: [tf_agents/agents/ppo/ppo_agent.py:117-156]()

### Advantage Calculation in PPO

The PPO agent supports multiple methods for advantage calculation:

1. **Standard Advantages**: Simple returns minus value baseline
2. **Generalized Advantage Estimation (GAE)**: Uses exponentially weighted average of TD errors

```mermaid
flowchart TD
    subgraph "Advantage Calculation"
        direction LR
        Rewards["Rewards"] --> Return["Compute Returns"]
        ValuePreds["Value Predictions"] --> Return
        Return --> Advantage["Calculate Advantages"]
        ValuePreds --> Advantage
        Advantage --> UseGAE{"use_gae?"}
        UseGAE -->|"Yes"| GAE["GAE Calculation\nλ-weighted TD errors"]
        UseGAE -->|"No"| Simple["Simple Advantage\nReturns - Values"]
    end
    
    style Return fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Advantage fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GAE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:440-479](), [tf_agents/agents/ppo/ppo_agent.py:617-719]()

The advantage calculation is implemented in the `compute_advantages` method:

```python
def compute_advantages(
    self,
    rewards: types.NestedTensor,
    returns: types.Tensor,
    discounts: types.Tensor,
    value_preds: types.Tensor,
) -> types.Tensor:
    """Compute advantages, optionally using GAE."""
    value_preds = value_preds[:, :-1]
    if self._use_gae:
        advantages = value_ops.generalized_advantage_estimation(
            values=value_preds,
            final_value=value_preds[:, -1],
            rewards=rewards,
            discounts=discounts,
            td_lambda=self._lambda,
            time_major=False,
        )
    else:
        with tf.name_scope('empirical_advantage'):
            advantages = returns - value_preds
    
    return advantages
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:440-479]()

### PPO Loss Calculation

The PPO agent calculates several loss components:

1. **Policy Gradient Loss**: The primary PPO objective with clipping
2. **Value Estimation Loss**: MSE for value function updates
3. **Entropy Regularization Loss**: Encourages exploration
4. **KL Penalty Loss**: Keeps policy updates conservative

```mermaid
flowchart TD
    subgraph "PPO Loss Components"
        Start["Agent Loss Calculation"] --> PolicyLoss["Policy Gradient Loss\nClipped Surrogate Objective"]
        Start --> ValueLoss["Value Estimation Loss\nMSE or Clipped Value Loss"]
        Start --> EntropyLoss["Entropy Regularization Loss\nEncourages Exploration"]
        Start --> KLLoss["KL Penalty Loss\nKeeps Updates Conservative"]
        PolicyLoss --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
        EntropyLoss --> TotalLoss
        KLLoss --> TotalLoss
    end
    
    style PolicyLoss fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ValueLoss fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TotalLoss fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:481-615](), [tf_agents/agents/ppo/ppo_agent.py:87-97]()

The PPO loss information is defined as a named tuple:

```python
PPOLossInfo = collections.namedtuple(
    'PPOLossInfo',
    (
        'policy_gradient_loss',
        'value_estimation_loss',
        'l2_regularization_loss',
        'entropy_regularization_loss',
        'kl_penalty_loss',
        'clip_fraction',
    ),
)
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:87-97]()

### PPO Policy

The `PPOPolicy` class extends the `ActorPolicy` class and provides functionality for action selection, value prediction, and policy distribution:

```mermaid
flowchart TD
    subgraph "PPOPolicy Operation"
        TimeStep["Time Step\nObservation, Reward, etc."] --> Policy["PPOPolicy"]
        ActorNet["Actor Network"] --> Policy
        ValueNet["Value Network"] --> Policy
        Policy --> Distribution["Policy Distribution"]
        Policy --> Value["Value Prediction"]
        Distribution --> Action["Action Selection"]
        Distribution --> PolicyInfo["Policy Info\n- Distribution Parameters\n- Value Prediction"]
    end
    
    style TimeStep fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Policy fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Distribution fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PolicyInfo fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/agents/ppo/ppo_policy.py:40-310]()

Key features of the `PPOPolicy` class include:

1. Support for both actor and value networks
2. Observation normalization
3. Action distribution handling
4. Flexible state handling for RNN-based networks

## Training Process

The PPO agent's training process follows these steps:

```mermaid
sequenceDiagram
    participant Agent as PPOAgent
    participant Policy as PPOPolicy
    participant Experience as Trajectories
    
    Experience->>Agent: _preprocess()
    Note over Agent: Calculate advantages and returns
    Agent->>Agent: compute_return_and_advantage()
    loop Multiple Epochs
        Agent->>Agent: get_loss()
        Note over Agent: Calculate all loss components
        Agent->>Agent: Apply gradients to policy and value networks
    end
    Agent->>Policy: Update policy parameters
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:721-834](), [tf_agents/agents/ppo/ppo_agent.py:834-865]()

## Usage Example

Here's a basic example of how to create and use a PPO agent:

```python
# Create actor and value networks
actor_net = actor_distribution_network.ActorDistributionNetwork(
    observation_spec,
    action_spec,
    fc_layer_params=(200, 100),
)

value_net = value_network.ValueNetwork(
    observation_spec,
    fc_layer_params=(200, 100),
)

# Create the agent
agent = ppo_agent.PPOAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    actor_net=actor_net,
    value_net=value_net,
    importance_ratio_clipping=0.2,
    num_epochs=10,
    use_gae=True,
    lambda_value=0.95,
    discount_factor=0.99,
    entropy_regularization=0.0,
)

# Initialize the agent
agent.initialize()

# Train the agent using collected trajectories
agent.train(experience)
```

Sources: [tf_agents/agents/ppo/ppo_agent.py:117-156](), [tf_agents/agents/ppo/ppo_agent_test.py:546-573]()

## Advantages and Considerations of PPO

PPO offers several advantages over other policy gradient methods:

1. **Stability**: Clipping mechanism prevents destructively large policy updates
2. **Simplicity**: Relatively easy to implement and tune compared to other advanced methods
3. **Performance**: Often achieves good results across a variety of tasks
4. **Sample Efficiency**: Can be more sample efficient than REINFORCE

Considerations when using PPO:

1. **Hyperparameter Sensitivity**: Performance can be sensitive to hyperparameters
2. **Computation Cost**: Multiple epochs of optimization per batch of data increases computation
3. **Implementation Details**: Small implementation variations can significantly affect performance

Sources: [tf_agents/agents/ppo/ppo_agent.py:16-57]()

## Conclusion

Policy gradient agents, particularly PPO, offer a powerful approach to reinforcement learning that works well across many environments, especially those with continuous action spaces. TF-Agents provides a comprehensive implementation of PPO with many customization options, making it suitable for a wide range of applications.

For more information on actor-critic methods that combine elements of value-based and policy-based learning, see [Actor-Critic Agents](#3.3).

---

# Page: Actor-Critic Agents

# Actor-Critic Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb](docs/tutorials/10_checkpointer_policysaver_tutorial.ipynb)
- [docs/tutorials/1_dqn_tutorial.ipynb](docs/tutorials/1_dqn_tutorial.ipynb)
- [docs/tutorials/2_environments_tutorial.ipynb](docs/tutorials/2_environments_tutorial.ipynb)
- [docs/tutorials/3_policies_tutorial.ipynb](docs/tutorials/3_policies_tutorial.ipynb)
- [docs/tutorials/4_drivers_tutorial.ipynb](docs/tutorials/4_drivers_tutorial.ipynb)
- [docs/tutorials/5_replay_buffers_tutorial.ipynb](docs/tutorials/5_replay_buffers_tutorial.ipynb)
- [docs/tutorials/6_reinforce_tutorial.ipynb](docs/tutorials/6_reinforce_tutorial.ipynb)
- [docs/tutorials/7_SAC_minitaur_tutorial.ipynb](docs/tutorials/7_SAC_minitaur_tutorial.ipynb)
- [docs/tutorials/8_networks_tutorial.ipynb](docs/tutorials/8_networks_tutorial.ipynb)
- [docs/tutorials/9_c51_tutorial.ipynb](docs/tutorials/9_c51_tutorial.ipynb)
- [docs/tutorials/bandits_tutorial.ipynb](docs/tutorials/bandits_tutorial.ipynb)
- [docs/tutorials/per_arm_bandits_tutorial.ipynb](docs/tutorials/per_arm_bandits_tutorial.ipynb)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent.py)
- [tf_agents/agents/behavioral_cloning/behavioral_cloning_agent_test.py](tf_agents/agents/behavioral_cloning/behavioral_cloning_agent_test.py)
- [tf_agents/agents/ddpg/ddpg_agent.py](tf_agents/agents/ddpg/ddpg_agent.py)
- [tf_agents/agents/ddpg/ddpg_agent_test.py](tf_agents/agents/ddpg/ddpg_agent_test.py)
- [tf_agents/agents/reinforce/reinforce_agent.py](tf_agents/agents/reinforce/reinforce_agent.py)
- [tf_agents/agents/reinforce/reinforce_agent_test.py](tf_agents/agents/reinforce/reinforce_agent_test.py)
- [tf_agents/agents/sac/examples/v2/train_eval_rnn.py](tf_agents/agents/sac/examples/v2/train_eval_rnn.py)
- [tf_agents/agents/sac/sac_agent.py](tf_agents/agents/sac/sac_agent.py)
- [tf_agents/agents/sac/sac_agent_test.py](tf_agents/agents/sac/sac_agent_test.py)
- [tf_agents/agents/td3/td3_agent.py](tf_agents/agents/td3/td3_agent.py)
- [tf_agents/agents/td3/td3_agent_test.py](tf_agents/agents/td3/td3_agent_test.py)
- [tf_agents/agents/tf_agent.py](tf_agents/agents/tf_agent.py)
- [tf_agents/agents/tf_agent_test.py](tf_agents/agents/tf_agent_test.py)

</details>



This page provides a detailed technical documentation of actor-critic agents implemented in TF-Agents. Actor-critic methods combine value-based and policy-based reinforcement learning approaches, making them suitable for environments with continuous action spaces. This page covers the Soft Actor-Critic (SAC), Deep Deterministic Policy Gradient (DDPG), and Twin Delayed DDPG (TD3) implementations. For policy gradient methods like REINFORCE or PPO, see [Policy-Gradient Agents](#3.2).

## Actor-Critic Architecture Overview

Actor-critic agents consist of two main components:
- An **actor** (policy) that determines which actions to take
- A **critic** that evaluates the quality of state-action pairs

```mermaid
graph TD
    Observation --> Actor["Actor Network"]
    Observation --> Critic["Critic Network"]
    Actor --> Action
    Action --> Critic
    Observation --> Critic
    Critic --> QValue["Q-value/Value"]
    QValue --> ActorLoss["Actor Loss"]
    QValue --> CriticLoss["Critic Loss"]
    ActorLoss --> UpdateActor["Update Actor"]
    CriticLoss --> UpdateCritic["Update Critic"]
```

**Actor-Critic Architecture**

Sources: [tf_agents/agents/sac/sac_agent.py:16-20](), [tf_agents/agents/ddpg/ddpg_agent.py:16-20](), [tf_agents/agents/td3/td3_agent.py:16-24]()

The actor's responsibility is to select actions based on the current observation, while the critic's role is to evaluate how good these actions are by estimating Q-values or state values. The actor is trained to maximize these estimated values, and the critic is trained to better estimate returns.

## TF-Agents Implementation

All actor-critic implementations in TF-Agents inherit from the base `TFAgent` class and follow similar design patterns.

```mermaid
classDiagram
    TFAgent <|-- SacAgent
    TFAgent <|-- DdpgAgent
    TFAgent <|-- Td3Agent
    class TFAgent{
        +time_step_spec
        +action_spec
        +policy
        +collect_policy
        +train_step_counter
        +initialize()
        +train()
        +loss()
    }
    class SacAgent{
        +actor_network
        +critic_network_1
        +critic_network_2
        +target_critic_network_1
        +target_critic_network_2
        +log_alpha
        +train()
        +critic_loss()
        +actor_loss()
        +alpha_loss()
    }
    class DdpgAgent{
        +actor_network
        +critic_network
        +target_actor_network
        +target_critic_network
        +train()
        +critic_loss()
        +actor_loss()
    }
    class Td3Agent{
        +actor_network
        +critic_network_1
        +critic_network_2
        +target_actor_network
        +target_critic_network_1
        +target_critic_network_2
        +train()
        +critic_loss()
        +actor_loss()
    }
```

**Actor-Critic Agent Class Hierarchy**

Sources: [tf_agents/agents/tf_agent.py:40-649](), [tf_agents/agents/sac/sac_agent.py:60-828](), [tf_agents/agents/ddpg/ddpg_agent.py:50-471](), [tf_agents/agents/td3/td3_agent.py:54-571]()

Common patterns across implementations include:
- Network creation and initialization
- Target network updates
- Policy creation
- Loss calculation
- Training step implementation

## Soft Actor-Critic (SAC)

Soft Actor-Critic is an off-policy actor-critic algorithm that maximizes both the expected return and entropy (encouraging exploration).

### Key Features

- **Stochastic Policy**: Outputs a distribution over actions, not deterministic actions
- **Entropy Regularization**: Encourages exploration with an entropy bonus in the objective
- **Automatic Temperature Tuning**: Adjusts the entropy weight automatically
- **Double Critics**: Uses two critic networks to mitigate overestimation bias

### SAC Architecture

```mermaid
graph TD
    Observation --> Actor["Actor Network"]
    Observation --> Critic1["Critic Network 1"]
    Observation --> Critic2["Critic Network 2"]
    Actor --> Distribution["Action Distribution"]
    Distribution --> SampleAction["Sample Action"]
    SampleAction --> Critic1
    SampleAction --> Critic2
    Observation --> Critic1
    Observation --> Critic2
    Critic1 --> Q1["Q-value 1"]
    Critic2 --> Q2["Q-value 2"]
    Q1 --> MinQ["Min Q-value"]
    Q2 --> MinQ
    Distribution --> Entropy["Entropy"]
    MinQ --> CriticLoss["Critic Loss"]
    MinQ --> ActorLoss["Actor Loss"]
    Entropy --> ActorLoss
    CriticLoss --> UpdateCritic["Update Critics"]
    ActorLoss --> UpdateActor["Update Actor"]
    Entropy --> AlphaLoss["Alpha Loss"]
    AlphaLoss --> UpdateAlpha["Update Alpha"]
```

**SAC Agent Architecture**

Sources: [tf_agents/agents/sac/sac_agent.py:60-95](), [tf_agents/agents/sac/sac_agent.py:559-623](), [tf_agents/agents/sac/sac_agent.py:645-694](), [tf_agents/agents/sac/sac_agent.py:696-739]()

### Implementation Details

The SAC agent in TF-Agents includes:

- `SacAgent` class that manages the actor and critic networks
- `actor_network` for generating an action distribution
- `critic_network_1` and `critic_network_2` for evaluating state-action pairs
- Target networks for both critics
- Three optimizers: actor, critic, and alpha
- Three loss functions:
  - `critic_loss`: TD error using minimum of target critic values
  - `actor_loss`: Encourages maximizing Q-values and entropy
  - `alpha_loss`: Adjusts entropy weight automatically

Train method workflow:
1. Compute critic loss using target networks and minimum of two Q-values
2. Update critic networks
3. Compute actor loss to maximize Q-values and entropy
4. Update actor network
5. Compute alpha loss to adjust the entropy weight
6. Update alpha parameter
7. Soft update target networks

Source: [tf_agents/agents/sac/sac_agent.py:314-409]()

## Deep Deterministic Policy Gradient (DDPG)

DDPG is an off-policy actor-critic algorithm that combines ideas from DQN and deterministic policy gradients, designed for continuous action spaces.

### Key Features

- **Deterministic Policy**: Directly outputs actions instead of a distribution
- **Experience Replay**: Uses a replay buffer to store and sample transitions
- **Target Networks**: Maintains separate target networks for stability
- **Exploration Noise**: Adds Ornstein-Uhlenbeck noise for exploration

### DDPG Architecture

```mermaid
graph TD
    Observation --> Actor["Actor Network"]
    Observation --> TargetActor["Target Actor Network"]
    Observation --> Critic["Critic Network"]
    Observation --> TargetCritic["Target Critic Network"]
    Actor --> Action
    Action --> AddNoise["Add Exploration Noise"]
    AddNoise --> ExplorationAction["Exploration Action"]
    TargetActor --> NextAction["Next Action"]
    Action --> Critic
    Observation --> Critic
    NextAction --> TargetCritic
    Observation --> TargetCritic
    Critic --> QValue["Q-value"]
    TargetCritic --> TargetQValue["Target Q-value"]
    QValue --> CriticLoss["Critic Loss"]
    TargetQValue --> CriticLoss
    QValue --> ActorLoss["Actor Loss"]
    ActorLoss --> UpdateActor["Update Actor"]
    CriticLoss --> UpdateCritic["Update Critic"]
    UpdateActor -- "τ" --> SoftUpdate1["Soft Update"]
    SoftUpdate1 --> TargetActor
    UpdateCritic -- "τ" --> SoftUpdate2["Soft Update"]
    SoftUpdate2 --> TargetCritic
```

**DDPG Agent Architecture**

Sources: [tf_agents/agents/ddpg/ddpg_agent.py:50-76](), [tf_agents/agents/ddpg/ddpg_agent.py:252-291](), [tf_agents/agents/ddpg/ddpg_agent.py:309-359](), [tf_agents/agents/ddpg/ddpg_agent.py:360-439]()

### Implementation Details

The DDPG agent in TF-Agents includes:

- `DdpgAgent` class that manages actor and critic networks
- `actor_network` for generating deterministic actions
- `critic_network` for evaluating state-action pairs
- Target networks for both actor and critic
- Two optimizers: actor and critic
- Two loss functions:
  - `critic_loss`: TD error using target networks
  - `actor_loss`: Encourages maximizing Q-values
- Ornstein-Uhlenbeck noise process for exploration

Train method workflow:
1. Compute critic loss using target networks
2. Update critic network
3. Compute actor loss to maximize Q-values
4. Update actor network
5. Soft update target networks

Source: [tf_agents/agents/ddpg/ddpg_agent.py:252-291]()

## Twin Delayed DDPG (TD3)

TD3 extends DDPG with three key improvements to address function approximation error:

1. **Clipped Double Q-learning**: Uses two critic networks and takes the minimum
2. **Delayed Policy Updates**: Updates the policy less frequently than the critics
3. **Target Policy Smoothing**: Adds noise to actions for target value calculation

### TD3 Architecture

```mermaid
graph TD
    Observation --> Actor["Actor Network"]
    Observation --> TargetActor["Target Actor Network"]
    Observation --> Critic1["Critic Network 1"]
    Observation --> Critic2["Critic Network 2"]
    Observation --> TargetCritic1["Target Critic 1"]
    Observation --> TargetCritic2["Target Critic 2"]
    Actor --> Action
    TargetActor --> NextAction["Next Action"]
    NextAction --> AddNoise["Add Clipped Noise"]
    AddNoise --> SmoothedAction["Smoothed Action"]
    Action --> Critic1
    Action --> Critic2
    Observation --> Critic1
    Observation --> Critic2
    SmoothedAction --> TargetCritic1
    SmoothedAction --> TargetCritic2
    Observation --> TargetCritic1
    Observation --> TargetCritic2
    Critic1 --> Q1["Q-value 1"]
    Critic2 --> Q2["Q-value 2"]
    TargetCritic1 --> TargetQ1["Target Q 1"]
    TargetCritic2 --> TargetQ2["Target Q 2"]
    TargetQ1 --> MinTargetQ["Min Target Q"]
    TargetQ2 --> MinTargetQ
    Q1 --> CriticLoss["Critic Loss"]
    Q2 --> CriticLoss
    MinTargetQ --> CriticLoss
    Q1 --> ActorLoss["Actor Loss"]
    ActorLoss -- "every K steps" --> DelayedUpdate["Delayed Update"]
    DelayedUpdate --> UpdateActor["Update Actor"]
    CriticLoss --> UpdateCritic["Update Critics"]
    UpdateActor -- "τ" --> SoftUpdate1["Soft Update"]
    SoftUpdate1 --> TargetActor
    UpdateCritic -- "τ" --> SoftUpdate2["Soft Update"]
    SoftUpdate2 --> TargetCritic1
    SoftUpdate2 --> TargetCritic2
```

**TD3 Agent Architecture**

Sources: [tf_agents/agents/td3/td3_agent.py:54-84](), [tf_agents/agents/td3/td3_agent.py:351-441](), [tf_agents/agents/td3/td3_agent.py:459-486](), [tf_agents/agents/td3/td3_agent.py:487-508]()

### Implementation Details

The TD3 agent in TF-Agents includes:

- `Td3Agent` class that manages the actor and critic networks
- `actor_network` for generating deterministic actions
- `critic_network_1` and `critic_network_2` for evaluating state-action pairs
- Target networks for the actor and both critics
- Two optimizers: actor and critic
- Two loss functions:
  - `critic_loss`: TD error using the minimum of target critic values
  - `actor_loss`: Encourages maximizing Q-values (with delayed updates)
- Gaussian noise for exploration and target policy smoothing

Train method workflow:
1. Compute critic loss using target networks and minimum of two Q-values
2. Update critic networks
3. If step count % actor_update_period == 0:
   - Compute actor loss to maximize Q-values
   - Update actor network
4. Soft update target networks

Source: [tf_agents/agents/td3/td3_agent.py:351-441]()

## Common Configuration Parameters

All three actor-critic implementations share a number of configuration parameters:

| Parameter             | Description                                        | SAC | DDPG | TD3 |
|-----------------------|----------------------------------------------------|-----|------|-----|
| `actor_network`       | Network for generating actions                     | ✓   | ✓    | ✓   |
| `critic_network`      | Network for evaluating state-action pairs          | ✓   | ✓    | ✓   |
| `actor_optimizer`     | Optimizer for actor network                        | ✓   | ✓    | ✓   |
| `critic_optimizer`    | Optimizer for critic network                       | ✓   | ✓    | ✓   |
| `target_update_tau`   | Factor for soft update of target networks          | ✓   | ✓    | ✓   |
| `target_update_period`| Period for target network updates                  | ✓   | ✓    | ✓   |
| `gamma`               | Discount factor for future rewards                 | ✓   | ✓    | ✓   |
| `reward_scale_factor` | Scaling factor for rewards                         | ✓   | ✓    | ✓   |
| `gradient_clipping`   | Norm length to clip gradients                      | ✓   | ✓    | ✓   |
| `alpha_optimizer`     | Optimizer for entropy coefficient                  | ✓   |      |     |
| `ou_stddev/damping`   | Parameters for Ornstein-Uhlenbeck noise            |     | ✓    |     |
| `target_policy_noise` | Noise scale for target policy smoothing            |     |      | ✓   |
| `actor_update_period` | Period for actor network updates                   |     |      | ✓   |

Sources: [tf_agents/agents/sac/sac_agent.py:64-95](), [tf_agents/agents/ddpg/ddpg_agent.py:53-76](), [tf_agents/agents/td3/td3_agent.py:58-84]()

## Usage Example

Here's a simplified example of how to create and use a SAC agent:

1. Create the networks:
```python
actor_net = actor_distribution_network.ActorDistributionNetwork(
    observation_spec,
    action_spec,
    fc_layer_params=actor_fc_layer_params,
    continuous_projection_net=tanh_normal_projection_network.TanhNormalProjectionNetwork)

critic_net = critic_network.CriticNetwork(
    (observation_spec, action_spec),
    joint_fc_layer_params=critic_joint_fc_layer_params)
```

2. Instantiate the agent:
```python
tf_agent = sac_agent.SacAgent(
    time_step_spec,
    action_spec,
    actor_network=actor_net,
    critic_network=critic_net,
    actor_optimizer=tf.keras.optimizers.Adam(learning_rate=actor_learning_rate),
    critic_optimizer=tf.keras.optimizers.Adam(learning_rate=critic_learning_rate),
    alpha_optimizer=tf.keras.optimizers.Adam(learning_rate=alpha_learning_rate),
    target_update_tau=target_update_tau,
    target_update_period=target_update_period,
    gamma=gamma,
    reward_scale_factor=reward_scale_factor)
```

3. Train the agent:
```python
experience = replay_buffer.gather_all()
train_loss = tf_agent.train(experience)
```

Sources: [docs/tutorials/7_SAC_minitaur_tutorial.ipynb:398-472]()

## Performance Considerations

When choosing between these actor-critic algorithms:

- **SAC**: Best for most continuous control tasks, especially those requiring exploration
- **DDPG**: Simpler implementation, but can be unstable during training
- **TD3**: More stable than DDPG, but may be more complex to tune

All algorithms are designed for continuous action spaces, with SAC supporting stochastic policies while DDPG and TD3 use deterministic policies.

## Conclusion

Actor-critic agents in TF-Agents combine policy-based and value-based learning approaches, making them suitable for complex control tasks with continuous action spaces. SAC, DDPG, and TD3 each offer different trade-offs in terms of stability, sample efficiency, and performance. Their implementations in TF-Agents follow a consistent design pattern, making it straightforward to switch between algorithms when experimenting.

Sources: [tf_agents/agents/sac/sac_agent.py](), [tf_agents/agents/ddpg/ddpg_agent.py](), [tf_agents/agents/td3/td3_agent.py](), [tf_agents/agents/tf_agent.py]()

---

# Page: Offline RL Agents

# Offline RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [broken_tests.txt](broken_tests.txt)
- [broken_tests_gpu.txt](broken_tests_gpu.txt)
- [test_individually.txt](test_individually.txt)
- [tf_agents/agents/cql/cql_sac_agent.py](tf_agents/agents/cql/cql_sac_agent.py)
- [tf_agents/agents/cql/cql_sac_agent_test.py](tf_agents/agents/cql/cql_sac_agent_test.py)
- [tf_agents/bandits/agents/examples/__init__.py](tf_agents/bandits/agents/examples/__init__.py)
- [tf_agents/replay_buffers/rlds_to_reverb.py](tf_agents/replay_buffers/rlds_to_reverb.py)
- [tf_agents/replay_buffers/rlds_to_reverb_test.py](tf_agents/replay_buffers/rlds_to_reverb_test.py)
- [tools/docker/ubuntu_ci](tools/docker/ubuntu_ci)

</details>



## Purpose and Scope

This document provides detailed information about offline reinforcement learning agents in TF-Agents, specifically the Conservative Q-Learning Soft Actor-Critic (CQL-SAC) agent. Offline RL enables learning from fixed datasets without additional environment interaction, which is useful when exploration is expensive, dangerous, or impractical. For information about online RL agents, see [Value-Based Agents](#3.1), [Policy-Gradient Agents](#3.2), and [Actor-Critic Agents](#3.3).

## Introduction to Offline RL

Offline Reinforcement Learning (Offline RL) is a paradigm where an agent learns entirely from a fixed dataset of previously collected experiences without additional environment interaction. This contrasts with traditional RL methods that require continuous interaction to improve policy performance.

### Challenges in Offline RL

Offline RL faces several key challenges:

1. **Distributional Shift**: The learned policy may visit states/actions not covered in the offline dataset
2. **Extrapolation Error**: Standard Q-learning tends to overestimate values of unseen state-action pairs
3. **Counterfactual Reasoning**: Difficulty in evaluating "what if" scenarios with only fixed data

### Conservative Q-Learning Approach

TF-Agents implements the Conservative Q-Learning (CQL) approach, which addresses these challenges by explicitly penalizing Q-values of out-of-distribution actions while maximizing Q-values of actions from the dataset.

Sources: [tf_agents/agents/cql/cql_sac_agent.py:16-23]()

## CQL-SAC Architecture

The CQL-SAC agent in TF-Agents extends the standard SAC agent with Conservative Q-Learning techniques. The implementation follows the approach described in "Conservative Q-Learning for Offline RL" (Kumar et al., 2020).

### CQL-SAC System Design

```mermaid
flowchart TD
    subgraph "CqlSacAgent"
        CQLLoss["_cql_loss()"]
        CriticLoss["_critic_loss_with_optional_entropy_term()"]
        ActorLoss["actor_loss()"]
        Train["_train()"]
    end

    SAC["SacAgent"] --> CqlSacAgent

    Train --> CQLLoss
    Train --> CriticLoss
    Train --> ActorLoss
    Train --> CQLAlpha["_get_cql_alpha()"]

    CQLLoss --> QValues["_get_q_values()"]
    CQLLoss --> ActionSampling["_sample_and_transpose_actions_and_log_probs()"]

    OfflineData[("Offline Dataset\n(Fixed Experiences)")] --> Train
```

Sources: [tf_agents/agents/cql/cql_sac_agent.py:54-57](), [tf_agents/agents/cql/cql_sac_agent.py:178-206]()

### Key Components

The CQL-SAC agent builds on the standard SAC agent with the following key additions:

1. **CQL Loss**: Penalizes Q-values for out-of-distribution actions
2. **Optional Entropy Terms**: Can remove entropy regularization from critic targets
3. **Automatic Alpha Tuning**: Uses Lagrangian optimization for the CQL penalty coefficient
4. **Behavioral Cloning Phase**: Optional initial training phase that uses pure imitation learning

Sources: [tf_agents/agents/cql/cql_sac_agent.py:534-679](), [tf_agents/agents/cql/cql_sac_agent.py:682-750]()

## CQL Loss Function

The core of CQL-SAC is the CQL loss function which implements the CQL(H) variant from the original paper:

```mermaid
graph TD
    subgraph "CQL Loss Calculation"
        direction LR
        PolicySampling["Sample actions from policy distribution"]
        UniformSampling["Sample actions from uniform distribution"]
        ComputeLogProbs["Compute log probabilities"]
        ComputeQValues["Compute Q-values"]
        LogSumExp["Calculate log_sum_exp of Q-values"]
        OriginalQValues["Get Q-values of dataset actions"]
        DifferenceLoss["Loss = log_sum_exp(Q) - Q(dataset actions)"]
    end

    PolicySampling --> ComputeQValues
    UniformSampling --> ComputeQValues
    ComputeQValues --> ComputeLogProbs
    ComputeLogProbs --> LogSumExp
    OriginalQValues --> DifferenceLoss
    LogSumExp --> DifferenceLoss
```

The CQL loss minimizes the following expression:
```
log_sum_exp(Q(s, a')) - Q(s, a)
```
where `Q(s, a')` is calculated for actions sampled from both the policy and a uniform distribution, and `Q(s, a)` is the Q-value for the action in the dataset.

Sources: [tf_agents/agents/cql/cql_sac_agent.py:534-679]()

## Training Process

The training process in CQL-SAC follows these steps:

1. Sample a batch of transitions from the offline dataset
2. Calculate critic loss (TD error) on the dataset actions
3. Calculate CQL loss to penalize out-of-distribution actions
4. Update critic networks with combined critic and CQL losses
5. Update actor network to maximize Q-values while respecting entropy constraints
6. Update alpha values (temperature parameter and CQL coefficient if using Lagrangian)

```mermaid
sequenceDiagram
    participant OD as Offline Dataset
    participant Agent as CQL-SAC Agent
    participant Critic as Critic Networks
    participant Actor as Actor Network
    participant Alpha as Alpha Optimizer

    OD->>Agent: Sample batch of transitions
    Agent->>Critic: Calculate critic loss (TD error)
    Agent->>Critic: Calculate CQL loss
    Agent->>Critic: Update with combined loss
    Agent->>Actor: Update to maximize Q-values
    Agent->>Alpha: Update temperature parameter
    opt If using Lagrangian CQL Alpha
        Agent->>Alpha: Update CQL coefficient
    end
```

Sources: [tf_agents/agents/cql/cql_sac_agent.py:241-392]()

## Configuration Parameters

The CQL-SAC agent supports several configuration parameters specific to offline RL:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cql_alpha` | Weight of the CQL loss term | Required |
| `num_cql_samples` | Number of actions to sample for importance sampling | Required |
| `include_critic_entropy_term` | Whether to include entropy in critic targets | Required |
| `use_lagrange_cql_alpha` | Whether to automatically tune cql_alpha | Required |
| `cql_alpha_learning_rate` | Learning rate for Lagrangian alpha tuning | 1e-4 |
| `cql_tau` | Threshold for the expected Q-value difference | 10.0 |
| `num_bc_steps` | Number of behavioral cloning steps at start | 0 |
| `reward_noise_variance` | Variance of noise added to rewards | 0.0 |
| `softmax_temperature` | Temperature for softmax in CQL calculation | 1.0 |

Sources: [tf_agents/agents/cql/cql_sac_agent.py:58-101](), [tf_agents/agents/cql/cql_sac_agent.py:102-177]()

## Lagrangian CQL Alpha

When `use_lagrange_cql_alpha` is enabled, the agent automatically tunes the CQL penalty coefficient (`cql_alpha`) using a Lagrangian optimization approach:

```
min_Q max_{alpha >= 0} alpha * (log_sum_exp(Q(s, a')) - Q(s, a) - tau)
```

Where `tau` is a threshold parameter (`cql_tau`). If the expected difference in Q-values is less than `tau`, alpha will decrease toward 0. If the difference is higher than `tau`, alpha will increase to more aggressively penalize out-of-distribution Q-values.

Sources: [tf_agents/agents/cql/cql_sac_agent.py:327-348](), [tf_agents/agents/cql/cql_sac_agent.py:752-765]()

## RLDS Integration for Offline Datasets

TF-Agents provides utilities to convert RLDS (Reinforcement Learning Datasets) to TF-Agents trajectories and push them to Reverb replay buffers for offline training.

```mermaid
flowchart TD
    RLDS[("RLDS Dataset")] --> Validate["Validate RLDS Format"]
    Validate --> Convert["Convert to TF-Agents Trajectories"]
    Convert --> Push["Push to Reverb Replay Buffer"]
    Push --> Train["Train Offline Agent"]
    
    subgraph "RLDS to Reverb Conversion"
        direction TB
        Flatten["Flatten Episodes to Steps"]
        Overlap["Create Overlapping Pairs"]
        Transform["Transform to Trajectories"]
    end
    
    Flatten --> Overlap
    Overlap --> Transform
```

The RLDS to Reverb utilities handle:
1. Validation of RLDS dataset format
2. Conversion of RLDS steps to TF-Agents trajectories
3. Handling of episode boundaries and terminal states
4. Pushing trajectories to Reverb replay buffers

Sources: [tf_agents/replay_buffers/rlds_to_reverb.py:16-126](), [tf_agents/replay_buffers/rlds_to_reverb.py:128-231](), [tf_agents/replay_buffers/rlds_to_reverb.py:296-353]()

## Example Usage

Here's a simplified example of how to create and train a CQL-SAC agent:

```python
# Create the networks
critic_network = critic_network.CriticNetwork(
    (observation_spec, action_spec),
    observation_fc_layer_params=(256, 256),
    action_fc_layer_params=(256, 256),
    joint_fc_layer_params=(256, 256),
)

actor_network = actor_distribution_network.ActorDistributionNetwork(
    observation_spec,
    action_spec,
    fc_layer_params=(256, 256, 256),
    continuous_projection_net=tanh_normal_projection_network.TanhNormalProjectionNetwork,
)

# Create the agent
agent = cql_sac_agent.CqlSacAgent(
    time_step_spec,
    action_spec,
    critic_network=critic_network,
    actor_network=actor_network,
    actor_optimizer=tf.keras.optimizers.Adam(learning_rate=3e-4),
    critic_optimizer=tf.keras.optimizers.Adam(learning_rate=3e-4),
    alpha_optimizer=tf.keras.optimizers.Adam(learning_rate=3e-4),
    cql_alpha=5.0,                             # Weight of CQL penalty
    num_cql_samples=10,                        # Actions to sample for CQL
    include_critic_entropy_term=False,         # Don't include entropy in critic
    use_lagrange_cql_alpha=True,               # Auto-tune CQL alpha
    cql_tau=10.0,                              # Target Q-value difference
    reward_noise_variance=0.0,                 # No reward noise
    num_bc_steps=10000,                        # Initial BC phase
)

# Train from replay buffer
for _ in range(num_iterations):
    experience_batch = replay_buffer.get_next()
    agent.train(experience_batch)
```

Sources: [tf_agents/agents/cql/cql_sac_agent_test.py:277-306](), [tf_agents/agents/cql/cql_sac_agent_test.py:316-347]()

## Preparing RLDS Datasets for Offline Training

To convert an RLDS dataset to TF-Agents trajectories and push to Reverb:

```python
# Create data spec for the replay buffer
data_spec = rlds_to_reverb.create_trajectory_data_spec(rlds_dataset)

# Create a Reverb server and replay buffer
table = reverb.Table(
    name='offline_rl_data',
    max_size=1000000,
    sampler=reverb.selectors.Uniform(),
    remover=reverb.selectors.Fifo(),
    rate_limiter=reverb.rate_limiters.MinSize(1),
    signature=tensor_spec.add_outer_dim(data_spec),
)
server = reverb.Server([table])
replay_buffer = reverb_replay_buffer.ReverbReplayBuffer(
    data_spec,
    sequence_length=2,
    table_name='offline_rl_data',
    local_server=server,
)

# Create observer to add data to the buffer
observer = reverb_utils.ReverbAddTrajectoryObserver(
    replay_buffer.py_client,
    'offline_rl_data',
    sequence_length=2,
    stride_length=1,
)

# Push RLDS data to Reverb
num_pushed = rlds_to_reverb.push_rlds_to_reverb(
    rlds_dataset, 
    observer
)
```

Sources: [tf_agents/replay_buffers/rlds_to_reverb.py:296-353](), [tf_agents/replay_buffers/rlds_to_reverb_test.py:304-386]()

## Benchmarking and Performance

When benchmarking CQL-SAC against other offline RL algorithms, consider these key aspects:

1. **Dataset Quality**: CQL-SAC performs better with higher-quality datasets (e.g., expert or near-expert data)
2. **Conservative Penalty**: Too high `cql_alpha` can lead to overly conservative policies
3. **Behavioral Cloning**: The initial BC phase (`num_bc_steps`) can improve performance on expert datasets
4. **Hyperparameter Sensitivity**: Performance can be sensitive to `cql_alpha`, `cql_tau`, and the number of CQL samples

The Lagrangian formulation (`use_lagrange_cql_alpha=True`) can help automatically balance the level of conservatism, reducing the need for extensive hyperparameter tuning.

Sources: [tf_agents/agents/cql/cql_sac_agent.py:327-348](), [tf_agents/agents/cql/cql_sac_agent_test.py:531-653]()

## Limitations and Considerations

When using offline RL agents in TF-Agents, consider these limitations:

1. **Dataset Coverage**: CQL-SAC performs best when the dataset covers the relevant state-action space
2. **Computational Cost**: The CQL loss adds computational overhead compared to standard SAC
3. **Single Action Space**: The current implementation only supports single (non-nested) action spaces
4. **Environment Dynamics**: If the environment dynamics change significantly from when the dataset was collected, performance may degrade

Sources: [tf_agents/agents/cql/cql_sac_agent.py:231-239](), [broken_tests.txt:1-5]()

---

# Page: Bandit Agents

# Bandit Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py](tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py)
- [tf_agents/bandits/agents/neural_linucb_agent.py](tf_agents/bandits/agents/neural_linucb_agent.py)
- [tf_agents/bandits/agents/neural_linucb_agent_test.py](tf_agents/bandits/agents/neural_linucb_agent_test.py)
- [tf_agents/bandits/agents/utils.py](tf_agents/bandits/agents/utils.py)
- [tf_agents/bandits/agents/utils_test.py](tf_agents/bandits/agents/utils_test.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py](tf_agents/bandits/policies/greedy_reward_prediction_policy.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py](tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py)
- [tf_agents/bandits/policies/neural_linucb_policy.py](tf_agents/bandits/policies/neural_linucb_policy.py)
- [tf_agents/bandits/policies/neural_linucb_policy_test.py](tf_agents/bandits/policies/neural_linucb_policy_test.py)

</details>



This document explains the Bandit Agents system in TF-Agents, a collection of specialized agents for solving contextual multi-armed bandit problems. Bandit agents are designed to balance exploration and exploitation in decision-making scenarios where an agent must choose from multiple actions based on contextual information, receiving feedback only for the chosen action.

For information about reinforcement learning agents that work with sequential decision-making problems, see [Reinforcement Learning Agents](#3).

## Overview

Bandit agents in TF-Agents implement various algorithms for contextual multi-armed bandit problems. These agents share a common architecture but differ in their exploration strategies and underlying algorithms. They typically use neural networks to predict rewards for different actions and employ various strategies to balance exploration and exploitation.

```mermaid
graph TD
    subgraph "Bandit Agents System"
        TFAgent["TFAgent"] --> BanditAgent["BanditAgent"]
        BanditAgent --> Greedy["GreedyRewardPredictionAgent"]
        BanditAgent --> LinUCB["NeuralLinUCBAgent"]
        Greedy --> EpsGreedy["NeuralEpsilonGreedyAgent"]
        Greedy --> Thompson["DropoutThompsonSamplingAgent"]
    end
    
    subgraph "Support Components"
        Network["Reward Network"]
        Policy["Bandit Policy"]
        Constraints["Action Constraints"]
        ReplayBuffers["Replay Buffers"]
    end
    
    Greedy --> Network
    LinUCB --> Network
    Greedy --> Policy
    LinUCB --> Policy
    Policy --> Constraints
```

Sources: 
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/neural_linucb_agent.py](tf_agents/bandits/agents/neural_linucb_agent.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)

## Agent Types

TF-Agents provides several bandit agent implementations, each with different exploration strategies:

### Greedy Reward Prediction Agent

The `GreedyRewardPredictionAgent` is the base implementation that uses a neural network to predict rewards and takes greedy actions based on those predictions.

```mermaid
graph TD
    subgraph "GreedyRewardPredictionAgent Architecture"
        Observation["Observation"] --> RewardNetwork["Reward Network"]
        RewardNetwork --> RewardPredictions["Reward Predictions"]
        RewardPredictions --> GreedyAction["Greedy Action Selection"]
        GreedyAction --> Policy["GreedyRewardPredictionPolicy"]
        Reward["Reward Signal"] --> Loss["Training Loss"]
        Loss --> UpdateNetwork["Update Network"]
    end
```

Key features:
- Uses a neural network to predict rewards for each action
- Takes the action with the highest predicted reward
- Supports action masking through observation splitting
- Can incorporate constraints on actions
- Supports Laplacian smoothing for actions with graph structure
- Handles per-arm features for personalized recommendations

Training flow:
1. Process experience data (observations, actions, rewards)
2. Compute reward predictions from the network
3. Calculate loss based on the difference between predicted and actual rewards
4. Apply optional Laplacian smoothing if actions have a graph structure
5. Update the network using gradient descent

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61)

### Neural LinUCB Agent

The `NeuralLinUCBAgent` combines deep learning with the Linear Upper Confidence Bound (LinUCB) algorithm to balance exploration and exploitation.

```mermaid
graph TD
    subgraph "NeuralLinUCBAgent Architecture"
        Observation["Observation"] --> EncodingNetwork["Encoding Network"]
        EncodingNetwork --> Features["Encoded Features"]
        
        Features --> RewardLayer["Reward Layer\n(During Initial Training)"]
        Features --> LinUCB["LinUCB Algorithm\n(After Initial Training)"]
        
        RewardLayer --> RewardPredictions["Reward Predictions"]
        LinUCB --> UCBScores["UCB Scores"]
        
        RewardPredictions --> ActionSelector["Action Selector"]
        UCBScores --> ActionSelector
        
        ActionFromRewardLayer["actions_from_reward_layer"] --> ActionSelector
        
        ActionSelector --> Policy["NeuralLinUCBPolicy"]
    end
```

Key features:
- Uses an encoding network to extract features from observations
- Initially trains using direct reward prediction (epsilon-greedy exploration)
- After a set number of training steps, switches to LinUCB for more efficient exploration
- Maintains covariance matrices and data vectors for LinUCB calculations
- Computes confidence bounds for exploration
- Supports both global-only and per-arm observation models

Training flow:
1. Process experience data
2. If still in initial training phase:
   - Train the encoding network to predict rewards directly
3. If in LinUCB phase:
   - Update covariance matrices and data vectors for LinUCB
   - Use LinUCB algorithm for action selection with confidence bounds

Sources:
- [tf_agents/bandits/agents/neural_linucb_agent.py:100-687](tf_agents/bandits/agents/neural_linucb_agent.py:100-687)
- [tf_agents/bandits/policies/neural_linucb_policy.py:39-420](tf_agents/bandits/policies/neural_linucb_policy.py:39-420)

### Neural Epsilon Greedy Agent

The `NeuralEpsilonGreedyAgent` extends the greedy agent by adding epsilon-greedy exploration.

Key features:
- With probability ε, selects a random action
- With probability 1-ε, selects the greedy action
- Inherits all functionality from `GreedyRewardPredictionAgent`
- Simple but effective exploration strategy

Sources:
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-164](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-164)

### Dropout Thompson Sampling Agent

The `DropoutThompsonSamplingAgent` implements Thompson sampling through dropout in neural networks.

Key features:
- Uses dropout in neural networks to approximate Bayesian posterior sampling
- Can apply dropout to all layers or just the top layer
- Supports heteroscedastic modeling (estimating both mean and variance)
- Balances exploration and exploitation through Bayesian uncertainty
- Inherits core functionality from `GreedyRewardPredictionAgent`

Sources:
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-194](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-194)

## Core Components and Workflow

The bandit agents share common core components and a similar workflow:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Bandit Agent
    participant Policy as Bandit Policy
    participant Network as Reward Network
    
    Env->>Agent: TimeStep(observation)
    Agent->>Policy: Pass observation
    Policy->>Network: Encode & predict rewards
    Network->>Policy: Reward predictions
    Policy->>Agent: Selected action
    Agent->>Env: Action
    Env->>Agent: TimeStep(observation, reward)
    
    loop Training
        Agent->>Network: Update based on observed reward
    end
```

### Agent-Policy-Network Relationship

Bandit agents follow a structure where:

1. The agent contains the training logic and orchestrates the overall workflow
2. The policy determines action selection based on reward predictions
3. The network processes observations and predicts rewards

This separation allows for reusing network architectures and policies across different agent implementations.

| Component | Responsibility | Example Classes |
|-----------|----------------|-----------------|
| Agent | Training, exploration strategy, overall control | `GreedyRewardPredictionAgent`, `NeuralLinUCBAgent` |
| Policy | Action selection, handling action constraints | `GreedyRewardPredictionPolicy`, `NeuralLinUCBPolicy` |
| Network | Feature extraction, reward prediction | Any TF-Agents `Network` (custom or provided) |

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61)
- [tf_agents/bandits/policies/neural_linucb_policy.py:39-420](tf_agents/bandits/policies/neural_linucb_policy.py:39-420)

## Advanced Features

### Per-Arm Features

Bandit agents can handle two types of observation models:

1. **Global-only features**: Each action is evaluated using the same observation
2. **Per-arm features**: Each action has its own feature vector, allowing for personalized recommendations

When using per-arm features:
- The reward network must process each arm's features individually
- The agent keeps track of selected arm features for more efficient training
- Only one sample count is maintained instead of one per action

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:157-173](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:157-173)
- [tf_agents/bandits/agents/utils.py:158-206](tf_agents/bandits/agents/utils.py:158-206)

### Action Masking

Agents support action masking through the `observation_and_action_constraint_splitter` parameter, which:

1. Takes a full observation
2. Returns a tuple of (actual observation, action mask)
3. The action mask is a boolean tensor indicating which actions are valid
4. Only valid actions can be selected during inference

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:54-56](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:54-56)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:33-36](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:33-36)

### Laplacian Smoothing

For problems where actions have a graph structure (e.g., related actions should have similar rewards), the agents support Laplacian smoothing:

1. A Laplacian matrix represents the action graph structure
2. The smoothing regularizes the reward function to be smooth over the graph
3. This encourages similar rewards for related actions
4. The weight parameter controls the strength of the regularization

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:69-91](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:69-91)
- [tf_agents/bandits/agents/utils.py:58-154](tf_agents/bandits/agents/utils.py:58-154)

### Constraints

Bandit agents can incorporate constraints on actions through the `constraints` parameter:

1. Constraints are implemented as neural networks
2. They can represent business rules, safety constraints, or other limitations
3. They are trained alongside the reward network
4. During inference, they filter out actions that violate constraints

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:58-110](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:58-110)

## Usage Examples

### Basic Usage of GreedyRewardPredictionAgent

```python
# Create a reward network
reward_network = q_network.QNetwork(
    input_tensor_spec=observation_spec,
    action_spec=action_spec)

# Create the agent
agent = greedy_reward_prediction_agent.GreedyRewardPredictionAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    reward_network=reward_network,
    optimizer=tf.keras.optimizers.Adam())

# Train the agent with experiences
loss_info = agent.train(experience_batch)
```

### Using NeuralLinUCBAgent

```python
# Create an encoding network
encoding_network = encoding_network.EncodingNetwork(
    input_tensor_spec=observation_spec,
    fc_layer_params=(64, 32))

# Create the agent
agent = neural_linucb_agent.NeuralLinUCBAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    encoding_network=encoding_network,
    encoding_network_num_train_steps=1000,
    encoding_dim=32,
    optimizer=tf.keras.optimizers.Adam(),
    alpha=1.0)
```

## Conclusion

The bandit agents in TF-Agents provide a flexible framework for solving contextual multi-armed bandit problems. By choosing the appropriate agent and configuring its exploration strategy, developers can effectively balance exploration and exploitation in a wide range of decision-making scenarios.

For more detailed information about specific bandit agent implementations, see:
- [Greedy Reward Prediction](#4.1)
- [Neural LinUCB](#4.2)
- [Neural Epsilon Greedy and Thompson Sampling](#4.3)

---

# Page: Greedy Reward Prediction

# Greedy Reward Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py](tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/utils.py](tf_agents/bandits/agents/utils.py)
- [tf_agents/bandits/agents/utils_test.py](tf_agents/bandits/agents/utils_test.py)

</details>



This page documents the `GreedyRewardPredictionAgent`, a neural network-based bandit agent in TF-Agents that predicts rewards for actions and selects them greedily. It serves as a foundation for other bandit agents that use reward prediction, such as `NeuralEpsilonGreedyAgent` and `DropoutThompsonSamplingAgent`.

For information about other bandit algorithms like Neural LinUCB, see [Neural LinUCB](#4.2).

## Architecture Overview

The `GreedyRewardPredictionAgent` is a specialized reinforcement learning agent designed for bandit problems. It uses a neural network to predict the reward for each action given an observation, then selects the action with the highest predicted reward.

### Agent Hierarchy

```mermaid
graph TD
    TFAgent["TFAgent"] --> BanditAgent["BanditAgent"]
    BanditAgent --> GreedyRewardPredictionAgent["GreedyRewardPredictionAgent"]
    GreedyRewardPredictionAgent --> NeuralEpsilonGreedyAgent["NeuralEpsilonGreedyAgent"]
    GreedyRewardPredictionAgent --> DropoutThompsonSamplingAgent["DropoutThompsonSamplingAgent"]
    
    style GreedyRewardPredictionAgent stroke-width:2px
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:40-42]()
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:36-39]()
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:39-42]()

### Core Components

```mermaid
graph TD
    subgraph "GreedyRewardPredictionAgent"
        RewardNetwork["reward_network"] --> Policy["GreedyRewardPredictionPolicy"]
        Policy --> ActionSelection["Action Selection"]
        Constraints["constraints"] --> Policy
        ObsActionSplitter["observation_and_action_constraint_splitter"] --> Policy
        
        Experience["experience"] --> LossComputation["_loss()"]
        LossComputation --> PerExampleLoss["per_example_reward_loss()"]
        LaplacianMatrix["laplacian_matrix"] --> PerExampleLoss
        LossComputation --> Train["_train()"]
        Train --> Optimizer["optimizer"]
        Optimizer --> RewardNetwork
    end
    
    TimeStep["TimeStep"] --> Policy
    Policy --> Action["Action"]
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:48-173]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:243-288]()

## Training Process

The `GreedyRewardPredictionAgent` is trained using experience data, which consists of observations, actions, and rewards. The training process involves:

1. **Experience Processing**: The experience is processed using `process_experience_for_neural_agents()` to extract observations, actions, and rewards.
2. **Loss Computation**: The agent computes the loss between predicted and actual rewards.
3. **Parameter Updates**: The optimizer updates the reward network parameters to minimize the loss.

```mermaid
sequenceDiagram
    participant Exp as Experience
    participant Agent as GreedyRewardPredictionAgent
    participant Network as reward_network
    participant Opt as optimizer
    
    Exp->>Agent: _train(experience, weights)
    Agent->>Agent: process_experience_for_neural_agents()
    Agent->>Agent: _loss(experience, weights, training=True)
    Agent->>Network: __call__(observation, training=True)
    Network->>Agent: predicted_rewards
    Agent->>Agent: per_example_reward_loss()
    Agent->>Agent: _variables_to_train()
    Agent->>Agent: Compute gradients
    Agent->>Opt: apply_gradients(grads_and_vars)
    Agent->>Agent: Update num_samples_list
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:243-288]()
- [tf_agents/bandits/agents/utils.py:158-207]()

### Loss Computation

The loss is computed in the `per_example_reward_loss` method, which:

1. Gets reward predictions from the network for the given observations
2. Indexes the predictions using the actions that were taken
3. Computes the error between the predicted and actual rewards
4. Applies optional Laplacian smoothing regularization
5. Returns the per-example loss

For heteroscedastic networks (which predict both mean and variance), the loss also includes uncertainty terms.

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:290-363]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:365-422]()

## Key Features

### Reward Network

The core of the agent is the reward network, which predicts rewards for actions given observations. This network can be any TensorFlow network that outputs predictions for all possible actions.

```python
# The network must produce reward estimates for all actions
reward_network.create_variables()
self._reward_network = reward_network
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:177-178]()

### Action Constraints

The agent supports action constraints through the `observation_and_action_constraint_splitter` parameter, which:

- Takes an observation as input
- Returns a tuple of (observation, action_mask)
- The action_mask indicates which actions are valid in the current state

This is useful for problems where some actions may be unavailable in certain states.

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:100-107]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:149-151]()

### Per-Arm Features

The agent supports contextual bandits with per-arm features, where each action has its own set of features. When `accepts_per_arm_features` is `True`:

- The observation is expected to contain per-arm feature data
- The training process handles these features appropriately
- The agent maintains a separate count of samples (instead of per-action counts)

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:108]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:155-163]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:273-286]()

### Laplacian Smoothing

For problems where actions have a graph structure (e.g., when actions are related to each other), the agent supports Laplacian smoothing. This regularization technique encourages the reward estimates for related actions to be similar.

The Laplacian smoothing adds a regularization term to the loss:
```
Loss_new := Loss + lambda * r^T * L * r
```
where:
- `r` is the vector of predicted rewards
- `L` is the Laplacian matrix of the action graph
- `lambda` is the Laplacian smoothing weight

```mermaid
graph TD
    A1["Action 1"] --- A2["Action 2"]
    A2 --- A3["Action 3"]
    A3 --- A4["Action 4"]
    
    subgraph "Laplacian Matrix L"
        L["L[i,j] = -1 if actions i,j are connected<br/>L[i,i] = degree of node i<br/>L[i,j] = 0 otherwise"]
    end
    
    subgraph "Regularization Term"
        RT["r^T * L * r = sum_i,j L[i,j] * r[i] * r[j]"]
    end
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:73-92]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:344-353]()
- [tf_agents/bandits/agents/utils.py:58-183]()

### Training Data Tracking

The agent can optionally track the number of samples seen for each action using the `num_samples_list` parameter, which:

- Is a list of TensorFlow variables, one per action (or a single variable for per-arm features)
- Gets updated during training to count the number of times each action was taken
- Can be useful for debugging and analyzing the agent's exploration behavior

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:125-131]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:272-286]()

## Related Agents

### NeuralEpsilonGreedyAgent

The `NeuralEpsilonGreedyAgent` extends `GreedyRewardPredictionAgent` by adding epsilon-greedy exploration:

- With probability `1 - epsilon`, selects the greedy action
- With probability `epsilon`, selects a random action
- Uses the same reward prediction network and training process

Sources:
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:36-164]()

### DropoutThompsonSamplingAgent

The `DropoutThompsonSamplingAgent` implements Thompson sampling using dropout neural networks:

- Uses the reward prediction network with dropout layers
- Dropout introduces stochasticity that approximates posterior sampling
- The dropout rate controls the exploration-exploitation trade-off
- Can be configured to apply dropout to all layers or only the top layer
- Supports heteroscedastic networks for better uncertainty estimation

Sources:
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:39-194]()

## Usage Example

Here's how to create and use a `GreedyRewardPredictionAgent`:

```python
# Create a reward network
reward_network = q_network.QNetwork(
    input_tensor_spec=observation_spec,
    action_spec=action_spec,
    fc_layer_params=(100, 50)
)

# Create the agent
agent = greedy_reward_prediction_agent.GreedyRewardPredictionAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    reward_network=reward_network,
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    # Optional parameters
    observation_and_action_constraint_splitter=None,
    accepts_per_arm_features=False,
    constraints=[],
    error_loss_fn=tf.losses.mean_squared_error,
    gradient_clipping=None,
    debug_summaries=False,
    summarize_grads_and_vars=False
)

# Initialize the agent
agent.initialize()

# Use the policy to select actions
time_step = environment.current_time_step()
action_step = agent.policy.action(time_step)
action = action_step.action

# Take action in environment
next_time_step = environment.step(action)

# Create experience from the trajectory
experience = tf.nest.map_structure(
    lambda x: tf.expand_dims(x, axis=1),
    trajectory.from_transition(time_step, action_step, next_time_step)
)

# Train the agent
train_loss = agent.train(experience).loss
```

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:48-173]()
- [tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py:242-347]()

## Implementation Details

### Agent Initialization

When initialized, the agent:
1. Creates variables for the reward network
2. Sets up the policy with the reward network
3. Configures tracking for training data if requested
4. Validates the Laplacian matrix if provided

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:147-228]()

### Training Data Processing

For standard observations, the agent extracts observations, actions, and rewards directly. For per-arm features, it:

1. Extracts the chosen arm features from policy info
2. Places these features in the per-arm observation field
3. Sets the action to zero (since there's effectively one action per sample)
4. Updates the num_actions feature if present

This approach allows the agent to train effectively on contextual bandit problems with per-arm features.

Sources:
- [tf_agents/bandits/agents/utils.py:158-207]()

---

# Page: Neural LinUCB

# Neural LinUCB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py)
- [tf_agents/bandits/agents/neural_linucb_agent.py](tf_agents/bandits/agents/neural_linucb_agent.py)
- [tf_agents/bandits/agents/neural_linucb_agent_test.py](tf_agents/bandits/agents/neural_linucb_agent_test.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py](tf_agents/bandits/policies/greedy_reward_prediction_policy.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py](tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py)
- [tf_agents/bandits/policies/neural_linucb_policy.py](tf_agents/bandits/policies/neural_linucb_policy.py)
- [tf_agents/bandits/policies/neural_linucb_policy_test.py](tf_agents/bandits/policies/neural_linucb_policy_test.py)

</details>



## Purpose and Scope

This document describes the Neural LinUCB agent implementation in TF-Agents, which combines neural networks with the LinUCB algorithm for contextual bandit problems. Neural LinUCB applies LinUCB on top of an encoding network to capture non-linear relationships between context features and expected rewards. For information about other bandit agents, see [Bandit Agents](#4) or [Greedy Reward Prediction](#4.1).

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:16-28]()

## Algorithm Overview

Neural LinUCB enhances the classic LinUCB algorithm by adding a neural network encoder. This approach allows the algorithm to learn rich feature representations from complex observations before applying the linear bandit algorithm. The method operates in two phases:

1. **Neural Network Training Phase**: Initially uses epsilon-greedy exploration while training the encoding network
2. **LinUCB Phase**: Switches to LinUCB-based exploration after the network is sufficiently trained

The algorithm was introduced in the paper "Deep Bayesian Bandits Showdown: An Empirical Comparison of Bayesian Deep Networks for Thompson Sampling" (Riquelme et al., ICLR 2018).

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:16-28](), [tf_agents/bandits/policies/neural_linucb_policy.py:16-28](), [tf_agents/bandits/policies/neural_linucb_policy.py:40-47]()

## Architecture

```mermaid
flowchart TD
    subgraph "Neural LinUCB System"
        Obs["Observation"] --> Encoder["Encoding Network"]
        Encoder --> EncObs["Encoded Observation"]
        
        EncObs --> RewardLayer["Reward Layer"]
        EncObs --> LinUCB["LinUCB Computation"]
        
        RewardLayer --> PredictedRewards["Predicted Rewards"]
        LinUCB --> UCBScores["UCB Scores"]
        
        PredictedRewards --> ActionSelection["Action Selection"]
        UCBScores --> ActionSelection
        
        ActionSelection --> Action["Action"]
    end
    
    TrainStep["Train Step Counter"] --> PhaseControl["Phase Control<br/>actions_from_reward_layer"]
    PhaseControl --> ActionSelection
```

Sources: [tf_agents/bandits/policies/neural_linucb_policy.py:62-128](), [tf_agents/bandits/agents/neural_linucb_agent.py:103-187]()

## Key Components

### NeuralLinUCBAgent

The main agent class that implements the Neural LinUCB algorithm. It maintains the encoding network, reward layer, and LinUCB parameters (covariance matrices and data vectors).

```mermaid
classDiagram
    class NeuralLinUCBAgent {
        +encoding_network: Network
        +reward_layer: Dense
        +variable_collection: NeuralLinUCBVariableCollection
        +alpha: float
        +gamma: float
        +epsilon_greedy: float
        +encoding_network_num_train_steps: int
        +train(experience): LossInfo
        -compute_loss_using_reward_layer(): LossInfo
        -compute_loss_using_linucb(): LossInfo
    }
    
    class NeuralLinUCBVariableCollection {
        +actions_from_reward_layer: Variable
        +cov_matrix_list: List[Variable]
        +data_vector_list: List[Variable]
        +num_samples_list: List[Variable]
    }
    
    class NeuralLinUCBPolicy {
        +encoding_network: Network
        +reward_layer: Dense
        +cov_matrix: List[Tensor]
        +data_vector: List[Tensor]
        +num_samples: List[Tensor]
        +alpha: float
        +actions_from_reward_layer: Variable
        +epsilon_greedy: float
        -_get_actions_from_reward_layer()
        -_get_actions_from_linucb()
    }
    
    NeuralLinUCBAgent --> NeuralLinUCBVariableCollection: uses
    NeuralLinUCBAgent --> NeuralLinUCBPolicy: creates
    NeuralLinUCBPolicy --> NeuralLinUCBVariableCollection: reads
```

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:99-132](), [tf_agents/bandits/agents/neural_linucb_agent.py:50-96](), [tf_agents/bandits/policies/neural_linucb_policy.py:39-56]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `time_step_spec` | A `TimeStep` spec describing the expected time steps | Required |
| `action_spec` | A scalar `BoundedTensorSpec` describing the number of actions | Required |
| `encoding_network` | A Keras network that encodes observations | Required |
| `encoding_network_num_train_steps` | Number of training steps for the encoding network | Required |
| `encoding_dim` | Dimension of encoded observations | Required |
| `optimizer` | The optimizer to use for training | Required |
| `alpha` | Exploration parameter multiplying confidence intervals | 1.0 |
| `gamma` | Forgetting factor in [0.0, 1.0] | 1.0 |
| `epsilon_greedy` | Probability of choosing a random action | 0.0 |
| `accepts_per_arm_features` | Whether the policy accepts per-arm features | False |

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:103-131]()

## Algorithm Operation

Neural LinUCB operates in two phases controlled by the `actions_from_reward_layer` variable, which depends on the `encoding_network_num_train_steps` parameter:

### Phase 1: Neural Network Training

During this phase:
- Actions are selected based on the reward layer's output, optionally with epsilon-greedy exploration
- The encoding network and reward layer are trained using supervised learning
- The objective is to learn good feature representations from observations

### Phase 2: LinUCB Operation

After the network is sufficiently trained:
- The encoder network is frozen
- Actions are selected using LinUCB computation
- The agent maintains covariance matrices and data vectors for each arm
- Exploration is guided by the confidence bounds provided by LinUCB

### Training Workflow

```mermaid
flowchart TD
    Experience["Experience<br/>(observation, action, reward)"] --> AgentTrain["agent.train()"]
    
    AgentTrain --> CheckPhase{"Train Step < encoding_network_num_train_steps?"}
    
    CheckPhase -->|"Yes"| RewardLayerTrain["Train using reward layer<br/>compute_loss_using_reward_layer()"]
    CheckPhase -->|"No"| LinUCBTrain["Train using LinUCB<br/>compute_loss_using_linucb()"]
    
    RewardLayerTrain --> UpdateNetwork["Update encoding network<br/>and reward layer weights"]
    LinUCBTrain --> UpdateCovMatrix["Update covariance matrices<br/>and data vectors"]
    
    UpdateNetwork --> IncrementStep["Increment train step counter"]
    UpdateCovMatrix --> IncrementStep
```

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:624-687](), [tf_agents/bandits/agents/neural_linucb_agent.py:351-464](), [tf_agents/bandits/agents/neural_linucb_agent.py:470-537]()

## Decision-Making Process

The core algorithm logic uses two different approaches for action selection:

### Reward Layer-Based Selection

```python
def _get_actions_from_reward_layer(self, encoded_observation, mask):
    # Get predicted rewards from reward layer
    est_mean_reward = tf.reshape(
        self._reward_layer(encoded_observation), 
        shape=[-1, self._num_actions]
    )
    
    # Choose greedy action (optionally with mask)
    if mask is None:
        greedy_actions = tf.argmax(est_mean_reward, axis=-1, output_type=tf.int32)
    else:
        greedy_actions = policy_utilities.masked_argmax(
            est_mean_reward, mask, output_type=tf.int32
        )
    
    # Add epsilon greedy exploration if needed
    if self._epsilon_greedy:
        # Code to implement epsilon-greedy exploration
        # ...
    else:
        chosen_actions = greedy_actions
    
    return chosen_actions, est_mean_reward, est_mean_reward
```

### LinUCB-Based Selection

```python
def _get_actions_from_linucb(self, encoded_observation, mask):
    # For each action, compute UCB score
    p_values = []
    est_rewards = []
    for k in range(self._num_actions):
        # Get encoded observation for this arm
        encoded_observation_for_arm = self._get_encoded_observation_for_arm(
            encoded_observation, k
        )
        
        # Get model index (differs for per-arm features)
        model_index = policy_utilities.get_model_index(
            k, self._accepts_per_arm_features
        )
        
        # Compute the LinUCB estimates and confidence bounds
        a_inv_x = linalg.conjugate_gradient(
            self._cov_matrix[model_index] + tf.eye(self._encoding_dim, dtype=self._dtype),
            tf.linalg.matrix_transpose(encoded_observation_for_arm),
        )
        
        # Compute mean reward estimate
        mean_reward_est = tf.einsum(
            'j,jk->k', self._data_vector[model_index], a_inv_x
        )
        est_rewards.append(mean_reward_est)
        
        # Compute upper confidence bound
        ci = tf.reshape(
            tf.linalg.tensor_diag_part(
                tf.matmul(encoded_observation_for_arm, a_inv_x)
            ),
            [-1, 1],
        )
        
        # UCB score = mean estimate + alpha * sqrt(confidence interval)
        p_values.append(
            tf.reshape(mean_reward_est, [-1, 1]) + self._alpha * tf.sqrt(ci)
        )
    
    # Stack scores for all arms and select the best one
    stacked_p_values = tf.squeeze(tf.stack(p_values, axis=-1), axis=[1])
    
    # Choose action with highest UCB score (with optional masking)
    if mask is None:
        chosen_actions = tf.argmax(
            stacked_p_values, axis=-1, output_type=tf.int32
        )
    else:
        chosen_actions = policy_utilities.masked_argmax(
            stacked_p_values, mask, output_type=tf.int32
        )
    
    est_mean_reward = tf.cast(tf.stack(est_rewards, axis=-1), tf.float32)
    return (
        chosen_actions,
        est_mean_reward,
        tf.cast(stacked_p_values, tf.float32),
    )
```

Sources: [tf_agents/bandits/policies/neural_linucb_policy.py:270-307](), [tf_agents/bandits/policies/neural_linucb_policy.py:309-358]()

## Training Process

The training process updates different components depending on the current phase:

### Phase 1: Reward Layer Training

When `actions_from_reward_layer` is True:
1. The agent takes the encoded observation and passes it through the reward layer
2. It computes the loss between predicted and actual rewards for the chosen actions
3. It updates the encoder network and reward layer weights using backpropagation

### Phase 2: LinUCB Updates

When `actions_from_reward_layer` is False:
1. The agent uses the encoder to get feature representations
2. For each arm that was selected in the batch, it updates:
   - The covariance matrix (A)
   - The data vector (b)
   - The count of samples for that arm

The update equations for the LinUCB phase are:

```
A_new = gamma * A + x * x^T
b_new = gamma * b + r * x
```

where:
- `x` is the encoded observation
- `r` is the reward
- `gamma` is the forgetting factor

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:351-467](), [tf_agents/bandits/agents/neural_linucb_agent.py:470-537]()

## Specialized Features

### Per-Arm Features Support

Neural LinUCB supports contextual bandits with per-arm features, where each arm has its own observation. In this case:

- A specialized encoding network is used that processes both global and per-arm features
- The agent maintains a single set of LinUCB parameters for all arms
- The encoder network outputs features of shape `[batch_size, num_actions, encoding_dim]`

The per-arm feature support is enabled via the `accepts_per_arm_features` parameter.

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:270-288](), [tf_agents/bandits/policies/neural_linucb_policy.py:177-195]()

### Distributed Training Support

Neural LinUCB can be trained in a distributed setting with special handling for the LinUCB updates:

1. Each replica computes local updates to the covariance matrices and data vectors
2. These updates are aggregated using `merge_call`
3. The aggregated updates are applied to the global variables

This is implemented in the `compute_loss_using_linucb_distributed` method.

Sources: [tf_agents/bandits/agents/neural_linucb_agent.py:539-622]()

## Usage Example

A simple example of creating and using a Neural LinUCB agent:

```python
# Define specs
observation_spec = tensor_spec.TensorSpec([context_dim], tf.float32)
time_step_spec = time_step.time_step_spec(observation_spec)
action_spec = tensor_spec.BoundedTensorSpec(
    dtype=tf.int32, shape=(), minimum=0, maximum=num_actions - 1
)

# Create encoding network
encoder = MyEncodingNetwork(observation_spec)
encoding_dim = 10

# Create agent
agent = neural_linucb_agent.NeuralLinUCBAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    encoding_network=encoder,
    encoding_network_num_train_steps=1000,  # Train network for 1000 steps
    encoding_dim=encoding_dim,
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.01),
    alpha=1.0,  # Exploration parameter
    epsilon_greedy=0.1,  # Initial exploration rate
)

# Use the agent with a bandit environment
time_step = env.reset()
for _ in range(num_steps):
    action_step = agent.policy.action(time_step)
    next_time_step = env.step(action_step.action)
    
    # Create trajectory for training
    trajectory = tf_agents.trajectories.trajectory.Trajectory(
        time_step, action_step, next_time_step, ...)
    
    # Train the agent
    agent.train(trajectory)
    
    time_step = next_time_step
```

Sources: [tf_agents/bandits/agents/neural_linucb_agent_test.py:182-219]()

## Performance Considerations

- The LinUCB phase requires matrix inversion which can be expensive for large `encoding_dim`
- TF-Agents uses conjugate gradient methods to efficiently compute the required matrix operations
- The forgetting factor (`gamma`) can be used to handle non-stationary reward distributions
- The `alpha` parameter controls the exploration-exploitation trade-off

Sources: [tf_agents/bandits/policies/neural_linucb_policy.py:323-336]()

---

# Page: Neural Epsilon Greedy and Thompson Sampling

# Neural Epsilon Greedy and Thompson Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py](tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/utils.py](tf_agents/bandits/agents/utils.py)
- [tf_agents/bandits/agents/utils_test.py](tf_agents/bandits/agents/utils_test.py)

</details>



## Purpose and Scope

This document describes two bandit agent implementations in TF-Agents that balance exploration and exploitation: Neural Epsilon Greedy Agent and Dropout Thompson Sampling Agent. Both extend the Greedy Reward Prediction Agent and use neural networks for reward prediction but employ different exploration strategies. For information about the base greedy agent, see [Greedy Reward Prediction](#4.1).

## Overview

Neural Epsilon Greedy and Dropout Thompson Sampling agents address the exploration-exploitation dilemma in bandit problems by incorporating uncertainty in different ways:

1. **Neural Epsilon Greedy Agent**: Chooses the greedy action with probability `1-ε` and a random action with probability `ε`.

2. **Dropout Thompson Sampling Agent**: Uses neural network dropout to approximate Thompson sampling, providing a Bayesian approach to exploration.

## Common Architecture

Both agents inherit from the `GreedyRewardPredictionAgent` base class and share the following architecture:

```mermaid
classDiagram
    class TFAgent {
        <<Abstract Base Class>>
        +train(experience, weights)
        +initialize()
    }
    
    class GreedyRewardPredictionAgent {
        +reward_network
        +optimizer
        +_loss(experience, weights)
        +_train(experience, weights)
        +per_example_reward_loss()
    }
    
    class NeuralEpsilonGreedyAgent {
        +epsilon
    }
    
    class DropoutThompsonSamplingAgent {
        +dropout_rate
        +network_layers
        +heteroscedastic
    }
    
    TFAgent <|-- GreedyRewardPredictionAgent
    GreedyRewardPredictionAgent <|-- NeuralEpsilonGreedyAgent
    GreedyRewardPredictionAgent <|-- DropoutThompsonSamplingAgent
```

Sources: [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-163](), [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-193](), [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447]()

## Neural Epsilon Greedy Agent

The Neural Epsilon Greedy Agent implements the classic epsilon-greedy exploration strategy with a neural network for reward prediction.

### Key Features

- Simple exploration strategy with a configurable exploration rate (epsilon)
- Uses same reward network training as the base `GreedyRewardPredictionAgent` 
- Wraps the base greedy policy with an `EpsilonGreedyPolicy`

### Implementation

The agent is implemented as a thin wrapper around `GreedyRewardPredictionAgent`, with the main difference being the use of an epsilon-greedy policy:

```mermaid
sequenceDiagram
    participant Environment
    participant NeuralEpsilonGreedyAgent
    participant EpsilonGreedyPolicy
    participant RewardNetwork
    
    Environment->>NeuralEpsilonGreedyAgent: time_step (observation)
    NeuralEpsilonGreedyAgent->>EpsilonGreedyPolicy: action(time_step)
    
    alt With probability 1-epsilon
        EpsilonGreedyPolicy->>RewardNetwork: __call__(observation)
        RewardNetwork-->>EpsilonGreedyPolicy: predicted_rewards
        EpsilonGreedyPolicy->>EpsilonGreedyPolicy: greedy action
    else With probability epsilon
        EpsilonGreedyPolicy->>EpsilonGreedyPolicy: random action
    end
    
    EpsilonGreedyPolicy-->>NeuralEpsilonGreedyAgent: action_step
    NeuralEpsilonGreedyAgent-->>Environment: action
    Environment->>NeuralEpsilonGreedyAgent: reward
    NeuralEpsilonGreedyAgent->>RewardNetwork: train(observation, action, reward)
```

Sources: [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-163]()

## Dropout Thompson Sampling Agent

The Dropout Thompson Sampling Agent approximates Bayesian Thompson sampling using dropout in neural networks.

### Key Features

- Uses dropout as a Bayesian approximation for uncertainty estimation
- Can use dropout in all layers or just the top layer
- Supports heteroscedastic networks for variance prediction
- Configurable dropout rate and network architecture

### Implementation

Unlike the epsilon-greedy agent, this agent builds its own reward network with dropout layers and uses this architecture to approximate uncertainty:

```mermaid
flowchart TD
    subgraph "DropoutThompsonSamplingAgent"
        direction LR
        A["Input Observation"] --> B["Create Reward Network\nwith Dropout Layers"]
        B --> C["Forward Pass\nwith Dropout Enabled"]
        C --> D["Predicted Rewards\nwith Uncertainty"]
        D --> E["Select Action\nwith Highest Predicted Reward"]
        
        F["Experience\n(obs, action, reward)"] --> G["Train Network\nwith Dropout"]
    end
```

Sources: [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-193]()

### Network Configuration

The agent creates either a standard `QNetwork` or a `HeteroscedasticQNetwork` based on the `heteroscedastic` parameter. A heteroscedastic network predicts both the mean reward and its variance, allowing for uncertainty-aware loss weighting:

```mermaid
classDiagram
    class Network {
        <<Abstract Base Class>>
    }
    
    class QNetwork {
        +fc_layer_params
        +dropout_layer_params
    }
    
    class HeteroscedasticQNetwork {
        +fc_layer_params
        +dropout_layer_params
        +q_value_logits
        +log_variance
    }
    
    Network <|-- QNetwork
    Network <|-- HeteroscedasticQNetwork
```

Sources: [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:149-162]()

## Comparison of Exploration Strategies

| Feature | Neural Epsilon Greedy | Dropout Thompson Sampling |
|---------|----------------------|---------------------------|
| Exploration Method | Explicit random actions | Implicit through network uncertainty |
| Uncertainty Model | None | Bayesian approximation with dropout |
| Configuration Complexity | Simple (epsilon parameter) | More complex (dropout rate, network layers) |
| Computational Cost | Lower | Higher (due to dropout operations) |
| Adaptation to Data | Fixed exploration rate | Exploration adapts to prediction uncertainty |
| Heteroscedastic Option | No | Yes (can model reward variance) |

Sources: [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-163](), [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-193]()

## Training Process

Both agents inherit the training process from `GreedyRewardPredictionAgent`, with some modifications for the Dropout Thompson Sampling Agent:

```mermaid
sequenceDiagram
    participant Agent as "Agent (_train method)"
    participant Network as "Reward Network"
    participant Loss as "Loss Calculation"
    participant Optimizer as "Optimizer"
    
    Agent->>Agent: Process experience
    Agent->>Network: Forward pass (with dropout for Thompson)
    Agent->>Loss: Calculate reward prediction loss
    
    alt If using Laplacian smoothing
        Loss->>Loss: Add Laplacian regularization
    end
    
    alt If using heteroscedastic network
        Loss->>Loss: Weight by predicted variance
    end
    
    Agent->>Optimizer: Apply gradients
    Agent->>Agent: Update num_samples_list
```

Sources: [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:243-286](), [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:185-193]()

## Advanced Features

Both agents support several advanced features inherited from `GreedyRewardPredictionAgent`:

1. **Action Masking**: Allows specifying valid/invalid actions for each observation
2. **Laplacian Smoothing**: Regularizes reward predictions over related actions using a graph Laplacian
3. **Constraints**: Supports neural network constraints on action selection
4. **Per-arm Features**: Can handle contextual bandits with per-arm observations

```mermaid
flowchart TD
    subgraph "Advanced Features"
        direction LR
        A["Observation"] --> B{"Has Constraint Splitter?"}
        B -->|"Yes"| C["Split Observation\nand Action Mask"]
        B -->|"No"| D["Use Full Observation"]
        
        C --> E["Reward Network"]
        D --> E
        
        E --> F["Predicted Rewards"]
        
        F --> G{"Has Constraints?"}
        G -->|"Yes"| H["Apply Neural\nConstraints"]
        G -->|"No"| I["Use Raw Predictions"]
        
        H --> J["Final Action Selection"]
        I --> J
    end
```

Sources: [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:142-197](), [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:367-422]()

## Usage Examples

### Creating a Neural Epsilon Greedy Agent

```python
# Create a reward network
reward_network = q_network.QNetwork(
    input_tensor_spec=observation_spec,
    action_spec=action_spec,
    fc_layer_params=(64, 32)
)

# Create the agent
agent = neural_epsilon_greedy_agent.NeuralEpsilonGreedyAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    reward_network=reward_network,
    optimizer=tf.keras.optimizers.Adam(),
    epsilon=0.1
)
```

### Creating a Dropout Thompson Sampling Agent

```python
# Create the agent with built-in network creation
agent = dropout_thompson_sampling_agent.DropoutThompsonSamplingAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    optimizer=tf.keras.optimizers.Adam(),
    dropout_rate=0.2,
    network_layers=(128, 64, 32),
    dropout_only_top_layer=False,
    heteroscedastic=True
)
```

Sources: [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:47-163](), [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:50-183]()

## Implementation Details

### Neural Epsilon Greedy Agent

The `NeuralEpsilonGreedyAgent` uses an `EpsilonGreedyPolicy` to wrap the greedy policy from the base agent:

```python
self._policy = epsilon_greedy_policy.EpsilonGreedyPolicy(
    self._policy,
    epsilon=epsilon,
    info_fields_to_inherit_from_greedy=info_fields_to_inherit_from_greedy,
)
```

This simple approach allows for a configurable amount of random exploration while leveraging the base agent's reward prediction capability.

Sources: [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:158-162]()

### Dropout Thompson Sampling Agent

The `DropoutThompsonSamplingAgent` constructs a network with dropout layers:

```python
dropout_param = {'rate': dropout_rate, 'permanent': True}
if dropout_only_top_layer:
    dropout_layer_params = [None] * (len(fc_layer_params) - 1)
    dropout_layer_params.append(dropout_param)
else:
    dropout_layer_params = [dropout_param] * len(fc_layer_params)
```

The `permanent=True` parameter is crucial as it ensures dropout remains active during inference, not just training, which is necessary for Thompson sampling.

Sources: [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:135-141]()

During training, it can also update the dropout rate dynamically if provided as a callable:

```python
if callable(self._dropout_rate):
    dropout = self._dropout_rate()
else:
    dropout = self._dropout_rate
```

Sources: [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:186-189]()

## Conclusion

Neural Epsilon Greedy and Dropout Thompson Sampling agents provide different approaches to the exploration-exploitation tradeoff in bandit problems:

- **Neural Epsilon Greedy** offers a simple, configurable approach with explicit random exploration
- **Dropout Thompson Sampling** provides a more sophisticated Bayesian approximation that adapts exploration based on uncertainty

Both build on the base `GreedyRewardPredictionAgent` to leverage neural networks for reward prediction while adding their own exploration strategies.

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/environments/batched_py_environment.py](tf_agents/environments/batched_py_environment.py)
- [tf_agents/environments/batched_py_environment_test.py](tf_agents/environments/batched_py_environment_test.py)
- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/parallel_py_environment.py](tf_agents/environments/parallel_py_environment.py)
- [tf_agents/environments/parallel_py_environment_test.py](tf_agents/environments/parallel_py_environment_test.py)
- [tf_agents/environments/py_environment.py](tf_agents/environments/py_environment.py)
- [tf_agents/environments/py_environment_test.py](tf_agents/environments/py_environment_test.py)
- [tf_agents/environments/random_py_environment.py](tf_agents/environments/random_py_environment.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/tf_py_environment.py](tf_agents/environments/tf_py_environment.py)
- [tf_agents/environments/tf_py_environment_test.py](tf_agents/environments/tf_py_environment_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)

</details>



Environment wrappers in TF-Agents provide a powerful mechanism to modify the behavior of reinforcement learning environments while maintaining a consistent interface. These wrappers follow a decorator pattern, allowing you to incrementally add, modify, or filter functionality of environments in a composable way. This document describes the environment wrapper architecture and the various wrappers available in TF-Agents.

For information about Python environments directly, see [PyEnvironment](#2.2), and for TensorFlow environments, see [TFEnvironment](#2.2).

## Wrapper Architecture

At the foundation of TF-Agents' wrapper system is the `PyEnvironmentBaseWrapper` class. This base class implements the `PyEnvironment` interface and forwards calls to the wrapped environment.

```mermaid
classDiagram
    class PyEnvironment {
        +observation_spec()
        +action_spec()
        +time_step_spec()
        +reset()
        +step(action)
        +close()
        #_reset()
        #_step(action)
    }
    
    class PyEnvironmentBaseWrapper {
        -_env: PyEnvironment
        +__getattr__(name)
        +_reset()
        +_step(action)
        +wrapped_env()
    }
    
    PyEnvironment <|-- PyEnvironmentBaseWrapper
    PyEnvironmentBaseWrapper --> PyEnvironment : wraps
    
    class TimeLimit {
        -_duration: int
        -_num_steps: int
        +_reset()
        +_step(action)
    }
    
    class ActionRepeat {
        -_times: int
        +_step(action)
    }
    
    class FlattenObservationsWrapper {
        -_observations_allowlist: List[str]
        -_flattened_observation_spec: ArraySpec
        +observation_spec()
        +_reset()
        +_step(action)
    }
    
    PyEnvironmentBaseWrapper <|-- TimeLimit
    PyEnvironmentBaseWrapper <|-- ActionRepeat
    PyEnvironmentBaseWrapper <|-- FlattenObservationsWrapper
```

Sources: [tf_agents/environments/wrappers.py:45-96](tf_agents/environments/wrappers.py:45-96), [tf_agents/environments/py_environment.py:38-363](tf_agents/environments/py_environment.py:38-363)

The key method in `PyEnvironmentBaseWrapper` is `__getattr__`, which forwards all undefined attribute access to the wrapped environment:

```python
def __getattr__(self, name: Text):
  """Forward all other calls to the base environment."""
  return getattr(self._env, name)
```

## Time and Episode Management Wrappers

### TimeLimit

The `TimeLimit` wrapper ends episodes after a specified number of steps, regardless of whether the environment would naturally terminate.

```mermaid
sequenceDiagram
    participant Agent
    participant TimeLimit as "TimeLimit Wrapper"
    participant Env as "Wrapped Environment"
    
    Agent->>TimeLimit: step(action)
    TimeLimit->>Env: step(action)
    Env->>TimeLimit: time_step
    
    alt _num_steps >= _duration
        TimeLimit->>TimeLimit: time_step._replace(step_type=LAST)
    end
    
    TimeLimit->>Agent: time_step
```

Sources: [tf_agents/environments/wrappers.py:98-134](tf_agents/environments/wrappers.py:98-134)

### FixedLength

The `FixedLength` wrapper ensures all episodes have the same length by truncating long episodes and padding short episodes (by repeating the last step with a discount of 0).

Sources: [tf_agents/environments/wrappers.py:136-188](tf_agents/environments/wrappers.py:136-188)

## Action Manipulation Wrappers

### ActionRepeat

The `ActionRepeat` wrapper repeats the same action multiple times and accumulates the rewards. This can reduce the effective number of decisions an agent needs to make.

```python
def _step(self, action):
  total_reward = 0

  for _ in range(self._times):
    time_step = self._env.step(action)
    total_reward += time_step.reward
    if time_step.is_first() or time_step.is_last():
      break

  return ts.TimeStep(
      time_step.step_type,
      total_reward,
      time_step.discount,
      time_step.observation,
  )
```

Sources: [tf_agents/environments/wrappers.py:249-295](tf_agents/environments/wrappers.py:249-295)

### FlattenActionWrapper

The `FlattenActionWrapper` converts nested or multi-dimensional actions into a flat array, which is useful for algorithms that expect a simple action structure.

Sources: [tf_agents/environments/wrappers.py:298-387](tf_agents/environments/wrappers.py:298-387)

### ActionDiscretizeWrapper

The `ActionDiscretizeWrapper` converts continuous actions into discrete actions by dividing the continuous space into a specified number of discrete values.

```mermaid
flowchart TD
    A["Agent selects discrete action
    (e.g., 2 from range [0,4])"] --> B["ActionDiscretizeWrapper maps
    to continuous value 
    (e.g., 0.0 from range [-1.0, 1.0])"]
    B --> C["Wrapped environment 
    receives continuous action"]
    
    subgraph "Discretization Example"
        D["Discrete: 0"] --> E["Continuous: -1.0"]
        F["Discrete: 1"] --> G["Continuous: -0.5"]
        H["Discrete: 2"] --> I["Continuous: 0.0"]
        J["Discrete: 3"] --> K["Continuous: 0.5"]
        L["Discrete: 4"] --> M["Continuous: 1.0"]
    end
```

Sources: [tf_agents/environments/wrappers.py:508-644](tf_agents/environments/wrappers.py:508-644)

### ActionClipWrapper

The `ActionClipWrapper` ensures actions stay within the bounds defined by the action spec, clipping any out-of-range values.

Sources: [tf_agents/environments/wrappers.py:647-672](tf_agents/environments/wrappers.py:647-672)

### ActionOffsetWrapper

The `ActionOffsetWrapper` shifts actions to be zero-based by subtracting the minimum value from the action, which is particularly useful for DQN agents that don't support negative-valued actions.

Sources: [tf_agents/environments/wrappers.py:677-711](tf_agents/environments/wrappers.py:677-711)

### OneHotActionWrapper

The `OneHotActionWrapper` converts discrete integer actions to one-hot format, which can be useful for certain neural network architectures.

Sources: [tf_agents/environments/wrappers.py:1124-1162](tf_agents/environments/wrappers.py:1124-1162)

## Observation Manipulation Wrappers

### ObservationFilterWrapper

The `ObservationFilterWrapper` selects only specific elements from the observation array based on provided indices.

Sources: [tf_agents/environments/wrappers.py:390-449](tf_agents/environments/wrappers.py:390-449)

### FlattenObservationsWrapper

The `FlattenObservationsWrapper` converts nested or multi-dimensional observations into a flat array.

```mermaid
flowchart TD
    A["Original Observation:
    {
      'position': [1,2,3,4],
      'target': [5,6,7,8,9]
    }"] --> B["FlattenObservationsWrapper"]
    B --> C["Flattened Observation:
    [1,2,3,4,5,6,7,8,9]"]
    
    subgraph "Observation Spec Transformation"
        D["Original Spec:
        {
          'position': ArraySpec(shape=(4,)),
          'target': ArraySpec(shape=(5,))
        }"] --> E["Flattened Spec:
        ArraySpec(shape=(9,))"]
    end
```

Sources: [tf_agents/environments/wrappers.py:714-938](tf_agents/environments/wrappers.py:714-938)

### HistoryWrapper

The `HistoryWrapper` maintains a history of observations and optionally actions, appending them to the current observation. This is useful for environments where the agent benefits from temporal context.

```python
def _add_history(self, time_step, action):
  self._observation_history.append(time_step.observation)
  self._action_history.append(action)

  if self._include_actions:
    observation = {
        'observation': nest_utils.stack_nested_arrays(self._observation_history),
        'action': nest_utils.stack_nested_arrays(self._action_history),
    }
  else:
    observation = nest_utils.stack_nested_arrays(self._observation_history)
  return time_step._replace(observation=observation)
```

Sources: [tf_agents/environments/wrappers.py:1020-1121](tf_agents/environments/wrappers.py:1020-1121)

## Utility Wrappers

### RunStats

The `RunStats` wrapper tracks statistics about environment interaction, such as episode count, step count, and reset count.

```python
@property
def episodes(self) -> int:
  return self._episodes

@property
def episode_steps(self) -> int:
  return self._episode_steps

@property
def total_steps(self) -> int:
  return self._total_steps

@property
def resets(self) -> int:
  return self._resets
```

Sources: [tf_agents/environments/wrappers.py:452-506](tf_agents/environments/wrappers.py:452-506)

### PerformanceProfiler

The `PerformanceProfiler` wrapper uses Python's `cProfile` module to profile the performance of the environment, allowing you to identify bottlenecks in environment execution.

Sources: [tf_agents/environments/wrappers.py:190-247](tf_agents/environments/wrappers.py:190-247)

### GoalReplayEnvWrapper

The `GoalReplayEnvWrapper` is an abstract base class for implementing Hindsight Experience Replay (HER). It requires subclassing to implement environment-specific goal manipulation.

Sources: [tf_agents/environments/wrappers.py:941-1017](tf_agents/environments/wrappers.py:941-1017)

## Gym Integration

### GymWrapper

The `GymWrapper` adapts OpenAI Gym environments to the TF-Agents `PyEnvironment` interface, converting between the two APIs.

```mermaid
flowchart TD
    A["OpenAI Gym Environment"] --> B["GymWrapper"]
    B --> C["TF-Agents Compatible Environment"]
    
    subgraph "API Translation"
        D["Gym Action Space"] --> E["TF-Agents Action Spec"]
        F["Gym Observation Space"] --> G["TF-Agents Observation Spec"]
        H["Gym step(action) → observation, reward, done, info"] --> I["TF-Agents TimeStep"]
        J["Gym reset() → observation"] --> K["TF-Agents restart TimeStep"]
    end
    
    L["Agent"] --> M["step(action)"]
    M --> B
    B --> N["TimeStep"]
    N --> L
```

Sources: [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py:153-293)

The `GymWrapper` handles:
- Converting gym spaces to TF-Agents specs using `spec_from_gym_space`
- Translating gym step method to TF-Agents time steps
- Managing auto-reset behavior
- Preserving additional gym environment methods like `render` and `seed`

## Batching and Parallelization

### BatchedPyEnvironment

The `BatchedPyEnvironment` combines multiple environments into a single batched environment, which is useful for vectorized operations.

```mermaid
flowchart TD
    A["Environment 1"] --> B["BatchedPyEnvironment"]
    C["Environment 2"] --> B
    D["Environment 3"] --> B
    
    B --> E["Agent"]
    E --> F["Batched Action"]
    F --> B
    
    subgraph "Batched Operations"
        G["Unbatch actions"] --> H["Apply to each environment"]
        H --> I["Stack results"]
    end
```

Sources: [tf_agents/environments/batched_py_environment.py:40-215](tf_agents/environments/batched_py_environment.py:40-215)

### ParallelPyEnvironment

The `ParallelPyEnvironment` runs multiple environments in parallel processes, offering better performance for computationally intensive environments.

```mermaid
flowchart TD
    A["Environment Constructor 1"] --> B["ParallelPyEnvironment"]
    C["Environment Constructor 2"] --> B
    D["Environment Constructor 3"] --> B
    
    B --> E["ProcessPyEnvironment 1"]
    B --> F["ProcessPyEnvironment 2"]
    B --> G["ProcessPyEnvironment 3"]
    
    E --> H["Process 1"]
    F --> I["Process 2"]
    G --> J["Process 3"]
    
    H --> K["IPC Communication"]
    I --> K
    J --> K
    
    K --> B
    B --> L["Agent"]
```

Sources: [tf_agents/environments/parallel_py_environment.py:47-196](tf_agents/environments/parallel_py_environment.py:47-196), [tf_agents/environments/parallel_py_environment.py:230-503](tf_agents/environments/parallel_py_environment.py:230-503)

## TF-Agents Environment Path

This diagram shows the typical path from a raw environment to a TensorFlow-compatible environment:

```mermaid
flowchart LR
    A["Raw Environment
    (e.g., Gym)"] --> B["GymWrapper"]
    B --> C["Environment Wrappers
    (e.g., TimeLimit, ActionRepeat)"]
    C --> D["BatchedPyEnvironment or
    ParallelPyEnvironment"]
    D --> E["TFPyEnvironment"]
    E --> F["TF-Agents Agent"]
```

Sources: [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py:153-293), [tf_agents/environments/wrappers.py:45-96](tf_agents/environments/wrappers.py:45-96), [tf_agents/environments/tf_py_environment.py:68-388](tf_agents/environments/tf_py_environment.py:68-388)

## Wrapper Selection Guide

| When You Need To... | Use This Wrapper | Key Method to Override |
|---------------------|------------------|------------------------|
| Limit episode length | `TimeLimit` | `_step` |
| Make all episodes the same length | `FixedLength` | `_step` |
| Repeat actions multiple times | `ActionRepeat` | `_step` |
| Flatten nested actions | `FlattenActionWrapper` | `action_spec`, `_step` |
| Convert continuous to discrete actions | `ActionDiscretizeWrapper` | `action_spec`, `_step` |
| Ensure actions are within bounds | `ActionClipWrapper` | `_step` |
| Offset actions to be non-negative | `ActionOffsetWrapper` | `action_spec`, `_step` |
| Convert to one-hot actions | `OneHotActionWrapper` | `action_spec`, `_step` |
| Filter observation features | `ObservationFilterWrapper` | `observation_spec`, `_step`, `_reset` |
| Flatten nested observations | `FlattenObservationsWrapper` | `observation_spec`, `_step`, `_reset` |
| Add history to observations | `HistoryWrapper` | `observation_spec`, `_step`, `_reset` |
| Track environment statistics | `RunStats` | `_step`, `_reset` |
| Profile environment performance | `PerformanceProfiler` | `_step`, `_reset` |
| Implement Hindsight Experience Replay | `GoalReplayEnvWrapper` | `get_trajectory_with_goal`, `get_goal_from_trajectory` |
| Use OpenAI Gym environments | `GymWrapper` | N/A (not a wrapper) |
| Batch multiple environments | `BatchedPyEnvironment` | N/A (not a wrapper) |
| Run environments in parallel | `ParallelPyEnvironment` | N/A (not a wrapper) |

## Best Practices

1. **Wrapper Order Matters**: The order in which wrappers are applied impacts behavior. For example, applying a `TimeLimit` wrapper after a `HistoryWrapper` will limit the number of steps including the history.

2. **Choose Wrapper Combinations Carefully**: Different combinations of wrappers can interact in complex ways. Test your environment stack to ensure it behaves as expected.

3. **Custom Wrappers**: Create custom wrappers by inheriting from `PyEnvironmentBaseWrapper` and overriding the `_step` and/or `_reset` methods. Ensure you maintain the time step structure.

4. **Debugging**: Use the `RunStats` wrapper to track environment metrics during development and debugging.

5. **Performance Optimization**: 
   - Use `BatchedPyEnvironment` when running on a single machine with multiple environments
   - Use `ParallelPyEnvironment` when environments are computationally intensive
   - Consider using `ActionRepeat` to reduce the effective number of decisions the agent needs to make

By effectively using environment wrappers, you can tailor environments to your specific reinforcement learning needs, potentially improving learning efficiency and algorithm performance.

---

# Page: Python Environment Wrappers

# Python Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)

</details>



This page documents the Python environment wrappers available in TF-Agents. Environment wrappers allow you to modify the behavior of reinforcement learning environments without changing their core implementation. They follow a composition pattern where each wrapper adds specific functionality while maintaining the original environment API. For information about Gym integration, see [Gym Integration](#5.2).

## Overview

Environment wrappers in TF-Agents inherit from the base class `PyEnvironmentBaseWrapper` and enable various modifications to environment behavior such as:

- Limiting episode length
- Modifying observations or actions
- Collecting statistics
- Implementing performance profiling
- Discretizing continuous action spaces

```mermaid
graph TD
    PyEnvironment["PyEnvironment"] --> PyEnvironmentBaseWrapper["PyEnvironmentBaseWrapper"]
    
    PyEnvironmentBaseWrapper --> TimeLimit["TimeLimit"]
    PyEnvironmentBaseWrapper --> FixedLength["FixedLength"]
    PyEnvironmentBaseWrapper --> ActionRepeat["ActionRepeat"]
    PyEnvironmentBaseWrapper --> FlattenActionWrapper["FlattenActionWrapper"]
    PyEnvironmentBaseWrapper --> ObservationFilterWrapper["ObservationFilterWrapper"]
    PyEnvironmentBaseWrapper --> RunStats["RunStats"]
    PyEnvironmentBaseWrapper --> ActionDiscretizeWrapper["ActionDiscretizeWrapper"]
    PyEnvironmentBaseWrapper --> ActionClipWrapper["ActionClipWrapper"]
    PyEnvironmentBaseWrapper --> ActionOffsetWrapper["ActionOffsetWrapper"]
    PyEnvironmentBaseWrapper --> FlattenObservationsWrapper["FlattenObservationsWrapper"]
    PyEnvironmentBaseWrapper --> GoalReplayEnvWrapper["GoalReplayEnvWrapper"]
    PyEnvironmentBaseWrapper --> HistoryWrapper["HistoryWrapper"]
    PyEnvironmentBaseWrapper --> OneHotActionWrapper["OneHotActionWrapper"]
    PyEnvironmentBaseWrapper --> PerformanceProfiler["PerformanceProfiler"]
    
    style PyEnvironment fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PyEnvironmentBaseWrapper fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tf_agents/environments/wrappers.py:45-96]()

## Base Wrapper Class

The `PyEnvironmentBaseWrapper` provides the foundation for all Python environment wrappers in TF-Agents:

```python
class PyEnvironmentBaseWrapper(py_environment.PyEnvironment):
  """PyEnvironment wrapper forwards calls to the given environment."""

  def __init__(self, env: Any, handle_auto_reset: bool = False):
    super(PyEnvironmentBaseWrapper, self).__init__(handle_auto_reset)
    self._env = env
```

The base wrapper implements forwarding of all core PyEnvironment methods to the wrapped environment:

- `observation_spec()`
- `action_spec()`
- `_reset()`
- `_step(action)`
- `render()`
- `close()`
- `seed()`
- `get_info()`
- `get_state()`/`set_state()`

It also properly handles environment properties like `batched` and `batch_size`.

Sources: [tf_agents/environments/wrappers.py:45-96]()

## Time and Episode Management Wrappers

### TimeLimit

The `TimeLimit` wrapper ends episodes after a specified number of steps:

```python
@gin.configurable
class TimeLimit(PyEnvironmentBaseWrapper):
  """End episodes after specified number of steps."""

  def __init__(
      self,
      env: py_environment.PyEnvironment,
      duration: types.Int,
      handle_auto_reset: bool = False,
  ):
    # ...
```

This wrapper is useful for environments that lack a natural termination condition or for limiting excessively long episodes.

Sources: [tf_agents/environments/wrappers.py:98-134](), [tf_agents/environments/wrappers_test.py:86-173]()

### FixedLength

The `FixedLength` wrapper truncates long episodes and pads short episodes to have a fixed length:

```python
@gin.configurable
class FixedLength(PyEnvironmentBaseWrapper):
  """Truncates long episodes and pads short episodes to have a fixed length.

  If the episode is short it will pad with the last step and set discount to 0.
  """
```

This is particularly useful for:
- Creating uniform-length episodes for batch processing
- Ensuring consistent experience length for certain algorithms
- Padding episodes that terminate early

Sources: [tf_agents/environments/wrappers.py:137-184](), [tf_agents/environments/wrappers_test.py:175-332]()

### RunStats

The `RunStats` wrapper accumulates run statistics as the environment iterates:

```python
@gin.configurable
class RunStats(PyEnvironmentBaseWrapper):
  """Wrapper that accumulates run statistics as the environment iterates.

  Note the episodes are only counted if the environment is stepped until the
  last timestep. This will be triggered correctly when using TimeLimit wrappers.
  """
```

This wrapper tracks:
- Number of episodes completed
- Number of resets performed
- Total steps across all episodes
- Steps in the current episode

Sources: [tf_agents/environments/wrappers.py:452-505](), [tf_agents/environments/wrappers_test.py:532-597]()

## Action Manipulation Wrappers

```mermaid
graph TD
    PyEnvironmentBaseWrapper["PyEnvironmentBaseWrapper"] --> ActionManipulation["Action Manipulation Wrappers"]
    
    ActionManipulation --> ActionRepeat["ActionRepeat<br>Repeats actions n times"]
    ActionManipulation --> FlattenActionWrapper["FlattenActionWrapper<br>Flattens nested actions"]
    ActionManipulation --> ActionDiscretizeWrapper["ActionDiscretizeWrapper<br>Discretizes continuous actions"]
    ActionManipulation --> ActionClipWrapper["ActionClipWrapper<br>Clips actions to spec bounds"]
    ActionManipulation --> ActionOffsetWrapper["ActionOffsetWrapper<br>Makes actions zero-based"]
    ActionManipulation --> OneHotActionWrapper["OneHotActionWrapper<br>Converts to one-hot format"]
    
    style PyEnvironmentBaseWrapper fill:#f5f5f5,stroke:#333,stroke-width:2px
    style ActionManipulation fill:#f5f5f5,stroke:#333,stroke-width:1px
```

### ActionRepeat

The `ActionRepeat` wrapper repeats actions over n-steps while accumulating the received reward:

```python
@gin.configurable
class ActionRepeat(PyEnvironmentBaseWrapper):
  """Repeats actions over n-steps while acummulating the received reward."""
```

This wrapper is useful for:
- Making control problems easier by providing temporal consistency
- Reducing the effective time horizon of the task
- Environments with high-frequency control requirements

Sources: [tf_agents/environments/wrappers.py:249-295](), [tf_agents/environments/wrappers_test.py:334-399]()

### FlattenActionWrapper

The `FlattenActionWrapper` flattens nested or structured action spaces:

```python
@gin.configurable
class FlattenActionWrapper(PyEnvironmentBaseWrapper):
  """Flattens the action."""
```

This wrapper converts a structured action spec to a single flat array, making it easier to use with algorithms that expect simple action spaces.

Sources: [tf_agents/environments/wrappers.py:298-387](), [tf_agents/environments/wrappers_test.py:401-469]()

### ActionDiscretizeWrapper

The `ActionDiscretizeWrapper` converts continuous action spaces to discrete action spaces:

```python
@gin.configurable
class ActionDiscretizeWrapper(PyEnvironmentBaseWrapper):
  """Wraps an environment with continuous actions and discretizes them."""
```

This is particularly useful for:
- Using algorithms that only work with discrete actions (like DQN) on environments with continuous action spaces
- Simplifying the action space by limiting the number of possible actions

Sources: [tf_agents/environments/wrappers.py:508-644](), [tf_agents/environments/wrappers_test.py:599-817]()

### ActionClipWrapper

The `ActionClipWrapper` clips actions to the bounds specified in the action spec:

```python
@gin.configurable
class ActionClipWrapper(PyEnvironmentBaseWrapper):
  """Wraps an environment and clips actions to spec before applying."""
```

This wrapper ensures that actions are always within the valid range defined by the environment.

Sources: [tf_agents/environments/wrappers.py:647-672](), [tf_agents/environments/wrappers_test.py:819-851]()

### ActionOffsetWrapper

The `ActionOffsetWrapper` offsets actions to be zero-based:

```python
class ActionOffsetWrapper(PyEnvironmentBaseWrapper):
  """Offsets actions to be zero-based.

  This is useful for the DQN agent, which currently doesn't support
  negative-valued actions.
  """
```

This wrapper is designed for algorithms like DQN that don't support negative-valued actions.

Sources: [tf_agents/environments/wrappers.py:677-712]()

### OneHotActionWrapper

The `OneHotActionWrapper` converts discrete actions to one-hot format:

```python
@gin.configurable
class OneHotActionWrapper(PyEnvironmentBaseWrapper):
  """Converts discrete action to one_hot format."""
```

This is useful when the algorithm or network architecture works better with one-hot encoded actions.

Sources: [tf_agents/environments/wrappers.py:1125-1154]()

## Observation Manipulation Wrappers

```mermaid
graph TD
    PyEnvironmentBaseWrapper["PyEnvironmentBaseWrapper"] --> ObservationManipulation["Observation Manipulation Wrappers"]
    
    ObservationManipulation --> ObservationFilterWrapper["ObservationFilterWrapper<br>Filters observation dimensions"]
    ObservationManipulation --> FlattenObservationsWrapper["FlattenObservationsWrapper<br>Flattens nested observations"]
    ObservationManipulation --> HistoryWrapper["HistoryWrapper<br>Adds observation history"]
    
    style PyEnvironmentBaseWrapper fill:#f5f5f5,stroke:#333,stroke-width:2px
    style ObservationManipulation fill:#f5f5f5,stroke:#333,stroke-width:1px
```

### ObservationFilterWrapper

The `ObservationFilterWrapper` filters observations based on an array of indexes:

```python
@gin.configurable
class ObservationFilterWrapper(PyEnvironmentBaseWrapper):
  """Filters observations based on an array of indexes.

  Note that this wrapper only supports single-dimensional observations.
  """
```

This is useful when:
- Only specific parts of the observation are needed
- You want to reduce observation dimensionality

Sources: [tf_agents/environments/wrappers.py:390-449](), [tf_agents/environments/wrappers_test.py:471-530]()

### FlattenObservationsWrapper

The `FlattenObservationsWrapper` flattens nested, multi-dimensional observations into a single array:

```python
@gin.configurable
class FlattenObservationsWrapper(PyEnvironmentBaseWrapper):
  """Wraps an environment and flattens nested multi-dimensional observations.

  Example:
    The observation returned by the environment is a multi-dimensional sequence
    of items of varying lengths.

    timestep.observation_spec =
      {'position': ArraySpec(shape=(4,), dtype=float32),
       'target': ArraySpec(shape=(5,), dtype=float32)}

    timestep.observation =
      {'position':  [1,2,3,4], target': [5,6,7,8,9]}

    By packing the observation, we reduce the dimensions into a single dimension
    and concatenate the values of all the observations into one array.

    timestep.observation_spec = (
      'packed_observations': ArraySpec(shape=(9,), dtype=float32)

    timestep.observation = [1,2,3,4,5,6,7,8,9] # Array of len-9.
  """
```

This wrapper is particularly useful for:
- Simplifying complex observation spaces for algorithms that expect flat observations
- Creating uniform observations from varied sources

Sources: [tf_agents/environments/wrappers.py:715-939]()

### HistoryWrapper

The `HistoryWrapper` adds observation and action history to the environment's observations:

```python
@gin.configurable
class HistoryWrapper(PyEnvironmentBaseWrapper):
  """Adds observation and action history to the environment's observations."""
```

This wrapper is valuable for:
- Handling partially observable environments
- Adding temporal context to observations
- Enabling recurrent policies to work with non-recurrent algorithms

Sources: [tf_agents/environments/wrappers.py:1021-1122]()

## Special Purpose Wrappers

### GoalReplayEnvWrapper

The `GoalReplayEnvWrapper` is an abstract base class that adds a goal to the observation, used for Hindsight Experience Replay (HER):

```python
@six.add_metaclass(abc.ABCMeta)
class GoalReplayEnvWrapper(PyEnvironmentBaseWrapper):
  """Adds a goal to the observation, used for HER (Hindsight Experience Replay).

  Sources:
    [1] Hindsight Experience Replay. https://arxiv.org/abs/1707.01495.

  To use this wrapper, create an environment-specific version by inheriting this
  class.
  """
```

This is an abstract class that must be extended with environment-specific implementations for HER.

Sources: [tf_agents/environments/wrappers.py:942-1018]()

### PerformanceProfiler

The `PerformanceProfiler` wrapper uses cProfile to profile environment execution:

```python
@gin.configurable
class PerformanceProfiler(PyEnvironmentBaseWrapper):
  """End episodes after specified number of steps."""

  def __init__(
      self,
      env: py_environment.PyEnvironment,
      process_profile_fn: Callable[[cProfile.Profile], Any],
      process_steps: int,
  ):
    """Create a PerformanceProfiler that uses cProfile to profile env execution.

    Args:
      env: Environment to wrap.
      process_profile_fn: A callback that accepts a `Profile` object. After
        `process_profile_fn` is called, profile information is reset.
      process_steps: The frequency with which `process_profile_fn` is called.
        The counter is incremented each time `step` is called (not `reset`);
        every `process_steps` steps, `process_profile_fn` is called and the
        profiler is reset.
    """
```

This wrapper is useful for debugging and optimizing environment performance.

Sources: [tf_agents/environments/wrappers.py:190-247]()

## Applying Multiple Wrappers

Wrappers can be composed to create more complex modifications. The order of composition is important, as each wrapper modifies the environment API that subsequent wrappers interact with.

```mermaid
graph LR
    RawEnv["Raw Environment"] --> Wrapper1["TimeLimit"]
    Wrapper1 --> Wrapper2["FlattenObservationsWrapper"]
    Wrapper2 --> Wrapper3["ActionDiscretizeWrapper"]
    Wrapper3 --> Agent["Agent"]
    
    style RawEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Wrapper1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Wrapper2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Wrapper3 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Agent fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Example of applying multiple wrappers:

```python
# Create a base environment
env = MyEnvironment()

# Apply wrappers in sequence
env = TimeLimit(env, duration=1000)
env = FlattenObservationsWrapper(env)
env = ActionDiscretizeWrapper(env, num_actions=5)

# The resulting env can be used with any TF-Agents agent
agent = MyAgent(env.observation_spec(), env.action_spec())
```

## Common Usage Patterns

| Wrapper | Common Use Case |
|---------|----------------|
| TimeLimit | Limit episode length in environments without natural termination |
| FixedLength | Create uniform episodes for off-policy algorithms |
| ActionRepeat | Simplify control tasks or reduce effective horizon |
| FlattenObservationsWrapper | Simplify complex observation spaces |
| ActionDiscretizeWrapper | Use value-based methods (like DQN) with continuous action spaces |
| HistoryWrapper | Add temporal context to observations in partially observable environments |
| RunStats | Monitor environment metrics during training |

Sources: [tf_agents/environments/wrappers.py](), [tf_agents/environments/wrappers_test.py]()

## Implementation Details

All wrappers follow a consistent pattern:

1. They inherit from `PyEnvironmentBaseWrapper`
2. They override the necessary methods to modify behavior (typically `_step` and/or `_reset`)
3. They may override `observation_spec()` or `action_spec()` if they change the observation or action space

Many wrappers are decorated with `@gin.configurable` to allow easy configuration through Gin dependency injection.

The `handle_auto_reset` parameter in the wrapper constructors controls whether the wrapper should automatically reset the environment when a terminal state is reached and a new action is provided.

Sources: [tf_agents/environments/wrappers.py]()

## Creating Custom Wrappers

To create a custom wrapper, inherit from `PyEnvironmentBaseWrapper` and override the necessary methods:

```python
class MyCustomWrapper(PyEnvironmentBaseWrapper):
  """Custom wrapper that modifies the environment behavior."""

  def __init__(self, env, my_parameter=10):
    super(MyCustomWrapper, self).__init__(env)
    self._my_parameter = my_parameter
    
  def _step(self, action):
    # Modify action before passing to the environment
    modified_action = self._modify_action(action)
    
    # Get the time step from the environment
    time_step = self._env.step(modified_action)
    
    # Modify the time step before returning
    modified_time_step = self._modify_time_step(time_step)
    
    return modified_time_step
    
  def _modify_action(self, action):
    # Custom logic to modify action
    return action
    
  def _modify_time_step(self, time_step):
    # Custom logic to modify time step
    return time_step
```

When modifying observation or action spaces, be sure to override the corresponding spec methods:

```python
def observation_spec(self):
  # Return the modified observation spec
  original_spec = self._env.observation_spec()
  # Modify the spec as needed
  return modified_spec
```

Sources: [tf_agents/environments/wrappers.py]()

---

# Page: Gym Integration

# Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)

</details>



This page documents how TF-Agents integrates with OpenAI Gym environments, allowing you to use popular Gym environments in your reinforcement learning experiments. The integration is primarily handled through the `GymWrapper` class, which adapts Gym environments to implement the TF-Agents `PyEnvironment` interface.

For information about general environment wrappers, see [Python Environment Wrappers](#5.1).

## Overview

The Gym integration system provides a seamless way to use the extensive collection of OpenAI Gym environments within the TF-Agents framework. The core components of this integration are:

1. `GymWrapper`: Wraps Gym environments to make them compatible with TF-Agents
2. `spec_from_gym_space`: Converts Gym spaces to TF-Agents specs
3. Optional environment wrappers to customize behavior

### Architecture

```mermaid
graph TD
    GymEnv["Gym Environment\n(gym.Env)"] --> GymWrapper["GymWrapper\n(PyEnvironment)"]
    GymWrapper --> OptionalWrappers["Optional Wrappers\n(TimeLimit, ActionRepeat, etc.)"]
    OptionalWrappers --> TFPyEnvironment["TFPyEnvironment\n(For TF-based agents)"]
    
    GymSpaces["Gym Spaces\n(Box, Discrete, etc.)"] --> SpecConverter["spec_from_gym_space()"]
    SpecConverter --> TFAgentsSpecs["TF-Agents Specs\n(BoundedArraySpec, etc.)"]
    
    GymWrapper --> SpecConverter
```

Sources: [tf_agents/environments/gym_wrapper.py:153-294](), [tf_agents/environments/gym_wrapper.py:37-151]()

## GymWrapper

The `GymWrapper` class is the primary interface for Gym integration. It adapts a Gym environment to work with TF-Agents by:

1. Converting Gym spaces to TF-Agents specs
2. Translating between Gym's step/reset API and TF-Agents' TimeStep objects
3. Managing environment states and automatic resets

```mermaid
classDiagram
    class PyEnvironment {
        +reset()
        +step(action)
        +observation_spec()
        +action_spec()
    }
    
    class GymWrapper {
        -_gym_env: gym.Env
        -_discount: float
        -_action_is_discrete: bool
        -_match_obs_space_dtype: bool
        -_observation_spec: ArraySpec
        -_action_spec: ArraySpec
        -_info: Any
        -_done: bool
        +__init__(gym_env, discount, spec_dtype_map, match_obs_space_dtype, auto_reset, simplify_box_bounds, render_kwargs)
        +gym: gym.Env
        +get_info(): Any
        -_reset(): TimeStep
        -_step(action): TimeStep
        -_to_obs_space_dtype(observation): Array
        +observation_spec(): ArraySpec
        +action_spec(): ArraySpec
        +close(): None
        +seed(seed): int
        +render(mode): Any
    }
    
    PyEnvironment <|-- GymWrapper
```

Sources: [tf_agents/environments/gym_wrapper.py:153-294]()

### Constructor Parameters

```python
def __init__(
    self,
    gym_env: gym.Env,
    discount: float = 1.0,
    spec_dtype_map: Optional[Dict[gym.Space, np.dtype]] = None,
    match_obs_space_dtype: bool = True,
    auto_reset: bool = True,
    simplify_box_bounds: bool = True,
    render_kwargs: Optional[Dict[str, Any]] = None,
):
```

- `gym_env`: The Gym environment to wrap
- `discount`: Discount factor to apply (default: 1.0)
- `spec_dtype_map`: Optional mapping from Gym spaces to numpy dtypes for type conversion
- `match_obs_space_dtype`: Whether to convert observations to the dtype specified in the observation space
- `auto_reset`: Whether to automatically reset the environment when done
- `simplify_box_bounds`: Whether to simplify bounds of Box spaces with identical values
- `render_kwargs`: Optional keyword arguments to pass to the Gym environment's render method

Sources: [tf_agents/environments/gym_wrapper.py:160-169]()

### Key Methods

- `reset()`: Resets the environment and returns a `TimeStep` with step_type=FIRST
- `step(action)`: Takes an action and returns a `TimeStep` with the result
- `observation_spec()`: Returns the observation specification
- `action_spec()`: Returns the action specification
- `get_info()`: Returns the info dictionary from the most recent step

Sources: [tf_agents/environments/gym_wrapper.py:208-217](), [tf_agents/environments/gym_wrapper.py:223-241]()

## Converting Gym Spaces to TF-Agents Specs

The `spec_from_gym_space` function converts various Gym space types to TF-Agents specs:

```mermaid
graph TD
    GymSpace["Gym Space"] --> Check["Check Space Type"]
    Check -->|"Discrete"| DiscreteSpec["BoundedArraySpec\nshape=(), min=0, max=n-1"]
    Check -->|"MultiDiscrete"| MultiDiscreteSpec["BoundedArraySpec\nwith appropriate shape"]
    Check -->|"MultiBinary"| MultiBinarySpec["BoundedArraySpec\nshape=(n,), min=0, max=1"]
    Check -->|"Box"| BoxSpec["BoundedArraySpec\npreserving shape and bounds"]
    Check -->|"Tuple"| TupleSpec["Tuple of specs"]
    Check -->|"Dict"| DictSpec["OrderedDict of specs"]
```

Sources: [tf_agents/environments/gym_wrapper.py:37-87](), [tf_agents/environments/gym_wrapper.py:88-150]()

### Supported Gym Spaces

| Gym Space | TF-Agents Spec | Notes |
|-----------|---------------|-------|
| `Discrete(n)` | `BoundedArraySpec(shape=(), min=0, max=n-1)` | Represents discrete actions/observations |
| `MultiDiscrete([n1, n2, ...])` | `BoundedArraySpec(shape=(k,), min=0, max=[n1-1, n2-1, ...])` | Multiple discrete dimensions |
| `MultiBinary(n)` | `BoundedArraySpec(shape=(n,), min=0, max=1)` | Binary values (0 or 1) |
| `Box(low, high, shape)` | `BoundedArraySpec(shape=shape, min=low, max=high)` | Continuous values within bounds |
| `Tuple((space1, space2, ...))` | `(spec1, spec2, ...)` | Tuple of specs |
| `Dict({'key1': space1, ...})` | `OrderedDict({'key1': spec1, ...})` | Dictionary of specs |

Sources: [tf_agents/environments/gym_wrapper.py:88-150]()

## Data Flow During Environment Interaction

The following sequence diagram illustrates how data flows during interaction with a wrapped Gym environment:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant GymWrapper as "GymWrapper"
    participant GymEnv as "Gym Environment"
    
    Agent->>GymWrapper: reset()
    GymWrapper->>GymEnv: reset()
    GymEnv-->>GymWrapper: observation
    GymWrapper-->>Agent: TimeStep(FIRST, reward=0, discount=1, observation)
    
    loop Until episode ends
        Agent->>GymWrapper: step(action)
        
        alt if action is discrete
            GymWrapper->>GymWrapper: Convert to scalar if needed
        end
        
        GymWrapper->>GymEnv: step(action)
        GymEnv-->>GymWrapper: observation, reward, done, info
        
        alt if done
            GymWrapper-->>Agent: TimeStep(LAST, reward, discount=0, observation)
        else if not done
            GymWrapper-->>Agent: TimeStep(MID, reward, discount, observation)
        end
    end
```

Sources: [tf_agents/environments/gym_wrapper.py:208-217](), [tf_agents/environments/gym_wrapper.py:223-241]()

## Common Usage Patterns

### Basic Usage

```python
import gym
from tf_agents.environments import gym_wrapper

# Create a Gym environment
gym_env = gym.make('CartPole-v1')

# Wrap it for use with TF-Agents
env = gym_wrapper.GymWrapper(gym_env)

# Use it like any TF-Agents environment
time_step = env.reset()
action = 0  # Choose an action
next_time_step = env.step(action)
```

### With Optional Wrappers

```python
import gym
from tf_agents.environments import gym_wrapper, wrappers

# Create and wrap a Gym environment
gym_env = gym.make('CartPole-v1')
env = gym_wrapper.GymWrapper(gym_env)

# Apply a time limit wrapper
env = wrappers.TimeLimit(env, duration=200)

# Apply action repeat wrapper
env = wrappers.ActionRepeat(env, times=4)
```

### With TFPyEnvironment for TensorFlow-based Agents

```python
from tf_agents.environments import gym_wrapper, tf_py_environment

# Create and wrap a Gym environment
gym_env = gym.make('CartPole-v1')
py_env = gym_wrapper.GymWrapper(gym_env)

# Convert to TFPyEnvironment for TensorFlow-based agents
tf_env = tf_py_environment.TFPyEnvironment(py_env)
```

## Special Considerations

### Type Conversion

Gym environments don't always follow their own space definitions for types. The `match_obs_space_dtype` parameter (default: True) ensures observations match the dtype specified in the observation space.

```python
# Create a wrapper that doesn't enforce observation dtypes
env = gym_wrapper.GymWrapper(gym_env, match_obs_space_dtype=False)
```

### Handling Discrete Actions

For environments with discrete action spaces, the wrapper automatically converts numpy array actions to Python scalars if needed:

```python
# This is handled automatically by the wrapper
action = np.array(1, dtype=np.int32)  # Numpy array
# The wrapper will convert this to scalar 1 if the action space is Discrete
```

Sources: [tf_agents/environments/gym_wrapper.py:223-230]()

### Automatic Reset

By default, the `GymWrapper` will automatically reset the environment when it's in a terminal state. This behavior can be disabled:

```python
env = gym_wrapper.GymWrapper(gym_env, auto_reset=False)
```

## Common Environment Wrappers for Gym Environments

While the `GymWrapper` provides basic integration, you often need additional wrappers to customize behavior:

| Wrapper | Purpose | Example |
|---------|---------|---------|
| `TimeLimit` | Ends episodes after specified steps | `wrappers.TimeLimit(env, duration=100)` |
| `ActionRepeat` | Repeats actions multiple times | `wrappers.ActionRepeat(env, times=4)` |
| `FlattenObservationsWrapper` | Flattens nested observations | `wrappers.FlattenObservationsWrapper(env)` |
| `ActionDiscretizeWrapper` | Discretizes continuous actions | `wrappers.ActionDiscretizeWrapper(env, limits=10)` |
| `ActionClipWrapper` | Clips actions to valid ranges | `wrappers.ActionClipWrapper(env)` |
| `HistoryWrapper` | Adds observation/action history | `wrappers.HistoryWrapper(env, history_length=4)` |

Sources: [tf_agents/environments/wrappers.py:98-134](), [tf_agents/environments/wrappers.py:250-297](), [tf_agents/environments/wrappers.py:715-939]()

## Example: Complete Training Loop with Gym Environment

Here's a more complete example showing a typical training loop with a wrapped Gym environment:

```python
import gym
import numpy as np
from tf_agents.environments import gym_wrapper, wrappers

# Create and wrap environment
gym_env = gym.make('CartPole-v1')
env = gym_wrapper.GymWrapper(gym_env)
env = wrappers.TimeLimit(env, duration=200)

# Run an episode
time_step = env.reset()
episode_reward = 0

while not time_step.is_last():
    # Choose an action (simplified example, replace with your agent)
    action = np.random.randint(0, 2, dtype=np.int32)
    
    # Take a step
    time_step = env.step(action)
    
    # Accumulate reward
    episode_reward += time_step.reward
    
    # Print observation and reward
    print(f"Observation: {time_step.observation}, Reward: {time_step.reward}")

print(f"Episode finished with total reward: {episode_reward}")
```

## Troubleshooting Common Issues

### Incompatible Action Types

If your agent produces actions of a different type than what the environment expects, you may encounter errors. Ensure your actions match the action spec:

```python
action_spec = env.action_spec()
print(f"Action spec dtype: {action_spec.dtype}")
print(f"Action spec shape: {action_spec.shape}")
```

### Memory Leaks

Remember to close environments when done to avoid resource leaks:

```python
env.close()
```

### Custom Gym Environments

When using custom Gym environments, ensure they follow the Gym API correctly. The `GymWrapper` assumes standard Gym behavior.

Sources: [tf_agents/environments/gym_wrapper.py:274-275]()

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/boltzmann_policy.py](tf_agents/policies/boltzmann_policy.py)
- [tf_agents/policies/epsilon_greedy_policy.py](tf_agents/policies/epsilon_greedy_policy.py)
- [tf_agents/policies/epsilon_greedy_policy_test.py](tf_agents/policies/epsilon_greedy_policy_test.py)
- [tf_agents/policies/greedy_policy.py](tf_agents/policies/greedy_policy.py)
- [tf_agents/policies/policy_saver.py](tf_agents/policies/policy_saver.py)
- [tf_agents/policies/policy_saver_test.py](tf_agents/policies/policy_saver_test.py)
- [tf_agents/policies/py_epsilon_greedy_policy.py](tf_agents/policies/py_epsilon_greedy_policy.py)
- [tf_agents/policies/py_tf_eager_policy.py](tf_agents/policies/py_tf_eager_policy.py)
- [tf_agents/policies/py_tf_eager_policy_test.py](tf_agents/policies/py_tf_eager_policy_test.py)
- [tf_agents/policies/random_tf_policy.py](tf_agents/policies/random_tf_policy.py)
- [tf_agents/policies/random_tf_policy_test.py](tf_agents/policies/random_tf_policy_test.py)
- [tf_agents/policies/scripted_py_policy.py](tf_agents/policies/scripted_py_policy.py)
- [tf_agents/policies/tf_py_policy.py](tf_agents/policies/tf_py_policy.py)
- [tf_agents/policies/tf_py_policy_test.py](tf_agents/policies/tf_py_policy_test.py)

</details>



The Policy System in TF-Agents provides the core mechanisms for agent decision-making. A policy defines how an agent selects actions based on observations of the environment. This document covers the policy architecture, key policy types, policy conversion between TensorFlow and Python, and policy saving/loading mechanisms. For information about specific agent implementations that use these policies, see [Reinforcement Learning Agents](#3).

## Policy Architecture

The TF-Agents policy system is built around two primary base classes: `TFPolicy` for TensorFlow-based policies and `PyPolicy` for Python-based policies. These provide interfaces for selecting actions based on environment observations.

```mermaid
classDiagram
    class "TFPolicy" {
        +action(time_step, policy_state, seed)
        +distribution(time_step, policy_state)
        +get_initial_state(batch_size)
        #_action()
        #_distribution()
    }
    
    class "PyPolicy" {
        +action(time_step, policy_state, seed)
        +get_initial_state(batch_size)
        #_action()
    }
    
    "TFPolicy" <|-- "GreedyPolicy"
    "TFPolicy" <|-- "EpsilonGreedyPolicy"
    "TFPolicy" <|-- "RandomTFPolicy"
    "TFPolicy" <|-- "BoltzmannPolicy"
    
    "PyPolicy" <|-- "PyTFEagerPolicy"
    "PyTFEagerPolicy" <|-- "SavedModelPyTFEagerPolicy"
    
    "PyPolicy" <|-- "PyEpsilonGreedyPolicy"
    "PyPolicy" <|-- "ScriptedPyPolicy"
    
    "TFPolicy" <.. "TFPyPolicy" : wraps
    "PyPolicy" <.. "PyTFEagerPolicy" : wraps
```

Sources:
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/epsilon_greedy_policy.py:42-216](tf_agents/policies/epsilon_greedy_policy.py:42-216)
- [tf_agents/policies/greedy_policy.py:42-90](tf_agents/policies/greedy_policy.py:42-90)
- [tf_agents/policies/random_tf_policy.py:68-256](tf_agents/policies/random_tf_policy.py:68-256)
- [tf_agents/policies/boltzmann_policy.py:31-91](tf_agents/policies/boltzmann_policy.py:31-91)

## Policy Components and Data Flow

Policies transform observations into actions through a well-defined flow. The diagram below shows how policies interact with other components in the TF-Agents framework:

```mermaid
flowchart TD
    subgraph "Environment"
        Env["Environment"]
    end
    
    subgraph "Policy System"
        Policy["Policy"]
        PolicyState["Policy State"]
        PolicyStep["PolicyStep\n(action, state, info)"]
    end
    
    subgraph "Input Data"
        TimeStep["TimeStep\n(observation, reward, etc.)"]
    end
    
    subgraph "Implementation Types"
        TFPolicy["TFPolicy"]
        PyPolicy["PyPolicy"]
    end
    
    TimeStep --> Policy
    PolicyState --> Policy
    Policy --> PolicyStep
    TFPolicy --> Policy
    PyPolicy --> Policy
    PolicyStep --> Env
    Env --> TimeStep
```

Sources:
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

## Core Policy Classes

### TFPolicy

`TFPolicy` is the base class for all TensorFlow-based policies. It defines the core interface with these methods:

1. `action(time_step, policy_state, seed=None)`: Returns a PolicyStep containing the action to take, the next policy state, and any extra info.
2. `distribution(time_step, policy_state)`: Returns distributions over possible actions.
3. `get_initial_state(batch_size)`: Provides the initial policy state.

Specific implementations override the protected methods `_action()` and `_distribution()` to define custom policy behavior.

### PyPolicy

`PyPolicy` is the base class for Python-based policies, with a similar interface to `TFPolicy` but implemented in Python:

1. `action(time_step, policy_state, seed=None)`: Returns a PolicyStep.
2. `get_initial_state(batch_size)`: Provides the initial policy state.

Implementations override the protected method `_action()`.

Sources:
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

## Policy Types

TF-Agents provides several standard policy implementations:

### Greedy Policy

`GreedyPolicy` always selects the action with the highest expected value. It wraps another policy and transforms that policy's action distribution by selecting the mode of the distribution.

```python
greedy_policy = GreedyPolicy(policy)
```

### Epsilon-Greedy Policy

`EpsilonGreedyPolicy` balances exploration and exploitation by selecting random actions with probability epsilon, and greedy actions otherwise.

```python
epsilon_greedy_policy = EpsilonGreedyPolicy(policy, epsilon=0.1)
```

### Random Policy

`RandomTFPolicy` selects actions randomly according to the action spec, useful for pure exploration or as a baseline.

```python
random_policy = RandomTFPolicy(time_step_spec, action_spec)
```

### Boltzmann Policy

`BoltzmannPolicy` applies a temperature parameter to the action distribution, controlling the randomness of action selection.

```python
boltzmann_policy = BoltzmannPolicy(policy, temperature=0.5)
```

Sources:
- [tf_agents/policies/greedy_policy.py:42-90](tf_agents/policies/greedy_policy.py:42-90)
- [tf_agents/policies/epsilon_greedy_policy.py:42-216](tf_agents/policies/epsilon_greedy_policy.py:42-216)
- [tf_agents/policies/random_tf_policy.py:68-256](tf_agents/policies/random_tf_policy.py:68-256)
- [tf_agents/policies/boltzmann_policy.py:31-91](tf_agents/policies/boltzmann_policy.py:31-91)

## Policy Conversion

TF-Agents provides mechanisms to convert between TensorFlow and Python policies:

```mermaid
flowchart LR
    subgraph "TensorFlow Domain"
        TFPolicy["TFPolicy"]
        SavedModel["SavedModel"]
    end
    
    subgraph "Python Domain"
        PyPolicy["PyPolicy"]
        PyRuntime["Python Runtime"]
    end
    
    TFPolicy -->|"TFPyPolicy"| PyRuntime
    PyPolicy -->|"PyTFEagerPolicy"| TFPolicy
    TFPolicy -->|"PolicySaver"| SavedModel
    SavedModel -->|"SavedModelPyTFEagerPolicy"| PyRuntime
```

### TFPyPolicy

`TFPyPolicy` wraps a Python policy so it can be used where a TensorFlow policy is expected:

```python
py_policy_instance = MyPyPolicy(...)
tf_compatible_policy = TFPyPolicy(py_policy_instance)
```

### PyTFEagerPolicy

`PyTFEagerPolicy` wraps a TensorFlow policy for use in Python environments:

```python
tf_policy_instance = MyTFPolicy(...)
py_compatible_policy = PyTFEagerPolicy(tf_policy_instance)
```

Sources:
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)
- [tf_agents/policies/py_tf_eager_policy.py:39-145](tf_agents/policies/py_tf_eager_policy.py:39-145)

## Policy Saving and Loading

TF-Agents allows policies to be saved and loaded across different contexts:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant PolicySaver as PolicySaver
    participant SavedModel as SavedModel
    participant PyEnv as Python Environment
    
    Agent->>PolicySaver: Create(policy)
    Agent->>PolicySaver: save(path)
    PolicySaver->>SavedModel: Store policy
    
    Note over SavedModel: Later in deployment
    
    PyEnv->>SavedModel: Load policy
    SavedModel->>PyEnv: SavedModelPyTFEagerPolicy
    PyEnv->>PyEnv: Use policy for inference
```

### PolicySaver

`PolicySaver` saves TensorFlow policies to disk in a format that can be loaded and executed later:

```python
saver = PolicySaver(policy, train_step=train_step)
saver.save('/path/to/policy')
```

The saved policy includes these signatures:
- `action`: Takes a time step and policy state, returns a policy step
- `get_initial_state`: Returns the initial policy state
- `get_train_step`: Returns the saved training step
- `get_metadata`: Returns policy metadata

### SavedModelPyTFEagerPolicy

`SavedModelPyTFEagerPolicy` loads a saved policy for use in Python:

```python
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    time_step_spec,
    action_spec
)
```

Alternatively, you can load the specs from the saved policy:

```python
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    load_specs_from_pbtxt=True
)
```

Sources:
- [tf_agents/policies/policy_saver.py:103-720](tf_agents/policies/policy_saver.py:103-720)
- [tf_agents/policies/py_tf_eager_policy.py:150-293](tf_agents/policies/py_tf_eager_policy.py:150-293)

## Policy Usage Examples

### Creating and Using a Basic Policy

```python
# Create a policy
policy = MyPolicy(time_step_spec, action_spec)

# Get initial policy state
policy_state = policy.get_initial_state(batch_size=1)

# Use the policy to select an action
time_step = environment.current_time_step()
action_step = policy.action(time_step, policy_state)

# Apply the action
next_time_step = environment.step(action_step.action)
```

### Policy With Exploration

```python
# Create a greedy base policy
greedy_policy = GreedyPolicy(base_policy)

# Wrap with epsilon-greedy for exploration
training_policy = EpsilonGreedyPolicy(
    greedy_policy,
    epsilon=0.1
)

# For evaluation, use the greedy policy
eval_policy = greedy_policy
```

### Saving and Loading a Policy

```python
# Create and train a policy
policy = MyPolicy(...)
train_step = tf.Variable(0)

# Save the policy
saver = PolicySaver(policy, train_step=train_step)
saver.save('/path/to/policy')

# Later, load the policy for deployment
loaded_policy = SavedModelPyTFEagerPolicy(
    '/path/to/policy',
    load_specs_from_pbtxt=True
)

# Use the loaded policy
action = loaded_policy.action(time_step)
```

Sources:
- [tf_agents/policies/policy_saver_test.py:143-147](tf_agents/policies/policy_saver_test.py:143-147)
- [tf_agents/policies/py_tf_eager_policy_test.py:130-143](tf_agents/policies/py_tf_eager_policy_test.py:130-143)
- [tf_agents/policies/epsilon_greedy_policy_test.py:102-128](tf_agents/policies/epsilon_greedy_policy_test.py:102-128)

## Summary

The Policy System in TF-Agents provides a flexible framework for implementing decision-making strategies for reinforcement learning agents. It supports both TensorFlow and Python implementations, various exploration strategies, and seamless saving and loading for deployment. This modularity allows users to easily experiment with different policies while maintaining a consistent interface.

Sources:
- [tf_agents/policies/policy_saver.py:103-720](tf_agents/policies/policy_saver.py:103-720)
- [tf_agents/policies/py_tf_eager_policy.py:39-293](tf_agents/policies/py_tf_eager_policy.py:39-293)
- [tf_agents/policies/tf_py_policy.py:37-188](tf_agents/policies/tf_py_policy.py:37-188)

---

# Page: Policy Types

# Policy Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/boltzmann_policy.py](tf_agents/policies/boltzmann_policy.py)
- [tf_agents/policies/boltzmann_policy_test.py](tf_agents/policies/boltzmann_policy_test.py)
- [tf_agents/policies/epsilon_greedy_policy.py](tf_agents/policies/epsilon_greedy_policy.py)
- [tf_agents/policies/epsilon_greedy_policy_test.py](tf_agents/policies/epsilon_greedy_policy_test.py)
- [tf_agents/policies/greedy_policy.py](tf_agents/policies/greedy_policy.py)
- [tf_agents/policies/py_tf_policy.py](tf_agents/policies/py_tf_policy.py)
- [tf_agents/policies/py_tf_policy_test.py](tf_agents/policies/py_tf_policy_test.py)
- [tf_agents/policies/q_policy_test.py](tf_agents/policies/q_policy_test.py)
- [tf_agents/policies/random_tf_policy.py](tf_agents/policies/random_tf_policy.py)
- [tf_agents/policies/random_tf_policy_test.py](tf_agents/policies/random_tf_policy_test.py)
- [tf_agents/policies/tf_py_policy.py](tf_agents/policies/tf_py_policy.py)
- [tf_agents/policies/tf_py_policy_test.py](tf_agents/policies/tf_py_policy_test.py)
- [tf_agents/utils/session_utils.py](tf_agents/utils/session_utils.py)

</details>



This page documents the various policy types available in TF-Agents, their relationships, and common use cases. Policies are components that define how agents select actions based on observations from the environment.

For information about saving and loading policies for deployment, see [Policy Saving and Loading](#6.2).

## Policy System Overview

TF-Agents provides multiple policy implementations that serve different roles within the reinforcement learning framework:

```mermaid
graph TD
    subgraph "Base Policies"
        TFPolicy["TFPolicy (Base)"]
        PyPolicy["PyPolicy (Base)"]
    end
    
    subgraph "Direct Implementations"
        QPolicy["QPolicy"] --> TFPolicy
        RandomTFPolicy["RandomTFPolicy"] --> TFPolicy
    end
    
    subgraph "Policy Wrappers"
        GreedyPolicy["GreedyPolicy"] --> TFPolicy
        EpsilonGreedyPolicy["EpsilonGreedyPolicy"] --> TFPolicy
        BoltzmannPolicy["BoltzmannPolicy"] --> TFPolicy
    end
    
    subgraph "Conversion Wrappers"
        PyTFPolicy["PyTFPolicy"] --> PyPolicy
        TFPyPolicy["TFPyPolicy"] --> TFPolicy
    end
    
    TFPolicy -.-> PyTFPolicy
    PyPolicy -.-> TFPyPolicy
```

Sources: [tf_agents/policies/greedy_policy.py:42-89](), [tf_agents/policies/epsilon_greedy_policy.py:42-215](), [tf_agents/policies/random_tf_policy.py:68-256]()

## Base Policy Interfaces

TF-Agents has two fundamental policy interfaces:

### TFPolicy

`TFPolicy` is the base interface for TensorFlow-based policies. These policies are implemented using TensorFlow operations and form the foundation for most TF-Agents policies.

**Key attributes**:
- `time_step_spec`: Specification of time steps
- `action_spec`: Specification of actions
- `policy_state_spec`: Specification of policy state
- `info_spec`: Specification of policy info

**Key methods**:
- `action(time_step, policy_state, seed)`: Returns a policy step with the selected action
- `distribution(time_step, policy_state)`: Returns a policy step with a distribution over actions
- `update(policy)`: Updates this policy with weights from another policy

Sources: [tf_agents/policies/tf_policy.py]()

### PyPolicy

`PyPolicy` is the base interface for Python-based policies. These policies are implemented in Python and can be used with Python environments.

**Key attributes**:
- `time_step_spec`: Specification of time steps
- `action_spec`: Specification of actions
- `policy_state_spec`: Specification of policy state
- `info_spec`: Specification of policy info

**Key methods**:
- `action(time_step, policy_state)`: Returns a policy step with the selected action
- `get_initial_state(batch_size)`: Returns initial policy state

Sources: [tf_agents/policies/py_policy.py]()

## Core Concepts

### PolicyStep

All policies return a `PolicyStep` object from their `action` and `distribution` methods. It contains:
- `action`: The selected action or distribution over actions
- `state`: The updated policy state
- `info`: Additional policy information (e.g., log probabilities)

### Action Constraints

TF-Agents policies support action constraints through two mechanisms:

1. **Action Constraint Splitter**: A function that extracts action constraints from observations

```python
def split_observation(observation):
    return observation['features'], observation['mask']

policy = RandomTFPolicy(
    time_step_spec, action_spec,
    observation_and_action_constraint_splitter=split_observation)
```

2. **Stationary Mask**: A fixed mask that restricts the set of allowed actions

```python
# Mask that only allows actions 2, 4, and 7
mask = [0, 0, 1, 0, 1, 0, 0, 1, 0, 0]
policy = RandomTFPolicy(
    time_step_spec, action_spec,
    stationary_mask=mask)
```

Sources: [tf_agents/policies/random_tf_policy.py:85-101]()

## Action Selection Policies

TF-Agents provides specialized policies for different action selection strategies:

### QPolicy

`QPolicy` selects actions greedily based on Q-values computed by a Q-network. It's commonly used with value-based reinforcement learning methods like DQN.

**Key parameters**:
- `time_step_spec`: Specification of time steps
- `action_spec`: Specification of actions
- `q_network`: The Q-network that computes Q-values

**Example usage**:
```python
q_network = QNetwork(
    input_tensor_spec=time_step_spec.observation,
    action_spec=action_spec)
q_policy = QPolicy(time_step_spec, action_spec, q_network)
```

Sources: [tf_agents/policies/q_policy_test.py:67-233]()

### GreedyPolicy

`GreedyPolicy` wraps another policy and always selects the highest-valued (greedy) action from that policy's action distribution.

**Key parameters**:
- `policy`: The policy to wrap, must implement `tf_policy.TFPolicy`

**Example usage**:
```python
# Wrap an existing policy to make it always select the greedy action
greedy_policy = GreedyPolicy(agent.policy)
```

Sources: [tf_agents/policies/greedy_policy.py:42-89]()

### EpsilonGreedyPolicy

`EpsilonGreedyPolicy` implements the epsilon-greedy exploration strategy, selecting a random action with probability epsilon, and the greedy action with probability 1-epsilon.

**Key parameters**:
- `policy`: The policy to wrap
- `epsilon`: The probability of selecting a random action
- `exploration_mask`: Optional mask for restricting which actions to explore

**Example usage**:
```python
# Add epsilon-greedy exploration to a policy
epsilon_greedy_policy = EpsilonGreedyPolicy(agent.policy, epsilon=0.1)
```

Sources: [tf_agents/policies/epsilon_greedy_policy.py:42-215](), [tf_agents/policies/epsilon_greedy_policy_test.py:37-248]()

### BoltzmannPolicy

`BoltzmannPolicy` applies a temperature parameter to a policy's action distribution to control the randomness of action selection. Higher temperature leads to more exploration.

**Key parameters**:
- `policy`: The policy to wrap
- `temperature`: Scalar or callable returning a scalar that controls randomness

**Example usage**:
```python
# Add Boltzmann exploration to a policy
boltzmann_policy = BoltzmannPolicy(agent.policy, temperature=0.5)
```

Sources: [tf_agents/policies/boltzmann_policy.py:31-90](), [tf_agents/policies/boltzmann_policy_test.py:54-125]()

### RandomTFPolicy

`RandomTFPolicy` selects actions randomly according to the action specification. It's often used as a baseline or for pure exploration.

**Key parameters**:
- `time_step_spec`: Specification of time steps
- `action_spec`: Specification of actions
- `observation_and_action_constraint_splitter`: Optional function for action masking
- `stationary_mask`: Optional fixed mask for action constraints

**Example usage**:
```python
# Create a policy that selects actions randomly
random_policy = RandomTFPolicy(time_step_spec, action_spec)
```

Sources: [tf_agents/policies/random_tf_policy.py:68-256](), [tf_agents/policies/random_tf_policy_test.py:36-460]()

## Policy Interaction Flow

The following diagram illustrates how policies process time steps and generate actions:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Pol as "Policy"
    participant Drv as "Driver"
    
    Env->>Pol: "TimeStep(observation)"
    Note over Pol: "Process observation"
    Pol->>Drv: "PolicyStep(action, state, info)"
    Drv->>Env: "action"
    Env->>Drv: "TimeStep(next_observation, reward)"
```

Sources: [tf_agents/policies/tf_policy.py](), [tf_agents/policies/py_policy.py]()

## Policy Conversion Wrappers

TF-Agents provides wrappers to convert between Python and TensorFlow policies:

### PyTFPolicy

`PyTFPolicy` wraps a TensorFlow policy to be used as a Python policy. This is useful for deploying TensorFlow policies in Python environments.

**Key parameters**:
- `policy`: A TensorFlow policy implementing `TFPolicy`
- `seed`: Optional seed for reproducible action sampling

**Example usage**:
```python
# Convert a TF policy to a Python policy for deployment
py_policy = PyTFPolicy(tf_policy)
```

Sources: [tf_agents/policies/py_tf_policy.py:37-255](), [tf_agents/policies/py_tf_policy_test.py:38-210]()

### TFPyPolicy

`TFPyPolicy` wraps a Python policy to be used as a TensorFlow policy, allowing Python policies to be used with TensorFlow agents.

**Key parameters**:
- `policy`: A Python policy implementing `PyPolicy`
- `py_policy_is_batched`: Whether the wrapped policy expects batched inputs

**Example usage**:
```python
# Convert a Python policy to a TF policy
tf_policy = TFPyPolicy(py_policy)
```

Sources: [tf_agents/policies/tf_py_policy.py:37-188](), [tf_agents/policies/tf_py_policy_test.py:51-216]()

## Policy Selection Table

The following table summarizes when to use each policy type:

| Policy Type | When to Use | Key Features |
|-------------|-------------|-------------|
| QPolicy | With value-based algorithms (DQN) | Selects actions based on Q-values |
| GreedyPolicy | During evaluation/deployment | Always selects highest-valued action |
| EpsilonGreedyPolicy | During training | Balances exploration/exploitation with epsilon parameter |
| BoltzmannPolicy | For controlled exploration | Applies temperature to action distribution |
| RandomTFPolicy | For baselines or initial exploration | Selects actions randomly |
| PyTFPolicy | For deploying in Python environments | Converts TF policies to Python |
| TFPyPolicy | For using Python policies in TF | Converts Python policies to TF |

## Common Use Cases

### Training with Exploration

During training, agents typically need to explore to discover better strategies:

```python
# Create a DQN agent
agent = DqnAgent(time_step_spec, action_spec, q_network)

# Add epsilon-greedy exploration for training
training_policy = EpsilonGreedyPolicy(agent.policy, epsilon=0.1)

# Collect data using the training policy
driver = DynamicStepDriver(
    env, training_policy, observers, num_steps=collect_steps_per_iteration)
```

### Evaluation without Exploration

When evaluating agent performance, you typically want deterministic behavior:

```python
# Create a greedy policy for evaluation
evaluation_policy = GreedyPolicy(agent.policy)

# Evaluate using the evaluation policy
eval_driver = DynamicStepDriver(
    eval_env, evaluation_policy, observers, num_steps=eval_steps)
```

### Action Masking

Some policies support action masking to restrict the set of available actions:

```python
# Create a random policy with action masking
def split_observation(observation):
    return observation['observation'], observation['mask']

random_policy = RandomTFPolicy(
    time_step_spec, action_spec,
    observation_and_action_constraint_splitter=split_observation)
```

### Policy Deployment

For deploying in Python environments, wrap TensorFlow policies:

```python
# Create a policy for deployment
deployed_policy = PyTFPolicy(agent.policy)

# Use the policy in a Python environment
time_step = environment.reset()
while not time_step.is_last():
    action_step = deployed_policy.action(time_step)
    time_step = environment.step(action_step.action)
```

---

# Page: Policy Saving and Loading

# Policy Saving and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/policies/policy_saver.py](tf_agents/policies/policy_saver.py)
- [tf_agents/policies/policy_saver_test.py](tf_agents/policies/policy_saver_test.py)
- [tf_agents/policies/py_epsilon_greedy_policy.py](tf_agents/policies/py_epsilon_greedy_policy.py)
- [tf_agents/policies/py_tf_eager_policy.py](tf_agents/policies/py_tf_eager_policy.py)
- [tf_agents/policies/py_tf_eager_policy_test.py](tf_agents/policies/py_tf_eager_policy_test.py)
- [tf_agents/policies/scripted_py_policy.py](tf_agents/policies/scripted_py_policy.py)

</details>



## Purpose and Scope

This document explains how to save and load TF-Agents policies for deployment or continued training. TF-Agents provides tools to convert policies from their TensorFlow representation to SavedModel format and back to usable Python policies. This document covers the `PolicySaver` class, which handles saving TF policies, and the various mechanisms for loading and using saved policies, specifically through the `SavedModelPyTFEagerPolicy` class.

For information about different policy types available in TF-Agents, see [Policy Types](#6.1).

## Policy Saving Overview

```mermaid
graph TD
    TFPolicy["TFPolicy"] --> PolicySaver["PolicySaver"]
    TrainStep["Train Step<br>tf.Variable"] --> PolicySaver
    Metadata["Metadata<br>Dict of tf.Variables"] --> PolicySaver
    
    subgraph "Saving"
        PolicySaver --> |"save()"| SavedModel["SavedModel Directory"]
        PolicySaver --> |"save_checkpoint()"| Checkpoint["Checkpoint Directory"]
    end
    
    SavedModel --> |"Contains"| Signatures["Signatures:<br>- action<br>- get_initial_state<br>- get_train_step<br>- get_metadata"]
    SavedModel --> |"Contains"| Variables["Model Variables"]
    SavedModel --> |"Contains"| SpecsFile["policy_specs.pbtxt"]
```

Sources: [tf_agents/policies/policy_saver.py:103-147](), [tf_agents/policies/policy_saver.py:648-675]()

## The PolicySaver Class

The `PolicySaver` class is the primary tool for saving TF policies to a format that can be easily loaded and deployed. It converts a TensorFlow policy to a SavedModel format, which can be loaded in various environments without needing the full TF-Agents library.

### Creating a PolicySaver

```python
saver = PolicySaver(
    policy,               # A TF Policy
    batch_size=None,      # Optional batch size for signatures
    use_nest_path_signatures=True,  # Better spec naming
    seed=None,            # Optional seed for deterministic actions
    train_step=None,      # Variable to track training progress
    metadata=None         # Optional dict of tf.Variables
)
```

Sources: [tf_agents/policies/policy_saver.py:176-218]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `policy` | `tf_policy.TFPolicy` | The policy to save |
| `batch_size` | `Optional[int]` | If provided, saved model will expect this batch size |
| `use_nest_path_signatures` | `bool` | If True, creates signature names based on nested structure |
| `seed` | `Optional[int]` | Seed for the policy's action function |
| `train_step` | `Optional[tf.Variable]` | Variable tracking training progress |
| `metadata` | `Optional[Dict[Text, tf.Variable]]` | Additional variables to track |

Sources: [tf_agents/policies/policy_saver.py:176-218]()

### Saving a Policy

The `PolicySaver` provides two main methods for saving policies:

```python
# Save the full model
saver.save(export_dir)

# Save just the variables (as a checkpoint)
saver.save_checkpoint(export_dir)
```

The `save()` method creates a complete SavedModel, including the computational graph, while `save_checkpoint()` only saves the model variables.

Sources: [tf_agents/policies/policy_saver.py:648-675](), [tf_agents/policies/policy_saver.py:676-720]()

### Saved Policy Structure

When a policy is saved, it includes:

1. **Signatures** - TensorFlow concrete functions for key operations:
   - `action` - Get actions from observations
   - `distribution` - Get distributions over actions
   - `get_initial_state` - Initialize policy state
   - `get_train_step` - Get the current training step
   - `get_metadata` - Get saved metadata

2. **Specs file** - `policy_specs.pbtxt` with serialized specs for:
   - Time step spec
   - Action spec
   - Policy state spec
   - Info spec

3. **Variables** - All model variables and weights

Sources: [tf_agents/policies/policy_saver.py:441-470](), [tf_agents/policies/policy_saver.py:664-674]()

## Loading Saved Policies

```mermaid
graph TD
    SavedModel["SavedModel Directory"] --> |"tf.saved_model.load()"| RawModel["Raw SavedModel"]
    Checkpoint["Checkpoint Directory"] --> |"Optional Update"| SMPTFEP["SavedModelPyTFEagerPolicy"]
    
    subgraph "Policy Wrapping Options"
        RawModel --> |"Direct Use"| DirectUse["Saved Model Functions:<br>- action()<br>- get_initial_state()<br>etc."]
        RawModel --> |"Wrap for Python Environments"| SMPTFEP
    end
    
    SpecsFile["policy_specs.pbtxt"] --> |"Optional Auto-Loading"| SMPTFEP
    TimeStepSpec["time_step_spec"] --> |"Required if no pbtxt"| SMPTFEP
    ActionSpec["action_spec"] --> |"Required if no pbtxt"| SMPTFEP
    
    SMPTFEP --> PyAPI["Python Policy API:<br>- action()<br>- get_initial_state()<br>etc."]
```

Sources: [tf_agents/policies/py_tf_eager_policy.py:149-293]()

### Direct Loading with TensorFlow

You can load a saved policy directly using TensorFlow's saved model API:

```python
saved_policy = tf.saved_model.load('path/to/policy')

# Use the policy
policy_state = saved_policy.get_initial_state(batch_size=3)
time_step = ...
policy_step = saved_policy.action(time_step, policy_state)
```

Sources: [tf_agents/policies/policy_saver.py:129-139]()

### Loading with SavedModelPyTFEagerPolicy

For integration with Python environments, use the `SavedModelPyTFEagerPolicy` class:

```python
# Option 1: Load specs from file
policy = SavedModelPyTFEagerPolicy(
    'path/to/policy',
    load_specs_from_pbtxt=True
)

# Option 2: Provide specs explicitly
policy = SavedModelPyTFEagerPolicy(
    'path/to/policy',
    time_step_spec=time_step_spec,
    action_spec=action_spec
)
```

Sources: [tf_agents/policies/py_tf_eager_policy.py:153-188]()

### Policy Update from Checkpoints

A key advantage of this architecture is the ability to update a loaded policy from checkpoints without reloading the entire saved model:

```python
# Load the policy once
policy = SavedModelPyTFEagerPolicy('path/to/policy', load_specs_from_pbtxt=True)

# Update from new checkpoints as they become available
policy.update_from_checkpoint('path/to/new/checkpoint')
```

This approach is significantly faster than reloading the entire saved model, especially for large policies.

Sources: [tf_agents/policies/py_tf_eager_policy.py:253-289]()

## Policy Class Hierarchy

```mermaid
graph TD
    PyPolicy["PyPolicy"] --> PyTFEagerPolicyBase["PyTFEagerPolicyBase"]
    PyTFEagerPolicyBase --> PyTFEagerPolicy["PyTFEagerPolicy<br>Wraps TF Policy"]
    PyTFEagerPolicyBase --> SMPTFEP["SavedModelPyTFEagerPolicy<br>Loads from SavedModel"]
    
    TFPolicy["TFPolicy"] --> |"via PolicySaver"| SavedModel["SavedModel"]
    SavedModel --> |"loaded as"| SMPTFEP
```

Sources: [tf_agents/policies/py_tf_eager_policy.py:39-147](), [tf_agents/policies/py_tf_eager_policy.py:149-293]()

## Common Workflow Patterns

```mermaid
sequenceDiagram
    participant Agent as Agent/Training
    participant Policy as TFPolicy
    participant Saver as PolicySaver
    participant SM as SavedModel
    participant CP as Checkpoint
    participant Deploy as Deployed Policy
    
    Agent->>Policy: Create and train policy
    Agent->>Saver: Create PolicySaver(policy)
    
    Note over Agent,Deploy: Initial Save
    Saver->>SM: save('policy_dir')
    
    loop Training Iterations
        Agent->>Policy: Update policy (train)
        
        Note over Agent,Deploy: Periodic Checkpoints
        Agent->>Saver: save_checkpoint('checkpoint_dir')
        Saver->>CP: Write checkpoint files
    end
    
    Note over SM,Deploy: Deployment
    SM->>Deploy: Load via SavedModelPyTFEagerPolicy
    
    loop Policy Updates
        CP->>Deploy: update_from_checkpoint(latest_checkpoint)
    end
```

Sources: [tf_agents/policies/policy_saver_test.py:847-881]()

## Advanced Features

### Custom Function Registration

You can register custom functions to be saved with the policy:

```python
# Register a function with the saver
saver.register_function(
    'function_name',
    function_to_register,
    input_spec
)

# After loading, the function is available
saved_policy = tf.saved_model.load('path/to/policy')
saved_policy.function_name(inputs)
```

Sources: [tf_agents/policies/policy_saver.py:582-617]()

### Metadata Management

Use metadata to save additional information with your policy:

```python
# Creating a saver with metadata
env_step = tf.Variable(0)
metadata = {'env_step': env_step}
saver = PolicySaver(policy, metadata=metadata)

# Accessing metadata after loading
loaded_policy = tf.saved_model.load('path/to/policy')
env_step_value = loaded_policy.get_metadata()['env_step']
```

Sources: [tf_agents/policies/policy_saver.py:571-580](), [tf_agents/policies/policy_saver_test.py:710-746]()

## Practical Example: Training and Deployment Pipeline

A common pattern for reinforcement learning applications:

1. **Training Phase**:
   ```python
   # Create a policy
   policy = MyTFPolicy(...)
   
   # Create a saver
   train_step = tf.Variable(0)
   saver = PolicySaver(policy, train_step=train_step)
   
   # Training loop
   for i in range(num_iterations):
       # Train policy
       train_policy(...)
       train_step.assign_add(1)
       
       # Periodically save checkpoints
       if i % checkpoint_interval == 0:
           saver.save_checkpoint(f'checkpoints/policy_{train_step.numpy()}')
       
       # Occasionally save full model
       if i % save_interval == 0:
           saver.save(f'saved_models/policy_{train_step.numpy()}')
   ```

2. **Deployment Phase**:
   ```python
   # Load the policy once
   policy = SavedModelPyTFEagerPolicy(
       'saved_models/policy_100000',
       load_specs_from_pbtxt=True
   )
   
   # Use the policy in your environment
   time_step = env.reset()
   policy_state = policy.get_initial_state(batch_size=1)
   
   while not time_step.is_last():
       action_step = policy.action(time_step, policy_state)
       policy_state = action_step.state
       time_step = env.step(action_step.action)
   ```

3. **Updating Deployed Policy**:
   ```python
   # When a new checkpoint is available
   policy.update_from_checkpoint('checkpoints/policy_150000')
   
   # Continue using the updated policy
   # ...
   ```

Sources: [tf_agents/policies/policy_saver_test.py:163-267](), [tf_agents/policies/py_tf_eager_policy_test.py:204-322]()

## Troubleshooting

### Missing Specs
If you encounter errors loading a policy without specs, make sure to:
- Enable `load_specs_from_pbtxt=True`, or
- Explicitly provide the required specs when creating `SavedModelPyTFEagerPolicy`

### Distribution Function Errors
Some policies may not have serializable distribution functions. The system will log a warning when saving such policies, and attempting to call `distribution()` on the loaded model will raise an appropriate error.

Sources: [tf_agents/policies/policy_saver.py:297-316](), [tf_agents/policies/policy_saver_test.py:782-811]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/network.py](tf_agents/networks/network.py)
- [tf_agents/networks/network_test.py](tf_agents/networks/network_test.py)
- [tf_agents/replay_buffers/replay_buffer.py](tf_agents/replay_buffers/replay_buffer.py)
- [tf_agents/replay_buffers/replay_buffer_test.py](tf_agents/replay_buffers/replay_buffer_test.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py](tf_agents/replay_buffers/tf_uniform_replay_buffer.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py](tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py)
- [tf_agents/utils/common.py](tf_agents/utils/common.py)
- [tf_agents/utils/common_test.py](tf_agents/utils/common_test.py)
- [tf_agents/utils/nest_utils.py](tf_agents/utils/nest_utils.py)
- [tf_agents/utils/nest_utils_test.py](tf_agents/utils/nest_utils_test.py)
- [tf_agents/utils/numpy_storage.py](tf_agents/utils/numpy_storage.py)
- [tf_agents/utils/numpy_storage_test.py](tf_agents/utils/numpy_storage_test.py)
- [tf_agents/utils/session_utils_test.py](tf_agents/utils/session_utils_test.py)
- [tf_agents/utils/tensor_normalizer.py](tf_agents/utils/tensor_normalizer.py)
- [tf_agents/utils/tensor_normalizer_test.py](tf_agents/utils/tensor_normalizer_test.py)

</details>



This page documents the utility functions and classes in the TF-Agents library that provide common operations used throughout the codebase. These utilities simplify common tasks like manipulating nested tensor structures, normalizing tensors, periodically executing operations, and managing variables and checkpoints.

For information about policy saving and loading, see [Policy Saving and Loading](#6.2). For information about Reverb integration, see [Reverb Integration](#7.3).

## Utility Components Overview

TF-Agents provides several utility modules that simplify reinforcement learning implementations:

```mermaid
graph TD
    A["common.py"] --> B["Periodically Executed Operations"]
    A --> C["Variable Management"]
    A --> D["Soft Updates"]
    A --> E["Tensor Operations"]
    A --> F["Checkpointing"]
    
    G["nest_utils.py"] --> H["Nested Tensor Operations"]
    G --> I["Batching/Unbatching"]
    G --> J["Type/Shape Checking"]
    
    K["tensor_normalizer.py"] --> L["Tensor Normalization"]
    
    M["numpy_storage.py"] --> N["NumPy Checkpointing"]
```

Sources: [tf_agents/utils/common.py:1-100](), [tf_agents/utils/nest_utils.py:1-70](), [tf_agents/utils/tensor_normalizer.py:1-50](), [tf_agents/utils/numpy_storage.py:1-50]()

## Common Utilities

The `common.py` module provides general-purpose utilities that help with routine tasks in reinforcement learning implementations.

### Variable Creation and Management

Functions to simplify variable creation in both eager and graph modes:

```mermaid
graph LR
    A["create_variable()"] --> B["Creates TF variables with options"]
    C["function()"] --> D["Wrapper for tf.function with custom defaults"]
    E["Checkpointer"] --> F["Handles saving/loading training state"]
```

The `create_variable` function creates TensorFlow variables with proper initialization and resource handling:

```python
# Example usage
counter = common.create_variable('counter', initial_value=0)
mean = common.create_variable('mean', 0, shape=(4, 2), dtype=tf.float32)
```

Sources: [tf_agents/utils/common.py:204-247](), [tf_agents/utils/common.py:127-150](), [tf_agents/utils/common_test.py:38-82]()

### Soft Updates

The `soft_variables_update` function performs a crucial operation for many reinforcement learning algorithms - the "soft update" of network weights:

```mermaid
graph TD
    A["soft_variables_update()"] --> B["source_variables"]
    A --> C["target_variables"] 
    A --> D["tau parameter"]
    
    E["Formula"] --> F["target = (1-tau)*target + tau*source"]
    
    G["tau=1.0"] --> H["Hard update (direct copy)"]
    I["tau=0.01"] --> J["Soft update (small change)"]
```

This function handles updating target networks in algorithms like SAC, DDPG, and TD3:

```python
# Soft update target network weights
common.soft_variables_update(
    source_variables=actor_network.variables,
    target_variables=target_actor_network.variables,
    tau=0.05  # Controls update rate
)
```

Sources: [tf_agents/utils/common.py:250-346](), [tf_agents/utils/common_test.py:83-142]()

### Periodically Executed Operations

The `Periodically` class and the `periodically` function allow executing operations at specified intervals:

```mermaid
graph TD
    A["periodically()"] --> B["Periodically class"]
    A --> C["EagerPeriodically class"]
    
    B --> D["__call__()" ]
    C --> E["__call__()"]
    
    F["period parameter"] --> G["How often to execute"]
    H["body parameter"] --> I["Function to execute"]
    
    J["Counter internal state"] --> K["Tracks execution count"]
```

This is particularly useful for operations like:
- Target network updates
- Evaluation runs
- Logging and checkpointing

```python
# Execute update_target_network() every 100 training steps
update_op = common.periodically(
    body=update_target_network,
    period=100
)
```

Sources: [tf_agents/utils/common.py:414-545](), [tf_agents/utils/common_test.py:230-331]()

### Tensor Manipulation Functions

The common module provides functions for working with tensors:

| Function | Purpose |
|----------|---------|
| `clip_to_spec` | Clips a tensor to the bounds specified by a `BoundedTensorSpec` |
| `scale_to_spec` | Scales a tensor to match the bounds in a `BoundedTensorSpec` |
| `index_with_actions` | Selects values from a Q-value tensor using action indices |
| `log_probability` | Computes log probability of actions given distributions |
| `entropy` | Computes entropy of distributions |
| `compute_returns` | Calculates returns from rewards and discounts |

Sources: [tf_agents/utils/common.py:548-1023](), [tf_agents/utils/common_test.py:164-566]()

### Checkpointing

The `Checkpointer` class simplifies saving and loading training state:

```mermaid
graph TD
    A["Checkpointer"] --> B["initialize_or_restore()"]
    A --> C["save()"]
    A --> D["checkpoint_exists property"]
    
    E["checkpoint"] --> F["tf.train.Checkpoint instance"]
    G["manager"] --> H["tf.train.CheckpointManager instance"]
    
    I["Saved items"] --> J["Training state"]
    I --> K["Policy state"]
    I --> L["Replay buffer state"]
```

The Checkpointer handles storing all relevant agent state:

```python
# Example usage
checkpointer = common.Checkpointer(
    ckpt_dir='/tmp/agent_ckpts',
    max_to_keep=5,
    agent=agent,
    policy=policy,
    replay_buffer=replay_buffer,
    global_step=global_step
)

# Save checkpoint
checkpointer.save(global_step)

# Restore latest checkpoint
checkpointer.initialize_or_restore()
```

Sources: [tf_agents/utils/common.py:1045-1101](), [tf_agents/networks/network.py:341-356]()

## Nest Utilities

The `nest_utils.py` module provides functions for working with nested tensor structures, which are common in reinforcement learning for handling complex observations, actions, and other data.

### Structure and Type Validation

```mermaid
graph TD
    A["assert_same_structure()"] --> B["Checks if structures match"]
    C["assert_tensors_matching_dtypes_and_shapes()"] --> D["Validates tensors against specs"]
    E["assert_matching_dtypes_and_inner_shapes()"] --> F["Validates types and inner dimensions"]
    
    G["Nested structures examples:"] --> H["Tuples/lists of tensors"]
    G --> I["Dictionaries of tensors"]
    G --> J["Mixed nested structures"]
```

These functions ensure that data structures conform to the expected formats:

```python
# Ensure tensors match specs (dtype and shape compatibility)
nest_utils.assert_matching_dtypes_and_inner_shapes(
    tensors=observations,
    specs=observation_spec,
    caller=self,
    tensors_name='observations',
    specs_name='observation_spec'
)
```

Sources: [tf_agents/utils/nest_utils.py:67-470](), [tf_agents/utils/nest_utils_test.py:139-237]()

### Batching Operations

Functions for handling batched tensors and adding/removing batch dimensions:

```mermaid
graph TD
    A["is_batched_nested_tensors()"] --> B["Checks if tensors are batched"]
    C["batch_nested_tensors()"] --> D["Adds batch dimension to tensors"]
    E["unbatch_nested_tensors()"] --> F["Removes batch dimension"]
    G["split_nested_tensors()"] --> H["Splits batched tensors"]
    I["stack_nested_tensors()"] --> J["Stacks list of tensors"]
    
    K["get_outer_shape()"] --> L["Gets batch dimensions"]
    M["get_outer_rank()"] --> N["Gets number of batch dimensions"]
```

These batching operations are particularly useful for processing observations and transitions:

```python
# Example: Check if tensors are batched
is_batched = nest_utils.is_batched_nested_tensors(
    tensors=observations,
    specs=observation_spec
)

# Add batch dimension if needed
batched_obs = nest_utils.batch_nested_tensors(
    tensors=observations,
    specs=observation_spec
)
```

Sources: [tf_agents/utils/nest_utils.py:472-835](), [tf_agents/utils/nest_utils_test.py:238-388]()

### Fast Mapping Operations

Optimized functions for mapping operations over nested structures:

| Function | Purpose |
|----------|---------|
| `fast_map_structure` | Efficiently maps function over nested structures |
| `fast_map_structure_flatten` | Maps function over pre-flattened structures |
| `flatten_with_joined_paths` | Flattens structure with paths joined as strings |
| `map_structure_with_paths` | Maps function with access to path information |
| `prune_extra_keys` | Removes keys from nested structures not in template |

Sources: [tf_agents/utils/nest_utils.py:145-320](), [tf_agents/utils/nest_utils_test.py:389-650]()

## Tensor Normalization

The `tensor_normalizer.py` module provides classes for normalizing tensor values, which is important for stabilizing neural network inputs:

```mermaid
graph TD
    A["TensorNormalizer (Abstract Base Class)"] --> B["normalize()"]
    A --> C["update()"]
    
    A --> D["EMATensorNormalizer"]
    A --> E["StreamingTensorNormalizer"]
    
    D --> F["Exponential Moving Average"]
    E --> G["Full History Statistics"]
    
    H["Key Parameters:"] --> I["clip_value"]
    H --> J["center_mean"]
    H --> K["variance_epsilon"]
```

### How Normalizers Work

Tensor normalizers maintain statistics (mean and variance) about input tensors and use these statistics to normalize values:

```python
# Create a normalizer for observations
normalizer = tensor_normalizer.EMATensorNormalizer(
    tensor_spec=observation_spec,
    norm_update_rate=0.001  # Controls update speed
)

# Update statistics with new observations
normalizer.update(observations)

# Normalize observations before passing to network
normalized_obs = normalizer.normalize(
    observations,
    clip_value=5.0,  # Clips normalized values to [-5, 5]
    center_mean=True  # Subtract mean (set to False for positive-only values)
)
```

Sources: [tf_agents/utils/tensor_normalizer.py:46-206](), [tf_agents/utils/tensor_normalizer_test.py:78-146]()

### EMATensorNormalizer

The `EMATensorNormalizer` updates statistics using exponential moving averages, allowing for online updates that gradually adapt to changing data distributions:

```python
# Parameters that control behavior
norm_update_rate = 0.001  # Lower values make updates slower/more stable
```

Sources: [tf_agents/utils/tensor_normalizer.py:208-286](), [tf_agents/utils/tensor_normalizer_test.py:147-200]()

### StreamingTensorNormalizer

The `StreamingTensorNormalizer` tracks the full historical statistics of tensors:

```python
# Maintains accurate mean/variance over all data seen
normalizer = tensor_normalizer.StreamingTensorNormalizer(
    tensor_spec=observation_spec
)
```

Sources: [tf_agents/utils/tensor_normalizer.py:289-402](), [tf_agents/utils/tensor_normalizer_test.py:476-525]()

## NumPy Storage

The `numpy_storage.py` module provides utilities for checkpointing NumPy arrays:

```mermaid
graph TD
    A["NumpyState class"] --> B["Trackable container for NumPy arrays"]
    C["_NumpyWrapper class"] --> D["Wraps individual NumPy arrays"]
    
    B --> E["_lookup_dependency()"]
    B --> F["__getattribute__()"]
    B --> G["__setattr__()"]
    
    H["Checkpoint integration"] --> I["tf.train.Checkpoint"]
```

The `NumpyState` class is particularly useful for checkpointing replay buffers or other data structures that use NumPy arrays:

```python
# Create a container for NumPy arrays
numpy_container = numpy_storage.NumpyState()

# Assign arrays (automatically wrapped for checkpointing)
numpy_container.replay_data = np.zeros((10000, 84, 84, 4))
numpy_container.priorities = np.ones(10000)

# Use with tf.train.Checkpoint
checkpoint = tf.train.Checkpoint(
    numpy_data=numpy_container,
    policy=policy,
    # other objects...
)
```

Sources: [tf_agents/utils/numpy_storage.py:34-107](), [tf_agents/utils/numpy_storage_test.py:31-55]()

## Session Utilities

For TensorFlow 1.x compatibility, TF-Agents provides session management utilities in `session_utils.py`:

```mermaid
graph TD
    A["SessionUser class"] --> B["Base class for session-using objects"]
    
    B --> C["session property"]
    
    D["Usage patterns:"] --> E["With context managers"]
    D --> F["With explicit session setting"]
    D --> G["With default session"]
```

While TensorFlow 2.x uses eager execution by default, these utilities help with code that needs to operate in both modes:

```python
# Example of a class that can work with sessions
class MyAgent(session_utils.SessionUser):
    def train(self, observations):
        # Access session via self.session
        return self.session.run(self._train_op, feed_dict={
            self._observations: observations
        })
```

Sources: [tf_agents/utils/session_utils_test.py:26-105]()

## Integration with Other Components

The utilities described on this page are used throughout the TF-Agents library and provide the foundation for many higher-level features:

```mermaid
graph TD
    A["Utilities"] --> B["Agents"]
    A --> C["Networks"]
    A --> D["Replay Buffers"]
    A --> E["Environments"]
    A --> F["Policies"]
    
    B -- "soft_variables_update()" --> G["Target networks"]
    B -- "periodically()" --> H["Periodic operations"]
    C -- "nest utilities" --> I["Process nested observations"]
    D -- "NumpyState" --> J["Checkpoint replay data"]
    E -- "EMATensorNormalizer" --> K["Normalize observations"]
    F -- "Checkpointer" --> L["Save/load policies"]
```

The utilities described in this page serve as building blocks for many TF-Agents components. For instance:

1. The `soft_variables_update` function is used in DQN, DDPG, SAC, and other agents to update target networks
2. The `Periodically` class is used to execute operations like training, evaluation, and logging at specified intervals
3. Nest utilities are used throughout the codebase to handle nested tensor structures like observations and time steps
4. Tensor normalizers are used to stabilize inputs to neural networks
5. The `Checkpointer` class is used to save and restore agent state

Sources: [tf_agents/utils/common.py:16-45](), [tf_agents/networks/network.py:110-147](), [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:47-101]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/replay_buffers/replay_buffer.py](tf_agents/replay_buffers/replay_buffer.py)
- [tf_agents/replay_buffers/replay_buffer_test.py](tf_agents/replay_buffers/replay_buffer_test.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py](tf_agents/replay_buffers/tf_uniform_replay_buffer.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py](tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py)
- [tf_agents/utils/common.py](tf_agents/utils/common.py)
- [tf_agents/utils/common_test.py](tf_agents/utils/common_test.py)
- [tf_agents/utils/session_utils_test.py](tf_agents/utils/session_utils_test.py)

</details>



The common utilities module provides a collection of essential helper functions and classes used throughout the TF-Agents library. These utilities handle various aspects of TensorFlow operations, reinforcement learning calculations, and system management, serving as the foundational building blocks for higher-level TF-Agents components.

For utilities specifically designed for handling nested structures and tensor operations, see [Nest and Tensor Utilities](#7.2).

## Overview

The common utilities provide several categories of functionality:

1. **TensorFlow Operation Utilities** - Functions for managing TensorFlow function execution, variable creation, and variable updates
2. **Reinforcement Learning Math Utilities** - Helper functions for common RL calculations like discounted returns and probability distributions
3. **Control Flow Utilities** - Classes and functions for controlling operation execution patterns
4. **Checkpoint Management** - Tools for saving and loading model states
5. **Tensor Manipulation Utilities** - Functions for reshaping, scaling, and transforming tensors

```mermaid
flowchart TD
    subgraph "Common Utilities"
        TFFunc["TF Function Wrappers"]
        VarOps["Variable Operations"]
        RLMath["RL Math Functions"]
        CtrlFlow["Control Flow Utilities"]
        ChkPt["Checkpoint Management"]
        TensorOps["Tensor Operations"]
    end

    subgraph "TF-Agents Core"
        Agents
        Policies
        Environments
        ReplayBuffers
    end

    TFFunc --> Agents
    TFFunc --> Policies
    VarOps --> Agents
    VarOps --> Policies
    VarOps --> ReplayBuffers
    RLMath --> Agents
    RLMath --> Policies
    CtrlFlow --> Agents
    CtrlFlow --> ReplayBuffers
    ChkPt --> Agents
    ChkPt --> ReplayBuffers
    TensorOps --> Agents
    TensorOps --> Policies
    TensorOps --> Environments
```

Sources: [tf_agents/utils/common.py:16-53](), [tf_agents/utils/common.py:100-156](), [tf_agents/utils/common.py:548-593]()

## TensorFlow Function Wrappers

TF-Agents provides specialized wrappers around `tf.function` to ensure consistent behavior and optimal performance across different TensorFlow execution modes.

### function

The `function` wrapper enhances `tf.function` with TF-Agents-specific defaults:

```python
# Default usage
@common.function()
def my_function(x, y):
    # Function body
    return x + y
```

By default, it sets `autograph=False` and `reduce_retracing=True` to prevent unnecessary retracing and autograph conversion issues while maintaining performance.

Sources: [tf_agents/utils/common.py:128-150]()

### function_in_tf1

For TensorFlow 1.x compatibility, `function_in_tf1` provides similar functionality with additional checks for TF1 mode:

```python
# Usage in code that needs to run in both TF1 and TF2
@common.function_in_tf1()
def my_tf1_compatible_function(x, y):
    # Function body
    return x + y
```

This wrapper ensures resource variables are enabled in TF1 mode and handles the transition between eager and graph execution modes.

Sources: [tf_agents/utils/common.py:159-201]()

## Variable Management

### create_variable

Creates a TensorFlow variable with simplified configuration:

```python
# Create a counter variable
counter = common.create_variable('counter', initial_value=0, dtype=tf.int64)
```

This function handles both eager and graph modes consistently and supports various initialization patterns.

Sources: [tf_agents/utils/common.py:204-247]()

### soft_variables_update

Performs a soft/hard update of variables from source to target, a common operation in reinforcement learning algorithms like DDPG:

```mermaid
flowchart LR
    SourceNetwork["Source Network\nθ_source"] --> |"v_t = τ*v_s + (1-τ)*v_t"| TargetNetwork["Target Network\nθ_target"]
    
    style SourceNetwork fill:white,stroke:black
    style TargetNetwork fill:white,stroke:black
```

- When τ=1.0, performs a hard update (direct copy)
- When 0<τ<1.0, performs a soft update (weighted average)
- Special handling for non-trainable variables like batch normalization
- Works correctly with distributed strategies

Sources: [tf_agents/utils/common.py:250-346](), [tf_agents/utils/common_test.py:83-142]()

## Reinforcement Learning Math Utilities

### index_with_actions

Indexes into Q-values using specific actions, supporting multiple outer dimensions and multi-dimensional actions:

```python
# Extract Q-values for selected actions
q_values = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]  # Shape [batch_size, num_actions]
actions = [2, 1]  # Actions chosen for each batch element
selected_q_values = common.index_with_actions(q_values, actions)
# Result: [3.0, 5.0]
```

Sources: [tf_agents/utils/common.py:367-411](), [tf_agents/utils/common_test.py:164-227]()

### discounted_future_sum and compute_returns

Calculates discounted sums of future rewards, essential for computing returns in reinforcement learning:

```mermaid
flowchart LR
    subgraph "Reward Sequence"
        R0["r₀"] --> R1["r₁"] --> R2["r₂"] --> R3["r₃"]
    end
    
    subgraph "Returns Calculation"
        G0["G₀ = r₀ + γr₁ + γ²r₂ + γ³r₃"]
        G1["G₁ = r₁ + γr₂ + γ²r₃"]
        G2["G₂ = r₂ + γr₃"]
        G3["G₃ = r₃"]
    end
    
    R0 --> G0
    R1 --> G1
    R2 --> G2
    R3 --> G3
```

- `discounted_future_sum`: General purpose function for calculating future sums with a discount factor
- `discounted_future_sum_masked`: Handles episode boundaries by masking values
- `compute_returns`: Calculate full episodic returns

Sources: [tf_agents/utils/common.py:758-1024](), [tf_agents/utils/common_test.py:600-842]()

### log_probability and entropy

Calculate log probabilities and entropy of actions from probability distributions:

- Support for nested action spaces and batched operations
- Works with various distribution types including categorical distributions
- Handles outer ranks and batch dimensions correctly

Sources: [tf_agents/utils/common.py:682-755](), [tf_agents/utils/common_test.py:431-597]()

## Control Flow Utilities

### periodically

Executes an operation periodically every N steps:

```mermaid
sequenceDiagram
    participant Update as Update Loop
    participant Periodic as Periodically
    participant Target as Target Operation
    
    loop Every Step
        Update->>Periodic: Execute
        Periodic->>Periodic: Increment counter
        alt counter % period == 0
            Periodic->>Target: Execute target operation
        else
            Periodic->>Update: No-op
        end
    end
```

Implemented with two versions:
- `Periodically` class for graph mode execution
- `EagerPeriodically` for eager mode execution

This is commonly used for target network updates, logging, and checkpointing operations that don't need to happen every step.

Sources: [tf_agents/utils/common.py:414-546](), [tf_agents/utils/common_test.py:230-331]()

## Checkpoint Management

### Checkpointer

A utility class for saving and loading checkpoints of agent training state, policies, and replay buffers:

```mermaid
flowchart TD
    Agent["Agent"] --> |"State"| Checkpointer
    Policy["Policy"] --> |"State"| Checkpointer
    ReplayBuffer["Replay Buffer"] --> |"State"| Checkpointer
    
    Checkpointer --> |"save()"| SavedCP["Checkpoint File"]
    SavedCP --> |"initialize_or_restore()"| Checkpointer
```

Features:
- Handles initialization of new training or restoration from existing checkpoints
- Manages checkpoint directories and files
- Controls how many checkpoints to retain
- Works with any TensorFlow variables (agents, policies, replay buffers)

Sources: [tf_agents/utils/common.py:1045-1102]()

## Tensor Manipulation Utilities

### clip_to_spec and scale_to_spec

Utilities for restricting and scaling tensor values to fit within action spec bounds:

- `clip_to_spec`: Clips values to fit within a bounded tensor spec
- `scale_to_spec`: Scales values from [-1, 1] to the range specified by the tensor spec
- `spec_means_and_magnitudes`: Helper function to calculate means and magnitudes of spec ranges

These functions are particularly useful when converting from normalized neural network outputs to valid action values.

Sources: [tf_agents/utils/common.py:548-593](), [tf_agents/utils/common_test.py:333-377]()

### ornstein_uhlenbeck_process

Generates temporally correlated noise for exploration in continuous action spaces:

```mermaid
flowchart LR
    subgraph "OUProcess"
        State["Current State\nx_t"] --> |"x_t+1 = (1-θ)x_t + N(0,σ)"| NextState["Next State\nx_t+1"]
    end
    
    Parameters["Parameters:\nθ (damping)\nσ (stddev)"] --> OUProcess
```

The Ornstein-Uhlenbeck process produces noise with momentum, making it suitable for physical control tasks where actions should change smoothly.

Sources: [tf_agents/utils/common.py:594-679](), [tf_agents/utils/common_test.py:379-429]()

## Replay Buffer Integration

The common utilities are particularly important for TF-Agents' replay buffers, providing the following functionality:

```mermaid
flowchart TD
    PeriodicallyCls["Periodically Class"] --> |"Used for"| SampleOps["Buffer Sample Operations"]
    CheckpointerCls["Checkpointer Class"] --> |"Used for"| BufferSave["Buffer State Saving/Loading"]
    CreateVarFunc["create_variable Function"] --> |"Used in"| BufferCounters["Buffer Counters/Indices"]
    
    subgraph "TFUniformReplayBuffer"
        BufferCounters
        SampleOps
        BufferSave
    end
```

- Replay buffers use `create_variable` for managing internal state counters
- `Periodically` helps control when to sample from buffers
- `Checkpointer` provides a way to save and restore buffer states

Sources: [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:139-158](), [tf_agents/replay_buffers/replay_buffer.py:31-52]()

## Logging and Monitoring Utilities

### generate_tensor_summaries and summarize_tensor_dict

These utilities help create TensorBoard summaries for tracking tensor values during training:

- `generate_tensor_summaries`: Creates histogram, mean, min, max, and standard deviation summaries
- `summarize_tensor_dict`: Applies the above to a dictionary of tensors

```python
# Create summaries for agent variables
common.summarize_tensor_dict(
    {"q_values": q_values, "losses": losses},
    step=global_step
)
```

Sources: [tf_agents/utils/common.py:936-976]()

## Additional Helper Utilities

The common module contains several other utility functions to help with common tasks:

- `join_scope`: Joins TensorFlow variable scopes correctly handling empty scopes
- `get_episode_mask`: Creates a mask for episode termination steps
- `get_contiguous_sub_episodes`: Creates masks for sub-episodes with contiguous steps
- `initialize_uninitialized_variables`: Initialize pending variables in a session
- `replicate`: Replicates a tensor to match a given outer shape

Sources: [tf_agents/utils/common.py:349-366](), [tf_agents/utils/common.py:883-934](), [tf_agents/utils/common.py:1026-1044]()

## Integrating with TF-Agents Components

These utilities are consumed throughout the TF-Agents codebase to enable core functionality:

```mermaid
flowchart TD
    subgraph "Common Utilities"
        SoftUpdate["soft_variables_update"]
        Periodic["periodically"]
        ReturnCalc["compute_returns"]
        CheckpointMgr["Checkpointer"]
    end
    
    subgraph "Agents"
        SACAgent["SacAgent"]
        DQNAgent["DqnAgent"]
        PPOAgent["PpoAgent"]
    end
    
    subgraph "Infrastructure"
        TrainEval["Training Loops"]
        Buffer["Replay Buffers"]
    end
    
    SoftUpdate --> SACAgent
    SoftUpdate --> DQNAgent
    ReturnCalc --> PPOAgent
    Periodic --> TrainEval
    Periodic --> Buffer
    CheckpointMgr --> TrainEval
```

The utilities are foundational components that enable higher-level TF-Agents concepts to work correctly and efficiently in both eager and graph execution modes.

Sources: [tf_agents/utils/common.py:1-1230]()

---

# Page: Nest and Tensor Utilities

# Nest and Tensor Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/network.py](tf_agents/networks/network.py)
- [tf_agents/networks/network_test.py](tf_agents/networks/network_test.py)
- [tf_agents/utils/nest_utils.py](tf_agents/utils/nest_utils.py)
- [tf_agents/utils/nest_utils_test.py](tf_agents/utils/nest_utils_test.py)
- [tf_agents/utils/numpy_storage.py](tf_agents/utils/numpy_storage.py)
- [tf_agents/utils/numpy_storage_test.py](tf_agents/utils/numpy_storage_test.py)
- [tf_agents/utils/tensor_normalizer.py](tf_agents/utils/tensor_normalizer.py)
- [tf_agents/utils/tensor_normalizer_test.py](tf_agents/utils/tensor_normalizer_test.py)

</details>



## Purpose and Scope

This document describes the nest and tensor utilities in TF-Agents, which provide essential functionality for manipulating nested data structures and tensors throughout the reinforcement learning workflow. These utilities are fundamental building blocks that support the handling of complex data structures flowing between environments, agents, networks, and policies. The utilities primarily handle tasks such as structure validation, batching/unbatching, and tensor shape manipulation that are necessary when working with reinforcement learning data.

Sources: [tf_agents/utils/nest_utils.py:16-17]()

## Nested Structures in TF-Agents

In TensorFlow and TF-Agents, "nests" refer to hierarchically structured data composed of Python dictionaries, lists, tuples, and their combinations, with tensors or numpy arrays as leaf nodes. These nested structures are central to TF-Agents as they represent complex data like observations, actions, and other agent-related information.

The nest utilities in TF-Agents build upon TensorFlow's `tf.nest` module, extending it with additional functionality specific to reinforcement learning needs.

```mermaid
graph TD
    subgraph "Nested Structure Example"
        Root["Nested Structure"] --> Dict["Dictionary"]
        Root --> List["List"]
        Dict --> DictKey1["Key1: Tensor"]
        Dict --> DictKey2["Key2: Dictionary"]
        DictKey2 --> NestedKey1["NestedKey: Tensor"]
        List --> ListItem1["Item1: Tensor"]
        List --> ListItem2["Item2: Tuple"]
        ListItem2 --> TupleItem1["TupleItem1: Tensor"]
        ListItem2 --> TupleItem2["TupleItem2: Tensor"]
    end
```

The nest utilities provide functions for traversing, validating, transforming, and manipulating these nested structures which are essential when:

1. Comparing structure compatibility between data and specifications
2. Adding or removing batch dimensions for processing in networks
3. Flattening structures for vectorized operations
4. Restructuring data to match expected formats

Sources: [tf_agents/utils/nest_utils.py:18-36](), [tf_agents/utils/nest_utils.py:45-52]()

## Core Nest Utilities

### Structure Validation

Structure validation utilities ensure that nested data structures conform to expected formats, which is crucial for reliable data flow in TF-Agents.

```mermaid
flowchart TD
    subgraph "Structure Validation Flow"
        A["Input Structures"] --> B["assert_same_structure()"]
        B --> C{"Structures Match?"}
        C -->|"Yes"| D["Continue Processing"]
        C -->|"No"| E["Raise Error with Detailed Message"]
    end
```

Key validation functions include:

- `assert_same_structure`: An enhanced version of TensorFlow's assertion function that provides clearer error messages when structures don't match
- `prune_extra_keys`: Removes keys from a wider structure that don't appear in a narrower one, useful for preprocessing before comparisons
- `assert_tensors_matching_dtypes_and_shapes`: Verifies both structure and tensor properties match
- `assert_matching_dtypes_and_inner_shapes`: Checks that tensors match their corresponding specs

Example usage of `assert_same_structure`:

```python
# Ensure two data structures have matching layouts
nest_utils.assert_same_structure(
    observation, 
    observation_spec,
    message="Observation and spec structures do not match"
)
```

Sources: [tf_agents/utils/nest_utils.py:67-142](), [tf_agents/utils/nest_utils.py:321-384]()

### Mapping and Transformation

These utilities allow for efficient operations across nested structures:

- `fast_map_structure`: Optimized version of `tf.nest.map_structure` for better performance
- `fast_map_structure_flatten`: Maps a function over pre-flattened structures
- `flatten_with_joined_paths`: Flattens a structure while maintaining path information

```mermaid
flowchart TD
    subgraph "Nest Mapping Operations"
        A["Nested Structure"] --> B["Flatten Structure"]
        B --> C["Apply Function to Each Element"]
        C --> D["Pack Back to Original Structure"]
    end
```

Sources: [tf_agents/utils/nest_utils.py:156-183](), [tf_agents/utils/nest_utils.py:145-153]()

## Tensor Batching and Manipulation

### Batching Operations

Batching is a fundamental operation in deep learning for processing multiple examples simultaneously. The nest utilities provide functions to add or remove batch dimensions across all tensors in nested structures.

Key batching functions:

- `batch_nested_tensors`: Adds a batch dimension to tensors that don't already have one
- `unbatch_nested_tensors`: Removes the batch dimension from tensors
- `is_batched_nested_tensors`: Determines whether tensors already have batch dimensions

```mermaid
flowchart LR
    subgraph "Batching Operations"
        A["Unbatched\nNested Tensors"] --> B["batch_nested_tensors()"]
        B --> C["Batched\nNested Tensors"]
        C --> D["unbatch_nested_tensors()"]
        D --> A
    end
```

Example usage pattern:

```python
# Add batch dimension to match network input requirements
batched_observation = nest_utils.batch_nested_tensors(
    observation, observation_spec)

# Network processes the batched observation
network_output, network_state = network(batched_observation)

# Remove batch dimension for storing in replay buffer
unbatched_output = nest_utils.unbatch_nested_tensors(
    network_output, network_output_spec)
```

Sources: [tf_agents/utils/nest_utils.py:626-672](), [tf_agents/utils/nest_utils.py:713-741](), [tf_agents/utils/nest_utils.py:472-568]()

### Stacking and Unstacking

These operations combine multiple nested structures into a single batched structure or separate a batched structure into individual components:

- `stack_nested_tensors`: Stacks a list of nested structures along an axis
- `unstack_nested_tensors`: Unstacks a nested structure along the first dimension
- `split_nested_tensors`: Splits a batched nested structure into multiple parts

```mermaid
flowchart LR
    subgraph "Stack/Unstack Operations"
        A["[Nested Structure 1,\nNested Structure 2,\n...]"] --> |"stack_nested_tensors()"| B["Batched\nNested Structure"]
        B -->|"unstack_nested_tensors()"| A
    end
```

Sources: [tf_agents/utils/nest_utils.py:823-835](), [tf_agents/utils/nest_utils.py:794-820](), [tf_agents/utils/nest_utils.py:744-791]()

### Shape and Rank Utilities

These utilities help analyze and manipulate tensor dimensions:

- `get_outer_shape`: Determines the batch dimensions of a nested structure
- `get_outer_rank`: Determines the number of batch dimensions
- `flatten_multi_batched_nested_tensors`: Reshapes tensors to have a single batch dimension

Example of working with tensor shapes:

```python
# Check if tensors have batch dimensions
is_batched = nest_utils.is_batched_nested_tensors(
    observation, observation_spec)

# Get batch dimensions
batch_dims = nest_utils.get_outer_shape(observation, observation_spec)
```

Sources: [tf_agents/utils/nest_utils.py:886-915](), [tf_agents/utils/nest_utils.py:918-1009](), [tf_agents/utils/nest_utils.py:838-883]()

## Integration with TF-Agents Components

The nest and tensor utilities serve as essential infrastructure throughout TF-Agents, facilitating data flow between components.

```mermaid
flowchart TD
    subgraph "NestUtils Role in TF-Agents"
        Env["Environment"] -->|"TimeStep\n(observation, reward, etc.)"| NestUtils1["nest_utils.batch_nested_tensors()"]
        NestUtils1 --> Agent["Agent/Network Processing"]
        Agent -->|"Action/Prediction"| NestUtils2["nest_utils.unbatch_nested_tensors()"]
        NestUtils2 --> Env
        
        Experience["Experience Data"] --> NestUtils3["nest_utils.flatten_multi_batched_nested_tensors()"]
        NestUtils3 --> ReplayBuffer["Replay Buffer"]
        ReplayBuffer -->|"Training Batch"| Agent
    end
```

Key integration points:

1. **Networks**: In `Network.__call__`, nest utilities validate input and state tensors against their specs and ensure proper tensor shapes.

2. **Policies**: When selecting actions, policies use nest utilities to batch observations and unbatch the resulting actions.

3. **Drivers**: When collecting experience, drivers use nest utilities to transform data between environments and agents.

4. **Replay Buffers**: For storing and sampling experience, replay buffers rely on utilities to manipulate batch dimensions.

Sources: [tf_agents/networks/network.py:397-450](), [tf_agents/networks/network.py:185-252]()

## Common Usage Patterns

### Structure Compatibility Checking

```python
# Check if tensors match their specifications
nest_utils.assert_matching_dtypes_and_inner_shapes(
    tensors,
    specs,
    caller=self,
    tensors_name="inputs",
    specs_name="input_tensor_spec",
)
```

### Batching for Network Processing

```python
# Add batch dimension to tensor for network processing
batched_tensor = nest_utils.batch_nested_tensors(tensor, spec)

# Run through network
output, state = network(batched_tensor)

# Remove batch dimension
unbatched_output = nest_utils.unbatch_nested_tensors(output, output_spec)
```

### Working with Multiple Batch Dimensions

```python
# When dealing with time-stacked batches (e.g., sequences of observations)
# Convert [batch_size, time_steps, ...] to [batch_size * time_steps, ...]
flat_tensors, batch_dims = nest_utils.flatten_multi_batched_nested_tensors(
    tensors, specs)
```

### Python Batch Operations

For numpy arrays (non-tensor data), similar operations are available:

```python
# Batch and unbatch numpy arrays
batched_array = nest_utils.batch_nested_array(nested_array)
unbatched_array = nest_utils.unbatch_nested_array(nested_array)

# Split batch of arrays into individual items
items = nest_utils.unstack_nested_arrays(nested_array)
```

Sources: [tf_agents/utils/nest_utils.py:1012-1074]()

## Special Features

### Tensor Normalization

The tensor normalization utilities provide mechanisms to standardize tensor values, which is crucial for stable learning in reinforcement learning:

- `EMATensorNormalizer`: Uses exponential moving average to track and normalize tensor statistics
- `StreamingTensorNormalizer`: Tracks the full history of tensor values for normalization

```mermaid
flowchart LR
    subgraph "Tensor Normalization"
        A["Raw Observation"] --> B["TensorNormalizer.update()"]
        A --> C["TensorNormalizer.normalize()"]
        C --> D["Normalized Observation"]
        B --> |"Updates statistics"| E["Mean/Variance Estimates"]
        E --> C
    end
```

These normalizers help manage numerical stability when dealing with observations and rewards of varying scales.

Sources: [tf_agents/utils/tensor_normalizer.py:46-205](), [tf_agents/utils/tensor_normalizer.py:208-286](), [tf_agents/utils/tensor_normalizer.py:288-394]()

---

# Page: Reverb Integration

# Reverb Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/mask_splitter_network.py](tf_agents/networks/mask_splitter_network.py)
- [tf_agents/networks/mask_splitter_network_test.py](tf_agents/networks/mask_splitter_network_test.py)
- [tf_agents/replay_buffers/reverb_replay_buffer.py](tf_agents/replay_buffers/reverb_replay_buffer.py)
- [tf_agents/replay_buffers/reverb_replay_buffer_test.py](tf_agents/replay_buffers/reverb_replay_buffer_test.py)
- [tf_agents/replay_buffers/reverb_utils.py](tf_agents/replay_buffers/reverb_utils.py)
- [tf_agents/replay_buffers/reverb_utils_test.py](tf_agents/replay_buffers/reverb_utils_test.py)
- [tf_agents/train/utils/replay_buffer_utils.py](tf_agents/train/utils/replay_buffer_utils.py)
- [tf_agents/train/utils/test_utils.py](tf_agents/train/utils/test_utils.py)

</details>



This document explains how TF-Agents integrates with Reverb, a client-server experience replay system used for storing and sampling trajectories in reinforcement learning. Reverb serves as an efficient alternative to TF-Agents' standard replay buffers, providing features like flexible sampling strategies, distributed training support, and efficient sequential data handling.

## Introduction to Reverb

Reverb is a data storage and retrieval system designed specifically for reinforcement learning tasks, with a client-server architecture that separates data collection from training. In TF-Agents, Reverb serves as a backend for replay buffers, allowing agents to store, sample, and learn from past experiences.

**Key advantages of Reverb:**
- Client-server architecture that decouples data collection from training
- Various sampling strategies (uniform, prioritized, FIFO)
- Support for distributed training
- Efficient storage and retrieval of sequential data

Sources: [tf_agents/replay_buffers/reverb_replay_buffer.py:16-40]()

## Reverb Architecture in TF-Agents

The following diagram illustrates the major components in the Reverb integration with TF-Agents:

```mermaid
graph TD
    PyDriver["PyDriver"] --> ReverbObserver["ReverbObservers\n(ReverbAddEpisodeObserver,\nReverbAddTrajectoryObserver)"]
    ReverbObserver --> ReverbClient["reverb.Client"]
    ReverbClient --> ReverbServer["reverb.Server"]
    ReverbServer --> ReverbTable["reverb.Table"]
    TFAgent["TFAgent\n(DQN, SAC, etc.)"] --> ReverbReplayBuffer["ReverbReplayBuffer"]
    ReverbReplayBuffer --> Dataset["tf.data.Dataset"]
    ReverbReplayBuffer --> ReverbClient
```

The system follows a typical reinforcement learning data flow pattern:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Driver as "PyDriver"
    participant Observer as "ReverbObserver"
    participant Server as "Reverb Server"
    participant Buffer as "ReverbReplayBuffer"
    participant Agent as "TFAgent"
    
    Env->>Driver: time_step
    Driver->>Env: action
    Driver->>Observer: trajectory
    Observer->>Server: append(trajectory)
    Observer->>Server: create_item(table_name, trajectory, priority)
    Agent->>Buffer: as_dataset(batch_size, num_steps)
    Buffer->>Server: Sample from table
    Server->>Buffer: batch of trajectories
    Buffer->>Agent: experience batch for training
```

Sources: 
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-157]()
- [tf_agents/replay_buffers/reverb_utils.py:16-33]()

## ReverbReplayBuffer

The `ReverbReplayBuffer` class is the main interface for agents to interact with Reverb. It implements the TF-Agents `ReplayBuffer` interface by connecting to a Reverb server, either remote or local.

### Key Characteristics

- Unlike standard replay buffers, `ReverbReplayBuffer` does not store data directly
- Does not support `add_batch` or `get_next` methods; data is added through observers
- Provides data through its `as_dataset` method, returning a tf.data.Dataset
- Can connect to either a local or remote Reverb server

### Configuration Options

| Parameter | Description |
|-----------|-------------|
| `data_spec` | Spec for the data stored in the buffer |
| `table_name` | Name of the table that will be sampled |
| `sequence_length` | Number of timesteps that each sample consists of |
| `server_address` | Address of the remote Reverb server |
| `local_server` | Instance of a local `reverb.Server` |
| `dataset_buffer_size` | Prefetch buffer size for the Reverb Dataset |
| `rate_limiter_timeout_ms` | Timeout when waiting on the rate limiter |

### Using ReverbReplayBuffer

```python
# Create a ReverbReplayBuffer with a local server
replay_buffer = ReverbReplayBuffer(
    data_spec=agent.collect_data_spec,
    table_name='uniform_table',
    sequence_length=2,
    local_server=reverb_server
)

# Sample from the buffer as a dataset
dataset = replay_buffer.as_dataset(
    sample_batch_size=32,
    num_steps=2,
    num_parallel_calls=4
)
```

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer.py:37-157]()
- [tf_agents/replay_buffers/reverb_replay_buffer.py:208-325]()

## Reverb Observers

Observers are responsible for collecting trajectories from agent-environment interactions and writing them to Reverb. TF-Agents provides several observer implementations for different use cases.

### Types of Observers

#### 1. ReverbAddEpisodeObserver

This observer collects and writes entire episodes to Reverb.

```python
observer = ReverbAddEpisodeObserver(
    py_client,
    table_name='uniform_table',
    max_sequence_length=1000,
    priority=1.0
)
```

Key features:
- Caches steps until the end of an episode
- Writes the complete episode as a single item to Reverb
- Suitable for algorithms that operate on full episodes
- Supports episodes of variable length

#### 2. ReverbAddTrajectoryObserver

This observer collects fixed-length trajectories and writes them to Reverb.

```python
observer = ReverbAddTrajectoryObserver(
    py_client,
    table_name='uniform_table',
    sequence_length=2,
    stride_length=1,
    priority=1.0
)
```

Key features:
- Writes fixed-length sequences to Reverb
- Supports a stride length parameter for overlapping sequences
- Optionally pads sequences at the end of episodes
- Suitable for algorithms that work with fixed-length segments

#### 3. ReverbTrajectorySequenceObserver

This observer extends `ReverbAddTrajectoryObserver` but handles boundary steps differently.

```python
observer = ReverbTrajectorySequenceObserver(
    py_client,
    table_name='uniform_table',
    sequence_length=2,
    stride_length=1,
    priority=1.0
)
```

Key features:
- Similar to `ReverbAddTrajectoryObserver` but does not cut sequences when a boundary trajectory is seen
- Allows sequences to be sampled with boundaries anywhere in the sequence
- Useful for creating training experiences that can encompass any subsequence of observed trajectories

Sources:
- [tf_agents/replay_buffers/reverb_utils.py:34-119]() (ReverbAddEpisodeObserver)
- [tf_agents/replay_buffers/reverb_utils.py:270-495]() (ReverbAddTrajectoryObserver)
- [tf_agents/replay_buffers/reverb_utils.py:509-541]() (ReverbTrajectorySequenceObserver)

## Utility Functions

TF-Agents provides utility functions to simplify the creation of Reverb components.

### get_reverb_buffer

Creates a `ReverbReplayBuffer` with either a local or remote Reverb server.

```python
replay_buffer = get_reverb_buffer(
    data_spec=agent.collect_data_spec,
    sequence_length=2,
    table_name='uniform_table',
    replay_capacity=1000
)
```

The function creates a local Reverb server with a uniform sampling table if no server address is provided.

### get_reverb_buffer_and_observer

Creates both a `ReverbReplayBuffer` and a `ReverbAddTrajectoryObserver`.

```python
replay_buffer, observer = get_reverb_buffer_and_observer(
    data_spec=agent.collect_data_spec,
    sequence_length=2,
    table_name='uniform_table',
    replay_capacity=1000
)
```

This function simplifies the setup process by creating both components in a single call.

Sources:
- [tf_agents/train/utils/replay_buffer_utils.py:56-123]() (get_reverb_buffer)
- [tf_agents/train/utils/replay_buffer_utils.py:126-189]() (get_reverb_buffer_and_observer)

## Complete Usage Example

Here's an example of how to set up and use Reverb in a TF-Agents workflow:

```python
# Create the Reverb server
table = reverb.Table(
    name='uniform_table',
    sampler=reverb.selectors.Uniform(),
    remover=reverb.selectors.Fifo(),
    max_size=10000,
    rate_limiter=reverb.rate_limiters.MinSize(1)
)
server = reverb.Server([table])

# Create the replay buffer
replay_buffer = ReverbReplayBuffer(
    data_spec=agent.collect_data_spec,
    table_name='uniform_table',
    sequence_length=2,
    local_server=server
)

# Create the observer
observer = ReverbAddTrajectoryObserver(
    replay_buffer.py_client,
    table_name='uniform_table',
    sequence_length=2
)

# Create the driver
driver = PyDriver(
    env,
    collect_policy,
    [observer],
    max_steps=collect_steps_per_iteration
)

# Collect experience
time_step = env.reset()
driver.run(time_step)

# Sample from the buffer for training
dataset = replay_buffer.as_dataset(
    sample_batch_size=batch_size,
    num_steps=2
)
iterator = iter(dataset)

# Train the agent
for _ in range(num_iterations):
    experience, info = next(iterator)
    train_loss = agent.train(experience)
```

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer_test.py:98-121]()
- [tf_agents/replay_buffers/reverb_utils_test.py:532-546]()

## Reverb Table Types and Configurations

Reverb supports several table types for different sampling strategies. Here are the main ones used in TF-Agents:

### Queue Table

```python
table = reverb.Table.queue('queue_table', max_size=1000)
```

- FIFO (First-In-First-Out) sampling behavior
- Items are sampled in the exact order they were inserted
- Useful for on-policy algorithms or deterministic sampling

### Uniform Table

```python
table = reverb.Table(
    'uniform_table',
    sampler=reverb.selectors.Uniform(),
    remover=reverb.selectors.Fifo(),
    max_size=1000,
    rate_limiter=reverb.rate_limiters.MinSize(1)
)
```

- Items are sampled with equal probability
- Standard choice for off-policy algorithms like DQN
- Simple and effective for most use cases

### Prioritized Table

```python
table = reverb.Table(
    'prioritized_table',
    sampler=reverb.selectors.Prioritized(1.0),
    remover=reverb.selectors.Fifo(),
    max_size=1000,
    rate_limiter=reverb.rate_limiters.MinSize(1)
)
```

- Items are sampled according to their priority values
- Higher priority items are sampled more frequently
- Useful for algorithms like prioritized experience replay

Sources:
- [tf_agents/replay_buffers/reverb_utils_test.py:43-112]()
- [tf_agents/replay_buffers/reverb_utils_test.py:156-195]()

## Best Practices

1. **Choose the right observer**
   - Use `ReverbAddEpisodeObserver` for algorithms that process full episodes
   - Use `ReverbAddTrajectoryObserver` for algorithms like DQN that work with fixed-length segments
   - Use `ReverbTrajectorySequenceObserver` when you need sequences that may include boundary steps

2. **Configure sequence_length properly**
   - For Q-learning algorithms like DQN, typically use sequence_length=2 (state and next state)
   - For algorithms like PPO or SAC with longer dependencies, use longer sequences
   - When using `num_steps` with `as_dataset`, ensure it's compatible with your `sequence_length`

3. **Handle rate limiting appropriately**
   - Use `rate_limiter_timeout_ms` to control how long to wait for samples
   - Set appropriate `rate_limiters` when creating tables to manage insertion vs. sampling rate

4. **Manage memory efficiently**
   - Set appropriate `max_size` for tables based on your available memory
   - Consider using `max_times_sampled` to limit how many times an item can be sampled

5. **Distributed setup considerations**
   - Use a remote server address for distributed setups
   - Consider using multiple observers writing to the same server in parallel
   - Be cautious with sampling rates in distributed settings

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer.py:50-122]()
- [tf_agents/replay_buffers/reverb_utils.py:58-116]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Empty buffer warnings | Ensure your observers are properly collecting data and check rate limiter settings |
| Sampling timeouts | Increase the `rate_limiter_timeout_ms` parameter |
| Out of memory errors | Reduce table `max_size` or decrease `sequence_length` |
| Slow sampling performance | Increase `num_workers_per_iterator` and `max_samples_per_stream` |
| Data loss at episode boundaries | Use `pad_end_of_episodes=True` with `ReverbAddTrajectoryObserver` |

Sources:
- [tf_agents/replay_buffers/reverb_replay_buffer.py:441-457]()
- [tf_agents/replay_buffers/reverb_utils.py:161-185]()

---

# Page: Build System and Contributing

# Build System and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



This document explains the build system for TF-Agents, how to set up a development environment, testing practices, and how to make contributions to the project. It covers the technical aspects of working with the codebase rather than using the library as an end user. For general installation information for users, see [Overview](#1).

## Table of Contents
- [Build System Overview](#build-system-overview)
- [Building and Installing from Source](#building-and-installing-from-source)
- [Testing Framework](#testing-framework)
- [Release Process](#release-process)
- [Contributing Guidelines](#contributing-guidelines)

## Build System Overview

TF-Agents uses a Python-based build system centered around `setuptools` for packaging and distribution. The project supports both stable releases and nightly builds, with configurable dependencies to support different versions of TensorFlow and related libraries.

```mermaid
flowchart TD
    subgraph "Build System Components"
        setup["setup.py
        Main build configuration"]
        pip_pkg["pip_pkg.sh
        Wheel package builder"]
        version["version.py
        Version definitions"]
        tests_release["tests_release.sh
        Release testing"]
    end
    
    setup --> pip_pkg
    version --> setup
    setup --> tests_release
    
    subgraph "Package Types"
        stable["tf-agents
        Stable Release"]
        nightly["tf-agents-nightly
        Development Build"]
    end
    
    setup --> stable
    setup --> nightly
    
    subgraph "Dependencies"
        tf["TensorFlow"]
        tfp["TensorFlow Probability"]
        reverb["Reverb"]
        rlds["RLDS"]
        tf_keras["TF-Keras"]
        other["Other Dependencies
        (numpy, absl-py, etc.)"]
    end
    
    stable --> tf
    stable --> tfp
    stable --> reverb
    stable --> rlds
    stable --> tf_keras
    stable --> other
    
    nightly --> tf
    nightly --> tfp
    nightly --> reverb
    nightly --> rlds
    nightly --> tf_keras
    nightly --> other
```

Sources: [setup.py:16-396](), [pip_pkg.sh:1-52](), [tf_agents/version.py:16-39]()

## Building and Installing from Source

### Prerequisites

Before building TF-Agents from source, you need to have Python (3.8 or newer), pip, and git installed. TF-Agents supports Python 3.9, 3.10, and 3.11.

### Development Installation

To install TF-Agents for development:

1. Clone the repository:
```shell
git clone https://github.com/tensorflow/agents.git
cd agents
```

2. Install in development mode with test dependencies:
```shell
pip install -e .[tests]
```

3. Install TensorFlow separately (for flexibility with versions):
```shell
pip install --user tf-nightly  # For development with latest TensorFlow
# OR
pip install --user tensorflow  # For a stable TensorFlow version
```

4. Set the environment variable to use keras-2 (tf-keras):
```shell
export TF_USE_LEGACY_KERAS=1
```

```mermaid
flowchart LR
    subgraph "Development Installation Process"
        direction TB
        clone["Clone Repository"]
        dev_install["Install in Dev Mode
        pip install -e .[tests]"]
        tf_install["Install TensorFlow"]
        env_var["Set TF_USE_LEGACY_KERAS=1"]
    end
    
    clone --> dev_install --> tf_install --> env_var
    
    subgraph "Build Artifacts"
        dev_env["Development Environment"]
    end
    
    env_var --> dev_env
```

Sources: [README.md:162-167](), [setup.py:275-331]()

### Building a Wheel Package

To build a wheel package for distribution:

1. Set the Python version to use for building:
```shell
export PYTHON_VERSION=python3.9  # Or your preferred Python version
```

2. Run the pip package script:
```shell
./pip_pkg.sh /path/to/output/directory
```

3. For a release build, add the `--release` flag:
```shell
./pip_pkg.sh /path/to/output/directory --release
```

The script will create a wheel file in the specified directory, which can then be installed with pip.

Sources: [pip_pkg.sh:1-52](), [setup.py:275-331]()

## Testing Framework

TF-Agents has a comprehensive testing framework that includes unit tests, integration tests, and tests for Colab notebooks. The testing system is integrated with the build system through custom test commands in `setup.py`.

### Running Tests

To run the tests:

```shell
python setup.py test
```

For release testing:

```shell
python setup.py test --release
```

### Test Architecture

```mermaid
flowchart TD
    subgraph "Test Command Flow"
        setup_test["setup.py test"]
        test_loader["TestLoader
        Discovers and filters tests"]
        main_tests["Main grouped tests"]
        individual_tests["Individual tests
        from test_individually.txt"]
        broken_tests["Broken tests
        from broken_tests.txt"]
    end
    
    setup_test --> test_loader
    test_loader --> main_tests
    test_loader --"Exclude"--> individual_tests
    test_loader --"Exclude"--> broken_tests
    
    subgraph "Test Execution"
        main_suite["Run main test suite"]
        run_individual["Run individual tests
        as separate processes"]
        report["Generate test report"]
    end
    
    main_tests --> main_suite
    individual_tests --> run_individual
    main_suite --> report
    run_individual --> report
    
    subgraph "Optional Tests"
        colab_tests["Colab notebook tests"]
    end
    
    setup_test --"If --test_colabs=true"--> colab_tests
```

The testing system separates tests into three categories:
1. Main grouped tests - Run together in a single process
2. Individual tests - Tests that must be run in separate processes (listed in `test_individually.txt`)
3. Broken tests - Tests that are temporarily disabled (listed in the file specified by `--broken_tests`)

Sources: [setup.py:68-166](), [tests_release.sh:151-250]()

### Test Configuration

Tests can be configured with various flags to control dependencies and test execution:

- `--broken_tests`: Specify a file listing tests to exclude
- `--tf_version`, `--reverb_version`, etc.: Override specific dependency versions
- `--release`: Run tests for a stable release build

Sources: [setup.py:89-161](), [tests_release.sh:11-116]()

## Release Process

TF-Agents follows a versioning scheme based on Semantic Versioning, with support for both stable releases and development (nightly) builds.

### Version Numbering

Version numbers follow the format `MAJOR.MINOR.PATCH[SUFFIX]`, where:
- `MAJOR`: Major version, currently 0 (pre-1.0 release)
- `MINOR`: Minor version, incremented for new features
- `PATCH`: Patch version, incremented for bug fixes
- `SUFFIX`: Either empty for stable releases or `dev` for development builds

```mermaid
flowchart TD
    subgraph "Versioning System"
        version_def["version.py
        Defines version components"]
        
        subgraph "Version Types"
            dev["Development Version
            e.g., 0.20.0.dev20230215"]
            rel["Release Version
            e.g., 0.20.0"]
        end
        
        version_def --> dev
        version_def --> rel
    end
    
    subgraph "Release Pipeline"
        release_branch["Create Release Branch"]
        update_version["Update Version Numbers"]
        build_pkg["Build Release Package"]
        test_pkg["Test Package"]
        publish["Publish to PyPI"]
    end
    
    release_branch --> update_version --> build_pkg --> test_pkg --> publish
```

Sources: [tf_agents/version.py:16-39](), [setup.py:261-273]()

### Release Types

TF-Agents provides two types of releases:

1. **Stable Releases**: Published as `tf-agents` on PyPI
   - Tagged with version numbers like `v0.19.0`
   - Compatible with specific versions of TensorFlow and dependencies
   - Built with `--release` flag

2. **Nightly Builds**: Published as `tf-agents-nightly` on PyPI
   - Include the latest features and fixes
   - Built from the master branch
   - Have version numbers with date stamps (e.g., `0.20.0.dev20230215`)

Each release is tested against specific versions of TensorFlow, TF-Probability, Reverb, and other dependencies. The compatibility matrix is documented in the [README.md](README.md:184-214).

Sources: [README.md:177-214](), [setup.py:261-273](), [tests_release.sh:197-218]()

### Building and Testing Releases

The `tests_release.sh` script is used to build and test releases:

```shell
# For nightly releases:
./tests_release.sh

# For stable releases:
./tests_release.sh --type stable
```

This script:
1. Creates a virtual environment
2. Installs dependencies
3. Runs tests
4. Builds a wheel package
5. Optionally tests Colab notebooks

Sources: [tests_release.sh:1-262]()

## Contributing Guidelines

TF-Agents welcomes contributions from the community. The contribution process follows standard GitHub workflows with pull requests.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Contribution Process"
        fork["Fork Repository"]
        clone["Clone Fork"]
        branch["Create Branch"]
        changes["Make Changes"]
        test["Run Tests"]
        pr["Create Pull Request"]
        review["Address Reviews"]
        merge["Merge"]
    end
    
    fork --> clone --> branch --> changes --> test --> pr --> review --> merge
```

### Contribution Best Practices

1. **Code Style**: Follow the TensorFlow style guide.
2. **Testing**: Add tests for new features and ensure existing tests pass.
3. **Documentation**: Document new features and update existing documentation as needed.
4. **Commit Messages**: Write clear commit messages describing your changes.
5. **Pull Requests**: Create focused pull requests that address specific issues.

### Testing Your Changes

Before submitting a pull request, ensure that your changes pass all tests:

```shell
python setup.py test
```

For comprehensive testing, you can use the release test script:

```shell
./tests_release.sh
```

Sources: [README.md:168-176](), [CONTRIBUTING.md]() (referenced in [README.md:172-173]())

## Dependency Management

TF-Agents has several dependencies, with special handling for key components like TensorFlow, TensorFlow Probability, and Reverb.

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        tf["TensorFlow"]
        tfp["TensorFlow Probability"]
        reverb["Reverb"]
        tf_keras["TF-Keras"]
        rlds["RLDS"]
    end
    
    subgraph "Other Dependencies"
        absl["absl-py"]
        numpy["numpy"]
        gym["gym"]
        gymnasium["gymnasium"]
        cloudpickle["cloudpickle"]
        gin["gin-config"]
        six["six"]
        protobuf["protobuf"]
        wrapt["wrapt"]
        typing_ext["typing-extensions"]
    end
    
    subgraph "Test Dependencies"
        mock["mock"]
        opencv["opencv-python"]
        pybullet["pybullet"]
        scipy["scipy"]
    end
    
    tf --> tf_agents
    tfp --> tf_agents
    reverb --> tf_agents
    tf_keras --> tf_agents
    rlds --> tf_agents
    
    absl --> tf_agents
    numpy --> tf_agents
    gym --> tf_agents
    gymnasium --> tf_agents
    cloudpickle --> tf_agents
    gin --> tf_agents
    six --> tf_agents
    protobuf --> tf_agents
    wrapt --> tf_agents
    typing_ext --> tf_agents
    
    mock --> test_env
    opencv --> test_env
    pybullet --> test_env
    scipy --> test_env
    
    test_env --> tf_agents
```

Dependencies are managed in `setup.py` with specific version requirements. For development flexibility, TensorFlow and some other key dependencies can be installed separately from TF-Agents.

Sources: [setup.py:176-232](), [README.md:89-167]()

### Dependency Version Overrides

The build system allows overriding default dependency versions with flags:

- `--tf-version`: Override TensorFlow version
- `--reverb-version`: Override Reverb version
- `--tfp-version`: Override TensorFlow Probability version
- `--rlds-version`: Override RLDS version
- `--tf-keras-version`: Override TF-Keras version

These flags can be passed to `setup.py` or the release test script.

Sources: [setup.py:342-383](), [tests_release.sh:30-102]()

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



This document explains how to build TF-Agents from source and install it in various configurations. For information about the architecture and components of TF-Agents, see [Core Concepts](#2).

## Overview

TF-Agents provides multiple installation methods to accommodate different user needs. You can install:
- Pre-built stable releases from PyPI
- Nightly builds with the latest features
- Custom builds from source with specific dependencies

TF-Agents supports Python 3.8+ (with Python 3.11 requiring pygame 2.1.3+) and is primarily designed to work on Linux systems when using Reverb, which is a common use case.

## Installation Options

```mermaid
flowchart TB
    subgraph "Installation Methods"
        A["PyPI Stable Release"] --> D["tf-agents"]
        B["PyPI Nightly Build"] --> E["tf-agents-nightly"]
        C["GitHub Source"] --> F["Custom Build"]
    end
    
    subgraph "Optional Components"
        G["Reverb"] --- D
        G --- E
        G --- F
        H["TensorFlow"] --- D
        H --- E
        H --- F
        I["TensorFlow Probability"] --- D
        I --- E
        I --- F
        J["RLDS"] --- D
        J --- E
        J --- F
    end
```

Sources: [README.md:89-167](), [setup.py:176-258]()

### Installing Stable Release

The stable release provides the most reliable experience and is recommended for most users.

```shell
# Install with Reverb support (common for replay buffers)
pip install --user tf-agents[reverb]

# To get matching examples and tutorials
export TF_USE_LEGACY_KERAS=1
git clone https://github.com/tensorflow/agents.git
cd agents
git checkout v0.19.0  # Or latest stable version
```

To customize dependency versions (at your own risk):

```shell
pip install --user tensorflow
pip install --user tf-keras
pip install --user dm-reverb
pip install --user tf-agents
```

Sources: [README.md:102-117](), [README.md:118-128]()

### Installing Nightly Build

Nightly builds include the latest features but may be less stable.

```shell
# Use keras-2
export TF_USE_LEGACY_KERAS=1

# Install with forced reinstall to ensure compatibility
pip install --user --force-reinstall tf-nightly
pip install --user --force-reinstall tf-keras-nightly
pip install --user --force-reinstall tfp-nightly
pip install --user --force-reinstall dm-reverb-nightly

# Install tf-agents-nightly
pip install --user --upgrade tf-agents-nightly
```

Sources: [README.md:138-159]()

### Installing from GitHub Source

For development or customization, you can install directly from the source:

```shell
# Clone the repository
git clone https://github.com/tensorflow/agents.git
cd agents

# Install dependencies and TF-Agents in development mode
pip install -e .[tests]

# Install TensorFlow separately
pip install --user tf-nightly  # Or the version you need
```

Sources: [README.md:161-166]()

## Dependencies and Compatibility

TF-Agents depends on several packages with specific version requirements. The core dependencies are managed in the `setup.py` file.

### Core Dependencies

| Package | Version Requirement | Notes |
|---------|---------------------|-------|
| absl-py | >= 2.0.0 | Command line flags and logging |
| cloudpickle | >= 3.0.0 | Object serialization |
| gin-config | >= 0.5.0 | Configuration framework |
| gym | >= 0.17.0, <= 0.23.1 | OpenAI Gym environments |
| gymnasium | >= 0.29.0 | Modern Gym replacement |
| numpy | >= 1.26.2 | Numerical computation |
| pillow | >= 10.1.0 | Image processing |
| protobuf | >= 3.11.3, <= 4.23.4 | Protocol buffers |
| typing-extensions | == 4.5.0 | Type hints |
| pygame | == 2.5.2 | Used by gym environments |
| tf-keras | varies by release | Keras implementation |

Sources: [setup.py:176-208]()

### Optional Dependencies

The optional Reverb package enables advanced replay buffer functionality:

```mermaid
flowchart LR
    A["TF-Agents"] --> B["Core Features"]
    A --> C["Optional: Reverb"]
    C --> D["ReverbReplayBuffer"]
    C --> E["ReverbAddTrajectoryObserver"]
    C --> F["ReverbAddEpisodeObserver"]
    
    G["pip install tf-agents[reverb]"] --> A
    H["Manual Install"] --> I["Install Dependencies"]
    I --> J["Install Core Package"]
```

Sources: [setup.py:234-258](), [README.md:96-99]()

### Version Compatibility Matrix

TF-Agents releases are designed to work with specific versions of TensorFlow and Reverb:

| TF-Agents | TensorFlow | Reverb | Python Support |
|-----------|------------|--------|---------------|
| 0.19.0 | 2.15.0 | 0.14.0 | 3.9, 3.10, 3.11 |
| 0.18.0 | 2.14.0 | 0.13.0 | 3.9, 3.10, 3.11 |
| 0.17.0 | 2.13.0 | 0.12.0 | 3.8, 3.9, 3.10, 3.11 |
| 0.16.0 | 2.12.0 | 0.11.0 | 3.8, 3.9, 3.10, 3.11 |
| 0.15.0 | 2.11.0 | 0.10.0 | 3.7, 3.8, 3.9, 3.10 |
| Nightly | tf-nightly | dm-reverb-nightly | 3.9, 3.10, 3.11 |

Sources: [README.md:180-214](), [setup.py:314-322]()

## Building from Source

Building TF-Agents from source allows you to use the latest code, make modifications, or use custom dependency versions.

### Build Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Build Options"]
    C --> D["Run setup.py"]
    D --> E["Build Wheel Package"]
    E --> F["Install Wheel"]
    
    G["setup.py"] --> D
    H["pip_pkg.sh"] --> E
    I["version.py"] --> D
```

Sources: [setup.py:276-331](), [pip_pkg.sh:1-52]()

### Step-by-Step Build Instructions

1. **Clone the repository**:
   ```shell
   git clone https://github.com/tensorflow/agents.git
   cd agents
   ```

2. **Install build dependencies**:
   ```shell
   pip install --upgrade setuptools wheel
   ```

3. **Choose build configuration**:
   - For a release build:
     ```shell
     python setup.py bdist_wheel --release
     ```
   - For a development build:
     ```shell
     python setup.py bdist_wheel
     ```
   - With custom dependency versions:
     ```shell
     python setup.py bdist_wheel --tf-version="tensorflow>=2.15.0" --reverb-version="dm-reverb>=0.14.0"
     ```

4. **Install the built wheel**:
   ```shell
   pip install dist/tf_agents*.whl
   ```

You can also use the provided `pip_pkg.sh` script:
```shell
PYTHON_VERSION=python3.9 ./pip_pkg.sh /tmp/tf_agents_pkg [--release]
pip install /tmp/tf_agents_pkg/tf_agents*.whl
```

Sources: [setup.py:334-396](), [pip_pkg.sh:18-52]()

## Testing Your Installation

To verify your installation, you can run tests using the test command in setup.py:

```shell
python setup.py test
```

For a quick verification, running a simple import test is often sufficient:

```python
import tf_agents
print(tf_agents.__version__)
```

For more comprehensive testing, including testing with specific configurations:

```shell
./tests_release.sh --type stable --python_version python3.9
```

Sources: [setup.py:90-166](), [tests_release.sh:151-250]()

## Environment Variables and Configuration

TF-Agents uses several environment variables for configuration:

| Environment Variable | Purpose | Default |
|----------------------|---------|---------|
| TF_USE_LEGACY_KERAS | Forces the use of keras-2 (tf-keras) | 1 (recommended) |
| PYTHON_VERSION | Specifies Python binary for building wheels | system default |

Sources: [setup.py:335-336](), [pip_pkg.sh:19-25]()

## Troubleshooting

### Common Installation Issues

1. **Incompatible dependencies**: If you see dependency conflicts, try installing dependencies manually before installing TF-Agents:
   ```shell
   pip install tensorflow tf-keras dm-reverb tensorflow-probability
   pip install tf-agents
   ```

2. **Platform limitations**: Reverb integration only works on Linux. If you need Reverb on other platforms, consider using Docker or WSL on Windows.

3. **Python version compatibility**: Ensure you're using a supported Python version:
   - Python 3.11+ support starts from TF-Agents 0.16.0
   - Python 3.7 support ends with TF-Agents 0.15.0
   - Python 3.6 support ends with TF-Agents 0.9.0

4. **Old numpy versions**: If using numpy < 1.19, use TF-Agents 0.15.0 or earlier.

5. **Missing pygame dependencies**: If using Gym environments with rendering, you may need to install system packages:
   ```shell
   sudo apt-get install -y cmake zlib1g-dev
   ```

Sources: [README.md:187-193](), [tests_release.sh:252-258]()

### Verifying Installation

To check that your installation is working correctly with TensorFlow:

```python
import tensorflow as tf
import tf_agents

# Should show compatible versions
print(f"TensorFlow version: {tf.__version__}")
print(f"TF-Agents version: {tf_agents.__version__}")

# Basic functionality test
from tf_agents.environments import suite_gym
env = suite_gym.load('CartPole-v1')
print(f"Action spec: {env.action_spec()}")
print(f"Observation spec: {env.observation_spec()}")
```

Sources: [tests_release.sh:222-228](), [tf_agents/version.py:15-38]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



This document describes the testing infrastructure and practices used in the TF-Agents codebase. The testing system ensures that components work as expected, changes don't cause regressions, and the library maintains compatibility with different versions of TensorFlow and related dependencies.

## Testing Infrastructure Overview

TF-Agents employs a comprehensive testing approach that combines unit tests, integration tests, and compatibility testing across different environments. The testing system is built on Python's unittest framework with custom extensions to handle TensorFlow-specific requirements.

```mermaid
flowchart TB
    subgraph "Test Organization"
        UnitTests["Unit Tests"]
        SeparatedTests["Separated Tests"]
        BrokenTests["Broken Tests"]
        CoLabTests["CoLab Notebook Tests"]
    end
    
    subgraph "Test Execution"
        TestCommand["Test Command"]
        TestLoader["Custom TestLoader"]
        TestCommand --> TestLoader
        TestLoader --> UnitTests
        TestCommand --> RunSeparately["Run Separately\n(Subprocess Execution)"]
        RunSeparately --> SeparatedTests
        TestLoader --"Exclude"--> SeparatedTests
        TestLoader --"Exclude"--> BrokenTests
    end
    
    subgraph "Release Testing"
        TestsRelease["tests_release.sh"]
        TestsRelease --> Virtualenv["Create Virtualenv"]
        Virtualenv --> InstallDeps["Install Dependencies"]
        InstallDeps --> RunTests["Run Tests"]
        RunTests --> BuildWheel["Build Wheel"]
        BuildWheel --> TestInstall["Test Installation"]
        TestInstall --> TestCoLabs["Test CoLabs\n(Optional)"]
    end
```

Sources: [setup.py:67-166](), [tests_release.sh:1-262]()

## Test Structure and Organization

TF-Agents organizes its tests into three main categories:

1. **Regular Unit Tests**: Standard unit tests discovered and run together
2. **Separated Tests**: Tests that need to be run individually (listed in `test_individually.txt`)
3. **Broken Tests**: Tests that are currently known to be broken (listed in a specified broken tests file)

### Test Discovery

Tests are discovered using the custom `TestLoader` class, which extends Python's unittest loader and adds exclusion capabilities for specific tests.

```mermaid
flowchart LR
    TestLoader["TestLoader"] --> DiscoverTests["Discover Tests\nin tf_agents directory"]
    DiscoverTests --> ExcludeList["Apply Exclusion List"]
    ExcludeList --> TestSuite["Create Test Suite"]
    
    SeparatedTests["test_individually.txt"] --> ExcludeList
    BrokenTests["broken_tests.txt"] --> ExcludeList
```

Sources: [setup.py:68-80](), [setup.py:127-128]()

### Test Files

Test files in TF-Agents follow a consistent naming pattern, with unit test files named with a `_test.py` suffix. The test discovery process searches for files with this pattern within the `tf_agents` directory.

Sources: [setup.py:128]()

## Test Execution

### Running Tests with setup.py

The primary method for running tests is using the `setup.py test` command, which executes the custom `Test` class. This command:

1. Imports the necessary modules (including absl and TensorFlow)
2. Sets up GPU memory allocation constraints
3. Loads and excludes test lists (separated and broken tests)
4. Discovers and runs the regular tests
5. Runs separated tests individually in separate subprocesses
6. Reports the results of all tests

```mermaid
sequenceDiagram
    participant User
    participant SetupPy as "setup.py test"
    participant TestCommand as "Test Command"
    participant TF as "TensorFlow"
    participant TestLoader as "TestLoader"
    participant UnitTests as "Unit Tests"
    participant Subprocess as "Subprocess"

    User->>SetupPy: Run tests
    SetupPy->>TestCommand: Execute Test.run_tests()
    TestCommand->>TF: Configure GPU memory
    Note over TF: Limit GPU memory to 1GB per device
    TestCommand->>TestLoader: Create with exclusion lists
    TestLoader->>UnitTests: Discover and run standard tests
    UnitTests-->>TestCommand: Results
    
    loop For each test in separated tests
        TestCommand->>Subprocess: Run individual test
        Subprocess-->>TestCommand: Result
    end
    
    TestCommand->>User: Report all results
```

Sources: [setup.py:90-166]()

### GPU Configuration

To manage GPU memory effectively, the testing system configures TensorFlow to limit each GPU to 1GB of memory. This is crucial for running separated tests, as by default TensorFlow would allocate all GPU memory to the main process, causing out-of-memory errors in subprocess tests.

```python
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.set_logical_device_configuration(
        gpu, [tf.config.LogicalDeviceConfiguration(memory_limit=1024)]
    )
```

Sources: [setup.py:118-122]()

### Handling Separated Tests

Some tests need to run in isolation due to resource conflicts or other requirements. These tests are listed in the `test_individually.txt` file and are executed one by one in separate subprocesses.

Sources: [setup.py:135-140]()

## Release Testing

TF-Agents includes a comprehensive script for testing releases (`tests_release.sh`), which handles:

1. Testing different release types (nightly or stable)
2. Installing appropriate dependencies
3. Creating virtual environments for testing
4. Building and installing TF-Agents packages
5. Running tests
6. Optionally testing CoLab notebooks

```mermaid
flowchart TD
    StartTest["tests_release.sh"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> CheckType{"Release Type?"}
    CheckType -- "nightly" --> InstallNightly["Install Nightly Dependencies\ntf-nightly\ndm-reverb-nightly\ntfp-nightly\netc."]
    CheckType -- "stable" --> InstallStable["Install Stable Dependencies\ntensorflow\ndm-reverb\ntensorflow-probability\netc."]
    
    InstallNightly --> RunTests["Run Tests\n(setup.py test)"]
    InstallStable --> RunTests
    
    RunTests --> BuildWheel["Build Wheel\n(pip_pkg.sh)"]
    BuildWheel --> InstallWheel["Install Wheel"]
    InstallWheel --> ImportTest["Test Import\n(import tf_agents)"]
    
    ImportTest --> TestColabs{"Test CoLabs?"}
    TestColabs -- "yes" --> RunColabTests["Run CoLab Tests\n(test_colabs.py)"]
    TestColabs -- "no" --> Finish["Done"]
    RunColabTests --> Finish
```

Sources: [tests_release.sh:151-249]()

### Testing Different Dependencies

The release testing script allows for testing TF-Agents with different versions of dependencies by specifying flags:

- `--tf_version`: TensorFlow version
- `--reverb_version`: Reverb version
- `--tfp_version`: TensorFlow Probability version
- `--rlds_version`: RLDS version
- `--tf_keras_version`: TF-Keras version

This enables validation of TF-Agents across different versions of its dependencies.

Sources: [tests_release.sh:30-102](), [tests_release.sh:179-196]()

## Continuous Integration

TF-Agents uses continuous integration to run tests automatically for:

1. Pull requests
2. Nightly builds
3. Release candidates

The CI system runs the release testing script with various configurations to ensure compatibility across different environments and dependency versions.

### Broken Tests Management

The testing infrastructure includes a mechanism for managing broken tests. A file (default: `broken_tests.txt`) contains a list of tests that are currently known to be broken. These tests are excluded from the regular test execution to prevent false test failures.

Sources: [setup.py:83-87](), [setup.py:125-127](), [setup.py:386-389]()

## Test Dependencies

TF-Agents requires specific packages for testing, which are defined in the `get_test_packages()` function in setup.py:

| Package | Version | Purpose |
|---------|---------|---------|
| mock | >= 2.0.0 | For creating test doubles |
| opencv-python | >= 3.4.1.15 | For image processing tests |
| pybullet | - | For robot simulation environments |
| scipy | >= 1.1.0 | For scientific computing |

Sources: [setup.py:224-232]()

## Best Practices for Writing Tests

When writing tests for TF-Agents, follow these practices:

1. Place test files in the same directory as the module being tested
2. Name test files with a `_test.py` suffix
3. Use TensorFlow's test utilities for testing TensorFlow-specific functionality
4. For tests that need isolation, add them to `test_individually.txt`
5. For temporarily broken tests, add them to the broken tests file

## Troubleshooting Common Test Issues

### GPU Memory Issues

If you encounter GPU memory issues when running tests, try:

1. Ensuring you have the appropriate GPU drivers installed
2. Running tests with CPU only using `CUDA_VISIBLE_DEVICES=""`
3. Increasing the GPU memory limit in the test configuration if available resources allow

### Missing Dependencies

If tests fail due to missing dependencies:

1. Install test-specific dependencies with `pip install -e .[tests]`
2. For environment tests, ensure you have the necessary environment packages (e.g., `pybullet`)

Sources: [setup.py:224-232](), [README.md:165-166]()

### Running Tests Locally

To run TF-Agents tests locally, use one of these approaches:

1. Run all tests (excluding separated and broken tests):
   ```bash
   python setup.py test
   ```

2. Run a specific test file directly:
   ```bash
   python tf_agents/path/to/test_file.py
   ```

3. Use the release test script for comprehensive testing:
   ```bash
   ./tests_release.sh --type nightly
   ```

Sources: [setup.py:90-166](), [tests_release.sh:1-262]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



## Purpose and Scope

This document describes the process for creating and publishing releases of the TF-Agents library. It covers both stable and nightly release workflows, including version management, building packages, testing, and publishing to PyPI. For information about building and installing TF-Agents, see [Build and Installation](#8.1).

## Release Types

TF-Agents supports two types of releases:

1. **Stable Releases**: Versioned releases (e.g., v0.19.0) that are tested against specific versions of TensorFlow and other dependencies.
2. **Nightly Releases**: Development builds published as `tf-agents-nightly` that work with nightly builds of dependencies.

### Release Version Compatibility

TF-Agents releases are aligned with specific versions of TensorFlow and Reverb, as shown in the table below:

| Release | TensorFlow Version | dm-reverb Version |
|---------|-------------------|------------------|
| Nightly | tf-nightly        | dm-reverb-nightly |
| 0.19.0  | 2.15.0            | 0.14.0           |
| 0.18.0  | 2.14.0            | 0.13.0           |
| 0.17.0  | 2.13.0            | 0.12.0           |
| ...     | ...               | ...              |

Sources: [README.md:177-214](), [docs/overview.md:106-134]()

## Version Management

TF-Agents follows semantic versioning (major.minor.patch). Version information is defined in the `version.py` file.

```mermaid
graph TD
    A["Version Numbering"] --> B["Major Version (API Changes)"]
    A --> C["Minor Version (New Features)"]
    A --> D["Patch Version (Bug Fixes)"]
    
    E["Release Types"] --> F["Stable Release
    __rel_version__ = 'X.Y.Z'"]
    E --> G["Development/Nightly
    __dev_version__ = 'X.Y.Z.dev'"]
    E --> H["Release Candidate
    __rel_version__ = 'X.Y.ZrcN'"]
```

For a stable release, the version is constructed from `_MAJOR_VERSION`, `_MINOR_VERSION`, and `_PATCH_VERSION` with an optional release suffix (`_REL_SUFFIX`). For development versions, a development suffix (`_DEV_SUFFIX = 'dev'`) is appended.

Sources: [tf_agents/version.py:16-38]()

## Release Process Workflow

The overall release process involves the following steps:

```mermaid
flowchart TD
    A["Update Version Number"] --> B["Run Tests"]
    B --> C["Build Package"]
    C --> D["Test Package Installation"]
    D --> E["Publish to PyPI"]
    E --> F["Create GitHub Release/Tag"]
    F --> G["Update Documentation"]
    
    subgraph "Version Update"
    A1["Update in version.py"] --> A2["Set _REL_SUFFIX for stable release"]
    end
    
    subgraph "Testing Phase"
    B1["Run tests_release.sh"] --> B2["Test with compatible dependencies"]
    B2 --> B3["Optional: Test Colabs"]
    end
    
    A -.-> A1
    B -.-> B1
```

Sources: [setup.py:261-295](), [tests_release.sh:1-262]()

### 1. Preparing for a Release

To prepare for a new release:

1. Update version numbers in `tf_agents/version.py`:
   - For a new release, modify `_MAJOR_VERSION`, `_MINOR_VERSION`, or `_PATCH_VERSION` as needed
   - For a stable release, set `_REL_SUFFIX = ''`
   - For a release candidate, set `_REL_SUFFIX = 'rcN'` (where N is the candidate number)

Sources: [tf_agents/version.py:18-29]()

### 2. Testing the Release

Before publishing, thoroughly test the release using the `tests_release.sh` script:

For a stable release:
```bash
./tests_release.sh --type stable
```

For a nightly release:
```bash
./tests_release.sh
```

The script performs the following actions:
- Creates a virtual environment
- Installs required dependencies
- Runs all tests using `setup.py test`
- Builds the package
- Tests the built package with a simple import test

Optional flags allow testing with specific versions of dependencies:
- `--tf_version`: Override TensorFlow version
- `--reverb_version`: Override Reverb version
- `--tfp_version`: Override TensorFlow Probability version
- `--rlds_version`: Override RLDS version
- `--tf_keras_version`: Override tf-keras version
- `--test_colabs`: Test Colab notebooks

Sources: [tests_release.sh:10-250]()

### 3. Building the Package

The package is built using:

```bash
./pip_pkg.sh <output_dir> [--release]
```

This script:
- Creates wheel files in the specified output directory
- Passes additional arguments to `setup.py`, such as `--release` for stable releases

Sources: [pip_pkg.sh:16-52](), [setup.py:276-331]()

### 4. Publishing the Release

For stable releases:

1. Upload the wheel to PyPI
2. Create a GitHub tag matching the version (e.g., `v0.19.0`)
3. Update the releases table in `README.md` and `docs/overview.md`

For nightly releases:
- Typically handled through automated CI/CD processes
- Uses `__dev_version__` with a date stamp

Sources: [setup.py:261-273]()

## Dependency Management

TF-Agents depends on several libraries, with different version requirements for stable and nightly releases:

```mermaid
graph TD
    TFAgents["TF-Agents Release"] --> StableRelease["Stable Release"]
    TFAgents --> NightlyRelease["Nightly Release (dev build)"]
    
    StableRelease --> StableDeps["Dependencies:
    - tensorflow
    - tf-keras
    - tensorflow-probability
    - dm-reverb
    - rlds"]
    
    NightlyRelease --> NightlyDeps["Dependencies:
    - tf-nightly
    - tf-keras-nightly
    - tfp-nightly
    - dm-reverb-nightly
    - rlds"]
```

The dependency management is handled in `setup.py`, with separate functions defining requirements for stable vs. nightly releases, and additional requirements for `reverb` and test packages.

Sources: [setup.py:176-258]()

## Handling Different Python Versions

TF-Agents supports multiple Python versions, as specified in the setup.py classifiers:

- Python 3.8
- Python 3.9
- Python 3.10
- Python 3.11

Important version compatibility notes:
- 0.18.0 dropped Python 3.8 support
- 0.16.0 was the first version to support Python 3.11
- 0.15.0 was the last release compatible with Python 3.7
- 0.9.0 was the last release compatible with Python 3.6
- 0.3.0 was the last release compatible with Python 2.x

Sources: [README.md:184-193](), [setup.py:312-322]()

## Special Cases and Troubleshooting

### Manual Dependency Installation

If pip dependency checks flag incompatible versions, users can manually install dependencies:

```bash
pip install --user tensorflow
pip install --user tf-keras
pip install --user dm-reverb
pip install --user tf-agents
```

This bypasses the compatibility checks but may result in unexpected behavior.

Sources: [README.md:119-128](), [docs/overview.md:40-49]()

### Legacy TensorFlow Support

For users requiring TensorFlow 1.15 or 2.0 compatibility, TF-Agents 0.3.0 should be used:

```bash
pip install tensorflow-probability==0.8.0
pip install tf-agents==0.3.0
```

Sources: [README.md:130-136](), [docs/overview.md:51-57]()

## Automating Release Testing

The `tests_release.sh` script can be incorporated into CI/CD pipelines to automate release testing, ensuring that packages are tested across different dependency versions and Python versions before being published.

Sources: [tests_release.sh:1-262]()