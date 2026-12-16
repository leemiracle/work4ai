<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 1 Overview · fetched 2026-11-13 -->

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

