<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 6 Key Components · fetched 2026-11-13 -->

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/algorithms/utils/act.py](onpolicy/algorithms/utils/act.py)
- [onpolicy/algorithms/utils/mlp.py](onpolicy/algorithms/utils/mlp.py)
- [onpolicy/algorithms/utils/util.py](onpolicy/algorithms/utils/util.py)
- [onpolicy/utils/shared_buffer.py](onpolicy/utils/shared_buffer.py)

</details>



## Purpose and Scope

This document describes the core utility components that form the foundation of the On-Policy Multi-Agent Reinforcement Learning (MARL) framework. These components handle essential functions like experience storage, action selection, and value normalization that are used by multiple algorithms and environments. For information about specific algorithms like MAPPO, please see [Algorithms](#3), and for environment-specific details, see [Environments](#4).

## Overview of Key Components

The codebase contains several essential utility components that provide critical functionality across different parts of the system:

```mermaid
graph TD
    classDef component fill:#fff,stroke:#333,stroke-width:2px
    
    A["SharedReplayBuffer"] --> |"Stores"| B["Experience Data"]
    A --> |"Computes"| C["Returns & Advantages"]
    
    D["ACTLayer"] --> |"Handles"| E["Action Selection"]
    D --> |"Provides"| F["Action Distributions"]
    
    G["ValueNorm"] --> |"Normalizes"| H["Value Functions"]
    G --> |"Stabilizes"| I["Training"]
    
    class A,D,G component
```

Sources: [onpolicy/utils/shared_buffer.py](). [onpolicy/algorithms/utils/act.py](). 

## Replay Buffer System

The replay buffer system is responsible for storing and managing training data, including observations, actions, rewards, and other necessary information for the reinforcement learning algorithms.

### Structure and Organization

```mermaid
classDiagram
    class SharedReplayBuffer {
        +episode_length
        +n_rollout_threads
        +num_agents
        +share_obs[]
        +obs[]
        +rnn_states[]
        +rnn_states_critic[]
        +value_preds[]
        +returns[]
        +actions[]
        +action_log_probs[]
        +rewards[]
        +masks[]
        +advantages[]
        +insert()
        +after_update()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator()
    }
    
    SharedReplayBuffer -- "Stores Experience Data"
    SharedReplayBuffer -- "Computes Returns & Advantages"
    SharedReplayBuffer -- "Generates Training Batches"
```

The buffer organizes data in a multi-dimensional structure with the following dimensions:
- Time steps (episode length)
- Environment instances (rollout threads)
- Agents
- Feature dimensions

Sources: [onpolicy/utils/shared_buffer.py:21-123]()

### Data Storage Format

The buffer uses a consistent format for storing different types of data:

| Data Type | Shape | Description |
|-----------|-------|-------------|
| share_obs | (T+1, N, M, ...) | Centralized observations for all agents |
| obs | (T+1, N, M, ...) | Local observations for each agent |
| actions | (T, N, M, act_shape) | Actions taken by agents |
| rewards | (T, N, M, 1) | Rewards received by agents |
| value_preds | (T+1, N, M, 1) | Value function predictions |
| returns | (T+1, N, M, 1) | Computed returns for training |
| masks | (T+1, N, M, 1) | Episode termination masks |
| rnn_states | (T+1, N, M, L, H) | RNN hidden states for actors |

*where T=time steps, N=environments, M=agents, L=layers, H=hidden size*

Sources: [onpolicy/utils/shared_buffer.py:45-87]()

### Return Computation

The buffer implements two methods for computing returns:
1. **Discounted sum of rewards**: Standard discounted return calculation
2. **Generalized Advantage Estimation (GAE)**: Computes advantages that balance bias-variance tradeoff

```mermaid
flowchart TD
    A["compute_returns()"] --> B{"use_gae?"}
    B -->|"Yes"| C["Calculate GAE"]
    B -->|"No"| D["Calculate discounted returns"]
    
    C --> E{"use_popart/use_valuenorm?"}
    E -->|"Yes"| F["Use normalized values"]
    E -->|"No"| G["Use raw values"]
    
    D --> H{"use_popart/use_valuenorm?"}
    H -->|"Yes"| I["Use normalized values"]
    H -->|"No"| J["Use raw values"]
```

Sources: [onpolicy/utils/shared_buffer.py:179-262]()

### Batch Generation

The buffer provides multiple batch generators for different network architectures:

1. **Feed Forward Generator**: For MLP-based policies
   - Flattens time and environment dimensions
   - Samples random mini-batches

2. **Recurrent Generator**: For RNN-based policies
   - Preserves sequential nature of data
   - Supports different sequence chunking strategies

3. **Transformer Generator**: Special generator for transformer-based architectures

Sources: [onpolicy/utils/shared_buffer.py:264-608]()

## Action Selection System

The action selection system handles the conversion of neural network outputs into actions in the environment, dealing with various action space types.

### Architecture

```mermaid
classDiagram
    class ACTLayer {
        -mixed_action
        -multi_discrete
        -action_type
        -action_out
        +forward()
        +get_probs()
        +evaluate_actions()
    }
    
    class Categorical {
        +probs
        +logits
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    class DiagGaussian {
        +mean
        +stddev
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    class Bernoulli {
        +probs
        +logits
        +sample()
        +mode()
        +log_probs()
        +entropy()
    }
    
    ACTLayer --> Categorical : uses for discrete
    ACTLayer --> DiagGaussian : uses for continuous
    ACTLayer --> Bernoulli : uses for binary
```

Sources: [onpolicy/algorithms/utils/act.py:5-43]()

### Action Space Handling

The system supports multiple action space types:

| Action Space | Distribution | Example Environment |
|--------------|--------------|---------------------|
| Discrete | Categorical | SMAC, MPE (communication) |
| Box (continuous) | DiagGaussian | MuJoCo, MPE (movement) |
| MultiBinary | Bernoulli | Some custom environments |
| MultiDiscrete | Multiple Categorical | Complex control tasks |
| Mixed | DiagGaussian + Categorical | Environments with hybrid actions |

Sources: [onpolicy/algorithms/utils/act.py:20-42]()

### Action Selection Flow

```mermaid
flowchart TD
    A["Neural Network Output"] --> B["ACTLayer.forward()"]
    
    B --> C{"Action Space Type?"}
    
    C -->|"Discrete"| D["Categorical Distribution"]
    C -->|"Continuous"| E["Gaussian Distribution"]
    C -->|"Binary"| F["Bernoulli Distribution"]
    C -->|"MultiDiscrete"| G["Multiple Categorical Distributions"]
    C -->|"Mixed"| H["Gaussian + Categorical Distributions"]
    
    D --> I{"deterministic?"}
    E --> I
    F --> I
    G --> I
    H --> I
    
    I -->|"Yes"| J["Return distribution mode()"]
    I -->|"No"| K["Return distribution sample()"]
    
    J --> L["Return actions + log probs"]
    K --> L
```

Sources: [onpolicy/algorithms/utils/act.py:44-91]()

### Key Methods

The action selection system provides several key methods:

1. **forward()**: Computes actions and log probabilities
   - Handles deterministic vs. stochastic action selection
   - Returns both actions and their log probabilities

2. **get_probs()**: Returns action probabilities
   - Used for exploration strategies and analysis

3. **evaluate_actions()**: Evaluates log probabilities of given actions
   - Used during policy updates
   - Also computes entropy for exploration

Sources: [onpolicy/algorithms/utils/act.py:44-179]()

## Value Normalization

Value normalization helps stabilize training by normalizing the scale of value functions and advantages.

### Purpose and Benefits

Value normalization provides several important benefits:

1. Stabilizes training by keeping value estimates within a consistent range
2. Reduces the impact of reward scale differences across environments
3. Improves performance in environments with highly variable rewards
4. Makes hyperparameters more robust across different environments

### Implementation

The value normalizer maintains running statistics (mean and standard deviation) of the value function and uses them to normalize values:

```mermaid
flowchart TD
    A["Raw Value Predictions"] --> B["ValueNorm.normalize()"]
    B --> C["Update Running Mean/Std"]
    B --> D["Apply Normalization"]
    D --> E["Normalized Values"]
    
    F["Normalized Values"] --> G["ValueNorm.denormalize()"]
    G --> H["Apply Inverse Normalization"]
    H --> I["Original Scale Values"]
```

Sources: [onpolicy/utils/shared_buffer.py:190-197](), [onpolicy/utils/shared_buffer.py:236-240]()

## Neural Network Utilities

The codebase includes several utility components for building neural networks used in policies and value functions.

### MLP Architecture

```mermaid
classDiagram
    class MLPBase {
        -use_feature_normalization
        -use_orthogonal
        -use_ReLU
        -layer_N
        -hidden_size
        +forward()
    }
    
    class MLPLayer {
        -layer_N
        -fc1
        -fc2
        +forward()
    }
    
    MLPBase --> MLPLayer : uses
    MLPBase --> "LayerNorm" : optional
```

The MLPBase class provides a configurable MLP architecture with:
- Optional feature normalization
- Configurable activation functions (ReLU or Tanh)
- Orthogonal or Xavier initialization
- Configurable number of hidden layers

Sources: [onpolicy/algorithms/utils/mlp.py:6-58]()

### Utility Functions

Key utility functions in the codebase include:

1. **init()**: Initializes neural network modules with specified weight and bias initializers
2. **get_clones()**: Creates multiple copies of a module, used for parameter sharing
3. **check()**: Ensures inputs are in the correct tensor format

These utilities help maintain consistent initialization and simplify the implementation of network architectures throughout the codebase.

Sources: [onpolicy/algorithms/utils/util.py:7-18]()

## Integration with Training Pipeline

The components described above are used throughout the training pipeline:

```mermaid
flowchart TD
    A["Runner"] --> B["Initialize Components"]
    B --> C["SharedReplayBuffer"]
    B --> D["Policy Network"]
    
    E["Environment Interaction"] --> F["Get Actions via ACTLayer"]
    F --> G["Step Environment"]
    G --> H["Insert Experiences into Buffer"]
    
    I["Training"] --> J["Compute Returns/Advantages"]
    J --> K["Sample Training Batches"]
    K --> L["Update Policy Network"]
    
    M["Value Normalization"] --> N["Normalize Values for Advantage Computation"]
    M --> O["Denormalize for Loss Computation"]
```

The integration illustrates how these components work together to:
1. Collect and store experiences
2. Process experiences into training data
3. Generate training batches for policy updates
4. Normalize values for stable training

Sources: [onpolicy/utils/shared_buffer.py:90-123](), [onpolicy/algorithms/utils/act.py:44-91]()

---

