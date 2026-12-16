<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 6 Reinforcement Learning Agents · fetched 2026-12-07 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/dqn.py](agent/dqn.py)

</details>



## Purpose and Scope

This page documents the reinforcement learning agents implemented in the crypto-rl repository. These agents interact with the [Trading Environments](#4) to learn optimal trading strategies. The current implementation focuses on Deep Q-Network (DQN) agents with various enhancements. For information about the environments these agents interact with, see [Trading Environments](#4).

## Agent Architecture Overview

The reinforcement learning agents in crypto-rl are implemented by wrapping the Keras-RL API. The framework is designed to be extensible, with the current focus on DQN-based agents.

```mermaid
flowchart TD
    subgraph "Agent Implementation"
        DQNAgent["DQN Agent"]
        NN["Neural Networks"]
        Memory["Experience Replay"]
    end
    
    subgraph "Training Process"
        Training["Agent Training"]
        Checkpoint["Model Checkpoints"]
        Logging["Performance Logging"]
    end
    
    subgraph "Environment Interaction"
        Env["Gym Trading Environment"]
        Observations["State Observations"]
        Actions["Trading Actions"]
        Rewards["PnL Rewards"]
    end
    
    DQNAgent --> NN
    DQNAgent --> Memory
    DQNAgent --> Training
    Training --> Checkpoint
    Training --> Logging
    Env --> Observations
    Observations --> DQNAgent
    DQNAgent --> Actions
    Actions --> Env
    Env --> Rewards
    Rewards --> DQNAgent
```

Sources: [agent/dqn.py:13-76]()

## Agent Implementation

The primary agent implementation is the DQN (Deep Q-Network) agent, which includes several enhancements over the standard Q-learning approach. The `Agent` class in the repository serves as a wrapper around Keras-RL's DQNAgent, providing convenience methods for model creation, training, and testing.

```mermaid
classDiagram
    class Agent {
        +String name
        +env
        +model
        +memory
        +agent
        +neural_network_type
        +__init__(number_of_training_steps, gamma, load_weights, etc.)
        +create_model(name)
        +_create_cnn_model()
        +_create_mlp_model()
        +start()
    }
    
    class DQNAgent {
        +model
        +memory
        +enable_dueling_network
        +enable_double_dqn
        +fit()
        +test()
        +save_weights()
        +load_weights()
    }
    
    class SequentialMemory {
        +limit
        +window_length
    }
    
    Agent --> DQNAgent : uses
    Agent --> SequentialMemory : creates
```

Sources: [agent/dqn.py:13-76]()

### Key Features

The DQN implementation includes several advanced features that enhance learning efficiency and stability:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Dueling Architecture | Separates state value and action advantage estimation | Enabled via `enable_dueling_network=True` |
| Double Q-Learning | Uses separate networks for action selection and evaluation | Enabled via `enable_double_dqn=True` |
| Experience Replay | Stores and reuses past experiences to break correlations | Implemented with `SequentialMemory` |
| Target Network | Stabilizes learning by updating target values less frequently | Updated every 1000 steps |
| Epsilon-Greedy Exploration | Balances exploration and exploitation | Handled by Keras-RL |

Sources: [agent/dqn.py:59-69]()

## Neural Network Architectures

The agent supports two types of neural network architectures for function approximation: Convolutional Neural Network (CNN) and Multi-Layer Perceptron (MLP). Both networks take observations from the trading environment and output Q-values for each possible action.

### CNN Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(state observations)"] --> Conv1["Conv2D Layer\n5 filters, 10x1 kernel\nstride 5x1"]
    Conv1 --> Conv2["Conv2D Layer\n5 filters, 5x1 kernel\nstride 2x1"]
    Conv2 --> Conv3["Conv2D Layer\n5 filters, 4x1 kernel\nstride 2x1"]
    Conv3 --> Flatten["Flatten Layer"]
    Flatten --> Dense["Dense Layer\n256 units"]
    Dense --> Output["Output Layer\naction_space.n units"]
```

Sources: [agent/dqn.py:91-111]()

### MLP Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(state observations)"] --> Dense1["Dense Layer\n256 units"]
    Dense1 --> Dense2["Dense Layer\n256 units"]
    Dense2 --> Flatten["Flatten Layer"]
    Flatten --> Output["Output Layer\naction_space.n units"]
```

Sources: [agent/dqn.py:113-126]()

## Training and Testing Workflow

The agent's training and testing process is managed through the `start()` method, which handles both training and evaluation based on configuration.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Callbacks
    participant FileSystem
    
    Note over Agent: Initialize agent with parameters
    
    alt Load Weights
        Agent->>FileSystem: Load pre-trained weights
    end
    
    alt Training Mode
        Agent->>Callbacks: Setup checkpoints & logging
        Agent->>Environment: fit(environment, callbacks)
        loop For nb_steps
            Environment->>Agent: Provide observation
            Agent->>Agent: Select action (ε-greedy)
            Agent->>Environment: Take action
            Environment->>Agent: Return reward, next state
            Agent->>Agent: Store experience in memory
            Agent->>Agent: Sample batch from memory
            Agent->>Agent: Update Q-network
            
            alt Every target_model_update steps
                Agent->>Agent: Update target network
            end
            
            alt Every checkpoint interval
                Agent->>FileSystem: Save model checkpoint
            end
        end
        Agent->>FileSystem: Save final weights
    else Testing Mode
        Agent->>Environment: test(environment)
        loop For nb_episodes
            Environment->>Agent: Provide observation
            Agent->>Agent: Select best action
            Agent->>Environment: Take action
            Environment->>Agent: Return reward, next state
        end
    end
```

Sources: [agent/dqn.py:128-178]()

### Training Process

During training:
1. The agent interacts with the environment for the specified number of steps
2. Experiences are stored in the replay memory
3. The agent periodically samples batches from memory to update the Q-network
4. Model checkpoints are saved at regular intervals
5. Training logs are written to a JSON file
6. Final weights are saved upon completion

Sources: [agent/dqn.py:149-175]()

### Testing Process

During testing:
1. The agent loads pre-trained weights
2. It runs through a specified number of episodes
3. Actions are selected greedily (no exploration)
4. Results can be visualized if the `visualize` parameter is set to `True`

Sources: [agent/dqn.py:176-178]()

## Configuration Options

The `Agent` class accepts several parameters that allow for customization of the learning process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `number_of_training_steps` | Total number of steps for training | 1e5 |
| `gamma` | Discount factor for future rewards | 0.999 |
| `load_weights` | Whether to load pre-trained weights | False |
| `visualize` | Whether to visualize the environment | False |
| `dueling_network` | Use dueling network architecture | True |
| `double_dqn` | Use double DQN approach | True |
| `nn_type` | Neural network type ('mlp' or 'cnn') | 'mlp' |

Additional environment-specific parameters can be passed as keyword arguments to the constructor.

Sources: [agent/dqn.py:16-37]()

## Integration with Trading Environments

The agent is designed to work seamlessly with the Gym trading environments defined in the repository. The following diagram illustrates how the agent integrates with the trading environments:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Components"
        Agent["Agent Class\n(agent/dqn.py)"]
        DQNAgent["Keras-RL DQNAgent"]
        NNModels["Neural Network Models\n(CNN/MLP)"]
        Memory["Experience Replay\nSequentialMemory"]
    end
    
    subgraph "Trading Environment Components"
        GymEnv["Gym Trading Environment"]
        BaseEnv["BaseEnvironment"]
        MM["MarketMaker Environment"]
        TF["TrendFollowing Environment"]
        Broker["Broker System"]
    end
    
    subgraph "Training/Testing Flow"
        DataPipeline["Data Pipeline"]
        Features["Feature Extraction"]
        Rewards["Reward Calculation"]
        Actions["Action Mapping"]
    end
    
    Agent --> DQNAgent
    Agent --> NNModels
    Agent --> Memory
    DQNAgent --> GymEnv
    GymEnv --> BaseEnv
    BaseEnv --> MM
    BaseEnv --> TF
    MM --> Broker
    TF --> Broker
    GymEnv --> Features
    GymEnv --> Rewards
    Agent --> Actions
    Actions --> Broker
    DataPipeline --> Features
```

Sources: [agent/dqn.py:46-56](), [agent/dqn.py:166-178]()

## Usage Example

To create and train a DQN agent with the market maker environment:

1. Import the necessary modules
2. Create an agent instance with appropriate parameters
3. Call the `start()` method to begin training or testing

The agent will automatically handle the interaction with the environment, including:
- Converting observations to appropriate format for the neural network
- Selecting actions based on the learned policy
- Processing rewards and updating the Q-network
- Saving model checkpoints and weights

Sources: [agent/dqn.py:128-178]()

---

