<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 4 Examples · fetched 2026-11-13 -->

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

