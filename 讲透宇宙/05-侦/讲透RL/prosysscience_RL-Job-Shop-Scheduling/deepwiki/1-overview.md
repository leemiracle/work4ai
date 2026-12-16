<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [ta01.gif](ta01.gif)

</details>



The RL-Job-Shop-Scheduling system implements a reinforcement learning (RL) approach to solve the Job Shop Scheduling (JSS) problem. This system uses Proximal Policy Optimization (PPO) with a masked action model to train an agent that can make efficient scheduling decisions. The repository contains both the RL implementation as well as alternative solution approaches for comparison.

For detailed information about the training system, see [Training System](#2). For environment details, see [Environment](#3). For model implementation, see [Models](#4).

## System Architecture

```mermaid
graph TD
    Main["main.py"] --> |"Training Loop"| PPO["PPO Trainer"]
    PPO --> |"Uses"| Model["FCMaskedActionsModelTF"]
    PPO --> |"Interacts with"| JSS["JSSEnv:jss-v1"]
    PPO --> |"Configured by"| Config["default_config.py"]
    PPO --> |"Logs with"| WandB["Weights & Biases"]
    PPO --> |"Uses"| Callbacks["CustomCallbacks.py"]
    JSS --> |"Wrapped by"| Wrappers["Environment Wrappers"]
    Wrappers --> MaxStep["MaxStepWrapper"]
    Wrappers --> BestActions["BestActionsWrapper"]
    
    Model --> |"Handles"| Masking["Action Masking"]
    
    Alternative["Alternative Approaches"] --> CP["CP.py/OR-Tools"]
    Alternative --> Rules["Dispatching Rules"]
    Rules --> FIFO["FIFO"]
    Rules --> MWTR["MWTR"]
    
    JSS --> |"Uses"| Buffer["PrioritizedReplayBuffer"]
```

Sources: [README.md:1-68](), [JSS/main.py]()

## Key Components

The system consists of the following key components:

| Component | Description | File Path |
|-----------|-------------|-----------|
| Main Training Loop | Orchestrates the training process using PPO | [JSS/main.py]() |
| FCMaskedActionsModelTF | Custom TensorFlow model that handles action masking | [JSS/models.py]() |
| JSSEnv | Custom environment that simulates the JSS problem | External repository - JSSEnv |
| PrioritizedReplayBuffer | Stores and prioritizes experiences based on TD error | [JSS/PrioritizedReplayBuffer.py]() |
| CustomCallbacks | Tracks metrics like makespan during training | [JSS/CustomCallbacks.py]() |
| Environment Wrappers | Modify the environment behavior (MaxStepWrapper, BestActionsWrapper) | [JSS/env_wrapper.py]() |
| Alternative Approaches | CP.py (Constraint Programming) and dispatching rules for comparison | [JSS/CP.py](), [JSS/dispatching_rules/]() |

Sources: [README.md:47-61]()

## Training Pipeline

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Model as "FCMaskedActionsModelTF"
    participant Env as "JSSEnv"
    participant Buffer as "PrioritizedReplayBuffer"
    participant Callbacks as "CustomCallbacks"
    participant WandB as "Weights & Biases"
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial observation
    
    loop Training Iteration
        Agent->>Model: Forward pass (observation, action_mask)
        Model->>Model: Apply action mask to logits
        Model->>Agent: Action probabilities
        Agent->>Env: Take action
        Env->>Env: Update schedule
        Env->>Agent: Next observation, reward, done
        Agent->>Buffer: Store experience
        
        alt Episode End
            Env->>Callbacks: on_episode_end()
            Callbacks->>Callbacks: Calculate make_span
            Callbacks->>Agent: Custom metrics
            Agent->>WandB: Log metrics
        end
        
        alt Training Update
            Agent->>Buffer: Sample batch
            Buffer->>Agent: Prioritized experiences
            Agent->>Model: Update model parameters
            Agent->>WandB: Log training metrics
        end
    end
```

Sources: [JSS/main.py](), [JSS/CustomCallbacks.py](), [JSS/PrioritizedReplayBuffer.py]()

## Model Architecture

```mermaid
graph TD
    Input["Input: Observation + Action Mask"] --> Split["Split Input"]
    Split --> |"Real Observation"| FCNet["Fully Connected Network"]
    Split --> |"Action Mask"| Mask["Action Masking Layer"]
    FCNet --> |"Raw Action Logits"| Mask
    Mask --> |"Masked Logits"| Output["Output: Action Probabilities"]
    FCNet --> |"State Value"| Value["Value Function"]
    
    subgraph FCMaskedActionsModelTF
        Split
        FCNet
        Mask
        Output
        Value
    end
```

Sources: [JSS/models.py]()

The model architecture is implemented in `FCMaskedActionsModelTF` and includes:

1. A fully connected network that processes the observation
2. An action masking mechanism that ensures only legal actions can be selected by setting illegal action logits to a large negative value
3. A value function that estimates the state value for critic-based learning

## Environment Structure

```mermaid
classDiagram
    class JSSEnv {
        +jobs
        +machines
        +current_time_step
        +next_time_step
        +reset()
        +step(action)
        +get_legal_actions()
        +render()
        -_increase_time_step()
        -_reward_scaler()
        -_is_done()
    }
    
    class MaxStepWrapper {
        +env
        +current_step
        +max_steps
        +reset()
        +step(action)
    }
    
    class BestActionsWrapper {
        +env
        +best_actions[]
        +current_actions[]
        +best_score
        +reset()
        +step(action)
    }
    
    JSSEnv <|-- MaxStepWrapper : wraps
    MaxStepWrapper <|-- BestActionsWrapper : wraps
```

Sources: [JSS/env_wrapper.py]()

The `JSS` environment is wrapped by two custom wrappers:
- `MaxStepWrapper`: Limits the maximum number of steps per episode
- `BestActionsWrapper`: Tracks and saves the best actions found during training

## Prioritized Replay Buffer

```mermaid
classDiagram
    class Experience {
        +step
        +error
        +current_state_value
        +state
        +action
        +reward
        +next_state
        +done
        +legal_actions
        +__init__()
        +__str__()
    }
    
    class PrioritizedReplayBuffer {
        +max_size
        +epsilon
        +alpha
        +beta
        +beta_step
        +count
        +priorities
        +experiences
        +__init__(max_size, epsilon, alpha, beta, beta_step)
        +_get_priority(error)
        +add(experience)
        +sample(batch_size)
        +update(idxes, errors)
        +__len__()
    }
    
    PrioritizedReplayBuffer -- Experience : contains
```

Sources: [JSS/PrioritizedReplayBuffer.py]()

The `PrioritizedReplayBuffer` stores experiences and prioritizes them based on their TD error, providing more efficient learning by sampling important experiences more frequently. It implements:

- Priority calculation based on TD error
- Experience storage and sampling
- Importance sampling weights to correct the bias introduced by non-uniform sampling

## Solution Approaches Comparison

```mermaid
graph LR
    JSS["Job Shop Scheduling Problem"] --> RL["Reinforcement Learning (main.py)"]
    JSS --> CP["Constraint Programming (CP.py)"]
    JSS --> DR["Dispatching Rules"]
    
    RL --> PPO["PPO Agent"]
    PPO --> Mask["Action Masking (FCMaskedActionsModelTF)"]
    PPO --> PER["PrioritizedReplayBuffer"]
    
    CP --> ORTools["OR-Tools Solver"]
    
    DR --> FIFO["FIFO Rule"]
    DR --> MWTR["MWTR Rule"]
```

Sources: [README.md:1-68](), [JSS/CP.py](), [JSS/dispatching_rules/]()

The system implements and compares three different approaches to solving the Job Shop Scheduling problem:

1. **Reinforcement Learning with PPO**: The main focus of the system, using action masking and prioritized experience replay
2. **Constraint Programming**: Using OR-Tools solver for exact solutions
3. **Dispatching Rules**: Traditional heuristic methods like FIFO and MWTR

## Dependencies and Requirements

The system requires the following key dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| Ray | Distributed computing framework | 1.1.0 |
| RLLib | Reinforcement learning library | (part of Ray) |
| TensorFlow | Neural network implementation | 2.2.1 |
| JSSEnv | Job Shop Scheduling environment | 1.0.0 |
| Weights & Biases | Logging and experiment tracking | 0.10.22 |
| Gym | Reinforcement learning environments | 0.18.0 |
| NumPy | Numerical computations | 1.18.5 |

Sources: [requirements.txt:1-107](), [README.md:25-43]()

## Getting Started

To get started with the RL-Job-Shop-Scheduling system:

1. Clone the repository:
   ```
   git clone https://github.com/prosysscience/JSS
   ```

2. Install the dependencies:
   ```
   cd JSS
   pip install -r requirements.txt
   ```

3. Run the main training script using PPO or compare with alternative approaches

Note: The repository has been tested on Ubuntu 18.04 and MacOS 10.15, with some users reporting difficulties on Windows.

Sources: [README.md:25-43]()

For detailed information about running experiments and tracking results, see [Experimental Results](#7).

---

