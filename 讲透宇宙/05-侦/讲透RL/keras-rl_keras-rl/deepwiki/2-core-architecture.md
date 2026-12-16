<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl/core.py](rl/core.py)

</details>



This document describes the core architectural components of the keras-rl library and explains how they interact to create a complete reinforcement learning framework. For specific details about memory implementation, see [Memory and Experience Replay](#2.1); for policy implementations, see [Policies](#2.2); and for callback systems, see [Callbacks](#2.3).

## Overview

Keras-RL provides a modular architecture for reinforcement learning, featuring abstract base classes that define interfaces for agents, environments, processors, and other components. The library seamlessly integrates with Keras for neural network definition and OpenAI Gym for environment interactions.

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent (Abstract)"]
        Processor["Processor"]
        Env["Environment"]
        Policy["Policy"]
        Memory["Memory"]
        Callbacks["Callbacks"]
    end
    
    subgraph "Implementation Layer"
        Agent --> DQN["DQNAgent"]
        Agent --> DDPG["DDPGAgent"] 
        Agent --> NAF["NAFAgent"]
        Agent --> SARSA["SARSAAgent"]
        Agent --> CEM["CEMAgent"]
    end
    
    Agent -->|"uses"| Processor
    Agent -->|"interacts with"| Env
    Agent -->|"selects actions via"| Policy
    Agent -->|"stores experiences in"| Memory
    Agent -->|"monitored by"| Callbacks
```

Sources: [rl/core.py:18-512](), [README.md:16-39]()

## Agent Base Class

The `Agent` class is the central abstract component of the framework. It defines the interface that all reinforcement learning agents must implement.

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +processor: Processor
        +training: bool
        +step: int
        +compiled: bool
        +forward(observation): action
        +backward(reward, terminal): metrics
        +compile(optimizer, metrics)
        +fit(env, nb_steps, callbacks)
        +test(env, nb_episodes)
        +reset_states()
        +save_weights(filepath)
        +load_weights(filepath)
    }
```

The Agent class contains two primary methods that define the reinforcement learning loop:

1. `forward(observation)`: Takes an observation from the environment and decides which action to take
2. `backward(reward, terminal)`: Updates the agent based on the reward received and whether the state is terminal

Additional important methods include:

- `fit(env, nb_steps, ...)`: Trains the agent on an environment
- `test(env, nb_episodes, ...)`: Tests a trained agent
- `compile(optimizer, metrics)`: Prepares the agent for training
- `reset_states()`: Resets internal states between episodes

Sources: [rl/core.py:18-512]()

## Processor

The `Processor` class serves as a coupling mechanism between an agent and its environment, transforming observations, rewards, and actions.

```mermaid
classDiagram
    class Processor {
        <<abstract>>
        +process_observation(observation): observation
        +process_reward(reward): reward
        +process_action(action): action
        +process_state_batch(batch): batch
        +process_step(observation, reward, done, info): tuple
        +metrics: list
        +metrics_names: list
    }
```

Processors are useful for:
- Normalizing observations
- Scaling rewards
- Adapting actions for specific environments
- Preprocessing batches of states

Sources: [rl/core.py:515-617]()

## Environment Interface

Keras-RL defines an abstract `Env` class that follows the same API as OpenAI Gym, ensuring compatibility with Gym environments.

```mermaid
classDiagram
    class Env {
        <<abstract>>
        +reward_range: tuple
        +action_space: Space
        +observation_space: Space
        +step(action): tuple
        +reset(): observation
        +render(mode, close): None
        +close(): None
        +seed(seed): list
    }
    
    class Space {
        <<abstract>>
        +sample(seed): element
        +contains(x): bool
    }
```

The environment interface provides:
- `step(action)`: Executes an action and returns observation, reward, done flag, and info
- `reset()`: Resets the environment to an initial state
- `render()`: Visualizes the environment (optional)
- `close()`: Cleans up resources

Sources: [rl/core.py:624-724]()

## Agent-Environment Interaction

The following diagram illustrates the interaction between an agent and its environment during training:

```mermaid
sequenceDiagram
    participant Agent
    participant Processor
    participant Policy
    participant Memory
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial observation
    
    loop Until done or max steps
        Agent->>Processor: process_observation(observation)
        Processor->>Agent: processed observation
        
        Agent->>Policy: select_action(state)
        Policy->>Agent: action
        
        Agent->>Processor: process_action(action)
        Processor->>Agent: processed action
        
        Agent->>Environment: step(action)
        Environment->>Agent: observation, reward, done, info
        
        Agent->>Processor: process_step(observation, reward, done, info)
        Processor->>Agent: processed observation, reward, done, info
        
        Agent->>Memory: append(observation, action, reward, done)
        
        Agent->>Memory: sample(batch_size)
        Memory->>Agent: experiences
        
        Agent->>Agent: train on experiences (backward pass)
    end
```

This interaction loop is implemented in the `fit()` method of the `Agent` class.

Sources: [rl/core.py:55-248]()

## Training Workflow

The training workflow in Keras-RL follows this sequence:

1. Initialize the agent with a model, policy, and memory
2. Compile the agent with an optimizer
3. Call `fit(env, nb_steps)` to start training
4. For each step in the training process:
   - Get an observation from the environment
   - Process the observation using the processor
   - Select an action using the policy
   - Execute the action in the environment
   - Observe the reward and next state
   - Store the experience in memory
   - Sample a batch of experiences from memory
   - Update the agent's model using the sampled experiences
5. Call `test(env, nb_episodes)` to evaluate the trained agent

The following table shows the key parameters for the `fit()` method:

| Parameter | Type | Description |
|-----------|------|-------------|
| env | `Env` | The environment to train on |
| nb_steps | int | Total number of training steps |
| action_repetition | int | Number of times to repeat each action |
| callbacks | list | List of callbacks to monitor training |
| verbose | int | Verbosity level (0, 1, or 2) |
| visualize | bool | Whether to visualize the environment during training |
| nb_max_start_steps | int | Maximum number of random steps at episode start |
| nb_max_episode_steps | int | Maximum number of steps per episode |

Sources: [rl/core.py:55-248](), [rl/core.py:250-414]()

## Code Structure Map

This diagram maps the key abstractions in the codebase to their implementations:

```mermaid
graph TD
    subgraph "Abstract Interfaces"
        A["Agent (rl/core.py:18)"]
        P["Processor (rl/core.py:515)"]
        E["Env (rl/core.py:624)"]
        S["Space (rl/core.py:709)"]
    end
    
    subgraph "Memory Systems"
        M["Memory (abstract)"]
        SM["SequentialMemory"]
        EPM["EpisodeParameterMemory"]
    end
    
    subgraph "Policy Systems"
        POL["Policy (abstract)"]
        EGP["EpsGreedyQPolicy"]
        GP["GreedyQPolicy"]
        BP["BoltzmannQPolicy"]
        LAP["LinearAnnealedPolicy"]
    end
    
    subgraph "Agent Implementations"
        A --> DQN["DQNAgent"]
        A --> DDPG["DDPGAgent"]
        A --> NAF["NAFAgent"]
        A --> SARSA["SARSAAgent"]
        A --> CEM["CEMAgent"]
    end
    
    DQN -->|"uses"| SM
    DDPG -->|"uses"| SM
    NAF -->|"uses"| SM
    CEM -->|"uses"| EPM
    
    DQN -->|"training policy"| EGP
    DQN -->|"testing policy"| GP
    SARSA -->|"optional policy"| BP
```

Sources: [rl/core.py](), [README.md:25-36]()

## Callback System

The callback system in Keras-RL allows monitoring and visualizing the training process:

```mermaid
graph TD
    subgraph "Callback Types"
        CB["CallbackList"]
        TEL["TrainEpisodeLogger"]
        TIL["TrainIntervalLogger"]
        TL["TestLogger"]
        V["Visualizer"]
        WL["WandbLogger"]
    end
    
    subgraph "Lifecycle Methods"
        CBM1["on_train_begin()"]
        CBM2["on_episode_begin()"]
        CBM3["on_step_begin()"]
        CBM4["on_action_begin()"]
        CBM5["on_action_end()"]
        CBM6["on_step_end()"]
        CBM7["on_episode_end()"]
        CBM8["on_train_end()"]
    end
    
    CB --> TEL
    CB --> TIL
    CB --> TL
    CB --> V
    CB --> WL
```

The callback system is integrated into the agent's `fit()` and `test()` methods, providing hooks at different points in the training and testing process.

Sources: [rl/core.py:8-15](), [rl/core.py:96-110](), [README.md:89-100]()

## Integration with External Libraries

Keras-RL integrates with several external libraries:

| Library | Purpose |
|---------|---------|
| Keras | Neural network definition and training |
| OpenAI Gym | Environment interfaces |
| TensorFlow/Theano | Backend for Keras |
| NumPy | Mathematical operations |
| Matplotlib | Visualization (optional) |
| Weights & Biases | Training metrics visualization (optional) |

Sources: [README.md:18-22](), [rl/core.py:1-15]()

## Summary

The core architecture of Keras-RL provides a flexible framework for implementing reinforcement learning algorithms. The main components—Agent, Processor, Environment, Policy, Memory, and Callbacks—work together to enable the training and testing of various reinforcement learning agents.

For detailed information about specific components, refer to:
- [Memory and Experience Replay](#2.1) for memory implementations
- [Policies](#2.2) for policy implementations
- [Callbacks](#2.3) for the callback system
- [Environments](#2.4) for environment abstractions
- [Agents](#3) for specific agent implementations

---

