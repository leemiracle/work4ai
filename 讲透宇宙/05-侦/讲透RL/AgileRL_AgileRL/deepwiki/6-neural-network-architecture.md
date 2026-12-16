<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 6 Neural Network Architecture · fetched 2026-11-13 -->

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/modules/base.py](agilerl/modules/base.py)
- [agilerl/modules/cnn.py](agilerl/modules/cnn.py)
- [agilerl/modules/mlp.py](agilerl/modules/mlp.py)
- [agilerl/modules/multi_input.py](agilerl/modules/multi_input.py)
- [agilerl/networks/actors.py](agilerl/networks/actors.py)
- [agilerl/networks/base.py](agilerl/networks/base.py)
- [agilerl/networks/q_networks.py](agilerl/networks/q_networks.py)
- [agilerl/typing.py](agilerl/typing.py)
- [agilerl/utils/evolvable_networks.py](agilerl/utils/evolvable_networks.py)
- [configs/training/bandit/neural_ucb_func_preserving.yaml](configs/training/bandit/neural_ucb_func_preserving.yaml)
- [configs/training/cqn_func_preserving.yaml](configs/training/cqn_func_preserving.yaml)
- [configs/training/dqn/dqn_func_preserving.yaml](configs/training/dqn/dqn_func_preserving.yaml)
- [configs/training/multi_agent/ippo_func_preserving.yaml](configs/training/multi_agent/ippo_func_preserving.yaml)
- [configs/training/multi_agent/maddpg_func_preserving.yaml](configs/training/multi_agent/maddpg_func_preserving.yaml)
- [configs/training/ppo/ppo_func_preserving.yaml](configs/training/ppo/ppo_func_preserving.yaml)
- [docs/evolvable_networks/index.rst](docs/evolvable_networks/index.rst)

</details>



AgileRL's neural network architecture system provides evolvable neural networks that can automatically adapt their structure and parameters during training through evolutionary hyperparameter optimization. This system forms the foundation for all reinforcement learning algorithms in AgileRL, enabling networks to grow, shrink, and modify their architectures based on performance feedback.

This page provides a high-level overview of the evolvable module and network system. For detailed information, refer to the child pages:
- [Evolvable Modules and Networks](#6.1) — Covers the `EvolvableModule` and `EvolvableNetwork` base classes, specific module implementations like `EvolvableMLP`, `EvolvableCNN`, `EvolvableLSTM`, and `EvolvableMultiInput`, and their mutation methods.
- [Q-Networks, Value Functions and Actors](#6.2) — Details the various Q-network and value network variants, deterministic and stochastic actors, and action distributions.
- [Custom Networks and MakeEvolvable](#6.3) — Explains how to use the `MakeEvolvable` wrapper for custom modules, and introduces dummy and GPT modules and agent wrappers.

## System Overview

The neural network architecture is built on a hierarchical foundation with `EvolvableModule` as the base class for all evolvable components, and `EvolvableNetwork` as the specialized base for complete neural networks used in RL algorithms.

### Core Architecture Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        EvolvableModule["EvolvableModule<br/>(agilerl/modules/base.py)"]
        EvolvableNetwork["EvolvableNetwork<br/>(agilerl/networks/base.py)"]
    end

    subgraph "Evolvable Modules"
        EvolvableMLP["EvolvableMLP<br/>(agilerl/modules/mlp.py)"]
        EvolvableCNN["EvolvableCNN<br/>(agilerl/modules/cnn.py)"]
        EvolvableLSTM["EvolvableLSTM<br/>(agilerl/modules/lstm.py)"]
        EvolvableMultiInput["EvolvableMultiInput<br/>(agilerl/modules/multi_input.py)"]
        EvolvableResNet["EvolvableResNet<br/>(agilerl/modules/resnet.py)"]
        EvolvableSimBa["EvolvableSimBa<br/>(agilerl/modules/simba.py)"]
    end

    subgraph "Network Types"
        QNetwork["QNetwork<br/>(agilerl/networks/q_networks.py)"]
        RainbowQNetwork["RainbowQNetwork<br/>(agilerl/networks/q_networks.py)"]
        ContinuousQNetwork["ContinuousQNetwork<br/>(agilerl/networks/q_networks.py)"]
        DeterministicActor["DeterministicActor<br/>(agilerl/networks/actors.py)"]
        StochasticActor["StochasticActor<br/>(agilerl/networks/actors.py)"]
        ValueNetwork["ValueNetwork<br/>(agilerl/networks/value_networks.py)"]
    end

    EvolvableModule --> EvolvableNetwork
    EvolvableModule --> EvolvableMLP
    EvolvableModule --> EvolvableCNN
    EvolvableModule --> EvolvableLSTM
    EvolvableModule --> EvolvableMultiInput
    EvolvableModule --> EvolvableResNet
    EvolvableModule --> EvolvableSimBa

    EvolvableNetwork --> QNetwork
    EvolvableNetwork --> RainbowQNetwork
    EvolvableNetwork --> ContinuousQNetwork
    EvolvableNetwork --> DeterministicActor
    EvolvableNetwork --> StochasticActor
    EvolvableNetwork --> ValueNetwork

    EvolvableMLP --> QNetwork
    EvolvableMLP --> DeterministicActor
    EvolvableCNN --> QNetwork
    EvolvableMultiInput --> QNetwork
```
Sources: [agilerl/modules/base.py:26-28](), [agilerl/networks/base.py:15-22](), [agilerl/networks/base.py:168-170](), [agilerl/networks/q_networks.py:22](), [agilerl/networks/actors.py:43](), [agilerl/modules/mlp.py:13](), [agilerl/modules/cnn.py:16](), [agilerl/modules/multi_input.py:72]()

### Network Component Structure

Each `EvolvableNetwork` follows a consistent encoder-head architecture pattern where observations are processed through an encoder to produce latent features, which are then processed by specialized heads for different tasks.

```mermaid
graph LR
    subgraph "Network Architecture Pattern"
        Input["Observation Input<br/>(TorchObsType)"]
        Encoder["Encoder<br/>(EvolvableModule)"]
        Latent["Latent Features<br/>(latent_dim)"]
        Head["Head Network<br/>(head_net)"]
        Output["Network Output<br/>(actions/values)"]
    end

    Input --> Encoder
    Encoder --> Latent
    Latent --> Head
    Head --> Output

    subgraph "Encoder Types"
        CNN["EvolvableCNN<br/>(image inputs)"]
        MLP["EvolvableMLP<br/>(vector inputs)"]
        MultiInput["EvolvableMultiInput<br/>(dict/tuple inputs)"]
        LSTM["EvolvableLSTM<br/>(sequential inputs)"]
        SimBa["EvolvableSimBa<br/>(vector inputs)"]
        ResNet["EvolvableResNet<br/>(image inputs)"]
    end

    subgraph "Head Types"
        QHead["Q-Value Head<br/>(discrete actions)"]
        ActorHead["Actor Head<br/>(continuous actions)"]
        ValueHead["Value Head<br/>(state values)"]
    end
```
Sources: [agilerl/networks/base.py:177-183](), [agilerl/networks/q_networks.py:103-114](), [agilerl/networks/actors.py:166]()

## Evolvability System

The core innovation of AgileRL's architecture is the mutation system that allows networks to evolve their structure during training. This is implemented through the `@mutation` decorator and specialized mutation methods. For details, see [Evolvable Modules and Networks](#6.1).

### Mutation Types and Methods

The `mutation` decorator [agilerl/modules/base.py:30-65]() registers a method as a mutation function of a specific type. This signals that the module should be recreated after the function has been called.

| Mutation Type | Purpose | Example Methods |
|---------------|---------|-----------------|
| `MutationType.LAYER` | Add/remove entire layers | `add_layer()`, `remove_layer()` |
| `MutationType.NODE` | Modify layer sizes | `add_node()`, `remove_node()`, `add_latent_node()` |
| `MutationType.ACTIVATION` | Change activation functions | `change_activation()` |

The mutation system automatically tracks which methods were applied and recreates networks with preserved parameters using `EvolvableModule.preserve_parameters()` [agilerl/modules/base.py:669-689]().
Sources: [agilerl/modules/base.py:30-65](), [agilerl/modules/base.py:669-689]()

## Network Type Categories

AgileRL provides a range of pre-built evolvable networks tailored for common reinforcement learning tasks. For details, see [Q-Networks, Value Functions and Actors](#6.2).

### Value-Based Networks

Used for algorithms like DQN, Rainbow DQN, and TD3 critics:

- **`QNetwork`**: Basic Q-value estimation for discrete action spaces [agilerl/networks/q_networks.py:22-133]()
- **`RainbowQNetwork`**: Distributional Q-learning with dueling architecture and noisy networks [agilerl/networks/q_networks.py:142-309]()
- **`ContinuousQNetwork`**: Q-value estimation for continuous action spaces (state-action pairs) [agilerl/networks/q_networks.py:312-448]()

### Policy Networks

Used for actor-critic and policy gradient algorithms:

- **`DeterministicActor`**: Outputs deterministic actions (DDPG, TD3) [agilerl/networks/actors.py:43-259]()
- **`StochasticActor`**: Outputs action distributions with sampling capabilities (PPO, SAC) [agilerl/networks/actors.py:262-476]()

### Value Networks

- **`ValueNetwork`**: Outputs a single value given an observation (PPO, bandit algorithms) [agilerl/networks/value_networks.py:16-133]()

### Encoder Modules

Automatically selected based on observation space:

- **`EvolvableMLP`**: For vector observations [agilerl/modules/mlp.py:13-289]()
- **`EvolvableCNN`**: For image observations [agilerl/modules/cnn.py:16-608]()
- **`EvolvableMultiInput`**: For dict/tuple observation spaces [agilerl/modules/multi_input.py:72-490]()
- **`EvolvableLSTM`**: For sequential/recurrent processing [agilerl/modules/lstm.py:16-289]()
- **`EvolvableSimBa`**: For vector observations, using a SimBa architecture [agilerl/modules/simba.py:16-225]()
- **`EvolvableResNet`**: For image observations, using a ResNet architecture [agilerl/modules/resnet.py:16-286]()
Sources: [agilerl/networks/q_networks.py:22-448](), [agilerl/networks/actors.py:43-476](), [agilerl/modules/mlp.py:13-289](), [agilerl/modules/cnn.py:16-608](), [agilerl/modules/multi_input.py:72-490]()

## Configuration and Initialization

Networks are configured through standardized config objects and automatically adapt to environment observation and action spaces.

```python
# Example network initialization pattern
from gymnasium.spaces import Box, Discrete
from agilerl.networks.q_networks import QNetwork
from agilerl.modules.configs import MlpNetConfig

# Assuming env.observation_space and env.action_space are defined
# For example:
# env = gym.make("CartPole-v1")

network = QNetwork(
    observation_space=env.observation_space,
    action_space=env.action_space,
    encoder_config=MlpNetConfig(hidden_size=[64, 64]),
    head_config=MlpNetConfig(hidden_size=[32]),
    latent_dim=32,
    device="cuda"
)
```
The system automatically:
- Selects appropriate encoder architecture based on `observation_space` [agilerl/networks/base.py:200-263]()
- Configures output dimensions based on `action_space` [agilerl/networks/actors.py:159-164]()
- Sets up mutation methods for evolutionary optimization [agilerl/modules/base.py:30-65]()
- Handles parameter preservation during network recreation [agilerl/modules/base.py:669-689]()
Sources: [agilerl/networks/base.py:177-263](), [agilerl/utils/evolvable_networks.py:206-215](), [agilerl/typing.py:44]()

## Integration with RL Algorithms

The evolvable networks integrate seamlessly with AgileRL's algorithm implementations through the `EvolvableAlgorithm` base class. Each algorithm maintains multiple networks (e.g., actor, critic, target networks) that can all evolve independently or together during training.

The mutation and recreation system ensures that:
- Network architectures can change during training
- Parameters are preserved across structural changes [agilerl/networks/base.py:50-61]()
- Multiple networks in an algorithm can share architectural mutations [agilerl/networks/base.py:151-164]()
- Evolution is guided by performance feedback from the training process
Sources: [agilerl/networks/base.py:168-170](), [agilerl/modules/base.py:106-137]()

---

