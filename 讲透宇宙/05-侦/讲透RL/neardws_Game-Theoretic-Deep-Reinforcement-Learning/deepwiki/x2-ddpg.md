<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page DDPG · fetched 2026-12-07 -->

# DDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) implementation in the Game-Theoretic Deep Reinforcement Learning repository. It focuses on how DDPG is implemented as a single-agent deep reinforcement learning algorithm for optimizing task offloading and resource allocation decisions in vehicular edge computing networks. For information about multi-agent variants, see [MADDPG](#3.1.2) or [MAD4PG](#3.1.1). For the distributed version with distributional critics, see [D4PG](#3.2.1).

## Overview

DDPG is an off-policy actor-critic algorithm that combines deterministic policy gradients with deep neural networks. It's designed to handle continuous action spaces, making it suitable for the continuous resource allocation decisions in vehicular networking environments.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        agent["DDPG Agent"]
        actor["Actor Network"]
        critic["Critic Network"]
        obs["Observation Network"]
        replay["Replay Buffer"]
        target_actor["Target Actor Network"]
        target_critic["Target Critic Network"]
        target_obs["Target Observation Network"]
    end

    agent -->|"contains"| actor
    agent -->|"contains"| critic
    agent -->|"contains"| obs
    agent -->|"contains"| replay
    agent -->|"contains"| target_actor
    agent -->|"contains"| target_critic
    agent -->|"contains"| target_obs

    actor -->|"produces"| action["Action"]
    action -->|"affects"| environment["vehicularNetworkEnv"]
    environment -->|"produces"| state["State/Observation"]
    state -->|"input to"| obs
    replay -->|"sampled by"| learner["DDPGLearner"]
    learner -->|"updates"| actor
    learner -->|"updates"| critic
    learner -->|"periodically updates"| target_actor
    learner -->|"periodically updates"| target_critic
    learner -->|"periodically updates"| target_obs
```

Sources: [Agents/DDPG/agent.py:37-174]()

## Key Components

### DDPG Agent Class

The `DDPG` class serves as the primary implementation, integrating several components:

```mermaid
classDiagram
    class DDPG {
        +__init__(environment_spec, policy_network, critic_network, observation_network, etc.)
        -_server: reverb.Server
    }
    class Agent {
        +actor
        +learner
        +min_observations
        +observations_per_step
    }
    class DDPGLearner {
        +policy_network
        +critic_network
        +observation_network
        +target_networks
        +optimizers
        +step()
    }
    class FeedForwardActor {
        +behavior_network
        +adder
        +select_action()
    }
    
    DDPG --|> Agent: Inherits from
    DDPG --* FeedForwardActor: Creates and contains
    DDPG --* DDPGLearner: Creates and contains
    DDPG --o "ReverbServer": Contains replay buffer
```

Sources: [Agents/DDPG/agent.py:37-174]()

### Initialization Parameters

The DDPG agent accepts numerous parameters to configure its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `environment_spec` | Description of actions, observations from environment | Required |
| `policy_network` | Online (optimized) policy network | Required |
| `critic_network` | Online critic network | Required |
| `observation_network` | Network to transform observations | `tf.identity` |
| `discount` | Discount factor for TD updates | 0.99 |
| `batch_size` | Batch size for updates | 256 |
| `prefetch_size` | Size to prefetch from replay | 4 |
| `target_update_period` | Steps before updating target networks | 100 |
| `min_replay_size` | Minimum replay size before learning | 1000 |
| `max_replay_size` | Maximum replay size | 1000000 |
| `samples_per_insert` | Samples from replay per insert | 1.0 |
| `n_step` | Steps to squash into a single transition | 1 |
| `sigma` | Standard deviation of exploration noise | 0.3 |
| `clipping` | Whether to clip gradients by global norm | True |

Sources: [Agents/DDPG/agent.py:45-88]()

## Neural Network Architecture

DDPG uses separate networks for the actor (policy) and critic:

```mermaid
graph TD
    subgraph "Default Network Creation"
        input_obs["Observation Input"]
        obs_network["Observation Network (batch_concat)"]
        
        subgraph "Policy Network"
            policy_mlp["LayerNormMLP\n(256, 256, 256)"]
            near_zero["NearZeroInitializedLinear"]
            tanh["TanhToSpec"]
        end
        
        subgraph "Critic Network"
            critic_multiplex["CriticMultiplexer"]
            critic_mlp["LayerNormMLP\n(512, 512, 256)"]
            value_head["DiscreteValuedHead"]
        end
    end
    
    input_obs --> obs_network
    obs_network --> policy_mlp
    policy_mlp --> near_zero
    near_zero --> tanh
    tanh --> action["Action Output"]
    
    obs_network --> critic_multiplex
    action --> critic_multiplex
    critic_multiplex --> critic_mlp
    critic_mlp --> value_head
    value_head --> qvalues["Q-Value Distribution"]
```

Sources: [Agents/DDPG/agent.py:178-207]()

### Network Functions

The `make_default_networks` function creates three networks:

1. **Observation Network**: A simple batch concatenation operation
2. **Policy Network**: A multi-layer perceptron (MLP) with layer normalization that outputs actions
3. **Critic Network**: A network that takes state-action pairs and outputs a distributional value estimate

The policy network uses a tanh activation to bound the outputs to the action specification range, while the critic uses a discrete-valued head to represent a distribution over Q-values.

Sources: [Agents/DDPG/agent.py:178-207]()

## Internal Workflow

### Initialization Sequence

When a DDPG agent is created, the following setup occurs:

1. Create a replay buffer using Reverb
2. Set up an N-step transition adder to insert experiences
3. Create a dataset interface to sample from replay
4. Create target networks (copies of policy, critic, and observation networks)
5. Create a behavior policy by sequentially applying:
   - Observation network
   - Policy network
   - Gaussian noise exploration
   - Action clipping
6. Initialize all network variables
7. Create actor and learner components
8. Initialize the base Agent class

Sources: [Agents/DDPG/agent.py:90-174]()

### Learning Process

The learning process in DDPG follows these steps:

```mermaid
sequenceDiagram
    participant Env as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Buffer as ReverbReplayBuffer
    participant Learner as DDPGLearner
    
    Note over Env,Learner: Initialization Phase
    Learner->>Learner: Initialize networks and optimizers
    
    Note over Env,Learner: Training Loop
    loop For each environment step
        Env->>Actor: Provide observation
        Actor->>Actor: Apply observation network
        Actor->>Actor: Generate action using policy network
        Actor->>Actor: Add Gaussian noise for exploration
        Actor->>Actor: Clip action to valid range
        Actor->>Env: Take action
        Env->>Actor: Return reward and next observation
        Actor->>Buffer: Add transition (state, action, reward, next_state)
        
        opt When buffer has enough samples
            Buffer->>Learner: Sample batch of transitions
            Learner->>Learner: Compute target Q-values using target networks
            Learner->>Learner: Update critic by minimizing TD error
            Learner->>Learner: Update actor by maximizing Q-value
            
            opt Every target_update_period steps
                Learner->>Learner: Update target networks with soft updates
            end
        end
    end
```

Sources: [Agents/DDPG/agent.py:151-168]()

## Usage in the System

The DDPG agent is used in the system through the `run_ddpg.py` script:

```mermaid
graph TD
    subgraph "DDPG Experiment Flow"
        load["Load Environment"]
        spec["Create Environment Spec"]
        networks["Create Networks"]
        agent["Initialize DDPG Agent"]
        loop["Create EnvironmentLoop"]
        run["Run Loop for N Episodes"]
    end
    
    load --> spec
    spec --> networks
    networks --> agent
    agent --> loop
    loop --> run
```

Sources: [Experiment/run_ddpg.py:10-61]()

The script:
1. Loads a serialized environment or creates a new one
2. Gets the environment specification
3. Creates the default networks using the action specification
4. Initializes the DDPG agent with the environment spec and networks
5. Creates an environment loop that manages the agent-environment interaction
6. Runs the loop for a specified number of episodes (typically 5000)

Sources: [Experiment/run_ddpg.py:42-60]()

## Integration with the Overall System

DDPG is one of several reinforcement learning algorithms implemented in the repository for vehicular edge computing optimization:

```mermaid
graph TD
    subgraph "Agent Layer"
        ddpg["DDPG (Single-Agent)"]
        d4pg["D4PG (Single-Agent)"]
        maddpg["MADDPG (Multi-Agent)"]
        mad4pg["MAD4PG (Multi-Agent)"]
        mpo["MPO (Single-Agent)"]
        baselines["Baseline Algorithms"]
    end
    
    subgraph "Environment Layer"
        env["vehicularNetworkEnv"]
    end
    
    subgraph "Execution Layer"
        loop["EnvironmentLoop"]
    end
    
    ddpg -->|"interacts with"| env
    d4pg -->|"interacts with"| env
    maddpg -->|"interacts with"| env
    mad4pg -->|"interacts with"| env
    mpo -->|"interacts with"| env
    baselines -->|"interact with"| env
    
    ddpg -->|"runs in"| loop
    d4pg -->|"runs in"| loop
    maddpg -->|"runs in"| loop
    mad4pg -->|"runs in"| loop
    mpo -->|"runs in"| loop
    baselines -->|"run in"| loop
```

Sources: [Experiment/run_ddpg.py:10-61](), [Experiment/run_mpo.py:34-54]()

## Advantages and Use Cases

DDPG is particularly suitable for:

1. **Continuous Action Spaces**: The vehicular network environment involves continuous resource allocation decisions.
2. **Off-Policy Learning**: Can learn from stored experiences, improving sample efficiency.
3. **Deterministic Policies**: Produces deterministic actions with exploration noise added during training.

Within the system, DDPG serves as a single-agent baseline for comparison with more complex multi-agent approaches like MADDPG and MAD4PG.

Sources: [Agents/DDPG/agent.py:37-44]()

## Summary

DDPG is implemented as a single-agent reinforcement learning algorithm in the repository, providing a solution for continuous control tasks in vehicular networking. It combines deep neural networks with deterministic policy gradients and uses techniques like experience replay and target networks to stabilize training. The implementation follows a modular design with separate components for acting and learning, integrated through an environment loop for training.

---

