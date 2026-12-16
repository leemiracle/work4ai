# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [docs/basics/installation.md](docs/basics/installation.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements-all.txt](requirements-all.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorforce/__init__.py](tensorforce/__init__.py)
- [tensorforce/environments/environment.py](tensorforce/environments/environment.py)
- [tensorforce/environments/openai_gym.py](tensorforce/environments/openai_gym.py)
- [tensorforce/execution/runner.py](tensorforce/execution/runner.py)
- [test/test_environments.py](test/test_environments.py)

</details>



Tensorforce is an open-source deep reinforcement learning framework built on top of TensorFlow. It provides a modular, flexible library design for applied reinforcement learning in research and practical applications. This page introduces the framework's purpose, design philosophy, and high-level architecture.

**Note**: As indicated in the repository README, this project is no longer maintained.

For specific implementation details about agents, see [Agent Implementations](#3). For environment integration details, see [Environment Interface](#2.2).

## Core Design Philosophy

Tensorforce follows three key design principles that differentiate it from other reinforcement learning frameworks:

1. **Modular component-based design**: Features are implemented to be as generally applicable and configurable as possible, potentially at some cost of faithfully resembling details from academic papers.

2. **Separation of RL algorithm and application**: Algorithms are agnostic to the type and structure of inputs (states/observations) and outputs (actions/decisions), as well as the interaction with the application environment.

3. **Full-on TensorFlow models**: The entire reinforcement learning logic, including control flow, is implemented in TensorFlow to enable portable computation graphs independent of application programming language, and to facilitate model deployment.

Sources: [README.md:16-25]()

## High-Level System Architecture

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Abstractions"
        Agent["Agent"]
        Environment["Environment"]
        Runner["Runner"]
    end

    subgraph "Agent Internals"
        Model["Model"]
        Memory["Memory"]
        Network["Network"]
        Distribution["Distribution"]
        Optimizer["Optimizer"]
        Policy["Policy"]
        RewardEstimation["Reward Estimation"]
    end

    Agent --> Model
    Model --> Network
    Model --> Memory
    Model --> Policy
    Policy --> Distribution
    Model --> Optimizer
    Model --> RewardEstimation
    
    Runner --> Agent
    Runner --> Environment
    Agent -.-> Environment
```

The architecture revolves around three main abstractions:

- **Agent**: Handles decision-making and learning, encapsulating various reinforcement learning algorithms
- **Environment**: Defines the problem space and interaction interface
- **Runner**: Orchestrates the training and evaluation process between agents and environments

The Agent contains a Model, which integrates various components like Network, Memory, Policy, Distribution, Optimizer, and Reward Estimation.

Sources: [tensorforce/__init__.py:22-25](), [README.md:144-149]()

### Training Loop Flow

```mermaid
sequenceDiagram
    participant Runner
    participant Agent
    participant Environment
    
    Runner->>Environment: reset()
    Environment-->>Runner: initial_states
    
    loop For each timestep
        Runner->>Agent: act(states)
        Agent-->>Runner: actions
        
        Runner->>Environment: execute(actions)
        Environment-->>Runner: next_states, terminal, reward
        
        Runner->>Agent: observe(terminal, reward)
        
        alt Update condition met
            Agent->>Agent: update()
        end
    end
```

This diagram illustrates the basic training loop in Tensorforce:
1. The Runner initializes the environment
2. For each timestep, the Agent selects actions based on current state
3. The Environment executes actions and returns next states, terminal flags, and rewards
4. The Agent observes outcomes and periodically updates its policy

Sources: [tensorforce/execution/runner.py:25-699](), [README.md:76-111]()

## Core Components

### Agent

The Agent is the central component implementing reinforcement learning algorithms. It provides a standardized interface for interaction with environments through actions and observations.

```mermaid
classDiagram
    class Agent {
        +create(agent, environment, **kwargs)
        +load(directory, filename, format, environment)
        +initialize()
        +reset()
        +act(states, internals, independent, deterministic)
        +observe(terminal, reward)
        +save(directory, filename, format, append)
    }
    class TensorforceAgent {
        -model: TensorforceModel
        +experience(states, actions, terminal, reward)
    }
    
    Agent <|-- TensorforceAgent
    TensorforceAgent <|-- PPO
    TensorforceAgent <|-- DQN
    TensorforceAgent <|-- VPG
    TensorforceAgent <|-- TRPO
    TensorforceAgent <|-- A2C
    TensorforceAgent <|-- AC
```

The framework implements various reinforcement learning algorithms:
- **Policy Gradient**: VPG (Vanilla Policy Gradient), PPO (Proximal Policy Optimization), TRPO (Trust Region Policy Optimization)
- **Value-Based**: DQN (Deep Q-Network), Double DQN, Dueling DQN
- **Actor-Critic**: A2C (Advantage Actor-Critic), AC (Actor-Critic), DPG (Deterministic Policy Gradient)

Sources: [tensorforce/__init__.py:24](), [README.md:146-149]()

### Environment

The Environment interface defines how agents interact with problems. It provides methods to reset the environment, execute actions, and receive observations and rewards.

```mermaid
graph TD
    subgraph "Environment Interface"
        Environment["Environment"]
        EnvironmentWrapper["EnvironmentWrapper"]
        RemoteEnvironment["RemoteEnvironment"]
    end
    
    subgraph "Environment Implementations"
        OpenAIGym["OpenAIGym"]
        ALE["ALE"]
        OpenAIRetro["OpenAIRetro"]
        ViZDoom["ViZDoom"]
        Others["Other Environments"]
    end
    
    Environment --> EnvironmentWrapper
    Environment --> RemoteEnvironment
    EnvironmentWrapper --> OpenAIGym
    EnvironmentWrapper --> ALE
    EnvironmentWrapper --> OpenAIRetro
    EnvironmentWrapper --> ViZDoom
    EnvironmentWrapper --> Others
```

Key environment interface methods:
- `states()`: Returns state space specification
- `actions()`: Returns action space specification
- `reset()`: Resets environment for a new episode
- `execute(actions)`: Executes actions and returns next state, terminal flag, and reward

Tensorforce provides adapters for numerous environments including:
- OpenAI Gym (standard RL environments)
- Arcade Learning Environment (Atari games)
- OpenAI Retro (classic video games)
- ViZDoom (first-person shooters)
- And more

Sources: [tensorforce/environments/environment.py:33-250](), [tensorforce/environments/openai_gym.py:24-498](), [README.md:155-161]()

### Runner

The Runner orchestrates the interaction between agents and environments, coordinating the training and evaluation process.

Key Runner methods:
- `__init__()`: Initialize with agent and environment(s)
- `run()`: Execute specified number of episodes/timesteps/updates
- `close()`: Clean up resources

The Runner supports features like:
- Parallel environment execution
- Episode and evaluation callbacks
- Progress tracking with tqdm
- Customizable evaluation metrics

Sources: [tensorforce/execution/runner.py:25-699]()

## Support Subsystems

### Memory System

```mermaid
graph TD
    subgraph "Memory Management"
        Memory["Memory"]
        Queue["Queue"]
        Replay["Replay"]
        PrioritizedReplay["PrioritizedReplay"]
    end
    
    Memory --> Queue
    Queue --> Replay
    Replay --> PrioritizedReplay
```

The Memory system stores and retrieves agent experiences for training:
- **Queue**: Simple batch buffer memory
- **Replay**: Random replay memory
- **PrioritizedReplay**: Prioritized experience replay

Sources: [README.md:133-134]()

### Distribution System

```mermaid
graph TD
    subgraph "Action Distributions"
        Distribution["Distribution"]
        Categorical["Categorical"]
        Gaussian["Gaussian"]
        Beta["Beta"]
        Bernoulli["Bernoulli"]
    end
    
    Distribution --> Categorical
    Distribution --> Gaussian
    Distribution --> Beta
    Distribution --> Bernoulli
```

The Distribution system handles probability distributions for action selection:
- **Categorical**: For discrete actions (finite integer values)
- **Gaussian**: For continuous actions (unbounded real values)
- **Beta**: For range-constrained continuous actions
- **Bernoulli**: For boolean actions

Sources: [README.md:133]()

### Network Architecture System

```mermaid
graph TD
    subgraph "Neural Networks"
        Network["Network"]
        LayerbasedNetwork["LayerbasedNetwork"]
        LayeredNetwork["LayeredNetwork"]
        AutoNetwork["AutoNetwork"]
    end
    
    Network --> LayerbasedNetwork
    LayerbasedNetwork --> LayeredNetwork
    LayeredNetwork --> AutoNetwork
    
    subgraph "Layer Types"
        Layer["Layer"]
        Dense["Dense"]
        Conv2d["Conv2d"]
        LSTM["LSTM"]
        Preprocessing["PreprocessingLayer"]
    end
    
    LayerbasedNetwork --> Layer
```

The Network system defines neural network architectures for policies and value functions:
- Support for various layer types (fully-connected, convolutions, embeddings, RNNs)
- Multi-state inputs and layer reuse
- Directed acyclic graph structures
- Keras layer integration

Sources: [README.md:130-132]()

## Quickstart Example

```python
from tensorforce import Agent, Environment

# Create environment
environment = Environment.create(
    environment='gym', level='CartPole', max_episode_timesteps=500
)

# Create agent
agent = Agent.create(
    agent='tensorforce',
    environment=environment,
    memory=10000,
    update=dict(unit='timesteps', batch_size=64),
    optimizer=dict(type='adam', learning_rate=3e-4),
    policy=dict(network='auto'),
    objective='policy_gradient',
    reward_estimation=dict(horizon=20)
)

# Train for 300 episodes
for _ in range(300):
    # Initialize episode
    states = environment.reset()
    terminal = False
    
    while not terminal:
        # Episode timestep
        actions = agent.act(states=states)
        states, terminal, reward = environment.execute(actions=actions)
        agent.observe(terminal=terminal, reward=reward)

agent.close()
environment.close()
```

This example demonstrates how to:
1. Create an environment (CartPole)
2. Configure and instantiate an agent
3. Run a training loop for multiple episodes
4. Handle agent-environment interaction

Sources: [README.md:76-111]()

## Installation

Tensorforce can be installed via pip:

```bash
pip3 install tensorforce
```

For the latest version, install directly from GitHub:

```bash
git clone https://github.com/tensorforce/tensorforce.git
pip3 install -e tensorforce
```

Main dependencies:
- TensorFlow (v2.12.1)
- Gym (v0.21.0-0.22.x)
- NumPy (~1.21.5)
- tqdm

Additional dependencies can be installed for specific environments (ALE, Gym, Retro, ViZDoom, CARLA).

Sources: [requirements.txt:1-9](), [requirements-all.txt:1-21](), [setup.py:132-169]()

## Dependencies

| Dependency Type | Required Packages |
|-----------------|-------------------|
| Core | tensorflow, numpy, gym, h5py, matplotlib, msgpack, Pillow, tqdm |
| Optional - Addons | tensorflow-addons |
| Optional - Tuning | hpbandster |
| Optional - Environments | ale-py, gym[box2d,classic_control], gym-retro, vizdoom |
| Optional - Documentation | m2r, recommonmark, sphinx, sphinx-rtd-theme |
| Optional - Testing | pytest |

Sources: [requirements.txt:1-9](), [requirements-all.txt:1-21](), [setup.py:152-169]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UPDATE_NOTES.md](UPDATE_NOTES.md)
- [docs/basics/installation.md](docs/basics/installation.md)
- [tensorforce/agents/agent.py](tensorforce/agents/agent.py)
- [tensorforce/agents/tensorforce.py](tensorforce/agents/tensorforce.py)
- [tensorforce/core/models/model.py](tensorforce/core/models/model.py)
- [tensorforce/core/models/tensorforce.py](tensorforce/core/models/tensorforce.py)
- [tensorforce/core/module.py](tensorforce/core/module.py)
- [tensorforce/environments/environment.py](tensorforce/environments/environment.py)
- [tensorforce/environments/openai_gym.py](tensorforce/environments/openai_gym.py)
- [tensorforce/execution/runner.py](tensorforce/execution/runner.py)
- [tensorforce/util.py](tensorforce/util.py)
- [test/unittest_base.py](test/unittest_base.py)

</details>



This page provides an overview of the main abstractions and components in the Tensorforce framework and how they work together. Tensorforce is built around three primary components: Agent, Environment, and Runner, which form the foundation for implementing reinforcement learning algorithms.

For detailed information about specific agent implementations, see [Agent Implementations](#3). For more details on the neural network architecture system, see [Neural Network Architecture](#4).

## Key Components and Their Relationships

The following diagram illustrates the core components of Tensorforce and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent"]
        Environment["Environment"]
        Runner["Runner"]
    end

    subgraph "Agent Internals"
        Model["Model"]
        Memory["Memory"]
        Network["Network"]
        Distribution["Distribution"]
        Optimizer["Optimizer"]
        Policy["Policy"]
        RewardEstimation["Reward Estimation"]
    end

    Agent --> Model
    Model --> Network
    Model --> Memory
    Model --> Policy
    Policy --> Distribution
    Model --> Optimizer
    Model --> RewardEstimation
    
    Runner --> Agent
    Runner --> Environment
    Agent -.-> Environment
```

Sources: [tensorforce/agents/agent.py](). [tensorforce/core/models/tensorforce.py](). [tensorforce/execution/runner.py](). [tensorforce/environments/environment.py]().

## Agent

The Agent is the central component that interacts with the environment and learns from experiences. It provides the primary interface for users to implement reinforcement learning algorithms.

### Agent Interface

The base `Agent` class defines the common interface for all agents:

```mermaid
classDiagram
    class Agent {
        +create(agent, environment, **kwargs) static
        +load(directory, filename, format, environment) static
        +initialize()
        +reset()
        +act(states, internals, independent, deterministic)
        +observe(terminal, reward)
        +experience(states, actions, terminal, reward)
        +update()
        +save(directory, filename, format, append)
    }
```

Key methods:
- `act(states, ...)`: Selects actions based on observed states
- `observe(terminal, reward)`: Processes feedback from environment
- `initialize()`: Initializes the agent
- `save()/load()`: Handles model persistence

Sources: [tensorforce/agents/agent.py:31-747]()

### TensorforceAgent

The `TensorforceAgent` extends the base `Agent` class and provides a highly configurable implementation:

```mermaid
classDiagram
    class Agent {
        +act(states, internals, parallel, independent, deterministic)
        +observe(terminal, reward, parallel)
        +save(directory, filename, format, append)
    }
    class TensorforceAgent {
        -model: TensorforceModel
        +experience(states, actions, terminal, reward)
    }
    
    Agent <|-- TensorforceAgent
```

The TensorforceAgent uses a `TensorforceModel` that encapsulates:
- Neural network architecture
- Optimization routines
- Memory management
- Distribution functions
- Reward estimation

Sources: [tensorforce/agents/tensorforce.py:28-299](), [tensorforce/agents/agent.py:31-163]()

## Environment

The Environment provides the interface for the agent to interact with:

```mermaid
classDiagram
    class Environment {
        +create(environment, max_episode_timesteps, reward_shaping, remote) static
        +states()
        +actions() 
        +reset(num_parallel)
        +execute(actions)
        +close()
        +max_episode_timesteps()
        +is_vectorizable()
        +num_actors()
    }
```

Key methods:
- `states()`: Returns state space specification
- `actions()`: Returns action space specification
- `reset()`: Resets environment to start a new episode
- `execute(actions)`: Executes actions and returns next state, terminal flag, and reward

The Environment interface supports various environments through adapters, including:
- OpenAI Gym
- CARLA
- OpenAI Retro
- OpenSim
- PyGame Learning Environment
- ViZDoom

Sources: [tensorforce/environments/environment.py:33-366](), [tensorforce/environments/openai_gym.py:24-137]()

## Runner

The Runner manages the interaction between Agent and Environment:

```mermaid
classDiagram
    class Runner {
        -agent: Agent
        -environments: list[Environment]
        -num_episodes: int
        -num_timesteps: int
        -num_updates: int
        +run(num_episodes, num_timesteps, num_updates)
        +close()
    }
```

The Runner handles:
- Running episodes
- Collecting statistics
- Reporting progress
- Parallel environment execution

Sources: [tensorforce/execution/runner.py:25-572]()

## Training Loop Flow

The following diagram illustrates the basic training loop in Tensorforce:

```mermaid
sequenceDiagram
    participant Runner
    participant Agent
    participant Environment
    participant Model
    
    Runner->>Environment: reset()
    Environment-->>Runner: initial_states
    
    loop For each timestep
        Runner->>Agent: act(states)
        Agent->>Model: act(states)
        Model-->>Agent: actions
        Agent-->>Runner: actions
        
        Runner->>Environment: execute(actions)
        Environment-->>Runner: next_states, terminal, reward
        
        Runner->>Agent: observe(terminal, reward)
        Agent->>Model: observe(terminal, reward)
        
        alt Update condition met
            Model->>Model: update()
        end
        
        alt Terminal state
            Runner->>Environment: reset()
            Environment-->>Runner: initial_states
        end
    end
```

Sources: [tensorforce/execution/runner.py:226-572](), [tensorforce/agents/agent.py:374-500](), [tensorforce/agents/agent.py:502-568]()

## Memory System

Memory components store and retrieve experiences for agent updates:

```mermaid
graph TD
    subgraph "Memory System"
        Memory["Memory"]
        Queue["Queue Memory"]
        Replay["Replay Memory"]
        PrioritizedReplay["Prioritized Replay"]
    end
    
    Memory --> Queue
    Queue --> Replay
    Replay --> PrioritizedReplay
    
    subgraph "Training Process"
        Agent["Agent"]
        Experience["Experience Collection"]
        Update["Policy Update"]
    end
    
    Agent --> Experience
    Experience --> Memory
    Memory --> Update
    Update --> Agent
```

Sources: [tensorforce/core/models/tensorforce.py:129-200]()

## Model Architecture

The Model is the internal component of the Agent that handles the learning algorithms:

```mermaid
classDiagram
    class Model {
        +initialize()
        +reset()
        +act(states, auxiliaries, parallel)
        +observe(terminal, reward, parallel)
        +update()
        +regularize()
        +save(directory, filename, format)
    }
    class TensorforceModel {
        -states_spec: TensorsSpec
        -actions_spec: TensorsSpec
        -reward_spec: TensorSpec
        -policy: Policy
        -memory: Memory
        -optimizer: Optimizer
        -objective: Objective
        -reward_estimation: dict
    }
    
    Model <|-- TensorforceModel
```

The Model contains:
- State/action specifications
- Neural network policy
- Memory for experience storage
- Optimizer for updates
- Objective function
- Reward estimation routines

Sources: [tensorforce/core/models/model.py:31-343](), [tensorforce/core/models/tensorforce.py:29-494]()

## Component Interaction Example

The following diagram shows how these components interact during a typical interaction cycle:

```mermaid
graph TB
    subgraph "Interaction Cycle"
        Start["Start Episode"] --> GetState["Get Initial State"]
        GetState --> SelectAction["Agent Selects Action"]
        SelectAction --> ExecuteAction["Environment Executes Action"]
        ExecuteAction --> ObserveOutcome["Agent Observes Outcome"]
        ObserveOutcome --> IsTerminal{"Is Terminal?"}
        IsTerminal -- "No" --> SelectAction
        IsTerminal -- "Yes" --> UpdatePolicy["Update Policy"]
        UpdatePolicy --> Start
    end

    subgraph "Internals"
        SelectAction --> ActFunction["Agent.act()"]
        ActFunction --> ModelAct["Model.act()"]
        ModelAct --> PolicyAct["Policy.act()"]
        
        ObserveOutcome --> ObserveFunction["Agent.observe()"]
        ObserveFunction --> ModelObserve["Model.observe()"]
        ModelObserve --> MemoryStore["Memory.store()"]
        
        UpdatePolicy --> ModelUpdate["Model.update()"]
        ModelUpdate --> MemoryRetrieve["Memory.retrieve()"]
        MemoryRetrieve --> OptimizerUpdate["Optimizer.update()"]
    end
```

Sources: [tensorforce/execution/runner.py:226-572](), [tensorforce/agents/agent.py:374-500](), [tensorforce/agents/agent.py:502-568]()

## Configuration and Initialization

To create an agent, the framework uses the `Agent.create()` static method, which accepts various configuration options. The code snippet below shows a minimal example of agent creation:

```python
# Create an agent
agent = Agent.create(
    agent='tensorforce',
    environment=environment,
    memory=10000,
    update=dict(unit='timesteps', batch_size=64),
    optimizer=dict(type='adam', learning_rate=3e-4),
    policy=dict(network='auto'),
    objective='policy_gradient',
    reward_estimation=dict(horizon=20)
)
```

The initialization process:
1. Creates the agent based on the configuration
2. Initializes the model with state/action specifications from the environment
3. Constructs the network, policy, memory, and optimizer components
4. Prepares the reward estimation pipeline
5. Sets up tracking, saving, and summarizing capabilities if configured

Sources: [tensorforce/agents/agent.py:36-135](), [tensorforce/core/models/tensorforce.py:31-200]()

## Summary

The core components of Tensorforce form a modular, flexible architecture for reinforcement learning. Key concepts to understand:

1. **Agent**: The main interface for implementing RL algorithms
2. **Environment**: The interface for the agent to interact with
3. **Runner**: Manages the interaction between agent and environment
4. **Model**: Handles the learning algorithms within the agent
5. **Policy**: Determines how actions are selected
6. **Memory**: Stores experiences for training
7. **Optimizer**: Updates model parameters based on experiences

These components are designed to be modular, allowing for customization and extension to implement various reinforcement learning algorithms.

Sources: [README.md:16-150](), [UPDATE_NOTES.md:1-10](), [tensorforce/agents/agent.py:31-100](), [tensorforce/environments/environment.py:33-130](), [tensorforce/execution/runner.py:25-150]()

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPDATE_NOTES.md](UPDATE_NOTES.md)
- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [tensorforce/agents/agent.py](tensorforce/agents/agent.py)
- [tensorforce/agents/tensorforce.py](tensorforce/agents/tensorforce.py)
- [tensorforce/core/models/model.py](tensorforce/core/models/model.py)
- [tensorforce/core/models/tensorforce.py](tensorforce/core/models/tensorforce.py)
- [tensorforce/core/module.py](tensorforce/core/module.py)
- [tensorforce/util.py](tensorforce/util.py)
- [test/test_agents.py](test/test_agents.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)
- [test/unittest_base.py](test/unittest_base.py)

</details>



This page describes the agent architecture in Tensorforce, explaining how agents are structured, initialized, and how they interact with other core components of the framework. For information about specific agent implementations, see [Agent Implementations](#3).

## Agent Class Hierarchy

The Tensorforce framework uses a structured class hierarchy for its agent system. At the top level, the `Agent` abstract base class defines the common interface for all agents. The `TensorforceAgent` extends this with a configurable architecture based on the `TensorforceModel`. Specific agent implementations like PPO, DQN, and others inherit from `TensorforceAgent`.

```mermaid
classDiagram
    class Agent {
        +create(agent, environment, **kwargs)
        +load(directory, filename, format, environment)
        +initialize()
        +reset()
        +act(states, internals, independent, deterministic)
        +observe(terminal, reward)
        +save(directory, filename, format, append)
    }
    
    class TensorforceAgent {
        -model: TensorforceModel
        +experience(states, actions, terminal, reward)
    }
    
    class SpecificAgents {
        A2C, AC, DQN, DoubleDQN,
        DuelingDQN, DPG, PPO,
        TRPO, VPG
    }
    
    Agent <|-- TensorforceAgent
    TensorforceAgent <|-- SpecificAgents
```

Sources: [tensorforce/agents/agent.py:31-163](), [tensorforce/agents/tensorforce.py:28-40]()

## Core Components of the Agent Architecture

An agent in Tensorforce is composed of several key components that work together to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Agent Architecture"
        A["Agent"] --> M["Model"]
        M --> P["Policy"]
        M --> B["Baseline/Critic"]
        M --> MM["Memory"]
        M --> O["Optimizer"]
        M --> R["Reward Estimation"]
        
        P --> N["Neural Network"]
        P --> D["Distribution"]
        
        B --> BN["Baseline Network"]
    end
```

- **Model**: The central component that orchestrates learning and decision making
- **Policy**: Determines action selection based on the current state
- **Baseline/Critic**: Optional component for value estimation (useful for advantage-based methods)
- **Memory**: Stores experiences for batch updates
- **Optimizer**: Performs parameter updates to improve the policy
- **Reward Estimation**: Processes rewards into returns/advantages for learning

Sources: [tensorforce/core/models/tensorforce.py:29-573](), [tensorforce/agents/agent.py:277-280]()

## Agent Creation and Initialization

The agent creation process in Tensorforce is flexible and supports various initialization methods. The static `Agent.create()` method handles agent instantiation from different specification types:

```mermaid
graph TD
    subgraph "Agent Creation Flow"
        AC["Agent.create()"] --> |"Agent instance"| I["Check instance"]
        AC --> |"Agent class/callable"| T["Instantiate type"]
        AC --> |"Dictionary"| D["Process dict spec"]
        AC --> |"JSON/String"| S["Load from file/module"]
        
        I --> R["Return agent"]
        T --> IN["Initialize agent"]
        D --> AC2["Recursive call"]
        S --> AC2
        
        IN --> R
        AC2 --> R
    end
```

The initialization process includes:
1. Setting up the agent configuration
2. Creating and initializing the underlying model
3. Establishing connections with the environment
4. Setting up internals and buffers

Sources: [tensorforce/agents/agent.py:36-135](), [tensorforce/agents/agent.py:214-223]()

## Agent-Environment Interaction

The agent interacts with the environment through a well-defined interface:

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agent
    participant M as Model
    
    E->>A: states
    A->>M: states, auxiliaries
    M->>M: preprocess states
    M->>M: network inference
    M->>A: actions
    A->>E: actions
    E->>A: next_states, terminal, reward
    A->>M: terminal, reward
    Note over M: Update if condition met
```

The core interaction methods are:
- **act()**: Selects actions based on current states
- **observe()**: Processes feedback (rewards, terminals) from the environment
- **experience()**: Stores trajectories for learning (in TensorforceAgent)
- **update()**: Performs policy updates based on stored experiences

Sources: [tensorforce/agents/agent.py:374-500](), [tensorforce/agents/agent.py:502-568](), [tensorforce/agents/tensorforce.py:434-495]()

## Agent Internals and State Management

Agents maintain internal states across timesteps, which is particularly important for recurrent policies. The agent provides methods to:

1. Get initial internals at the beginning of episodes
2. Pass and update internals during sequential decision-making
3. Reset internals when needed

Parallel interactions allow the agent to simultaneously handle multiple environment instances, with dedicated internal state tracking for each.

Sources: [tensorforce/agents/agent.py:354-362](), [tensorforce/core/models/model.py:366-379]()

## Memory and Experience Storage

Agents use memory components to store experiences for batch learning:

```mermaid
graph TD
    subgraph "Memory System"
        AB["Agent Buffers"] --> MM["Model Memory"]
        MM --> RM["Recent Memory"]
        MM --> RP["Replay Memory"]
        MM --> PR["Prioritized Replay"]
        
        O["observe()"] --> AB
        AB --> E["experience()"]
        E --> MM
        MM --> UP["update()"]
    end
```

The memory workflow:
1. Agent buffers collect experiences via the `observe()` method
2. Experiences are transferred to the model's memory
3. The memory provides batches of experience for updates
4. Different memory types (recent, replay, prioritized replay) offer various sampling strategies

Sources: [tensorforce/agents/agent.py:293-295](), [tensorforce/core/models/tensorforce.py:534-537]()

## Agent Saving and Loading

Tensorforce agents support saving and loading of their state, which includes:

- Model parameters
- Optimizer states
- Agent configuration
- Internal counters (timesteps, episodes, updates)

Multiple formats are supported:
- TensorFlow Checkpoint (default)
- NumPy format
- HDF5 format
- SavedModel format (for export only)

Sources: [tensorforce/agents/agent.py:570-627](), [tensorforce/agents/agent.py:629-729](), [tensorforce/agents/agent.py:137-211]()

## Special Agent Features

### Independent Mode
Agents can operate in independent mode for evaluation or when collecting offline data, where experiences aren't directly stored or used for updates.

### Deterministic vs. Stochastic Actions
Agents can select actions deterministically (e.g., for evaluation) or stochastically (e.g., for exploration during training).

### Parallel Interactions
Agents can handle multiple parallel environment interactions, which is useful for distributed training and vectorized environments.

### Action Masking
Discrete action spaces can have invalid actions masked out during the selection process.

Sources: [tensorforce/agents/agent.py:374-418](), [tensorforce/core/models/tensorforce.py:108-139]()

## The Model-Agent Relationship

The Agent class primarily serves as an interface and coordinator, while the Model handles the actual learning algorithms:

```mermaid
graph TD
    subgraph "Agent-Model Coordination"
        A["Agent"] --"forwards states"--> M["Model"]
        M --"returns actions"--> A
        A --"buffers rewards"--> BF["Internal Buffers"]
        BF --"batched experiences"--> M
        M --"performs updates"--> M
    end
```

The Agent handles:
- Interface with the environment
- Experience buffering
- Save/load functionality
- High-level coordination

The Model handles:
- Neural network operations
- Policy implementation
- Optimization steps
- Value estimation

Sources: [tensorforce/agents/agent.py:277-280](), [tensorforce/core/models/tensorforce.py:31-46]()

## Summary

The Tensorforce agent architecture provides a flexible and modular design for implementing reinforcement learning algorithms. The class hierarchy allows for code reuse while enabling algorithm-specific optimizations. The separation between the Agent interface and the underlying Model implementation creates a clean architecture that simplifies the development of new agent types.

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [docs/basics/installation.md](docs/basics/installation.md)
- [tensorforce/environments/environment.py](tensorforce/environments/environment.py)
- [tensorforce/environments/openai_gym.py](tensorforce/environments/openai_gym.py)
- [tensorforce/execution/runner.py](tensorforce/execution/runner.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)

</details>



The Environment Interface in Tensorforce provides a standardized way for agents to interact with environments in reinforcement learning. It abstracts the details of specific environment implementations (such as OpenAI Gym, custom environments, or third-party simulators) behind a consistent API, enabling the separation of reinforcement learning algorithms from the specific problems they solve.

For information about how agents interact with environments, see [Agent Architecture](#2.1). For information about coordinating agent-environment interaction, see [Runner System](#2.3).

## Environment in Tensorforce Architecture

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent"]
        Environment["Environment"]
        Runner["Runner"]
    end
    
    subgraph "Environment Types"
        Standard["Standard Environments"]
        Wrapper["Environment Wrappers"]
        Remote["Remote Environments"]
    end
    
    subgraph "Interaction Flow"
        Reset["reset()"]
        States["states"]
        Act["act(states)"]
        Actions["actions"]
        Execute["execute(actions)"]
        NextStates["next_states"]
        Terminal["terminal"]
        Reward["reward"]
        Observe["observe(terminal, reward)"]
    end
    
    Environment --> Standard
    Environment --> Wrapper
    Environment --> Remote
    
    Runner --> Agent
    Runner --> Environment
    
    Reset --> States
    States --> Act
    Act --> Actions
    Actions --> Execute
    Execute --> NextStates
    Execute --> Terminal
    Execute --> Reward
    Terminal --> Observe
    Reward --> Observe
```

Sources: [tensorforce/environments/environment.py:33-37](), [tensorforce/execution/runner.py:25-77]()

## Core Interface Methods

The `Environment` class defines the interface that all environments must implement:

```mermaid
classDiagram
    class Environment {
        +create(environment, max_episode_timesteps, reward_shaping, remote, ...)
        +states()
        +actions()
        +max_episode_timesteps()
        +is_vectorizable()
        +num_actors()
        +reset(num_parallel)
        +execute(actions)
        +close()
    }
```

Sources: [tensorforce/environments/environment.py:33-332]()

### states()

The `states()` method returns the state space specification, which defines the structure and type of states the environment provides:

```python
def states(self):
    """
    Returns:
        specification: Dictionary of state descriptions with attributes:
          - type: "bool" | "int" | "float" (default: "float")
          - shape: int | iter[int] (required)
          - num_values: int > 0 (required for type "int")
          - min_value/max_value: float (optional for type "float")
    """
```

Example return value:
```python
{
    "type": "float",
    "shape": (4,),
    "min_value": -10.0,
    "max_value": 10.0
}
```

Sources: [tensorforce/environments/environment.py:261-278]()

### actions()

The `actions()` method returns the action space specification, which defines the structure and type of actions the agent can take:

```python
def actions(self):
    """
    Returns:
        specification: Dictionary of action descriptions with attributes:
          - type: "bool" | "int" | "float" (required)
          - shape: int > 0 | iter[int > 0] (default: scalar)
          - num_values: int > 0 (required for type "int")
          - min_value/max_value: float (optional for type "float")
    """
```

Example return value:
```python
{
    "type": "int",
    "shape": (),
    "num_values": 3
}
```

Sources: [tensorforce/environments/environment.py:281-298]()

### max_episode_timesteps()

Returns the maximum number of timesteps per episode:

```python
def max_episode_timesteps(self):
    """
    Returns:
        int: Maximum number of timesteps per episode.
    """
    return None  # Default implementation returns None (no limit)
```

Sources: [tensorforce/environments/environment.py:301-308]()

### reset()

The `reset()` method initializes a new episode and returns the initial state:

```python
def reset(self, num_parallel=None):
    """
    Args:
        num_parallel (int >= 1): Number of environment instances executed in parallel,
            only valid if environment is vectorizable

    Returns:
        (parallel,) dict[state]: Dictionary containing initial state(s) and auxiliary
        information, and parallel index vector in case of vectorized execution.
    """
```

Sources: [tensorforce/environments/environment.py:337-350]()

### execute()

The `execute()` method advances the environment by one step:

```python
def execute(self, actions):
    """
    Args:
        actions (dict[action]): Dictionary containing action(s) to be executed

    Returns:
        (parallel,) dict[state], bool | 0 | 1 | 2, float: Next state(s),
        terminal indicator (0=non-terminal, 1=terminal, 2=timeout), reward,
        and parallel index vector in case of vectorized execution.
    """
```

Sources: [tensorforce/environments/environment.py:352-365]()

## Environment Creation

Tensorforce provides a factory method `Environment.create()` that can create environment instances from various specifications:

```mermaid
flowchart TD
    Start["Environment.create()"]
    Start --> EnvParam["environment parameter"]
    
    EnvParam --> GymStr["String: 'gym'"]
    EnvParam --> CustomClass["Class: CustomEnvironment"]
    EnvParam --> DictConfig["Dict: configuration"]
    EnvParam --> JsonPath["String: 'config.json'"]
    EnvParam --> EnvInstance["Instance: environment"]
    
    GymStr --> GymEnv["OpenAI Gym Environment"]
    CustomClass --> CustomEnv["Custom Environment"]
    DictConfig --> SpecEnv["Configured Environment"]
    JsonPath --> JsonEnv["JSON-Configured Environment"]
    EnvInstance --> WrappedEnv["Environment Wrapper"]
    
    GymEnv --> FinalEnv["Environment Instance"]
    CustomEnv --> FinalEnv
    SpecEnv --> FinalEnv
    JsonEnv --> FinalEnv
    WrappedEnv --> FinalEnv
```

Sources: [tensorforce/environments/environment.py:39-247]()

### Creation Examples

```python
# OpenAI Gym environment
environment = Environment.create(
    environment='gym', 
    level='CartPole-v1',
    max_episode_timesteps=500
)

# Custom environment class
environment = Environment.create(
    environment=CustomEnvironment,
    max_episode_timesteps=100
)

# From JSON configuration file
environment = Environment.create(
    environment='config.json',
    max_episode_timesteps=500
)
```

Sources: [docs/basics/getting-started.md:19-100]()

## Environment Types

### Environment Wrappers

The `EnvironmentWrapper` class extends environments with additional functionality like reward shaping and episode time limits:

```mermaid
classDiagram
    class Environment {
        +states()
        +actions()
        +reset()
        +execute(actions)
        +close()
    }
    
    class EnvironmentWrapper {
        -environment: Environment
        -max_episode_timesteps: int
        -reward_shaping: function
        +reset()
        +execute(actions)
    }
    
    Environment <|-- EnvironmentWrapper
```

Sources: [tensorforce/environments/environment.py:472-648]()

### Remote Environments

Tensorforce supports remote environment execution for parallelization:

```mermaid
graph TD
    subgraph "Main Process"
        Runner["Runner"]
        Agent["Agent"]
    end
    
    subgraph "Remote Execution"
        MultiProc["MultiprocessingEnvironment"]
        Socket["SocketEnvironment"]
    end
    
    subgraph "Process/Machine 1"
        Env1["Environment 1"]
    end
    
    subgraph "Process/Machine 2"
        Env2["Environment 2"]
    end
    
    Runner -- "creates" --> MultiProc
    Runner -- "creates" --> Socket
    MultiProc -- "communicates with" --> Env1
    MultiProc -- "communicates with" --> Env2
    Socket -- "network communication" --> Env1
    Socket -- "network communication" --> Env2
```

Sources: [tensorforce/environments/environment.py:651-675](), [docs/basics/features.md:38-78]()

## Advanced Features

### Vectorized Environments

Environments can support efficient batched execution by implementing the `is_vectorizable()` method:

```python
def is_vectorizable(self):
    """
    Returns:
        bool: True if the environment is vectorizable.
    """
    return True  # Override to support vectorization
```

Vectorized environments process multiple instances in parallel, which significantly improves training efficiency.

Sources: [tensorforce/environments/environment.py:310-317](), [docs/basics/features.md:82-85]()

### Multi-Actor Environments

Environments can support multiple agents by implementing the `num_actors()` method:

```python
def num_actors(self):
    """
    Returns:
        int >= 1: The number of actors.
    """
    return 2  # Example: environment with 2 actors
```

This is useful for multi-agent environments where multiple agents interact simultaneously.

Sources: [tensorforce/environments/environment.py:319-326](), [docs/basics/features.md:88-91]()

### Action Masking

Environments can provide masks to constrain the available actions through the state dictionary:

```python
def reset(self):
    state = np.random.random(size=(10,))
    action_mask = [True, False, True]  # Only actions 0 and 2 are valid
    return dict(state=state, action_mask=action_mask)
```

The action mask is a boolean array where `True` indicates a valid action and `False` indicates an invalid action.

Sources: [docs/basics/features.md:17-34](), [test/test_documentation.py:354-369]()

## Environment Adapters

Tensorforce provides adapters for various popular environments:

| Environment | Description | Creation Example |
|-------------|-------------|-----------------|
| OpenAI Gym | Standard RL benchmark environments | `environment='gym', level='CartPole-v1'` |
| Arcade Learning Environment | Atari 2600 games | `environment='ale', level='Pong'` |
| CARLA | Autonomous driving simulator | `environment='carla'` |
| OpenAI Retro | Classic video games | `environment='retro', level='SuperMarioBros'` |
| ViZDoom | First-person shooter | `environment='vizdoom', level='basic'` |

Sources: [README.md:155-162]()

## Implementing Custom Environments

Creating a custom environment requires implementing the `Environment` interface:

```python
class CustomEnvironment(Environment):
    def __init__(self):
        super().__init__()
        # Initialize environment state

    def states(self):
        return dict(type='float', shape=(4,))
    
    def actions(self):
        return dict(type='int', num_values=3)
    
    def reset(self):
        # Reset environment state
        state = np.random.random(size=(4,))
        return state
    
    def execute(self, actions):
        # Update environment based on actions
        next_state = np.random.random(size=(4,))
        terminal = False  # or True if episode ended
        reward = 1.0  # Calculated reward
        return next_state, terminal, reward
```

Sources: [docs/basics/getting-started.md:49-82](), [test/test_examples.py:275-329]()

## Basic Usage Pattern

```python
# Create environment
environment = Environment.create(
    environment='gym',
    level='CartPole-v1',
    max_episode_timesteps=500
)

# Interact with environment in a loop
states = environment.reset()
terminal = False
while not terminal:
    actions = agent.act(states=states)
    states, terminal, reward = environment.execute(actions=actions)
    agent.observe(terminal=terminal, reward=reward)

# Close environment when done
environment.close()
```

Sources: [README.md:97-110](), [docs/basics/getting-started.md:200-217]()

## Using Environments with Runner

The Runner class simplifies the process of training an agent in an environment:

```python
runner = Runner(
    agent='ppo',
    environment='gym',
    level='CartPole-v1',
    max_episode_timesteps=500
)
runner.run(num_episodes=100)
runner.close()
```

Sources: [tensorforce/execution/runner.py:25-77](), [docs/basics/getting-started.md:167-181]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/basics/installation.md](docs/basics/installation.md)
- [examples/quickstart.py](examples/quickstart.py)
- [tensorforce/environments/environment.py](tensorforce/environments/environment.py)
- [tensorforce/environments/openai_gym.py](tensorforce/environments/openai_gym.py)
- [tensorforce/execution/runner.py](tensorforce/execution/runner.py)

</details>



The Runner system is a core component of the Tensorforce framework that orchestrates the interaction between reinforcement learning agents and environments. It provides a high-level interface for executing training and evaluation experiments, collecting statistics, and monitoring progress. For information about creating agents, see [Agent Architecture](#2.1), and for details on environments, see [Environment Interface](#2.2).

## Core Components and Functionality

The Runner class serves as the execution manager for reinforcement learning experiments. It coordinates the agent's decision-making process with the environment's state transitions, handling both the training loop and evaluation scenarios.

```mermaid
graph TD
    subgraph "Runner System"
        Runner["Runner"]
        RunMethod["run()"]
        HandleAct["handle_act()"]
        HandleObs["handle_observe()"]
        HandleTerm["handle_terminal()"]
    end
    
    subgraph "Agent System"
        Agent["Agent"]
        Act["act()"]
        Observe["observe()"]
        Update["update()"]
    end
    
    subgraph "Environment System"
        Environment["Environment"]
        Reset["reset()"]
        Execute["execute()"]
    end
    
    Runner --> RunMethod
    RunMethod --> HandleAct
    RunMethod --> HandleObs
    RunMethod --> HandleTerm
    
    HandleAct --> Act
    HandleObs --> Observe
    
    HandleAct --> Execute
    HandleTerm --> Reset
```

Sources: `tensorforce/execution/runner.py`

### Initialization Parameters

The Runner is initialized with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `agent` | specification/object | Agent specification, object, or load kwargs |
| `environment` | specification/object | Environment specification or object |
| `max_episode_timesteps` | int | Maximum timesteps per episode |
| `num_parallel` | int | Number of parallel environments |
| `environments` | list | List of environment specs/objects for parallel execution |
| `evaluation` | bool | Whether to run in evaluation mode |
| `remote` | str | Communication mode for remote execution |

Sources: `tensorforce/execution/runner.py:25-77`

## Execution Flow

The core functionality of the Runner is encapsulated in its `run` method, which controls the execution of training or evaluation loops.

```mermaid
sequenceDiagram
    participant Runner
    participant Agent
    participant Environment
    
    Runner->>Environment: reset()
    Environment-->>Runner: initial_states
    
    loop Until termination criteria met
        Runner->>Agent: act(states)
        Agent-->>Runner: actions
        Runner->>Environment: execute(actions)
        Environment-->>Runner: next_states, terminal, reward
        
        alt Not terminal
            Runner->>Agent: observe(terminal, reward)
        else Terminal
            Runner->>Agent: observe(terminal, reward)
            opt If more episodes needed
                Runner->>Environment: reset()
                Environment-->>Runner: new_initial_states
            end
        end
    end
    
    Runner->>Runner: close()
```

Sources: `tensorforce/execution/runner.py:227-697`

### Run Method Parameters

The `run` method accepts a variety of parameters to control execution:

| Category | Parameters |
|----------|------------|
| General | `num_episodes`, `num_timesteps`, `num_updates` |
| Parallel | `batch_agent_calls`, `sync_timesteps`, `sync_episodes` |
| Callback | `callback`, `callback_episode_frequency`, `callback_timestep_frequency` |
| Progress | `use_tqdm`, `mean_horizon` |
| Evaluation | `evaluation`, `save_best_agent`, `evaluation_callback` |

Sources: `tensorforce/execution/runner.py:227-296`

## Parallel Execution

The Runner supports multiple modes of parallel execution for more efficient training:

```mermaid
graph TD
    subgraph "Runner Parallel Modes"
        Runner["Runner"]
        Single["Single Environment"]
        Multiple["Multiple Environments"]
        Vectorized["Vectorized Environment"]
        Remote["Remote Environment"]
    end
    
    subgraph "Remote Environment Types"
        Multiprocessing["MultiprocessingEnvironment"]
        SocketClient["SocketEnvironment (Client)"]
        SocketServer["SocketEnvironment (Server)"]
    end
    
    Runner --> Single
    Runner --> Multiple
    Runner --> Vectorized
    Runner --> Remote
    
    Remote --> Multiprocessing
    Remote --> SocketClient
    Remote --> SocketServer
```

Sources: `tensorforce/execution/runner.py:83-215`, `tensorforce/environments/environment.py`

### Parallel Modes

1. **Single Environment**: Standard sequential execution
   ```python
   runner = Runner(agent=agent, environment=environment)
   ```

2. **Multiple Environments**: Parallel environments with shared agent
   ```python
   runner = Runner(agent=agent, environment=environment, num_parallel=4)
   ```

3. **Vectorized Environment**: For environments supporting batch processing
   ```python
   # For environments implementing is_vectorizable()
   runner = Runner(agent=agent, environment=environment, num_parallel=4)
   ```

4. **Remote Environments**: For distributed execution
   ```python
   runner = Runner(agent=agent, environment=environment, num_parallel=4, remote='multiprocessing')
   ```

Sources: `tensorforce/execution/runner.py:147-199`

## Statistics and Progress Tracking

The Runner collects and reports various statistics during execution:

| Statistic | Description |
|-----------|-------------|
| Episode returns | Cumulative rewards per episode |
| Episode timesteps | Number of timesteps per episode |
| Episode seconds | Wall time duration per episode |
| Agent seconds | Time spent in agent computation |
| Environment seconds | Time spent in environment (remote modes) |

The Runner integrates with tqdm to display a progress bar with real-time statistics:

```
Episodes: 42/100 [=====>........................] - ETA: 2:14 - return=127.55, stddev=43.21, ts/ep=312, sec/ep=0.25, ms/ts=0.8, agent=63.4%
```

Sources: `tensorforce/execution/runner.py:375-404`, `tensorforce/execution/runner.py:411-487`

## Callback System

The Runner provides a flexible callback system for monitoring and intervention during execution:

```python
def my_callback(runner, parallel):
    avg_return = sum(runner.episode_returns[-10:]) / 10
    print(f"Average return: {avg_return}")
    return avg_return > threshold  # Continue if above threshold
    
runner.run(
    num_episodes=200,
    callback=my_callback,
    callback_episode_frequency=10
)
```

Callbacks can be triggered by:
- Episode count (`callback_episode_frequency`)
- Timestep count (`callback_timestep_frequency`)

Sources: `tensorforce/execution/runner.py:342-372`

## Usage Examples

### Basic Example

```python
from tensorforce import Runner

# Initialize the runner
runner = Runner(
    agent=dict(agent='ppo', network='auto', batch_size=10),
    environment=dict(environment='gym', level='CartPole-v1'),
    max_episode_timesteps=500
)

# Train for 200 episodes
runner.run(num_episodes=200)
runner.close()
```

Sources: `examples/quickstart.py:19-62`

### Advanced Example with Parallel Environments and Evaluation

```python
runner = Runner(
    agent=agent_specification,
    environment=environment_specification,
    num_parallel=4,
    evaluation=True
)

runner.run(
    num_episodes=1000,
    sync_episodes=True,
    batch_agent_calls=True,
    save_best_agent='best_model'
)
```

Sources: `tensorforce/execution/runner.py:227-296`

## Summary

The Runner system is a versatile component of Tensorforce that simplifies the execution of reinforcement learning experiments. It handles the interaction loop between agents and environments, supports various parallel execution modes for efficiency, and provides features for monitoring training progress and evaluating agent performance.

Sources: `tensorforce/execution/runner.py`, `README.md`

---

# Page: Agent Implementations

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

# Page: Policy Gradient Agents

# Policy Gradient Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/agents/a2c.py](tensorforce/agents/a2c.py)
- [tensorforce/agents/ac.py](tensorforce/agents/ac.py)
- [tensorforce/agents/double_dqn.py](tensorforce/agents/double_dqn.py)
- [tensorforce/agents/dpg.py](tensorforce/agents/dpg.py)
- [tensorforce/agents/dqn.py](tensorforce/agents/dqn.py)
- [tensorforce/agents/dueling_dqn.py](tensorforce/agents/dueling_dqn.py)
- [tensorforce/agents/ppo.py](tensorforce/agents/ppo.py)
- [tensorforce/agents/trpo.py](tensorforce/agents/trpo.py)
- [tensorforce/agents/vpg.py](tensorforce/agents/vpg.py)
- [test/test_agents.py](test/test_agents.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)

</details>



This page covers the policy gradient family of reinforcement learning algorithms implemented in Tensorforce. Policy gradient methods directly optimize a parameterized policy by computing gradients of the expected return with respect to policy parameters. Unlike [Value-Based Agents](#3.2) which learn a value function and derive a policy implicitly, policy gradient methods can learn stochastic policies and are naturally suited for continuous action spaces.

## Overview of Policy Gradient Agents in Tensorforce

Tensorforce implements several policy gradient algorithms, each with different characteristics and optimization approaches:

- **VPG (Vanilla Policy Gradient)** - The classic policy gradient method, also known as REINFORCE
- **PPO (Proximal Policy Optimization)** - Uses a clipped surrogate objective for stable learning
- **TRPO (Trust Region Policy Optimization)** - Uses natural gradient to optimize within a trust region
- **DPG (Deterministic Policy Gradient)** - Learns deterministic policies for continuous action spaces

### Common Architecture

All policy gradient agents in Tensorforce inherit from the `TensorforceAgent` base class and share a similar architectural pattern:

```mermaid
classDiagram
    class TensorforceAgent {
        +create(agent, environment, **kwargs)
        +act(states)
        +observe(terminal, reward)
        +update()
    }
    
    class VanillaPolicyGradient {
        policy: parametrized_distributions
        memory: recent
        update: episodes-based
        objective: policy_gradient
    }
    
    class ProximalPolicyOptimization {
        policy: parametrized_distributions
        memory: recent
        update: episodes-based
        objective: policy_gradient with clipping
        multi_step: 10
    }
    
    class TrustRegionPolicyOptimization {
        policy: parametrized_distributions
        memory: recent
        update: episodes-based
        optimizer: natural_gradient
    }
    
    class DeterministicPolicyGradient {
        policy: parametrized_distributions (temp=0)
        memory: replay
        update: timesteps-based
        objective: deterministic_policy_gradient
    }
    
    TensorforceAgent <|-- VanillaPolicyGradient
    TensorforceAgent <|-- ProximalPolicyOptimization
    TensorforceAgent <|-- TrustRegionPolicyOptimization
    TensorforceAgent <|-- DeterministicPolicyGradient
```

Sources: [tensorforce/agents/vpg.py:22-247](), [tensorforce/agents/ppo.py:22-277](), [tensorforce/agents/trpo.py:22-266](), [tensorforce/agents/dpg.py:22-235]()

## Implementation Details

### Training Loop and Component Interaction

This diagram shows how policy gradient agents interact with environments and process experiences:

```mermaid
flowchart TD
    Agent["Policy Gradient Agent"] --> |"1. act(states)"| Policy["Policy Network"]
    Policy --> |"action distribution parameters"| Distribution["Distribution"]
    Distribution --> |"sampled action"| Agent
    Agent --> |"2. action"| Environment["Environment"]
    Environment --> |"3. next_state, reward, terminal"| Agent
    Agent --> |"4. observe(reward, terminal)"| Memory["Memory"]
    
    subgraph "On Update"
        Memory --> |"batch of experiences"| ReturnEstimation["Return Estimation"]
        ReturnEstimation --> PolicyOptimization["Policy Optimization"]
        
        subgraph "If baseline used"
            ReturnEstimation --> Baseline["Baseline (Value Function)"]
            Baseline --> |"value estimates"| Advantage["Advantage Estimation"]
            ReturnEstimation --> Advantage
            Advantage --> PolicyOptimization
        end
    end
```

Sources: [tensorforce/agents/vpg.py:142-247](), [tensorforce/agents/ppo.py:153-276](), [tensorforce/agents/trpo.py:149-265](), [tensorforce/agents/dpg.py:142-234]()

### Policy Representation

All policy gradient agents use parameterized distribution policies by default. For discrete actions, this is typically a categorical distribution, while for continuous actions it can be a Gaussian or Beta distribution:

```python
# Common policy configuration
policy = dict(
    type='parametrized_distributions', 
    network=network,
    temperature=1.0,  # Controls exploration; set to 0.0 for DPG
    use_beta_distribution=use_beta_distribution  # For bounded continuous actions
)
```

Sources: [tensorforce/agents/vpg.py:196-199](), [tensorforce/agents/ppo.py:220-223](), [tensorforce/agents/trpo.py:212-215](), [tensorforce/agents/dpg.py:195-198]()

### Memory System

Policy gradient agents use different memory types based on their update approach:

- **VPG, PPO, TRPO**: Use `recent` memory for episode-based updates
- **DPG**: Uses `replay` memory for timestep-based updates with experience replay

```mermaid
classDiagram
    class Memory {
        +store(states, actions, reward, terminal)
        +retrieve_batch()
    }
    
    class Recent {
        +store_episode()
        +retrieve_episodes(batch_size)
    }
    
    class Replay {
        +capacity
        +store_timestep()
        +retrieve_timesteps(batch_size)
    }
    
    Memory <|-- Recent
    Memory <|-- Replay
    
    note for Recent "Used by VPG, PPO, TRPO"
    note for Replay "Used by DPG"
```

Sources: [tensorforce/agents/vpg.py:201-204](), [tensorforce/agents/ppo.py:225-228](), [tensorforce/agents/trpo.py:217-220](), [tensorforce/agents/dpg.py:200]()

## Algorithm Details

### Vanilla Policy Gradient (VPG)

VPG/REINFORCE is the most basic policy gradient algorithm. It uses the simplest form of the policy gradient:

```
∇J(θ) = E[∇log π(a|s) * G]
```

where G is the return (discounted sum of rewards).

Key implementation features:
- Episode-based batch updates 
- Optional baseline (state-value function) to reduce variance
- Simple policy gradient objective without importance sampling

Configuration:
```python
# Key VPG configurations
update = dict(unit='episodes', batch_size=batch_size, frequency=update_frequency)
optimizer = dict(type='adam', learning_rate=learning_rate)
objective = 'policy_gradient'
```

Sources: [tensorforce/agents/vpg.py:196-209]()

### Proximal Policy Optimization (PPO)

PPO improves on VPG by using a clipped surrogate objective to limit policy update steps, ensuring more stable training:

Key implementation features:
- Episode-based batch collection
- Multiple optimization steps per batch (`multi_step=10`)
- Subsampling for efficiency (`subsampling_fraction=0.33`)
- Clipped surrogate objective

Configuration:
```python
# Key PPO configurations
optimizer = dict(
    optimizer='adam', learning_rate=learning_rate, multi_step=multi_step,
    subsampling_fraction=subsampling_fraction
)
objective = dict(
    type='policy_gradient', importance_sampling=True,
    clipping_value=likelihood_ratio_clipping
)
```

Sources: [tensorforce/agents/ppo.py:232-239]()

### Trust Region Policy Optimization (TRPO)

TRPO improves stability by constraining policy updates to a trust region defined by a KL-divergence constraint:

Key implementation features:
- Natural gradient optimization
- Line search for step size
- Only positive updates

Configuration:
```python
# Key TRPO configurations
optimizer = dict(
    optimizer='natural_gradient', learning_rate=learning_rate, 
    only_positive_updates=True, subsampling_fraction=subsampling_fraction, 
    linesearch_iterations=linesearch_iterations
)
objective = dict(type='policy_gradient', importance_sampling=True)
```

Sources: [tensorforce/agents/trpo.py:224-228]()

### Deterministic Policy Gradient (DPG)

DPG learns a deterministic policy for continuous action spaces, which can be more efficient than stochastic policies:

Key implementation features:
- Timestep-based updates with replay memory
- Deterministic policy (temperature=0.0)
- Action-value critic (Q-function)

Configuration:
```python
# Key DPG configurations
policy = dict(
    type='parametrized_distributions', network=network, temperature=0.0,
    use_beta_distribution=use_beta_distribution
)
memory = dict(type='replay', capacity=memory)
objective = 'deterministic_policy_gradient'
```

Sources: [tensorforce/agents/dpg.py:195-208]()

## Reward Estimation

Policy gradient methods require estimating expected returns. In Tensorforce, this is handled through the reward_estimation component:

```mermaid
flowchart TD
    subgraph "Reward Estimation"
        Rewards["Raw Rewards"] --> |"reward_processing"| ProcessedRewards["Processed Rewards"]
        ProcessedRewards --> |"discount factor"| Returns["Returns"]
        Returns --> |"return_processing"| ProcessedReturns["Processed Returns"]
        
        subgraph "With Baseline"
            ProcessedReturns --> StateValue["State Value Estimates"]
            ProcessedReturns --> Advantage["Advantage = Return - Value"]
            StateValue --> Advantage
            Advantage --> |"advantage_processing"| ProcessedAdvantage["Processed Advantage"]
        end
    end
```

Different agents use slightly different reward estimation configurations:

### VPG without baseline:
```python
reward_estimation = dict(
    horizon='episode', discount=discount, predict_horizon_values=False,
    estimate_advantage=False, reward_processing=reward_processing,
    return_processing=return_processing
)
```

### PPO/TRPO with baseline:
```python
reward_estimation = dict(
    horizon='episode', discount=discount, predict_horizon_values='early',
    estimate_advantage=True, predict_action_values=False,
    reward_processing=reward_processing, return_processing=return_processing,
    advantage_processing=advantage_processing,
    predict_terminal_values=predict_terminal_values
)
```

### DPG:
```python
reward_estimation = dict(
    horizon=horizon, discount=discount, predict_horizon_values='late',
    estimate_advantage=False, predict_action_values=True,
    reward_processing=reward_processing, return_processing=return_processing,
    predict_terminal_values=predict_terminal_values
)
```

Sources: [tensorforce/agents/vpg.py:212-217](), [tensorforce/agents/vpg.py:222-228](), [tensorforce/agents/ppo.py:242-247](), [tensorforce/agents/ppo.py:252-258](), [tensorforce/agents/trpo.py:232-236](), [tensorforce/agents/trpo.py:241-247](), [tensorforce/agents/dpg.py:210-215]()

## Baselines (Value Functions)

Most policy gradient methods use a value function as a baseline to reduce variance in gradient estimates. In Tensorforce, this is implemented as:

### State-value baseline (VPG, PPO, TRPO):
```python
baseline = dict(type='parametrized_state_value', network=baseline)
baseline_objective = dict(type='state_value')
```

### Action-value baseline (DPG):
```python
baseline = dict(type='parametrized_action_value', network=critic)
baseline_optimizer = critic_optimizer
baseline_objective = dict(type='action_value')
```

Sources: [tensorforce/agents/vpg.py:229-231](), [tensorforce/agents/ppo.py:259-261](), [tensorforce/agents/trpo.py:248-250](), [tensorforce/agents/dpg.py:217-219]()

## Comparison of Policy Gradient Agents

| Agent | Key Features | Best For | Limitations |
|-------|-------------|----------|-------------|
| VPG | Simple implementation, episode-based | Simple problems, educational purposes | Sample inefficient, high variance |
| PPO | Clipped surrogate objective, multiple updates | General RL problems, stable learning | Hyperparameter sensitivity |
| TRPO | Natural gradient, trust region, line search | Problems requiring careful updates | Computationally expensive |
| DPG | Deterministic policies, experience replay | Continuous control tasks | Only for continuous action spaces |

Sources: [tensorforce/agents/vpg.py:22-247](), [tensorforce/agents/ppo.py:22-277](), [tensorforce/agents/trpo.py:22-266](), [tensorforce/agents/dpg.py:22-235]()

## Usage Examples

### Creating a PPO Agent

```python
from tensorforce.agents import Agent

agent = Agent.create(
    agent='ppo',
    environment=environment,
    # Network configuration
    network=dict(type='auto', size=64, depth=2),
    # Update parameters
    batch_size=10,  # 10 episodes per update
    learning_rate=3e-4,
    # PPO-specific parameters
    likelihood_ratio_clipping=0.2,
    multi_step=10,
    subsampling_fraction=0.33,
    # Reward estimation
    discount=0.99,
    # Baseline (value function)
    baseline=dict(type='auto', size=64, depth=2),
    baseline_optimizer=dict(optimizer='adam', learning_rate=1e-3)
)
```

### Creating a TRPO Agent

```python
from tensorforce.agents import Agent

agent = Agent.create(
    agent='trpo',
    environment=environment,
    # Network configuration
    network='auto',
    # Update parameters
    batch_size=10,  # 10 episodes per update
    learning_rate=1e-2,
    # TRPO-specific parameters
    linesearch_iterations=10,
    # Reward estimation
    discount=0.99,
    # Baseline (value function)
    baseline=dict(type='auto', size=64, depth=2),
    baseline_optimizer=dict(optimizer='adam', learning_rate=1e-3)
)
```

Sources: [test/test_agents.py:147-163](), [test/test_agents.py:192-208]()

---

# Page: Value-Based Agents

# Value-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/agents/a2c.py](tensorforce/agents/a2c.py)
- [tensorforce/agents/ac.py](tensorforce/agents/ac.py)
- [tensorforce/agents/double_dqn.py](tensorforce/agents/double_dqn.py)
- [tensorforce/agents/dpg.py](tensorforce/agents/dpg.py)
- [tensorforce/agents/dqn.py](tensorforce/agents/dqn.py)
- [tensorforce/agents/dueling_dqn.py](tensorforce/agents/dueling_dqn.py)
- [tensorforce/agents/ppo.py](tensorforce/agents/ppo.py)
- [tensorforce/agents/trpo.py](tensorforce/agents/trpo.py)
- [tensorforce/agents/vpg.py](tensorforce/agents/vpg.py)
- [test/test_agents.py](test/test_agents.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)

</details>



This page documents the value-based reinforcement learning agents implemented in the Tensorforce framework. Value-based methods estimate the expected return for states or state-action pairs and derive a policy from these value estimates. For policy gradient methods, see [Policy Gradient Agents](#3.1), and for hybrid approaches, see [Actor-Critic Agents](#3.3).

## Overview of Value-Based Methods

Value-based methods in reinforcement learning focus on estimating the value function, which represents the expected cumulative reward from a given state or state-action pair. In Tensorforce, these methods primarily work with discrete action spaces and use deep neural networks to approximate the action-value function (Q-function).

```mermaid
graph TD
    subgraph "Value-Based Learning Principles"
        State["State Input"] --> QNetwork["Q-Network"]
        QNetwork --> QValues["Q-Values for Actions"]
        QValues --> ActionSelection["Action Selection"]
        ActionSelection --> Action["Selected Action"]
        Environment["Environment"] --> Reward["Reward"]
        Environment --> NextState["Next State"]
        Action --> Environment
        
        Reward --> TD["Temporal Difference Error"]
        QValues --> TD
        NextState --> TargetNetwork["Target Network"]
        TargetNetwork --> TargetQValues["Target Q-Values"]
        TargetQValues --> TD
        
        TD --> Update["Network Update"]
        Update --> QNetwork
        QNetwork -.Update.-> TargetNetwork
    end
```

Sources: [tensorforce/agents/dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

## Available Value-Based Agents

Tensorforce implements three primary value-based agents:

| Agent | Description | Key Characteristics | Source File |
|-------|-------------|---------------------|-------------|
| Deep Q-Network (DQN) | The foundational value-based deep RL algorithm | Experience replay, target network | [dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py) |
| Double DQN | Addresses overestimation bias in standard DQN | Separate networks for action selection and evaluation | [double_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py) |
| Dueling DQN | Enhanced network architecture for better value estimation | Separate state value and action advantage streams | [dueling_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py) |

Sources: [tensorforce/agents/dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

## Agent Implementation Details

All value-based agents in Tensorforce inherit from the `TensorforceAgent` base class and follow a similar structure. The agents are primarily differentiated by their specific configurations of policy, memory, updating mechanism, and optimization objective.

```mermaid
classDiagram
    class Agent {
        +create()
        +initialize()
        +reset()
        +act()
        +observe()
    }
    
    class TensorforceAgent {
        -model: TensorforceModel
        +experience()
    }
    
    class DeepQNetwork {
        -spec: OrderedDict
        +__init__(states, actions, memory, batch_size)
    }
    
    class DoubleDQN {
        -spec: OrderedDict
        +__init__(states, actions, memory, batch_size)
    }
    
    class DuelingDQN {
        -spec: OrderedDict
        +__init__(states, actions, memory, batch_size)
    }
    
    Agent <|-- TensorforceAgent
    TensorforceAgent <|-- DeepQNetwork
    TensorforceAgent <|-- DoubleDQN
    TensorforceAgent <|-- DuelingDQN
```

Sources: [tensorforce/agents/dqn.py:22-235](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py:22-233](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py:22-234](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

### Common Components

Value-based agents share several key components:

1. **Experience Replay Memory**: All value-based agents use a replay memory to store and sample experiences, which helps break correlations between consecutive samples and stabilizes learning.

2. **Target Network**: A separate target network is used for more stable value estimation. The target network is periodically updated from the main network.

3. **Q-Network**: The neural network that approximates the action-value function, mapping states to values for each possible action.

4. **Exploration Strategy**: Typically epsilon-greedy exploration, where random actions are taken with some probability to balance exploration and exploitation.

Sources: [tensorforce/agents/dqn.py:189-215](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py:191-217](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py:189-214](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

## Deep Q-Network (DQN)

The Deep Q-Network (DQN) algorithm combines Q-learning with deep neural networks to approximate the action-value function. It addresses the instability of neural network function approximation in RL through two key innovations:

1. Experience replay, which randomizes over the data to remove correlations in the observation sequence
2. Target networks, which reduce correlations with the target

### Implementation

In Tensorforce, the DQN agent is implemented in `DeepQNetwork` class, which configures the following components:

```python
policy = dict(
    type='parametrized_value_policy', 
    network=network, 
    state_value_mode='implicit'
)

memory = dict(type='replay', capacity=memory)

optimizer = dict(type='adam', learning_rate=learning_rate)
objective = dict(type='action_value', huber_loss=huber_loss)

baseline = policy
baseline_optimizer = dict(
    type='synchronization', 
    update_weight=target_update_weight,
    sync_frequency=target_sync_frequency
)
```

The last two components define the target network mechanism, where `baseline` is used as the target network and `baseline_optimizer` controls how the target network is synchronized with the policy network.

Sources: [tensorforce/agents/dqn.py:22-231](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [test/test_agents.py:111-127](https://github.com/tensorforce/tensorforce/blob/master/test/test_agents.py)

## Double DQN

The Double DQN algorithm addresses the overestimation bias in standard DQN by decoupling the selection of actions from their evaluation. It uses the online network to select actions and the target network to evaluate them.

### Implementation

The Double DQN implementation is similar to DQN but differs in how the target Q-values are computed. In Tensorforce, the decoupling is implemented in the internal model rather than in the agent class itself. The agent is configured as:

```python
policy = dict(
    type='parametrized_value_policy', 
    network=network, 
    state_value_mode='implicit'
)

reward_estimation = dict(
    horizon=horizon, 
    discount=discount, 
    predict_horizon_values='late',
    estimate_advantage=False, 
    predict_action_values=True,
    reward_processing=reward_processing, 
    return_processing=return_processing,
    predict_terminal_values=predict_terminal_values
)
```

The difference lies in the `predict_action_values=True` setting, which enables the Double DQN behavior in the underlying model.

Sources: [tensorforce/agents/double_dqn.py:22-233](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [test/test_agents.py:93-109](https://github.com/tensorforce/tensorforce/blob/master/test/test_agents.py)

## Dueling DQN

The Dueling DQN algorithm uses a special network architecture that explicitly separates the state value function and the action advantage function. This allows the network to learn which states are valuable without having to learn the effect of each action for each state.

### Implementation

Dueling DQN in Tensorforce is implemented using a specific policy configuration:

```python
policy = dict(type='parametrized_value_policy', network=network)
```

Without `state_value_mode='implicit'`, the network can use a dueling architecture. Additionally, Dueling DQN enforces that actions must be discrete:

```python
if any(spec.type != 'int' for spec in self.actions_spec.values()):
    raise TensorforceError.value(
        name='DuelingDQN', argument='actions', value=actions, 
        hint='contains non-int action'
    )
```

Sources: [tensorforce/agents/dueling_dqn.py:22-234](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py), [test/test_agents.py:129-145](https://github.com/tensorforce/tensorforce/blob/master/test/test_agents.py)

## Training Process

The training process for value-based agents follows a similar pattern:

```mermaid
sequenceDiagram
    participant Agent as ValueBasedAgent
    participant Memory as ReplayMemory
    participant Environment

    Note over Agent: Initialize networks
    
    loop Training Loop
        Agent->>Environment: Take action based on Q-values
        Environment->>Agent: Return next state, reward, terminal
        Agent->>Memory: Store experience tuple (s, a, r, s', done)
        
        alt If enough samples collected
            Agent->>Memory: Sample batch of experiences
            Agent->>Agent: Compute target Q-values using target network
            Agent->>Agent: Compute TD error
            Agent->>Agent: Update Q-network
            
            alt If update interval reached
                Agent->>Agent: Update target network
            end
        end
    end
```

Sources: [tensorforce/agents/dqn.py:204-208](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py:205-209](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py:193-206](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

## Usage Examples

### Basic DQN Configuration

```python
agent = Agent.create(
    agent='dqn',
    environment=environment,
    # Required settings
    memory=10000,
    batch_size=64,
    # Network configuration
    network='auto',
    # Update settings
    learning_rate=1e-3,
    # Reward estimation
    horizon=1,
    discount=0.99,
    # Target network
    target_update_weight=1.0,
    target_sync_frequency=100,
    # Exploration
    exploration=0.1
)
```

### Double DQN Configuration

```python
agent = Agent.create(
    agent='double_dqn',  # or 'ddqn'
    environment=environment,
    memory=10000,
    batch_size=64,
    network='auto',
    learning_rate=1e-3,
    # All other configuration options are the same as DQN
)
```

### Dueling DQN Configuration

```python
agent = Agent.create(
    agent='dueling_dqn',
    environment=environment,
    memory=10000,
    batch_size=64,
    network='auto',
    learning_rate=1e-3,
    # Must have discrete action space
)
```

Sources: [test/test_agents.py:93-145](https://github.com/tensorforce/tensorforce/blob/master/test/test_agents.py)

## Advanced Configuration Options

Value-based agents support a wide range of configuration options to fine-tune their behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `update_frequency` | How often to update the network | 0.25 * batch_size |
| `start_updating` | Number of timesteps before first update | None |
| `huber_loss` | Huber loss threshold for more robust optimization | None |
| `horizon` | n-step return horizon | 1 |
| `predict_terminal_values` | Whether to predict the value of terminal states | False |
| `target_update_weight` | How much to update the target network | 1.0 |
| `target_sync_frequency` | How often to sync the target network | 1 |
| `state_preprocessing` | State preprocessing configuration | 'linear_normalization' |
| `l2_regularization` | L2 regularization weight | 0.0 |
| `variable_noise` | Standard deviation of noise added to variables | 0.0 |

Sources: [tensorforce/agents/dqn.py:62-137](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py:62-139](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py:62-137](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

## Summary

Value-based agents in Tensorforce provide implementations of key deep reinforcement learning algorithms for discrete action spaces. They share common components such as experience replay memory and target networks, but differ in how they approach value estimation:

- **DQN**: Basic deep Q-learning with experience replay and target networks
- **Double DQN**: Reduces overestimation bias through decoupled action selection and evaluation
- **Dueling DQN**: Improves value estimation with separate state value and action advantage computations

All three agent types are implemented as specialized configurations of the general `TensorforceAgent` class, demonstrating the modular design of the Tensorforce framework.

Sources: [tensorforce/agents/dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dqn.py), [tensorforce/agents/double_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/double_dqn.py), [tensorforce/agents/dueling_dqn.py](https://github.com/tensorforce/tensorforce/blob/master/tensorforce/agents/dueling_dqn.py)

---

# Page: Actor-Critic Agents

# Actor-Critic Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/agents/a2c.py](tensorforce/agents/a2c.py)
- [tensorforce/agents/ac.py](tensorforce/agents/ac.py)
- [tensorforce/agents/double_dqn.py](tensorforce/agents/double_dqn.py)
- [tensorforce/agents/dpg.py](tensorforce/agents/dpg.py)
- [tensorforce/agents/dqn.py](tensorforce/agents/dqn.py)
- [tensorforce/agents/dueling_dqn.py](tensorforce/agents/dueling_dqn.py)
- [tensorforce/agents/ppo.py](tensorforce/agents/ppo.py)
- [tensorforce/agents/trpo.py](tensorforce/agents/trpo.py)
- [tensorforce/agents/vpg.py](tensorforce/agents/vpg.py)
- [test/test_agents.py](test/test_agents.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)

</details>



This page documents the Actor-Critic family of reinforcement learning agents implemented in Tensorforce. These agents combine policy-based and value-based approaches, featuring both an "actor" that determines actions and a "critic" that evaluates states or state-action pairs. For value-based agents like DQN, see [Value-Based Agents](#3.2), and for pure policy gradient methods, see [Policy Gradient Agents](#3.1).

## Overview of Actor-Critic Methods

Actor-Critic methods are a fundamental family of reinforcement learning algorithms that combine:

- An **Actor** network that learns a policy to select actions
- A **Critic** network that evaluates states or state-action pairs

This architecture allows for more stable learning compared to pure policy gradient methods while maintaining the ability to work with both discrete and continuous action spaces.

### Actor-Critic Architecture

```mermaid
graph TD
    State["State"] --> Actor["Actor Network"]
    State --> Critic["Critic Network"]
    Actor --> Action["Action"]
    Critic --> Value["Value Estimate"]
    Value --> td["TD Error"]
    Reward["Reward"] --> td
    td --> ActorUpdate["Update Actor"]
    td --> CriticUpdate["Update Critic"]
    ActorUpdate --> Actor
    CriticUpdate --> Critic
```

Sources: [tensorforce/agents/ac.py:22-232](), [tensorforce/agents/a2c.py:22-238](), [tensorforce/agents/dpg.py:22-234]()

## Actor-Critic Implementations in Tensorforce

Tensorforce provides three main Actor-Critic implementations:

```mermaid
classDiagram
    TensorforceAgent <|-- ActorCritic
    TensorforceAgent <|-- AdvantageActorCritic
    TensorforceAgent <|-- DeterministicPolicyGradient
    
    class TensorforceAgent {
        +create()
        +initialize()
        +act(states)
        +observe(terminal, reward)
    }
    
    class ActorCritic {
        -policy: "parametrized_distributions"
        -objective: "policy_gradient"
        -baseline: "parametrized_state_value"
        -predict_horizon_values: "early"
    }
    
    class AdvantageActorCritic {
        -policy: "parametrized_distributions"
        -objective: "policy_gradient"
        -baseline: "parametrized_state_value"
        -estimate_advantage: true
    }
    
    class DeterministicPolicyGradient {
        -policy: "parametrized_distributions"
        -objective: "deterministic_policy_gradient"
        -baseline: "parametrized_action_value"
        -predict_horizon_values: "late"
    }
```

Sources: [tensorforce/agents/ac.py:22-232](), [tensorforce/agents/a2c.py:22-238](), [tensorforce/agents/dpg.py:22-234](), [test/test_agents.py:47-91]()

### Standard Actor-Critic (AC)

The basic Actor-Critic implementation uses:
- A stochastic policy network (actor) to select actions
- A critic network to estimate state values (V-function)
- Policy gradient objective for optimization
- Early horizon value prediction

### Advantage Actor-Critic (A2C)

The A2C variant extends the basic Actor-Critic by:
- Using advantage estimation for more stable updates
- Computing how much better an action is compared to the average action
- Otherwise using the same policy and critic architecture as standard AC

### Deterministic Policy Gradient (DPG/DDPG)

The DPG agent (also known as DDPG - Deep Deterministic Policy Gradient):
- Uses a deterministic policy that outputs actions directly
- Uses a critic to estimate action-values (Q-function)
- Only works with continuous action spaces
- Uses late horizon value prediction
- Uses a replay memory buffer like DQN

## Training Flow in Actor-Critic Methods

```mermaid
sequenceDiagram
    participant env as Environment
    participant agent as Actor-Critic Agent
    participant actor as Actor Network
    participant critic as Critic Network
    participant memory as Memory
    
    env->>agent: state
    agent->>actor: forward(state)
    actor->>agent: action
    agent->>env: execute(action)
    env->>agent: next_state, reward, terminal
    agent->>memory: store(state, action, reward, next_state, terminal)
    
    alt update condition met
        agent->>memory: sample batch
        agent->>critic: estimate_values(states, actions)
        critic->>agent: value estimates
        agent->>actor: update policy
        agent->>critic: update value function
    end
```

Sources: [tensorforce/agents/ac.py:194-232](), [tensorforce/agents/a2c.py:200-238](), [tensorforce/agents/dpg.py:195-234]()

## Configuration Comparison

The following table highlights the key differences in configuration between the Actor-Critic variants:

| Feature | AC | A2C | DPG |
|---------|----|----|-----|
| Policy Type | Stochastic | Stochastic | Deterministic |
| Value Function | State-Value (V) | State-Value (V) | Action-Value (Q) |
| Advantage Estimation | No | Yes | No |
| Memory Type | Recent | Recent | Replay |
| Objective | policy_gradient | policy_gradient | deterministic_policy_gradient |
| Required Parameters | states, actions, batch_size | states, actions, batch_size | states, actions, memory, batch_size |

Sources: [tensorforce/agents/ac.py:139-232](), [tensorforce/agents/a2c.py:143-238](), [tensorforce/agents/dpg.py:142-234]()

## Implementation Details

### AC (Actor-Critic)

The AC agent is implemented in [tensorforce/agents/ac.py]():

```python
# Key configuration in the ActorCritic.__init__ method
policy = dict(
    type='parametrized_distributions', network=network, temperature=1.0,
    use_beta_distribution=use_beta_distribution
)
memory = dict(type='recent')
objective = 'policy_gradient'
reward_estimation = dict(
    horizon=horizon, discount=discount, predict_horizon_values='early',
    estimate_advantage=False, predict_action_values=False
)
baseline = dict(type='parametrized_state_value', network=critic)
baseline_objective = dict(type='state_value')
```

The AC agent uses:
- A stochastic policy with parametrized distributions
- Recent memory for storing experiences
- Policy gradient objective
- State-value baseline (critic)
- Early horizon value prediction without advantage estimation

Sources: [tensorforce/agents/ac.py:194-214]()

### A2C (Advantage Actor-Critic)

The A2C agent is implemented in [tensorforce/agents/a2c.py]():

```python
# Key configuration in the AdvantageActorCritic.__init__ method
policy = dict(
    type='parametrized_distributions', network=network, temperature=1.0,
    use_beta_distribution=use_beta_distribution
)
memory = dict(type='recent')
objective = 'policy_gradient'
reward_estimation = dict(
    horizon=horizon, discount=discount, predict_horizon_values='early',
    estimate_advantage=True, predict_action_values=False
)
baseline = dict(type='parametrized_state_value', network=critic)
baseline_objective = dict(type='state_value')
```

The key difference compared to the standard AC is the `estimate_advantage=True` in the reward estimation configuration, which enables advantage estimation for more stable updates.

Sources: [tensorforce/agents/a2c.py:200-223]()

### DPG (Deterministic Policy Gradient)

The DPG agent is implemented in [tensorforce/agents/dpg.py]():

```python
# Key configuration in the DeterministicPolicyGradient.__init__ method
policy = dict(
    type='parametrized_distributions', network=network, temperature=0.0,
    use_beta_distribution=use_beta_distribution
)
memory = dict(type='replay', capacity=memory)
objective = 'deterministic_policy_gradient'
reward_estimation = dict(
    horizon=horizon, discount=discount, predict_horizon_values='late',
    estimate_advantage=False, predict_action_values=True
)
baseline = dict(type='parametrized_action_value', network=critic)
baseline_objective = dict(type='action_value')
```

Key differences in DPG:
- Temperature set to 0.0 for deterministic policies
- Uses replay memory instead of recent memory
- Uses deterministic policy gradient objective
- Uses action-value (Q) baseline instead of state-value
- Late horizon value prediction
- Action values are predicted

Sources: [tensorforce/agents/dpg.py:195-220]()

## Usage Examples

### Creating an Actor-Critic Agent

```python
# Standard Actor-Critic
ac_agent = Agent.create(
    agent='ac',
    environment=environment,
    batch_size=64,
    learning_rate=1e-3,
    critic='auto'
)

# Advantage Actor-Critic
a2c_agent = Agent.create(
    agent='a2c',
    environment=environment,
    batch_size=64,
    learning_rate=1e-3,
    critic='auto'
)

# Deterministic Policy Gradient
dpg_agent = Agent.create(
    agent='dpg',  # or 'ddpg'
    environment=environment,
    memory=10000,
    batch_size=64,
    learning_rate=1e-3,
    critic='auto'
)
```

Sources: [test/test_agents.py:47-91]()

### Agent Memory Requirements

Actor-Critic agents differ in their memory requirements:

- AC and A2C use a `recent` memory type, which only needs to store the most recent experiences
- DPG uses a `replay` memory type, which must be large enough to store many experiences for sampling

DPG, like DQN, requires a memory parameter because it uses experience replay, while AC and A2C update based on recent experiences and don't need a large buffer.

Sources: [tensorforce/agents/ac.py:199-202](), [tensorforce/agents/a2c.py:205-208](), [tensorforce/agents/dpg.py:200]()

## Testing Actor-Critic Agents

The Tensorforce test suite includes tests for all Actor-Critic implementations:

```python
# AC test
def test_ac(self):
    self.start_tests(name='AC')
    agent, environment = self.prepare(
        agent='ac', batch_size=4, network=dict(type='auto', size=8, depth=1, rnn=2),
        critic=dict(type='auto', size=7, depth=1, rnn=2)
    )
    self.execute(agent=agent, environment=environment)

# A2C test
def test_a2c(self):
    self.start_tests(name='A2C')
    agent, environment = self.prepare(
        agent='a2c', batch_size=4, network=dict(type='auto', size=8, depth=1, rnn=2),
        critic=dict(type='auto', size=7, depth=1, rnn=2)
    )
    self.execute(agent=agent, environment=environment)

# DPG test
def test_dpg(self):
    self.start_tests(name='DPG')
    actions = dict(
        gaussian_action1=dict(type='float', shape=(1, 2), min_value=1.0, max_value=2.0),
        gaussian_action2=dict(type='float', shape=(1,), min_value=-2.0, max_value=1.0)
    )
    agent, environment = self.prepare(
        actions=actions, agent='dpg', memory=100, batch_size=4,
        network=dict(type='auto', size=8, depth=1, rnn=False),
        critic=dict(type='auto', size=7, depth=1, rnn=False)
    )
    self.execute(agent=agent, environment=environment)
```

Note that DPG is tested with continuous actions (`float` type) since it only works with continuous action spaces.

Sources: [test/test_agents.py:47-91]()

## Reward Estimation in Actor-Critic Agents

Actor-Critic agents use different reward estimation techniques:

```mermaid
graph TD
    subgraph "A2C Reward Estimation"
        A2CState["State"] --> A2CStateValue["State Value Network"]
        A2CStateValue --> A2CValue["State Value Estimate"]
        A2CReward["Reward"] --> A2CTDTarget["TD Target = r + γV(s')"]
        A2CValue --> A2CTDError["TD Error = TD Target - V(s)"]
        A2CTDTarget --> A2CTDError
        A2CTDError --> A2CAdvantage["Advantage"]
        A2CAdvantage --> A2CUpdatePolicy["Update Policy"]
        A2CTDError --> A2CUpdateValue["Update Value Network"]
    end
    
    subgraph "DPG Reward Estimation"
        DPGState["State"] --> DPGPolicy["Deterministic Policy Network"]
        DPGPolicy --> DPGAction["Action"]
        DPGState --> DPGActionValue["Action-Value Network"]
        DPGAction --> DPGActionValue
        DPGActionValue --> DPGQValue["Q(s,a) Estimate"]
        DPGReward["Reward"] --> DPGTDTarget["TD Target = r + γQ(s',π(s'))"]
        DPGQValue --> DPGTDError["TD Error = TD Target - Q(s,a)"]
        DPGTDTarget --> DPGTDError
        DPGTDError --> DPGUpdatePolicy["Update Policy via ∇Q"]
        DPGTDError --> DPGUpdateQValue["Update Q Network"]
    end
```

Sources: [tensorforce/agents/ac.py:209-214](), [tensorforce/agents/a2c.py:215-223](), [tensorforce/agents/dpg.py:210-220](), [test/test_reward_estimation.py:149-189]()

The main differences in reward estimation are:

1. AC uses state values without advantage estimation
2. A2C uses state values with advantage estimation
3. DPG uses action values (Q-values) with late horizon prediction

Sources: [tensorforce/agents/ac.py:209-214](), [tensorforce/agents/a2c.py:215-223](), [tensorforce/agents/dpg.py:210-220]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/networks/__init__.py](tensorforce/core/networks/__init__.py)
- [tensorforce/core/networks/auto.py](tensorforce/core/networks/auto.py)
- [tensorforce/core/networks/network.py](tensorforce/core/networks/network.py)

</details>



This page documents the neural network architecture system within Tensorforce. It explains how neural networks are structured, configured, and used to represent policies and value functions in reinforcement learning agents.

## Purpose and Role

Neural networks in Tensorforce serve as function approximators that map states to actions (policy networks) or estimate value functions. They are a key component in the agent architecture, sitting between state inputs and action outputs or value estimations.

For information about how these networks are used within specific agent implementations, see [Agent Implementations](#3).

Sources: [tensorforce/core/networks/network.py:28-111]()

## Network Class Hierarchy

Tensorforce implements a flexible neural network architecture system through a hierarchy of classes:

```mermaid
classDiagram
    class Network {
        <<abstract>>
        +output_spec()
        +internals_spec
        +apply(x, horizons, internals, deterministic, independent)
    }
    class LayerbasedNetwork {
        +registered_tensors_spec
        +invalid_layer_types()
        +submodule()
    }
    class LayeredNetwork {
        +layers
        +_parse_layers_spec()
        +_recursive_apply()
    }
    class AutoNetwork {
        +size
        +depth
        +final_size
        +final_depth
    }
    Network <|-- LayerbasedNetwork
    LayerbasedNetwork <|-- LayeredNetwork
    LayeredNetwork <|-- AutoNetwork
```

### Network Base Class

The `Network` abstract base class defines the core interface that all networks must implement:

- `output_spec()`: Returns the output tensor specification
- `internals_spec`: Property that returns specifications for internal states
- `apply()`: Processes inputs through the network and returns outputs

This base class ensures that all network implementations share a common interface for use by agents.

Sources: [tensorforce/core/networks/network.py:28-111]()

### LayerbasedNetwork

`LayerbasedNetwork` extends the base `Network` class to provide common functionality for networks built from individual layers:

- Manages registered tensors for inter-layer communication
- Handles layer submodules and their specifications
- Processes inputs through layers with proper tensor registration

This class serves as a foundation for constructing networks from Tensorforce layers.

Sources: [tensorforce/core/networks/network.py:113-268]()

### LayeredNetwork

`LayeredNetwork` provides a concrete implementation of `LayerbasedNetwork` that allows networks to be specified as a list of layer configurations:

- Parses layer specifications into a structured representation
- Implements the `apply()` method to process inputs through the layer structure
- Supports complex architectures with nested layer stacks

This is the default network type in Tensorforce, allowing for flexible network architectures through configuration.

Sources: [tensorforce/core/networks/network.py:271-437]()

### AutoNetwork

`AutoNetwork` extends `LayeredNetwork` to automatically configure network architectures based on input types and shapes:

- Determines appropriate layer types based on input ranks
- Handles embedding of boolean and integer inputs
- Automatically configures layer sizes and depths
- Supports optional RNN layers for sequential data

This network type simplifies configuration by inferring appropriate architectures for given inputs.

Sources: [tensorforce/core/networks/auto.py:22-177]()

## Network Configuration

### Network Configuration Flow

The following diagram illustrates how networks are configured and built in Tensorforce:

```mermaid
flowchart TD
    A["Agent Configuration"] --> B["Network Specification"]
    B --> C{"Network Type"}
    C -->|"auto"| D["AutoNetwork"]
    C -->|"layered/custom"| E["LayeredNetwork"]
    C -->|"keras"| F["KerasNetwork"]
    D --> G["Automatic Layer Creation"]
    E --> H["Parse Layer Specifications"]
    F --> I["Use Keras Model"]
    G --> J["Assembled Network"]
    H --> J
    I --> J
    J --> K["Register with Agent"]
```

Sources: [tensorforce/core/networks/__init__.py:24-27](), [tensorforce/core/networks/network.py:296-305](), [tensorforce/core/networks/auto.py:49-177]()

### LayeredNetwork Configuration

The `LayeredNetwork` can be configured using a list of layer specifications or a nested list for more complex architectures:

```
layers = [
    {"type": "dense", "size": 64},
    {"type": "relu"},
    {"type": "dense", "size": 64},
    {"type": "relu"}
]
```

Each layer specification is converted into a layer submodule during network initialization.

Sources: [tensorforce/core/networks/network.py:271-352]()

### AutoNetwork Configuration

`AutoNetwork` simplifies configuration by requiring only high-level parameters:

- `size`: The size of layers for processing individual state components
- `depth`: Number of layers per state component
- `final_size`: Layer size after concatenation of multiple state components
- `final_depth`: Number of layers after concatenation
- `rnn`: Whether to add an LSTM cell as the last layer

```
network = "auto"  # Use AutoNetwork
network_kwargs = {
    "size": 64,
    "depth": 2,
    "rnn": 10  # LSTM with horizon of 10
}
```

The network then automatically determines appropriate layer types based on input specifications.

Sources: [tensorforce/core/networks/auto.py:49-177]()

## Network Layer Processing

### Layer Processing Flow

This diagram shows how inputs flow through a layered network:

```mermaid
flowchart TD
    A["Input States"] --> B["Registered Tensors"]
    B --> C["Layer Processing"]
    C --> D{"Layer Type"}
    D -->|"MultiInputLayer"| E["Process Multiple Inputs"]
    D -->|"TemporalLayer"| F["Process with State History"]
    D -->|"NondeterministicLayer"| G["Apply with Deterministic Flag"]
    D -->|"Register"| H["Store Output in Registered Tensors"]
    D -->|"Standard Layer"| I["Standard Forward Pass"]
    E --> J["Combined Processing"]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K["Network Output"]
```

Sources: [tensorforce/core/networks/network.py:354-437]()

### Layer Types and Processing

The network architecture supports various layer types with specialized processing:

- **MultiInputLayer**: Processes tensors from multiple inputs
- **TemporalLayer**: Processes temporal data with internal state (e.g., RNN, LSTM)
- **NondeterministicLayer**: Applies processing based on a deterministic flag
- **Register**: Stores outputs in registered tensors for later use
- **Standard Layers**: Standard neural network layers like Dense, Conv2D, etc.

The `_recursive_apply` method in `LayeredNetwork` handles the flow of data through these different layer types.

Sources: [tensorforce/core/networks/network.py:374-437]()

## AutoNetwork Architecture Construction

### AutoNetwork Input Processing

```mermaid
flowchart TD
    A["Input Specification"] --> B{"Input Type"}
    B -->|"Boolean/Integer"| C["Add Embedding Layer"]
    B -->|"Continuous"| D["Skip Embedding"]
    C --> E{"Input Rank"}
    D --> E
    E -->|"0"| F["Flatten + Dense Layers"]
    E -->|"1"| G["Dense Layers"]
    E -->|"2"| H["Conv1D Layers"]
    E -->|"3"| I["Conv2D Layers"]
    F --> J["Pooling if Rank > 1"]
    G --> J
    H --> J
    I --> J
    J --> K["Register State Embedding"]
    
    L["Multiple States"] --> M["Retrieve State Embeddings"]
    M --> N["Concatenate"]
    N --> O["Final Dense Layers"]
    O --> P["Optional LSTM Layer"]
```

Sources: [tensorforce/core/networks/auto.py:84-173]()

The `AutoNetwork` constructs its architecture based on input specifications:

1. For each input state:
   - Retrieves the state tensor
   - Adds embedding layers for boolean and integer inputs
   - Selects appropriate layer types based on input rank:
     - Rank 0: Flatten followed by Dense
     - Rank 1: Dense layers
     - Rank 2: Conv1D layers
     - Rank 3: Conv2D layers
   - Applies pooling for inputs with rank > 1
   - Registers the state-specific embedding

2. For multiple input states:
   - Retrieves and concatenates all state embeddings
   - Applies final dense layers
   - Optionally adds an LSTM layer for temporal processing

This automatic construction simplifies network configuration for complex input spaces.

Sources: [tensorforce/core/networks/auto.py:84-173]()

## Integration with Agents

Neural networks in Tensorforce are used by agents primarily in two contexts:

1. **Policy Networks**: Map states to actions or action distributions
2. **Value Networks**: Estimate value functions (state values, action values, etc.)

```mermaid
flowchart TD
    A["Agent"] --> B["Model"]
    B --> C["Policy"]
    B --> D["Value Function"]
    C --> E["Policy Network"]
    D --> F["Value Network"]
    E --> G["Distribution"]
    G --> H["Actions"]
    F --> I["Value Estimates"]
```

The neural network architecture serves as a flexible foundation for implementing various reinforcement learning algorithms, allowing agents to adapt their behavior and value estimates through interaction with the environment.

The integration between networks and other components is handled within the agent's model, which coordinates the flow of information between networks, distributions, optimizers, and memory systems.

Sources: [tensorforce/core/networks/network.py:28-42]()

## Custom Networks

To create custom network architectures, users can:

1. Use the `LayeredNetwork` with custom layer configurations
2. Extend the `Network` or `LayerbasedNetwork` classes
3. Implement the required methods:
   - `output_spec()`
   - `apply()`

Custom networks allow for specialized architectures that may not be easily expressed through the standard configuration options.

Sources: [tensorforce/core/networks/network.py:28-111](), [tensorforce/core/networks/network.py:113-268]()

## Summary

The neural network architecture system in Tensorforce provides a flexible foundation for implementing various reinforcement learning algorithms:

- The base `Network` class defines a common interface
- `LayerbasedNetwork` and `LayeredNetwork` provide layered network capabilities
- `AutoNetwork` automatically configures network architecture based on inputs
- Multiple layer types support different processing needs
- Networks integrate with agents to implement policies and value functions

This modular design allows for a wide range of network architectures to be used within reinforcement learning agents, supporting both standard configurations and custom implementations.

---

# Page: Distribution System

# Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/distributions/bernoulli.py](tensorforce/core/distributions/bernoulli.py)
- [tensorforce/core/distributions/beta.py](tensorforce/core/distributions/beta.py)
- [tensorforce/core/distributions/categorical.py](tensorforce/core/distributions/categorical.py)
- [tensorforce/core/distributions/distribution.py](tensorforce/core/distributions/distribution.py)
- [tensorforce/core/distributions/gaussian.py](tensorforce/core/distributions/gaussian.py)
- [tensorforce/core/objectives/deterministic_policy_gradient.py](tensorforce/core/objectives/deterministic_policy_gradient.py)
- [tensorforce/core/objectives/policy_gradient.py](tensorforce/core/objectives/policy_gradient.py)
- [tensorforce/core/objectives/value.py](tensorforce/core/objectives/value.py)
- [tensorforce/core/policies/action_value.py](tensorforce/core/policies/action_value.py)
- [tensorforce/core/policies/parametrized_distributions.py](tensorforce/core/policies/parametrized_distributions.py)
- [tensorforce/core/policies/policy.py](tensorforce/core/policies/policy.py)

</details>



## Purpose and Overview

The Distribution System in Tensorforce handles probability distributions for action selection in reinforcement learning agents. It transforms neural network outputs into actionable decisions that can be either deterministic (when exploiting learned policies) or stochastic (when exploring the environment). This system is core to implementing various reinforcement learning algorithms, particularly policy gradient methods.

This page documents the distribution architecture, available distribution types, and how they integrate with policies and learning objectives. For information about the Policy System which uses these distributions, see the [Agent Implementations](#3) page.

## Distribution Architecture

The Distribution System consists of a base `Distribution` class and several specific implementations for different action types. Each distribution handles transforming raw network outputs into probability distributions, sampling actions from these distributions, and computing various statistical measures required for reinforcement learning algorithms.

```mermaid
classDiagram
    class Distribution {
        +parametrize(x, conditions)
        +mode(parameters, independent)
        +sample(parameters, temperature, independent)
        +log_probability(parameters, action)
        +entropy(parameters)
        +kl_divergence(parameters1, parameters2)
        +action_value(parameters, action)
        +state_value(parameters)
    }
    Distribution <|-- Categorical
    Distribution <|-- Gaussian
    Distribution <|-- Beta
    Distribution <|-- Bernoulli
    
    class Categorical {
        +temperature_mode
        +action_values
        +temperature
    }
    
    class Gaussian {
        +stddev_mode
        +bounded_transform
        +mean
        +stddev
    }
    
    class Beta {
        +alpha
        +beta
    }
    
    class Bernoulli {
        +logit
    }
```

Sources: [tensorforce/core/distributions/distribution.py](), [tensorforce/core/distributions/categorical.py](), [tensorforce/core/distributions/gaussian.py](), [tensorforce/core/distributions/beta.py](), [tensorforce/core/distributions/bernoulli.py]()

### Base Distribution Interface

All distribution implementations derive from the abstract `Distribution` base class, which defines the common interface:

```mermaid
flowchart TD
    subgraph "Distribution Interface Methods"
        A["parametrize(x, conditions)"] --> B["parameters"]
        B --> C["mode(parameters)"]
        B --> D["sample(parameters, temperature)"]
        B --> E["log_probability(parameters, action)"]
        B --> F["entropy(parameters)"]
        B --> G["kl_divergence(parameters1, parameters2)"]
        B --> H["action_value(parameters, action)"]
        B --> I["state_value(parameters)"]
    end
```

Sources: [tensorforce/core/distributions/distribution.py:19-159]()

The key methods in the `Distribution` interface include:

- **parametrize**: Transforms neural network outputs into distribution parameters
- **mode**: Returns the most likely action (used for deterministic policy execution)
- **sample**: Samples an action from the distribution (used for exploration)
- **log_probability**: Computes the log probability of a given action
- **entropy**: Calculates distribution entropy (measuring uncertainty)
- **kl_divergence**: Computes KL divergence between two distributions (used in some algorithms like TRPO)
- **action_value**: Computes action value estimate from distribution parameters
- **state_value**: Computes state value estimate from distribution parameters

## Distribution Types

The framework includes four primary distribution types for different action spaces:

### Categorical Distribution

The `Categorical` distribution handles discrete integer actions. It transforms logits into probabilities using the softmax function.

**Key characteristics:**
- Used for discrete action spaces (e.g., choosing from N discrete actions)
- Supports temperature parameter for controlling exploration
- Optional action masking for constrained action spaces

**Implementation details:**
- Network outputs are transformed into logits for each possible action
- Softmax function converts logits to probabilities
- Temperature scaling controls exploration vs. exploitation
- Sampling uses Gumbel distribution for numerical stability

Sources: [tensorforce/core/distributions/categorical.py:25-411]()

### Gaussian Distribution

The `Gaussian` distribution handles continuous unbounded actions. It parametrizes mean and standard deviation.

**Key characteristics:**
- Used for continuous unbounded action spaces
- Can be transformed for bounded action spaces using tanh or clipping
- Supports predicted or global standard deviation modes

**Implementation details:**
- Network outputs parametrize mean and (optionally) standard deviation
- Standard deviation uses softplus transformation for numerical stability
- Sampling adds scaled Gaussian noise to mean
- Bounded transformations can map unbounded Gaussian samples to bounded ranges

Sources: [tensorforce/core/distributions/gaussian.py:25-414]()

### Beta Distribution

The `Beta` distribution handles continuous bounded actions directly. It parametrizes alpha and beta shape parameters.

**Key characteristics:**
- Specifically designed for bounded continuous action spaces
- Naturally bounded between 0 and 1, then scaled to action range
- Provides more nuanced control near boundaries than transformed Gaussian

**Implementation details:**
- Network outputs parametrize alpha and beta (both ≥ 1)
- Sampling uses gamma distribution for generating beta-distributed values
- Action range scaling maps [0,1] to [min_value, max_value]

Sources: [tensorforce/core/distributions/beta.py:25-273]()

### Bernoulli Distribution

The `Bernoulli` distribution handles binary boolean actions. It parametrizes a single probability.

**Key characteristics:**
- Used for binary action spaces (true/false decisions)
- Simplest distribution type

**Implementation details:**
- Network output is transformed via sigmoid to get probability
- Sampling compares probability against uniform random value
- Mode returns true if probability ≥ 0.5

Sources: [tensorforce/core/distributions/bernoulli.py:24-231]()

## Distribution Selection Flow

The following diagram shows how distributions are selected based on action specifications:

```mermaid
flowchart TD
    A["Action Specification"] --> B{"Action Type?"}
    B -->|"bool"| C["Bernoulli Distribution"]
    B -->|"int"| D{"Discrete?"}
    D -->|"Yes"| E["Categorical Distribution"]
    B -->|"float"| F{"Bounded?"}
    F -->|"Yes"| G{"use_beta_distribution?"}
    G -->|"Yes"| H["Beta Distribution"]
    G -->|"No"| I["Gaussian Distribution\nwith bounded_transform"]
    F -->|"No"| J["Gaussian Distribution"]
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:86-130]()

## Action Selection Process

The distribution system plays a central role in the action selection process, as shown in the following sequence diagram:

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant Network as "Neural Network"
    participant Distribution as "Distribution"
    participant Environment as "Environment"
    
    Policy->>Network: Apply(states)
    Network-->>Policy: network_output
    Policy->>Distribution: parametrize(network_output)
    Distribution-->>Policy: distribution_parameters
    
    alt Deterministic (Exploitation)
        Policy->>Distribution: mode(parameters)
    else Stochastic (Exploration)
        Policy->>Distribution: sample(parameters, temperature)
    end
    
    Distribution-->>Policy: actions
    Policy->>Environment: Execute(actions)
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:172-237]()

## Integration with Policies

The primary integration point for distributions is the `ParametrizedDistributions` policy class, which manages distribution instances for all action components.

```mermaid
flowchart TD
    subgraph "Policy System"
        A["ParametrizedDistributions Policy"]
        B["Network"]
        C["Distributions Registry"]
        D["Temperature Parameter"]
    end
    
    A -->|"contains"| B
    A -->|"manages"| C
    A -->|"configures"| D
    
    C -->|"creates"| E["Distribution Instances"]
    
    E -->|"includes"| F["Categorical"]
    E -->|"includes"| G["Gaussian"]
    E -->|"includes"| H["Beta"]
    E -->|"includes"| I["Bernoulli"]
    
    B -->|"outputs"| J["Network Embeddings"]
    J -->|"parameterize"| E
    E -->|"produce"| K["Actions"]
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:23-441]()

The `ParametrizedDistributions` policy:
1. Creates appropriate distribution objects for each action component
2. Processes states through neural networks to get embeddings
3. Uses these embeddings to parametrize distributions
4. Gets actions by sampling from distributions or taking modes
5. Provides entropy, log probabilities, and other statistics needed for learning

## Application in Reinforcement Learning Objectives

Distributions are central to implementing various reinforcement learning objectives:

### Policy Gradient Methods

For policy gradient methods (PPO, TRPO, VPG), distributions provide:
- Action sampling for exploration
- Log probabilities for computing policy gradient
- Entropy for exploration bonus
- KL divergence for trust region methods

```python
# Example from Policy Gradient objective
log_probability = policy.log_probability(
    states=states, horizons=horizons, internals=internals, 
    auxiliaries=auxiliaries, actions=actions
)
scaled_target = log_probability * reward  # Basic policy gradient
loss = -scaled_target  # Maximize objective by minimizing negative
```

Sources: [tensorforce/core/objectives/policy_gradient.py:76-152]()

### Deterministic Policy Gradient

For DPG and DDPG, distributions (typically Gaussian) are used implicitly to execute the deterministic policy.

Sources: [tensorforce/core/objectives/deterministic_policy_gradient.py:23-91]()

### Value-Based Methods

For value-based methods (like DQN variants), categorical distributions enable action selection based on Q-values.

Sources: [tensorforce/core/objectives/value.py:22-164]()

## Distribution Parametrization Examples

The following table shows how different distributions are parametrized:

| Distribution | Network Output Transform | Parameters | Action Output |
|--------------|--------------------------|------------|--------------|
| Categorical | Linear + Softmax | Probabilities for each discrete action | Index of selected action |
| Gaussian | Linear layers for mean and stddev | Mean and standard deviation | Continuous value, optionally bounded |
| Beta | Linear transforms for alpha and beta | Alpha and beta shape parameters | Value in [min_value, max_value] range |
| Bernoulli | Linear + Sigmoid | Probability of true action | Boolean true/false |

Sources: [tensorforce/core/distributions/categorical.py:142-252](), [tensorforce/core/distributions/gaussian.py:143-186](), [tensorforce/core/distributions/beta.py:105-134](), [tensorforce/core/distributions/bernoulli.py:91-115]()

## Parameters and Customization

Distributions can be customized through various parameters. Some key configuration options:

### Categorical Distribution Parameters
- `temperature_mode`: Controls whether temperature is predicted or global
- `skip_linear`: Option to skip implicit linear layer

### Gaussian Distribution Parameters
- `stddev_mode`: How standard deviation is parametrized ("predicted" or "global")
- `bounded_transform`: How to handle bounded action spaces ("clipping" or "tanh")

### Beta Distribution
- No specific parameters beyond the base distribution parameters

### Bernoulli Distribution
- No specific parameters beyond the base distribution parameters

### Temperature Control
Temperature is a crucial parameter for controlling exploration vs. exploitation:
- Higher temperature values increase exploration
- Lower values make actions more deterministic
- Can be specified globally or per-action
- Can be annealed over time using parameter schedules

Sources: [tensorforce/core/distributions/categorical.py:25-45](), [tensorforce/core/distributions/gaussian.py:26-45]()

## Entropy and Exploration

Distributions play a key role in exploration through:

1. **Action sampling**: Stochastic action selection based on distribution parameters
2. **Entropy calculation**: Measuring the uncertainty in the policy
3. **Entropy regularization**: Adding entropy bonus to encourage exploration
4. **Temperature scaling**: Controlling the randomness of sampling

```mermaid
flowchart LR
    A["Neural Network"] --> B["Distribution Parameters"]
    B --> C["Action Sampling"]
    B --> D["Entropy Calculation"]
    E["Temperature"] --> C
    D --> F["Entropy Bonus"]
    F --> G["Learning Objective"]
    C --> H["Agent Behavior"]
```

Sources: [tensorforce/core/distributions/categorical.py:383-388](), [tensorforce/core/distributions/gaussian.py:346-354](), [tensorforce/core/distributions/beta.py:239-254](), [tensorforce/core/distributions/bernoulli.py:193-201]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/memories/memory.py](tensorforce/core/memories/memory.py)
- [tensorforce/core/memories/queue.py](tensorforce/core/memories/queue.py)
- [tensorforce/core/memories/replay.py](tensorforce/core/memories/replay.py)

</details>



The Memory System in Tensorforce is responsible for storing and retrieving agent experiences for reinforcement learning training. It implements efficient storage structures and sampling strategies that support different reinforcement learning algorithms.

Sources: [tensorforce/core/memories/memory.py](), [tensorforce/core/memories/queue.py](), [tensorforce/core/memories/replay.py]()

## Memory Hierarchy and Components

Tensorforce uses a hierarchical memory system with specialized components that build upon each other:

```mermaid
classDiagram
    Memory <|-- Queue
    Queue <|-- Replay

    class Memory {
        +enqueue(states, internals, auxiliaries, actions, terminal, reward)
        +retrieve(indices, values)
        +successors(indices, horizon, sequence_values, final_values)
        +predecessors(indices, horizon, sequence_values, initial_values)
        +retrieve_timesteps(n, past_horizon, future_horizon)
        +retrieve_episodes(n)
    }

    class Queue {
        -buffers: VariableDict
        -buffer_index: Variable
        -terminal_indices: Variable
        -episode_count: Variable
        +initialize()
        +reset()
        +enqueue(states, internals, auxiliaries, actions, terminal, reward)
        +retrieve(indices, values)
        +predecessors(indices, horizon, sequence_values, initial_values)
        +successors(indices, horizon, sequence_values, final_values)
    }

    class Replay {
        +retrieve_timesteps(n, past_horizon, future_horizon)
        +retrieve_episodes(n)
    }
```

Sources: [tensorforce/core/memories/memory.py:19-174](), [tensorforce/core/memories/queue.py:24-461](), [tensorforce/core/memories/replay.py:22-92]()

### Memory Base Class

The `Memory` class is the abstract base class that defines the interface for all memory implementations. It declares core methods that subclasses must implement:

- `enqueue`: Stores experiences (states, internals, auxiliaries, actions, terminal, reward)
- `retrieve`: Retrieves specific experiences by indices
- `successors`: Retrieves experiences following given indices
- `predecessors`: Retrieves experiences preceding given indices
- `retrieve_timesteps`: Retrieves batches of timesteps
- `retrieve_episodes`: Retrieves batches of complete episodes

Sources: [tensorforce/core/memories/memory.py:19-174]()

### Queue Implementation

The `Queue` class implements a circular buffer for storing experiences. It serves as the foundation for more advanced memory implementations:

- Maintains fixed-capacity buffers for storing experience components
- Handles circular wrapping when capacity is reached
- Tracks terminal states to identify episode boundaries
- Supports efficient sequence retrieval through predecessor/successor methods

The Queue implements its storage using TensorFlow variables and specialized tracking of terminal states (using values 0, 1, 2, and 3 to represent different terminal conditions).

Sources: [tensorforce/core/memories/queue.py:24-461]()

### Replay Memory

The `Replay` class extends `Queue` to implement experience replay, which randomly samples experiences from the buffer. This approach helps break temporal correlations in sequential data, which is crucial for many reinforcement learning algorithms:

- `retrieve_timesteps`: Randomly samples timesteps from the buffer
- `retrieve_episodes`: Randomly samples complete episodes from the buffer

Sources: [tensorforce/core/memories/replay.py:22-92]()

## Memory Storage Structure

The Queue-based memory uses a circular buffer structure to efficiently store experiences:

```mermaid
flowchart TD
    subgraph "Circular Buffer"
        B0["Buffer[0]"] --> B1["Buffer[1]"]
        B1 --> B2["Buffer[2]"]
        B2 --> BD["..."]
        BD --> BN["Buffer[capacity-1]"]
        BN --> B0
    end
    
    subgraph "Buffer Contents"
        direction LR
        States["states"]
        Actions["actions"]
        Rewards["reward"]
        Terminal["terminal"]
        Internals["internals"]
        Auxiliaries["auxiliaries"]
    end
    
    subgraph "Tracking Variables"
        BufferIndex["buffer_index\n(next write position)"]
        TerminalIndices["terminal_indices\n(episode boundaries)"]
        EpisodeCount["episode_count"]
    end
    
    BufferIndex --> B2
```

The memory system tracks several key variables:
- `buffer_index`: Points to the next position to write in the circular buffer
- `terminal_indices`: Records indices of terminal states to track episode boundaries
- `episode_count`: Tracks the number of complete episodes in memory

Sources: [tensorforce/core/memories/queue.py:62-98]()

## Integration with Agent and Training

The Memory System is tightly integrated with other components in the Tensorforce framework:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Agent
    participant Model as Model
    participant Memory as Memory System
    
    Env->>Agent: states
    Agent->>Model: act(states)
    Model->>Agent: actions
    Agent->>Env: execute(actions)
    Env->>Agent: next_states, rewards, terminal
    Agent->>Model: observe(terminal, reward)
    Model->>Memory: enqueue(experiences)
    
    loop During policy update
        Model->>Memory: retrieve_timesteps(n)
        Memory->>Model: batch of experiences
        Model->>Model: update policy
    end
```

Sources: [tensorforce/core/memories/memory.py:152-173](), [tensorforce/core/memories/queue.py:161-318]()

## Memory Types and Sampling

Tensorforce provides these key memory implementations:

| Memory Type | Class | Description | Key Methods |
|-------------|-------|-------------|------------|
| `queue` | `Queue` | Sequential circular buffer | `enqueue`, `retrieve`, `predecessors`, `successors` |
| `replay` | `Replay` | Random sampling memory | `retrieve_timesteps`, `retrieve_episodes` |

### Random Sampling in Replay Memory

The Replay memory implements two main sampling strategies:

1. **Random Timestep Sampling**:
   - Randomly selects individual timesteps from the buffer
   - Ensures selected timesteps aren't terminal states
   - Respects horizon constraints for temporal difference learning

2. **Random Episode Sampling**:
   - Randomly selects complete episodes from the buffer
   - Uses terminal indices to identify episode boundaries
   - Returns complete episode sequences

Sources: [tensorforce/core/memories/replay.py:36-92]()

## Configuration

The memory system is configured when creating an agent:

```python
from tensorforce.agents import Agent

agent = Agent.create(
    agent='ppo',
    memory='replay',      # Memory type
    memory_capacity=10000, # Buffer capacity
    # Other parameters...
)
```

Sources: [tensorforce/core/memories/queue.py:38-59](), [tensorforce/core/memories/replay.py:22-32]()

## Key Implementation Details

1. **Terminal State Handling**: The Queue memory uses special values to track different terminal states:
   - 0: Non-terminal state
   - 1: Terminal state (episode end)
   - 2: Abort terminal (forced episode termination)
   - 3: Terminal marker (last observation)

2. **Efficient Circular Buffer**: The implementation uses TensorFlow operations to efficiently handle circular buffer operations, including modulo-based indexing.

3. **Episode Boundaries**: The memory system carefully tracks episode boundaries to ensure that sampled sequences don't cross episode boundaries.

4. **Batch Retrieval**: The memory system supports efficient batch retrieval operations for timesteps and episodes.

Sources: [tensorforce/core/memories/queue.py:100-160](), [tensorforce/core/memories/replay.py:36-61]()

---

# Page: Optimizer System

# Optimizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/optimizers/__init__.py](tensorforce/core/optimizers/__init__.py)
- [tensorforce/core/optimizers/evolutionary.py](tensorforce/core/optimizers/evolutionary.py)
- [tensorforce/core/optimizers/global_optimizer.py](tensorforce/core/optimizers/global_optimizer.py)
- [tensorforce/core/optimizers/multi_step.py](tensorforce/core/optimizers/multi_step.py)
- [tensorforce/core/optimizers/natural_gradient.py](tensorforce/core/optimizers/natural_gradient.py)
- [tensorforce/core/optimizers/optimizer.py](tensorforce/core/optimizers/optimizer.py)
- [tensorforce/core/optimizers/solvers/conjugate_gradient.py](tensorforce/core/optimizers/solvers/conjugate_gradient.py)
- [tensorforce/core/optimizers/solvers/iterative.py](tensorforce/core/optimizers/solvers/iterative.py)
- [tensorforce/core/optimizers/solvers/line_search.py](tensorforce/core/optimizers/solvers/line_search.py)
- [tensorforce/core/optimizers/synchronization.py](tensorforce/core/optimizers/synchronization.py)
- [tensorforce/core/optimizers/tf_optimizer.py](tensorforce/core/optimizers/tf_optimizer.py)

</details>



The Optimizer System in Tensorforce provides a comprehensive set of algorithms and wrappers to optimize neural network parameters during reinforcement learning training. This system handles all parameter updates in the learning process through a modular, composable architecture that supports various optimization strategies - from standard gradient descent algorithms to more specialized approaches like natural gradient methods.

This page explains the architecture and functionality of the optimizer components in Tensorforce. For information about using these optimizers with specific agent implementations, see [Agent Implementations](#3).

## Overview of the Optimizer System

The optimizer system is responsible for computing and applying updates to model parameters based on the loss function and gradients. Tensorforce provides a flexible optimization framework that allows for:

- Leveraging standard TensorFlow optimizers (Adam, SGD, RMSprop, etc.)
- Using specialized reinforcement learning optimizers like natural gradient
- Composing optimizers with modifiers to change update behavior
- Customizing optimization schedules and synchronization patterns

```mermaid
graph TD
    subgraph "Optimizer System Architecture"
        Optimizer["Optimizer Base Class"]
        TFOptimizer["TF Optimizer"]
        NaturalGradient["Natural Gradient"]
        UpdateModifier["Update Modifier"]
        Solvers["Solvers"]
        
        Optimizer --> TFOptimizer
        Optimizer --> NaturalGradient
        Optimizer --> UpdateModifier
        
        UpdateModifier --> MultiStep["Multi Step"]
        UpdateModifier --> Synchronization["Synchronization"]
        UpdateModifier --> GlobalOptimizer["Global Optimizer"]
        
        NaturalGradient --> Solvers
        Solvers --> ConjugateGradient["Conjugate Gradient"]
        Solvers --> LineSearch["Line Search"]
    end
```

Sources: [tensorforce/core/optimizers/__init__.py:16-55](), [tensorforce/core/optimizers/optimizer.py:21-174]()

## The Optimizer Base Class

All optimizers inherit from the `Optimizer` base class, which defines the core interface and shared functionality:

```mermaid
classDiagram
    class Optimizer {
        +initialize_given_variables(variables)
        +step(arguments, variables, **kwargs)
        +update(arguments, variables, **kwargs)
        -variables_spec
        -is_initialized_given_variables
    }
    
    Optimizer <|-- TFOptimizer
    Optimizer <|-- NaturalGradient
    Optimizer <|-- UpdateModifier
    Optimizer <|-- Evolutionary
    
    UpdateModifier <|-- MultiStep
    UpdateModifier <|-- Synchronization 
    UpdateModifier <|-- GlobalOptimizer
```

Key methods:
- `initialize_given_variables`: Prepares the optimizer for a specific set of variables
- `step`: Computes update deltas for variables (implemented by subclasses)
- `update`: Applies the computed deltas to the variables and handles summaries/debugs

Sources: [tensorforce/core/optimizers/optimizer.py:21-174]()

## TensorFlow Optimizers

Tensorforce provides a wrapper for all standard TensorFlow optimizers through the `TFOptimizer` class:

```python
# Example optimizer specification
optimizer = dict(
    type='adam',
    learning_rate=1e-3
)
```

The `TFOptimizer` class integrates with TensorFlow's optimizer ecosystem and supports:

- All core TensorFlow optimizers (Adam, SGD, RMSProp, etc.)
- TensorFlow Addons optimizers when available (AdamW, Ranger, etc.)
- Additional options like decoupled weight decay, lookahead, and moving average

The optimization process involves:
1. Creating a gradient tape to watch variables
2. Computing loss based on provided arguments
3. Computing gradients of the loss with respect to variables
4. Applying gradient norm clipping if configured
5. Applying the gradients to the variables using the TensorFlow optimizer

Sources: [tensorforce/core/optimizers/tf_optimizer.py:24-196]()

## Natural Gradient Optimization

The `NaturalGradient` optimizer implements natural policy gradient methods, which account for the geometry of the parameter space:

```mermaid
graph TD
    subgraph "Natural Gradient Computation Flow"
        Start["Start"] --> ComputeLoss["Compute loss gradient"]
        ComputeLoss --> SolveSystem["Solve linear system using Conjugate Gradient"]
        SolveSystem --> ComputeConstant["Compute KL-divergence constant"]
        ComputeConstant --> CheckPositive["Check for positive improvement"]
        CheckPositive -->|Yes| ApplyUpdate["Apply natural gradient update"]
        CheckPositive -->|No| SkipUpdate["Skip update"]
    end
```

Key features:
- Uses conjugate gradient to solve the Fisher-vector product system
- Adaptively computes update sizes based on KL-divergence constraints
- Can be configured to only apply updates with positive improvement estimates

Natural gradient is particularly useful for policy optimization algorithms like TRPO where controlling the size of policy updates is important.

Sources: [tensorforce/core/optimizers/natural_gradient.py:26-198]()

## Update Modifiers

Update modifiers are specialized optimizers that wrap other optimizers to change how updates are applied:

### Multi-Step Optimizer

Applies the base optimizer multiple times in sequence for each update:

```python
# Example multi-step optimizer with Adam
optimizer = dict(
    type='multi_step',
    optimizer=dict(type='adam', learning_rate=1e-3),
    num_steps=5
)
```

This can help accelerate learning in some situations by performing multiple optimization steps per batch of data.

Sources: [tensorforce/core/optimizers/multi_step.py:22-62]()

### Synchronization Optimizer

Periodically synchronizes variables with source variables, useful for target networks:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Base as Base Optimizer
    participant Sync as Synchronization
    participant Source as Source Variables
    participant Target as Target Variables
    
    Agent->>Sync: update()
    
    alt is sync step
        Sync->>Base: step()
        Base-->>Sync: deltas
        Sync->>Target: apply deltas
        Sync->>Target: sync from source
        Target->>Source: get values
        Source-->>Target: values
    else not sync step
        Sync->>Base: step()
        Base-->>Sync: deltas
        Sync->>Target: apply deltas only
    end
    
    Sync-->>Agent: update complete
```

This is particularly useful for algorithms like DQN that maintain target networks which are periodically updated from the main network.

Sources: [tensorforce/core/optimizers/synchronization.py:22-114]()

### Global Optimizer

Manages the relationship between local and global variables in distributed settings:

```python
# Example global optimizer configuration
optimizer = dict(
    type='global_optimizer',
    optimizer=dict(type='adam', learning_rate=1e-3)
)
```

The global optimizer:
1. Updates local variables using the base optimizer
2. Applies those updates to global variables
3. Updates local variables to match global variables

Sources: [tensorforce/core/optimizers/global_optimizer.py:22-67]()

## Solvers

The optimizer system includes specialized solvers used by certain optimizers, particularly `NaturalGradient`:

### Conjugate Gradient Solver

Iteratively solves systems of linear equations, used by natural gradient to compute the Fisher-vector product:

```python
# The solver is typically used internally by NaturalGradient
natural_gradient = dict(
    type='natural_gradient',
    learning_rate=0.01,
    cg_max_iterations=10,
    cg_damping=0.1
)
```

The conjugate gradient algorithm efficiently approximates the solution to the system Ax = b without explicitly forming the matrix A.

Sources: [tensorforce/core/optimizers/solvers/conjugate_gradient.py:25-253]()

### Line Search

Finds optimal step sizes along search directions, enhancing optimization stability:

```mermaid
graph TD
    subgraph "Line Search Algorithm"
        Init["Initialize with x0"] --> Evaluate["Evaluate f(x)"]
        Evaluate --> Check["Check improvement"]
        Check -->|"Improved"| Accept["Accept step"]
        Check -->|"Not improved"| Backtrack["Reduce step size"]
        Backtrack --> Evaluate
        Accept --> Return["Return final x"]
    end
```

Line search is particularly useful for natural gradient and other methods where determining the optimal step size is important for stability.

Sources: [tensorforce/core/optimizers/solvers/line_search.py:23-209]()

## Evolutionary Optimization

Tensorforce also includes an evolutionary optimizer that uses random perturbations to explore the parameter space:

```python
# Example evolutionary optimizer configuration
optimizer = dict(
    type='evolutionary',
    learning_rate=0.01,
    num_samples=10
)
```

The evolutionary optimizer:
1. Samples random perturbations to the parameters
2. Evaluates the loss with the perturbed parameters
3. Applies the perturbation as a positive update if it improves the loss, or as a negative update if it doesn't

This approach can be useful for problems with very noisy or discontinuous loss landscapes.

Sources: [tensorforce/core/optimizers/evolutionary.py:22-157]()

## Optimizer Integration with Models

The optimizer system integrates with Tensorforce models to drive the learning process:

```mermaid
graph TD
    subgraph "Model Update Flow"
        Loss["Compute Loss"] --> Optimizer["Call Optimizer.update()"]
        Optimizer --> Step["Optimizer.step()"]
        Step --> ComputeGradients["Compute Gradients"] 
        ComputeGradients --> ApplyUpdate["Apply Updates to Variables"]
        ApplyUpdate --> Summaries["Record Summaries"]
    end
```

During model training:
1. The model computes the appropriate loss function(s)
2. The optimizer computes parameter updates based on the loss
3. Updates are applied to model parameters
4. Summary statistics are recorded if enabled

Sources: [tensorforce/core/optimizers/optimizer.py:90-174]()

## Summary

The Tensorforce optimizer system provides a flexible framework for parameter optimization in reinforcement learning algorithms. Through its modular design, it supports a wide range of optimization strategies from standard gradient-based methods to more specialized approaches like natural gradient and evolutionary optimization.

The system's composability allows for customized optimization behavior through update modifiers, while its integration with TensorFlow ensures compatibility with the broader deep learning ecosystem.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements-all.txt](requirements-all.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorforce/__init__.py](tensorforce/__init__.py)
- [test/test_environments.py](test/test_environments.py)

</details>



This page provides detailed instructions for installing Tensorforce and setting up your environment to begin working with the framework. For information on how to use Tensorforce after installation, see [Getting Started](#9).

## System Requirements

Before installing Tensorforce, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.7+"]
        TF["TensorFlow 2.12.1"]
        OS["Operating System<br>(Linux, macOS, Windows)"]
    end
    
    subgraph "Optional Components"
        GYM["OpenAI Gym"]
        ALE["Arcade Learning Environment"]
        Retro["OpenAI Retro"]
        VizDoom["ViZDoom"]
        Tune["HPBandSter (for hyperparameter tuning)"]
        TFA["TensorFlow Addons"]
    end
    
    Python --> TF
    Python --> Installation["Tensorforce Installation"]
    OS --> Installation
    
    Installation --> GYM
    Installation --> ALE
    Installation --> Retro
    Installation --> VizDoom
    Installation --> Tune
    Installation --> TFA
```

- **Python**: Version 3.7 or higher is required
- **Operating Systems**: Compatible with Linux, macOS, and Windows
- **Hardware**: No specific hardware requirements, though a GPU is recommended for training larger models

Sources: [setup.py:144-151](), [requirements.txt:1-10]()

## Basic Installation

Tensorforce can be installed using pip or directly from the source code.

### Installing with pip

The simplest way to install Tensorforce is via pip:

```bash
pip install tensorforce
```

This installs the basic Tensorforce package with core dependencies.

### Installing from source

For the latest version or development purposes, you can install from the GitHub repository:

```bash
git clone https://github.com/tensorforce/tensorforce.git
cd tensorforce
pip install .
```

Sources: [setup.py:1-171]()

## Dependencies

### Core Dependencies

Tensorforce relies on the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| TensorFlow | 2.12.1 | Core ML framework |
| NumPy | ~1.21.5 | Numerical operations |
| gym | >=0.21.0, <0.23 | Reinforcement learning environments |
| h5py | >=3.6.0 | HDF5 file format support |
| matplotlib | >=3.5.1 | Visualization |
| msgpack & msgpack-numpy | >=1.0.3 & >=0.4.7.1 | Serialization |
| Pillow | >=9.0.0 | Image processing |
| tqdm | >=4.62.3 | Progress bars |

Sources: [requirements.txt:1-10]()

### Optional Dependencies and Feature Sets

Tensorforce organizes optional dependencies into feature sets that can be installed as needed:

```mermaid
graph TD
    subgraph "Tensorforce Core"
        Base["Base Installation"]
    end
    
    subgraph "Feature Sets"
        TFA["tfa<br>(TensorFlow Addons)"]
        Tune["tune<br>(Hyperparameter Tuning)"]
        Envs["envs<br>(All Environments)"]
        
        subgraph "Environment-Specific"
            ALE["ale<br>(Arcade Learning Environment)"]
            Gym["gym<br>(OpenAI Gym)"]
            Retro["retro<br>(OpenAI Retro)"]
            VizDoom["vizdoom<br>(ViZDoom)"]
            Carla["carla<br>(CARLA Simulator)"]
        end
        
        Docs["docs<br>(Documentation)"]
        Tests["tests<br>(Testing)"]
    end
    
    Base --> TFA
    Base --> Tune
    Base --> Envs
    Base --> ALE
    Base --> Gym
    Base --> Retro
    Base --> VizDoom
    Base --> Carla
    Base --> Docs
    Base --> Tests
    
    Envs --> ALE
    Envs --> Gym
    Envs --> Retro
    Envs --> VizDoom
```

To install with specific feature sets, use:

```bash
# For TensorFlow Addons
pip install tensorforce[tfa]

# For hyperparameter tuning
pip install tensorforce[tune]

# For all supported environments
pip install tensorforce[envs]

# For specific environments
pip install tensorforce[ale,gym,retro,vizdoom]

# For multiple feature sets
pip install tensorforce[tfa,tune,ale,gym]
```

Sources: [setup.py:153-168](), [requirements-all.txt:1-22]()

## Environment-Specific Setup

### OpenAI Gym

Gym provides a variety of environments for reinforcement learning:

```bash
pip install tensorforce[gym]
```

This installs Gym with Box2D and classic control environments. Tensorforce supports a wide range of Gym environments as shown in the test files.

Sources: [setup.py:161](), [test/test_environments.py:41-93]()

### Arcade Learning Environment (ALE)

ALE allows you to use Atari games as environments:

```bash
pip install tensorforce[ale]
```

Sources: [setup.py:160](), [test/test_environments.py:27-31]()

### OpenAI Retro

For classic video game environments:

```bash
pip install tensorforce[retro]
```

Sources: [setup.py:162](), [test/test_environments.py:95-99]()

### ViZDoom

For 3D first-person environments based on Doom:

```bash
pip install tensorforce[vizdoom]
```

Note: ViZDoom may require additional system dependencies based on your platform.

Sources: [setup.py:163](), [test/test_environments.py:116-121]()

### CARLA Simulator

For autonomous driving simulation:

```bash
pip install tensorforce[carla]
```

This installs PyGame and OpenCV which are needed for CARLA integration.

Sources: [setup.py:164]()

## Advanced Installation Options

### Installing All Features

To install Tensorforce with all optional features:

```bash
pip install -r requirements-all.txt
```

Or:

```bash
pip install tensorforce[tfa,tune,envs,docs,tests]
```

Sources: [requirements-all.txt:1-22]()

### Development Installation

For development purposes, install additional dependencies:

```bash
# For running tests
pip install tensorforce[tests]

# For building documentation
pip install tensorforce[docs]
```

Sources: [setup.py:165-168](), [docs/requirements.txt:1-9]()

## System Environment Variables

Tensorforce uses the following environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| TF_CPP_MIN_LOG_LEVEL | Controls TensorFlow logging verbosity (3=FATAL only) | 3 |

Sources: [tensorforce/__init__.py:19-20]()

## Verification

After installation, you can verify that Tensorforce is correctly installed:

```python
import tensorforce
print(tensorforce.__version__)
```

This should display the installed version number (e.g., 0.6.5).

You can also run a simple example to verify the full installation:

```bash
python -c "import tensorforce; from tensorforce import Agent, Environment; agent = Agent.create(agent='random', environment=dict(environment='gym', level='CartPole-v1')); environment = Environment.create(environment='gym', level='CartPole-v1'); states = environment.reset(); terminal = False; while not terminal: actions = agent.act(states=states); states, terminal, reward = environment.execute(actions=actions); agent.observe(terminal=terminal, reward=reward)"
```

This creates a random agent for the CartPole environment, runs one episode, and verifies that the core functionality works.

Sources: [tensorforce/__init__.py:22-26](), [setup.py:45-50]()

## Troubleshooting

### Common Issues

1. **TensorFlow version conflicts**: Ensure you're using TensorFlow 2.12.1 as specified in the requirements
2. **Missing system dependencies**: Some environments (like ViZDoom) may require additional system packages
3. **Import errors**: Verify that all dependencies are correctly installed

### Platform-Specific Notes

On Linux, you may need to install additional system packages for certain environments:

```bash
# For ViZDoom
sudo apt-get install build-essential zlib1g-dev libsdl2-dev libjpeg-dev \
nasm tar libbz2-dev libgtk2.0-dev cmake git libfluidsynth-dev libgme-dev \
libopenal-dev timidity libwildmidi-dev unzip

# For ALE
sudo apt-get install swig
```

Sources: [.travis.yml:10]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [examples/quickstart.py](examples/quickstart.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)

</details>



This document provides a practical introduction to using the Tensorforce library, a modular reinforcement learning framework. You'll learn how to set up environments, create agents, and train/evaluate your reinforcement learning models. For advanced features like parallel execution or action masking, see [Advanced Features](#10).

## Framework Overview

Tensorforce is built around three core abstractions that work together to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent"]
        Environment["Environment"]
        Runner["Runner"]
    end
    
    Runner --> Agent
    Runner --> Environment
    Agent --> Environment
    
    subgraph "Training Loop"
        Reset["reset()"] --> State["state"]
        State --> Act["act(state)"]
        Act --> Action["action"]
        Action --> Execute["execute(action)"]
        Execute --> Reward["reward"]
        Execute --> NextState["next state"]
        Execute --> Terminal["terminal?"]
        Reward --> Observe["observe(reward, terminal)"]
        Terminal --> Observe
        Observe --> Update["update()"]
        NextState --> Act
        Terminal -->|"Yes"| Reset
    end
```

Sources: [examples/quickstart.py:57-61](), [test/test_examples.py:101-107]()

## Installation

Install Tensorforce using pip:

```bash
pip install tensorforce
```

For the latest development version, you can install directly from GitHub:

```bash
pip install git+https://github.com/tensorforce/tensorforce.git
```

## Creating Environments

Environments define the reinforcement learning problem by providing states, accepting actions, and returning rewards.

### Using OpenAI Gym

The simplest way to get started is with OpenAI Gym environments:

```python
from tensorforce.environments import Environment

# Basic environment creation
environment = Environment.create(
    environment='gym', level='CartPole-v1'
)

# With additional parameters
environment = Environment.create(
    environment='gym', level='CartPole-v1', max_episode_timesteps=500
)
```

Sources: [test/test_documentation.py:25-35](), [docs/basics/getting-started.md:8-28]()

### Custom Environments

You can implement custom environments by extending the `Environment` class:

```mermaid
classDiagram
    class Environment {
        +states()
        +actions()
        +reset()
        +execute(actions)
        +close()
        +max_episode_timesteps()
    }
    
    class CustomEnvironment {
        +states()
        +actions()
        +reset()
        +execute(actions)
    }
    
    Environment <|-- CustomEnvironment
```

When implementing a custom environment, you need to define:
- `states()`: Returns the state space specification
- `actions()`: Returns the action space specification
- `reset()`: Resets the environment and returns the initial state
- `execute(actions)`: Performs one step and returns next_state, terminal flag, and reward

Example custom environment implementation:

```python
class CustomEnvironment(Environment):
    def __init__(self):
        super().__init__()

    def states(self):
        return dict(type='float', shape=(8,))

    def actions(self):
        return dict(type='int', num_values=4)

    def reset(self):
        state = np.random.random(size=(8,))
        return state

    def execute(self, actions):
        next_state = np.random.random(size=(8,))
        terminal = False
        reward = np.random.random()
        return next_state, terminal, reward
```

Sources: [docs/basics/getting-started.md:49-93]()

## Creating Agents

Agents implement reinforcement learning algorithms that learn to solve the problem defined by the environment.

```mermaid
graph TD
    subgraph "Agent Creation"
        Create["Agent.create()"]
        Environment["Environment"]
        PPO["'ppo' agent"]
        DQN["'dqn' agent"]
        Tensorforce["'tensorforce' agent"]
        Config["JSON config file"]
        
        Create --> PPO
        Create --> DQN
        Create --> Tensorforce
        Create --> Config
        Environment --> Create
    end
```

### Basic Agent Creation

You can create an agent using the `Agent.create()` function:

```python
from tensorforce.agents import Agent

# Create a PPO agent
agent = Agent.create(
    agent='ppo',
    environment=environment,
    batch_size=10,
    learning_rate=3e-4
)

# Create the generic Tensorforce agent with more control
agent = Agent.create(
    agent='tensorforce',
    environment=environment,
    update=64,
    optimizer=dict(optimizer='adam', learning_rate=1e-3),
    objective='policy_gradient',
    reward_estimation=dict(horizon=20)
)
```

Sources: [test/test_documentation.py:53-69](), [docs/basics/getting-started.md:105-129]()

### Agent Configuration via JSON

You can also define agents via JSON configuration files:

```json
{
    "agent": "tensorforce",
    "update": 64,
    "optimizer": {
        "optimizer": "adam",
        "learning_rate": 1e-3
    },
    "objective": "policy_gradient",
    "reward_estimation": {
        "horizon": 20
    }
}
```

Then load the configuration:

```python
agent = Agent.create(agent='agent.json', environment=environment)
```

Sources: [docs/basics/getting-started.md:131-152]()

## Training and Evaluation

Tensorforce provides multiple ways to train and evaluate agents:

### Using the Runner Utility

The recommended approach for training and evaluation is using the `Runner` utility:

```python
from tensorforce.execution import Runner

# Create a runner with an agent and environment
runner = Runner(
    agent='ppo',
    environment=dict(environment='gym', level='CartPole-v1'),
    max_episode_timesteps=500
)

# Train for 200 episodes
runner.run(num_episodes=200)

# Evaluate for 100 episodes
runner.run(num_episodes=100, evaluation=True)

# Close the runner
runner.close()
```

Sources: [examples/quickstart.py:57-62](), [test/test_documentation.py:75-85](), [docs/basics/getting-started.md:166-181]()

### Manual Training Loop (Act-Observe Pattern)

For more control, you can implement a custom training loop:

```python
# Create agent and environment separately
environment = Environment.create(
    environment='gym', level='CartPole-v1', max_episode_timesteps=500
)
agent = Agent.create(agent='ppo', environment=environment)

# Train for 100 episodes
for _ in range(100):
    states = environment.reset()
    terminal = False
    while not terminal:
        actions = agent.act(states=states)
        states, terminal, reward = environment.execute(actions=actions)
        agent.observe(terminal=terminal, reward=reward)

# Remember to close both
agent.close()
environment.close()
```

Sources: [test/test_documentation.py:95-109](), [docs/basics/getting-started.md:202-217]()

### Advanced: Act-Experience-Update Pattern

For maximum flexibility, Tensorforce offers an alternative interaction pattern:

```python
# Train for 100 episodes
for _ in range(100):
    # Record episode experience
    episode_states = list()
    episode_internals = list()
    episode_actions = list()
    episode_terminal = list()
    episode_reward = list()

    # Episode using independent-act and agent.initial_internals()
    states = environment.reset()
    internals = agent.initial_internals()
    terminal = False
    while not terminal:
        episode_states.append(states)
        episode_internals.append(internals)
        actions, internals = agent.act(states=states, internals=internals, independent=True)
        episode_actions.append(actions)
        states, terminal, reward = environment.execute(actions=actions)
        episode_terminal.append(terminal)
        episode_reward.append(reward)

    # Feed recorded experience to agent
    agent.experience(
        states=episode_states, internals=episode_internals, actions=episode_actions,
        terminal=episode_terminal, reward=episode_reward
    )
    
    # Perform update
    agent.update()
```

Sources: [test/test_examples.py:214-246](), [docs/basics/getting-started.md:219-250]()

### Evaluation

To evaluate your trained agent:

```python
# Evaluate for 100 episodes
sum_rewards = 0.0
for _ in range(100):
    states = environment.reset()
    internals = agent.initial_internals()
    terminal = False
    while not terminal:
        actions, internals = agent.act(
            states=states, internals=internals,
            independent=True, deterministic=True
        )
        states, terminal, reward = environment.execute(actions=actions)
        sum_rewards += reward

print('Mean episode reward:', sum_rewards / 100)
```

Sources: [test/test_examples.py:247-258](), [docs/basics/getting-started.md:254-271]()

## Quickstart Example

Here's a complete example that trains a PPO agent on the CartPole environment:

```python
from tensorforce import Runner

# OpenAI-Gym environment specification
environment = dict(environment='gym', level='CartPole-v1')

# PPO agent specification
agent = dict(
    agent='ppo',
    # Automatically configured network
    network='auto',
    # PPO optimization parameters
    batch_size=10, update_frequency=2, learning_rate=3e-4, multi_step=10,
    subsampling_fraction=0.33,
    # Reward estimation
    likelihood_ratio_clipping=0.2, discount=0.99, predict_terminal_values=False,
    # Baseline network and optimizer
    baseline=dict(type='auto', size=32, depth=1),
    baseline_optimizer=dict(optimizer='adam', learning_rate=1e-3, multi_step=10),
    # Preprocessing
    state_preprocessing='linear_normalization'
)

# Initialize the runner
runner = Runner(agent=agent, environment=environment, max_episode_timesteps=500)

# Train for 200 episodes
runner.run(num_episodes=200)
runner.close()
```

Sources: [examples/quickstart.py:16-62]()

## Saving and Loading Models

You can save and load your trained agents:

```python
# Save agent during training with a saver
agent = Agent.create(
    agent='ppo', environment=environment,
    saver=dict(directory='models', frequency=10, max_checkpoints=5)
)

# Or save explicitly
agent.save(directory='models', format='numpy')

# Load a saved agent
agent = Agent.load(directory='models', environment=environment)
```

Sources: [examples/quickstart.py:44-52](), [test/test_examples.py:673-686]()

## Next Steps

After getting comfortable with the basics, you can explore:

1. Different agent implementations like PPO, DQN, or A2C
2. Advanced environment configurations 
3. Custom network architectures
4. Optimizers and hyperparameter tuning
5. [Advanced features](#10) like action masking, parallel execution, and more

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [test/test_agents.py](test/test_agents.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)
- [test/test_reward_estimation.py](test/test_reward_estimation.py)
- [test/test_saving.py](test/test_saving.py)

</details>



This document provides a comprehensive overview of advanced features in the Tensorforce framework that extend beyond the basic usage patterns. These features enable more sophisticated control, optimization, and deployment of reinforcement learning agents. For basic functionality and getting started information, refer to the [Getting Started](#9) page.

## Agent Persistence

Tensorforce provides several methods for saving and loading trained agents, allowing you to persist your models for later use, evaluation, or deployment.

### Saving and Loading Formats

The framework supports multiple formats for saving agent states:

| Format | Description | Saves | Use Case |
|--------|-------------|-------|----------|
| `checkpoint` | TensorFlow native format | Full model state (default) | Complete model preservation |
| `numpy` | NumPy arrays | Weights only | Lightweight storage |
| `hdf5` | HDF5 format | Weights only | Compatibility with other frameworks |
| `saved-model` | TensorFlow SavedModel | Model for deployment | Production deployment |

### Auto-saving During Training

You can configure agents to automatically save checkpoints during training:

```python
Agent.create(
    agent='ppo',
    environment=environment,
    # Save model every 10 updates and keep the 5 most recent checkpoints
    saver=dict(
        directory='data/checkpoints',
        frequency=10,
        max_checkpoints=5
    )
)
```

### Manual Saving

Agents can be manually saved at any point:

```python
# Save with appended episode count
agent.save(directory='data/checkpoints', format='numpy', append='episodes')
```

### Loading Saved Agents

Loading agents is straightforward:

```python
# Load from checkpoint directory
agent = Agent.load(directory='data/checkpoints', environment=environment)

# Load specific format
agent = Agent.load(directory='data/checkpoints', format='numpy', environment=environment)
```

#### Advanced SavedModel Loading

The `saved-model` format allows deployment in production environments:

```python
import tensorflow as tf

# Load agent SavedModel
agent = tf.saved_model.load(export_dir='data/model')

# Use for inference
states = np.expand_dims(states, axis=0)  # Batch dimension
actions = agent.act(states, auxiliaries, deterministic=True)
actions = np.squeeze(actions, axis=0)  # Remove batch dimension
```

**Diagram: Agent Persistence Workflow**

```mermaid
flowchart TD
    subgraph "Agent Saving Process"
        A["Agent"] --> B{"Save Format"}
        B -->|"checkpoint"| C["Full TensorFlow Model\n(Default)"]
        B -->|"numpy"| D["Weight Arrays Only"]
        B -->|"hdf5"| E["Weight Arrays\n(HDF5 Format)"]
        B -->|"saved-model"| F["TensorFlow SavedModel\n(Deployment Ready)"]
        
        C --> G["agent.save()\nwith format='checkpoint'"]
        D --> H["agent.save()\nwith format='numpy'"]
        E --> I["agent.save()\nwith format='hdf5'"]
        F --> J["agent.save()\nwith format='saved-model'"]
        
        G --> K["Checkpoint Files\n(.index, .data)"]
        H --> L["NumPy Files\n(.npz)"]
        I --> M["HDF5 Files\n(.hdf5)"]
        J --> N["SavedModel\nDirectory Structure"]
        
        O["Optional Append\n'timesteps', 'episodes', 'updates'"] --> G
        O --> H
        O --> I
        O --> J
    end
    
    subgraph "Agent Loading Process"
        P["Agent.load()"] --> Q{"Format Specified?"}
        Q -->|"Yes"| R["Load Specific Format"]
        Q -->|"No"| S["Auto-detect Format"]
        
        R --> T["Create Agent\nwith Loaded Weights"]
        S --> T
        
        T --> U["Ready-to-use\nAgent"]
    end
```

Sources: [test/test_saving.py:65-146](), [docs/basics/features.md:94-130]()

## Reward Estimation

Tensorforce offers sophisticated reward estimation techniques that can significantly impact agent learning. These features allow you to customize how rewards are processed, returns are calculated, and advantages are estimated.

### Horizon Configuration

The horizon parameter defines how far into the future the agent looks when estimating rewards:

| Horizon Setting | Description |
|-----------------|-------------|
| Fixed integer (e.g., `3`) | Use a fixed number of steps |
| `'episode'` | Use the entire episode |

### Value Prediction Methods

Value prediction methods determine how the agent estimates future values:

| Method | Description |
|--------|-------------|
| `False` or `None` | No value prediction (use actual rewards only) |
| `'early'` | Predict values at the beginning of the horizon |
| `'late'` | Predict values at the end of the horizon |

### Advanced Configuration Options

```python
Agent.create(
    # ... other parameters ...
    reward_estimation=dict(
        horizon=10,                           # Look 10 steps ahead
        discount=0.99,                        # Discount factor
        predict_horizon_values='late',        # Predict values at horizon end
        predict_terminal_values=True,         # Predict values at episode end
        predict_action_values=True,           # Use action-value function (if applicable)
        estimate_advantage=True,              # Calculate advantage
        reward_processing=dict(               # Process raw rewards
            type='clipping', 
            lower=-1.0, 
            upper=1.0
        ),
        return_processing='batch_normalization',  # Process returns
        advantage_processing='batch_normalization'  # Process advantages
    )
)
```

**Diagram: Reward Estimation Process**

```mermaid
flowchart TD
    subgraph "Reward Estimation Configuration"
        A["Raw Rewards"] --> B["Reward Processing\n(Optional Clipping/Normalization)"]
        
        B --> C{"Horizon Setting"}
        C -->|"Fixed (e.g., 3)"| D["Fixed-length Look-ahead"]
        C -->|"'episode'"| E["Full Episode"]
        
        D --> F{"Value Prediction"}
        E --> F
        
        F -->|"None"| G["Use Raw Rewards Only"]
        F -->|"'early'"| H["Predict Values at\nHorizon Start"]
        F -->|"'late'"| I["Predict Values at\nHorizon End"]
        
        subgraph "Optional Features"
            J["Terminal Value\nPrediction"]
            K["Action Value\nPrediction"]
        end
        
        H --> L["Return Calculation"]
        I --> L
        G --> L
        J --> L
        K --> L
        
        L --> M["Return Processing\n(Optional Normalization)"]
        
        subgraph "Advantage Estimation (Optional)"
            M --> N["Baseline Value\nSubtraction"]
            N --> O["Advantage Processing\n(Optional Normalization)"]
        end
        
        O --> P["Final Advantage\nEstimate"]
        M --> Q["Final Return\nEstimate"]
    end
```

Sources: [test/test_reward_estimation.py:44-68](), [test/test_reward_estimation.py:148-192](), [test/test_reward_estimation.py:228-276]()

## Action Masking

Action masking allows you to dynamically restrict which actions an agent can take in a given state. This is particularly useful for environments where some actions may be invalid in certain states.

### Implementation

To implement action masking, your environment needs to provide an action mask along with the state. The mask should be a boolean array where `True` indicates that an action is available and `False` indicates it is unavailable.

```python
# In your environment's reset or execute method
states = {
    'state': actual_state_data,           # The actual state observation
    'action_mask': [True, False, True]    # Mask indicating valid actions
}
```

The mask should be named with the pattern `'ACTION_NAME_mask'`. With the default action name 'action', this would be `'action_mask'`.

### Example Environment With Action Masking

```python
class EnvironmentWithMasking(Environment):
    def states(self):
        # State specification (doesn't need to include the mask)
        return dict(type=int, shape=(), num_values=11)
    
    def actions(self):
        # Only discrete actions can be masked
        return dict(type=int, shape=(), num_values=3)
    
    def reset(self):
        self.state = np.random.randint(3, 7)
        # Create mask: action -1 invalid for state 0, action 1 invalid for state 10
        action_mask = np.asarray([self.state > 0, True, self.state < 10])
        # Return both state and mask
        return dict(state=self.state, action_mask=action_mask)
    
    def execute(self, actions):
        # Update state
        self.state += actions - 1
        # Generate new mask for updated state
        action_mask = np.asarray([self.state > 0, True, self.state < 10])
        # Return updated state, terminal flag, reward, and the new mask
        return dict(state=self.state, action_mask=action_mask), False, reward
```

Sources: [docs/basics/features.md:17-34](), [test/test_examples.py:269-329](), [test/test_documentation.py:354-370]()

## Environment Interaction

Tensorforce provides several advanced features for environment interaction that can improve training efficiency and handle complex scenarios.

### Abort-terminal Handling

Tensorforce distinguishes between genuine episode termination and episode abortion due to reaching a timestep limit:

| Terminal Value | Meaning |
|----------------|---------|
| `False` or `0` | Non-terminal state |
| `True` or `1`  | True terminal state |
| `2`            | Abort-terminal (episode reached timestep limit) |

When environments are created with `max_episode_timesteps`, they automatically return the appropriate terminal value.

### Parallel Environment Execution

There are several approaches to parallel environment execution:

1. **Local Batched Execution**:
   ```python
   runner = Runner(agent=agent, environment=environment, num_parallel=4)
   runner.run(num_episodes=100, batch_agent_calls=True)
   ```

2. **Multiprocessing Execution**:
   ```python
   runner = Runner(
       agent=agent, environment=environment, 
       num_parallel=4, remote='multiprocessing'
   )
   runner.run(num_episodes=100)
   ```

3. **Distributed Execution via Sockets**:
   ```python
   # Environment machines
   Environment.create(environment=environment, remote='socket-server', port=65432)
   
   # Agent machine
   runner = Runner(
       agent=agent, num_parallel=2, remote='socket-client', 
       host='127.0.0.1', port=65432
   )
   runner.run(num_episodes=100)
   ```

### Vectorized Environments

For environments that support it, vectorized execution can be more efficient than parallel execution:

```python
class VectorizedEnvironment(Environment):
    def is_vectorizable(self):
        return True  # Indicates that environment is vectorizable
        
    # Implementation needs to handle batched states/actions
    # See vectorized_environment example for details
```

**Diagram: Parallel Execution Architectures**

```mermaid
flowchart TD
    subgraph "Parallel Execution Options"
        A["Runner with num_parallel > 1"] --> B{"Execution Type"}
        
        B -->|"Local Batched"| C["Single Process\nBatched Agent Calls"]
        B -->|"Multiprocessing"| D["Multiple Processes\nShared Memory"]
        B -->|"Socket-based"| E["Distributed\nSocket Communication"]
        
        C --> F["Environment.execute()\nwith Batched Actions"]
        D --> G["Worker Processes\nfor Each Environment"]
        E --> H["Remote Environments\non Different Machines"]
        
        F --> I["Batched States\nand Rewards"]
        G --> J["States and Rewards\nvia Shared Memory"]
        H --> K["States and Rewards\nvia Socket"]
        
        I --> L["Agent.act()\nwith Batched States"]
        J --> L
        K --> L
    end
    
    subgraph "Vectorized Environment Alternative"
        M["Environment.is_vectorizable() = True"] --> N["Single Environment\nHandling Batched Data"]
        N --> O["Efficient Vector Operations\non Multiple States"]
        O --> P["Single Process\nNo Communication Overhead"]
    end
```

Sources: [docs/basics/features.md:11-13](), [docs/basics/features.md:38-78](), [test/test_examples.py:490-543](), [test/test_examples.py:954-1043]()

## Advanced Training Techniques

Tensorforce offers several advanced training techniques to enhance agent performance, monitoring, and deployment.

### TensorBoard Integration

You can monitor training progress with TensorBoard:

```python
Agent.create(
    # ... other parameters ...
    summarizer=dict(
        directory='data/summaries',
        # List of labels to track, or 'all'
        labels=['entropy', 'kl-divergence', 'loss', 'reward', 'update-norm']
    )
)
```

### Act-Experience-Update Interface

This alternative to the standard act-observe pattern gives more control over experience collection:

```python
# Record episode experience
episode_states = []
episode_internals = []
episode_actions = []
episode_terminal = []
episode_reward = []

# Episode using independent-act
states = environment.reset()
internals = agent.initial_internals()
terminal = False
while not terminal:
    episode_states.append(states)
    episode_internals.append(internals)
    actions, internals = agent.act(states=states, internals=internals, independent=True)
    episode_actions.append(actions)
    states, terminal, reward = environment.execute(actions=actions)
    episode_terminal.append(terminal)
    episode_reward.append(reward)

# Feed recorded experience to agent
agent.experience(
    states=episode_states, internals=episode_internals, actions=episode_actions,
    terminal=episode_terminal, reward=episode_reward
)
agent.update()
```

### Record & Pretrain

You can record agent interactions and use them to pretrain other agents:

```python
# Recording agent experiences
agent = Agent.create(
    agent='ppo', environment=environment,
    recorder=dict(directory='traces', start=0)  # Start recording from episode 0
)
runner.run(num_episodes=10)

# Pretrain a new agent on recorded experiences
new_agent = Agent.create(agent='ppo', environment=environment)
new_agent.pretrain(
    directory='traces',      # Directory with recorded traces
    num_iterations=30,       # Number of training iterations
    num_traces=1,            # Number of traces to use per iteration
    num_updates=1            # Number of updates per iteration
)
```

**Diagram: Act-Experience-Update vs Standard Workflow**

```mermaid
flowchart TD
    subgraph "Standard Act-Observe Pattern"
        A1["environment.reset()"] --> B1["agent.act(states)"]
        B1 --> C1["environment.execute(actions)"]
        C1 --> D1["agent.observe(terminal, reward)"]
        D1 -->|"Not Terminal"| B1
        D1 -->|"Terminal"| A1
    end
    
    subgraph "Act-Experience-Update Pattern"
        A2["Collect Episode Data"] --> B2["environment.reset()"]
        B2 --> C2["agent.initial_internals()"]
        C2 --> D2["agent.act(states, internals, independent=True)"]
        D2 --> E2["environment.execute(actions)"]
        E2 --> F2["Store states, internals, actions, terminal, reward"]
        F2 -->|"Not Terminal"| D2
        F2 -->|"Terminal"| G2["agent.experience(episode_data)"]
        G2 --> H2["agent.update()"]
        H2 -->|"Next Episode"| A2
    end
```

Sources: [docs/basics/features.md:135-145](), [docs/basics/features.md:149-158](), [test/test_examples.py:204-267](), [test/test_examples.py:545-656]()

## Multi-actor Environments

Tensorforce supports environments with multiple actors, allowing for scenarios with multiple agents interacting.

### Implementation

To create a multi-actor environment:

1. Implement the `num_actors()` method that returns the number of actors
2. Handle parallel indices in `reset()` and `execute()`
3. Return actor-specific states, actions, and rewards

```python
class MultiactorEnvironment(Environment):
    def num_actors(self):
        return 2  # Environment has 2 actors
    
    def reset(self):
        # Initialize parallel indices
        self._parallel_indices = np.arange(self.num_actors())
        # Initialize environment state and return per-actor states
        self._states = initial_state
        states = np.stack([per_actor_state_1, per_actor_state_2], axis=0)
        return self._parallel_indices.copy(), states
    
    def execute(self, actions):
        # Update environment state based on multiple actions
        # Return updated parallel indices and per-actor states, terminals, rewards
        terminal = np.stack([actor1_terminal, actor2_terminal], axis=0)
        self._parallel_indices = self._parallel_indices[~terminal]
        return self._parallel_indices.copy(), states, terminal, reward
```

Sources: [docs/basics/features.md:88-90](), [test/test_examples.py:419-488]()

## Summary

This document has covered the advanced features of the Tensorforce framework that enable sophisticated reinforcement learning applications:

1. **Agent Persistence** - Save and load agents in various formats
2. **Reward Estimation** - Configure how rewards are processed and returns estimated
3. **Action Masking** - Restrict available actions based on the environment state
4. **Environment Interaction** - Handle abort-terminals and parallel execution
5. **Advanced Training Techniques** - Use TensorBoard, alternative interfaces, and pretraining
6. **Multi-actor Environments** - Implement environments with multiple actors

These features provide the tools needed to design, train, evaluate, and deploy complex reinforcement learning systems beyond the basic capabilities covered in the getting started guide.