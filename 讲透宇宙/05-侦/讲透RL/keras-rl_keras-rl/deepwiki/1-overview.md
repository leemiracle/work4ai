<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical introduction to the keras-rl library, a deep reinforcement learning implementation built on top of Keras, focusing on its core architecture and components.

## Purpose and Scope

keras-rl implements state-of-the-art deep reinforcement learning algorithms in Python that integrate with the Keras deep learning library and OpenAI Gym environments. It offers a consistent interface for implementing and experimenting with reinforcement learning algorithms.

For detailed information about specific algorithms, see [Agents](#3). For information on usage examples, see [Examples](#4).

Sources: [README.md:16-23]()

## System Architecture

keras-rl is organized around several core components that work together to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent (Abstract Base Class)"]
        Memory["Memory (Abstract Base Class)"]
        Policy["Policy (Abstract Base Class)"]
        Processor["Processor"]
        Callbacks["Callbacks"]
    end
    
    subgraph "External Interfaces"
        Keras["Keras Models"]
        Gym["OpenAI Gym Environments"]
    end
    
    Agent --> Memory
    Agent --> Policy
    Agent --> Processor
    Agent --> Callbacks
    Agent --> Keras
    Agent --> Gym
```

The central component is the `Agent` abstract base class, which defines the interface for all reinforcement learning agents. It interacts with environment objects through the OpenAI Gym interface, uses Keras models for function approximation, and leverages memories, policies, processors, and callbacks for different aspects of the learning process.

Sources: Based on the provided architectural diagram

## Supported Algorithms

keras-rl implements the following reinforcement learning algorithms:

| Algorithm | Description | Implementation |
|-----------|-------------|---------------|
| Deep Q Learning (DQN) | Value-based algorithm for discrete action spaces | `DQNAgent` |
| Double DQN | DQN variant that reduces overestimation bias | `DQNAgent` with `enable_double_dqn=True` |
| Dueling DQN | DQN variant with separate value and advantage streams | `DQNAgent` with `enable_dueling_network=True` |
| Deep Deterministic Policy Gradient (DDPG) | Actor-critic algorithm for continuous action spaces | `DDPGAgent` |
| Continuous DQN (NAF) | Adapts DQN to continuous action spaces | `NAFAgent` |
| Cross-Entropy Method (CEM) | Policy-based algorithm using population-based optimization | `CEMAgent` |
| Deep SARSA | On-policy temporal difference learning | `SARSAAgent` |

Sources: [README.md:27-35]()

## Agent Class Hierarchy

The following diagram shows the inheritance relationship between the abstract `Agent` class and its concrete implementations:

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +forward(observation): action
        +backward(reward, terminal)
        +compile(optimizer, metrics)
        +fit(env, nb_steps, callbacks)
        +test(env, nb_episodes)
        +save_weights(filepath)
        +load_weights(filepath)
    }
    
    class DQNAgent {
        +model: Model
        +target_model: Model
        +policy: Policy
        +test_policy: Policy
        +memory: SequentialMemory
        +enable_double_dqn: bool
        +enable_dueling_network: bool
    }
    
    class DDPGAgent {
        +actor: Model
        +critic: Model
        +target_actor: Model
        +target_critic: Model
        +memory: SequentialMemory
        +random_process: RandomProcess
    }
    
    class NAFAgent {
        +V_model: Model
        +L_model: Model
        +mu_model: Model
        +target_V_model: Model
        +memory: SequentialMemory
        +random_process: RandomProcess
    }
    
    class SARSAAgent {
        +model: Model
        +policy: Policy
        +test_policy: Policy
    }
    
    class CEMAgent {
        +model: Model
        +memory: EpisodeParameterMemory
        +theta: ndarray
    }
    
    Agent <|-- DQNAgent
    Agent <|-- DDPGAgent
    Agent <|-- NAFAgent
    Agent <|-- SARSAAgent
    Agent <|-- CEMAgent
```

All agent implementations inherit from the abstract `Agent` class, which defines the core interface. Each agent implementation has specific attributes and methods related to its algorithm.

Sources: Based on the provided architectural diagram

## Key Components

### Agent

The `Agent` abstract base class is the central component in keras-rl. It defines the interface for all reinforcement learning agents with key methods:

- `forward(observation)`: Processes an observation to select an action
- `backward(reward, terminal)`: Updates the agent based on rewards received
- `compile(optimizer, metrics)`: Configures the agent with an optimizer and metrics
- `fit(env, nb_steps, callbacks)`: Trains the agent in an environment
- `test(env, nb_episodes)`: Evaluates the agent in an environment

All specific agent implementations inherit from this base class and implement algorithm-specific logic.

### Memory

Memory components store experiences that agents learn from:

- `Memory`: Abstract base class defining the memory interface
- `SequentialMemory`: Stores transitions for experience replay (used by DQN, DDPG, NAF)
- `EpisodeParameterMemory`: Stores episode parameters and rewards (used by CEM)

For more detailed information about memory implementations, see [Memory and Experience Replay](#2.1).

### Policy

Policies determine how agents select actions based on states:

- `Policy`: Abstract base class for all policies
- `EpsGreedyQPolicy`: Epsilon-greedy policy for exploration-exploitation balance
- `GreedyQPolicy`: Always selects the best action (typically used during testing)
- `BoltzmannQPolicy`: Selects actions probabilistically based on Q-values
- `LinearAnnealedPolicy`: Wrapper policy that anneals a parameter over time

For more details about policy implementations, see [Policies](#2.2).

### Processor

The `Processor` class enables transformation of observations, actions, and rewards:

- Pre-processing observations (e.g., normalizing, resizing images)
- Post-processing actions before sending to environment
- Processing rewards for better learning dynamics

### Callbacks

Callbacks monitor and modify the training process:

- `ModelIntervalCheckpoint`: Saves model weights periodically
- `FileLogger`: Logs training metrics to a CSV file
- `Visualizer`: Provides visualization during training
- `WandbLogger`: Logs metrics to Weights & Biases for visualization

For more information about callbacks, see [Callbacks](#2.3).

## Training Workflow

The following diagram illustrates the training workflow in keras-rl:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Memory as "Memory"
    participant Policy as "Policy"
    participant Model as "Neural Network Model"
    
    User->>Agent: initialize(model, policy, memory)
    User->>Agent: compile(optimizer)
    User->>Agent: fit(env, nb_steps)
    
    loop For nb_steps
        Agent->>Env: reset() (at episode start)
        Env->>Agent: initial_observation
        
        Agent->>Agent: process_observation(initial_observation)
        
        loop Until episode ends
            Agent->>Policy: select_action(state)
            Policy->>Agent: action
            
            Agent->>Env: step(action)
            Env->>Agent: next_observation, reward, done, info
            
            Agent->>Memory: append(observation, action, reward, done)
            
            opt If training batch ready
                Agent->>Memory: sample(batch_size)
                Memory->>Agent: experiences
                Agent->>Model: train_on_batch(experiences)
            end
            
            alt If episode is done
                Agent->>Agent: reset episode stats
                break
            end
        end
    end
```

This diagram shows the interaction between components during training. The user initializes an agent, which interacts with the environment to collect experiences and trains its model periodically using sampled batches from memory.

Sources: Based on the provided architectural diagram

## Getting Started

To use keras-rl, you need to:

1. Install the library: `pip install keras-rl`
2. Install dependencies: OpenAI Gym and h5py
3. Define a Keras model for your neural network
4. Create an environment (e.g., from OpenAI Gym)
5. Initialize an agent with the model and appropriate components
6. Train the agent with the `fit()` method
7. Evaluate with the `test()` method

A simple example usage is provided in the examples directory with the `dqn_cartpole.py` script, which demonstrates how to train a DQN agent on the CartPole environment.

Sources: [README.md:41-79]()

In this overview, we've provided a technical introduction to keras-rl, covering its purpose, architecture, key components, and workflow. For more detailed information on specific components, please refer to the respective pages in this wiki.

---

