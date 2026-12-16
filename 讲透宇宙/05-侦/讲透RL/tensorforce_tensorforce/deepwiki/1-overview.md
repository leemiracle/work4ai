<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 1 Overview · fetched 2026-11-13 -->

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

