<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 2 Core Components · fetched 2026-11-13 -->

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

