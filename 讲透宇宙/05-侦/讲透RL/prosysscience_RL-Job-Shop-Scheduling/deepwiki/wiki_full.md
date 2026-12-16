# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [JSS/main.py](JSS/main.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [ta01.gif](ta01.gif)

</details>



This page provides a comprehensive overview of the RL-Job-Shop-Scheduling system architecture, explaining how different components interact to solve the Job Shop Scheduling (JSS) problem using reinforcement learning. It covers the high-level structure, core components, and data flow patterns that enable the system to train an agent for making efficient scheduling decisions.

For details about the training process itself, see [Training System](#2).

## High-Level Architecture

High Level System Architecture Diagram
```mermaid
graph TD
    MainFunc["main.py:train_func()"] --> |"Training Loop"| PPOTrainer["PPOTrainer"]
    PPOTrainer --> |"Uses"| FCModel["FCMaskedActionsModelTF"]
    PPOTrainer --> |"Interacts with"| JSSEnv["JSSEnv:jss-v1"]
    PPOTrainer --> |"Configured by"| DefaultConfig["default_config"]
    PPOTrainer --> |"Logs with"| WandB["wandb.log()"]
    PPOTrainer --> |"Uses"| CustomCB["CustomCallbacks"]
    JSSEnv --> |"Wrapped by"| EnvWrappers["Environment Wrappers"]
    EnvWrappers --> MaxStepW["MaxStepWrapper"]
    EnvWrappers --> BestActionsW["BestActionsWrapper"]
    
    FCModel --> |"Handles"| ActionMasking["Action Masking"]
    
    JSSEnv --> |"Uses"| PRBuffer["PrioritizedReplayBuffer"]
```

The architecture consists of several key components that work together:
- The main training function `train_func()` orchestrates the entire training process
- A `PPOTrainer` from Ray RLlib handles the reinforcement learning algorithm implementation
- A custom `FCMaskedActionsModelTF` model handles action masking to prevent illegal actions
- The `JSSEnv` environment simulates the Job Shop Scheduling problem
- Environment wrappers modify the environment's behavior for training
- `CustomCallbacks` track metrics during training
- `PrioritizedReplayBuffer` optimizes experience sampling

Sources: [JSS/main.py:60-157](), [README.md:46-62]()

## Core Components

### Training System

The training system orchestrates the learning process:

1. **Main Training Loop** (`train_func()`): Initializes the system, sets up configuration, and runs the training loop.

2. **PPO Trainer**: Ray RLlib's `PPOTrainer` class implements the Proximal Policy Optimization algorithm.

3. **Configuration**: Default parameters for training are defined in the `default_config` dictionary.

Training System Components
```mermaid
graph TD
    MainFunc["main.py:train_func()"] --> DefaultConfig["default_config"]
    DefaultConfig --> |"Configures"| PPOTrainer["PPOTrainer"]
    MainFunc --> |"Creates"| PPOTrainer
    PPOTrainer --> |"Trains"| FCModel["FCMaskedActionsModelTF"]
    PPOTrainer --> |"Updates based on"| CustomCB["CustomCallbacks"]
    PPOTrainer --> |"Logs to"| WandBLog["wandb.log()"]
```

Sources: [JSS/main.py:61-104](), [JSS/main.py:147-153]()

Key configuration parameters for the PPO trainer:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| env | Environment ID | 'JSSEnv:jss-v1' |
| framework | ML framework | 'tf' |
| num_gpus | Number of GPUs | 1 |
| train_batch_size | Batch size for training | cpu_count * 4 * 704 |
| sgd_minibatch_size | Minibatch size for SGD | 33000 |
| rollout_fragment_length | Fragment length for rollouts | 704 |
| num_sgd_iter | Number of SGD iterations | 12 |
| lr | Learning rate | 0.0006861 |
| gamma | Discount factor | 1.0 |
| lambda | GAE parameter | 1.0 |
| vf_loss_coeff | Value function loss coefficient | 0.7918 |

Sources: [JSS/main.py:62-102]()

### Model Architecture

The model architecture centers around the `FCMaskedActionsModelTF` class, a custom TensorFlow model that implements action masking to prevent illegal actions during training.

Model Architecture Diagram
```mermaid
graph TD
    InputNode["Input: Observation + Action Mask"] --> SplitNode["Split Input"]
    SplitNode --> |"Observation"| FCNetNode["fcnet_hiddens layers"]
    SplitNode --> |"action_mask"| MaskNode["tf.where() masking"]
    FCNetNode --> |"Raw Logits"| MaskNode
    MaskNode --> |"Masked Logits"| OutputNode["Action Probabilities"]
    FCNetNode --> |"Value"| ValueNode["Value Function"]
    
    subgraph FCMaskedActionsModelTF
        SplitNode
        FCNetNode
        MaskNode
        OutputNode
        ValueNode
    end
```

The model separates the observation from the action mask in the input. The observation is processed through fully connected layers defined by `fcnet_hiddens` to produce raw action logits. The action mask is then applied using `tf.where(tf.math.equal(action_mask, 0), tf.float32.min, logits)` to prevent illegal actions by setting their probabilities to negative infinity. The model also outputs a value function for critic-based learning.

Sources: [JSS/__pycache__/models.cpython-37.pyc]()

The model is configured in `main.py`:

```python
config['model'] = {
    "fcnet_activation": "relu",
    "custom_model": "fc_masked_model_tf",
    'fcnet_hiddens': [config['layer_size'] for k in range(config['layer_nb'])],
    "vf_share_layers": False,
}
```

Sources: [JSS/main.py:114-119]()

### Environment

The environment system implements the Job Shop Scheduling problem as a reinforcement learning environment:

Environment Structure Diagram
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
    
    JSSEnv <-- MaxStepWrapper : wraps
    MaxStepWrapper <-- BestActionsWrapper : wraps
```

The environment components include:

1. **JSSEnv**: The base environment that simulates the Job Shop Scheduling problem. It maintains the state of jobs, machines, and time steps, and provides methods for taking actions and receiving rewards.

2. **MaxStepWrapper**: Wraps the base environment to limit the maximum number of steps per episode.

3. **BestActionsWrapper**: Tracks the best actions found during training to maintain the best solution.

The environment is configured in `main.py`:

```python
config['env_config'] = {
    'env_config': {'instance_path': config['instance_path']}
}
```

Sources: [README.md:50-61](), [JSS/main.py:120-122]()

### Utilities

The system includes additional utility components that support the training process:

Utilities Diagram
```mermaid
classDiagram
    class CustomCallbacks {
        +on_episode_end(worker, base_env, policies, episode)
    }
    
    class PrioritizedReplayBuffer {
        +size
        +priorities
        +experiences
        +epsilon
        +alpha
        +beta
        +beta_step
        +add(experience)
        +sample(batch_size)
        +update(idxes, errors)
    }
    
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
    }
    
    PrioritizedReplayBuffer --> Experience : contains
```

1. **CustomCallbacks**: Implements the `on_episode_end()` method to track metrics like `make_span` during training. These metrics are stored in the `custom_metrics` dictionary of the episode.

2. **PrioritizedReplayBuffer**: Stores experiences and prioritizes them based on their TD error for more efficient learning. The buffer provides methods for adding experiences, sampling batches with prioritization, and updating priorities.

3. **Experience**: A data class that stores all relevant information about a single interaction with the environment, including state, action, reward, next state, and legal actions.

Sources: [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc]()

## Training Pipeline

Training Pipeline Sequence Diagram
```mermaid
sequenceDiagram
    participant MainFunc as "main.py:train_func()"
    participant PPOTrainer as "PPOTrainer"
    participant FCModel as "FCMaskedActionsModelTF"
    participant JSSEnv as "JSSEnv"
    participant PRBuffer as "PrioritizedReplayBuffer"
    participant CustomCB as "CustomCallbacks"
    participant WandB as "wandb"
    
    MainFunc->>PPOTrainer: Initialize with config
    MainFunc->>ModelCatalog: Register FCMaskedActionsModelTF
    PPOTrainer->>JSSEnv: Reset environment
    JSSEnv->>PPOTrainer: Initial observation
    
    loop Training Iteration
        PPOTrainer->>FCModel: Forward pass (observation, action_mask)
        FCModel->>FCModel: Apply tf.where(math.equal()) to mask actions
        FCModel->>PPOTrainer: Action probabilities
        PPOTrainer->>JSSEnv: Take action
        JSSEnv->>JSSEnv: Update schedule
        JSSEnv->>PPOTrainer: Next observation, reward, done
        PPOTrainer->>PRBuffer: Store experience
        
        alt Episode End
            JSSEnv->>CustomCB: on_episode_end()
            CustomCB->>CustomCB: Calculate make_span
            CustomCB->>PPOTrainer: Custom metrics
            PPOTrainer->>WandB: wandb.log(log)
        end
        
        alt Training Update
            PPOTrainer->>PRBuffer: Sample batch
            PRBuffer->>PPOTrainer: Prioritized experiences
            PPOTrainer->>FCModel: Update model parameters
            PPOTrainer->>WandB: wandb.log(log)
        end
    end
```

The training pipeline illustrates the flow of data and control during the training process:

1. Initialization: The main function initializes the PPO trainer and registers the custom model.
2. Environment interaction: The agent interacts with the environment, taking actions and receiving observations and rewards.
3. Action masking: The model applies action masking to prevent illegal actions.
4. Experience storage: Experiences are stored in the prioritized replay buffer.
5. Metric tracking: Custom callbacks track metrics like makespan at the end of episodes.
6. Model updates: The PPO trainer updates the model's parameters using the sampled experiences.
7. Logging: Training metrics are logged to Weights & Biases for monitoring.

Sources: [JSS/main.py:146-154](), [JSS/__pycache__/CustomCallbacks.cpython-37.pyc]()

## Data Flow

The system components exchange various types of data during training:

| Component | Receives | Produces |
|-----------|----------|----------|
| PPOTrainer | Observations, rewards, done signals | Actions, policy updates |
| FCMaskedActionsModelTF | Observations, action masks | Action probabilities, value estimations |
| JSSEnv | Actions | Observations, rewards, done signals, legal actions |
| CustomCallbacks | Episode data | Metrics (make_span) |
| PrioritizedReplayBuffer | Experiences | Batched experiences for training |

The data flow starts with the environment providing observations and legal actions. The model uses these to select actions, which are then sent back to the environment. The environment updates its state and returns new observations, rewards, and done signals. This cycle continues until an episode ends, at which point the custom callbacks calculate metrics like makespan. Throughout this process, experiences are stored in the prioritized replay buffer and sampled for training the model.

Sources: [JSS/main.py:60-157](), [JSS/__pycache__/models.cpython-37.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc]()

## System Configuration

The system is configured through various parameters defined in the `default_config` dictionary in `main.py`. Key configuration aspects include:

1. **Environment**: The environment is configured with the path to the JSS instance file.
2. **Model**: The model architecture is configured with the number and size of hidden layers.
3. **Training**: Parameters like learning rate, batch size, and discount factor control the training process.
4. **Scheduling**: The system is set to train for a fixed amount of time defined by `time_total_s`.

The configuration is designed to be flexible, allowing users to tune parameters for different JSS problems and training requirements.

Sources: [JSS/main.py:62-102](), [JSS/main.py:120-142]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/default_config.py](JSS/default_config.py)
- [JSS/main.py](JSS/main.py)

</details>



## Purpose and Scope

The Training System is the core component that implements the reinforcement learning approach to solving the Job Shop Scheduling (JSS) problem. This document details how the system configures and uses Proximal Policy Optimization (PPO) to train an agent capable of making efficient scheduling decisions. 

This page focuses specifically on the training framework and process, including:
- The overall training architecture
- Configuration of the PPO trainer
- The main training loop implementation
- Integration with Ray for distributed training
- Weights & Biases (wandb) for experiment tracking

For details about the specific training loop, see [Main Training Loop](#2.1). For information about the environment being trained on, see [Environment](#3).

## Training System Architecture

The Training System orchestrates the entire reinforcement learning process for solving the Job Shop Scheduling problem. It handles the configuration of hyperparameters, initialization of the training environment, model setup, and execution of the training loop.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Training System"
        TR["train_func()"] --> |"initializes"| CONFIG["Configuration"]
        TR --> |"initializes"| RAY["Ray"]
        TR --> |"registers"| MODEL["FCMaskedActionsModelTF"]
        TR --> |"creates"| PPO["PPOTrainer"]
        TR --> |"logs to"| WANDB["Weights & Biases"]
        
        CONFIG --> PPO
        MODEL --> PPO
        
        PPO --> |"trains on"| ENV["JSSEnv"]
        PPO --> |"uses"| CB["CustomCallbacks"]
        
        ENV --> |"provides observations"| PPO
        PPO --> |"takes actions"| ENV
        ENV --> |"provides rewards"| PPO
        
        CB --> |"calculates metrics"| WANDB
    end
    
    style TR fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PPO fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [JSS/main.py:61-158]()

### Training Process Flow

```mermaid
sequenceDiagram
    participant TF as train_func()
    participant W as wandb
    participant R as Ray
    participant MC as ModelCatalog
    participant PPO as PPOTrainer
    participant ENV as JSSEnv

    TF->>W: wandb.init(config=default_config)
    TF->>R: ray.init()
    TF->>TF: Set random seeds
    TF->>W: Extract config from wandb.config
    TF->>MC: Register FCMaskedActionsModelTF
    TF->>TF: Setup model and environment config
    TF->>TF: Setup learning rate & entropy schedules
    TF->>PPO: Create PPOTrainer(config)
    
    loop while training time limit not reached
        TF->>PPO: trainer.train()
        PPO->>ENV: Interact with environment
        ENV->>PPO: Provide observations, rewards
        PPO->>PPO: Update policy
        PPO->>TF: Return training results
        TF->>W: Log results to wandb
    end
```

Sources: [JSS/main.py:61-158]()

## PPO Training Configuration

The Training System uses a comprehensive configuration setup that defines the hyperparameters for the PPO algorithm, environment settings, and model architecture. The configuration is initialized with default values and can be tracked and modified through Weights & Biases.

### Key Configuration Parameters

| Parameter Category | Key Parameters | Description |
|---|---|---|
| **Environment** | `env`, `num_envs_per_worker` | Specification of the JSS environment and parallel environments per worker |
| **Model** | `layer_size`, `layer_nb`, `custom_model` | Neural network architecture parameters |
| **PPO Algorithm** | `lr`, `clip_param`, `vf_clip_param`, `kl_target` | Core PPO hyperparameters |
| **Training Process** | `num_workers`, `train_batch_size`, `sgd_minibatch_size` | Parameters controlling the training process |
| **Schedules** | `lr_schedule`, `entropy_coeff_schedule` | Learning rate and entropy coefficient decay schedules |

The default configuration is defined in the `train_func()` function:

```python
default_config = {
    'env': 'JSSEnv:jss-v1',
    'seed': 0,
    'framework': 'tf',
    'log_level': 'WARN',
    'num_gpus': 1,
    'instance_path': 'instances/ta41',
    # Many more parameters...
}
```

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

### Configuration Setup Process

```mermaid
flowchart TD
    A["Initialize default_config"] --> B["Initialize wandb with config"]
    B --> C["Extract config from wandb.config"]
    C --> D["Register custom model"]
    D --> E["Setup model configuration"]
    E --> F["Setup environment configuration"]
    F --> G["Apply common config"]
    G --> H["Setup learning rate schedule"]
    H --> I["Setup entropy coefficient schedule"]
    I --> J["Create PPOTrainer with final config"]
```

Sources: [JSS/main.py:104-148]()

## Main Training Loop

The main training loop is implemented in the `train_func()` function in `main.py`. It initializes the training environment, sets up the PPO trainer, and runs the training iterations while logging results to Weights & Biases.

### Key Components of Training Loop

```mermaid
graph TD
    subgraph "Main Training Loop"
        INIT["Initialize environment & trainer"] --> TRAIN["Run trainer.train()"]
        TRAIN --> PROCESS["Process training results"]
        PROCESS --> LOG["Log to wandb"]
        LOG --> CHECK["Check time limit"]
        CHECK -->|"Not reached"| TRAIN
        CHECK -->|"Reached"| END["End training"]
    end
```

Sources: [JSS/main.py:147-155]()

The core training loop executes the `trainer.train()` method repeatedly until a time limit is reached. After each training iteration, the results are processed and logged to Weights & Biases:

```python
while start_time + stop['time_total_s'] > time.time():
    result = trainer.train()
    result = wandb_tune._clean_log(result)
    log, config_update = _handle_result(result)
    wandb.log(log)
```

Sources: [JSS/main.py:149-154]()

## Integration with Ray and Weights & Biases

The Training System leverages two key external systems:

1. **Ray** - For distributed training across multiple workers
2. **Weights & Biases** - For experiment tracking and visualization

### Ray Integration

Ray is initialized at the beginning of the training process to enable distributed training. The PPO trainer is created using Ray's RLlib framework, which handles the distribution of training across multiple workers.

```python
ray.init()
# ... configuration setup ...
trainer = PPOTrainer(config=config)
```

Sources: [JSS/main.py:105](), [JSS/main.py:148]()

### Weights & Biases Integration

Weights & Biases (wandb) is used for experiment tracking and visualization. The system initializes wandb with the configuration parameters, and logs training results after each iteration:

```python
wandb.init(config=default_config)
# ... training loop ...
wandb.log(log)
```

The `_handle_result` function processes the training results before logging them to wandb, separating configuration updates from metrics:

```mermaid
flowchart TD
    A["Training result"] --> B["_handle_result()"]
    B --> C["Extract config updates"]
    B --> D["Extract metrics"]
    C --> E["Update wandb.config"]
    D --> F["Log metrics with wandb.log()"]
```

Sources: [JSS/main.py:38-58](), [JSS/main.py:104](), [JSS/main.py:153]()

## Model Registration and Configuration

The Training System registers a custom model, `FCMaskedActionsModelTF`, which is specially designed to handle action masking for the JSS problem:

```python
ModelCatalog.register_custom_model("fc_masked_model_tf", FCMaskedActionsModelTF)

config['model'] = {
    "fcnet_activation": "relu",
    "custom_model": "fc_masked_model_tf",
    'fcnet_hiddens': [config['layer_size'] for k in range(config['layer_nb'])],
    "vf_share_layers": False,
}
```

This model configuration specifies:
- ReLU activation function
- Custom model class for action masking
- Network architecture with configurable layer size and depth
- Separate networks for policy and value function

Sources: [JSS/main.py:112-119]()

---

# Page: Main Training Loop

# Main Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/main.py](JSS/main.py)

</details>



## Purpose and Scope

This document explains the main training loop implementation in the RL-Job-Shop-Scheduling system. The training loop is responsible for configuring, initializing, and executing the reinforcement learning training process using Proximal Policy Optimization (PPO) to solve Job Shop Scheduling problems. 

For information about the configuration parameters used in the training system, see [Configuration](#2.2). For details about the custom callbacks used during training, see [Callbacks System](#2.3).

## Overview of the Training Process

The main training loop is implemented in `main.py` and coordinates the entire training process, from initialization to execution and result logging.

```mermaid
flowchart TD
    A["Initialize Training Environment"] --> B["Configure PPO Parameters"]
    B --> C["Register Custom Model"]
    C --> D["Create PPO Trainer"]
    D --> E["Training Loop"]
    E -->|"Until time limit"| F["Run Training Iteration"]
    F --> G["Process Results"]
    G --> H["Log Metrics to WandB"]
    H --> E
    E -->|"Time limit reached"| I["End Training"]
```

Sources: [JSS/main.py:61-157]()

## Initialization Process

The training process begins with initializing various components required for reinforcement learning training:

```mermaid
sequenceDiagram
    participant WandB as "WandB"
    participant Ray as "Ray Distributed Framework"
    participant Seed as "Random Seeds"
    participant ModelCatalog as "ModelCatalog"
    participant Config as "Configuration"
    participant PPO as "PPO Trainer"

    Config->>WandB: Initialize with default_config
    Config->>Ray: Initialize distributed framework
    Config->>Seed: Set random seeds (TensorFlow, NumPy, Python)
    Config->>ModelCatalog: Register FCMaskedActionsModelTF model
    Config->>Config: Set up model and environment config
    Config->>Config: Apply learning rate and entropy schedules
    Config->>PPO: Create PPO trainer with final config
```

Sources: [JSS/main.py:103-148]()

## Default Configuration

The training loop uses a comprehensive default configuration that specifies parameters for the PPO algorithm, environment, neural network model, and more. Key configuration parameters include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Environment | `'env': 'JSSEnv:jss-v1'`, `'instance_path': 'instances/ta41'` | Specifies the JSS environment and problem instance to solve |
| Hardware | `'num_gpus': 1`, `'num_workers': mp.cpu_count()` | Hardware resources for training |
| PPO Algorithm | `'gamma': 1.0`, `'clip_param': 0.541`, `'lambda': 1.0` | Core PPO algorithm parameters |
| Network | `'layer_nb': 2`, `'layer_size': 319` | Neural network architecture |
| Learning | `'lr': 0.0006861`, `'lr_start': 0.0006861`, `'lr_end': 0.00007783` | Learning rate and schedule |
| Batching | `'train_batch_size': mp.cpu_count() * 4 * 704`, `'sgd_minibatch_size': 33000` | Data batch sizes for training |
| Exploration | `'entropy_coeff': 0.0002458`, `'entropy_start': 0.0002458`, `'entropy_end': 0.002042` | Exploration control parameters |

Sources: [JSS/main.py:62-102]()

## Model and Environment Configuration

After initializing WandB and Ray, the training loop configures the neural network model and JSS environment:

```mermaid
graph TD
    subgraph "Model Configuration"
        A1["Register Custom Model<br>FCMaskedActionsModelTF"]
        A2["Configure Neural Network<br>- Activation: ReLU<br>- Hidden layers: layer_size × layer_nb<br>- Value function: Separate network"]
    end

    subgraph "Environment Configuration"
        B1["Set JSS Environment<br>- Instance path: From config"]
    end
    
    subgraph "Schedule Configuration"
        C1["Learning Rate Schedule<br>- Start: lr_start<br>- End: lr_end<br>- Duration: 15M steps"]
        C2["Entropy Coefficient Schedule<br>- Start: entropy_start<br>- End: entropy_end<br>- Duration: 15M steps"]
    end
    
    A1 --> A2
    A2 --> B1
    B1 --> C1
    C1 --> C2
```

Sources: [JSS/main.py:112-141]()

## The Core Training Loop

The actual training loop is implemented as a time-based loop that runs for a specified duration (10 minutes by default):

```mermaid
flowchart LR
    A["Initialize PPOTrainer"] --> B{"Time<br>limit<br>reached?"}
    B -->|"No"| C["Run trainer.train()"]
    C --> D["Process result metrics"]
    D --> E["Log metrics to WandB"]
    E --> B
    B -->|"Yes"| F["End training"]
```

Sources: [JSS/main.py:149-155]()

## Integration with WandB

The training loop uses Weights & Biases (WandB) for experiment tracking. Results from each training iteration are processed and logged to WandB:

```mermaid
flowchart TD
    A["Training iteration result"] --> B["Clean log<br>with _clean_log"]
    B --> C["Process with _handle_result"]
    C --> D["Extract metrics<br>for logging"]
    C --> E["Extract config<br>updates"]
    D --> F["Log metrics<br>to WandB"]
```

Sources: [JSS/main.py:38-58](), [JSS/main.py:150-154]()

## Component Interactions in the Training Loop

The following diagram illustrates how the different components of the system interact within the main training loop:

```mermaid
graph TD
    subgraph "Main Training Loop"
        A["train_func()"]
        B["PPOTrainer"]
        C["FCMaskedActionsModelTF"]
        D["JSSEnv:jss-v1"]
        E["CustomCallbacks"]
        F["WandB"]
    end
    
    A -->|"Creates"| B
    B -->|"Uses"| C
    B -->|"Interacts with"| D
    B -->|"Registers"| E
    E -->|"Calculates metrics"| B
    B -->|"Results"| A
    A -->|"Logs metrics"| F
    
    subgraph "Configuration"
        G["default_config"]
        H["wandb.config"]
    end
    
    G -->|"Initialize"| H
    H -->|"Configure"| A
```

Sources: [JSS/main.py:61-157]()

## Learning Rate and Entropy Coefficient Schedules

The training loop implements linear schedules for both the learning rate and entropy coefficient:

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        A1["Start: lr_start<br>(0.0006861)"] -->|"Linear decay"| A2["End: lr_end<br>(0.00007783)"]
    end
    
    subgraph "Entropy Coefficient Schedule"
        B1["Start: entropy_start<br>(0.0002458)"] -->|"Linear increase"| B2["End: entropy_end<br>(0.002042)"]
    end
    
    C["Schedule Duration: 15M steps"]
    
    C --> A1
    C --> B1
```

Sources: [JSS/main.py:129-133]()

## Code Flow Execution

The overall execution flow of the training system starts from the main script:

```mermaid
graph TD
    A["__main__"] -->|"Calls"| B["train_func()"]
    B -->|"1. Initialize"| C["WandB + Ray"]
    C -->|"2. Register model"| D["ModelCatalog.register_custom_model"]
    D -->|"3. Configure"| E["Set model and env config"]
    E -->|"4. Create trainer"| F["PPOTrainer"]
    F -->|"5. Train in loop"| G["trainer.train()"]
    G -->|"6. Log results"| H["wandb.log()"]
    G -->|"Repeat until timeout"| G
```

Sources: [JSS/main.py:160-161](), [JSS/main.py:149-154]()

## Stopping Criteria

The training process runs for a fixed amount of time (10 minutes by default) rather than for a fixed number of iterations or until convergence:

```mermaid
graph LR
    A["start_time = time.time()"] --> B["stop = {'time_total_s': 10 * 60}"]
    B --> C{"time.time() < start_time + stop['time_total_s']?"}
    C -->|"Yes"| D["Run training iteration"]
    D --> C
    C -->|"No"| E["End training"]
```

Sources: [JSS/main.py:143-154]()

## Key Components

The main training loop integrates several key components:

1. **PPOTrainer**: The core reinforcement learning algorithm implementation from Ray RLlib
2. **FCMaskedActionsModelTF**: Custom neural network model that handles action masking
3. **JSSEnv**: Custom environment that simulates the Job Shop Scheduling problem
4. **CustomCallbacks**: Tracks custom metrics like makespan during training
5. **WandB**: Used for experiment tracking and visualization

Each component plays a specific role in the training process, with the `main.py` script orchestrating their interactions.

Sources: [JSS/main.py:13-15](), [JSS/main.py:112](), [JSS/main.py:126](), [JSS/main.py:148-154]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/default_config.py](JSS/default_config.py)
- [JSS/main.py](JSS/main.py)

</details>



This page documents the configuration parameters for the RL-Job-Shop-Scheduling training system, including hyperparameters for Proximal Policy Optimization (PPO) and environment settings. Proper configuration is critical for effective training and optimal scheduling performance.

For information about how these parameters are used in the training loop, see [Main Training Loop](#2.1). For details about the model being configured, see [FCMaskedActionsModelTF](#4.1).

## Configuration Sources

The configuration is defined in two primary places in the codebase:

1. `main.py` - Contains the primary `default_config` dictionary used throughout the system
2. `default_config.py` - Contains an alternative baseline configuration

The system primarily uses the configuration from `main.py`. These parameters are loaded into Weights & Biases (wandb) for experiment tracking and then applied to the PPO trainer.

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Configuration Flow

The following diagram illustrates how configuration parameters flow through the system:

```mermaid
flowchart TD
    DefaultConfig["default_config\nDictionary in main.py"]
    WandBInit["wandb.init()\nConfiguration tracking"]
    ConfigObj["wandb.config\nRuntime Configuration"]
    
    DefaultConfig --> |Passed to| WandBInit
    WandBInit --> |Creates| ConfigObj
    
    ConfigObj --> |Configures| ModelReg["ModelCatalog.register_custom_model()\nRegister FCMaskedActionsModelTF"]
    ConfigObj --> |Builds| ModelConfig["model Dictionary\nNeural Network Configuration"]
    ConfigObj --> |Builds| EnvConfig["env_config Dictionary\nEnvironment Configuration"]
    
    ModelConfig --> |Added to| FinalConfig["Final Configuration"]
    EnvConfig --> |Added to| FinalConfig
    ConfigObj --> |Base settings for| FinalConfig
    
    FinalConfig --> |Creates| LRSchedule["Learning Rate Schedule"]
    FinalConfig --> |Creates| EntropySchedule["Entropy Coefficient Schedule"]
    
    FinalConfig --> |Passed to| PPOTrainer["PPOTrainer(config=config)\nPPO Training Process"]
```

Sources: [JSS/main.py:104-128](), [JSS/main.py:148-150]()

## Configuration Categories

The configuration parameters are organized into several logical categories:

```mermaid
graph TD
    Config["Configuration System"]
    Config --> TrainingParams["Training Parameters"]
    Config --> EnvParams["Environment Parameters"]
    Config --> ModelParams["Model Parameters"]
    Config --> OptParams["Optimization Parameters"]
    Config --> HardwareParams["Hardware Utilization"]
    Config --> ScheduleParams["Parameter Schedules"]
    
    TrainingParams --> PPO["PPO Parameters\nclip_param, vf_clip_param"]
    TrainingParams --> RL["General RL Parameters\ngamma, lambda, entropy_coeff"]
    
    EnvParams --> EnvID["Environment ID\nJSSEnv:jss-v1"]
    EnvParams --> Instance["Instance Path\nJSS Problem Definition"]
    
    ModelParams --> Architecture["Network Structure\ncustom_model, vf_share_layers"]
    ModelParams --> Layers["Layer Configuration\nlayer_size, layer_nb"]
    
    OptParams --> BatchSizes["Batch Configuration\ntrain_batch_size, sgd_minibatch_size"]
    OptParams --> Training["Training Process\nnum_sgd_iter, batch_mode"]
    
    ScheduleParams --> LR["Learning Rate Schedule\nlr_start, lr_end"]
    ScheduleParams --> Entropy["Entropy Schedule\nentropy_start, entropy_end"]
    
    HardwareParams --> Compute["Compute Resources\nnum_gpus, num_workers"]
    HardwareParams --> Parallelism["Parallelism Settings\nnum_envs_per_worker"]
```

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Core PPO Parameters

These parameters control the core aspects of the Proximal Policy Optimization algorithm:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `clip_param` | 0.541 | PPO clipping parameter for limiting policy update size |
| `vf_clip_param` | 26 | Value function clipping parameter |
| `num_sgd_iter` | 12 | Number of SGD iterations per training batch |
| `vf_loss_coeff` | 0.7918 | Value function loss coefficient in total loss |
| `kl_coeff` | 0.496 | Initial coefficient for KL divergence |
| `kl_target` | 0.05047 | Target KL divergence threshold |
| `use_critic` | True | Whether to use a critic (value function) |
| `use_gae` | True | Whether to use Generalized Advantage Estimation |
| `gamma` | 1.0 | Discount factor for future rewards |
| `lambda` | 1.0 | GAE lambda parameter for advantage estimation |
| `entropy_coeff` | 0.0002458 | Coefficient for entropy regularization |

Sources: [JSS/main.py:82-92](), [JSS/main.py:95-98]()

## Learning Rate and Entropy Scheduling

The system implements schedules for both learning rate and entropy coefficient:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lr` | 0.0006861 | Initial learning rate |
| `lr_start` | 0.0006861 | Starting learning rate for schedule |
| `lr_end` | 0.00007783 | Ending learning rate for schedule |
| `entropy_coeff` | 0.0002458 | Initial entropy coefficient |
| `entropy_start` | 0.0002458 | Starting entropy coefficient for schedule |
| `entropy_end` | 0.002042 | Ending entropy coefficient for schedule |

The schedules are configured as follows:

```mermaid
graph LR
    Start["Start (Step 0)"] --> |"lr_start=0.0006861"| Mid["Training Progress"] --> |"Linear Decay"| End["End (Step 15M)\nlr_end=0.00007783"]
    Start2["Start (Step 0)"] --> |"entropy_start=0.0002458"| Mid2["Training Progress"] --> |"Linear Increase"| End2["End (Step 15M)\nentropy_end=0.002042"]
```

The schedule definitions in code:
```
lr_schedule = [[0, lr_start], [15000000, lr_end]]
entropy_coeff_schedule = [[0, entropy_start], [15000000, entropy_end]]
```

Sources: [JSS/main.py:79-81](), [JSS/main.py:89-92](), [JSS/main.py:129-133]()

## Neural Network Model Configuration

The neural network architecture is configured through these parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `layer_size` | 319 | Size of each hidden layer |
| `layer_nb` | 2 | Number of hidden layers |
| `model.custom_model` | "fc_masked_model_tf" | Custom model class identifier |
| `model.fcnet_activation` | "relu" | Activation function for hidden layers |
| `model.vf_share_layers` | False | Whether policy and value functions share layers |

The model parameters are structured as follows:

```mermaid
graph TD
    ModelConfig["model Dictionary"]
    ModelConfig --> CustomModel["custom_model\nfc_masked_model_tf"]
    ModelConfig --> Activation["fcnet_activation\nrelu"]
    ModelConfig --> Hiddens["fcnet_hiddens\nArray of layer_size values"]
    ModelConfig --> VFShare["vf_share_layers\nFalse"]
    
    LayerSize["layer_size\n319"] --> |"Used to build"| Hiddens
    LayerNB["layer_nb\n2"] --> |"Determines array length"| Hiddens
```

Sources: [JSS/main.py:78](), [JSS/main.py:114-119]()

## Batch Size and Training Process Configuration

Parameters controlling the training process and batch sizes:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `train_batch_size` | Equal to `sgd_minibatch_size` | Total size of training batches |
| `sgd_minibatch_size` | 33000 | Size of minibatches for SGD updates |
| `rollout_fragment_length` | 704 | Length of trajectories collected per worker |
| `num_envs_per_worker` | 4 | Number of environments per worker process |
| `batch_mode` | "truncate_episodes" | How to build batches from rollouts |
| `shuffle_sequences` | True | Whether to shuffle sequences in training data |
| `grad_clip` | None | Gradient clipping value (None = no clipping) |

The relationship between batch size parameters:

```mermaid
graph TD
    TrainBatch["train_batch_size"] --> |"Equals"| SGDMinibatch["sgd_minibatch_size\n33000"]
    
    Workers["num_workers\nCPU count"] --> |"Impacts total samples"| TrainBatch
    RolloutLength["rollout_fragment_length\n704"] --> |"Samples per worker"| TrainBatch
    EnvsPerWorker["num_envs_per_worker\n4"] --> |"Environments per worker"| TrainBatch
    
    EffectiveBatch["Effective Batch Size"] --> |"Formula"| Calculation["num_workers × num_envs_per_worker × rollout_fragment_length"]
```

Sources: [JSS/main.py:72-77](), [JSS/main.py:93-94](), [JSS/main.py:127]()

## Environment Configuration

Parameters for configuring the Job Shop Scheduling environment:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `env` | "JSSEnv:jss-v1" | Environment identifier |
| `instance_path` | "instances/ta41" | Path to JSS problem instance file |
| `metrics_smoothing_episodes` | 2000 | Number of episodes for metric smoothing |

The environment configuration is structured as follows:

```mermaid
graph TD
    EnvConfig["env_config Dictionary"]
    EnvConfig --> InnerConfig["env_config\nNested Dictionary"]
    InnerConfig --> InstancePath["instance_path\nJSS Problem File"]
    
    Config["Main Configuration"] --> |"Configures"| EnvID["env\nJSSEnv:jss-v1"]
    Config --> |"Configures"| MetricsSmoothing["metrics_smoothing_episodes\n2000"]
    Config --> |"Populates"| EnvConfig
```

Sources: [JSS/main.py:63-64](), [JSS/main.py:68-70](), [JSS/main.py:120-122]()

## Hardware and Parallelism Configuration

Parameters controlling hardware utilization and parallelism:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_gpus` | 1 | Number of GPUs to use |
| `num_workers` | CPU count | Number of worker processes |
| `num_envs_per_worker` | 4 | Number of environments per worker |
| `framework` | "tf" | Deep learning framework (TensorFlow) |
| `_fake_gpus` | False | Whether to use fake GPUs for testing |

Sources: [JSS/main.py:66-67](), [JSS/main.py:72-73](), [JSS/main.py:77](), [JSS/main.py:102]()

## Other Configuration Parameters

Additional configuration parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `seed` | 0 | Random seed for reproducibility |
| `log_level` | "WARN" | Logging verbosity level |
| `observation_filter` | "NoFilter" | Type of observation filtering |
| `simple_optimizer` | False | Whether to use a simpler optimizer |

Sources: [JSS/main.py:64-65](), [JSS/main.py:99-101]()

## Parameter Modification During Runtime

Several parameters are modified during initialization:

1. The learning rate schedule is created based on `lr_start` and `lr_end`
2. The entropy coefficient schedule is created based on `entropy_start` and `entropy_end`
3. Temporary parameters are removed before training:
   - `instance_path`
   - `layer_size`
   - `layer_nb`
   - `lr_start`
   - `lr_end`
   - `entropy_start`
   - `entropy_end`

Sources: [JSS/main.py:129-141]()

## Stopping Criteria

Training terminates after a specific time duration:

```python
stop = {
    "time_total_s": 10 * 60,  # 10 minutes
}
```

The training loop checks this stopping condition before each iteration.

Sources: [JSS/main.py:143-145](), [JSS/main.py:149]()

---

# Page: Callbacks System

# Callbacks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/CustomCallbacks.py](JSS/CustomCallbacks.py)
- [JSS/__pycache__/CustomCallbacks.cpython-38.pyc](JSS/__pycache__/CustomCallbacks.cpython-38.pyc)
- [JSS/env/__pycache__/JSS.cpython-38.pyc](JSS/env/__pycache__/JSS.cpython-38.pyc)
- [JSS/main.py](JSS/main.py)

</details>



## Purpose

The Callbacks System provides a mechanism to track custom metrics during the training of the reinforcement learning agent for Job Shop Scheduling. The system specifically focuses on capturing the **makespan** (total completion time) of scheduling solutions, which is a critical performance indicator. This document describes how the custom callbacks are implemented and integrated with Ray RLlib's training pipeline.

## CustomCallbacks Implementation

The core component is the `CustomCallbacks` class defined in [JSS/CustomCallbacks.py:9-20](), which extends Ray RLlib's `DefaultCallbacks` class.

```mermaid
classDiagram
    DefaultCallbacks <|-- CustomCallbacks
    class "DefaultCallbacks" {
        +on_episode_start()
        +on_episode_step()
        +on_episode_end()
        +on_train_result()
    }
    class "CustomCallbacks" {
        +__init__(legacy_callbacks_dict)
        +on_episode_end(worker, base_env, policies, episode, **kwargs)
    }
```

The key functionality is implemented in the `on_episode_end` method:

```python
def on_episode_end(self, worker: "RolloutWorker", base_env: BaseEnv,
                   policies: Dict[PolicyID, Policy],
                   episode: MultiAgentEpisode, **kwargs):
    env = base_env.get_unwrapped()[0]
    if env.last_time_step != float('inf'):
        episode.custom_metrics['make_span'] = env.last_time_step
```

This method:
1. Retrieves the unwrapped environment instance
2. Checks if the environment's `last_time_step` is a valid value (not infinity)
3. If valid, adds the value to the episode's custom metrics under the key 'make_span'

Sources: [JSS/CustomCallbacks.py:14-20]()

## Integration with Training Pipeline

The callback is registered in the training configuration within the `train_func` function in main.py:

```python
config['callbacks'] = CustomCallbacks
```

This simple line makes the PPO trainer use the `CustomCallbacks` during the training process, enabling metric collection.

Sources: [JSS/main.py:126]()

## Callback Data Flow

The following sequence diagram illustrates how makespan data flows through the system:

```mermaid
sequenceDiagram
    participant "PPOTrainer" as PPO
    participant "JSSEnv" as JSS
    participant "CustomCallbacks" as CB
    participant "Weights & Biases" as WB
    
    PPO->>JSS: Execute episode
    JSS->>JSS: Update last_time_step
    
    Note over PPO,CB: At episode end
    PPO->>CB: on_episode_end(worker, base_env, policies, episode)
    CB->>JSS: get_unwrapped()[0]
    JSS->>CB: Return environment instance
    CB->>CB: Add make_span to episode.custom_metrics
    
    Note over PPO,WB: After training iteration
    PPO->>WB: Log metrics including make_span via wandb.log()
```

Sources: [JSS/CustomCallbacks.py:14-20](), [JSS/main.py:150-154]()

## Metrics Logging Implementation

The metrics captured by the callback system are processed and logged to Weights & Biases:

```python
result = trainer.train()
result = wandb_tune._clean_log(result)
log, config_update = _handle_result(result)
wandb.log(log)
```

The `_handle_result` function processes the training results, preparing them for logging to WandB, including the custom metrics added by the callbacks system.

Sources: [JSS/main.py:150-153]()

## System Context

The Callbacks System is integrated with other components of the training framework:

```mermaid
flowchart TD
    subgraph "Training System"
        Main["main.py"]
        Config["Training Config"]
        PPO["PPOTrainer"]
        CB["CustomCallbacks"]
    end
    
    subgraph "Environment"
        JSS["JSSEnv"]
    end
    
    subgraph "Monitoring"
        WandB["Weights & Biases"]
    end
    
    Main -->|"Configures"| Config
    Config -->|"config['callbacks'] = CustomCallbacks"| PPO
    PPO -->|"Trains on"| JSS
    PPO -->|"Uses"| CB
    CB -->|"Gets makespan from"| JSS
    PPO -->|"Returns results"| Main
    Main -->|"Logs to"| WandB
```

Sources: [JSS/main.py:126](), [JSS/main.py:150-154](), [JSS/CustomCallbacks.py:9-20]()

## Makespan Metric Importance

The makespan metric (`env.last_time_step`) represents the total time required to complete all jobs in the schedule. Lower values indicate more efficient schedules, making this a critical metric for evaluating the RL agent's performance.

In the JSS environment, the `last_time_step` variable is updated during the scheduling process and represents when all operations are completed. The callback system captures this value at the end of each episode for tracking and analysis.

## Potential Extensions

The current implementation of `CustomCallbacks` focuses solely on tracking the makespan metric. The system could be extended by implementing additional callback methods from the `DefaultCallbacks` interface:

| Method | Purpose | Potential Use |
|--------|---------|---------------|
| `on_episode_start` | Called at the beginning of each episode | Initialize episode-specific tracking data |
| `on_episode_step` | Called after each step in an episode | Track per-step metrics like machine utilization |
| `on_train_result` | Called after each training iteration | Process aggregate performance statistics |
| `on_postprocess_trajectory` | Called when processing trajectory data | Modify experience data before training |

Implementing these methods would enable more comprehensive monitoring and analysis of the scheduling agent's performance throughout training.

Sources: [JSS/CustomCallbacks.py:9-20]()

---

# Page: Environment

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/CustomCallbacks.cpython-38.pyc](JSS/__pycache__/CustomCallbacks.cpython-38.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/env/__pycache__/JSS.cpython-38.pyc](JSS/env/__pycache__/JSS.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



This page documents the custom Job Shop Scheduling (JSS) environment used in the RL-Job-Shop-Scheduling system. The environment serves as the simulation platform where the reinforcement learning agent learns to make effective scheduling decisions. The environment implements the OpenAI Gym interface, making it compatible with standard RL algorithms.

For information about environment wrappers that modify the behavior of this environment, see [Environment Wrappers](#3.2).

## Overview

The JSS environment simulates a job shop scheduling problem, where multiple jobs need to be processed on multiple machines. Each job consists of a sequence of operations that must be performed in a specific order, and each operation requires a specific machine for a specific duration. The goal is to find a schedule that minimizes the overall completion time (makespan).

```mermaid
flowchart TD
    subgraph "JSS Environment"
        JSS["JSSEnv class"] --> |"maintains"| Jobs["Jobs"]
        JSS --> |"maintains"| Machines["Machines"]
        JSS --> |"tracks"| TimeStep["Current Time Step"]
        JSS --> |"calculates"| LegalActions["Legal Actions"]
        JSS --> |"produces"| Rewards["Rewards"]
        JSS --> |"determines"| Done["Episode Termination"]
        
        Jobs --> |"has"| Operations["Operations"]
        Operations --> |"requires"| MachineRequirement["Machine Requirement"]
        Operations --> |"has"| ProcessingTime["Processing Time"]
        
        TimeStep --> |"affects"| JobStatus["Job Status"]
        TimeStep --> |"affects"| MachineStatus["Machine Availability"]
        
        JobStatus --> LegalActions
        MachineStatus --> LegalActions
    end
    
    Agent["RL Agent"] <--> |"interacts with"| JSS
    Agent --> |"selects"| Action["Action"]
    Action --> |"updates"| JSS
    JSS --> |"provides"| Observation["Observation"]
    Observation --> Agent
```

The environment is structured as a single-agent decision-making process, where:
- The agent selects jobs to allocate to machines at each time step
- The environment updates the state based on the agent's decision
- The agent receives an observation and reward to learn from

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## State Representation

The JSS environment maintains a comprehensive internal state that tracks the status of jobs, machines, and time progression.

### Internal State Components

```mermaid
classDiagram
    class "JSSEnv" {
        +jobs : int
        +machines : int
        +instance_matrix : array
        +current_time_step : float
        +next_time_step : list
        +time_until_available_machine[] : array
        +time_until_finish_current_op_jobs[] : array
        +needed_machine_jobs[] : array
        +legal_actions[] : array
        +state[] : array
    }
```

The internal state includes:
- Number of jobs and machines
- Current time step
- Next possible time steps
- Time until machines become available
- Time until current operations finish
- Required machine for each job's next operation
- Legal actions at the current time step

### Observation Space

The observation provided to the agent is structured as a dictionary containing:
1. `action_mask`: A binary array indicating which actions are legal (1) or illegal (0)
2. `real_obs`: The actual observation representing the current state of the environment

```mermaid
flowchart TD
    subgraph "Observation Space Structure"
        ObsSpace["Observation Space (Dict)"] --> ActionMask["action_mask: Binary Array"]
        ObsSpace --> RealObs["real_obs: State Representation"]
        
        ActionMask --> |"indicates"| LegalActions["Legal Actions"]
        RealObs --> |"contains"| JobInfo["Job Status Information"]
        RealObs --> |"contains"| MachineInfo["Machine Status Information"]
        RealObs --> |"contains"| TimeInfo["Time Information"]
    end
```

The agent uses both the `action_mask` to determine valid actions and the `real_obs` to make informed decisions about which valid action to take.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Action Space

The action space in the JSS environment consists of job allocation decisions plus a special "NOPE" action.

### Action Structure

```mermaid
flowchart TD
    subgraph "Action Space"
        ActionSpace["Action Space (Discrete)"] --> JobActions["Job Allocation Actions"]
        ActionSpace --> NopeAction["NOPE Action"]
        
        JobActions --> |"assigns"| Job["Job"] 
        JobActions --> |"to"| Machine["Machine"]
        
        NopeAction --> |"advances to"| NextTimeStep["Next Time Step"]
    end
```

- **Job Allocation Actions**: Each action corresponds to assigning a specific job to its required machine
- **NOPE Action**: A special action that indicates no job allocation at the current time step, causing the environment to advance to the next time step

### Action Masking

The environment implements action masking to ensure the agent only selects valid actions:

```mermaid
flowchart LR
    subgraph "Action Masking System"
        Environment["JSSEnv"] --> |"generates"| LegalActions["Legal Actions"]
        LegalActions --> |"creates"| ActionMask["Action Mask"]
        ActionMask --> |"used by"| Model["FCMaskedActionsModelTF"]
        Model --> |"ensures only"| ValidActions["Valid Actions Selected"]
    end
```

Action masking is critical because:
1. Only certain jobs can be scheduled at a given time (depending on precedence constraints)
2. A machine can only process one job at a time
3. A job can only be in one stage of processing at a time

The environment communicates these constraints to the agent through the action mask.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc](), [JSS/__pycache__/models.cpython-37.pyc]()

## Environment Dynamics

The JSS environment implements complex dynamics to simulate the job shop scheduling process.

### Time Progression

```mermaid
flowchart TD
    subgraph "Time Progression"
        InitialState["Initial State"] --> |"Agent selects action"| ActionExecution["Action Execution"]
        ActionExecution --> |"job allocation"| JobAllocation["Job Allocation"]
        ActionExecution --> |"NOPE action"| TimeAdvance["Time Advancement"]
        
        JobAllocation --> |"updates"| JobStatus["Job Status"]
        JobAllocation --> |"updates"| MachineStatus["Machine Status"]
        JobAllocation --> |"schedules"| OperationEnd["Operation End Event"]
        
        TimeAdvance --> |"moves to"| NextTimeStep["Next Time Step"]
        
        OperationEnd --> NextTimeStep
        NextTimeStep --> |"updates"| NextState["Next State"]
    end
```

The environment maintains a list of future time steps when operations will complete. When an operation is scheduled, its completion time is added to this list. The environment can advance to the next time step either when a "NOPE" action is selected or when no legal actions are available.

### State Transitions

The `step()` method in the JSSEnv class handles state transitions:
1. When a job allocation action is selected:
   - Updates the job's status
   - Updates the machine's status
   - Calculates when the operation will complete
   - Adds the completion time to the list of future time steps
   - Updates the legal actions

2. When the "NOPE" action is selected:
   - Advances to the next time step
   - Updates all counters and statuses
   - Recalculates legal actions

### Reward Calculation

The environment uses a reward function based on the time difference between steps. The goal is to minimize the makespan (total completion time of all jobs), so rewards are generally negative to encourage faster completion.

The `_reward_scaler()` method scales the raw time difference to produce the reward signal.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Integration with Training System

The JSS environment integrates with the reinforcement learning training system through several key interfaces.

### Training Pipeline Integration

```mermaid
flowchart TD
    subgraph "Training System Integration"
        PPO["PPO Trainer"] <--> |"interacts with"| JSSEnv["JSSEnv Environment"]
        
        JSSEnv --> |"provides"| Observation["Observation + Action Mask"]
        PPO --> |"selects"| Action["Action"]
        Action --> |"updates"| JSSEnv
        JSSEnv --> |"provides"| Reward["Reward"]
        JSSEnv --> |"signals"| Done["Episode Completion"]
        
        JSSEnv <-- |"wraps"| Wrappers["Environment Wrappers"]
        
        JSSEnv --> |"exposes metrics to"| Callbacks["CustomCallbacks"]
        Callbacks --> |"calculates"| Makespan["Makespan Metric"]
        Makespan --> |"logged to"| Wandb["Weights & Biases"]
    end
```

### Metrics Collection

The environment exposes various metrics that are collected by the `CustomCallbacks` class:
- `make_span`: The total time required to complete all jobs (the primary optimization objective)

The `on_episode_end` method in `CustomCallbacks` extracts this information:

```python
def on_episode_end(self, worker, base_env, policies, episode, **kwargs):
    env = episode.get_unwrapped()["env"]
    if episode.last_time_step != float("inf"):
        episode.custom_metrics["make_span"] = episode.last_time_step
```

This shows how the training system collects performance metrics directly from the environment to evaluate the agent's learning progress.

Sources: [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](), [JSS/__pycache__/CustomCallbacks.cpython-38.pyc]()

## Environment Initialization and Configuration

The JSS environment can be initialized with various configuration parameters to adapt it to different job shop scheduling problems.

### Configuration Parameters

The environment accepts an `env_config` dictionary that can specify:
- `instance_path`: Path to the JSS problem instance file

### Problem Instance Loading

During initialization, the environment loads a problem instance from a file:
1. Reads the number of jobs and machines
2. Reads the operation sequences for each job
3. Constructs the internal data structures to represent the problem

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        Config["env_config"] --> |"provides"| InstancePath["Instance Path"]
        InstancePath --> |"used to load"| InstanceFile["JSS Instance File"]
        InstanceFile --> |"parsed into"| InternalState["Internal State Structures"]
        InternalState --> |"initializes"| JSS["JSSEnv"]
        JSS --> |"creates"| ObsSpace["Observation Space"]
        JSS --> |"creates"| ActionSpace["Action Space"]
    end
```

When the environment is reset, it initializes all the state variables and prepares for a new episode. The `reset()` method:
1. Sets the current time step to 0
2. Initializes job and machine statuses
3. Calculates the initial set of legal actions
4. Returns the initial observation

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Visualization

The JSS environment includes rendering capabilities that allow visualization of the current schedule.

```mermaid
flowchart LR
    subgraph "Visualization System"
        JSSEnv["JSSEnv"] --> |"calls"| Render["render() method"]
        Render --> |"creates"| GanttData["Gantt Chart Data"]
        GanttData --> |"visualized with"| PlotlyFF["Plotly Figure Factory"]
        PlotlyFF --> |"produces"| GanttChart["Gantt Chart"]
    end
```

The `render()` method creates a Gantt chart visualization showing:
- Jobs as tasks
- Machines as resources
- Operation start and end times

This visualization helps with understanding and debugging the scheduling decisions made by the agent.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Performance Considerations

The JSS environment is designed to be efficient for reinforcement learning training, with several optimizations:

1. **Focused State Representation**: Only relevant information is included in the observation to reduce dimensionality
2. **Action Masking**: Prevents the agent from wasting time exploring invalid actions
3. **Time Skipping**: The environment can advance to the next relevant time step without simulating intermediate steps
4. **Prioritized Time Events**: Maintains a list of future events to efficiently update the state

These optimizations help reduce the computational load during training, allowing for faster learning and iteration.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

---

# Page: JSS Environment Implementation

# JSS Environment Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/CustomCallbacks.cpython-38.pyc](JSS/__pycache__/CustomCallbacks.cpython-38.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/env/__pycache__/JSS.cpython-38.pyc](JSS/env/__pycache__/JSS.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the implementation of the Job Shop Scheduling (JSS) environment, which is the core simulation component in the RL-Job-Shop-Scheduling repository. The environment provides a Gym-compatible interface for reinforcement learning agents to interact with JSS problems, allowing them to learn efficient scheduling policies through trial and error. 

This page focuses specifically on the environment's internal implementation, while information about environment wrappers can be found in [Environment Wrappers](#3.2) and details about how the environment interacts with models in [FCMaskedActionsModelTF](#4.1).

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Environment Overview

The JSS environment models the job shop scheduling problem as a single-agent decision-making task where:

- Each job consists of a sequence of operations that must be performed in a specific order
- Each operation requires a specific machine for a predetermined processing time
- Machines can process only one operation at a time
- The goal is to find a schedule that minimizes the makespan (total completion time)

The environment is implemented as a standard OpenAI Gym environment, extending the `gym.Env` class and implementing the required methods: `reset()`, `step(action)`, and `render()`.

```mermaid
classDiagram
    class gym.Env {
        +reset()
        +step(action)
        +render()
    }
    
    class JSS {
        +jobs : int
        +machines : int
        +instance_matrix : numpy.ndarray
        +current_time_step : float
        +next_time_step : list
        +legal_actions : list
        +reset() : dict
        +step(action) : tuple
        +get_legal_actions() : list
        +render() : plotly.Figure
        -_increase_time_step() : float
        -_reward_scaler(reward) : float
        -_is_done() : bool
    }
    
    gym.Env <|-- JSS
```

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Environment Initialization

The JSS environment is initialized with a configuration dictionary that specifies:

1. The path to the JSS problem instance file
2. Any additional parameters for the environment

During initialization, the environment:
1. Loads the problem instance, which defines the number of jobs, machines, and processing times
2. Initializes data structures to track job and machine states
3. Sets up the observation and action spaces

```python
# Example configuration
env_config = {
    "instance_path": "/path/to/instance/file.txt"
}
```

The `__init__` method parses the problem instance file, which typically contains:
- First line: Number of jobs and machines
- Subsequent lines: For each job, a sequence of machine-time pairs representing operations

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## State Representation and Observation Space

The observation space in the JSS environment is defined as a dictionary with two components:

```mermaid
graph TD
    State["State Dictionary"] --> ActionMask["action_mask: Binary Vector"]
    State --> RealObs["real_obs: Environment State Matrix"]
    
    ActionMask --> Legal["1: Legal Action"]
    ActionMask --> Illegal["0: Illegal Action"]
    
    RealObs --> JobState["Job States"]
    RealObs --> MachineState["Machine States"]
    RealObs --> TimeInfo["Time Information"]
```

Key components tracked in the state include:
- `time_until_available_machine`: When each machine will become available
- `time_until_finish_current_op_jobs`: Remaining processing time for each job's current operation
- `needed_machine_jobs`: Which machine is needed for each job's next operation
- `current_time_step`: The current simulation time
- `legal_actions`: Actions that can be taken at the current time step

The observation space is defined as:

```python
observation_space = gym.spaces.Dict({
    "action_mask": gym.spaces.Box(0, 1, shape=(jobs + 1,), dtype=np.float32),
    "real_obs": gym.spaces.Box(-1, 1, shape=(jobs, machines), dtype=np.float32)
})
```

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Action Space and Legal Actions

The action space is discrete with `jobs + 1` possible actions:

```python
action_space = gym.spaces.Discrete(jobs + 1)
```

Each action has the following meaning:
- Actions `0` to `jobs-1`: Assign job `action` to its next required machine
- Action `jobs`: "NOPE" action - don't assign any job at this time step and advance time

Not all actions are legal at every time step. An action is legal if:
1. For job actions (0 to jobs-1): The job has operations remaining and the required machine is available
2. The "NOPE" action is always legal

The environment provides a `get_legal_actions()` method that returns the list of currently legal actions. This list is used to create the `action_mask` component of the state.

```mermaid
flowchart TD
    CheckLegal["Check Legal Actions"] --> JobActions["For each job action"]
    JobActions --> HasOps{"Job has\noperations\nremaining?"}
    HasOps -->|No| Illegal["Mark as illegal"]
    HasOps -->|Yes| MachineAvail{"Required machine\navailable?"}
    MachineAvail -->|No| Illegal
    MachineAvail -->|Yes| Legal["Mark as legal"]
    
    CheckLegal --> Nope["NOPE action"]
    Nope --> Legal
```

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Environment Dynamics: The Step Method

The `step(action)` method is the core of the environment, processing agent actions and advancing the simulation:

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Environment as JSS Environment
    
    Agent->>Environment: step(action)
    
    alt action is "NOPE"
        Environment->>Environment: _increase_time_step()
    else action is a job assignment
        Environment->>Environment: Assign job to machine
        Environment->>Environment: Update job and machine states
        Environment->>Environment: Add job completion time to next_time_step
    end
    
    Environment->>Environment: Calculate reward using _reward_scaler()
    Environment->>Environment: Check if done using _is_done()
    Environment->>Agent: next_state, reward, done, info
```

When the agent selects a job action, the environment:
1. Updates the job's progress
2. Marks the required machine as busy until the operation completes
3. Adds the operation's completion time to the `next_time_step` list
4. Calculates the reward based on time elapsed
5. Updates the legal actions list

If the agent selects the "NOPE" action, the environment calls `_increase_time_step()` to advance to the next event time.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Time Management

The JSS environment uses a unique time management system:

```mermaid
graph TD
    Start["Current Time Step"] --> CheckActions["Any Legal Actions?"]
    
    CheckActions -->|Yes| AgentAction["Agent Takes Action"]
    CheckActions -->|No| AdvanceTime["Advance to Next Time Step"]
    
    AdvanceTime --> NextEvent["Pop Next Event from next_time_step"]
    NextEvent --> UpdateTime["Update current_time_step"]
    UpdateTime --> UpdateStates["Update Job & Machine States"]
    UpdateStates --> CheckActions
    
    AgentAction --> JobAssigned{"Job Assigned?"}
    JobAssigned -->|Yes| ScheduleCompletion["Add Completion Time to next_time_step"]
    JobAssigned -->|No| AdvanceTime
    
    ScheduleCompletion --> ReturnState["Return New State"]
```

Key components of the time management system:
- `current_time_step`: The current simulation time
- `next_time_step`: A sorted list of future event times (when operations complete)
- `_increase_time_step()`: Method that advances time to the next event

This system allows the environment to efficiently simulate the JSS problem by skipping directly to the next decision point, rather than stepping through every unit of time.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Reward Calculation

The reward function is designed to encourage minimizing the makespan. The raw reward is typically the negative of the time elapsed, which the `_reward_scaler(reward)` method then scales:

```python
def _reward_scaler(self, reward):
    return reward / self.reward_scaler_factor
```

The scaling factor helps normalize rewards across different problem instances and makes learning more stable.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Episode Termination

An episode ends when all jobs have been completed. The `_is_done()` method checks this condition:

```python
def _is_done(self):
    if self.legal_actions == 0:
        self.last_time_step = self.current_time_step
        return True
    return False
```

When an episode ends, `last_time_step` contains the makespan of the completed schedule, which is the primary performance metric.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Visualization with Render Method

The JSS environment includes a `render()` method that visualizes the current schedule as a Gantt chart:

```python
def render(self, mode='human'):
    # Create a Gantt chart visualization
    # Return a plotly Figure object
```

The visualization shows:
- Each job as a separate task
- The machine assigned to each operation
- Start and end times for each operation
- Color coding to distinguish different jobs

This visualization is valuable for understanding and debugging scheduling solutions.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Integration with the RL Framework

The JSS environment integrates with the RL framework through several key touchpoints:

```mermaid
graph TD
    JSS["JSS Environment"] --> State["State + action_mask"]
    State --> PPO["PPO Trainer"]
    
    PPO --> Model["FCMaskedActionsModelTF"]
    Model --> MaskedLogits["Apply action_mask to logits"]
    MaskedLogits --> Action["Choose legal action"]
    
    Action --> JSS
    JSS --> Reward["Calculate reward"]
    Reward --> PPO
    
    PPO --> Callbacks["CustomCallbacks"]
    JSS --> Makespan["last_time_step (makespan)"]
    Makespan --> Callbacks
    Callbacks --> Metrics["Track makespan metric"]
```

The `CustomCallbacks` class extracts the makespan metric from the environment:

```python
def on_episode_end(self, worker, base_env, policies, episode, **kwargs):
    env = episode.get_unwrapped()[0]
    if episode.last_time_step != float('inf'):
        episode.custom_metrics["make_span"] = episode.last_time_step
```

Sources: [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](), [JSS/__pycache__/models.cpython-37.pyc]()

## Alternative JSS Implementations

The repository includes an alternative implementation, `JSSv2`, which extends the base JSS environment with additional features for specific use cases:

```mermaid
classDiagram
    class JSS {
        +jobs : int
        +machines : int
        +reset()
        +step(action)
    }
    
    class JSSv2 {
        +jobs : int
        +machines : int
        +current_machine : int
        +machine_can_perform_job : numpy.ndarray
        +_go_next_machine() : int
        +reset()
        +step(action)
    }
    
    JSS <|-- JSSv2
```

The `JSSv2` implementation adds features like:
- Machine-focused decision making
- Additional state tracking for more complex scenarios
- Performance optimizations for larger instances

The choice between JSS and JSSv2 depends on the specific requirements of the training task.

Sources: [JSS/env/__pycache__/JSS_v2.cpython-37.pyc]()

## Summary

The JSS environment provides a robust foundation for training reinforcement learning agents on job shop scheduling problems. Key features include:

1. Standard Gym interface for easy integration with RL algorithms
2. Action masking to prevent illegal actions
3. Efficient time management to focus on decision points
4. Comprehensive state representation of jobs and machines
5. Reward function that encourages minimizing makespan
6. Visualization capabilities for analysis and debugging

These features make the environment well-suited for research on RL approaches to job shop scheduling problems.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc](), [JSS/env/__pycache__/JSS_v2.cpython-37.pyc]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/env_wrapper.py](JSS/env_wrapper.py)

</details>



## Purpose and Scope

This document describes the environment wrappers used in the RL-Job-Shop-Scheduling system. Environment wrappers modify the behavior of the base JSS environment (see [JSS Environment Implementation](#3.1)) by adding functionality while maintaining the standard Gym interface. The system implements two key wrappers:

1. **MaxStepWrapper**: Limits the maximum number of steps per episode
2. **BestActionsWrapper**: Tracks the best sequence of actions found during training

These wrappers enable better control over training behavior and help capture optimal action sequences discovered during the reinforcement learning process.

## Environment Wrapper Architecture

Environment wrappers in this system follow a stacked design pattern commonly used with OpenAI Gym environments. Each wrapper adds specific functionality while delegating core operations to the environment beneath it in the stack.

```mermaid
graph TD
    Agent["Agent (PPO)"] --> BestActionsWrapper["BestActionsWrapper"]
    BestActionsWrapper --> MaxStepWrapper["MaxStepWrapper"]
    MaxStepWrapper --> JSSEnv["JSSEnv (jss-v1)"]
    
    MaxStepWrapper --> Function1["Enforces step limit"]
    BestActionsWrapper --> Function2["Records best action sequence"]
```

Sources: [JSS/env_wrapper.py:4-51]()

## Wrapper Inheritance Hierarchy

Both wrappers inherit from the OpenAI Gym `Wrapper` class, which provides the standard environment interface structure.

```mermaid
classDiagram
    gym_Wrapper <|-- MaxStepWrapper
    gym_Wrapper <|-- BestActionsWrapper
    
    class gym_Wrapper {
        +env
        +reset()
        +step(action)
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
        +current_score
        +best_time_step
        +reset()
        +step(action)
    }
```

Sources: [JSS/env_wrapper.py:4-51]()

## MaxStepWrapper

The `MaxStepWrapper` enforces a maximum step limit on each episode, preventing potentially infinite episodes during training. This is a common practice in reinforcement learning to ensure training stability.

### Implementation Details

The wrapper keeps track of the current step count and forces episode termination when the maximum step limit is reached.

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `__init__(env, max_steps=1000)` | Constructor | Initializes wrapper with reference to wrapped environment and maximum step limit |
| `reset(**kwargs)` | Reset environment | Resets step counter and underlying environment |
| `step(action)` | Take action and check step limit | Delegates to wrapped environment, increments step count, and forces termination if limit reached |

The core step method implementation is straightforward:

```python
def step(self, action):
    observation, reward, done, info = super(MaxStepWrapper, self).step(action)
    self.current_step += 1
    if self.max_steps <= self.current_step:
        done = True
    return observation, reward, done, info
```

Sources: [JSS/env_wrapper.py:4-21]()

## BestActionsWrapper

The `BestActionsWrapper` records the best sequence of actions found during training based on their cumulative reward. This enables the system to retrieve the best solution discovered during exploration.

### Implementation Details

This wrapper maintains several tracking variables:

| Variable | Purpose |
|----------|---------|
| `best_actions` | List of actions that produced the best result so far |
| `current_actions` | List of actions taken in the current episode |
| `best_score` | Highest cumulative reward achieved so far |
| `current_score` | Cumulative reward in the current episode |
| `best_time_step` | Best (lowest) time step achieved |

The wrapper evaluates the current episode's performance at reset time, updating the best action sequence if the current sequence produced a better score.

Sources: [JSS/env_wrapper.py:24-51]()

### Key Methods

| Method | Purpose | Key Functionality |
|--------|---------|-------------------|
| `reset(**kwargs)` | Reset environment and update best actions | Evaluates current episode's actions against best known, updates if better |
| `step(action)` | Take action and track results | Records action in current sequence and accumulates reward |

The step method implementation focuses on tracking:

```python
def step(self, action):
    observation, reward, done, real_action_performed = super(BestActionsWrapper, self).step(action)
    self.current_actions.append(action)
    self.current_score += reward
    return observation, reward, done, {}
```

Sources: [JSS/env_wrapper.py:47-51]()

## Wrapper Interaction Flow

The following sequence diagram illustrates how the agent interacts with the wrapped environment during training:

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant BestWrapper as "BestActionsWrapper"
    participant MaxWrapper as "MaxStepWrapper"
    participant BaseEnv as "JSSEnv"
    
    Agent->>BestWrapper: reset()
    BestWrapper->>MaxWrapper: reset()
    MaxWrapper->>MaxWrapper: current_step = 0
    MaxWrapper->>BaseEnv: reset()
    BaseEnv-->>MaxWrapper: observation
    MaxWrapper-->>BestWrapper: observation
    BestWrapper-->>Agent: observation
    
    loop Until done
        Agent->>BestWrapper: step(action)
        BestWrapper->>BestWrapper: current_actions.append(action)
        BestWrapper->>BestWrapper: current_score += reward
        BestWrapper->>MaxWrapper: step(action)
        MaxWrapper->>MaxWrapper: current_step += 1
        MaxWrapper->>BaseEnv: step(action)
        BaseEnv-->>MaxWrapper: obs, reward, done, info
        
        alt current_step >= max_steps
            MaxWrapper->>MaxWrapper: done = True
        end
        
        MaxWrapper-->>BestWrapper: obs, reward, done, info
        BestWrapper-->>Agent: obs, reward, done, info
        
        alt done
            Agent->>BestWrapper: reset()
            
            alt Check if current solution is better
                BestWrapper->>BestWrapper: best_score = current_score
                BestWrapper->>BestWrapper: best_actions = current_actions
            end
            
            BestWrapper->>BestWrapper: Reset tracking variables
            BestWrapper->>MaxWrapper: reset()
            MaxWrapper->>BaseEnv: reset()
            BaseEnv-->>Agent: new observation
        end
    end
```

Sources: [JSS/env_wrapper.py:4-51]()

## Usage in the System

These environment wrappers are typically applied in a specific order when setting up the training environment:

1. The base JSS environment (`jss-v1`) is created first
2. `MaxStepWrapper` is applied to limit episode length
3. `BestActionsWrapper` is applied to track the best action sequence

This creates a complete environment stack that both controls training behavior and captures useful information during the training process.

### Implementation Considerations

The `BestActionsWrapper` implementation has a dependency on variables in the underlying environment:
- It references `action_step` and `max_action_step` which must be provided by the environment
- It also accesses `current_time_step` from the wrapped environment

This creates a tight coupling between the wrapper and the specific JSS environment implementation.

## Summary

The environment wrappers in the RL-Job-Shop-Scheduling system provide essential functionality for controlling training episode length and capturing optimal solutions. They follow the standard OpenAI Gym wrapper pattern, making them compatible with the overall reinforcement learning framework while adding job shop scheduling specific functionality.

Sources: [JSS/env_wrapper.py:4-51]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/__pycache__/ppo.cpython-37.pyc](JSS/__pycache__/ppo.cpython-37.pyc)
- [JSS/models.py](JSS/models.py)

</details>



This page provides an overview of the neural network models used in the RL-Job-Shop-Scheduling system. It focuses on the model architectures and how they integrate with reinforcement learning algorithms to solve Job Shop Scheduling problems.

For information about how these models interact with the environment, see [Environment](#3). For details on the training process, see [Training System](#2).

## Core Model Architecture

The system primarily uses a masked action model implemented in TensorFlow called `FCMaskedActionsModelTF`. This model is specifically designed to handle the constraints of the Job Shop Scheduling problem by preventing the selection of illegal actions during training and inference.

```mermaid
graph TD
    Input["Input: Observation + Action Mask"] --> Split["Split Input"]
    Split --> |"Real Observation"| FCNet["Fully Connected Network"]
    Split --> |"Action Mask"| Mask["Action Masking Layer"]
    FCNet --> |"Raw Action Logits"| Mask
    Mask --> |"Masked Logits"| Output["Output: Action Probabilities"]
    FCNet --> |"State Value"| Value["Value Function"]
    
    subgraph "FCMaskedActionsModelTF"
        Split
        FCNet
        Mask
        Output
        Value
    end
```

Sources: [JSS/models.py:12-40]()

## FCMaskedActionsModelTF Implementation

The `FCMaskedActionsModelTF` class is the core model used for action selection and value estimation. It inherits from both `DistributionalQTFModel` and `TFModelV2`, which are base classes provided by Ray RLlib.

```mermaid
classDiagram
    class TFModelV2 {
        +obs_space
        +action_space
        +num_outputs
        +model_config
        +name
        +forward(input_dict, state, seq_lens)
        +value_function()
    }
    
    class DistributionalQTFModel {
        +get_q_value_distributions(model_out)
        +get_q_values(model_out)
    }
    
    class FCMaskedActionsModelTF {
        +action_embed_model: FullyConnectedNetwork
        +__init__(obs_space, action_space, num_outputs, model_config, name)
        +forward(input_dict, state, seq_lens)
        +value_function()
    }
    
    class FullyConnectedNetwork {
        +obs_space
        +action_space
        +num_outputs
        +model_config
        +name
    }
    
    TFModelV2 <|-- FCMaskedActionsModelTF
    DistributionalQTFModel <|-- FCMaskedActionsModelTF
    FCMaskedActionsModelTF o-- FullyConnectedNetwork : "uses"
```

Sources: [JSS/models.py:12-40]()

### Initialization

During initialization, the model sets up the observation space, action space, and creates a fully connected network for action embedding:

```python
def __init__(self, obs_space, action_space, num_outputs, model_config, name, **kw):
    super(FCMaskedActionsModelTF, self).__init__(
        obs_space, action_space, num_outputs, model_config, name, **kw)
    true_obs_space = gym.spaces.MultiBinary(n=obs_space.shape[0] - action_space.n)
    self.action_embed_model = FullyConnectedNetwork(
        obs_space=true_obs_space, action_space=action_space, num_outputs=action_space.n,
        model_config=model_config, name=name + "action_model")
    self.register_variables(self.action_embed_model.variables())
```

Key points:
- The model creates a separate observation space (`true_obs_space`) for the real observations without the action mask
- It instantiates a `FullyConnectedNetwork` to process these observations
- The network outputs logits corresponding to the number of possible actions (`action_space.n`)

Sources: [JSS/models.py:13-26]()

### Forward Pass

The forward method processes input observations, extracts the action mask, and applies it to the raw logits:

```python
def forward(self, input_dict, state, seq_lens):
    action_mask = input_dict["obs"]["action_mask"]
    
    # Compute the predicted action embedding
    raw_actions, _ = self.action_embed_model({
        "obs": input_dict["obs"]["real_obs"]
    })
    logits = tf.where(tf.math.equal(action_mask, 1), raw_actions, tf.float32.min)
    return logits, state
```

This flow can be visualized as:

```mermaid
flowchart TD
    A["input_dict"] --> B["Extract action_mask"]
    A --> C["Extract real_obs"]
    C --> D["Pass to action_embed_model"]
    D --> E["Generate raw_actions logits"]
    B --> F["Apply mask using tf.where"]
    E --> F
    F --> G["Return masked logits and state"]
```

Sources: [JSS/models.py:28-37]()

### Value Function

The model provides a value function that estimates the value of a state:

```python
def value_function(self):
    return self.action_embed_model.value_function()
```

This simply delegates to the underlying `FullyConnectedNetwork`'s value function.

Sources: [JSS/models.py:39-40]()

## Action Masking Mechanism

The action masking mechanism is a crucial technique that prevents the agent from selecting illegal actions in the Job Shop Scheduling problem.

```mermaid
graph TD
    A["Environment State"] --> B["JSSEnv"]
    B --> C["Legal Actions Determination"]
    C --> D["Action Mask Creation (1=legal, 0=illegal)"]
    D --> E["FCMaskedActionsModelTF.forward()"]
    F["State Observation"] --> E
    E --> G["Raw Action Logits"]
    G --> H["Apply Action Mask"]
    H --> I["Final Masked Logits"]
    I --> J["Action Selection"]
    
    subgraph "Action Masking Process"
        C
        D
        G
        H
        I
    end
```

The implementation uses TensorFlow's `where` function to set the logits of illegal actions to a very low value (`tf.float32.min`), effectively giving them zero probability of selection:

```python
logits = tf.where(tf.math.equal(action_mask, 1), raw_actions, tf.float32.min)
```

Sources: [JSS/models.py:28-37]()

## Actor-Critic Architecture

The system uses an Actor-Critic architecture for reinforcement learning, with `FCMaskedActionsModelTF` serving both roles:

```mermaid
graph TD
    A["State Observation + Action Mask"] --> B["FCMaskedActionsModelTF"]
    B --> C["Actor Component"]
    B --> D["Critic Component"]
    C --> E["Action Logits"]
    E --> F["Action Selection"]
    D --> G["State Value Estimation"]
    G --> H["Advantage Calculation for PPO"]
    F --> I["Environment Interaction"]
    I --> J["Rewards"]
    J --> H
```

- **Actor**: Processes the state and outputs action probabilities (with illegal actions masked)
- **Critic**: Estimates the value of the current state to help with advantage calculation

Sources: [JSS/models.py:12-40](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Integration with PPO

The models integrate with the Proximal Policy Optimization (PPO) algorithm for training, which is an on-policy algorithm that uses clipped surrogate objectives for stable learning.

```mermaid
sequenceDiagram
    participant Env as "JSSEnv"
    participant PPO as "PPO Trainer"
    participant Model as "FCMaskedActionsModelTF"
    
    Env->>PPO: State observation, legal actions
    PPO->>Model: Forward pass(state, action_mask)
    Model->>Model: Process real_obs through FullyConnectedNetwork
    Model->>Model: Apply action mask to raw logits
    Model->>PPO: Return masked logits, state value
    PPO->>PPO: Sample action from logits
    PPO->>Env: Take action
    Env->>PPO: Next state, reward, done
    
    Note over PPO,Model: Training Update
    PPO->>Model: Compute policy gradient loss
    PPO->>Model: Compute value function loss
    PPO->>Model: Update model parameters
```

Sources: [JSS/models.py:12-40](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Model Configuration

The model accepts various configuration parameters that affect its architecture and behavior:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `obs_space` | Observation space specification | Defines the input dimensions for the model |
| `action_space` | Action space specification | Determines the output dimensions and mask size |
| `num_outputs` | Number of output units | Usually set to `action_space.n` |
| `model_config` | Configuration for the model | Can include hidden layer sizes, activation functions, etc. |
| `name` | Name of the model | Used for variable scoping |

Sources: [JSS/models.py:13-26]()

## Relationship to Other System Components

The model interacts with several other components in the system:

```mermaid
graph TD
    A["FCMaskedActionsModelTF"] --> B["PPO Trainer"]
    A --> C["JSSEnv"]
    D["PrioritizedReplayBuffer"] --> B
    B --> E["Training Loop"]
    F["Custom Callbacks"] --> B
    
    subgraph "Core Model System"
        A
    end
    
    subgraph "Training Components"
        B
        D
        E
        F
    end
    
    subgraph "Environment"
        C
    end
```

Sources: [JSS/models.py](), [JSS/__pycache__/ppo.cpython-37.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc]()

## Conclusion

The `FCMaskedActionsModelTF` model is a specialized neural network designed to handle the constraints of the Job Shop Scheduling problem through action masking. It serves as both the actor and critic in a PPO-based reinforcement learning system.

The model processes state observations through a fully connected network and uses an action masking mechanism to prevent selecting illegal actions. This approach allows the agent to learn effective scheduling policies while maintaining the constraints of the JSS problem.

For more details on the environment implementation, see [JSS Environment Implementation](#3.1), and for the training system, see [Main Training Loop](#2.1).

Sources: [JSS/models.py]()

---

# Page: FCMaskedActionsModelTF

# FCMaskedActionsModelTF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/models.py](JSS/models.py)

</details>



## Purpose and Scope

This document explains the `FCMaskedActionsModelTF` class, a specialized TensorFlow model that enables action masking for the Job Shop Scheduling environment. Action masking is a critical capability that prevents the agent from selecting illegal actions during training and inference. This document focuses on the model's architecture, implementation details, and its role within the larger reinforcement learning framework. For information about the overall Actor-Critic architecture, see [Actor-Critic Architecture](#4.2).

## Overview

`FCMaskedActionsModelTF` is a custom TensorFlow model that inherits from both `DistributionalQTFModel` and `TFModelV2` classes in the Ray RLlib framework. It implements action masking logic to ensure the agent only considers legal actions when making decisions in the Job Shop Scheduling environment.

```mermaid
classDiagram
    class TFModelV2 {
        +__init__()
        +forward()
        +value_function()
    }
    class DistributionalQTFModel {
        +__init__()
    }
    class FCMaskedActionsModelTF {
        +__init__(obs_space, action_space, num_outputs, model_config, name, **kw)
        +forward(input_dict, state, seq_lens)
        +value_function()
        -action_embed_model
    }
    
    TFModelV2 <|-- FCMaskedActionsModelTF
    DistributionalQTFModel <|-- FCMaskedActionsModelTF
```

Sources: [JSS/models.py:12-40]()

## Model Architecture

The `FCMaskedActionsModelTF` architecture consists of two main components: the core fully connected neural network and the action masking mechanism.

```mermaid
graph TD
    subgraph "FCMaskedActionsModelTF"
        Input["Input: Observation Dict"] --> Split["Split Input"]
        Split --> |"real_obs"| FCNet["FullyConnectedNetwork"]
        Split --> |"action_mask"| MaskingLayer["Action Masking Layer"]
        FCNet --> |"raw_logits"| MaskingLayer
        MaskingLayer --> |"masked_logits"| Output["Output: Action Probabilities"]
        FCNet --> |"state_value"| Value["Value Function Output"]
    end
```

Sources: [JSS/models.py:12-40]()

### Input Structure

The model expects input observations in a specific format that includes both the actual state representation and an action mask:

```mermaid
graph LR
    subgraph "Observation Dictionary"
        RealObs["real_obs: Actual state features"]
        ActionMask["action_mask: Binary mask for legal actions"]
    end
```

Sources: [JSS/models.py:29-30]()

## Implementation Details

### Class Definition and Initialization

The `FCMaskedActionsModelTF` class is defined in `models.py` and inherits from both `DistributionalQTFModel` and `TFModelV2`:

```mermaid
classDiagram
    class FCMaskedActionsModelTF {
        +__init__(obs_space, action_space, num_outputs, model_config, name, **kw)
        +forward(input_dict, state, seq_lens)
        +value_function()
        -action_embed_model: FullyConnectedNetwork
    }
```

During initialization, the model:
1. Initializes the parent classes
2. Creates a modified observation space for the internal fully connected network
3. Initializes the action embedding model (a fully connected network)
4. Registers the action embedding model's variables

The initialization process handles a key detail: the true observation space is computed by excluding the action mask dimension from the original observation space.

Sources: [JSS/models.py:12-26]()

### Forward Method

The `forward` method is the core of the model's functioning, where:
1. It extracts the action mask from the input observation
2. Passes the actual state (`real_obs`) to the action embedding model
3. Applies the action mask to the computed logits
4. Returns the masked logits

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Model as "FCMaskedActionsModelTF"
    participant FCNet as "FullyConnectedNetwork"
    
    Agent->>Model: forward(input_dict, state, seq_lens)
    Model->>Model: Extract action_mask
    Model->>FCNet: Pass real_obs
    FCNet->>Model: Return raw_actions
    Model->>Model: Apply mask using tf.where()
    Model->>Agent: Return masked logits
```

The key line in applying the mask is:
```python
logits = tf.where(tf.math.equal(action_mask, 1), raw_actions, tf.float32.min)
```

This replaces the logits for illegal actions (where `action_mask` is 0) with `tf.float32.min`, making those actions extremely unlikely to be selected.

Sources: [JSS/models.py:28-37]()

### Value Function

The `value_function` method simply delegates to the action embedding model's value function, which is used by the critic component of the PPO algorithm:

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Model as "FCMaskedActionsModelTF"
    participant FCNet as "FullyConnectedNetwork"
    
    Agent->>Model: value_function()
    Model->>FCNet: value_function()
    FCNet->>Model: Return state value
    Model->>Agent: Return state value
```

Sources: [JSS/models.py:39-40]()

## Integration with the Training System

The `FCMaskedActionsModelTF` is integrated into the overall training system through Ray RLlib's PPO implementation. Here's how it fits into the broader architecture:

```mermaid
graph TD
    subgraph "Training System"
        Main["main.py"] --> PPO["PPO Trainer"]
        PPO --> |"Uses"| FCMaskedModel["FCMaskedActionsModelTF"]
        PPO --> |"Interacts with"| JSSEnv["JSS Environment"]
        JSSEnv --> |"Provides"| LegalActions["Legal Actions"]
        LegalActions --> |"Used to create"| ActionMask["Action Mask"]
        ActionMask --> |"Input to"| FCMaskedModel
        FCMaskedModel --> |"Returns"| ActionProbs["Action Probabilities"]
        ActionProbs --> |"Used to select"| Action["Action"]
        Action --> |"Applied to"| JSSEnv
    end
```

The environment creates the action mask based on the current legal actions, which is then used by the `FCMaskedActionsModelTF` to ensure only legal actions are considered during the policy's action selection.

## Action Masking Mechanism

The action masking mechanism is a critical component of the system for the Job Shop Scheduling problem, where the set of legal actions changes with each step. Here's how the action masking works:

```mermaid
graph TD
    subgraph "Action Masking Process"
        Env["Environment"] --> |"Determines"| LegalActions["Legal Actions"]
        LegalActions --> |"Converted to"| BinaryMask["Binary Action Mask"]
        BinaryMask --> |"Included in"| Observation["Observation Dict"]
        Observation --> |"Input to"| Model["FCMaskedActionsModelTF"]
        Model --> |"Extracts"| ExtractedMask["Extracted Action Mask"]
        Model --> |"Computes"| RawLogits["Raw Action Logits"]
        ExtractedMask --> |"Applied to"| RawLogits
        RawLogits --> |"Results in"| MaskedLogits["Masked Action Logits"]
        MaskedLogits --> |"Used for"| ActionSelection["Action Selection"]
    end
```

### Technical Implementation of Masking

The masking is implemented using TensorFlow operations:

1. The model computes raw action logits using the fully connected network
2. It uses `tf.where` to selectively replace logits for illegal actions with a very small value
3. This ensures that when a softmax is applied later in the action selection process, the probability of selecting illegal actions is effectively zero

This approach is more stable than alternatives like setting illegal action probabilities to zero or using large negative values.

Sources: [JSS/models.py:36]()

## Conclusion

The `FCMaskedActionsModelTF` is a specialized neural network model that enables action masking in the Job Shop Scheduling environment. It plays a crucial role in the reinforcement learning system by:

1. Processing the environment state to produce action logits
2. Applying action masks to prevent the selection of illegal actions
3. Providing value function estimates for the critic component of PPO

This implementation is essential for training an effective agent for the Job Shop Scheduling problem, where the set of legal actions changes dynamically throughout an episode.

---

# Page: Actor-Critic Architecture

# Actor-Critic Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/ppo.cpython-37.pyc](JSS/__pycache__/ppo.cpython-37.pyc)
- [JSS/default_config.py](JSS/default_config.py)

</details>



This document describes the Actor-Critic architecture used in the RL-Job-Shop-Scheduling repository. It covers the neural network structure, how policy (actor) and value functions (critic) are implemented, and how they interact during training with the Proximal Policy Optimization (PPO) algorithm. For details on the specific masked actions model implementation, see [FCMaskedActionsModelTF](#4.1).

## Overview

The Actor-Critic architecture combines two components:

1. **Actor (Policy Network)**: Learns to select actions given the environment's state.
2. **Critic (Value Network)**: Evaluates the quality of states by estimating expected returns.

This architecture sits at the core of the system's PPO implementation, providing both action selection and state value estimation capabilities necessary for reinforcement learning in complex JSS environments.

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        Actor["Actor (Policy Network)"] -->|"Produces"| ActionProbs["Action Probabilities"]
        Environment["JSS Environment"] -->|"State"| Actor
        Environment -->|"State"| Critic["Critic (Value Network)"]
        Critic -->|"Produces"| StateValue["State Value Estimate"]
        ActionProbs -->|"Used for"| ActionSelection["Action Selection"]
        StateValue -->|"Used for"| AdvantageEstimation["Advantage Estimation"]
        ActionSelection -->|"Action"| Environment
        AdvantageEstimation -->|"Updates"| Actor
        AdvantageEstimation -->|"Updates"| Critic
    end
```

Sources: [JSS/default_config.py:28-33](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Network Implementation

The Actor-Critic architecture is implemented with separate neural networks for the actor and critic, a design choice explicitly specified in the configuration (`vf_share_layers: False`). This separation allows for specialized representations at the cost of more parameters.

```mermaid
classDiagram
    class ActorCritic {
        +actor: Actor
        +critic: Critic
        +forward(x): Returns action_probs, state_value
    }
    
    class Actor {
        -linears: ModuleList
        +__init__(state_size, action_size, config)
        +forward(x): Returns action_probabilities
    }
    
    class Critic {
        -linears: ModuleList
        +__init__(state_size, config)
        +forward(x): Returns state_value
    }
    
    ActorCritic *-- Actor
    ActorCritic *-- Critic
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc]()

Both the actor and critic networks are implemented as fully connected neural networks with configurable depth and width. The default configuration specifies:
- Layer size: 1024 neurons
- Number of layers: 2

Sources: [JSS/default_config.py:19-20]()

## Actor (Policy) Network

The actor network is responsible for generating a probability distribution over possible actions. In the context of JSS, this involves:

1. Processing the environment observation
2. Applying action masking to ensure only legal operations are selected
3. Outputting action probabilities

```mermaid
graph TD
    subgraph "Actor Network"
        Input["Input:
        Environment Observation"] -->|"Flattened"| FC1["Fully Connected Layer 1
        (1024 neurons)"]
        FC1 -->|"tanh"| FC2["Fully Connected Layer 2
        (1024 neurons)"]
        FC2 -->|"tanh"| OutputLayer["Output Layer
        (action_size neurons)"]
        ActionMask["Action Mask
        (legal actions)"] --> MaskingOperation["Masking Operation"]
        OutputLayer --> MaskingOperation
        MaskingOperation -->|"softmax"| ActionProbs["Action Probabilities"]
    end
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc](), [JSS/default_config.py:19-20]()

## Critic (Value) Network

The critic network estimates the value of the current state, which is used to compute advantages for policy updates. It has a similar structure to the actor but outputs a single scalar value:

```mermaid
graph TD
    subgraph "Critic Network"
        Input["Input:
        Environment Observation"] -->|"Flattened"| FC1["Fully Connected Layer 1
        (1024 neurons)"]
        FC1 -->|"tanh"| FC2["Fully Connected Layer 2
        (1024 neurons)"]
        FC2 -->|"tanh"| OutputLayer["Output Layer
        (1 neuron)"]
        OutputLayer --> StateValue["State Value"]
    end
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc](), [JSS/default_config.py:19-20]()

## Network Initialization

Both networks use Xavier uniform initialization for their weights to ensure proper gradient flow during training. This is particularly important for deep networks with multiple layers.

```mermaid
graph LR
    subgraph "Network Initialization"
        Create["Create Network"] --> XavierInit["Xavier Uniform Initialization"]
        XavierInit --> Training["Begin Training"]
    end
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc]()

## Training Process

The Actor-Critic architecture is used within the PPO algorithm for training. The process involves:

1. Collecting experiences using the current policy
2. Computing advantages using the critic's value estimates
3. Updating both networks with PPO's objective function

The table below summarizes key PPO configuration parameters that affect the Actor-Critic training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `use_critic` | `True` | Enables critic network for value estimation |
| `vf_share_layers` | `False` | Actor and critic use separate networks |
| `vf_loss_coeff` | `1.0` | Weight of value function loss in total loss |
| `use_gae` | `True` | Uses Generalized Advantage Estimation |
| `gamma` | `1.0` | Discount factor for future rewards |
| `lambda` | `1.0` | GAE parameter for advantage calculation |
| `entropy_coeff` | `5e-4` | Coefficient for entropy regularization |
| `clip_param` | `0.3` | PPO clipping parameter for policy updates |
| `vf_clip_param` | `10.0` | Clipping parameter for value function |

Sources: [JSS/default_config.py:17-34]()

## Data Flow in Actor-Critic

The Actor-Critic architecture processes data in the following sequence during training:

```mermaid
sequenceDiagram
    participant Env as JSSEnv
    participant Actor
    participant Critic
    participant PPO as PPO Optimizer
    
    Env->>Actor: State (observation)
    Env->>Actor: Action mask
    Actor->>Actor: Process through network
    Actor->>PPO: Action probabilities
    PPO->>Env: Selected action
    Env->>Env: Execute action
    Env->>PPO: Reward, next state, done
    PPO->>Critic: State
    Critic->>PPO: State value estimate
    PPO->>PPO: Compute advantage
    PPO->>Actor: Update policy
    PPO->>Critic: Update value function
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc]()

## Advantages in Actor-Critic

The advantage function is a key component in Actor-Critic methods, measuring how much better an action is compared to the average action in a given state. It's calculated as:

A(s,a) = Q(s,a) - V(s)

Where:
- Q(s,a) is the action-value function (estimated from rewards and next state values)
- V(s) is the state-value function (output by the critic)

In this implementation, Generalized Advantage Estimation (GAE) is used for more stable advantage calculations:

```mermaid
graph TD
    subgraph "Advantage Calculation"
        Reward["Reward r_t"] --> Advantage
        NextValue["Next State Value V(s_{t+1})"] --> Advantage
        CurrentValue["Current State Value V(s_t)"] --> Advantage
        Advantage["Advantage A(s_t,a_t)"] --> PolicyUpdate["Policy Update"]
    end
```

Sources: [JSS/default_config.py:28-30](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Interaction with Action Masking

A unique aspect of this Actor-Critic implementation is its integration with action masking, which ensures only valid JSS operations are considered:

```mermaid
graph TD
    subgraph "Action Masking Integration"
        ActorOutput["Actor Raw Output"] --> Masking["Apply Action Mask"]
        ActionMask["Action Mask (from Environment)"] --> Masking
        Masking --> MaskedProbs["Masked Action Probabilities"]
        MaskedProbs --> ActionSampling["Sample Action"]
    end
```

Sources: [JSS/__pycache__/ppo.cpython-37.pyc]()

## Loss Functions

The Actor-Critic architecture uses two main loss functions:

1. **Actor Loss**: PPO clipped surrogate objective function
2. **Critic Loss**: MSE between predicted values and target values

The combined loss includes both components plus an entropy term for exploration:

```
Total Loss = Actor Loss + vf_loss_coeff * Critic Loss - entropy_coeff * Entropy
```

The table below shows the weight coefficients:

| Loss Component | Coefficient | Default Value |
|----------------|-------------|---------------|
| Actor Loss | 1.0 | 1.0 |
| Critic Loss | `vf_loss_coeff` | 1.0 |
| Entropy | `entropy_coeff` | 5e-4 |

Sources: [JSS/default_config.py:32-34](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Configuration and Customization

The Actor-Critic architecture can be customized through the configuration parameters in `default_config.py`. Key parameters affecting the architecture include:

```python
# Neural network structure
'layer_size': 1024,
'layer_nb': 2,

# Actor-Critic specific parameters
'use_critic': True,
'use_gae': True,
'vf_share_layers': False,
'vf_loss_coeff': 1.0,
'entropy_coeff': 5e-4,
```

Sources: [JSS/default_config.py:19-34]()

## Integration with PPO

The Actor-Critic architecture is tightly integrated with the PPO algorithm, providing the necessary components for policy optimization:

```mermaid
graph TD
    subgraph "PPO-Actor-Critic Integration"
        Environment["JSS Environment"] -->|"States, Rewards"| PPOTrainer["PPO Trainer"]
        PPOTrainer -->|"Configure"| ActorCritic["Actor-Critic Architecture"]
        ActorCritic -->|"Action Probabilities"| PPOTrainer
        ActorCritic -->|"State Values"| PPOTrainer
        PPOTrainer -->|"Update Networks"| ActorCritic
        PPOTrainer -->|"Actions"| Environment
    end
```

Sources: [JSS/default_config.py:5-41](), [JSS/__pycache__/ppo.cpython-37.pyc]()

## Summary

The Actor-Critic architecture forms the backbone of the reinforcement learning approach in this JSS system. By combining policy and value networks, it enables effective learning of scheduling strategies. The implementation utilizes separate networks for actor and critic, with configurable depth and width, and integrates with action masking to ensure valid scheduling decisions. This architecture, when combined with PPO, provides a powerful framework for tackling complex JSS problems.

---

# Page: Additional Components

# Additional Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__init__.py](JSS/__init__.py)
- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



This page documents the auxiliary components of the RL-Job-Shop-Scheduling system that support the core training functionality but are not part of the main PPO algorithm or environment. The primary focus is on the Prioritized Replay Buffer, which enhances training efficiency by prioritizing important experiences.

## System Context

The additional components documented here provide essential supporting functionality to the main training system. The most significant of these is the Prioritized Replay Buffer, which improves sample efficiency during the RL training process.

```mermaid
flowchart TD
    subgraph "Core Training System"
        PPO["PPO Trainer"]
        Model["FCMaskedActionsModelTF"]
    end
    
    subgraph "Environment"
        JSS["JSSEnv"]
    end
    
    subgraph "Additional Components"
        PER["PrioritizedReplayBuffer"]
        Exp["Experience"]
        Callbacks["CustomCallbacks"]
    end
    
    PPO -->|"Uses"| Model
    PPO -->|"Interacts with"| JSS
    PPO -->|"Stores experiences in"| PER
    PPO -->|"Tracks metrics with"| Callbacks
    PER -->|"Contains"| Exp
    JSS -->|"Provides state, reward, done"| Exp
    Callbacks -->|"Calculates makespan"| JSS
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`, `JSS/__pycache__/CustomCallbacks.cpython-37.pyc`

## Prioritized Replay Buffer

The Prioritized Replay Buffer is an enhanced experience replay mechanism that improves learning efficiency by sampling important transitions more frequently during training. Rather than sampling experiences uniformly, this buffer prioritizes experiences based on their temporal difference (TD) error, focusing learning on experiences from which the agent can learn the most.

### Architecture and Implementation

The implementation consists of two main classes:

```mermaid
classDiagram
    class Experience {
        +step: int
        +error: float
        +current_state_value: float
        +state: array
        +action: int
        +reward: float
        +next_state: array
        +done: bool
        +legal_actions: array
        +__init__(state, action, reward, next_state, done, legal_actions)
        +__str__()
    }
    
    class PrioritizedReplayBuffer {
        +max_size: int
        +size: int
        +epsilon: float
        +alpha: float
        +beta: float
        +beta_step: float
        +priorities: array
        +experiences: array
        +__init__(max_size, epsilon, alpha, beta, beta_step)
        +_get_priority(error)
        +add(experience, error)
        +sample(batch_size)
        +update(idxes, errors)
        +__len__()
    }
    
    PrioritizedReplayBuffer --> Experience : "stores"
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`, `JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc`

### Configuration Parameters

The Prioritized Replay Buffer is configurable with the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_size` | N/A | Maximum number of experiences to store in the buffer |
| `epsilon` | 0.01 | Small constant that ensures all experiences have non-zero sampling probability |
| `alpha` | 0.6 | Controls the amount of prioritization (0 = uniform sampling, 1 = fully prioritized) |
| `beta` | 0.4 | Importance sampling correction factor to counteract the bias introduced by non-uniform sampling |
| `beta_step` | 0.001 | Increment for beta parameter after each update, annealing beta toward 1 |

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### Experience Class

The `Experience` class encapsulates a single interaction between the agent and the environment:

```mermaid
classDiagram
    class Experience {
        +step: int
        +error: float
        +current_state_value: float
        +state: array
        +action: int
        +reward: float
        +next_state: array
        +done: bool
        +legal_actions: array
    }
```

Each field serves a specific purpose:
- `step`: The timestep at which this experience occurred
- `error`: The TD error for this experience, used for prioritization
- `current_state_value`: The estimated value of the state according to the critic
- `state`: The observation from the environment
- `action`: The action taken by the agent
- `reward`: The reward received for taking the action
- `next_state`: The resulting observation after taking the action
- `done`: Boolean indicating whether the episode ended
- `legal_actions`: Mask of legal actions available in the state

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### PrioritizedReplayBuffer Operations

The buffer provides several key operations:

1. **Adding Experiences**:
   - Method: `add(experience, error)`
   - When an experience occurs, it's stored with an initial priority based on its TD error
   - If the buffer is full, the experience replaces a random existing one

2. **Sampling Experiences**:
   - Method: `sample(batch_size)`
   - Experiences are sampled with probability proportional to their priority raised to power `alpha`
   - Returns a batch of experiences, their indices, and importance sampling weights

3. **Updating Priorities**:
   - Method: `update(idxes, errors)`
   - After learning from a batch, the TD errors are recalculated and the priorities updated
   - This ensures that the sampling distribution evolves as learning progresses

4. **Priority Calculation**:
   - Method: `_get_priority(error)`
   - Transforms the TD error into a priority value using: `(|error| + epsilon)^alpha`

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### Integration with Training Loop

The Prioritized Replay Buffer integrates with the PPO training loop as follows:

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "JSSEnv"
    participant Buffer as "PrioritizedReplayBuffer"
    participant Model as "FCMaskedActionsModelTF"
    
    Agent->>Env: Take action
    Env->>Agent: Return next_state, reward, done
    Agent->>Model: Compute TD error
    Agent->>Buffer: add(experience, error)
    
    loop Training Update
        Agent->>Buffer: sample(batch_size)
        Buffer->>Agent: Return batch, indices, weights
        Agent->>Model: Update model using batch
        Agent->>Model: Compute new TD errors
        Agent->>Buffer: update(indices, new_errors)
    end
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

## Custom Callbacks

The system includes a `CustomCallbacks` class that extends Ray RLlib's `DefaultCallbacks` to track additional metrics during training.

### CustomCallbacks Implementation

```mermaid
classDiagram
    class DefaultCallbacks {
        +on_episode_end(worker, base_env, policies, episode, kwargs)
        +other_callback_methods()
    }
    
    class CustomCallbacks {
        +__init__(legacy_callbacks_dict)
        +on_episode_end(worker, base_env, policies, episode, kwargs)
    }
    
    DefaultCallbacks <|-- CustomCallbacks : "extends"
```

The primary function of `CustomCallbacks` is to calculate and log the makespan metric at the end of each episode:

- **Makespan**: The total time required to complete all jobs, which is the main objective to minimize in job shop scheduling

This is implemented in the `on_episode_end` method, which retrieves the `last_time_step` from the environment and adds it to the episode's custom metrics as `make_span`.

Sources: `JSS/__pycache__/CustomCallbacks.cpython-37.pyc`

## Benefits of These Additional Components

1. **Improved Learning Efficiency**: The Prioritized Replay Buffer accelerates learning by focusing on the most informative experiences.

2. **Better Sample Efficiency**: Important transitions are sampled more frequently, reducing the number of environment interactions needed.

3. **Enhanced Performance Tracking**: Custom callbacks provide domain-specific metrics like makespan that are essential for evaluating the quality of job shop schedules.

4. **Reduced Variance**: By focusing on high-error experiences, the variance in gradient updates is reduced, leading to more stable training.

These components complement the core PPO algorithm and JSS environment to create a more efficient and effective training system for solving the job shop scheduling problem.

---

# Page: Prioritized Replay Buffer

# Prioritized Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the Prioritized Replay Buffer component used in the RL-Job-Shop-Scheduling system. The Prioritized Replay Buffer enhances training efficiency by allowing the RL agent to learn more effectively from important experiences. This page explains the implementation details, including the `Experience` and `PrioritizedReplayBuffer` classes, their interactions, and how they integrate with the training pipeline.

## Overview

Prioritized Experience Replay (PER) is a technique that improves the efficiency of learning in reinforcement learning by prioritizing experiences based on their temporal-difference (TD) error. Instead of uniformly sampling from a replay buffer, PER assigns higher probabilities to experiences with larger errors, allowing the agent to learn more effectively from surprising or unexpected transitions.

In the RL-Job-Shop-Scheduling system, the PER implementation consists of two main classes:
1. `Experience` - represents individual transition tuples
2. `PrioritizedReplayBuffer` - stores experiences and implements prioritized sampling

The buffer plays a crucial role in the training pipeline by storing past experiences and strategically selecting which ones to learn from.

### Diagram: Prioritized Replay Buffer in Training Pipeline

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "JSS Environment"
    participant Buffer as "PrioritizedReplayBuffer"
    participant Model as "FCMaskedActionsModelTF"
    
    Agent->>Env: Take action
    Env->>Agent: Provide state, reward, done
    Agent->>Buffer: Store Experience(state, action, reward, next_state, done, legal_actions)
    
    Note over Buffer: Compute priority based on TD error
    
    Agent->>Buffer: Request batch for training
    Buffer->>Buffer: Sample based on priorities
    Buffer->>Agent: Return prioritized batch with importance weights
    Agent->>Model: Update model parameters
    Agent->>Buffer: Update priorities with new TD errors
```

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc]()

## Implementation Details

### Classes and Their Relationships

The Prioritized Replay Buffer implementation consists of two main classes that work together to provide prioritized experience replay functionality.

```mermaid
classDiagram
    class Experience {
        +int step
        +float error
        +float current_state_value
        +state
        +action
        +reward
        +next_state
        +bool done
        +legal_actions
        +__init__(state, action, reward, next_state, done, legal_actions)
        +__str__()
    }
    
    class PrioritizedReplayBuffer {
        +int max_size
        +int size
        +float epsilon
        +float alpha
        +float beta
        +float beta_step
        +numpy.array priorities
        +numpy.array experiences
        +__init__(max_size, epsilon, alpha, beta, beta_step)
        +_get_priority(error)
        +add(experience, error)
        +sample(batch_size)
        +update(idxes, errors)
        +__len__()
    }
    
    PrioritizedReplayBuffer o-- Experience : contains
```

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc]()

### Experience Class

The `Experience` class encapsulates a single transition tuple from the reinforcement learning environment. It stores all the information needed for the agent to learn from this experience.

#### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `step` | int | The timestep at which this experience occurred |
| `error` | float | The TD error associated with this experience |
| `current_state_value` | float | The estimated value of the current state |
| `state` | any | The state representation |
| `action` | any | The action taken |
| `reward` | float | The reward received |
| `next_state` | any | The resulting state |
| `done` | bool | Whether this experience ended the episode |
| `legal_actions` | any | Available actions at this state |

The `Experience` class provides a simple constructor and a string representation for debugging purposes.

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc]()

### PrioritizedReplayBuffer Class

The `PrioritizedReplayBuffer` class maintains a collection of experiences and implements the prioritized sampling mechanism.

#### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_size` | int | N/A | Maximum number of experiences to store |
| `epsilon` | float | 0.01 | Small constant added to errors to ensure non-zero sampling probability |
| `alpha` | float | 0.6 | Parameter controlling how much prioritization is used (0 = no prioritization, 1 = full prioritization) |
| `beta` | float | 0.4 | Parameter for importance sampling correction (starts low and anneals to 1) |
| `beta_step` | float | 0.001 | Amount to increase beta after each sampling |

#### Core Methods

##### _get_priority(error)

Transforms the TD error into a priority value using the formula:
```
priority = (|error| + epsilon) ^ alpha
```

This ensures that all experiences have at least a small probability of being sampled, and higher errors lead to higher priorities.

##### add(experience, error)

Adds a new experience to the buffer with its associated error. If the buffer is not yet full, it adds the experience to the end. Otherwise, it randomly replaces an existing experience.

##### sample(batch_size)

This is the core functionality of the Prioritized Replay Buffer. It:
1. Converts priorities to probabilities
2. Samples `batch_size` indices according to these probabilities
3. Calculates importance sampling weights to correct for the bias introduced by non-uniform sampling
4. Returns the sampled experiences, indices, and weights

##### update(idxes, errors)

Updates the priorities of the experiences at the given indices with new error values. This is typically called after the agent has computed new TD errors for the sampled experiences.

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](), [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc]()

## Integration with the Training System

The Prioritized Replay Buffer is an integral part of the training pipeline in the RL-Job-Shop-Scheduling system. Here's how it fits into the larger architecture:

```mermaid
graph TD
    subgraph "Training System"
        Main["main.py"] --> PPO["PPO Trainer"]
        PPO --> |Uses| Model["FCMaskedActionsModelTF"]
        PPO --> |Interacts with| JSS["JSSEnv:jss-v1"]
        PPO --> |Stores experiences in| Buffer["PrioritizedReplayBuffer"]
    end
    
    subgraph "Buffer Components"
        Buffer --> |Contains| Experience["Experience Objects"]
        Buffer --> |Methods| Add["add()"]
        Buffer --> |Methods| Sample["sample()"]
        Buffer --> |Methods| Update["update()"]
    end
    
    subgraph "Training Process"
        JSS --> |Generate transitions| Experience
        PPO --> |Request batch| Sample
        PPO --> |Learn from batch| Model
        PPO --> |Update priorities| Update
    end
```

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](), [JSS/__pycache__/__init__.cpython-38.pyc]()

### Data Flow During Training

1. **Experience Collection**:
   - The agent interacts with the JSS environment, generating state-action-reward-next_state transitions
   - These transitions are wrapped in `Experience` objects and added to the buffer

2. **Batch Sampling**:
   - During training updates, the agent requests a batch of experiences from the buffer
   - The buffer samples experiences based on their priorities (higher TD errors = higher sampling probability)
   - The buffer also returns importance sampling weights to correct for the bias introduced by non-uniform sampling

3. **Learning and Priority Updates**:
   - The agent uses the sampled experiences to update its model parameters
   - New TD errors are computed for the sampled experiences
   - These errors are sent back to the buffer to update the priorities of the corresponding experiences

## Configuration and Best Practices

### Hyperparameters

The Prioritized Replay Buffer has several hyperparameters that can be tuned to optimize performance:

| Parameter | Typical Range | Effect |
|-----------|---------------|--------|
| `max_size` | 10,000 - 1,000,000 | Larger buffers can store more experience but require more memory |
| `alpha` | 0.4 - 0.8 | Higher values increase the effect of prioritization |
| `beta` | 0.4 (annealing to 1.0) | Starts low and increases over time to correct for sampling bias |
| `epsilon` | 0.01 - 0.1 | Ensures all experiences have at least a small sampling probability |

### Best Practices

1. **Buffer Size**: 
   - Set `max_size` large enough to capture diverse experiences but not so large that it includes outdated policy behavior.

2. **Annealing Beta**:
   - Start with a lower `beta` (around 0.4) and gradually increase it to 1.0 over the course of training.
   - This helps to correct the bias introduced by prioritized sampling as training progresses.

3. **Error Metrics**:
   - The most common error metric is the TD error, but other metrics can be used depending on the specific RL algorithm.

4. **Initial Priorities**:
   - Set a high initial priority for new experiences to ensure they are sampled at least once.

## Implementation Notes

The implementation in this codebase is a standalone version rather than using an existing library implementation. This allows for customization specific to the JSS problem:

1. The buffer is tailored to store experiences with legal_actions, which is specific to the action masking approach used in this project.

2. The Experience class includes additional information like current_state_value and step, which helps with debugging and analysis.

3. The PrioritizedReplayBuffer is designed to work with the PPO algorithm used for training.

Sources: [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](), [JSS/__pycache__/__init__.cpython-38.pyc]()

---

# Page: Alternative Approaches

# Alternative Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ta01.gif](ta01.gif)

</details>



This document outlines the alternative approaches to Job Shop Scheduling (JSS) problems implemented in this repository alongside the main Reinforcement Learning solution. We cover Constraint Programming (CP) using OR-Tools and traditional dispatching rules (FIFO and MWTR), explaining how they work, their implementation details, and their comparative strengths and weaknesses. For information about the main RL approach, see [Training System](#2).

## Overview of Alternative Approaches

The repository implements multiple approaches to solving the JSS problem to provide a comprehensive comparison between traditional methods and the reinforcement learning approach.

```mermaid
flowchart TD
    subgraph "JSS Problem Solving Approaches"
        JSS["Job Shop Scheduling Problem"]
        JSS --> RL["Reinforcement Learning (Main Approach)"]
        JSS --> CP["Constraint Programming (OR-Tools)"]
        JSS --> DR["Dispatching Rules"]
        
        DR --> FIFO["FIFO Rule"]
        DR --> MWTR["MWTR Rule"]
    end
```

Sources: [README.md:52-56]()

## Constraint Programming Approach

Constraint Programming (CP) is a traditional optimization method that expresses the JSS problem as a set of variables and constraints. This repository uses Google's OR-Tools library to implement a CP solution.

### Implementation Details

The CP approach is implemented in the `CP.py` file. It builds a model of the JSS problem with constraints that:
1. Ensure operations follow job precedence requirements
2. Prevent machine overlaps
3. Define the makespan objective to minimize

```mermaid
flowchart TB
    subgraph "Constraint Programming Solution Flow"
        Input["Input: JSS Instance"] --> Model["Create CP Model"]
        Model --> Variables["Define Variables:\n- Start times for each operation\n- End times\n- Makespan"]
        Variables --> Constraints["Add Constraints:\n- Operation precedence\n- No machine overlap\n- Makespan definition"]
        Constraints --> Solver["Configure CP-SAT Solver"]
        Solver --> Solution["Solve and Extract Solution"]
        Solution --> Output["Output: Optimal Schedule"]
    end
```

Sources: [JSS/CP.py]()

### Usage

The CP solver serves as a benchmark for the RL approach, providing optimal or near-optimal solutions for comparison. Unlike the RL approach, CP guarantees optimality for problems it can solve completely, but may struggle with larger instances due to computational complexity.

## Dispatching Rules

Dispatching rules are simple heuristic methods that make scheduling decisions based on predefined priority rules. They are widely used in practice due to their simplicity and low computational requirements.

### FIFO (First In, First Out)

The FIFO rule schedules operations in the order they become available, without considering other attributes like processing time or job priority.

### MWTR (Most Work Time Remaining)

The MWTR rule prioritizes jobs with the most remaining processing time, helping to reduce the overall makespan by addressing potential bottleneck jobs first.

```mermaid
flowchart TD
    subgraph "Dispatching Rules Implementation"
        Input["Input: JSS Instance"] --> Rules["Apply Dispatching Rule"]
        Rules --> FIFO_Rule["FIFO Rule:\nPrioritize by arrival time"]
        Rules --> MWTR_Rule["MWTR Rule:\nPrioritize by remaining work time"]
        FIFO_Rule --> Schedule["Generate Schedule"]
        MWTR_Rule --> Schedule
        Schedule --> Output["Output: Heuristic Solution"]
    end
```

Sources: [JSS/dispatching_rules/]()

### Implementation Architecture

The dispatching rules are implemented in separate modules within the `dispatching_rules` directory:

```mermaid
classDiagram
    class FIFO_Rule {
        +select_operation(available_operations)
        -_sort_by_arrival_time(operations)
    }
    
    class MWTR_Rule {
        +select_operation(available_operations)
        -_calculate_remaining_time(job)
        -_sort_by_remaining_time(operations)
    }
    
    class Dispatcher {
        +environment
        +rule
        +run_until_complete()
        -_apply_action(action)
    }
    
    Dispatcher --> FIFO_Rule : uses
    Dispatcher --> MWTR_Rule : uses
```

Sources: [JSS/dispatching_rules/]()

## Comparison Between Approaches

Each approach has distinctive characteristics that make it suitable for different scenarios:

| Approach | Optimality | Computational Complexity | Adaptability | Solution Time |
|----------|------------|--------------------------|--------------|--------------|
| Reinforcement Learning | Near-optimal | High during training, low during inference | High | Fast after training |
| Constraint Programming | Optimal (if completed) | Exponential with problem size | Low | Slow for large instances |
| FIFO Rule | Sub-optimal | Very low | None | Very fast |
| MWTR Rule | Sub-optimal (better than FIFO) | Very low | None | Very fast |

### Performance Analysis Framework

The repository provides a framework to compare these different approaches:

```mermaid
flowchart TD
    subgraph "Performance Comparison Framework"
        Input["Input: JSS Instance Set"] --> RL_Approach["RL Approach"]
        Input --> CP_Approach["CP Approach"]
        Input --> DR_Approach["Dispatching Rules"]
        
        RL_Approach --> Results["Collect Results"]
        CP_Approach --> Results
        DR_Approach --> Results
        
        Results --> Metrics["Calculate Metrics:\n- Makespan\n- Runtime\n- Optimality Gap"]
        Metrics --> Analysis["Generate Analysis"]
    end
```

Sources: [JSS/default_config.py](), [JSS/CustomCallbacks.py]()

### When to Use Each Approach

1. **Reinforcement Learning**:
   - For recurring JSS problems where training investment pays off
   - When adaptation to changing conditions is required
   - For large problems where CP becomes computationally intractable

2. **Constraint Programming**:
   - For smaller instances where optimality is guaranteed
   - When solving the problem once (no training needed)
   - As a benchmark to evaluate other approaches

3. **Dispatching Rules**:
   - When computational resources are limited
   - For dynamic environments requiring immediate decisions
   - As a baseline comparison for more sophisticated approaches

## Code Integration

The alternative approaches are designed to work with the same JSS environment used by the RL solution, allowing for direct comparison:

```mermaid
flowchart TB
    subgraph "Code Integration of Alternative Approaches"
        JSS_Env["JSSEnv Class"] --> RL["RL Solution\n(main.py)"]
        JSS_Env --> CP["CP Solution\n(CP.py)"]
        JSS_Env --> DR["Dispatching Rules\n(dispatching_rules/)"]
        
        RL --> Metrics["Performance Metrics\n- Makespan\n- Tardiness"]
        CP --> Metrics
        DR --> Metrics
        
        Metrics --> Comparison["Comparative Analysis"]
    end
```

Sources: [JSS/main.py](), [JSS/CP.py](), [JSS/dispatching_rules/]()

## Experimental Results

The repository facilitates running experiments with all approaches and comparing their performance. Results are generally tracked using Weights & Biases (WandB) or can be logged through other mechanisms.

For details on running experiments and analyzing results, see [Experimental Results](#7).

Sources: [README.md:31-36]()

---

# Page: Experimental Results

# Experimental Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/CustomCallbacks.py](JSS/CustomCallbacks.py)
- [JSS/default_config.py](JSS/default_config.py)
- [JSS/main.py](JSS/main.py)

</details>



This page documents how to run experiments using the RL-Job-Shop-Scheduling framework and how to track, analyze, and visualize the results. The system uses Weights & Biases (WandB) for experiment tracking and provides tools for comparing the performance of reinforcement learning approaches against baseline methods.

For detailed information about the training system configuration, see [Training System](#2).

## Experiment Setup and Configuration

The experimental framework is designed to make it easy to configure and run experiments with different parameters and track their results. The primary configuration is handled through the default configuration dictionary.

```mermaid
graph TD
    Config["Configuration Setup"] --> |"Initialize"| WandB["Weights & Biases"]
    Config --> |"Configure"| Trainer["PPO Trainer"]
    Config --> |"Set up"| Env["JSS Environment"]
    Trainer --> |"Produces"| Results["Training Results"]
    Results --> |"Logged to"| WandB
    Results --> |"Custom Metrics"| Metrics["Makespan & Performance Metrics"]
    Metrics --> |"Logged to"| WandB
```

### Configuration Parameters

The system comes with a default configuration in `main.py` that can be adjusted for different experimental needs:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Environment | `env`, `instance_path` | Define which JSS problem instance to use |
| Neural Network | `layer_size`, `layer_nb` | Configure model architecture |
| PPO Algorithm | `lr`, `clip_param`, `entropy_coeff` | Control the PPO training behavior |
| Training Process | `train_batch_size`, `num_workers`, `sgd_minibatch_size` | Configure resource usage and batch sizes |
| Experiment | `time_total_s` | Set the experiment duration |

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Running Experiments

To run an experiment, you can execute the `main.py` script which initializes WandB tracking, sets up the environment, and starts the training process:

```mermaid
sequenceDiagram
    participant User
    participant Script as main.py
    participant WandB as "Weights & Biases"
    participant Trainer as "PPO Trainer"
    participant Env as "JSS Environment"
    
    User->>Script: Execute main.py
    Script->>WandB: wandb.init(config=default_config)
    Script->>Trainer: Initialize PPOTrainer
    
    loop Training Process
        Trainer->>Env: Interact
        Env->>Trainer: Observations, rewards
        Trainer->>Trainer: train()
        Trainer->>Script: Return results
        Script->>WandB: Log metrics
    end
    
    Script->>User: Training complete
```

The training loop runs until the time limit is reached (defined by `time_total_s` in the stop condition). During training, results are continuously logged to WandB.

Sources: [JSS/main.py:147-156]()

## Tracking Metrics

The system tracks several important metrics during training:

1. **Makespan**: The primary performance metric for JSS problems, measured through custom callbacks
2. **Rewards**: Cumulative rewards achieved during each episode
3. **Loss metrics**: Actor loss, critic loss, and entropy values
4. **Training statistics**: Batch sizes, learning rates, etc.

### Custom Metrics

The `CustomCallbacks` class is used to capture custom metrics that aren't tracked by default in the PPO implementation:

```python
def on_episode_end(self, worker, base_env, policies, episode, **kwargs):
    env = base_env.get_unwrapped()[0]
    if env.last_time_step != float('inf'):
        episode.custom_metrics['make_span'] = env.last_time_step
```

This callback captures the makespan (final completion time) at the end of each episode and adds it to the metrics logged to WandB.

Sources: [JSS/CustomCallbacks.py:9-20]()

## Visualizing Results in Weights & Biases

Experiment results are automatically logged to Weights & Biases, providing a comprehensive dashboard for visualization and analysis.

```mermaid
flowchart TD
    Results["Experiment Results"] --> LoggedMetrics["Logged Metrics"]
    Results --> Config["Configuration Parameters"]
    
    LoggedMetrics --> StandardMetrics["Standard Metrics:<br>- rewards<br>- losses<br>- training stats"]
    LoggedMetrics --> CustomMetrics["Custom Metrics:<br>- makespan"]
    
    StandardMetrics --> WandB["WandB Dashboard"]
    CustomMetrics --> WandB
    Config --> WandB
    
    WandB --> Plots["Interactive Plots"]
    WandB --> Compare["Experiment Comparison"]
    WandB --> Export["Data Export"]
```

Key visualizations available in the WandB dashboard include:

1. **Learning curves**: Shows how metrics like makespan and rewards evolve during training
2. **Parameter importance**: Helps identify which hyperparameters have the most impact on performance
3. **Experiment comparison**: Allows side-by-side comparison of different runs with varied configurations

Sources: [JSS/main.py:104](), [JSS/main.py:152-153]()

## WandB Integration

The integration with Weights & Biases is handled in the `main.py` file through the following key components:

1. **Initialization**: `wandb.init(config=default_config)` initializes WandB with the configuration
2. **Result processing**: `_handle_result()` function processes training results before logging
3. **Logging**: `wandb.log(log)` sends metrics to WandB for tracking and visualization

```mermaid
classDiagram
    class WandBIntegration {
        +wandb.init()
        +_handle_result()
        +wandb.log()
    }
    
    class TrainingResults {
        +metrics
        +config_updates
    }
    
    class ResultProcessor {
        +_handle_result()
        -_exclude_results
        -_config_results
    }
    
    WandBIntegration --> TrainingResults: processes
    WandBIntegration --> ResultProcessor: uses
```

The `_handle_result` function separates metrics that should be logged from configuration updates, ensuring clean and organized experiment tracking.

Sources: [JSS/main.py:38-58](), [JSS/main.py:151-153]()

## Comparing Methods

The experimental framework allows for comparing different approaches to the JSS problem:

1. **RL approach**: The PPO agent with masked actions
2. **Constraint Programming**: Implemented in CP.py (mentioned in overview)
3. **Dispatching Rules**: Traditional heuristics like FIFO and MWTR

To compare these methods, you can:

1. Run each method on the same instance sets
2. Log results to WandB with appropriate method tags
3. Compare the makespan achieved by each method

## Running Experiments with Different Configurations

To experiment with different hyperparameters or model architectures:

1. Modify the configuration parameters in `main.py` or create a new configuration dictionary
2. Update the WandB initialization with the new configuration
3. Run the experiment and compare results with previous runs in the WandB dashboard

### Key Parameters to Experiment With

| Parameter | Purpose | Suggested Values to Try |
|-----------|---------|-------------------------|
| `layer_size` | Size of hidden layers | 128, 256, 512, 1024 |
| `layer_nb` | Number of hidden layers | 1, 2, 3, 4 |
| `lr` | Learning rate | 1e-3 to 1e-5 |
| `clip_param` | PPO clipping parameter | 0.1, 0.2, 0.3 |
| `entropy_coeff` | Entropy coefficient | 1e-3 to 1e-5 |

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Best Practices for Experiments

1. **Use consistent instance sets**: When comparing approaches, use the same set of JSS instances
2. **Run multiple seeds**: To account for randomness, run experiments with different random seeds
3. **Track resource usage**: Monitor training time and resource consumption alongside performance metrics
4. **Save best models**: Export models that achieve the best performance for later use
5. **Document experiment parameters**: Keep clear records of configuration changes for each experiment

By following these practices and utilizing the WandB integration, you can effectively run experiments, track results, and draw meaningful conclusions about the performance of different approaches to the JSS problem.