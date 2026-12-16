<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 6 Common Components and Utilities · fetched 2026-12-07 -->

# Common Components and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_mountain_car/src/loops.py](02_mountain_car/src/loops.py)
- [02_mountain_car/src/momentum_agent.py](02_mountain_car/src/momentum_agent.py)
- [02_mountain_car/src/random_agent.py](02_mountain_car/src/random_agent.py)
- [02_mountain_car/src/sarsa_agent.py](02_mountain_car/src/sarsa_agent.py)
- [04_lunar_lander/src/config.py](04_lunar_lander/src/config.py)
- [04_lunar_lander/src/evaluation.py](04_lunar_lander/src/evaluation.py)
- [04_lunar_lander/src/model_factory.py](04_lunar_lander/src/model_factory.py)
- [04_lunar_lander/src/utils.py](04_lunar_lander/src/utils.py)
- [04_lunar_lander/src/viz.py](04_lunar_lander/src/viz.py)

</details>



This page documents the shared components, utilities, and design patterns used across the different environments in the hands-on-rl repository. Rather than reinventing the wheel for each new environment, the codebase leverages common abstractions and utilities to maintain consistency and reduce code duplication.

For environment-specific implementations, see the respective wiki pages for [Taxi Environment (Q-Learning)](#2), [Mountain Car Environment (SARSA)](#3), [Cart Pole Environment (Q-Learning)](#4), and [Lunar Lander Environment (Policy Gradients)](#5).

## Agent Interface

All reinforcement learning agents in the repository follow a consistent interface pattern, regardless of the specific algorithm implemented.

```mermaid
classDiagram
    class BaseAgent {
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class RandomAgent {
        -env
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class MomentumAgent {
        -env
        -valley_position
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class SarsaAgent {
        -env
        -q_table
        -alpha
        -gamma
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
        -_init_q_table() : np.array
        -_discretize_state(state) : np.array
    }
    
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- MomentumAgent
    BaseAgent <|-- SarsaAgent
```

Sources: [02_mountain_car/src/random_agent.py:1-22](), [02_mountain_car/src/momentum_agent.py:1-29](), [02_mountain_car/src/sarsa_agent.py:1-60]()

The `BaseAgent` interface requires two principal methods:

1. `get_action(state, epsilon)`: Determines the next action based on the current state and an exploration parameter
2. `update_parameters(state, action, reward, next_state, epsilon)`: Updates the agent's internal parameters based on the transition

Each agent implements these methods differently:
- `RandomAgent`: Selects actions randomly without considering the state
- `MomentumAgent`: Uses a simple rule-based policy based on car velocity
- `SarsaAgent`: Implements the SARSA algorithm with a Q-table for action selection and parameter updates

## Training and Evaluation Loops

The codebase provides standardized training and evaluation loops that work with any agent implementing the `BaseAgent` interface.

```mermaid
flowchart TD
    subgraph "train(agent, env, n_episodes, epsilon)"
        A["Initialize metrics"] --> B["For each episode"]
        B --> C["Reset environment"]
        C --> D["For each step"]
        D --> E["Get action from agent"]
        E --> F["Take step in environment"]
        F --> G["Update agent parameters"]
        G --> H["Update metrics"]
        H --> I{"Episode done?"}
        I -->|"No"| D
        I -->|"Yes"| J["Update episode metrics"]
        J --> K{"All episodes done?"}
        K -->|"No"| B
        K -->|"Yes"| L["Return metrics"]
    end
    
    subgraph "evaluate(agent, env, n_episodes, epsilon)"
        M["Similar flow to train()\nbut may skip parameter updates"]
    end
```

Sources: [02_mountain_car/src/loops.py:6-50](), [02_mountain_car/src/loops.py:53-92](), [04_lunar_lander/src/evaluation.py:7-40]()

Key features of these loops:

- **Training Loop**: 
  - Executes episodes, collecting rewards and other metrics
  - Handles dynamically changing exploration rate (epsilon)
  - Updates agent parameters during training

- **Evaluation Loop**: 
  - Similar to training but typically runs with fixed parameters
  - May or may not update agent parameters (depending on implementation)
  - Used to assess final performance or during hyperparameter tuning

Both loops return metrics that can be used for performance evaluation and visualization.

## Utility Functions

The codebase contains various utility functions that provide common functionality across different environments.

```mermaid
graph TD
    subgraph "Agent Management"
        A["get_agent_id"] --> B["Generate unique agent ID"]
        C["get_model_path"] --> D["Get save path for model"]
    end
    
    subgraph "Training Utilities"
        E["set_seed"] --> F["Set random seeds for reproducibility"]
        G["get_logger"] --> H["Get TensorBoard logger"]
    end
    
    subgraph "Model Utilities"
        I["get_model"] --> J["Create neural network model"]
        K["get_num_model_parameters/count_parameters"] --> L["Count trainable parameters"]
    end
    
    subgraph "Visualization"
        M["make_video"] --> N["Record agent performance"]
        O["show_video"] --> P["Display agent performance"]
    end
```

Sources: [04_lunar_lander/src/utils.py:18-72](), [04_lunar_lander/src/model_factory.py:7-42](), [04_lunar_lander/src/viz.py:13-69]()

Key utility functions include:

- **Agent Management**:
  - `get_agent_id`: Generates a unique ID for each new agent
  - `get_model_path`: Determines where to save model artifacts

- **Training Utilities**:
  - `set_seed`: Ensures reproducibility by setting random seeds across libraries
  - `get_logger`: Creates a TensorBoard logger for tracking metrics

- **Model Utilities**:
  - `get_model`: Factory function to create neural network models with configurable architectures
  - `get_num_model_parameters`/`count_parameters`: Counts trainable parameters in a model

- **Visualization**:
  - `make_video`: Records a video of an agent's performance
  - `show_video`: Displays an agent's performance in real-time

## Configuration Management

The codebase uses a consistent approach to configuration management across environments.

```mermaid
graph TB
    subgraph "Configuration Structure"
        A["config.py"] --> B["Define directory constants"]
        B --> C["SAVED_AGENTS_DIR"]
        B --> D["TENSORBOARD_LOG_DIR"]
        A --> E["Create directories if they don't exist"]
    end
    
    subgraph "Configuration Usage"
        F["Other modules"] --> G["Import constants from config.py"]
        G --> H["Use constants for file paths"]
        H --> I["Consistent file structure across environments"]
    end
```

Sources: [04_lunar_lander/src/config.py:1-21](), [04_lunar_lander/src/utils.py:11-72]()

Key aspects of configuration management:

- **Directory Constants**: 
  - `SAVED_AGENTS_DIR`: Directory for saving trained agents
  - `TENSORBOARD_LOG_DIR`: Directory for TensorBoard logs
  
- **Directory Creation**: 
  - Directories are created if they don't exist
  - Ensures consistent file structure across runs

- **Path Generation**:
  - Functions like `get_model_path` use these constants to generate appropriate paths
  - Promotes consistency in how files are organized and accessed

## Baseline Agents

The repository includes baseline agents that provide reference implementations and performance benchmarks.

```mermaid
graph LR
    subgraph "Baseline Agents"
        A["RandomAgent"] --> B["Selects actions randomly"]
        C["MomentumAgent"] --> D["Simple rule-based policy"]
    end
    
    subgraph "Purpose"
        E["Performance baseline"] --> F["Compare against learning agents"]
        G["Debugging"] --> H["Verify environment setup"]
        I["Sanity check"] --> J["Confirm learning agents outperform baselines"]
    end
```

Sources: [02_mountain_car/src/random_agent.py:1-22](), [02_mountain_car/src/momentum_agent.py:1-29]()

Key baseline agents:

- **RandomAgent**: 
  - Selects actions randomly from the action space
  - Provides a lower bound on expected performance
  
- **MomentumAgent**:
  - Uses a simple rule-based policy (e.g., accelerate in direction of current velocity)
  - Demonstrates how domain knowledge can be encoded into a policy

These baselines serve as:
1. Performance benchmarks for learning agents
2. Sanity checks for environment setup
3. Debugging tools when learning agents fail

## Model Building Utilities

For environments that use function approximation with neural networks, the codebase provides utilities for model creation and management.

```mermaid
graph TD
    subgraph "Model Factory"
        A["get_model"] --> B["Create neural network with configurable architecture"]
        B --> C["Linear model if no hidden layers"]
        B --> D["Multi-layer perceptron with hidden layers"]
    end
    
    subgraph "Model Analysis"
        E["count_parameters"] --> F["Count trainable parameters in model"]
        G["get_num_model_parameters"] --> F
    end
```

Sources: [04_lunar_lander/src/model_factory.py:7-42](), [04_lunar_lander/src/utils.py:60-62]()

Key model utilities:

- **Model Creation**:
  - `get_model`: Factory function that creates neural networks with configurable architectures
  - Supports both linear models and multi-layer perceptrons
  - Configurable hidden layer sizes

- **Model Analysis**:
  - `count_parameters`/`get_num_model_parameters`: Counts trainable parameters in a model
  - Useful for understanding model complexity

## Training and Evaluation Utilities

For more detailed information about training and evaluation utilities specific to each environment, see [Training and Evaluation Utilities](#6.1).

Sources: [02_mountain_car/src/loops.py:6-107](), [04_lunar_lander/src/evaluation.py:7-40]()

## Development Environment Setup

For information about setting up the development environment for all projects, see [Development Environment Setup](#6.2).

---

