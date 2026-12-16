# Page: Overview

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

# Page: Core Architecture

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

# Page: Memory and Experience Replay

# Memory and Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/memory.py](rl/memory.py)
- [tests/rl/test_core.py](tests/rl/test_core.py)
- [tests/rl/test_memory.py](tests/rl/test_memory.py)

</details>



This document details the memory implementations and experience replay mechanisms in the keras-rl library. Memory is a critical component for many reinforcement learning algorithms, providing the capability to store and sample past experiences for training.

## Overview

Experience replay is a technique used in reinforcement learning to improve sample efficiency and stability. It allows agents to "remember" and "learn" from past experiences by storing them in a memory buffer and periodically sampling from this buffer during training.

```mermaid
flowchart TD
    subgraph "Agent"
        RL["Reinforcement Learning Agent"]
    end
    
    subgraph "Memory System"
        Mem["Memory Abstract Class"]
        SM["SequentialMemory"]
        EPM["EpisodeParameterMemory"]
        RB["RingBuffer"]
        Exp["Experience"]
        
        Mem --> SM
        Mem --> EPM
        SM --> RB
        SM --> Exp
    end
    
    RL --> |"uses"| Mem
    Env["Environment"] --> |"provides observations, rewards"| RL
    RL --> |"takes actions"| Env
```

Sources: [rl/memory.py:105-156](), [rl/memory.py:158-277](), [rl/memory.py:280-350]()

## Memory Architecture

In keras-rl, the memory system is designed around a hierarchical structure of classes with an abstract base class `Memory` that defines the core interface, and concrete implementations for different types of experience replay.

```mermaid
classDiagram
    class Memory {
        <<abstract>>
        +window_length: int
        +ignore_episode_boundaries: bool
        +recent_observations: deque
        +recent_terminals: deque
        +sample(batch_size, batch_idxs)
        +append(observation, action, reward, terminal, training)
        +get_recent_state(current_observation)
        +get_config()
    }
    
    class SequentialMemory {
        +limit: int
        +actions: RingBuffer
        +rewards: RingBuffer
        +terminals: RingBuffer
        +observations: RingBuffer
        +sample(batch_size, batch_idxs)
        +append(observation, action, reward, terminal, training)
        +nb_entries: property
    }
    
    class EpisodeParameterMemory {
        +limit: int
        +params: RingBuffer
        +intermediate_rewards: list
        +total_rewards: RingBuffer
        +sample(batch_size, batch_idxs)
        +append(observation, action, reward, terminal, training)
        +finalize_episode(params)
        +nb_entries: property
    }
    
    class RingBuffer {
        +maxlen: int
        +data: deque
        +append(v)
        +length()
    }
    
    class Experience {
        <<namedtuple>>
        +state0
        +action
        +reward
        +state1
        +terminal1
    }
    
    Memory <|-- SequentialMemory
    Memory <|-- EpisodeParameterMemory
    SequentialMemory --> RingBuffer: uses
    SequentialMemory --> Experience: returns
    EpisodeParameterMemory --> RingBuffer: uses
```

Sources: [rl/memory.py:11](), [rl/memory.py:45-83](), [rl/memory.py:105-156](), [rl/memory.py:158-277](), [rl/memory.py:280-350]()

## Base Memory Class

The `Memory` class is an abstract base class that defines the interface for all memory implementations in keras-rl. It provides foundational functionality for maintaining a window of recent observations.

Key properties:
- `window_length`: Number of sequential observations to include in a state
- `ignore_episode_boundaries`: Whether to ignore episode boundaries when constructing states

Key methods:
- `sample(batch_size, batch_idxs=None)`: Sample a batch of experiences
- `append(observation, action, reward, terminal, training=True)`: Add an experience to memory
- `get_recent_state(current_observation)`: Construct a state from recent observations

The `window_length` parameter is particularly important as it determines how many consecutive observations are stacked together to form a state. This is useful for partially observable environments where a single observation might not contain enough information.

Sources: [rl/memory.py:105-156]()

## Experience Data Structure

Experiences in keras-rl are structured as named tuples with the following fields:

```python
Experience = namedtuple('Experience', 'state0, action, reward, state1, terminal1')
```

Where:
- `state0`: The initial state (or observation) before taking an action
- `action`: The action taken
- `reward`: The reward received after taking the action
- `state1`: The resulting state (or observation) after taking the action
- `terminal1`: Boolean indicating if `state1` is a terminal state

This structure represents a classic transition tuple in reinforcement learning, capturing the elements needed for learning value functions and policies.

Sources: [rl/memory.py:11]()

## Ring Buffer Implementation

The `RingBuffer` class provides an efficient circular buffer implementation used by memory classes to store fixed-size sequences of data.

```mermaid
flowchart LR
    subgraph "RingBuffer"
        maxlen["maxlen: Maximum length"]
        data["data: deque"]
        append["append(v): Add element"]
        length["length(): Get current size"]
        getitem["__getitem__(idx): Access element"]
    end
```

This implementation uses Python's `deque` with a fixed maximum length, automatically removing the oldest elements when the buffer reaches capacity. It provides efficient O(1) operations for appending and accessing elements.

Sources: [rl/memory.py:45-83]()

## Sequential Memory

`SequentialMemory` is the primary memory implementation used by most agents in keras-rl, such as DQN and DDPG. It stores transitions sequentially and allows for efficient random sampling.

Key aspects:
- Uses separate `RingBuffer` instances for observations, actions, rewards, and terminals
- Supports sampling transitions that respect episode boundaries
- Can construct states that span multiple time steps using `window_length`

```mermaid
flowchart TD
    subgraph "SequentialMemory"
        limit["limit: Maximum memory size"]
        window["window_length: Observations per state"]
        
        subgraph "Storage Components"
            obs["observations: RingBuffer"]
            acts["actions: RingBuffer"] 
            rews["rewards: RingBuffer"]
            terms["terminals: RingBuffer"]
        end
        
        append["append(observation, action, reward, terminal)"]
        sample["sample(batch_size): Return batch of Experiences"]
    end
    
    append --> |"store data in"| obs
    append --> |"store data in"| acts
    append --> |"store data in"| rews
    append --> |"store data in"| terms
    
    obs --> |"retrieve data from"| sample
    acts --> |"retrieve data from"| sample
    rews --> |"retrieve data from"| sample
    terms --> |"retrieve data from"| sample
    
    sample --> |"returns"| Exp["Experience objects"]
```

The sampling process in `SequentialMemory` is particularly noteworthy:
1. It selects indices that ensure each experience has sufficient preceding observations to form a complete state
2. It avoids sampling transitions where the initial state contains a terminal observation
3. It constructs state arrays by stacking consecutive observations

Sources: [rl/memory.py:158-277]()

## Episode Parameter Memory

The `EpisodeParameterMemory` class is a specialized memory implementation designed for algorithms that optimize episode parameters rather than individual actions, such as Cross-Entropy Method (CEM).

Key differences from `SequentialMemory`:
- Stores parameters for entire episodes rather than individual transitions
- Maintains intermediate rewards during an episode and calculates total rewards
- Requires explicit finalization of episodes through `finalize_episode` method

```mermaid
flowchart TD
    subgraph "EpisodeParameterMemory"
        limit["limit: Maximum episodes"]
        params["params: RingBuffer (Episode parameters)"]
        intrew["intermediate_rewards: List"]
        totrew["total_rewards: RingBuffer"]
        
        append["append(observation, action, reward, terminal)"]
        finalize["finalize_episode(params)"]
        sample["sample(batch_size): Return params and rewards"]
    end
    
    append --> |"accumulate in"| intrew
    finalize --> |"store sum in"| totrew
    finalize --> |"store in"| params
    
    params --> |"retrieve from"| sample
    totrew --> |"retrieve from"| sample
```

This memory type is particularly useful for algorithms that treat entire episodes as optimization units, instead of focusing on individual state-action transitions.

Sources: [rl/memory.py:280-350]()

## Sampling and Batch Creation

The sampling process is central to experience replay and is implemented differently in each memory type:

### SequentialMemory Sampling

1. Select batch indices ensuring they have sufficient history
2. For each index, construct state0 from previous observations
3. Skip transitions where the initial state contains terminal observations
4. Construct state1 by shifting state0 forward by one time step
5. Return a batch of Experience objects

```mermaid
sequenceDiagram
    participant Agent
    participant Memory as SequentialMemory
    participant Buffers as "RingBuffers"
    
    Agent->>Memory: sample(batch_size)
    Memory->>Memory: sample_batch_indexes(window_length, nb_entries, batch_size)
    
    loop For each batch index
        Memory->>Buffers: Get observations, actions, rewards, terminals
        Memory->>Memory: Construct state0 from past observations
        Memory->>Memory: Check if state0 contains terminal observation
        alt State0 contains terminal
            Memory->>Memory: Resample index
        else State0 is valid
            Memory->>Memory: Construct state1 from next observations
            Memory->>Memory: Create Experience object
        end
    end
    
    Memory->>Agent: Return batch of Experience objects
```

### EpisodeParameterMemory Sampling

1. Select batch indices of complete episodes
2. Return parameters and total rewards for these episodes

The sampling process is crucial for implementing experience replay effectively, as it determines which experiences the agent learns from and how states are constructed.

Sources: [rl/memory.py:14-42](), [rl/memory.py:171-239](), [rl/memory.py:289-307]()

## Usage in Agents

Memory components are used by various agents in keras-rl:

| Agent Type | Memory Implementation | Notes |
|------------|------------------------|-------|
| DQNAgent   | SequentialMemory       | Used for standard experience replay |
| DDPGAgent  | SequentialMemory       | Used for off-policy learning in continuous action spaces |
| NAFAgent   | SequentialMemory       | Used for continuous DQN variant |
| CEMAgent   | EpisodeParameterMemory | Used to store episode parameters and rewards |

Agents typically interact with memory in two key ways:
1. During the `backward` pass, they append new experiences to memory
2. During training, they sample batches of experiences for learning

The role of memory is particularly critical for off-policy algorithms like DQN and DDPG, where learning occurs from previously stored experiences rather than only the most recent ones.

Sources: [tests/rl/test_core.py:31-46]()

## Memory Initialization and Configuration

When initializing a memory component, several important parameters can be configured:

```python
# SequentialMemory example
memory = SequentialMemory(
    limit=1000000,            # Maximum number of experiences to store
    window_length=4,          # Number of sequential frames to stack
    ignore_episode_boundaries=False  # Whether to respect episode boundaries
)

# EpisodeParameterMemory example
memory = EpisodeParameterMemory(
    limit=100,                # Maximum number of episodes to store
    window_length=1           # Typically 1 for episode-based methods
)
```

The `window_length` parameter deserves special attention as it directly impacts how states are constructed. Larger values allow the agent to perceive temporal patterns (e.g., velocity from position changes) but increase memory usage and computational requirements.

Sources: [tests/rl/test_memory.py:43-45](), [tests/rl/test_memory.py:155-156](), [tests/rl/test_memory.py:224-225]()

## Memory Operations Flow

The typical flow of operations involving memory in keras-rl:

```mermaid
flowchart TD
    subgraph "Initialization"
        init["Initialize Memory with limit, window_length"]
    end
    
    subgraph "Runtime Operations"
        observe["Agent observes environment state"]
        action["Agent selects action"]
        step["Environment advances, returns new state"]
        append["Memory.append(observation, action, reward, terminal)"]
        get_state["Memory.get_recent_state(observation)"]
        sample["Memory.sample(batch_size)"]
        train["Train model on sampled batch"]
    end
    
    init --> observe
    observe --> get_state
    get_state --> action
    action --> step
    step --> append
    append --> observe
    
    subgraph "Periodic Training"
        append -.-> sample
        sample -.-> train
        train -.-> observe
    end
```

This cycle repeats throughout the agent's training process, with the memory component serving as the bridge between the agent's current experiences and its learning mechanism.

Sources: [rl/memory.py:116-119](), [rl/memory.py:120-144](), [rl/memory.py:171-239]()

## Episode Boundaries and State Construction

The `ignore_episode_boundaries` parameter controls how states are constructed when they would otherwise span episode boundaries:

- When `False` (default): States will not include observations from different episodes
- When `True`: States can include observations from the end of one episode and the beginning of another

This affects how the `get_recent_state` method constructs states:

```mermaid
flowchart TD
    subgraph "get_recent_state"
        start["Start with current observation"]
        loop["Loop through recent observations"]
        check["Check if observation is from different episode"]
        include["Include observation in state"]
        skip["Skip observation, pad with zeros"]
        complete["Return complete state"]
    end
    
    start --> loop
    loop --> check
    
    check --> |"Same episode OR ignore_episode_boundaries=True"| include
    check --> |"Different episode AND ignore_episode_boundaries=False"| skip
    
    include --> loop
    skip --> loop
    
    loop --> |"Window filled or no more observations"| complete
```

This feature is important for properly handling terminal states and ensuring that agents don't learn from invalid state transitions across episode boundaries.

Sources: [rl/memory.py:120-144](), [tests/rl/test_memory.py:43-109](), [tests/rl/test_memory.py:154-220]()

## Training Flag Functionality

The `training` flag in the `append` method allows for selective storage of experiences:

- When `True`: The experience is stored in memory for later sampling
- When `False`: The experience is processed for state construction but not stored

This is useful during evaluation or testing phases when you want to use the memory's state construction capabilities without adding new experiences to the replay buffer.

Sources: [rl/memory.py:116-119](), [rl/memory.py:241-258](), [tests/rl/test_memory.py:112-151]()

## Performance Considerations

The memory implementation in keras-rl includes several optimizations for performance:

1. `RingBuffer` uses `deque` with `maxlen` for efficient circular buffer operations
2. `sample_batch_indexes` uses `random.sample` instead of `np.random.choice` for better performance with large memory sizes
3. Separate buffers for different data types avoid storing redundant information

These optimizations are important for practical applications, as memory operations can become a bottleneck in reinforcement learning algorithms, especially with large replay buffers.

Sources: [rl/memory.py:14-42](), [rl/memory.py:45-83](), [rl/memory.py:166-169]()

## Summary

The memory system in keras-rl provides flexible and efficient implementations of experience replay, a core component of many modern reinforcement learning algorithms. The modular design allows different agent types to use appropriate memory implementations while sharing common functionality through the abstract base class.

Understanding how memory works is crucial for effectively using and extending the keras-rl library, as it directly affects how agents learn from their experiences.

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/policy.py](rl/policy.py)
- [rl/util.py](rl/util.py)

</details>



## Introduction to Policies

In keras-rl, policies are responsible for action selection within reinforcement learning agents. They determine how an agent chooses actions during training and evaluation, implementing the critical balance between exploration (trying new actions) and exploitation (choosing known good actions).

This document explains the policy framework and implementations available in keras-rl. For information about how policies are used within specific agents, see [Agents](#3).

Sources: [rl/policy.py:7-40]()

## Policy Architecture

The policy system is built around a simple abstract base class with concrete implementations for various action selection strategies. All policies must implement the `select_action` method which takes information about possible actions (typically Q-values) and returns the chosen action.

```mermaid
classDiagram
    class Policy {
        <<abstract>>
        +_set_agent(agent)
        +metrics_names(): list
        +metrics(): list
        +select_action(**kwargs)*
        +get_config(): dict
    }
    
    class EpsGreedyQPolicy {
        +eps: float
        +select_action(q_values): int
    }
    
    class GreedyQPolicy {
        +select_action(q_values): int
    }
    
    class BoltzmannQPolicy {
        +tau: float
        +clip: tuple
        +select_action(q_values): int
    }
    
    class SoftmaxPolicy {
        +select_action(nb_actions, probs): int
    }
    
    class LinearAnnealedPolicy {
        +inner_policy: Policy
        +attr: string
        +value_max: float
        +value_min: float
        +value_test: float
        +nb_steps: int
        +get_current_value(): float
        +select_action(**kwargs): int
    }
    
    class MaxBoltzmannQPolicy {
        +eps: float
        +tau: float
        +clip: tuple
        +select_action(q_values): int
    }
    
    class BoltzmannGumbelQPolicy {
        +C: float
        +action_counts: ndarray
        +select_action(q_values): int
    }
    
    Policy <|-- EpsGreedyQPolicy
    Policy <|-- GreedyQPolicy
    Policy <|-- BoltzmannQPolicy
    Policy <|-- SoftmaxPolicy
    Policy <|-- LinearAnnealedPolicy
    Policy <|-- MaxBoltzmannQPolicy
    Policy <|-- BoltzmannGumbelQPolicy
    LinearAnnealedPolicy o-- Policy: wraps
```

Sources: [rl/policy.py:7-40](), [rl/policy.py:43-118](), [rl/policy.py:120-356]()

## Base Policy Class

The `Policy` abstract base class defines the interface that all policies must implement:

```python
class Policy(object):
    """Abstract base class for all implemented policies.
    Each policy helps with selection of action to take on an environment.
    """
    # Associates the policy with an agent
    def _set_agent(self, agent):
        self.agent = agent
    
    # Returns metrics names (empty by default)
    @property
    def metrics_names(self):
        return []
    
    # Returns metric values (empty by default)
    @property
    def metrics(self):
        return []
    
    # Must be implemented by subclasses
    def select_action(self, **kwargs):
        raise NotImplementedError()
    
    # Returns configuration for serialization
    def get_config(self):
        return {}
```

Sources: [rl/policy.py:7-40]()

## Policy Types

### 1. Greedy Policies

#### GreedyQPolicy

The simplest policy that always selects the action with the highest Q-value. This is a pure exploitation policy with no exploration.

```python
# Usage example
from rl.policy import GreedyQPolicy
policy = GreedyQPolicy()
action = policy.select_action(q_values)  # Returns argmax(q_values)
```

Sources: [rl/policy.py:182-198]()

#### EpsGreedyQPolicy

The epsilon-greedy policy balances exploration and exploitation by:
- Taking a random action with probability `epsilon`
- Taking the best action (highest Q-value) with probability `1-epsilon`

This is the most common policy used during training for value-based methods like DQN.

```python
# Usage example
from rl.policy import EpsGreedyQPolicy
policy = EpsGreedyQPolicy(eps=0.1)  # 10% random actions
action = policy.select_action(q_values)
```

Sources: [rl/policy.py:141-179]()

### 2. Boltzmann Policies

#### BoltzmannQPolicy

Selects actions based on a probability distribution derived from Q-values. The temperature parameter `tau` controls the randomness of the distribution:
- Higher `tau`: More uniform distribution (more exploration)
- Lower `tau`: More concentrated on highest values (more exploitation)

```python
# Usage example
from rl.policy import BoltzmannQPolicy
policy = BoltzmannQPolicy(tau=1.0)
action = policy.select_action(q_values)
```

Sources: [rl/policy.py:201-239]()

#### MaxBoltzmannQPolicy

A hybrid policy that combines epsilon-greedy and Boltzmann approaches:
- With probability `epsilon`, uses Boltzmann policy
- With probability `1-epsilon`, uses Greedy policy

Sources: [rl/policy.py:242-290]()

#### BoltzmannGumbelQPolicy

Implements Boltzmann-Gumbel exploration (BGE) for Q-learning. This policy is designed to provide better exploration that adapts over time:
- Invariant to the mean of rewards (but not their variance)
- Adjusts exploration based on action selection counts
- Only available for training, not testing

Sources: [rl/policy.py:293-356]()

### 3. Softmax Policy

A simple policy that selects actions according to a provided probability distribution.

```python
# Usage example
from rl.policy import SoftmaxPolicy
policy = SoftmaxPolicy()
action = policy.select_action(nb_actions=3, probs=[0.2, 0.5, 0.3])
```

Sources: [rl/policy.py:120-139]()

### 4. LinearAnnealedPolicy

```mermaid
flowchart TD
    subgraph "LinearAnnealedPolicy"
        direction TB
        InitValue["Initialize with:
        - inner_policy
        - value_max
        - value_min
        - value_test
        - nb_steps"]
        
        GetValue["get_current_value()
        Linear annealing:
        f(x) = ax + b"]
        
        SelectAction["select_action()
        1. Update inner_policy parameter
        2. Call inner_policy.select_action()"]
        
        InitValue --> GetValue --> SelectAction
    end
    
    subgraph "Common Usage: Epsilon Annealing"
        EpsGreedy["EpsGreedyQPolicy
        with changing epsilon"]
        
        LinearAnnealed["LinearAnnealedPolicy
        wrapping EpsGreedyQPolicy"]
        
        Steps["Training steps
        0...nb_steps"]
        
        Epsilon["Epsilon value
        value_max...value_min"]
        
        Steps --"Linear decay"--> Epsilon
        Epsilon --"Updates"--> EpsGreedy
        LinearAnnealed --"Wraps"--> EpsGreedy
    end
```

A meta-policy that wraps another policy and linearly decreases a parameter of that policy over time. Most commonly used to decrease the exploration rate during training.

The most common usage is to wrap an `EpsGreedyQPolicy` and anneal the `eps` parameter from a high value (more exploration) to a low value (more exploitation) over the course of training.

```python
# Example: Linearly anneal epsilon from 1.0 to 0.1 over 1,000,000 steps
from rl.policy import LinearAnnealedPolicy, EpsGreedyQPolicy

inner_policy = EpsGreedyQPolicy()
policy = LinearAnnealedPolicy(
    inner_policy=inner_policy,
    attr='eps',  # The attribute to anneal
    value_max=1.0,  # Starting value
    value_min=0.1,  # Final value
    value_test=0.05,  # Value during testing
    nb_steps=1000000  # Steps over which to anneal
)
```

During training, the wrapped parameter (typically epsilon) will decrease linearly from `value_max` to `value_min` over `nb_steps` steps. During testing, the parameter will be set to `value_test`.

Sources: [rl/policy.py:43-118](), [rl/util.py:48-56]()

## Policy Selection Process

```mermaid
flowchart TD
    subgraph "Agent Action Selection Flow"
        direction LR
        Start["Agent needs to select action"]
        GetState["Get current state or Q-values"]
        SelectAction["policy.select_action()"]
        ApplyAction["Apply action to environment"]
        
        Start --> GetState --> SelectAction --> ApplyAction
    end
    
    subgraph "Policy Types and Strategies"
        direction TB
        EpsGreedy["EpsGreedyQPolicy
        Random action with prob ε
        Best action with prob 1-ε"]
        
        Greedy["GreedyQPolicy
        Always choose best action
        (argmax Q-values)"]
        
        Boltzmann["BoltzmannQPolicy
        Sample from softmax distribution
        P(a) ∝ exp(Q(a)/τ)"]
        
        BoltzmannGumbel["BoltzmannGumbelQPolicy
        Add Gumbel noise to Q-values
        Adjust based on action counts"]
        
        Annealed["LinearAnnealedPolicy
        Decrease parameter over time"]
    end
    
    SelectAction --> EpsGreedy
    SelectAction --> Greedy
    SelectAction --> Boltzmann
    SelectAction --> BoltzmannGumbel
    Annealed --> EpsGreedy
```

Sources: [rl/policy.py:7-40](), [rl/policy.py:141-179](), [rl/policy.py:182-198](), [rl/policy.py:201-239](), [rl/policy.py:293-356](), [rl/policy.py:43-118]()

## Exploration vs. Exploitation Balance

The primary purpose of policies in reinforcement learning is to balance exploration (trying new actions to discover better strategies) and exploitation (using known good actions to maximize rewards). Different policies handle this trade-off differently:

| Policy Type | Exploration Method | Exploration Control | Best Use Case |
|-------------|-------------------|---------------------|---------------|
| GreedyQPolicy | None | N/A | Testing after training is complete |
| EpsGreedyQPolicy | Random actions with probability ε | Epsilon parameter (0.0-1.0) | General training of value-based methods |
| LinearAnnealedPolicy | Varies over time | Annealing schedule | Gradually reducing exploration during training |
| BoltzmannQPolicy | Probability proportional to Q-values | Temperature parameter τ | When actions with similar values should have similar selection probabilities |
| MaxBoltzmannQPolicy | Combination of random and Boltzmann | Epsilon and temperature | Complex exploration requirements |
| BoltzmannGumbelQPolicy | Gumbel noise added to Q-values | C parameter | Advanced exploration that adapts based on action selection history |

Sources: [rl/policy.py:141-356]()

## Common Use Cases

### Training with Decreasing Exploration

```python
# Example: DQN with linearly decreasing epsilon
from rl.agents.dqn import DQNAgent
from rl.policy import LinearAnnealedPolicy, EpsGreedyQPolicy

# Create a policy with high initial exploration that decreases
policy = LinearAnnealedPolicy(
    EpsGreedyQPolicy(),
    attr='eps',
    value_max=1.0,  # Start with 100% random actions
    value_min=0.1,  # End with 10% random actions
    value_test=0.05,  # Use 5% random actions during testing
    nb_steps=1000000  # Anneal over 1M steps
)

# Create agent with this policy
dqn = DQNAgent(
    model=model,
    nb_actions=nb_actions,
    memory=memory,
    policy=policy,
    # Other parameters...
)
```

### Testing with Deterministic Policy

```python
# Example: Using a greedy policy for evaluation
from rl.agents.dqn import DQNAgent
from rl.policy import GreedyQPolicy

# Create agent with greedy policy for testing
dqn = DQNAgent(
    model=model,
    nb_actions=nb_actions,
    memory=memory,
    policy=training_policy,
    test_policy=GreedyQPolicy(),  # Deterministic policy for testing
    # Other parameters...
)
```

Sources: [rl/policy.py:43-118](), [rl/policy.py:182-198]()

## Implementing Custom Policies

To implement a custom policy, create a subclass of `Policy` and implement the `select_action` method:

```python
from rl.policy import Policy
import numpy as np

class MyCustomPolicy(Policy):
    def __init__(self, custom_param=0.5):
        super(MyCustomPolicy, self).__init__()
        self.custom_param = custom_param
    
    def select_action(self, q_values):
        """Implement your custom action selection logic here"""
        # Example: Select the best action with probability based on custom_param
        if np.random.random() < self.custom_param:
            return np.argmax(q_values)
        else:
            # Some other strategy
            return np.random.randint(0, len(q_values))
    
    def get_config(self):
        """Return configuration for serialization"""
        config = super(MyCustomPolicy, self).get_config()
        config['custom_param'] = self.custom_param
        return config
```

Ensure your policy can handle the necessary inputs for your agent type. For Q-learning agents, the policy typically receives Q-values and returns an action index.

Sources: [rl/policy.py:7-40]()

---

# Page: Callbacks

# Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/callbacks.py](rl/callbacks.py)

</details>



## Purpose and Overview

The callback system in keras-rl provides mechanisms for monitoring, visualizing, and controlling the reinforcement learning training process. Callbacks are objects that perform actions at various stages during agent training and testing, such as logging metrics, saving model checkpoints, rendering visualizations, or sending data to external monitoring platforms.

The callback system extends Keras' native callback functionality with reinforcement learning-specific events and methods to better handle the episodic nature of RL training.

```mermaid
graph TD
    subgraph "Callback Lifecycle"
        Train["on_train_begin"] --> |"For each episode"| EpBegin["on_episode_begin"]
        EpBegin --> |"For each step"| StepBegin["on_step_begin"]
        StepBegin --> ActionBegin["on_action_begin"]
        ActionBegin --> ActionEnd["on_action_end"]
        ActionEnd --> StepEnd["on_step_end"]
        StepEnd --> |"Last step?"| EpEnd["on_episode_end"]
        EpEnd --> |"More episodes?"| EpBegin
        EpEnd --> |"Training complete"| TrainEnd["on_train_end"]
    end
```

Sources: [rl/callbacks.py:16-42](), [rl/callbacks.py:45-102]()

## Core Callback Classes

### Base Classes

The keras-rl library provides two foundational callback classes:

1. **`Callback`**: Base class that extends Keras' `KerasCallback` with reinforcement learning-specific methods. It provides hooks for key events in the RL training process.

2. **`CallbackList`**: Container class that manages multiple callbacks, ensuring they all receive the appropriate events and data. It provides compatibility with standard Keras callbacks by mapping RL-specific methods to corresponding Keras methods.

```mermaid
classDiagram
    class KerasCallback {
        +on_epoch_begin()
        +on_epoch_end()
        +on_batch_begin()
        +on_batch_end()
        +on_train_begin()
        +on_train_end()
    }
    
    class Callback {
        +_set_env(env)
        +on_episode_begin(episode, logs)
        +on_episode_end(episode, logs)
        +on_step_begin(step, logs)
        +on_step_end(step, logs)
        +on_action_begin(action, logs)
        +on_action_end(action, logs)
    }
    
    class CallbackList {
        +callbacks: list
        +_set_env(env)
        +on_episode_begin(episode, logs)
        +on_episode_end(episode, logs)
        +on_step_begin(step, logs)
        +on_step_end(step, logs)
        +on_action_begin(action, logs)
        +on_action_end(action, logs)
    }
    
    KerasCallback <|-- Callback
    KerasCallbackList <|-- CallbackList
```

Sources: [rl/callbacks.py:16-42](), [rl/callbacks.py:45-102]()

### Key Method Mappings

The `CallbackList` class provides compatibility between RL-specific methods and standard Keras callbacks:

| RL Method | Keras Fallback |
|-----------|---------------|
| `on_episode_begin` | `on_epoch_begin` |
| `on_episode_end` | `on_epoch_end` |
| `on_step_begin` | `on_batch_begin` |
| `on_step_end` | `on_batch_end` |

This allows both Keras-native callbacks and keras-rl callbacks to work together seamlessly.

Sources: [rl/callbacks.py:52-90]()

## Logging Callbacks

keras-rl includes several built-in callbacks for logging training progress:

### TestLogger

A simple logger for testing phases that prints episode reward and step count after each episode completes.

Sources: [rl/callbacks.py:105-121]()

### TrainEpisodeLogger

A comprehensive training logger that tracks and reports detailed metrics after each episode, including:

- Duration of the episode
- Number of steps
- Steps per second
- Reward statistics (total, mean, min, max)
- Action statistics (mean, min, max)
- Observation statistics (mean, min, max)
- Custom agent metrics

This callback is useful for monitoring the agent's progress throughout training.

Sources: [rl/callbacks.py:123-216]()

### TrainIntervalLogger

Similar to `TrainEpisodeLogger`, but reports metrics at fixed intervals rather than after each episode. This is especially useful for long training sessions where episode-by-episode logging would be too verbose.

Sources: [rl/callbacks.py:219-292]()

### FileLogger

Saves training metrics to a JSON file, which can be used for later analysis or visualization. It can save at specified intervals or at the end of training.

Sources: [rl/callbacks.py:295-371]()

### WandbLogger

Integrates with Weights & Biases to send training metrics to their platform for visualization and experiment tracking.

Sources: [rl/callbacks.py:401-485]()

```mermaid
graph TD
    subgraph "Logging Callbacks"
        TL["TestLogger"]
        TEL["TrainEpisodeLogger"]
        TIL["TrainIntervalLogger"]
        FL["FileLogger"]
        WL["WandbLogger"]
    end
    
    subgraph "Output Destinations"
        Console["Console Output"]
        File["JSON File"]
        WandB["Weights & Biases Platform"]
    end
    
    TL --> Console
    TEL --> Console
    TIL --> Console
    FL --> File
    WL --> WandB
```

Sources: [rl/callbacks.py:105-485]()

## Visualization and Checkpointing

### Visualizer

The `Visualizer` callback renders the environment after each action, providing a visual representation of the agent's behavior during training or testing.

Sources: [rl/callbacks.py:373-377]()

### ModelIntervalCheckpoint

Saves the model weights at specified intervals during training. This is crucial for long training sessions to ensure progress isn't lost and to allow resuming training from saved checkpoints.

Sources: [rl/callbacks.py:379-398]()

## Callback Data Flow

The following diagram illustrates how information flows between agents, callbacks, and various outputs during training:

```mermaid
flowchart TD
    subgraph "Agent Training Process"
        Agent["Agent"] --> |"Logs, metrics"| CB["CallbackList"]
        CB --> |"Distributes to"| Callbacks
    end
    
    subgraph "Callbacks"
        Callbacks["All Callbacks"] --> Log["Logging Callbacks"]
        Callbacks --> Visual["Visualizer"]
        Callbacks --> Checkpoint["ModelIntervalCheckpoint"]
    end
    
    subgraph "Outputs"
        Log --> Console["Console"]
        Log --> Files["JSON Files"]
        Log --> WandB["Weights & Biases"]
        Visual --> Render["Environment Rendering"]
        Checkpoint --> Weights["Model Weights Files"]
    end
```

Sources: [rl/callbacks.py:16-485]()

## Common Uses and Examples

### Monitoring Training Progress

The built-in logging callbacks provide comprehensive monitoring of training progress. For example, `TrainEpisodeLogger` displays detailed statistics after each episode, including:

- Episode number and duration
- Steps per second (training speed)
- Episode reward (total, mean, min, max)
- Action and observation statistics
- Custom agent metrics

This information helps track the agent's learning progress and identify potential issues.

Sources: [rl/callbacks.py:123-216]()

### Saving Training History

The `FileLogger` saves training metrics to a JSON file, which can be useful for:
- Post-training analysis
- Comparing different training runs
- Creating custom visualizations

Sources: [rl/callbacks.py:295-371]()

### Checkpointing Models

The `ModelIntervalCheckpoint` callback saves model weights at regular intervals, which is crucial for:
- Resuming training if interrupted
- Comparing model performance at different training stages
- Selecting the best-performing model

Sources: [rl/callbacks.py:379-398]()

### Integration with External Tools

The `WandbLogger` integrates with Weights & Biases to provide advanced experiment tracking and visualization capabilities. This allows for:
- Comparing multiple training runs
- Sharing results with team members
- Creating dashboards and reports

Sources: [rl/callbacks.py:401-485]()

## Custom Callbacks

To create a custom callback, extend the `Callback` class and override the methods for the events you want to handle. The most commonly overridden methods are:

- `on_episode_end`: Called after each episode completes
- `on_step_end`: Called after each step completes
- `on_train_begin`/`on_train_end`: Called at the beginning/end of training

Custom callbacks can be used for various purposes, such as:
- Implementing custom logging formats
- Adding early stopping functionality
- Adjusting learning parameters during training
- Integrating with other monitoring or visualization tools

Sources: [rl/callbacks.py:16-42]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/common/cmd_util.py](rl/common/cmd_util.py)
- [rl/common/misc_util.py](rl/common/misc_util.py)
- [rl/common/vec_env/__init__.py](rl/common/vec_env/__init__.py)
- [rl/common/vec_env/subproc_env_vec.py](rl/common/vec_env/subproc_env_vec.py)
- [rl/core.py](rl/core.py)

</details>



## Overview

This document describes the environment abstractions in keras-rl and the vectorized environment system. Environments represent the world that the reinforcement learning agents interact with, providing observations and rewards based on agent actions. In keras-rl, environments follow the OpenAI Gym interface specification while also providing additional functionality for running multiple environments in parallel through vectorization.

For information about agents that interact with these environments, see [Agents](#3).

## Environment Interface

The core of the environment system is the abstract `Env` class, which defines the interface that all environments must implement.

```mermaid
classDiagram
    class "Env" {
        <<abstract>>
        +reward_range: tuple
        +action_space: Space
        +observation_space: Space
        +step(action): tuple
        +reset(): observation
        +render(mode, close): None
        +close(): None
        +seed(seed): list
        +configure(*args, **kwargs): None
    }
    
    class "Space" {
        <<abstract>>
        +sample(seed): object
        +contains(x): boolean
    }
    
    "Env" --> "Space" : has
    
    class "Agent" {
        <<abstract>>
        +forward(observation): action
        +backward(reward, terminal): metrics
        +fit(env, nb_steps): History
        +test(env, nb_episodes): History
    }
    
    "Agent" --> "Env" : interacts with
```

Sources: [rl/core.py:624-706]()

The `Env` class provides an interface compatible with OpenAI Gym with the following key methods:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `step(action)` | Execute action and return next state | `(observation, reward, done, info)` |
| `reset()` | Reset environment to initial state | `observation` |
| `render(mode='human', close=False)` | Render the environment | Depends on mode |
| `close()` | Clean up environment resources | None |
| `seed(seed=None)` | Set random seed for reproducibility | List of seeds |

Each environment also defines its observation and action spaces, which are instances of the abstract `Space` class. These spaces define the format of the observations and actions, and provide methods for sampling and checking validity.

## Vectorized Environments

Vectorized environments allow running multiple environment instances in parallel, which can significantly speed up training by collecting more experience per wall-clock time.

```mermaid
graph TD
    subgraph "Agent"
        Training["Training Loop"]
    end
    
    subgraph "VecEnv"
        Step["step(actions)"]
        StepAsync["step_async(actions)"]
        StepWait["step_wait()"]
        Reset["reset()"]
        
        Step --> StepAsync
        Step --> StepWait
    end
    
    subgraph "Multiple Environments"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        EnvN["Environment N..."]
    end
    
    Training --> Step
    Training --> Reset
    StepAsync --> Env1
    StepAsync --> Env2
    StepAsync --> Env3
    StepAsync --> EnvN
    Env1 --> StepWait
    Env2 --> StepWait
    Env3 --> StepWait
    EnvN --> StepWait
    Reset --> Env1
    Reset --> Env2
    Reset --> Env3
    Reset --> EnvN
```

Sources: [rl/common/vec_env/__init__.py:3-65]()

### VecEnv Abstract Class

The `VecEnv` abstract class defines the interface for vectorized environments:

```mermaid
classDiagram
    class "VecEnv" {
        <<abstract>>
        +num_envs: int
        +observation_space: Space
        +action_space: Space
        +reset(): array
        +step_async(actions): None
        +step_wait(): tuple
        +step(actions): tuple
        +close(): None
        +seed(i): None
    }
    
    class "Env" {
        <<abstract>>
    }
    
    "VecEnv" --> "Env" : wraps multiple
```

Sources: [rl/common/vec_env/__init__.py:3-65]()

The key methods of `VecEnv` are:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `reset()` | Reset all environments | Array of observations |
| `step_async(actions)` | Start execution of actions across all environments | None |
| `step_wait()` | Wait for all steps to complete | `(observations, rewards, dones, infos)` |
| `step(actions)` | Combination of `step_async` and `step_wait` | `(observations, rewards, dones, infos)` |
| `close()` | Clean up all environments | None |
| `seed(i)` | Set seeds for all environments | None |

The `VecEnv` interface separates the action submission (`step_async`) from waiting for results (`step_wait`), enabling asynchronous operation if needed.

### SubprocVecEnv Implementation

The `SubprocVecEnv` class is a concrete implementation of `VecEnv` that runs each environment in a separate subprocess for true parallelism.

```mermaid
graph TD
    subgraph "Main Process"
        Sub["SubprocVecEnv"]
        RemoteMain1["Remote 1"]
        RemoteMain2["Remote 2"]
        RemoteMainN["Remote N..."]
    end
    
    subgraph "Subprocess 1"
        Worker1["worker function"]
        RemoteWorker1["Worker Remote 1"]
        EnvInstance1["Environment Instance"]
    end
    
    subgraph "Subprocess 2"
        Worker2["worker function"]
        RemoteWorker2["Worker Remote 2"]
        EnvInstance2["Environment Instance"]
    end
    
    subgraph "Subprocess N"
        WorkerN["worker function"]
        RemoteWorkerN["Worker Remote N"]
        EnvInstanceN["Environment Instance"]
    end
    
    Sub --> RemoteMain1
    Sub --> RemoteMain2
    Sub --> RemoteMainN
    
    RemoteMain1 ---|"Pipe"| RemoteWorker1
    RemoteMain2 ---|"Pipe"| RemoteWorker2
    RemoteMainN ---|"Pipe"| RemoteWorkerN
    
    Worker1 --> RemoteWorker1
    Worker2 --> RemoteWorker2
    WorkerN --> RemoteWorkerN
    
    Worker1 --> EnvInstance1
    Worker2 --> EnvInstance2
    WorkerN --> EnvInstanceN
```

Sources: [rl/common/vec_env/subproc_env_vec.py:8-97]()

Key characteristics of `SubprocVecEnv`:

1. Creates a separate Python subprocess for each environment
2. Uses pipes (`multiprocessing.Pipe`) for communication between the main process and subprocesses
3. Each subprocess runs a `worker` function that handles commands sent from the main process
4. Commands include: 'step', 'reset', 'render', 'close', 'get_spaces', and 'seed'
5. Provides full parallelism for stepping through environments simultaneously

The implementation details include:

1. During initialization, `SubprocVecEnv` creates pipes and launches subprocesses.
2. The `step_async` method sends the command 'step' along with actions to each environment.
3. The `step_wait` method collects results from all subprocesses and stacks them.
4. The `reset` method sends the 'reset' command to all environments and collects the initial observations.

## Creating and Using Environments

The `make_gym_env` utility function provides a convenient way to create vectorized environments:

```python
from rl.common.cmd_util import make_gym_env

# Create a vectorized environment with 4 instances of CartPole-v1
env = make_gym_env(env_id='CartPole-v1', num_env=4, seed=123)

# Reset all environments
observations = env.reset()

# Take a random action in each environment
actions = [env.action_space.sample() for _ in range(env.num_envs)]
observations, rewards, dones, infos = env.step(actions)

# Close all environments
env.close()
```

Sources: [rl/common/cmd_util.py:7-22]()

## Integration with Agents

Environments are used by agents during both training and testing phases:

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    
    Note over A, E: Training (fit method)
    A->>E: reset()
    E->>A: initial observation
    
    loop For each step
        A->>A: forward(observation)
        A->>E: step(action)
        E->>A: observation, reward, done, info
        A->>A: backward(reward, done)
        
        alt if done
            E->>E: reset()
        end
    end
    
    Note over A, E: Testing (test method)
    A->>E: reset()
    E->>A: initial observation
    
    loop For each episode
        A->>A: forward(observation)
        A->>E: step(action)
        E->>A: observation, reward, done, info
        
        alt if done
            E->>E: reset()
        end
    end
```

Sources: [rl/core.py:55-414]()

During agent training (the `fit` method), the agent interacts with the environment in a loop:

1. The environment is reset to get the initial observation
2. The agent selects an action based on the observation
3. The environment executes the action and returns the next observation, reward, done flag, and info
4. The agent learns from this experience
5. If the episode is done, the environment is reset

The testing procedure (`test` method) is similar but doesn't include the learning step.

## Conclusion

The environment system in keras-rl provides a flexible interface for RL agents to interact with various environments. The compatibility with OpenAI Gym allows for easy integration with a wide range of pre-built environments. The vectorized environment system enhances performance by running multiple environments in parallel during training, significantly reducing training time for complex tasks.

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/pendulum.gif](assets/pendulum.gif)
- [docs/templates/agents/overview.md](docs/templates/agents/overview.md)
- [rl/agents/__init__.py](rl/agents/__init__.py)
- [rl/core.py](rl/core.py)

</details>



Agents are the core components of the keras-rl reinforcement learning framework. They represent the decision-making entity that interacts with an environment, observes states, selects actions, and learns from the feedback received. This document provides an overview of the agent architecture, available implementations, common API, and training workflow in keras-rl.

For information about specific agent implementations like DQN or DDPG, see their respective pages ([DQN Agent](#3.1), [DDPG Agent](#3.2)).

## Agent Architecture

The keras-rl agent system is built around the abstract `Agent` class defined in `rl/core.py`. This class establishes the common interface that all reinforcement learning algorithms must implement, allowing for a consistent API across different agent types.

### Class Hierarchy

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +processor: Processor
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

Sources: [rl/core.py:18-44](), [rl/agents/__init__.py:1-6]()

## Agent Abstract Base Class

The `Agent` class defines several abstract methods that must be implemented by any concrete agent:

- `forward(observation)`: Takes an observation from the environment and returns the action to be taken
- `backward(reward, terminal)`: Updates the agent after having executed an action based on the reward received
- `compile(optimizer, metrics)`: Configures the agent for training
- `load_weights(filepath)` and `save_weights(filepath)`: Handles model persistence
- `layers`: Property that returns all layers of the underlying model(s)

Additionally, the `Agent` class provides concrete implementations of:

- `fit(env, nb_steps, callbacks)`: Trains the agent on an environment
- `test(env, nb_episodes, callbacks)`: Tests the agent on an environment
- `reset_states()`: Resets internal states after an episode is completed

Sources: [rl/core.py:18-44](), [rl/core.py:421-482]()

## Available Agents

keras-rl implements several state-of-the-art deep reinforcement learning algorithms:

| Agent | Implementation | Observation Space | Action Space |
|-------|---------------|-------------------|--------------|
| DQN | `rl.agents.DQNAgent` | Discrete or Continuous | Discrete |
| DDPG | `rl.agents.DDPGAgent` | Discrete or Continuous | Continuous |
| NAF | `rl.agents.NAFAgent` | Discrete or Continuous | Continuous |
| CEM | `rl.agents.CEMAgent` | Discrete or Continuous | Discrete |
| SARSA | `rl.agents.SARSAAgent` | Discrete or Continuous | Discrete |

### DQN Agent

Deep Q-Network (DQN) agent implements the Q-learning algorithm with neural networks. It learns the Q-function that maps state-action pairs to expected rewards.

Key features:
- Target network for stable learning
- Experience replay buffer
- Optional Double DQN implementation
- Optional Dueling Network architecture

### DDPG Agent

Deep Deterministic Policy Gradient (DDPG) agent combines ideas from DQN with deterministic policy gradients for continuous control tasks.

Key features:
- Actor-critic architecture
- Separate target networks for actor and critic
- Experience replay buffer
- Noise process for exploration

### NAF Agent

Normalized Advantage Function (NAF) agent, also called Continuous DQN, extends Q-learning to continuous action spaces.

Key features:
- Parameterizes Q-function to allow analytical maximization
- Separate networks for value, advantage, and policy
- Target networks for stability
- Experience replay buffer

### SARSA Agent

State-Action-Reward-State-Action (SARSA) agent implements an on-policy temporal difference learning algorithm.

Key features:
- On-policy learning (uses the actual action taken)
- Simpler implementation than DQN
- Uses the same policy for training and action selection

### CEM Agent

Cross-Entropy Method (CEM) agent implements a derivative-free optimization algorithm.

Key features:
- No gradient information required
- Samples parameter space and selects best performers
- Episode parameter memory stores complete episodes

Sources: [docs/templates/agents/overview.md:1-10](), [README.md:29-35](), [rl/agents/__init__.py:1-6]()

## Agent Training Workflow

The training process in keras-rl follows the standard reinforcement learning loop, with the agent interacting with an environment over time.

### Agent-Environment Interaction

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Policy
    participant Environment
    participant Memory
    participant Model
    
    User->>Agent: fit(env, nb_steps)
    
    loop For each step
        Agent->>Environment: reset() (first step of episode)
        Environment->>Agent: initial observation
        
        Agent->>Agent: forward(observation)
        Note over Agent: Uses policy to select action
        
        Agent->>Environment: step(action)
        Environment->>Agent: observation, reward, done, info
        
        Agent->>Agent: backward(reward, terminal=done)
        Note over Agent: Updates internal state based on experience
        
        Agent->>Memory: append(observation, action, reward, done)
        
        opt If training condition met
            Agent->>Memory: sample(batch_size)
            Memory->>Agent: experiences
            Agent->>Model: train on experiences
        end
        
        opt If done
            Agent->>Agent: reset_states()
        end
    end
```

The training workflow is implemented in the `fit` method of the `Agent` class. The key steps are:

1. The agent gets an initial observation from the environment
2. For each step:
   - The agent selects an action using its policy
   - The environment executes the action and returns a new observation, reward, and done flag
   - The agent updates its internal state based on the experience
   - The experience is stored in memory for later replay
   - If a training condition is met, the agent samples experiences from memory and trains its model
   - If the episode is done, the agent resets its internal states

Sources: [rl/core.py:57-248]()

## Common Agent API

All agents in keras-rl share a common API, allowing users to easily switch between different algorithms.

### Key Methods

- `compile(optimizer, metrics=[])`: Configures the agent for training with the specified optimizer and metrics
- `fit(env, nb_steps, callbacks=None)`: Trains the agent on the environment for a specified number of steps
- `test(env, nb_episodes, callbacks=None)`: Tests the agent on the environment for a specified number of episodes
- `forward(observation)`: Takes an observation and returns an action (internal method)
- `backward(reward, terminal)`: Updates the agent based on reward (internal method)
- `save_weights(filepath, overwrite=False)`: Saves agent weights to disk
- `load_weights(filepath)`: Loads agent weights from disk

### Typical Usage Pattern

```python
# Create an agent (example with DQN)
agent = DQNAgent(model=model, policy=policy, memory=memory)

# Configure the agent
agent.compile(optimizer='adam', metrics=['mae'])

# Train the agent
agent.fit(env, nb_steps=50000, visualize=False, verbose=2)

# Test the agent
agent.test(env, nb_episodes=10, visualize=True)

# Save the weights
agent.save_weights('dqn_weights.h5f')
```

This pattern is consistent across all agent implementations in keras-rl, allowing for easy experimentation with different algorithms.

Sources: [rl/core.py:57-248](), [rl/core.py:250-414](), [rl/core.py:446-470]()

## Agent Components and Dependencies

```mermaid
graph TD
    Agent[Agent] --> |uses| Policy[Policy]
    Agent --> |uses| Memory[Memory]
    Agent --> |uses| Processor[Processor]
    Agent --> |interacts with| Environment[Environment]
    Agent --> |uses| Models[Neural Networks]
    Agent --> |uses| Callbacks[Callbacks]
    
    DQN[DQNAgent] -->|implements| Agent
    DDPG[DDPGAgent] -->|implements| Agent
    NAF[NAFAgent] -->|implements| Agent
    SARSA[SARSAAgent] -->|implements| Agent
    CEM[CEMAgent] -->|implements| Agent
    
    Memory -->|types| SequentialMemory
    Memory -->|types| EpisodeParameterMemory
    
    Policy -->|types| EpsGreedyQPolicy
    Policy -->|types| BoltzmannQPolicy
    Policy -->|types| GreedyQPolicy
    
    subgraph "External Dependencies"
        Keras
        OpenAI_Gym[OpenAI Gym]
    end
    
    Models -.-> Keras
    Environment -.-> OpenAI_Gym
```

Sources: [rl/core.py:18-44](), [rl/agents/__init__.py:1-6]()

## Summary

The agent system in keras-rl provides a flexible and unified interface for implementing reinforcement learning algorithms. By inheriting from the abstract `Agent` class, different implementations can share a common API while providing specialized functionality for different types of problems.

The available agents cover a variety of reinforcement learning approaches:
- Value-based methods (DQN, NAF)
- Policy gradient methods (DDPG)
- On-policy methods (SARSA)
- Derivative-free optimization (CEM)

This diversity allows users to select the appropriate algorithm for their specific problem, whether it involves discrete or continuous action spaces.

Sources: [rl/core.py:18-44](), [README.md:29-35](), [rl/agents/__init__.py:1-6]()

---

# Page: DQN Agent

# DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/duel_dqn_cartpole.py](examples/duel_dqn_cartpole.py)
- [examples/sarsa_cartpole.py](examples/sarsa_cartpole.py)
- [rl/agents/dqn.py](rl/agents/dqn.py)
- [tests/integration/test_discrete.py](tests/integration/test_discrete.py)

</details>



## Purpose and Scope

This document details the Deep Q-Network (DQN) agent implementation in the keras-rl library. The DQN agent implements the reinforcement learning algorithm introduced by Mnih et al. (2013, 2015) for discrete action spaces, along with its variants like Double DQN and Dueling DQN. For information about agents for continuous action spaces, see [DDPG Agent](#3.2) and [NAF Agent](#3.3).

## Overview

The DQN agent uses a neural network to approximate Q-values (expected future rewards) for state-action pairs. It includes several enhancements to the basic Q-learning algorithm, including experience replay and the use of a target network to improve stability.

```mermaid
graph TD
    subgraph "DQN Architecture"
        Agent["Agent<br>(Abstract Base Class)"] --> AbstractDQN["AbstractDQNAgent<br>(Abstract Class)"]
        AbstractDQN --> DQN["DQNAgent<br>(Concrete Implementation)"]
    end

    subgraph "Key Components"
        DQN --> |"uses"| Model["Neural Network Model<br>(Q-function approximator)"]
        DQN --> |"uses"| Memory["SequentialMemory<br>(Experience Replay Buffer)"]
        DQN --> |"uses"| Policy["Policy<br>(e.g., EpsGreedyQPolicy)"]
        DQN --> |"creates"| TargetModel["Target Network<br>(Stability improvement)"]
    end

    subgraph "Variants"
        DQN --> |"can enable"| DoubleDQN["Double DQN<br>(Reduces overestimation)"]
        DQN --> |"can enable"| DuelingDQN["Dueling DQN<br>(Separate advantage/value)"]
    end
```

Sources: [rl/agents/dqn.py:17-88](), [rl/agents/dqn.py:89-371]()

## Implementation Details

### Class Structure

The `DQNAgent` class inherits from `AbstractDQNAgent`, which provides common functionality for DQN-style agents. The `AbstractDQNAgent` class in turn inherits from the base `Agent` class.

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +forward(observation)
        +backward(reward, terminal)
        +compile(optimizer, metrics)
        +fit(env, nb_steps)
        +test(env, nb_episodes)
    }
    
    class AbstractDQNAgent {
        <<abstract>>
        +nb_actions: int
        +gamma: float
        +batch_size: int
        +memory: Memory
        +target_model_update: float/int
        +process_state_batch(batch)
        +compute_batch_q_values(state_batch)
        +compute_q_values(state)
    }
    
    class DQNAgent {
        +model: Model
        +target_model: Model
        +policy: Policy
        +test_policy: Policy
        +enable_double_dqn: bool
        +enable_dueling_network: bool
        +dueling_type: string
        +forward(observation)
        +backward(reward, terminal)
        +compile(optimizer, metrics)
    }
    
    Agent <|-- AbstractDQNAgent
    AbstractDQNAgent <|-- DQNAgent
```

Sources: [rl/agents/dqn.py:17-88](), [rl/agents/dqn.py:89-371]()

### Key Parameters

The `DQNAgent` constructor accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | Keras Model | Neural network that approximates Q-values |
| `nb_actions` | int | Number of possible actions in the environment |
| `memory` | Memory | Buffer to store and sample experiences (typically `SequentialMemory`) |
| `policy` | Policy | Action selection policy (default: `EpsGreedyQPolicy`) |
| `test_policy` | Policy | Policy used during testing (default: `GreedyQPolicy`) |
| `gamma` | float | Discount factor for future rewards (default: 0.99) |
| `batch_size` | int | Number of samples per training batch (default: 32) |
| `nb_steps_warmup` | int | Number of steps before starting training (default: 1000) |
| `train_interval` | int | Number of steps between training updates (default: 1) |
| `memory_interval` | int | Number of steps between memory updates (default: 1) |
| `target_model_update` | float/int | Target model update strategy (default: 10000) |
| `enable_double_dqn` | bool | Whether to use Double DQN algorithm (default: False) |
| `enable_dueling_network` | bool | Whether to use Dueling network architecture (default: False) |
| `dueling_type` | str | Type of dueling architecture: 'avg', 'max', or 'naive' (default: 'avg') |

Sources: [rl/agents/dqn.py:89-105](), [rl/agents/dqn.py:20-48]()

## DQN Variants

### Standard DQN

The standard DQN algorithm uses a single neural network to approximate Q-values and a separate target network to improve training stability. The target network is periodically updated with the weights from the main network.

### Double DQN

Double DQN addresses the overestimation problem in Q-learning by decoupling the action selection and evaluation steps:

1. The main network selects the best action for the next state
2. The target network evaluates the Q-value of that action

This is enabled by setting `enable_double_dqn=True` when creating the agent.

```mermaid
graph TD
    subgraph "Standard DQN"
        S1["State(t+1)"] --> TN1["Target Network"]
        TN1 --> |"max Q-value"| Q1["Q(s(t+1), a)"]
    end
    
    subgraph "Double DQN"
        S2["State(t+1)"] --> MN["Main Network"]
        S2 --> TN2["Target Network"]
        MN --> |"argmax (action selection)"| A["a = argmax Q(s(t+1), a)"]
        A --> Q2["Q-value for selected action"]
        TN2 --> |"Q-value evaluation"| Q2
    end
```

Sources: [rl/agents/dqn.py:280-300]()

### Dueling DQN

Dueling DQN uses a special network architecture that separately estimates:

1. The state value function V(s)
2. The advantage function A(s,a)

These are then combined to produce Q-values. This architecture can lead to better policy evaluation, especially when there are many actions to choose from. It's enabled by setting `enable_dueling_network=True`.

```mermaid
graph TD
    subgraph "Standard DQN Architecture"
        Input1["Input (State)"] --> Hidden1["Hidden Layers"]
        Hidden1 --> Output1["Output Layer<br>(Q-values for each action)"]
    end
    
    subgraph "Dueling DQN Architecture"
        Input2["Input (State)"] --> Hidden2["Hidden Layers"]
        Hidden2 --> ValueStream["Value Stream<br>(V(s))"]
        Hidden2 --> AdvStream["Advantage Stream<br>(A(s,a))"]
        ValueStream --> Combine["Combining Layer"]
        AdvStream --> Combine
        Combine --> Output2["Output Layer<br>(Q-values for each action)"]
    end
```

Sources: [rl/agents/dqn.py:117-141]()

## Training Process

The training process of the DQN agent follows these steps:

1. **Initialization**: The agent is initialized with a model, memory, and policy
2. **Compilation**: The agent is compiled with an optimizer and metrics
3. **Training**:
   - Collect experiences by interacting with the environment
   - Store experiences in replay memory
   - Sample batches of experiences from memory
   - Update the Q-network
   - Periodically update the target network

```mermaid
sequenceDiagram
    participant Agent as DQNAgent
    participant Env as Environment
    participant Memory as Experience Replay
    participant Model as Q-Network
    participant Target as Target Network
    
    Note over Agent,Target: Initialization Phase
    Agent->>Agent: Initialize(model, memory, policy)
    Agent->>Agent: Compile(optimizer, metrics)
    
    Note over Agent,Target: Training Loop
    loop For each step in training
        Agent->>Env: Take action (forward method)
        Env->>Agent: Return next state, reward, done
        Agent->>Memory: Store experience (backward method)
        
        opt If warmup period completed & train interval reached
            Agent->>Memory: Sample batch of experiences
            Agent->>Model: Update Q-network
        end
        
        opt If target_model_update interval reached
            Agent->>Target: Update target network
        end
    end
```

Sources: [rl/agents/dqn.py:167-205](), [rl/agents/dqn.py:225-333]()

### Forward Method

The `forward` method selects actions based on the current state:

1. Get the most recent state from memory
2. Compute Q-values for the state
3. Select an action using the policy (during training) or test_policy (during testing)
4. Store the selected action and observation for later use

Sources: [rl/agents/dqn.py:225-238]()

### Backward Method

The `backward` method updates the agent based on rewards received:

1. Store the experience (state, action, reward, next state) in memory
2. If in training mode and warmup period is completed:
   - Sample a batch of experiences from memory
   - Process states and compute target Q-values
   - Update the model weights
3. Periodically update the target model

Sources: [rl/agents/dqn.py:240-333]()

## Example Usage

Here's how to create and use a DQN agent:

### Basic DQN

```python
# Create model
model = Sequential()
model.add(Flatten(input_shape=(1,) + env.observation_space.shape))
model.add(Dense(16))
model.add(Activation('relu'))
model.add(Dense(nb_actions))
model.add(Activation('linear'))

# Create memory and policy
memory = SequentialMemory(limit=50000, window_length=1)
policy = EpsGreedyQPolicy()

# Create and compile agent
dqn = DQNAgent(model=model, nb_actions=nb_actions, memory=memory, 
               nb_steps_warmup=10, target_model_update=1e-2, policy=policy)
dqn.compile(Adam(lr=1e-3), metrics=['mae'])

# Train and test
dqn.fit(env, nb_steps=50000, visualize=False, verbose=2)
dqn.test(env, nb_episodes=5, visualize=True)
```

Sources: [tests/integration/test_discrete.py:15-38]()

### Double DQN

Enable Double DQN by setting `enable_double_dqn=True`:

```python
dqn = DQNAgent(model=model, nb_actions=nb_actions, memory=memory,
               nb_steps_warmup=50, target_model_update=1e-1, 
               policy=policy, enable_double_dqn=True)
```

Sources: [tests/integration/test_discrete.py:41-64]()

### Dueling DQN

Enable Dueling network architecture by setting `enable_dueling_network=True` and specifying `dueling_type`:

```python
dqn = DQNAgent(model=model, nb_actions=nb_actions, memory=memory,
               nb_steps_warmup=10, enable_dueling_network=True, 
               dueling_type='avg', target_model_update=1e-2, policy=policy)
```

Sources: [examples/duel_dqn_cartpole.py:42-43](), [tests/integration/test_discrete.py:90-112]()

## Implementation Details

### Target Network Updates

The DQN agent supports two methods for updating the target network:

1. **Hard updates**: The target network is completely replaced with the current model weights periodically (when `target_model_update` is an integer representing the update frequency)
2. **Soft updates**: The target network is gradually updated using a weighted average with the current model weights (when `target_model_update` is a float between 0 and 1 representing the update rate)

Sources: [rl/agents/dqn.py:25-33](), [rl/agents/dqn.py:176-179](), [rl/agents/dqn.py:331-332](), [rl/agents/dqn.py:222-223]()

### Loss Function

The DQN agent uses a Huber loss (also known as smooth L1 loss) with clipping to provide robustness against outliers. The loss is applied only to the Q-values of actions that were taken, using a mask to zero out the loss for other actions.

Sources: [rl/agents/dqn.py:181-202]()

## Performance Metrics

The DQN agent tracks several metrics during training:

1. **Mean Q-value**: The average of the maximum Q-value across all actions for each state in the batch
2. **Episode reward**: The total reward accumulated during an episode
3. **Policy metrics**: Any metrics provided by the policy
4. **Processor metrics**: Any metrics provided by the processor (if used)

Sources: [rl/agents/dqn.py:13-14](), [rl/agents/dqn.py:168](), [rl/agents/dqn.py:336-350]()

---

# Page: DDPG Agent

# DDPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sources/agents/cem.md](docs/sources/agents/cem.md)
- [docs/sources/agents/ddpg.md](docs/sources/agents/ddpg.md)
- [docs/sources/agents/dqn.md](docs/sources/agents/dqn.md)
- [rl/agents/ddpg.py](rl/agents/ddpg.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) agent implementation in the keras-rl library. DDPG is an off-policy reinforcement learning algorithm designed for continuous action spaces. Unlike DQN which works with discrete action spaces (see [DQN Agent](3.1)), DDPG can handle environments where actions are represented as continuous values (e.g., control problems like robotics).

## Introduction to DDPG

DDPG combines the policy gradient approach with deep Q-learning techniques. It simultaneously learns:

1. A deterministic policy (actor) that specifies the optimal action in a given state
2. A Q-function (critic) that evaluates how good the actions are

The algorithm was introduced by Lillicrap et al. in 2015 and is particularly effective for physical control problems with continuous action spaces.

Sources: [rl/agents/ddpg.py:19-21](), [docs/sources/agents/ddpg.md:11-13]()

## Architecture Overview

```mermaid
graph TD
    subgraph "DDPGAgent Components"
        State["State Observation"] --> Actor["Actor Network"]
        Actor --> Action["Action"]
        State --> Critic["Critic Network"]
        Action --> Critic
        Critic --> QValue["Q-Value"]
        
        State --> TargetActor["Target Actor Network"]
        TargetActor --> TargetAction["Target Action"]
        State --> TargetCritic["Target Critic Network"]
        TargetAction --> TargetCritic
        TargetCritic --> TargetQValue["Target Q-Value"]
        
        Actor -.->|"Soft/Hard Update"| TargetActor
        Critic -.->|"Soft/Hard Update"| TargetCritic
        
        RandomProcess["Random Process (Exploration)"] --> Action
        
        Experience["Experience Tuple<br>(s, a, r, s', done)"] --> ReplayBuffer["Replay Buffer<br>(Memory)"]
        ReplayBuffer --> |"Sample Batch"| Training["Training Process"]
        Training --> Actor
        Training --> Critic
    end
```

The DDPG agent consists of several key components:
- Actor and critic networks with their corresponding target networks
- Replay buffer (memory) for experience storage and sampling
- Random process for exploration in the action space

Sources: [rl/agents/ddpg.py:22-316]()

## Implementation Details

### Class Structure

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +forward(observation)
        +backward(reward, terminal)
        +compile(optimizer, metrics)
        +fit(env, nb_steps)
        +test(env, nb_episodes)
        +load_weights(filepath)
        +save_weights(filepath)
    }
    
    class DDPGAgent {
        +actor: Model
        +critic: Model
        +target_actor: Model
        +target_critic: Model
        +memory: Memory
        +random_process: RandomProcess
        +nb_actions: int
        +gamma: float
        +batch_size: int
        +compile(optimizer, metrics)
        +select_action(state)
        +forward(observation)
        +backward(reward, terminal)
        +update_target_models_hard()
    }
    
    Agent <|-- DDPGAgent
```

The `DDPGAgent` class inherits from the abstract `Agent` class and implements its required methods while adding DDPG-specific functionality.

Sources: [rl/agents/ddpg.py:22-38]()

### Key Parameters

The `DDPGAgent` constructor accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| nb_actions | int | Number of actions in the continuous action space |
| actor | Keras Model | Network that maps states to actions |
| critic | Keras Model | Network that maps (state, action) pairs to Q-values |
| critic_action_input | Keras Input | The action input layer to the critic model |
| memory | Memory | Buffer for storing and sampling experiences |
| gamma | float | Discount factor for future rewards (default: 0.99) |
| batch_size | int | Size of training mini-batches (default: 32) |
| nb_steps_warmup_critic | int | Steps before training critic (default: 1000) |
| nb_steps_warmup_actor | int | Steps before training actor (default: 1000) |
| train_interval | int | Interval between training steps (default: 1) |
| memory_interval | int | Interval for adding to memory (default: 1) |
| delta_clip | float | Huber loss parameter for critic (default: inf) |
| random_process | RandomProcess | Process for action exploration (default: None) |
| target_model_update | float/int | Target network update parameter (default: 0.001) |

Sources: [rl/agents/ddpg.py:25-38](), [docs/sources/agents/ddpg.md:9]()

### Network Requirements

The DDPG implementation has specific requirements for the actor and critic networks:

1. **Actor Network**:
   - Input: State observation
   - Output: Continuous action values
   - Must have a single output

2. **Critic Network**:
   - Inputs: State observation and action (as separate inputs)
   - Output: Q-value (scalar)
   - Must have exactly two inputs

The implementation validates these requirements during initialization to ensure the provided models are properly structured.

Sources: [rl/agents/ddpg.py:29-36](), [docs/sources/agents/ddpg.md:14-16]()

## Training Process

```mermaid
sequenceDiagram
    participant Agent as "DDPGAgent"
    participant Actor
    participant Critic
    participant Environment
    participant Memory as "Replay Buffer"
    participant TargetActor
    participant TargetCritic
    
    Note over Agent: forward() method
    Agent->>Actor: predict_on_batch(state)
    Actor->>Agent: Return action
    Note over Agent: If training enabled
    Agent->>Agent: Add exploration noise from random_process
    Agent->>Environment: Execute action
    
    Note over Agent: backward() method
    Agent->>Memory: Append (state, action, reward, terminal)
    Note over Agent: If training enabled
    Agent->>Memory: Sample batch of experiences
    
    Note over Agent: Update critic
    Agent->>TargetActor: predict_on_batch(next_states)
    TargetActor->>Agent: Return target_actions
    Agent->>TargetCritic: predict_on_batch(next_states, target_actions)
    TargetCritic->>Agent: Return target_q_values
    Agent->>Agent: Calculate targets = rewards + gamma * target_q_values * terminals
    Agent->>Critic: Train on batch with targets
    
    Note over Agent: Update actor
    Agent->>Agent: Run actor_train_fn that updates actor weights
    
    Note over Agent: Update target networks
    Agent->>Agent: Soft/hard update target networks
```

The training process for the DDPG agent follows these steps:

1. **Action Selection**: The actor predicts an action given the current state
2. **Exploration**: Noise is added to the action for exploration (if training)
3. **Experience Storage**: The state, action, reward, and next state are stored in memory
4. **Critic Update**: A batch of experiences is sampled, and the critic is updated by minimizing the TD error
5. **Actor Update**: The actor is updated using the policy gradient
6. **Target Networks Update**: The target networks are updated either softly or hard depending on configuration

Sources: [rl/agents/ddpg.py:231-316]()

### Model Compilation and Updates

The DDPG agent uses two different update mechanisms for target networks:

1. **Soft Updates**: Gradually update target networks with a small portion of the main networks' weights
   ```
   target_weights = (1 - τ) * target_weights + τ * main_weights
   ```
   where τ is the `target_model_update` parameter (small value like 0.001)

2. **Hard Updates**: Directly copy weights from main networks to target networks at specified intervals
   ```
   target_weights = main_weights
   ```
   performed every `target_model_update` steps (when the parameter is an integer ≥ 1)

Sources: [rl/agents/ddpg.py:82-123](), [rl/agents/ddpg.py:173-175]()

## Exploration Mechanism

DDPG uses random noise processes to enable exploration in continuous action spaces. The default noise process recommended in the original paper is the Ornstein-Uhlenbeck process, which is particularly well-suited for physical control problems with momentum.

The random process is added to the action returned by the actor network during training:

```
action = actor.predict(state) + noise
```

where `noise` is a sample from the random process.

Sources: [rl/agents/ddpg.py:196-206](), [docs/sources/agents/ddpg.md:18]()

## Saving and Loading Models

The DDPG agent provides methods to save and load weights for both the actor and critic networks:

- `save_weights(filepath)`: Saves actor and critic weights to separate files
- `load_weights(filepath)`: Loads weights for both networks and updates target networks

The agent automatically appends `_actor` and `_critic` to the base filepath when saving each network.

Sources: [rl/agents/ddpg.py:158-171]()

## Usage Considerations

When implementing DDPG with keras-rl, keep in mind:

1. The actor model should output actions directly (continuous values)
2. Action scaling and clipping should be handled by the environment or processor
3. Proper warmup periods (`nb_steps_warmup_critic` and `nb_steps_warmup_actor`) are important for stable learning
4. The random noise process is critical for effective exploration
5. Target network update rate (`target_model_update`) significantly affects training stability

For concrete usage examples, see the DDPG examples provided in the repository.

Sources: [docs/sources/agents/ddpg.md:22](), [rl/agents/ddpg.py:231-316]()

---

# Page: NAF Agent

# NAF Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sources/agents/naf.md](docs/sources/agents/naf.md)
- [docs/sources/core.md](docs/sources/core.md)
- [rl/agents/dqn.py](rl/agents/dqn.py)
- [tests/rl/agents/test_dqn.py](tests/rl/agents/test_dqn.py)

</details>



## Purpose and Scope

This document describes the Normalized Advantage Function (NAF) Agent implementation in the keras-rl library. The NAF Agent extends DQN to continuous action spaces and provides an alternative to DDPG that is conceptually simpler. For information about other agents with continuous action spaces like DDPG, see [DDPG Agent](#3.2).

NAF is also aliased as `ContinuousDQNAgent` in the codebase.

## Overview

The NAF Agent decomposes the Q-function into a value function V and an advantage function A, allowing for deterministic policy updates while maintaining the stability advantages of Q-learning. This approach enables Q-learning to be applied in continuous action domains without requiring a separate policy network as in actor-critic methods.

```mermaid
graph TD
    subgraph "NAF Agent Components"
        NAF["NAFAgent/ContinuousDQNAgent"]
        NAF --> |Inherits from| AbstractDQN["AbstractDQNAgent"]
        AbstractDQN --> |Inherits from| Agent["Agent Abstract Class"]
        
        NAF --> |Uses| V["V_model<br>(State Value)"]
        NAF --> |Uses| L["L_model<br>(Advantage Function)"]
        NAF --> |Uses| mu["mu_model<br>(Policy/Action)"]
        NAF --> |Uses| NAFLayer["NAFLayer<br>(Combines components)"]
        NAF --> |Uses| Memory["SequentialMemory"]
        NAF --> |Optional| RandomProcess["Random Process<br>(Exploration)"]
    end
```

Sources: [rl/agents/dqn.py:557-740]()

## Mathematical Foundation

NAF's core insight is decomposing the Q-function using a quadratic advantage function:

Q(s, a) = V(s) + A(s, a)

Where:
- V(s) is the state value function
- A(s, a) is the advantage function, defined as a quadratic function:
  A(s, a) = -0.5 * (a - μ(s))^T * P(s) * (a - μ(s))

This decomposition ensures that the maximum of Q is always achieved at a = μ(s), making policy extraction trivial.

```mermaid
graph LR
    subgraph "Mathematical Decomposition"
        Q["Q(s,a)<br>Action-Value Function"] --- |"="| Plus["+"]
        V["V(s)<br>State Value"] --> Plus
        A["A(s,a)<br>Advantage Function"] --> Plus
        A --- |"= -0.5*(a-μ(s))^T P(s) (a-μ(s))"| Quadratic["Quadratic Function"]
    end
```

Sources: [rl/agents/dqn.py:515-526](), [docs/sources/agents/naf.md:11-15]()

## Implementation Details

### NAFLayer

The NAFLayer is a custom Keras layer that computes the advantage function A(s,a). It takes three inputs:
1. L_flat: Parameters for constructing the P matrix
2. mu: The optimal action vector
3. a: The actual action taken

It supports two covariance modes:
- 'full': Uses a full covariance matrix (default)
- 'diag': Uses a diagonal covariance matrix (simpler)

```mermaid
graph TD
    subgraph "NAFLayer Implementation"
        Input1["L_flat Input<br>(Covariance Parameters)"] --> NAFLayer["NAFLayer"]
        Input2["mu Input<br>(Optimal Action)"] --> NAFLayer
        Input3["a Input<br>(Actual Action)"] --> NAFLayer
        
        NAFLayer --> |"Mode: 'full' or 'diag'"| Process["Compute Advantage<br>A = -0.5 * (a-mu)^T * P * (a-mu)"]
        Process --> Output["Advantage Value"]
    end
```

Sources: [rl/agents/dqn.py:372-554]()

### Agent Components

The NAFAgent requires three neural network models:

1. **V_model**: Estimates the state value V(s)
2. **mu_model**: Produces the policy action μ(s)
3. **L_model**: Generates parameters to construct the P matrix for the advantage function

During compilation, the agent creates a combined model that integrates these components to compute Q-values.

```mermaid
graph LR
    subgraph "NAF Agent Model Structure"
        Obs["Observation"] --> mu["mu_model"]
        Obs --> V["V_model"]
        Obs --> L["L_model"]
        
        mu --> |"μ(s)<br>(Optimal Action)"| NAFLayer["NAFLayer"]
        L --> |"L Parameters"| NAFLayer
        Action["Action Input"] --> NAFLayer
        
        V --> |"V(s)<br>(State Value)"| Addition["+"]
        NAFLayer --> |"A(s,a)<br>(Advantage)"| Addition
        
        Addition --> Q["Q(s,a)<br>(Action Value)"]
    end
```

Sources: [rl/agents/dqn.py:604-617]()

## Usage

### Initialization

To create a NAF agent, you must provide three separate models:

```python
from rl.agents.dqn import NAFAgent
from rl.memory import SequentialMemory
from rl.random import OrnsteinUhlenbeckProcess  # Common for continuous control

# Create models
V_model = ...  # Model that outputs a scalar state value
mu_model = ... # Model that outputs actions
L_model = ...  # Model that outputs covariance parameters

# Create memory
memory = SequentialMemory(limit=100000, window_length=1)

# Optional: Create a random process for exploration
random_process = OrnsteinUhlenbeckProcess(theta=.15, mu=0., sigma=.3, size=nb_actions)

# Create the agent
agent = NAFAgent(
    nb_actions=nb_actions,
    V_model=V_model,
    L_model=L_model,
    mu_model=mu_model,
    memory=memory,
    nb_steps_warmup=100,
    random_process=random_process,
    gamma=.99,
    target_model_update=1e-3,
    batch_size=64
)

# Compile
agent.compile(optimizer='adam')

# Train
agent.fit(env, nb_steps=50000)
```

Sources: [tests/rl/agents/test_dqn.py:48-69](), [rl/agents/dqn.py:557-562]()

### Model Setup

The three required models must follow specific input/output patterns:

1. **V_model**: Takes state as input, outputs a scalar value
2. **mu_model**: Takes state as input, outputs an action vector of length `nb_actions`
3. **L_model**: Takes action and state as inputs, outputs parameters for the covariance matrix

For 'full' mode, L_model outputs `(nb_actions * nb_actions + nb_actions) // 2` parameters.
For 'diag' mode, L_model outputs `nb_actions` parameters.

```mermaid
graph TD
    subgraph "NAF Models Structure"
        State["State Input(s)"] --> V_model["V_model<br>Output: Scalar"]
        State --> mu_model["mu_model<br>Output: nb_actions"]
        
        State --> L_model["L_model"]
        Action["Action Input<br>Shape: (nb_actions,)"] --> L_model
        
        L_model --> |"'full' mode"| L_full["Output: (nb_actions*nb_actions+nb_actions)/2"]
        L_model --> |"'diag' mode"| L_diag["Output: nb_actions"]
    end
```

Sources: [tests/rl/agents/test_dqn.py:49-63](), [tests/rl/agents/test_dqn.py:88-95]()

## Action Selection

During training, the NAF agent selects actions using the mu_model and adds noise from the random process for exploration:

```python
action = mu_model.predict(state)
if training and random_process is not None:
    action += random_process.sample()
```

During testing, the agent uses the mu_model directly without noise for deterministic action selection.

Sources: [rl/agents/dqn.py:632-643]()

## Training Process

NAF agent training follows these steps:

1. Select action using mu_model plus exploration noise
2. Execute action in environment
3. Store experience (state, action, reward, next_state) in memory
4. Sample batch of experiences from memory
5. Compute target Q-values using target V_model
6. Update models to minimize loss between predicted and target Q-values

The target network is updated either with hard updates at fixed intervals or with soft updates using a weighted average.

Sources: [rl/agents/dqn.py:656-717]()

## Multi-Input Example

NAF supports multiple inputs for environments with complex state representations:

```python
# Create models with multiple inputs
V_input1 = Input(shape=(window_length, feature_size1))
V_input2 = Input(shape=(window_length, feature_size2))
x = Concatenate()([V_input1, V_input2])
x = Flatten()(x)
x = Dense(16)(x)
x = Dense(1)(x)
V_model = Model(inputs=[V_input1, V_input2], outputs=x)

# Similar setup for mu_model and L_model
# ...

# Use MultiInputProcessor to handle multiple inputs
processor = MultiInputProcessor(nb_inputs=2)

agent = NAFAgent(
    nb_actions=nb_actions,
    V_model=V_model,
    L_model=L_model,
    mu_model=mu_model,
    memory=memory,
    processor=processor,
    # Other parameters...
)
```

Sources: [tests/rl/agents/test_dqn.py:72-102]()

## Relationship to Other Agents

NAF can be viewed as a way to extend DQN to continuous action spaces while maintaining the advantages of Q-learning. Compared to DDPG, NAF is conceptually simpler as it doesn't require separate actor and critic networks, but it may be less flexible due to the quadratic advantage function assumption.

```mermaid
graph TD
    Agent["Agent<br>Abstract Base Class"] --> AbstractDQNAgent["AbstractDQNAgent"]
    
    AbstractDQNAgent --> DQNAgent["DQNAgent<br>(Discrete Actions)"]
    AbstractDQNAgent --> NAFAgent["NAFAgent/ContinuousDQNAgent<br>(Continuous Actions)"]
    
    Agent --> DDPGAgent["DDPGAgent<br>(Continuous Actions)"]
    
    DQNAgent --> |"Extension to<br>Continuous Actions"| NAFAgent
    NAFAgent --- |"Alternative to"| DDPGAgent
```

Sources: [rl/agents/dqn.py:557-740](), [docs/sources/agents/naf.md:12-16]()

## References

- [Continuous Deep Q-Learning with Model-based Acceleration](https://arxiv.org/abs/1603.00748) (Gu et al., 2016)
- NAF is implemented in [rl/agents/dqn.py:557-740]()
- NAF Layer is implemented in [rl/agents/dqn.py:372-554]()

---

# Page: Other Agents

# Other Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sources/agents/sarsa.md](docs/sources/agents/sarsa.md)
- [mkdocs.yml](mkdocs.yml)
- [rl/agents/cem.py](rl/agents/cem.py)
- [rl/agents/sarsa.py](rl/agents/sarsa.py)

</details>



This page documents the additional reinforcement learning agents in keras-rl beyond the primary DQN, DDPG, and NAF agents covered in sections [3.1](3.1), [3.2](3.2), and [3.3](3.3) respectively. We'll focus on two additional agent implementations: the SARSA agent and the Cross-Entropy Method (CEM) agent.

Both agents inherit from the base `Agent` class and provide alternative learning approaches for specific types of problems or learning scenarios.

## Agent Inheritance Hierarchy

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +forward(observation)
        +backward(reward, terminal)
        +compile(optimizer, metrics)
        +fit(env, nb_steps, callbacks)
        +test(env, nb_episodes)
    }
    
    class SARSAAgent {
        +model: Model
        +policy: Policy
        +test_policy: Policy
        +gamma: float
        +nb_steps_warmup: int
        +train_interval: int
        +delta_clip: float
        +compute_batch_q_values(state_batch)
        +compute_q_values(state)
    }
    
    class CEMAgent {
        +model: Model
        +memory: Memory
        +batch_size: int
        +elite_frac: float
        +theta: ndarray
        +noise_decay_const: float
        +choose_weights()
        +update_theta(theta)
    }
    
    Agent <|-- SARSAAgent
    Agent <|-- CEMAgent
```

Sources: [rl/agents/sarsa.py:17-232](), [rl/agents/cem.py:12-176]()

## SARSA Agent

### Overview

The SARSA (State-Action-Reward-State-Action) agent implements an on-policy temporal difference learning algorithm. Unlike off-policy methods like DQN, SARSA learns from the actual actions taken rather than from the optimal actions according to the current policy.

```mermaid
flowchart TD
    subgraph "SARSA Training Process"
        A["Observation(t)"] --> B["Action(t)"]
        B --> C["Reward(t)"]
        C --> D["Observation(t+1)"]
        D --> E["Action(t+1)"]
        E --> F["Update Q-values using\nQ(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
```

Sources: [rl/agents/sarsa.py:131-195]()

### Implementation Details

The SARSA agent in keras-rl requires a neural network model that predicts Q-values for each action. The agent:

1. Maintains a short queue of recent observations, actions, and rewards
2. Uses a policy for selecting actions based on Q-values
3. Updates its Q-function based on the SARSA update rule
4. Uses a similar compilation approach to DQN with huber loss and masked errors

```mermaid
sequenceDiagram
    participant User
    participant SARSAAgent
    participant Policy
    participant Model
    participant Environment
    
    User->>SARSAAgent: initialize(model, nb_actions, policy)
    User->>SARSAAgent: compile(optimizer)
    User->>SARSAAgent: fit(env, nb_steps)
    
    loop Training Loop
        SARSAAgent->>Model: compute_q_values(state)
        SARSAAgent->>Policy: select_action(q_values)
        SARSAAgent->>Environment: step(action)
        Environment->>SARSAAgent: observation, reward, done
        
        opt If enough steps and train_interval
            SARSAAgent->>Model: update using SARSA rule
        end
    end
```

Sources: [rl/agents/sarsa.py:74-102](), [rl/agents/sarsa.py:117-195]()

### Key Parameters

The `SARSAAgent` constructor accepts several important parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | Keras Model | Neural network that predicts Q-values |
| `nb_actions` | int | Number of possible actions |
| `policy` | Policy | Policy for selecting actions during training (default: EpsGreedyQPolicy) |
| `test_policy` | Policy | Policy for selecting actions during testing (default: GreedyQPolicy) |
| `gamma` | float | Discount factor for future rewards (default: 0.99) |
| `nb_steps_warmup` | int | Steps before starting to learn (default: 10) |
| `train_interval` | int | Interval between updates (default: 1) |
| `delta_clip` | float | Threshold for huber loss (default: inf) |

Sources: [rl/agents/sarsa.py:20-27]()

### Memory Management

Unlike DQN, the SARSA agent doesn't use a dedicated replay memory. Instead, it maintains small deques for recent observations, actions, and rewards:

```python
self.actions = collections.deque(maxlen=2)
self.observations = collections.deque(maxlen=2)
self.rewards = collections.deque(maxlen=2)
```

This limited memory is used to store the current and next state-action pairs needed for the SARSA update.

Sources: [rl/agents/sarsa.py:111-115]()

## CEM Agent

### Overview

The Cross-Entropy Method (CEM) agent implements a model-free policy search algorithm that optimizes the parameters of the policy directly, rather than learning value functions. CEM works by:

1. Maintaining a probability distribution over model parameters
2. Sampling from this distribution to generate multiple parameter sets
3. Evaluating these parameter sets by running episodes
4. Selecting the best-performing parameter sets (the "elite" fraction)
5. Updating the distribution based on the elite parameters

```mermaid
flowchart TD
    A["Initialize parameter\ndistribution θ"] --> B["Sample parameter\nsets from θ"]
    B --> C["Evaluate parameter sets\nby running episodes"]
    C --> D["Select top elite_frac\nperforming parameter sets"]
    D --> E["Update θ based on\nstatistics of elite sets"]
    E --> B
```

Sources: [rl/agents/cem.py:97-166]()

### Implementation Details

The CEM agent in keras-rl:

1. Flattens the weights of the neural network model into a single parameter vector
2. Maintains a distribution over these parameters (means and standard deviations)
3. Samples parameters from this distribution for each episode
4. Updates the distribution after a batch of episodes
5. Keeps track of the best parameters seen during training

```mermaid
sequenceDiagram
    participant User
    participant CEMAgent
    participant Model
    participant Memory
    participant Environment
    
    User->>CEMAgent: initialize(model, memory, batch_size, elite_frac)
    User->>CEMAgent: compile()
    User->>CEMAgent: fit(env, nb_steps)
    
    CEMAgent->>CEMAgent: choose_weights()
    
    loop Training Loop
        CEMAgent->>Model: predict(observation)
        CEMAgent->>Environment: step(action)
        Environment->>CEMAgent: observation, reward, done
        CEMAgent->>Memory: append(observation, action, reward, done)
        
        opt If episode terminal and train_interval
            CEMAgent->>Memory: sample(batch_size)
            CEMAgent->>CEMAgent: update_theta(new_distribution)
            CEMAgent->>CEMAgent: choose_weights()
        end
    end
    
    CEMAgent->>Model: set_weights(best_seen_weights)
```

Sources: [rl/agents/cem.py:65-166]()

### Key Parameters

The `CEMAgent` constructor accepts several important parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | Keras Model | Neural network that maps states to actions |
| `nb_actions` | int | Number of possible actions |
| `memory` | Memory | Memory to store episode data (typically EpisodeParameterMemory) |
| `batch_size` | int | Number of episodes to evaluate before updating distribution (default: 50) |
| `nb_steps_warmup` | int | Steps before starting to learn (default: 1000) |
| `train_interval` | int | Episodes between updates (default: 50) |
| `elite_frac` | float | Fraction of best episodes to use for updates (default: 0.05) |
| `noise_decay_const` | float | Rate of noise decay (default: 0.0) |
| `noise_ampl` | float | Amplitude of noise added to standard deviation (default: 0.0) |

Sources: [rl/agents/cem.py:15-17]()

### Memory Requirements

The CEM agent requires a specialized memory that stores whole episodes and their associated parameters:

```python
# Must use an EpisodeParameterMemory with CEMAgent
memory = EpisodeParameterMemory(limit=1000, window_length=1)
```

This is different from the replay buffers used by value-based methods like DQN and SARSA.

Sources: [rl/agents/cem.py:14-17](), [rl/agents/cem.py:132-135]()

## Comparison with Other Agent Types

| Agent | Type | Policy | Off-Policy | Continuous Actions | Memory Requirements |
|-------|------|--------|------------|---------------------|---------------------|
| DQN | Value-based | ε-greedy | Yes | No | Large replay buffer |
| DDPG | Actor-critic | Exploration noise | Yes | Yes | Large replay buffer |
| NAF | Value-based | Exploration noise | Yes | Yes | Large replay buffer |
| SARSA | Value-based | ε-greedy | No | No | Minimal (last S,A,R,S',A') |
| CEM | Direct policy search | Parameter sampling | N/A | Yes | Episode parameter memory |

Sources: [rl/agents/sarsa.py:111-115](), [rl/agents/cem.py:132-135]()

## When to Use Each Agent

- **SARSA Agent**: Good for problems where:
  - On-policy learning is preferred or necessary
  - The action space is discrete
  - You want more stable (though potentially slower) learning than DQN
  - The risk of unstable behavior during learning is a concern

- **CEM Agent**: Good for problems where:
  - Direct policy search is preferred over value learning
  - Neural network weights can be effectively optimized by sampling
  - Episodes can be run in parallel
  - The policy is relatively simple (fewer parameters)
  - You want to avoid complex gradient-based training

Sources: [rl/agents/sarsa.py:17-232](), [rl/agents/cem.py:12-176]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document provides a comprehensive overview of the example implementations included in the keras-rl repository. These examples demonstrate practical applications of the reinforcement learning agents with various environments from OpenAI Gym. For detailed information about specific agent implementations, refer to the [Agents](#3) section.

## Available Examples

The keras-rl repository includes examples demonstrating various reinforcement learning algorithms:

| Example File | Agent Type | Environment | Description |
|--------------|------------|-------------|-------------|
| dqn_cartpole.py | DQN | CartPole | Simple environment with discrete actions |
| dqn_atari.py | DQN | Atari Games | Complex environments with image observations |
| ddpg_pendulum.py | DDPG | Pendulum | Continuous control problem |
| naf_pendulum.py | NAF/CDQN | Pendulum | Continuous Q-learning approach |
| sarsa_cartpole.py | SARSA | CartPole | On-policy learning algorithm |
| duel_dqn_cartpole.py | Dueling DQN | CartPole | DQN with advantage function |
| cem_cartpole.py | CEM | CartPole | Cross-entropy method for RL |

For more detailed information on specific example categories, see:
- [DQN with Atari](#4.1)
- [DDPG Examples](#4.2) 
- [Other Examples](#4.3)

Sources: [README.md:56-76]() [README.md:28-35]()

## Requirements and Setup

To run the examples, you need the following dependencies:

```bash
# Core dependencies
pip install keras-rl gym h5py

# For Atari examples
pip install Pillow gym[atari]
```

The CartPole example is recommended for beginners as it converges quickly and provides immediate visual feedback:

```bash
python examples/dqn_cartpole.py
```

Sources: [README.md:58-76]()

## Example Script Structure

### Typical Example Implementation Pattern

```mermaid
graph TD
    subgraph "Example Script Flow"
        I["1. Import Libraries"] --> E["2. Environment Setup"]
        E --> M["3. Model Definition"]
        M --> A["4. Agent Configuration"]
        A --> T["5. Training"]
        T --> TE["6. Testing"]
    end
    
    subgraph "Code Components"
        GE["gym.make()"] 
        P["rl.core.Processor"]
        KM["keras.models.Sequential"]
        AG["rl.agents.*Agent"]
        MEM["rl.memory.SequentialMemory"]
        POL["rl.policy.*Policy"]
        FIT["agent.fit()"]
        TEST["agent.test()"]
    end
    
    E --> GE
    E --> P
    M --> KM
    A --> AG
    A --> MEM
    A --> POL
    T --> FIT
    TE --> TEST
```

Sources: [README.md:69-76]()

### Component Integration in Examples

```mermaid
classDiagram
    class "ExampleScript" {
        +main()
    }
    
    class "gym" {
        +make(env_name): Environment
    }
    
    class "Environment" {
        +reset(): observation
        +step(action): observation, reward, done, info
    }
    
    class "keras.models.Sequential" {
        +add(layer)
        +compile(optimizer, metrics)
    }
    
    class "rl.agents.DQNAgent" {
        +compile(optimizer, metrics)
        +fit(env, nb_steps, callbacks)
        +test(env, nb_episodes)
    }
    
    class "rl.memory.SequentialMemory" {
        +sample(batch_size)
        +append(observation, action, reward, done)
    }
    
    class "rl.policy.EpsGreedyQPolicy" {
        +select_action(q_values)
    }
    
    "ExampleScript" --> "gym": Creates
    "gym" --> "Environment": Returns
    "ExampleScript" --> "keras.models.Sequential": Defines
    "ExampleScript" --> "rl.agents.DQNAgent": Configures
    "rl.agents.DQNAgent" --> "keras.models.Sequential": Uses
    "rl.agents.DQNAgent" --> "rl.memory.SequentialMemory": Uses
    "rl.agents.DQNAgent" --> "rl.policy.EpsGreedyQPolicy": Uses
    "rl.agents.DQNAgent" --> "Environment": Interacts with
```

Sources: [README.md:16-22]()

## Example Categories

### DQN Examples

The Deep Q-Network (DQN) examples demonstrate value-based reinforcement learning for discrete action spaces:

- `dqn_cartpole.py`: Basic DQN implementation with the simple CartPole environment
- `dqn_atari.py`: Advanced implementation for complex Atari environments

These examples showcase features like double DQN ([enabled via parameter]()), dueling network architecture, experience replay, and target networks. For the CartPole environment, a simple multi-layer perceptron is used, while Atari environments use convolutional neural networks to process image observations.

Sources: [README.md:29-30]() [README.md:34]()

### DDPG Examples

The Deep Deterministic Policy Gradient (DDPG) examples demonstrate continuous action space control:

- `ddpg_pendulum.py`: Implementation for the Pendulum-v0 environment
- `ddpg_mujoco.py`: Advanced implementation for MuJoCo physics environments

DDPG examples showcase actor-critic architecture with separate networks for policy (actor) and value function (critic), along with target networks for stability. They also implement exploration noise using the Ornstein-Uhlenbeck process for continuous action exploration.

Sources: [README.md:31]()

### Other Examples

Additional examples showcase various reinforcement learning algorithms:

- `naf_pendulum.py`: Normalized Advantage Functions (continuous Q-learning)
- `sarsa_cartpole.py`: SARSA algorithm implementation
- `cem_cartpole.py`: Cross-Entropy Method
- `duel_dqn_cartpole.py`: Dueling network architecture for DQN

These examples demonstrate the flexibility of the keras-rl framework and its support for multiple reinforcement learning approaches beyond the core DQN and DDPG algorithms.

Sources: [README.md:32-35]()

## Integration with keras-rl Architecture

The following diagram illustrates how the example scripts integrate with the core components of the keras-rl framework:

```mermaid
graph TD
    subgraph "Examples"
        DE["DQN Examples\n(dqn_cartpole.py, dqn_atari.py)"]
        DDPGE["DDPG Examples\n(ddpg_pendulum.py)"]
        OE["Other Examples\n(naf_pendulum.py, sarsa_cartpole.py, etc.)"]
    end
    
    subgraph "Agent Implementations"
        DQN["rl.agents.dqn.DQNAgent"]
        DDPG["rl.agents.ddpg.DDPGAgent"]
        NAF["rl.agents.naf.NAFAgent"]
        SARSA["rl.agents.sarsa.SARSAAgent"]
        CEM["rl.agents.cem.CEMAgent"]
    end
    
    subgraph "Core Components"
        MEM["rl.memory.Memory"]
        POL["rl.policy.Policy"]
        CB["rl.callbacks.Callback"]
        PROC["rl.core.Processor"]
    end
    
    subgraph "Environment"
        GYM["gym.Env"]
    end
    
    DE --> DQN
    DDPGE --> DDPG
    OE --> NAF
    OE --> SARSA
    OE --> CEM
    
    DQN --> MEM
    DQN --> POL
    DQN --> CB
    DQN --> PROC
    
    DDPG --> MEM
    DDPG --> CB
    DDPG --> PROC
    
    NAF --> MEM
    NAF --> CB
    NAF --> PROC
    
    SARSA --> MEM
    SARSA --> POL
    SARSA --> CB
    
    CEM --> MEM
    CEM --> CB
    
    DQN --> GYM
    DDPG --> GYM
    NAF --> GYM
    SARSA --> GYM
    CEM --> GYM
```

Sources: [README.md:16-22]() [README.md:27-35]()

## Monitoring and Visualization

Examples can be enhanced with monitoring and visualization tools. The `WandbLogger` callback allows visualization of training metrics:

```python
from rl.callbacks import WandbLogger
agent.fit(env, nb_steps=50000, callbacks=[WandbLogger()])
```

This enables real-time tracking of learning progress and comparison between different runs and parameter settings.

Sources: [README.md:89-100]()

## Customizing Examples

The examples are designed to be starting points that you can customize:

1. **Changing environments**: Replace the environment by modifying the `gym.make()` call
2. **Modifying neural network architecture**: Adjust the model definition to match your environment
3. **Tuning hyperparameters**: Experiment with learning rates, memory sizes, and other parameters
4. **Adding callbacks**: Implement custom callbacks for monitoring, early stopping, or logging

For example, to modify the CartPole example to use Mountain Car environment, you would change the environment creation and adjust the network architecture to match the new observation space.

Sources: [README.md:21-23]()

## Example Weights

Pre-trained model weights for some examples are available in the [keras-rl-weights](https://github.com/matthiasplappert/keras-rl-weights) repository. These can be loaded using the `agent.load_weights()` method to test agents without training them from scratch.

Sources: [README.md:78]()

---

# Page: DQN with Atari

# DQN with Atari

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dqn_atari.py](examples/dqn_atari.py)

</details>



## Purpose and Scope

This document details the implementation of Deep Q-Network (DQN) agents for Atari game environments in the keras-rl library. The Atari implementation serves as a reference for applying DQN to complex visual environments with discrete action spaces. For information about DQN implementation details and theory, see [DQN Agent](#3.1). For other examples, such as DDPG with continuous control problems, see [DDPG Examples](#4.2).

## Overview

The Atari DQN example demonstrates how to create, train, and test a DQN agent on Atari games using the architecture and techniques described in the original DQN paper by Mnih et al. (2015). It showcases observation preprocessing, network architecture, and agent configuration specific to pixel-based environments.

```mermaid
flowchart TD
    subgraph "DQN Atari Implementation"
        Setup["Setup Environment & Parameters"]
        Processor["AtariProcessor"]
        Model["CNN Model"]
        Agent["DQN Agent"]
        Train["Training Loop"]
        Test["Testing Loop"]
    end

    Setup --> Processor
    Setup --> Model
    Processor --> Agent
    Model --> Agent
    Agent --> Train
    Agent --> Test
```

Sources: [examples/dqn_atari.py:43-53](), [examples/dqn_atari.py:98-101]()

## Environment and Parameters

The example uses OpenAI Gym's Atari environments, specifically defaulting to `BreakoutDeterministic-v4`. The implementation allows for changing the environment through command-line parameters.

Key global parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `INPUT_SHAPE` | (84, 84) | Resized frame dimensions |
| `WINDOW_LENGTH` | 4 | Number of frames stacked together |

The environment initialization process:
1. Creates the specified Atari environment
2. Sets random seeds for reproducibility
3. Determines the number of possible actions

Sources: [examples/dqn_atari.py:20-22](), [examples/dqn_atari.py:49-53]()

## Observation Preprocessing

Atari frame preprocessing is essential for efficient learning. The `AtariProcessor` class handles this preprocessing:

```mermaid
flowchart LR
    subgraph "AtariProcessor"
        direction TB
        RawObs["Raw Observation\n(210x160x3)"]
        Resize["Resize to 84x84"]
        Grayscale["Convert to Grayscale"]
        ProcessedObs["Processed Observation\n(84x84)"]
        
        RawObs --> Resize
        Resize --> Grayscale
        Grayscale --> ProcessedObs
        
        ProcessBatch["process_state_batch()"]
        Normalize["Normalize pixel values\n(0-255 → 0.0-1.0)"]
        
        ProcessBatch --> Normalize
        
        ClipReward["process_reward()"]
        RewardClip["Clip reward to [-1, 1]"]
        
        ClipReward --> RewardClip
    end
```

The preprocessing includes:

1. **Observation processing** (`process_observation`):
   - Resize the 210x160x3 RGB frame to 84x84 pixels
   - Convert to grayscale
   - Return as `uint8` type to save memory

2. **Batch processing** (`process_state_batch`):
   - Convert `uint8` values to `float32`
   - Normalize pixel values from 0-255 to 0.0-1.0

3. **Reward processing** (`process_reward`):
   - Clip rewards to range [-1.0, 1.0] to manage scale

The processor is an essential component for stabilizing training in visual environments.

Sources: [examples/dqn_atari.py:24-41](), [examples/dqn_atari.py:82]()

## Network Architecture

The implementation uses the CNN architecture from the original DQN paper (Mnih et al., 2015):

```mermaid
flowchart TD
    subgraph "DQN Neural Network Architecture"
        Input["Input: (4, 84, 84)"]
        Permute["Permute Layer\n(handle dimension ordering)"]
        Conv1["Conv2D: 32 filters, 8x8 kernel, stride 4"]
        ReLU1["ReLU Activation"]
        Conv2["Conv2D: 64 filters, 4x4 kernel, stride 2"]
        ReLU2["ReLU Activation"]
        Conv3["Conv2D: 64 filters, 3x3 kernel, stride 1"]
        ReLU3["ReLU Activation"]
        Flatten["Flatten Layer"]
        Dense1["Dense: 512 units"]
        ReLU4["ReLU Activation"]
        Output["Output Layer: nb_actions units"]
        Linear["Linear Activation"]
    end
    
    Input --> Permute
    Permute --> Conv1
    Conv1 --> ReLU1
    ReLU1 --> Conv2
    Conv2 --> ReLU2
    ReLU2 --> Conv3
    Conv3 --> ReLU3
    ReLU3 --> Flatten
    Flatten --> Dense1
    Dense1 --> ReLU4
    ReLU4 --> Output
    Output --> Linear
```

Key aspects of the model:
- Input shape is `(WINDOW_LENGTH, 84, 84)`, representing 4 consecutive frames
- Initial permutation layer handles different backend dimension orderings (TensorFlow vs Theano)
- Three convolutional layers extract spatial features
- Dense layer with 512 units serves as the feature representation
- Output layer has one unit per action, representing Q-values

Sources: [examples/dqn_atari.py:55-77]()

## Agent Configuration

The DQN agent is configured with specific parameters suited for Atari environments:

### Memory

A `SequentialMemory` with capacity for 1,000,000 transitions and utilizing the 4-frame window length.

### Action Selection Policy

The agent uses a `LinearAnnealedPolicy` wrapping an `EpsGreedyQPolicy`:
- Epsilon (exploration rate) starts at 1.0 (100% random actions)
- Anneals to 0.1 over 1,000,000 steps
- Testing epsilon set to 0.05 to prevent getting stuck

### Agent Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `nb_steps_warmup` | 50,000 | Number of steps before starting to train |
| `gamma` | 0.99 | Discount factor for future rewards |
| `target_model_update` | 10,000 | Steps between target network updates |
| `train_interval` | 4 | Train the network every 4 steps |
| `delta_clip` | 1.0 | Huber loss parameter to clip gradients |

### Optimizer

The agent uses Adam optimizer with a learning rate of 0.00025.

```mermaid
flowchart TD
    subgraph "DQN Agent Components"
        Model["CNN Model"]
        TargetModel["Target CNN Model"]
        Memory["SequentialMemory\n(limit=1,000,000)"]
        Policy["LinearAnnealedPolicy\n(EpsGreedyQPolicy)"]
        Processor["AtariProcessor"]
        
        DQNAgent["DQNAgent"]
        Model --> DQNAgent
        TargetModel --> DQNAgent
        Memory --> DQNAgent
        Policy --> DQNAgent
        Processor --> DQNAgent
    end
```

Sources: [examples/dqn_atari.py:81-101]()

## Training and Testing Process

The example provides both training and testing modes controlled by command-line arguments.

### Training Mode

1. Sets up callbacks:
   - `ModelIntervalCheckpoint`: Saves weights every 250,000 steps
   - `FileLogger`: Logs training metrics every 100 steps

2. Executes training with:
   - 1,750,000 total training steps
   - Logging every 10,000 steps
   - Final weights saved after training
   - Evaluation on 10 episodes after training

### Testing Mode

1. Loads pre-trained weights (either default or specified via arguments)
2. Runs 10 episodes with visualization enabled

```mermaid
flowchart TD
    Start["Start Script"]
    ParseArgs["Parse Arguments\n(mode, env-name, weights)"]
    
    subgraph "Setup Phase"
        CreateEnv["Create Environment"]
        BuildModel["Build CNN Model"]
        CreateMemory["Create SequentialMemory"]
        CreateProcessor["Create AtariProcessor"]
        CreatePolicy["Create Exploration Policy"]
        CreateAgent["Create DQNAgent"]
        CompileAgent["Compile Agent"]
    end
    
    subgraph "Training Mode"
        SetupCallbacks["Setup Callbacks"]
        Train["Train Agent\n(1,750,000 steps)"]
        SaveWeights["Save Final Weights"]
        EvaluateAfterTraining["Evaluate (10 episodes)"]
    end
    
    subgraph "Testing Mode"
        LoadWeights["Load Weights"]
        Test["Test Agent\n(10 episodes, visualize=True)"]
    end
    
    Start --> ParseArgs
    ParseArgs --> CreateEnv
    CreateEnv --> BuildModel
    BuildModel --> CreateMemory
    CreateMemory --> CreateProcessor
    CreateProcessor --> CreatePolicy
    CreatePolicy --> CreateAgent
    CreateAgent --> CompileAgent
    
    CompileAgent --> SetupCallbacks
    SetupCallbacks --> Train
    Train --> SaveWeights
    SaveWeights --> EvaluateAfterTraining
    
    CompileAgent --> LoadWeights
    LoadWeights --> Test
```

Sources: [examples/dqn_atari.py:103-123]()

## Command-Line Interface

The example provides a command-line interface with the following options:

| Argument | Description | Default |
|----------|-------------|---------|
| `--mode` | Mode of operation: 'train' or 'test' | 'train' |
| `--env-name` | Name of the Atari environment | 'BreakoutDeterministic-v4' |
| `--weights` | Path to weights file for testing | None |

Sources: [examples/dqn_atari.py:43-47]()

## Integration with keras-rl Components

The Atari DQN example showcases integration with various components of the keras-rl library:

```mermaid
flowchart TD
    subgraph "External Libraries"
        Gym["OpenAI Gym"]
        Keras["Keras"]
        PIL["PIL/Pillow"]
        Numpy["NumPy"]
    end
    
    subgraph "keras-rl Components"
        DQNAgentClass["DQNAgent Class"]
        MemoryModule["Memory Module"]
        PolicyModule["Policy Module"]
        ProcessorClass["Processor Class"]
        CallbacksModule["Callbacks Module"]
    end
    
    subgraph "DQN Atari Example"
        AtariEnv["Atari Environment"]
        AtariProcessor["AtariProcessor"]
        CNNModel["CNN Model"]
        ExplorationPolicy["LinearAnnealedPolicy"]
        ReplayMemory["SequentialMemory"]
        DQNAgentInst["DQN Agent Instance"]
        TrainingLoop["Training Loop"]
    end
    
    Gym --> AtariEnv
    PIL --> AtariProcessor
    Keras --> CNNModel
    Numpy --> AtariProcessor
    
    ProcessorClass --> AtariProcessor
    PolicyModule --> ExplorationPolicy
    MemoryModule --> ReplayMemory
    DQNAgentClass --> DQNAgentInst
    CallbacksModule --> TrainingLoop
    
    AtariEnv --> TrainingLoop
    AtariProcessor --> DQNAgentInst
    CNNModel --> DQNAgentInst
    ExplorationPolicy --> DQNAgentInst
    ReplayMemory --> DQNAgentInst
    DQNAgentInst --> TrainingLoop
```

Sources: [examples/dqn_atari.py:13-17]()

## Performance Considerations

The example includes several optimizations specific to Atari environments:

1. **Memory Efficiency**: 
   - Storing observations as `uint8` (8-bit) rather than `float32` (32-bit) in the experience replay memory
   - Only converting to `float32` and normalizing during batch processing

2. **Exploration Strategy**:
   - Annealed epsilon-greedy exploration to balance exploration and exploitation
   - Testing epsilon (0.05) prevents the agent from getting stuck in evaluation

3. **Reward Clipping**:
   - Clipping rewards to [-1, 1] helps stabilize training across different Atari games with varying reward scales

Sources: [examples/dqn_atari.py:24-41](), [examples/dqn_atari.py:89-90]()

## Conclusion

The DQN with Atari example demonstrates how to implement a state-of-the-art deep reinforcement learning agent for visually complex environments. It follows the architecture and techniques from the original DQN paper while integrating with the keras-rl framework. This example serves as a foundation for applying DQN to other visual environments and as a starting point for implementing variations like Double DQN, Dueling DQN, or Prioritized Experience Replay.

---

# Page: DDPG Examples

# DDPG Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddpg_mujoco.py](examples/ddpg_mujoco.py)
- [examples/ddpg_pendulum.py](examples/ddpg_pendulum.py)
- [examples/dqn_cartpole.py](examples/dqn_cartpole.py)
- [examples/naf_pendulum.py](examples/naf_pendulum.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Deep Deterministic Policy Gradient (DDPG) examples in the keras-rl repository. These examples demonstrate how to implement and use the DDPG algorithm for continuous action space reinforcement learning problems. For information about the core DDPG agent implementation itself, see [DDPG Agent](#3.2).

## Overview of DDPG Examples

The keras-rl repository includes two primary DDPG examples:

1. `ddpg_pendulum.py` - A basic implementation for the Pendulum-v0 environment
2. `ddpg_mujoco.py` - A more complex implementation for the MuJoCo HalfCheetah-v2 environment

Both examples follow the actor-critic architecture central to DDPG, but differ in network complexity, hyperparameters, and preprocessing requirements.

## DDPG Common Structure

DDPG is an actor-critic algorithm that can handle continuous action spaces. The examples share a common implementation structure:

```mermaid
graph TD
    subgraph "DDPGAgent Components"
        Actor["Actor Model"]
        Critic["Critic Model"]
        TargetActor["Target Actor Model"]
        TargetCritic["Target Critic Model"]
        Memory["SequentialMemory"]
        Random["OrnsteinUhlenbeckProcess"]
    end
    
    Environment --> State
    State --> Actor
    Actor --> Action
    Action --> Environment
    Action --> Critic
    State --> Critic
    Critic --> QValue["Q-Value"]
    
    Experience["State, Action, Reward, Next State"] --> Memory
    Memory --> Train["Training Step"]
    Train --> Actor
    Train --> Critic
    Actor -.-> TargetActor
    Critic -.-> TargetCritic
```

Sources: [examples/ddpg_pendulum.py:8-10](), [examples/ddpg_pendulum.py:53-57](), [examples/ddpg_mujoco.py:11-13](), [examples/ddpg_mujoco.py:58-63]()

## Pendulum-v0 Example

The Pendulum-v0 example demonstrates DDPG in a simpler continuous control task.

### Environment Setup

```mermaid
graph LR
    subgraph "Environment Setup"
        ENV["ENV_NAME = 'Pendulum-v0'"]
        GymEnv["gym.make(ENV_NAME)"]
        Seed["env.seed(123)"]
        ActionSpace["nb_actions = env.action_space.shape[0]"]
    end
    
    ENV --> GymEnv
    GymEnv --> Seed
    Seed --> ActionSpace
```

Sources: [examples/ddpg_pendulum.py:13-21]()

### Model Architecture

The example defines two network architectures:

```mermaid
graph TD
    subgraph "Actor Network"
        ActorInput["Observation Input (1, obs_shape)"]
        ActorFlatten["Flatten()"]
        ActorDense1["Dense(16) + ReLU"]
        ActorDense2["Dense(16) + ReLU"]
        ActorDense3["Dense(16) + ReLU"]
        ActorOutput["Dense(nb_actions) + Linear"]
    end
    
    subgraph "Critic Network"
        CriticActionInput["Action Input (nb_actions)"]
        CriticObsInput["Observation Input (1, obs_shape)"]
        CriticFlatten["Flatten()"]
        CriticConcat["Concatenate()"]
        CriticDense1["Dense(32) + ReLU"]
        CriticDense2["Dense(32) + ReLU"]
        CriticDense3["Dense(32) + ReLU"]
        CriticOutput["Dense(1) + Linear"]
    end
    
    ActorInput --> ActorFlatten
    ActorFlatten --> ActorDense1
    ActorDense1 --> ActorDense2
    ActorDense2 --> ActorDense3
    ActorDense3 --> ActorOutput
    
    CriticActionInput --> CriticConcat
    CriticObsInput --> CriticFlatten
    CriticFlatten --> CriticConcat
    CriticConcat --> CriticDense1
    CriticDense1 --> CriticDense2
    CriticDense2 --> CriticDense3
    CriticDense3 --> CriticOutput
```

Sources: [examples/ddpg_pendulum.py:23-49]()

### Agent Configuration

The agent is configured with the following parameters:

```python
memory = SequentialMemory(limit=100000, window_length=1)
random_process = OrnsteinUhlenbeckProcess(size=nb_actions, theta=.15, mu=0., sigma=.3)
agent = DDPGAgent(
    nb_actions=nb_actions, 
    actor=actor, 
    critic=critic, 
    critic_action_input=action_input,
    memory=memory, 
    nb_steps_warmup_critic=100, 
    nb_steps_warmup_actor=100,
    random_process=random_process, 
    gamma=.99, 
    target_model_update=1e-3
)
agent.compile(Adam(lr=.001, clipnorm=1.), metrics=['mae'])
```

Sources: [examples/ddpg_pendulum.py:53-58]()

### Training and Evaluation

```mermaid
graph LR
    subgraph "Training and Evaluation Flow"
        Fit["agent.fit(env, nb_steps=50000, visualize=True, nb_max_episode_steps=200)"]
        Save["agent.save_weights('ddpg_{}_weights.h5f')"]
        Test["agent.test(env, nb_episodes=5, visualize=True, nb_max_episode_steps=200)"]
    end
    
    Fit --> Save
    Save --> Test
```

Sources: [examples/ddpg_pendulum.py:63-69]()

## MuJoCo HalfCheetah-v2 Example

The MuJoCo example demonstrates DDPG on a more complex robotics task.

### Custom Processor

A key difference in the MuJoCo example is the use of a custom processor:

```python
class MujocoProcessor(WhiteningNormalizerProcessor):
    def process_action(self, action):
        return np.clip(action, -1., 1.)
```

This processor:
1. Inherits whitening normalization from `WhiteningNormalizerProcessor`
2. Clips actions to the range [-1, 1]

Sources: [examples/ddpg_mujoco.py:16-18]()

### Environment Setup

```mermaid
graph LR
    subgraph "MuJoCo Environment Setup"
        ENV["ENV_NAME = 'HalfCheetah-v2'"]
        GymEnv["gym.make(ENV_NAME)"]
        Monitor["wrappers.Monitor(env, '/tmp/{ENV_NAME}')"]
        Seed["env.seed(123)"]
        ActionSpace["nb_actions = env.action_space.shape[0]"]
    end
    
    ENV --> GymEnv
    GymEnv --> Monitor
    Monitor --> Seed
    Seed --> ActionSpace
```

Sources: [examples/ddpg_mujoco.py:21-30]()

### Model Architecture

The MuJoCo example uses larger networks with a different structure:

```mermaid
graph TD
    subgraph "Actor Network (MuJoCo)"
        ActorInput["Observation Input (1, obs_shape)"]
        ActorFlatten["Flatten()"]
        ActorDense1["Dense(400) + ReLU"]
        ActorDense2["Dense(300) + ReLU"]
        ActorOutput["Dense(nb_actions) + tanh"]
    end
    
    subgraph "Critic Network (MuJoCo)"
        CriticActionInput["Action Input (nb_actions)"]
        CriticObsInput["Observation Input (1, obs_shape)"]
        CriticFlatten["Flatten()"]
        CriticDense1["Dense(400) + ReLU"]
        CriticConcat["Concatenate()"]
        CriticDense2["Dense(300) + ReLU"]
        CriticOutput["Dense(1) + Linear"]
    end
    
    ActorInput --> ActorFlatten
    ActorFlatten --> ActorDense1
    ActorDense1 --> ActorDense2
    ActorDense2 --> ActorOutput
    
    CriticObsInput --> CriticFlatten
    CriticFlatten --> CriticDense1
    CriticDense1 --> CriticConcat
    CriticActionInput --> CriticConcat
    CriticConcat --> CriticDense2
    CriticDense2 --> CriticOutput
```

Sources: [examples/ddpg_mujoco.py:33-54]()

Key differences from the Pendulum example:
- Larger network: 400 and 300 units instead of 16 or 32
- Actor output uses tanh activation to bound actions
- Different architecture in the critic network (observation processed before concatenation)

### Agent Configuration

```python
memory = SequentialMemory(limit=100000, window_length=1)
random_process = OrnsteinUhlenbeckProcess(size=nb_actions, theta=.15, mu=0., sigma=.1)
agent = DDPGAgent(
    nb_actions=nb_actions, 
    actor=actor, 
    critic=critic, 
    critic_action_input=action_input,
    memory=memory, 
    nb_steps_warmup_critic=1000, 
    nb_steps_warmup_actor=1000,
    random_process=random_process, 
    gamma=.99, 
    target_model_update=1e-3,
    processor=MujocoProcessor()
)
agent.compile([Adam(lr=1e-4), Adam(lr=1e-3)], metrics=['mae'])
```

Sources: [examples/ddpg_mujoco.py:58-64]()

Key differences from the Pendulum example:
- More warmup steps (1000 vs 100)
- Lower exploration noise (sigma=0.1 vs 0.3)
- Uses custom `MujocoProcessor`
- Separate learning rates for actor (1e-4) and critic (1e-3)

### Training and Evaluation

```mermaid
graph LR
    subgraph "MuJoCo Training and Evaluation Flow"
        Fit["agent.fit(env, nb_steps=1000000, visualize=False, verbose=1)"]
        Save["agent.save_weights('ddpg_{}_weights.h5f')"]
        Test["agent.test(env, nb_episodes=5, visualize=True, nb_max_episode_steps=200)"]
    end
    
    Fit --> Save
    Save --> Test
```

Sources: [examples/ddpg_mujoco.py:69-75]()

Key differences:
- 20x more training steps (1,000,000 vs 50,000)
- Visualization disabled during training for speed

## Comparison of Examples

The following table summarizes the key differences between the two DDPG examples:

| Feature | Pendulum Example | MuJoCo Example |
|---------|------------------|---------------|
| Environment | Pendulum-v0 | HalfCheetah-v2 |
| Actor Architecture | 3 layers (16 units each) | 2 layers (400, 300 units) |
| Actor Output Activation | Linear | Tanh |
| Critic Architecture | 3 layers (32 units each) | 2 layers (400, 300 units) |
| Custom Processor | No | Yes (MujocoProcessor) |
| Training Steps | 50,000 | 1,000,000 |
| Warmup Steps | 100 | 1,000 |
| Exploration Noise (sigma) | 0.3 | 0.1 |
| Learning Rate | 0.001 for both | 1e-4 (actor), 1e-3 (critic) |
| Visualization | Enabled | Disabled |

Sources: [examples/ddpg_pendulum.py](), [examples/ddpg_mujoco.py]()

## Code-to-Concept Relationship

The following diagram shows how the DDPG concepts map to actual code entities in the examples:

```mermaid
graph TD
    subgraph "DDPG Concepts"
        Agent["DDPGAgent Class"]
        ActorNet["Actor Network"]
        CriticNet["Critic Network"]
        ReplayBuffer["Experience Replay"]
        ExpNoise["Exploration Noise"]
        PreProc["Preprocessing"]
    end
    
    subgraph "Code Entities"
        DDPGAgent["DDPGAgent in rl.agents"]
        Sequential["keras.models.Sequential"]
        Model["keras.models.Model"]
        SequentialMemory["rl.memory.SequentialMemory"]
        OUProcess["rl.random.OrnsteinUhlenbeckProcess"]
        MujocoProcessor["MujocoProcessor class"]
        WhiteningProc["WhiteningNormalizerProcessor"]
    end
    
    Agent --> DDPGAgent
    ActorNet --> Sequential
    CriticNet --> Model
    ReplayBuffer --> SequentialMemory
    ExpNoise --> OUProcess
    PreProc --> MujocoProcessor
    MujocoProcessor --> WhiteningProc
```

Sources: [examples/ddpg_pendulum.py:8-10](), [examples/ddpg_pendulum.py:24-48](), [examples/ddpg_mujoco.py:11-18](), [examples/ddpg_mujoco.py:33-53]()

## DDPG Implementation vs. Training Flow

The following diagram shows the implementation and training flow across the examples:

```mermaid
sequenceDiagram
    participant Script as "Example Script"
    participant Agent as "DDPGAgent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    participant Memory as "SequentialMemory"
    participant Process as "Random Process"
    participant Env as "Environment"
    
    Script->>Actor: Create actor model (Sequential)
    Script->>Critic: Create critic model (Model)
    Script->>Memory: Initialize memory
    Script->>Process: Initialize OrnsteinUhlenbeckProcess
    Script->>Agent: Create DDPGAgent with components
    Script->>Agent: Compile with optimizer
    
    Script->>Agent: agent.fit(env, nb_steps)
    loop For each step
        Agent->>Env: Get observation
        Agent->>Actor: Select action from state
        Agent->>Process: Add exploration noise
        Agent->>Env: Apply action
        Env->>Agent: Return next state, reward
        Agent->>Memory: Store experience
        
        opt Training step
            Agent->>Memory: Sample batch
            Agent->>Critic: Update critic
            Agent->>Actor: Update actor
            Agent->>Critic: Update target critic
            Agent->>Actor: Update target actor
        end
    end
    
    Script->>Agent: agent.save_weights()
    Script->>Agent: agent.test(env)
```

Sources: [examples/ddpg_pendulum.py:53-69](), [examples/ddpg_mujoco.py:58-75]()

---

# Page: Other Examples

# Other Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddpg_pendulum.py](examples/ddpg_pendulum.py)
- [examples/dqn_cartpole.py](examples/dqn_cartpole.py)
- [tests/integration/test_continuous.py](tests/integration/test_continuous.py)

</details>



## Purpose and Scope

This page documents additional examples in the keras-rl repository beyond the core DQN Atari and DDPG implementations. Here we cover examples for NAF (Normalized Advantage Functions), DQN with CartPole, and other implementations. For information about DQN with Atari environments, see [DQN with Atari](#4.1). For DDPG examples, see [DDPG Examples](#4.2).

## NAF (Normalized Advantage Functions) Example

Normalized Advantage Functions (NAF), also referred to as Continuous DQN, is an approach for handling continuous action spaces in reinforcement learning. Unlike DDPG, which uses an actor-critic architecture, NAF represents the Q-function in a way that allows for direct determination of optimal actions through analytical maximization.

### Implementation Structure

The NAF agent implementation requires three key components:

1. **V-model** - Estimates the state value function
2. **mu-model** - Determines the mean action (policy)
3. **L-model** - Parameterizes the advantage function

```mermaid
graph TD
    subgraph "NAF Agent Components"
        V["V_model"] --> |"State Value"| NAF["NAFAgent"]
        mu["mu_model"] --> |"Action Mean"| NAF
        L["L_model"] --> |"Advantage"| NAF
        mem["SequentialMemory"] --> NAF
        rp["OrnsteinUhlenbeckProcess"] --> |"Exploration"| NAF
    end

    NAF --> |"interacts with"| env["Environment"]
    
    subgraph "Training Process"
        NAF --> fit["fit(env, nb_steps)"]
        fit --> test["test(env, nb_episodes)"]
    end
```

Sources: [tests/integration/test_continuous.py:15-52]()

### Example Code Structure

The NAF example uses the Pendulum-v0 environment from OpenAI Gym, which has a continuous action space. The agent is structured as follows:

```mermaid
sequenceDiagram
    participant Environment as "Pendulum-v0 Environment"
    participant Agent as "NAF Agent"
    participant V as "V_model (State Value)"
    participant mu as "mu_model (Action Mean)"
    participant L as "L_model (Advantage)"
    participant Memory as "SequentialMemory"
    
    Agent->>V: Create value network
    Agent->>mu: Create policy network
    Agent->>L: Create advantage network
    Agent->>Memory: Initialize experience replay
    Agent->>Agent: Configure OrnsteinUhlenbeck process for exploration
    
    Agent->>Environment: Initialize environment
    loop Training
        Environment->>Agent: State observation
        Agent->>mu: Get action mean
        Agent->>L: Calculate advantage
        Agent->>V: Estimate state value
        Agent->>Environment: Execute action
        Environment->>Agent: Next state, reward, done
        Agent->>Memory: Store experience
        Agent->>Agent: Sample batch from memory
        Agent->>Agent: Update networks
    end
```

Sources: [tests/integration/test_continuous.py:15-52]()

### Key Implementation Details

The NAF implementation in keras-rl follows this structure:

1. **V_model**: A Sequential Keras model that predicts the state value
   ```
   V_model = Sequential()
   V_model.add(Flatten(input_shape=(1,) + env.observation_space.shape))
   V_model.add(Dense(16))
   V_model.add(Activation('relu'))
   V_model.add(Dense(1))
   ```

2. **mu_model**: A Sequential Keras model that predicts the mean action
   ```
   mu_model = Sequential()
   mu_model.add(Flatten(input_shape=(1,) + env.observation_space.shape))
   mu_model.add(Dense(16))
   mu_model.add(Activation('relu'))
   mu_model.add(Dense(nb_actions))
   ```

3. **L_model**: A functional Keras model that parameterizes the advantage function
   ```
   L_model = Model(inputs=[action_input, observation_input], outputs=x)
   ```

4. The agent is configured with these components and uses the OrnsteinUhlenbeckProcess for exploration in the continuous action space.

Sources: [tests/integration/test_continuous.py:23-47]()

## DQN with CartPole Example

This example demonstrates a simpler application of the DQN algorithm on the CartPole environment, which has discrete actions unlike the Atari environments that have more complex observation spaces.

### Implementation Overview

```mermaid
graph TD
    subgraph "DQN CartPole Example Structure"
        model["Sequential Model"] --> |"Q-Value Predictions"| dqn["DQNAgent"]
        memory["SequentialMemory"] --> dqn
        policy["BoltzmannQPolicy"] --> |"Action Selection"| dqn
    end
    
    dqn --> |"interacts with"| env["CartPole-v0 Environment"]
    
    subgraph "Workflow"
        setup["Environment Setup"] --> model_build["Build Neural Network"]
        model_build --> agent_config["Configure DQNAgent"]
        agent_config --> train["Train: dqn.fit()"]
        train --> evaluate["Evaluate: dqn.test()"]
    end
```

Sources: [examples/dqn_cartpole.py:1-52]()

### Key Components

1. **Environment**: CartPole-v0, a simpler environment with 4 state variables and 2 actions
2. **Model Architecture**: A simple sequential neural network with 3 hidden layers of 16 units each
3. **Policy**: BoltzmannQPolicy for action selection
4. **Memory**: SequentialMemory for experience replay
5. **Training Process**: Similar to the Atari example but with simpler parameters

The CartPole example uses a much smaller network compared to the Atari examples because the observation space is much simpler (4 continuous values versus pixel images).

Sources: [examples/dqn_cartpole.py:16-33]()

### DQN Configuration

The DQN agent for CartPole is configured as follows:

```
memory = SequentialMemory(limit=50000, window_length=1)
policy = BoltzmannQPolicy()
dqn = DQNAgent(model=model, nb_actions=nb_actions, memory=memory, nb_steps_warmup=10,
               target_model_update=1e-2, policy=policy)
dqn.compile(Adam(lr=1e-3), metrics=['mae'])
```

Notable parameters:
- `nb_steps_warmup=10`: Only 10 warm-up steps before training starts
- `target_model_update=1e-2`: More frequent target model updates
- Using BoltzmannQPolicy instead of EpsGreedyQPolicy commonly used in Atari examples

Sources: [examples/dqn_cartpole.py:35-41]()

## Training and Evaluation Process

Both NAF and DQN examples follow a similar workflow for training and evaluation:

```mermaid
flowchart TD
    A["Initialize Agent"] --> B["Compile Agent"]
    B --> C["Agent.fit(env, nb_steps)"]
    C --> D["Save Model Weights (Optional)"]
    D --> E["Agent.test(env, nb_episodes)"]
    
    subgraph "Agent.fit"
        F["Reset Environment"] --> G["For each step"]
        G --> H["Select Action"]
        H --> I["Execute Action"]
        I --> J["Store Experience"]
        J --> K["Training Update"]
        K --> L["End Episode if Done"]
        L --> G
    end
```

Sources: [examples/dqn_cartpole.py:42-52](), [tests/integration/test_continuous.py:48-52]()

## Common Implementation Patterns

Across the different examples in keras-rl, you can observe several common patterns:

1. **Environment Setup**:
   ```python
   env = gym.make(ENV_NAME)
   np.random.seed(123)
   env.seed(123)
   ```

2. **Model Creation**:
   - Sequential models for Q-networks and policies
   - Functional API for more complex architectures (e.g., L_model in NAF)

3. **Agent Configuration**:
   - Memory initialization (typically SequentialMemory)
   - Policy selection
   - Exploration process configuration (random process for continuous actions)

4. **Training and Evaluation Process**:
   - Agent compilation with optimizer and metrics
   - Training with `agent.fit()`
   - Evaluation with `agent.test()`
   - Saving weights after training

These patterns make it straightforward to implement new examples with different agents or environments by following the same structure.

Sources: [examples/dqn_cartpole.py:16-52](), [tests/integration/test_continuous.py:15-52]()

## Summary of Examples in keras-rl

The following table summarizes the key examples available in the keras-rl repository:

| Example | Environment | Agent Type | Action Space | Key Features |
|---------|------------|------------|--------------|--------------|
| DQN Atari | Atari Games | DQNAgent | Discrete | Pixel input, convolutional networks |
| DDPG Pendulum | Pendulum-v0 | DDPGAgent | Continuous | Actor-critic architecture |
| NAF Pendulum | Pendulum-v0 | NAFAgent | Continuous | Single network Q-function parameterization |
| DQN CartPole | CartPole-v0 | DQNAgent | Discrete | Simple state space, small network |

For additional examples and variations, refer to the repository's examples directory which contains implementations for various agent types and environments.

Sources: [examples/dqn_cartpole.py](), [examples/ddpg_pendulum.py](), [tests/integration/test_continuous.py]()

---

# Page: Random Processes

# Random Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rl/random.py](rl/random.py)

</details>



## Purpose and Scope

This document details the random process implementations in keras-rl that are primarily used for exploration in continuous action space environments. These processes add controlled noise to agents' actions to encourage exploration during training. For information about discrete exploration strategies like epsilon-greedy, see [Policies](#2.2).

## Random Process Architecture

The random processes in keras-rl follow a hierarchical class structure designed for flexibility and extensibility:

```mermaid
classDiagram
    class "RandomProcess" {
        <<abstract>>
        +reset_states()
    }
    
    class "AnnealedGaussianProcess" {
        +mu: float
        +sigma: float
        +sigma_min: float
        +n_steps: int
        +current_sigma(): float
    }
    
    class "GaussianWhiteNoiseProcess" {
        +size: int
        +sample(): ndarray
    }
    
    class "OrnsteinUhlenbeckProcess" {
        +theta: float
        +dt: float
        +x_prev: ndarray
        +sample(): ndarray
        +reset_states()
    }
    
    "RandomProcess" <|-- "AnnealedGaussianProcess"
    "AnnealedGaussianProcess" <|-- "GaussianWhiteNoiseProcess"
    "AnnealedGaussianProcess" <|-- "OrnsteinUhlenbeckProcess"
```

Sources: [rl/random.py:5-58]()

The base `RandomProcess` class defines the minimal interface for all random processes. The `AnnealedGaussianProcess` extends this with the ability to gradually reduce noise magnitude over time, facilitating the transition from exploration to exploitation during training.

## Random Process Types

### Gaussian White Noise Process

The `GaussianWhiteNoiseProcess` implements simple Gaussian noise sampling from a normal distribution:

```mermaid
graph TD
    subgraph "GaussianWhiteNoiseProcess"
        Params["Parameters:
        - mu (mean)
        - sigma (std dev)
        - sigma_min
        - n_steps_annealing
        - size (output dimension)"] --> Sample["sample():
        np.random.normal(mu, current_sigma, size)"]
    end
```

Sources: [rl/random.py:31-39]()

Key characteristics:
- Independent samples: Each noise sample is independent of previous ones
- No temporal structure: Noise has no time-dependent correlation
- Annealing capability: Noise magnitude can decrease over time 
- Implementation: Simple normal distribution sampling

### Ornstein-Uhlenbeck Process

The `OrnsteinUhlenbeckProcess` generates temporally correlated noise, particularly useful for physical control problems where actions should change smoothly:

```mermaid
graph LR
    subgraph "Ornstein-Uhlenbeck Process"
        Previous["x_t-1"] --> Update["x_t = x_t-1 + θ(μ - x_t-1)dt + σ√dt·N(0,1)"]
        Update --> Current["x_t"]
        Current --> |"Next step"| Previous
    end
```

Sources: [rl/random.py:42-58]()

Key characteristics:
- Mean-reverting: The process tends to drift toward its mean value μ
- Temporally correlated: Each sample depends on the previous sample
- Controlled volatility: Parameter θ controls how quickly the process reverts to the mean
- Physical relevance: Well-suited for physical control tasks requiring smooth action changes

The implementation follows the standard update equation as shown in the diagram above, with the exact code at [rl/random.py:52]().

## Noise Annealing

Both noise processes support annealing through the `AnnealedGaussianProcess` parent class:

```mermaid
graph TD
    Start["Training Start"] --> Initial["Initial sigma = σ"]
    Initial --> |"Training progresses"| Annealing["Sigma decreases linearly"]
    Annealing --> Final["Final sigma = σ_min"]
    
    subgraph "Sigma Calculation"
        Formula["σ_current = max(σ_min, m * steps + c)
        where m = -(σ - σ_min)/n_steps_annealing"]
    end
```

Sources: [rl/random.py:10-28]()

The annealing process:
1. Begins with initial standard deviation (`sigma`)
2. Linearly decreases according to a computed slope
3. Reaches a minimum value (`sigma_min`)
4. Occurs over a specified number of steps (`n_steps_annealing`)

This enables smooth transition from exploration (high noise) to exploitation (low noise) over the course of training.

## Usage in Agents

Random processes are primarily used in continuous action space agents such as DDPG and NAF:

```mermaid
graph TD
    subgraph "Agent Integration"
        DDPG["DDPGAgent"] --> |"uses"| OU["OrnsteinUhlenbeckProcess"]
        NAF["NAFAgent"] --> |"uses"| OU
    end
    
    subgraph "Action Selection Flow"
        Agent["Agent"] --> |"1. Get action from"| Network["Actor Network"]
        Network --> |"2. Return deterministic action"| Action["Deterministic Action"]
        Action --> |"3. Add noise"| Noise["action + noise"]
        RP["random_process.sample()"] --> |"Generates"| Noise
        Noise --> |"4. Apply to"| Env["Environment"]
    end
```

The typical usage pattern in an agent:

1. Initialize a random process in the agent constructor
2. Reset the process state at the beginning of each episode via `reset_states()`
3. Add noise from `sample()` to deterministic actions during training
4. Utilize the annealing mechanism to gradually reduce exploration

## Process Selection Guidelines

When choosing a random process for exploration, consider these guidelines:

| Process Type | Best For | Characteristics |
|--------------|----------|-----------------|
| Gaussian White Noise | Simple problems, discrete timesteps | Independent samples, simple implementation |
| Ornstein-Uhlenbeck | Physical control, continuous timesteps | Temporally correlated, mean-reverting, smooth transitions |

For most physical control problems (robotics, pendulums, etc.), the Ornstein-Uhlenbeck process is recommended due to its temporal correlation properties which produce more natural exploration behavior.

## Implementation Details

### Process Parameters

When configuring random processes, the following parameters are important:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `mu` | Mean of the noise distribution | 0.0 (for zero-centered noise) |
| `sigma` | Initial standard deviation | 0.1-0.3 (environment dependent) |
| `sigma_min` | Minimum standard deviation | 0.01-0.1 (for final exploitation) |
| `n_steps_annealing` | Steps to reach minimum sigma | 10,000-1,000,000 (task dependent) |
| `theta` (OU only) | Mean reversion rate | 0.15-0.3 (higher = faster reversion) |
| `dt` (OU only) | Time step size | 0.01-0.1 (simulation dependent) |

### Example Configuration

A typical configuration for the Ornstein-Uhlenbeck process in a DDPG agent:

```python
# For a typical control problem
random_process = OrnsteinUhlenbeckProcess(
    theta=0.15,         # Mean reversion rate
    mu=0.0,             # Mean (usually zero)
    sigma=0.2,          # Initial noise magnitude 
    dt=0.01,            # Time step
    sigma_min=0.05,     # Final noise magnitude
    n_steps_annealing=100000  # Annealing duration
)
```

## Conclusion

Random processes provide the exploration mechanism for continuous action space reinforcement learning algorithms. The selection of an appropriate process and its parameters can significantly impact learning efficiency. The keras-rl library implements both simple Gaussian White Noise and temporally-correlated Ornstein-Uhlenbeck processes, with support for annealing to smoothly transition from exploration to exploitation during training.

Sources: [rl/random.py:1-59]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides information for developers who want to contribute to the keras-rl project. It covers setting up a development environment, running tests, understanding the continuous integration system, and guidelines for contributing to the project.

For detailed information about testing procedures, see [Testing](#6.1).

## Setting Up a Development Environment

To contribute to keras-rl, you'll need to set up an appropriate development environment with all required dependencies.

### Prerequisites

The keras-rl library requires the following dependencies:
- Python (2.7 or 3.6 supported)
- Keras (>= 2.0.7)
- TensorFlow or Theano (as backend for Keras)
- OpenAI Gym (for reinforcement learning environments)
- Additional libraries for testing: numpy, matplotlib, pandas, h5py, pytest

### Installation for Development

You can install keras-rl in development mode using the following steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/keras-rl/keras-rl.git
   cd keras-rl
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

3. Install additional dependencies for development:
   ```bash
   pip install pytest pytest-pep8 pytest-xdist
   pip install gym numpy matplotlib pandas h5py
   pip install tensorflow  # or pip install theano
   ```

### Development Workflow

The typical development workflow follows these steps:

```mermaid
graph TD
    subgraph "Development Process"
        Clone["git clone keras-rl/keras-rl"] --> InstallDev["pip install -e ."]
        InstallDev --> Implement["Implement Feature/Fix"]
        Implement --> ModifyAgents["Modify Agent Classes (rl/agents/)"]
        Implement --> ModifyMemory["Modify Memory Classes (rl/memory.py)"]
        Implement --> ModifyPolicy["Modify Policy Classes (rl/policy.py)"]
        ModifyAgents --> WriteTests["Write Tests (tests/)"]
        ModifyMemory --> WriteTests
        ModifyPolicy --> WriteTests
        WriteTests --> RunTests["pytest tests/"]
        RunTests --> |"Pass"| PR["Create Pull Request"]
        RunTests --> |"Fail"| Implement
        PR --> TravisCI["Travis CI (.travis.yml)"]
        TravisCI --> |"Pass"| Review["Code Review"]
        TravisCI --> |"Fail"| Implement
        Review --> |"Approved"| Merge["Merge to master"]
        Review --> |"Changes Requested"| Implement
    end
```

Sources: [.travis.yml:24-53](), [setup.py:1-16]()

## Testing Framework

The keras-rl project uses pytest for testing and integrates with Travis CI for continuous integration.

### Test Structure

The tests are organized into:
- Unit tests in the `tests/` directory
- Integration tests in the `tests/integration/` directory
- PEP8 style checking

### Running Tests Locally

You can run tests using pytest with the following commands:

```bash
# Run all unit tests
pytest tests/

# Run integration tests
pytest tests/integration/

# Run PEP8 style checks
pytest --pep8 -m pep8 -n0
```

The `-n0` flag for PEP8 tests disables parallel execution, which helps avoid issues with the style checker.

### Test Environment Configuration

Tests can be run with different Keras backends. You can configure this by setting the `KERAS_BACKEND` environment variable:

```bash
# For TensorFlow backend
KERAS_BACKEND=tensorflow pytest tests/

# For Theano backend
KERAS_BACKEND=theano pytest tests/
```

Sources: [.travis.yml:55-67]()

## Continuous Integration

The project uses Travis CI for continuous integration to ensure compatibility across different Python versions and Keras backends.

### Travis CI Configuration

The Travis CI setup is defined in `.travis.yml` and includes a build matrix that tests multiple combinations of environments.

```mermaid
graph TD
    subgraph "Travis CI Test Matrix (.travis.yml)"
        TravisCI["Travis CI"] --> Python27["Python 2.7"]
        TravisCI --> Python36["Python 3.6"]
        
        Python27 --> Theano27["KERAS_BACKEND=theano"]
        Python27 --> TF27["KERAS_BACKEND=tensorflow"]
        
        Python36 --> Theano36["KERAS_BACKEND=theano"]
        Python36 --> TF36["KERAS_BACKEND=tensorflow"]
        
        Theano27 --> UT1["py.test tests/"]
        Theano27 --> IT1["py.test tests/integration"]
        
        TF27 --> UT2["py.test tests/"]
        TF27 --> IT2["py.test tests/integration"]
        TF27 --> PEP8["py.test --pep8 -m pep8 -n0"]
        
        Theano36 --> UT3["py.test tests/"]
        Theano36 --> IT3["py.test tests/integration"]
        
        TF36 --> UT4["py.test tests/"]
        TF36 --> IT4["py.test tests/integration"]
    end
```

Sources: [.travis.yml:4-23](), [.travis.yml:55-67]()

### Travis Build Process

The Travis CI build process follows these steps:

1. Set up the Python environment with Miniconda
2. Install dependencies (numpy, matplotlib, pandas, pytest, h5py)
3. Install the specified backend (TensorFlow or Theano)
4. Install Gym for environment simulation
5. Install Keras (>= 2.0.7)
6. Install keras-rl
7. Configure the Keras backend
8. Run the appropriate tests based on the test mode

This ensures that the code works across different Python versions and with both Keras backends.

Sources: [.travis.yml:24-67]()

## Package Configuration

The package is configured using standard Python packaging tools with minimal dependencies.

### Package Files

The main configuration files are:

| File | Purpose |
|------|---------|
| `setup.py` | Defines package metadata, version, and dependencies |
| `setup.cfg` | Points to README.md for package description |

### Dependencies

The main dependencies as defined in `setup.py` are:
- `keras>=2.0.7` (required)
- `gym` (optional, for reinforcement learning environments)

The package follows standard Python packaging conventions, making it easy to install with pip.

Sources: [setup.py:5-16](), [setup.cfg:1-3]()

## Contributing Guidelines

When contributing to keras-rl, follow these guidelines:

1. Ensure all tests pass before submitting a pull request
2. Follow PEP8 style guidelines
3. Add tests for new features
4. Update documentation as needed

### Coding Style

The project follows PEP8 style guidelines, which are enforced through the continuous integration system. You can check your code style locally using:

```bash
pytest --pep8 -m pep8
```

Sources: [.travis.yml:63-64]()

### Pull Request Process

1. Fork the repository and create your branch from `master`
2. Ensure the test suite passes locally
3. Submit a pull request
4. The Travis CI system will automatically run tests
5. After review and CI pass, the PR may be merged

## Versioning

The project uses semantic versioning. The current version can be found in `setup.py` and is currently set to 0.4.2.

Sources: [setup.py:6]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/duel_dqn_cartpole.py](examples/duel_dqn_cartpole.py)
- [examples/sarsa_cartpole.py](examples/sarsa_cartpole.py)
- [pytest.ini](pytest.ini)
- [tests/integration/test_discrete.py](tests/integration/test_discrete.py)
- [tests/rl/test_util.py](tests/rl/test_util.py)

</details>



## Purpose and Scope

This document describes the testing framework used in the keras-rl repository, providing guidance on how to run tests and understand the testing architecture. Testing ensures that the reinforcement learning agents, memory systems, and utilities function correctly and consistently. For information about utilities used in testing, see [Utilities](#6.2).

## Testing Framework Overview

The keras-rl repository uses pytest as its testing framework. Tests are organized into unit and integration tests that verify the functionality of individual components and the interaction between components, respectively.

```mermaid
graph TD
    subgraph "Testing Framework"
        pytest["pytest Testing Engine"]
        pytest_config["pytest.ini Configuration"]
        pytest --> pytest_config
    end
    
    subgraph "Test Types"
        unit["Unit Tests"]
        integration["Integration Tests"]
    end
    
    subgraph "Test Components"
        agent_tests["Agent Tests"]
        utility_tests["Utility Tests"]
        custom_env["Custom Test Environments"]
    end
    
    pytest --> unit
    pytest --> integration
    integration --> agent_tests
    unit --> utility_tests
    agent_tests --> custom_env
```

Sources: [pytest.ini](), [tests/integration/test_discrete.py](), [tests/rl/test_util.py]()

## Test Organization

The tests in keras-rl are divided into two main categories:

1. **Integration Tests**: Located in the `tests/integration/` directory, these tests verify that the different reinforcement learning agents work correctly on simple environments.

2. **Unit Tests**: Located in the `tests/rl/` directory, these tests verify that individual utility functions and components work as expected.

```mermaid
classDiagram
    class "Agent Tests" {
        test_dqn()
        test_double_dqn()
        test_cem()
        test_duel_dqn()
        test_sarsa()
    }
    
    class "Utility Tests" {
        test_clone_sequential_model()
        test_clone_graph_model()
        test_clone_optimizer()
        test_huber_loss()
        test_whitening_normalizer()
    }
    
    class "Test Environment" {
        TwoRoundDeterministicRewardEnv
    }
    
    "Agent Tests" --> "Test Environment" : uses
```

Sources: [tests/integration/test_discrete.py](), [tests/rl/test_util.py]()

## Running Tests

To run tests in the keras-rl repository, you need to have pytest installed. The repository uses a pytest configuration file (`pytest.ini`) to define test behavior.

### Running All Tests

```bash
pytest
```

### Running Specific Test Files

```bash
pytest tests/integration/test_discrete.py
pytest tests/rl/test_util.py
```

### Running Specific Tests

```bash
pytest tests/integration/test_discrete.py::test_dqn
```

### Pytest Configuration

The `pytest.ini` file configures the test execution with several options:

- Verbose output (`-v`)
- Parallel test execution (`-n 2`)
- Display of test durations (`--durations=10`)
- PEP-8 style exceptions

Sources: [pytest.ini]()

## Test Environments

The tests use a custom environment called `TwoRoundDeterministicRewardEnv`, which is designed to be simple and deterministic for testing purposes. This environment is defined in the `utils.gym.envs` module and used in the integration tests.

The environment is designed to provide consistent results when agents are trained on it, making it suitable for testing that agents learn correctly.

### Key Test Environment Characteristics:

- Simple, deterministic rewards
- Consistent behavior for reproducible tests
- Small state and action spaces for quick testing

Sources: [tests/integration/test_discrete.py:12-12]()

## Agent Testing

The integration tests for agents follow a common pattern:

1. Create an instance of the test environment
2. Set random seeds for reproducibility
3. Create a simple neural network model
4. Configure the agent with the model and appropriate parameters
5. Train the agent for a fixed number of steps
6. Test the agent and assert that it achieves the expected reward

Here's a table of the agent tests included in the repository:

| Test Function | Agent | Features Tested |
|--------------|-------|-----------------|
| `test_dqn` | DQNAgent | Basic DQN functionality |
| `test_double_dqn` | DQNAgent | Double DQN functionality |
| `test_duel_dqn` | DQNAgent | Dueling network architecture |
| `test_cem` | CEMAgent | Cross-Entropy Method |
| `test_sarsa` | SARSAAgent | SARSA algorithm |

Sources: [tests/integration/test_discrete.py:15-135]()

## Utility Testing

Unit tests verify that utility functions work correctly. Key utility tests include:

1. **Model Cloning**: Tests that model architectures are correctly cloned
2. **Optimizer Cloning**: Tests that optimizer configurations are correctly cloned
3. **Loss Functions**: Tests that loss functions like Huber loss work correctly
4. **Normalization**: Tests that the whitening normalizer correctly normalizes and denormalizes data

Sources: [tests/rl/test_util.py:14-85]()

## Test Workflow

The following diagram illustrates the typical workflow for testing an agent in keras-rl:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Env as "Test Environment"
    participant Agent as "RL Agent"
    participant Model as "Neural Network Model"
    
    Test->>Env: Create environment
    Test->>Test: Set random seeds
    Test->>Model: Create simple model
    Test->>Agent: Initialize with model
    Test->>Agent: Compile with optimizer
    
    Test->>Agent: fit(env, nb_steps)
    loop Training
        Agent->>Env: Get observation
        Env->>Agent: Return observation
        Agent->>Model: Forward pass
        Model->>Agent: Action values
        Agent->>Env: Take action
        Env->>Agent: Return reward, next state
        Agent->>Agent: Update model
    end
    
    Test->>Agent: test(env, nb_episodes)
    loop Testing
        Agent->>Env: Get observation
        Env->>Agent: Return observation
        Agent->>Model: Forward pass
        Model->>Agent: Action values
        Agent->>Env: Take action
        Env->>Agent: Return reward, next state
    end
    
    Test->>Test: Assert expected reward
```

Sources: [tests/integration/test_discrete.py:15-38](), [tests/integration/test_discrete.py:115-135]()

## Best Practices for Testing

When writing tests for keras-rl, consider the following best practices:

1. **Set Random Seeds**: Always set random seeds for NumPy, the environment, and Python's random module to ensure reproducible results.
   ```python
   np.random.seed(123)
   env.seed(123)
   random.seed(123)
   ```

2. **Use Simple Models**: Use small, simple models for testing to keep test execution fast.

3. **Use Appropriate Assertions**: Use `assert_allclose` from NumPy for comparing numerical results with an appropriate tolerance.

4. **Isolate Components**: When testing individual components, isolate them from other parts of the system.

5. **Test Edge Cases**: Include tests for edge cases and error conditions.

Sources: [tests/integration/test_discrete.py:16-19](), [tests/integration/test_discrete.py:38](), [tests/rl/test_util.py:4]()

## Example Test Case

Here's an example of a test case from the repository:

```python
def test_dqn():
    env = TwoRoundDeterministicRewardEnv()
    np.random.seed(123)
    env.seed(123)
    random.seed(123)
    nb_actions = env.action_space.n

    # Build a simple model
    model = Sequential()
    model.add(Dense(16, input_shape=(1,)))
    model.add(Activation('relu'))
    model.add(Dense(nb_actions))
    model.add(Activation('linear'))

    memory = SequentialMemory(limit=1000, window_length=1)
    policy = EpsGreedyQPolicy(eps=.1)
    dqn = DQNAgent(model=model, nb_actions=nb_actions, memory=memory, nb_steps_warmup=50,
                   target_model_update=1e-1, policy=policy, enable_double_dqn=False)
    dqn.compile(Adam(lr=1e-3))

    dqn.fit(env, nb_steps=2000, visualize=False, verbose=0)
    policy.eps = 0.
    h = dqn.test(env, nb_episodes=20, visualize=False)
    assert_allclose(np.mean(h.history['episode_reward']), 3.)
```

This test case:
1. Sets up a test environment
2. Configures a simple model
3. Creates and configures a DQN agent
4. Trains the agent for 2000 steps
5. Tests the agent for 20 episodes
6. Asserts that the average reward is close to the expected value (3.0)

Sources: [tests/integration/test_discrete.py:15-38]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/common/__init__.py](rl/common/__init__.py)
- [rl/common/tile_images.py](rl/common/tile_images.py)
- [tests/rl/test_util.py](tests/rl/test_util.py)

</details>



## Introduction

The keras-rl library provides several utility functions and classes that support reinforcement learning implementation and development. These utilities handle common tasks such as model cloning, optimizer duplication, custom loss functions, data normalization, and visualization. This page documents these utilities and explains how they are used within the framework.

For information about testing these utilities, see [Testing](#6.1).

## Model and Optimizer Utilities

The model manipulation utilities are core components that support agent implementations by providing functionality to duplicate Keras models and optimizers, which is essential for algorithms like DQN that require target networks.

```mermaid
graph TD
    subgraph "Model Utilities"
        clone_model["clone_model()"] --> Sequential["Sequential Models"]
        clone_model --> Graph["Graph Models"]
        clone_optimizer["clone_optimizer()"] --> SGD["SGD"]
        clone_optimizer --> Adam["Adam"]
        clone_optimizer --> RMSprop["RMSprop"]
        clone_optimizer --> String["String Identifier"]
    end

    subgraph "Usage in Agents"
        DQN["DQNAgent"] --> |"Creates target_model"| clone_model
        DDPG["DDPGAgent"] --> |"Creates target_actor/critic"| clone_model
        NAF["NAFAgent"] --> |"Creates target models"| clone_model
        Agents["Agents"] --> |"Clones optimizer for target networks"| clone_optimizer
    end
```

Sources: [tests/rl/test_util.py:14-62]()

### clone_model

The `clone_model` function creates an exact copy of a Keras model, including its architecture and weights. This is particularly important for algorithms like DQN that use a separate target network that is periodically updated.

The function supports both Sequential and functional API (Graph) models:

```
clone_model(model)
```

- **Input**: A Keras model (Sequential or functional API)
- **Output**: A new model with the same architecture and weights

### clone_optimizer

The `clone_optimizer` function duplicates a Keras optimizer with all its configurations (learning rate, momentum, etc.).

```
clone_optimizer(optimizer)
```

- **Input**: A Keras optimizer or a string identifier (e.g., 'sgd', 'adam')
- **Output**: A new optimizer with the same configuration

## Loss Functions

### huber_loss

The `huber_loss` function implements the Huber loss, which is commonly used in reinforcement learning algorithms like DQN. It combines the benefits of Mean Squared Error (MSE) for small errors and Mean Absolute Error (MAE) for large errors, making it more robust to outliers.

```mermaid
graph LR
    subgraph "huber_loss"
        y_true["y_true"] --> huber["huber_loss()"]
        y_pred["y_pred"] --> huber
        delta["delta threshold"] --> huber
        huber --> loss["loss value"]
    end

    subgraph "Behavior"
        small["Error < delta"] --> |"Quadratic loss"| quadratic["0.5 * (error)²"]
        large["Error ≥ delta"] --> |"Linear loss"| linear["delta * (|error| - 0.5*delta)"]
    end
```

Sources: [tests/rl/test_util.py:63-68]()

The function signature is:

```
huber_loss(y_true, y_pred, delta)
```

- **y_true**: The target values
- **y_pred**: The predicted values
- **delta**: The threshold at which the loss changes from quadratic to linear (default is often 1.0)

## Normalization Utilities

### WhiteningNormalizer

The `WhiteningNormalizer` class provides functionality to normalize and denormalize data by whitening (zero mean, unit variance). This is useful for preprocessing observations in reinforcement learning to improve training stability.

```mermaid
flowchart TD
    subgraph "WhiteningNormalizer"
        init["initialize(shape)"] --> update["update(observations)"]
        update --> normalize["normalize(observations)"]
        normalize --> denormalize["denormalize(normalized_observations)"]
    end

    subgraph "Internal State"
        update --> mean["mean"]
        update --> std["standard deviation"]
    end

    subgraph "Usage Flow"
        raw["Raw Observations"] --> update
        raw --> normalize
        normalize --> normalized["Normalized Observations"]
        normalized --> Agent["Agent Training"]
        normalized --> denormalize
        denormalize --> original["Original Scale Observations"]
    end
```

Sources: [tests/rl/test_util.py:71-85]()

Key functionalities:

- **Initialization**: Create a normalizer with a specific input shape
- **Update**: Update the internal statistics (mean, std) based on new observations
- **Normalize**: Transform observations to have zero mean and unit variance
- **Denormalize**: Revert normalized observations back to the original scale

## Visualization Utilities

### tile_images

The `tile_images` function arranges multiple images into a single tiled image grid, which is useful for visualizing multiple frames or states in reinforcement learning environments.

```mermaid
graph TD
    subgraph "tile_images Function"
        input["Input: N images (n,h,w,c)"] --> tile["tile_images()"]
        tile --> output["Output: Single tiled image (H*h, W*w, c)"]
    end

    subgraph "Processing Steps"
        calc["Calculate grid dimensions (H,W)"] --> reshape1["Reshape to (H,W,h,w,c)"]
        reshape1 --> transpose["Transpose to (0,2,1,3,4)"]
        transpose --> reshape2["Reshape to (H*h, W*w, c)"]
    end
```

Sources: [rl/common/tile_images.py:1-22]()

Function signature:

```
tile_images(img_nhwc)
```

- **Input**: A list or array of images with shape (n, height, width, channels)
- **Output**: A single tiled image with shape (H*height, W*width, channels) where H and W are calculated to form a grid as close to square as possible

## Relationship to Other Components

The utilities in keras-rl are used throughout the codebase to support the implementation of various reinforcement learning algorithms. The following diagram illustrates how these utilities integrate with other components in the system:

```mermaid
graph TD
    subgraph "Utilities"
        clone_model["clone_model()"]
        clone_optimizer["clone_optimizer()"]
        huber_loss["huber_loss()"]
        WhiteningNormalizer["WhiteningNormalizer"]
        tile_images["tile_images()"]
    end

    subgraph "Core Components"
        Agents["Agent Classes"]
        Memory["Memory"]
        Policy["Policy"]
        Processor["Processor"]
    end

    clone_model --> |"Creates target networks"| Agents
    clone_optimizer --> |"Configures optimizers"| Agents
    huber_loss --> |"Used as loss function"| Agents
    WhiteningNormalizer --> |"Can be used in"| Processor
    tile_images --> |"Visualizes"| Environment["Environment Frames"]

    Environment --> Agents
```

Sources: [tests/rl/test_util.py:1-90](), [rl/common/tile_images.py:1-22]()

## Usage Examples

### Using clone_model in DQN

In the DQN algorithm, `clone_model` is used to create a target network that slowly tracks the main network:

```python
# Main network is created and compiled
model = create_model()
model.compile(optimizer='adam', loss='mse')

# Target network is created using clone_model
target_model = clone_model(model)
target_model.compile(optimizer='adam', loss='mse')

# The weights are periodically updated from the main model to the target model
```

### Using WhiteningNormalizer in a Processor

The `WhiteningNormalizer` can be incorporated into a custom processor to normalize observations:

```python
class NormalizingProcessor(Processor):
    def __init__(self, shape):
        self.normalizer = WhiteningNormalizer(shape)
        self.update_stats = True
        
    def process_observation(self, observation):
        if self.update_stats:
            self.normalizer.update(np.array([observation]))
        return self.normalizer.normalize(np.array([observation]))[0]
```

## Summary

The utilities in keras-rl provide essential functionality for reinforcement learning implementation:

| Utility | Purpose | Used By |
|---------|---------|---------|
| `clone_model` | Creates exact copies of Keras models | DQN, DDPG, NAF agents |
| `clone_optimizer` | Duplicates Keras optimizers | Various agents |
| `huber_loss` | Implements robust loss function | DQN and similar agents |
| `WhiteningNormalizer` | Normalizes input data | Can be used in processors |
| `tile_images` | Arranges images in a grid | Visualization tools |

These utilities simplify common tasks in reinforcement learning implementation and help maintain clean, modular code throughout the keras-rl library.