<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 3 Agents · fetched 2026-11-13 -->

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

