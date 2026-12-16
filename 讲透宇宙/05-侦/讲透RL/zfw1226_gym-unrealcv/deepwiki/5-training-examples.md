<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 5 Training Examples · fetched 2026-12-07 -->

# Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ddpg/constants.py](example/ddpg/constants.py)
- [example/ddpg/run.py](example/ddpg/run.py)
- [example/dqn/constants.py](example/dqn/constants.py)
- [example/dqn/dqn.py](example/dqn/dqn.py)
- [example/dqn/run.py](example/dqn/run.py)
- [example/random/random_agent.py](example/random/random_agent.py)
- [example/random/random_agent_multi.py](example/random/random_agent_multi.py)
- [example/utils/preprocessing.py](example/utils/preprocessing.py)

</details>



This document provides an overview of the training examples and baseline agents available in gym-unrealcv. These examples demonstrate how to implement reinforcement learning algorithms with the provided environments and serve as starting points for custom training implementations.

For detailed implementation guides of specific algorithms, see [DQN Training Example](#5.1), [DDPG Training Example](#5.2), and [Baseline Agents and Testing](#5.3).

## Available Training Examples

The gym-unrealcv repository includes several categories of training examples designed to demonstrate different reinforcement learning approaches:

| Example Type | Implementation | Environment Compatibility | Key Features |
|--------------|----------------|---------------------------|--------------|
| Random Agents | `RandomAgent` class | All environments | Baseline performance, environment testing |
| DQN Training | Deep Q-Network | Discrete action spaces | Experience replay, target networks, epsilon-greedy |
| DDPG Training | Deep Deterministic Policy Gradient | Continuous action spaces | Actor-critic, continuous control |
| Multi-Agent | Multi-agent random | Multi-agent environments | Coordinated agent control |

## Training Pipeline Architecture

The training examples follow a consistent architecture that integrates with the gym-unrealcv environment system:

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONSTANTS["constants.py<br/>Hyperparameters & Settings"]
        ENV_SETTINGS["Environment Configuration<br/>JSON Settings"]
    end
    
    subgraph "Training Loop"
        MAIN_SCRIPT["run.py<br/>Main Training Script"]
        AGENT_CLASS["Agent Implementation<br/>DQN/DDPG/RandomAgent"]
        MEMORY["Experience Buffer<br/>Memory Management"]
    end
    
    subgraph "Environment Integration"
        GYM_ENV["gym.make(ENV_NAME)<br/>Environment Instance"]
        WRAPPERS["Environment Wrappers<br/>Monitor, Preprocessing"]
        UNREALCV["UnrealCV Communication<br/>Simulation Backend"]
    end
    
    subgraph "Data Processing"
        PREPROCESSING["preprocessing.py<br/>Image Processing"]
        OBSERVATION["Observation Processing<br/>Resize, Grayscale, Normalize"]
        STATE_STACK["State Stacking<br/>Temporal Information"]
    end
    
    subgraph "Model Management"
        NETWORKS["Neural Networks<br/>Q-Network, Actor, Critic"]
        CHECKPOINTS["Model Persistence<br/>Weights, Parameters"]
        LOGGING["Training Metrics<br/>Rewards, Loss, Performance"]
    end
    
    CONSTANTS --> MAIN_SCRIPT
    ENV_SETTINGS --> GYM_ENV
    MAIN_SCRIPT --> AGENT_CLASS
    MAIN_SCRIPT --> GYM_ENV
    
    GYM_ENV --> WRAPPERS
    WRAPPERS --> UNREALCV
    
    AGENT_CLASS --> MEMORY
    AGENT_CLASS --> NETWORKS
    
    GYM_ENV --> PREPROCESSING
    PREPROCESSING --> OBSERVATION
    OBSERVATION --> STATE_STACK
    STATE_STACK --> AGENT_CLASS
    
    AGENT_CLASS --> CHECKPOINTS
    MAIN_SCRIPT --> LOGGING
```

Sources: [example/dqn/run.py:1-155](), [example/ddpg/run.py:1-142](), [example/random/random_agent.py:1-56]()

## Example Organization and Structure

The training examples are organized in a hierarchical structure that separates algorithm implementations, utilities, and configuration:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        DQN_DIR["example/dqn/<br/>Deep Q-Network"]
        DDPG_DIR["example/ddpg/<br/>DDPG Implementation"]
        RANDOM_DIR["example/random/<br/>Baseline Agents"]
    end
    
    subgraph "DQN Components"
        DQN_RUN["run.py<br/>Training Loop"]
        DQN_AGENT["dqn.py<br/>DeepQ Class"]
        DQN_CONST["constants.py<br/>DQN Hyperparameters"]
    end
    
    subgraph "DDPG Components"
        DDPG_RUN["run.py<br/>Training Loop"]
        DDPG_CONST["constants.py<br/>DDPG Hyperparameters"]
    end
    
    subgraph "Random Agent Components"
        RANDOM_SINGLE["random_agent.py<br/>Single Agent"]
        RANDOM_MULTI["random_agent_multi.py<br/>Multi-Agent"]
    end
    
    subgraph "Shared Utilities"
        UTILS["example/utils/<br/>Shared Components"]
        PREPROCESSING["preprocessing.py<br/>Image Processing"]
        MEMORY["memory.py<br/>Experience Replay"]
        IO_UTIL["io_util.py<br/>Logging & I/O"]
    end
    
    DQN_DIR --> DQN_RUN
    DQN_DIR --> DQN_AGENT
    DQN_DIR --> DQN_CONST
    
    DDPG_DIR --> DDPG_RUN
    DDPG_DIR --> DDPG_CONST
    
    RANDOM_DIR --> RANDOM_SINGLE
    RANDOM_DIR --> RANDOM_MULTI
    
    DQN_RUN --> UTILS
    DDPG_RUN --> UTILS
    
    UTILS --> PREPROCESSING
    UTILS --> MEMORY
    UTILS --> IO_UTIL
```

Sources: [example/dqn/run.py:1-9](), [example/ddpg/run.py:1-11](), [example/random/random_agent.py:1-7](), [example/utils/preprocessing.py:1-57]()

## Configuration System

Training examples use a standardized configuration system through `constants.py` files that define hyperparameters, paths, and training settings:

### Core Configuration Parameters

| Parameter Category | DQN Example | DDPG Example | Purpose |
|-------------------|-------------|--------------|---------|
| Environment | `ENV_NAME` | `ENV_NAME` | Target environment identifier |
| Training Control | `TRAIN`, `CONTINUE` | `TRAIN`, `CONTINUE` | Training mode and resumption |
| Network Architecture | `INPUT_SIZE`, `BATCH_SIZE` | `INPUT_SIZE`, `BATCH_SIZE` | Model dimensions |
| Learning Parameters | `LEARNING_RATE`, `GAMMA` | `LEARNINGRATE_ACTOR`, `LEARNINGRATE_CRITIC` | Optimization settings |
| Exploration | `INITIAL_EPSILON`, `FINAL_EPSILON` | `INITIAL_EPSILON`, `FINAL_EPSILON` | Exploration strategy |
| Memory Management | `MEMORY_SIZE`, `LEARN_START_STEP` | `MEMORY_SIZE`, `LEARN_START_STEP` | Experience replay settings |

### File Path Configuration

Both DQN and DDPG examples use consistent directory structures for model persistence and logging:

- `MODEL_DIR`: Neural network weight storage
- `PARAM_DIR`: Training parameter snapshots  
- `MONITOR_DIR`: OpenAI Gym monitoring data
- `TRA_DIR`: Trajectory data for analysis

Sources: [example/dqn/constants.py:1-37](), [example/ddpg/constants.py:1-42]()

## Data Preprocessing Pipeline

The training examples implement a standardized preprocessing pipeline through the `preprocessing.py` module:

```mermaid
graph LR
    subgraph "Input Processing"
        RAW_OBS["Raw Observation<br/>High-Resolution RGB"]
        RESIZE["cv2.resize()<br/>Target Size (84x84)"]
        GRAYSCALE["cv2.cvtColor()<br/>RGB to Grayscale"]
    end
    
    subgraph "Normalization"
        NORMALIZE["Pixel Normalization<br/>/255.0 or Range Scaling"]
        STACK["Temporal Stacking<br/>Multiple Frames"]
    end
    
    subgraph "Output Format"
        TENSOR_FORMAT["Tensor Formatting<br/>Channel Ordering"]
        BATCH_DIM["Batch Dimension<br/>Network Input Shape"]
    end
    
    RAW_OBS --> RESIZE
    RESIZE --> GRAYSCALE
    GRAYSCALE --> NORMALIZE
    NORMALIZE --> STACK
    STACK --> TENSOR_FORMAT
    TENSOR_FORMAT --> BATCH_DIM
```

### Preprocessing Class Interface

The `preprocessor` class provides standardized image processing with configurable parameters:

- **Initialization**: `preprocessor(observation_space, length=3, size=(84,84))`
- **Processing**: `process_gray(image, reset=False)` for temporal frame stacking
- **Channel Handling**: Automatic Keras backend compatibility (`tf` vs `th` ordering)

Sources: [example/utils/preprocessing.py:5-57](), [example/dqn/run.py:27-28](), [example/ddpg/run.py:26-26]()

## Random Agent Baseline

The random agent implementations provide baseline performance metrics and environment validation:

### Single Agent Implementation

The `RandomAgent` class implements the simplest possible agent for testing and baseline comparison:

```python
# Core interface from random_agent.py
class RandomAgent(object):
    def __init__(self, action_space):
        self.action_space = action_space
    
    def act(self, observation, reward, done):
        return self.action_space.sample()
```

### Multi-Agent Extension  

The multi-agent random example demonstrates coordination between multiple agents in environments that support multi-agent scenarios:

- **Agent Management**: Creates multiple `RandomAgent` instances per environment
- **Action Coordination**: Collects actions from all agents before environment step
- **Reward Tracking**: Maintains separate reward tracking per agent

Sources: [example/random/random_agent.py:8-14](), [example/random/random_agent_multi.py:10-17](), [example/random/random_agent_multi.py:50-57]()

## Getting Started with Training Examples

### Basic Usage Pattern

1. **Environment Selection**: Choose appropriate environment in `constants.py`
2. **Hyperparameter Configuration**: Adjust learning parameters for your task
3. **Training Execution**: Run the main training script
4. **Model Persistence**: Automatic checkpointing and parameter saving
5. **Performance Monitoring**: Built-in logging and visualization support

### Command Line Interface

The random agent examples support command-line configuration:

```bash
# Single agent with rendering
python random_agent.py -e RobotArm-Discrete-v0 -r

# Multi-agent with wrappers
python random_agent_multi.py -e UnrealTrackingMPRoom-DiscreteColor-v2 \
    -t 10 -d 100 -m -r
```

### Integration with Environment Wrappers

Training examples demonstrate integration with the gym-unrealcv wrapper system:

- **Time Dilation**: `TimeDilationWrapper` for simulation speed control
- **Early Termination**: `EarlyDoneWrapper` for training efficiency  
- **Monitoring**: `DisplayWrapper` for visual debugging
- **Population Control**: `RandomPopulationWrapper` for dynamic environments

Sources: [example/random/random_agent_multi.py:32-39](), [example/dqn/run.py:45-45](), [example/ddpg/run.py:43-43]()

---

