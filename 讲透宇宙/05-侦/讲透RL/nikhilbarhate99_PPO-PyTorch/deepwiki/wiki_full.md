# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [make_gif.py](make_gif.py)
- [plot_graph.py](plot_graph.py)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides a comprehensive overview of the PPO-PyTorch repository, which implements the Proximal Policy Optimization (PPO) algorithm for reinforcement learning using PyTorch. This page explains the repository's structure, components, and how they interact to train and evaluate reinforcement learning agents.

For detailed information about the core PPO implementation, see [Core PPO Implementation](#2). For training and testing procedures, refer to [Training Guide](#3) and [Testing Guide](#4) respectively.

## Repository Purpose

The PPO-PyTorch repository provides a modular, well-structured implementation of the PPO algorithm that can:

1. Train reinforcement learning agents in various environments, including continuous and discrete action spaces
2. Test trained agents' performance
3. Visualize training progress through plots
4. Generate GIF animations of trained agents' behavior

The implementation supports multiple environments, with a focus on robotic control tasks from the Roboschool library.

Sources: [PPO.py:124-258](), [train.py:15-254](), [test.py:16-116]()

## System Architecture

### Component Relationships

```mermaid
graph TD
    PPO["PPO Class<br>(Core Algorithm)"] -->|"Used by"| TRAIN["train.py<br>(Training Loop)"]
    PPO -->|"Used by"| TEST["test.py<br>(Evaluation)"]
    TRAIN -->|"Generates"| LOGS["PPO_logs/<br>(Training Data)"]
    TRAIN -->|"Saves"| MODELS["PPO_preTrained/<br>(Model Checkpoints)"]
    TEST -->|"Loads"| MODELS
    PLOT["plot_graph.py<br>(Visualization)"] -->|"Processes"| LOGS
    PLOT -->|"Generates"| FIGS["PPO_figs/<br>(Performance Graphs)"]
    GIF["make_gif.py<br>(Animation)"] -->|"Loads"| MODELS
    GIF -->|"Generates"| GIFS["PPO_gifs/<br>(Agent Behavior GIFs)"]
```

Sources: [PPO.py:124-258](), [train.py:15-254](), [test.py:16-116](), [plot_graph.py:6-125](), [make_gif.py:34-166]()

### Data Flow

```mermaid
flowchart LR
    ENV["Environment"] <-->|"States/Actions"| AGENT["PPO Agent"]
    AGENT -->|"1. select_action"| BUF["RolloutBuffer"]
    BUF -->|"2. update"| AGENT
    AGENT -->|"3. save"| MODELS[(PPO_preTrained)]
    LOGS[(PPO_logs)] <--| "Training Data"| TRAIN["train.py"]
    TRAIN -->|"Run Training"| AGENT
    TEST["test.py"] -->|"Load Model"| MODELS
    TEST -->|"Evaluate"| ENV
    PLOT["plot_graph.py"] -->|"Process"| LOGS
    PLOT -->|"Generate"| FIGS[(PPO_figs)]
    GIFM["make_gif.py"] -->|"Load Model"| MODELS
    GIFM -->|"Simulate"| ENV
    GIFM -->|"Generate"| GIFS[(PPO_gifs)]
```

Sources: [PPO.py:175-198](), [PPO.py:200-251](), [PPO.py:253-258](), [train.py:144-239](), [test.py:66-106]()

## Core Components

### PPO Implementation Class Structure

```mermaid
classDiagram
    class PPO {
        +buffer: RolloutBuffer
        +policy: ActorCritic
        +policy_old: ActorCritic
        +optimizer
        +gamma
        +eps_clip
        +K_epochs
        +select_action()
        +update()
        +save()
        +load()
    }
    
    class ActorCritic {
        +actor: nn.Sequential
        +critic: nn.Sequential
        +action_var
        +has_continuous_action_space
        +act()
        +evaluate()
    }
    
    class RolloutBuffer {
        +states[]
        +actions[]
        +logprobs[]
        +rewards[]
        +state_values[]
        +is_terminals[]
        +clear()
    }
    
    PPO --> ActorCritic : contains
    PPO --> "2" ActorCritic : policy & policy_old
    PPO --> RolloutBuffer : contains
```

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-258]()

### Key Components Description

| Component | File | Purpose |
|---|---|---|
| `PPO` | [PPO.py:124-258]() | Main class implementing the PPO algorithm, handling policy updates and interactions with the environment |
| `ActorCritic` | [PPO.py:38-121]() | Neural network architecture implementing both policy (actor) and value function (critic) |
| `RolloutBuffer` | [PPO.py:20-35]() | Storage for collected experiences (states, actions, rewards, etc.) |
| `train.py` | [train.py:15-254]() | Script to configure and run the training process |
| `test.py` | [test.py:16-116]() | Script to evaluate trained agents |
| `plot_graph.py` | [plot_graph.py:6-125]() | Script to visualize training progress |
| `make_gif.py` | [make_gif.py:34-166]() | Script to create GIF animations of trained agents |

Sources: [PPO.py](), [train.py](), [test.py](), [plot_graph.py](), [make_gif.py]()

## Training Workflow

```mermaid
graph TD
    START["Start Training"] --> INIT["Initialize Environment<br>& PPO Agent"]
    INIT --> EPISODE["Start Episode"]
    EPISODE --> STEP["Take Action Step"]
    STEP --> BUFFER["Store in RolloutBuffer<br>states, actions, rewards"]
    BUFFER --> UPDATE{"Time to Update?<br>(update_timestep)"}
    UPDATE -->|"No"| DONE{"Episode Done?"}
    UPDATE -->|"Yes"| PPO_UPDATE["PPO Update:<br>1. Calculate advantages<br>2. Update for K_epochs<br>3. Reset buffer"]
    PPO_UPDATE --> DONE
    DONE -->|"No"| STEP
    DONE -->|"Yes"| LOG["Log & Print Results"]
    LOG --> SAVE{"Time to Save?<br>(save_model_freq)"}
    SAVE -->|"No"| MAX{"Max Timesteps?"}
    SAVE -->|"Yes"| CHECKPOINT["Save Model Checkpoint"]
    CHECKPOINT --> MAX
    MAX -->|"No"| EPISODE
    MAX -->|"Yes"| END["End Training"]
```

Sources: [train.py:142-250](), [PPO.py:200-251]()

## Directory Structure

The repository organizes its files and outputs into a clear structure:

| Directory | Purpose |
|---|---|
| Root | Contains main Python scripts and implementation files |
| `PPO_logs/` | Stores CSV files with training metrics for each environment and run |
| `PPO_preTrained/` | Contains saved model checkpoints organized by environment |
| `PPO_figs/` | Stores generated performance plots from training data |
| `PPO_gifs/` | Contains animated GIFs showing trained agent behavior |

Under each output directory, files are organized by environment name (e.g., `RoboschoolHalfCheetah-v1/`, `RoboschoolHopper-v1/`).

Sources: [train.py:64-85](), [train.py:87-101](), [plot_graph.py:31-41](), [make_gif.py:56-73]()

## Supported Environments

The implementation primarily focuses on continuous control tasks from the Roboschool library, such as:

- `RoboschoolWalker2d-v1`
- `RoboschoolHalfCheetah-v1`
- `RoboschoolHopper-v1`

It also supports other environments with both continuous and discrete action spaces:

- `CartPole-v1` (discrete)
- `LunarLander-v2` (discrete)
- `BipedalWalker-v2` (continuous)

For more details on specific environments and performance results, see [Supported Environments](#7).

Sources: [train.py:19](), [test.py:21-39](), [make_gif.py:183-211]()

---

# Page: Core PPO Implementation

# Core PPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)

</details>



This page provides a comprehensive explanation of the Proximal Policy Optimization (PPO) algorithm implementation in the repository. We focus on the core components that make up the PPO algorithm, how they interact, and the implementation details that make this a robust and efficient reinforcement learning approach.

For information about specific components like the ActorCritic network architecture, see [ActorCritic Network](#2.1). For details about the experience collection mechanism, see [RolloutBuffer](#2.2).

## Overview of Implementation Structure

The PPO implementation is built around three main classes:

1. `PPO` - The primary class that implements the algorithm
2. `ActorCritic` - Neural network architecture combining policy and value functions
3. `RolloutBuffer` - Storage mechanism for experience collection

These components work together to implement the PPO algorithm, which improves upon traditional policy gradient methods by using a clipped surrogate objective that constrains policy updates to prevent too large changes.

```mermaid
classDiagram
    class PPO {
        +policy_old: ActorCritic
        +policy: ActorCritic
        +optimizer
        +buffer: RolloutBuffer
        +gamma: float
        +eps_clip: float
        +K_epochs: int
        +select_action()
        +update()
        +save()
        +load()
    }
    
    class ActorCritic {
        +actor: nn.Sequential
        +critic: nn.Sequential
        +action_var: tensor
        +has_continuous_action_space: bool
        +act()
        +evaluate()
        +set_action_std()
    }
    
    class RolloutBuffer {
        +states: list
        +actions: list
        +logprobs: list
        +rewards: list
        +state_values: list
        +is_terminals: list
        +clear()
    }
    
    PPO --> ActorCritic : "contains"
    PPO --> RolloutBuffer : "contains"
    PPO ..> ActorCritic : "updates"
    PPO ..> RolloutBuffer : "collects data from"
```

Sources: [PPO.py:124-258](), [PPO.py:38-121](), [PPO.py:20-35]()

## Core Classes and Their Roles

### PPO Class

The `PPO` class is the central implementation of the algorithm. It coordinates the interaction between the policy networks and the rollout buffer, and implements the optimization process.

```mermaid
flowchart TD
    A["PPO Initialization"] --> B["Initialize ActorCritic Networks"]
    B --> C["Initialize Policy & Policy_old"]
    B --> D["Setup Optimizer"]
    A --> E["Initialize RolloutBuffer"]
    
    F["select_action()"] --> G["Get action from policy_old"]
    G --> H["Store experience in buffer"]
    
    I["update()"] --> J["Calculate returns & advantages"]
    J --> K["For K epochs:"]
    K --> L["Evaluate actions with current policy"]
    L --> M["Calculate PPO loss"]
    M --> N["Backpropagate & update policy"]
    N --> O["Copy new policy to policy_old"]
    O --> P["Clear buffer"]
```

Sources: [PPO.py:124-148](), [PPO.py:175-198](), [PPO.py:200-251]()

### Key Features and Parameters

The `PPO` class initialization takes several important parameters:

| Parameter | Description |
|-----------|-------------|
| `state_dim` | Dimension of the state space |
| `action_dim` | Dimension of the action space |
| `lr_actor` | Learning rate for the actor network |
| `lr_critic` | Learning rate for the critic network |
| `gamma` | Discount factor for future rewards |
| `K_epochs` | Number of epochs to update the policy for each batch |
| `eps_clip` | Clipping parameter for the surrogate objective |
| `has_continuous_action_space` | Boolean indicating action space type |
| `action_std_init` | Initial standard deviation for continuous actions |

Sources: [PPO.py:124-147]()

## The PPO Algorithm Implementation

### Action Selection

The PPO algorithm uses the `select_action` method to sample actions from the current policy. Different mechanisms are used for continuous vs. discrete action spaces:

```mermaid
flowchart TD
    A["select_action(state)"] --> B{"has_continuous_action_space?"}
    B -->|"Yes"| C["Convert state to tensor"]
    B -->|"No"| D["Convert state to tensor"]
    C --> E["Get action, logprob, state_val from policy_old"]
    D --> F["Get action, logprob, state_val from policy_old"]
    E --> G["Store in buffer"]
    F --> H["Store in buffer"]
    G --> I["Return action as numpy array"]
    H --> J["Return action as item"]
```

Sources: [PPO.py:175-198]()

### Policy Update Mechanism

The core of the PPO algorithm is the `update` method, which implements the PPO policy optimization:

1. **Calculate Returns**: Compute discounted returns using Monte Carlo estimation
2. **Normalize Rewards**: For better training stability
3. **Calculate Advantages**: The difference between returns and predicted state values
4. **Multiple Epochs of Optimization**: Update policy iteratively using the clipped objective

```mermaid
flowchart TD
    A["update()"] --> B["Calculate discounted rewards"]
    B --> C["Normalize rewards"]
    C --> D["Prepare tensors from buffer"]
    D --> E["Calculate advantages"]
    E --> F["For K epochs:"]
    F --> G["Evaluate actions with current policy"]
    G --> H["Calculate policy ratios (π_new/π_old)"]
    H --> I["Calculate surrogate losses"]
    I --> J["Compute clipped objective loss"]
    J --> K["Perform gradient update"]
    K --> L["loop back to F or continue"]
    L --> M["Copy new policy to old policy"]
    M --> N["Clear buffer"]
```

Sources: [PPO.py:200-251]()

### The Clipped Surrogate Objective

The key innovation in PPO is the clipped surrogate objective, which prevents excessive policy updates:

```
L = min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where:
- `ratio` = π_new(a|s) / π_old(a|s)
- `ε` = clipping parameter (eps_clip)

This is implemented in the code:

```mermaid
flowchart LR
    A["ratios = exp(logprobs - old_logprobs)"] --> B["surr1 = ratios * advantages"]
    A --> C["surr2 = clip(ratios, 1-eps_clip, 1+eps_clip) * advantages"]
    B --> D["loss = -min(surr1, surr2) + value_loss - entropy_bonus"]
    C --> D
```

Sources: [PPO.py:233-240]()

## Continuous vs. Discrete Action Spaces

The implementation handles both continuous and discrete action spaces differently:

### Continuous Action Spaces
- Uses a Gaussian distribution with a diagonal covariance matrix
- Outputs mean values through the actor network
- Maintains an action standard deviation parameter
- Provides functionality for action std decay during training

### Discrete Action Spaces  
- Uses a categorical distribution
- Actor outputs probability distribution over discrete actions
- Uses softmax activation for the final layer

```mermaid
flowchart TB
    A["ActorCritic Network"] --> B{"has_continuous_action_space?"}
    
    B -->|"Yes"| C["Continuous Actor"]
    B -->|"No"| D["Discrete Actor"]
    
    C --> E["Output: Action Mean"]
    E --> F["Create Gaussian Distribution"] 
    F --> G["Sample Action"]
    
    D --> H["Output: Action Probabilities"]
    H --> I["Create Categorical Distribution"]
    I --> J["Sample Action"]
    
    A --> K["Critic Network"]
    K --> L["Output: State Value"]
```

Sources: [PPO.py:38-121](), [PPO.py:86-100]()

## Additional Utility Methods

The implementation includes several utility methods:

| Method | Purpose |
|--------|---------|
| `set_action_std` | Set the standard deviation for continuous action space |
| `decay_action_std` | Gradually reduce the action standard deviation |
| `save` | Save the policy to a checkpoint file |
| `load` | Load a policy from a checkpoint file |

Sources: [PPO.py:149-174](), [PPO.py:253-258]()

## Implementation Details and Optimization

The implementation includes several optimization techniques:

1. **Separate Learning Rates**: Different learning rates for actor and critic networks
2. **Action Distribution Handling**: Different distributions for continuous and discrete spaces  
3. **Memory Efficiency**: The buffer is cleared after each update
4. **Normalization**: Rewards are normalized for stable training
5. **Entropy Bonus**: Small entropy term to encourage exploration

Sources: [PPO.py:138-142](), [PPO.py:211-212](), [PPO.py:240](), [PPO.py:251]()

## Summary of the Algorithm Flow

This diagram illustrates the complete flow of the PPO algorithm as implemented:

```mermaid
flowchart TD
    A["Initialize PPO Agent"] --> B["Initialize Actor-Critic Networks"]
    B --> C["Initialize RolloutBuffer"]
    C --> D["Training Loop Start"]
    D --> E["Select Action from policy_old"]
    E --> F["Execute Action in Environment"]
    F --> G["Store Experience in Buffer"]
    G --> H{"Buffer Full?"}
    H -->|"No"| E
    H -->|"Yes"| I["Calculate Returns & Advantages"]
    I --> J["Update Policy for K Epochs"]
    J --> K["Copy policy → policy_old"]
    K --> L["Clear Buffer"]
    L --> M{"Training Complete?"}
    M -->|"No"| D
    M -->|"Yes"| N["Save Trained Model"]
```

Sources: [PPO.py:124-258]()

This core PPO implementation forms the foundation of the entire repository, providing a flexible and efficient implementation of the PPO algorithm that can be used across various reinforcement learning environments with both continuous and discrete action spaces.

---

# Page: ActorCritic Network

# ActorCritic Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)

</details>



## Purpose and Role

The ActorCritic Network forms the core neural network architecture in this PPO implementation. It combines both policy (actor) and value function (critic) networks into a single model. The actor component is responsible for determining which actions to take, while the critic component evaluates the expected return from states to guide the learning process. This page describes the implementation, architecture, and functionality of the ActorCritic network.

For information about how the experience data is collected and stored, see [RolloutBuffer](#2.2). For details on how the policy is updated during training, see [Policy Update Mechanism](#2.3).

## Network Architecture

The ActorCritic class implements a dual-network architecture that supports both continuous and discrete action spaces.

```mermaid
classDiagram
    class ActorCritic {
        +has_continuous_action_space: bool
        +action_dim: int
        +action_var: tensor
        +actor: nn.Sequential
        +critic: nn.Sequential
        +set_action_std(new_action_std)
        +act(state)
        +evaluate(state, action)
    }
    
    class Actor {
        +Linear(state_dim, 64)
        +Tanh()
        +Linear(64, 64)
        +Tanh()
        +Linear(64, action_dim)
        +Tanh() or Softmax()
    }
    
    class Critic {
        +Linear(state_dim, 64)
        +Tanh()
        +Linear(64, 64)
        +Tanh()
        +Linear(64, 1)
    }
    
    ActorCritic --> Actor : contains
    ActorCritic --> Critic : contains
```

Sources: [PPO.py:38-73]()

The diagram above illustrates the class structure of the ActorCritic network. Both actor and critic components are implemented as sequential neural networks with similar architectures but different outputs.

### Network Components

```mermaid
flowchart LR
    subgraph "Actor Network"
        A_Input["State Input"] --> A_H1["Hidden Layer 1\n64 units, tanh"]
        A_H1 --> A_H2["Hidden Layer 2\n64 units, tanh"]
        A_H2 --> A_Output["Output Layer\naction_dim units"]
        
        A_Output --> C_Out["Continuous: tanh\n[-1, 1]"]
        A_Output --> D_Out["Discrete: softmax\nprobability distribution"]
    end
    
    subgraph "Critic Network"
        C_Input["State Input"] --> C_H1["Hidden Layer 1\n64 units, tanh"]
        C_H1 --> C_H2["Hidden Layer 2\n64 units, tanh"]
        C_H2 --> C_Output["Output Layer\n1 unit (state value)"]
    end
```

Sources: [PPO.py:47-73]()

## Implementation Details

The ActorCritic implementation handles both continuous and discrete action spaces with specialized behavior for each:

### Initialization

The constructor initializes the appropriate network architecture based on whether the action space is continuous or discrete:

```python
def __init__(self, state_dim, action_dim, has_continuous_action_space, action_std_init):
    # Initialize the network architecture
```

Sources: [PPO.py:39-73]()

Key parameters:
- `state_dim`: Dimension of the state space
- `action_dim`: Dimension of the action space
- `has_continuous_action_space`: Boolean flag indicating continuous or discrete actions
- `action_std_init`: Initial standard deviation for continuous action spaces

For continuous action spaces, the class also initializes `action_var` which is used to model the variance of the action distribution.

### Actor Network

The actor network architecture differs slightly based on the action space type:

1. **Continuous action spaces**: Uses tanh activation in the output layer to constrain actions to [-1, 1]
2. **Discrete action spaces**: Uses softmax activation in the output layer to output a probability distribution over actions

Sources: [PPO.py:47-65]()

### Critic Network 

The critic network has the same architecture regardless of action space type:
- Input layer: state_dim → 64 units with tanh activation
- Hidden layer: 64 → 64 units with tanh activation
- Output layer: 64 → 1 (scalar state value)

Sources: [PPO.py:67-73]()

## Action Selection Process

```mermaid
flowchart TD
    Start["State Input"] --> A{"Continuous or\nDiscrete?"}
    
    A -->|"Continuous"| B["Get action mean\nfrom actor network"]
    B --> C["Create multivariate normal\ndistribution with diagonal\ncovariance matrix"]
    C --> D["Sample action from\ndistribution"]
    
    A -->|"Discrete"| E["Get action probabilities\nfrom actor network"]
    E --> F["Create categorical\ndistribution"]
    F --> D
    
    D --> G["Calculate log probability\nof the action"]
    G --> H["Get state value\nfrom critic network"]
    H --> End["Return action, log prob,\nand state value"]
```

Sources: [PPO.py:86-100]()

The `act` method takes a state as input and outputs:
1. An action sampled from the policy distribution
2. The log probability of that action
3. The value estimate for the input state

## Policy Evaluation

The `evaluate` method is used during policy updates to compute:
1. Log probabilities of actions
2. State value estimates
3. Entropy of the policy distribution

This method handles batches of states and actions rather than individual instances, making it suitable for batch updates during training.

Sources: [PPO.py:102-121]()

For continuous action spaces, it creates a multivariate normal distribution with a diagonal covariance matrix. For discrete action spaces, it creates a categorical distribution.

## Integration with PPO

The ActorCritic network is used within the PPO algorithm in two instances:

```mermaid
flowchart LR
    subgraph "PPO Class"
        policy["policy\n(ActorCritic)"]
        policy_old["policy_old\n(ActorCritic)"]
        
        buffer["RolloutBuffer"]
        optimizer["Optimizer"]
        
        policy_old -->|"used for\ndata collection"| buffer
        buffer -->|"provides data\nfor updates"| policy
        policy -->|"copy weights\nafter update"| policy_old
    end
```

Sources: [PPO.py:124-146](), [PPO.py:175-198](), [PPO.py:200-251]()

1. `policy_old`: Used for collecting experience during environment interaction
2. `policy`: Used for policy updates during training

After each update, the weights from `policy` are copied to `policy_old` to implement the "fixed reference policy" approach of PPO.

## Action Space Handling

### Continuous Action Spaces

For continuous action spaces, the ActorCritic network:
1. Outputs action means via the actor network
2. Maintains an action variance parameter (`action_var`)
3. Creates a multivariate normal distribution with diagonal covariance
4. Samples actions from this distribution

The `set_action_std` method allows the action standard deviation to be updated during training, which is commonly used for exploration control:

Sources: [PPO.py:75-81](), [PPO.py:104-113]()

### Discrete Action Spaces

For discrete action spaces, the ActorCritic network:
1. Outputs action probabilities via the actor network (with softmax)
2. Creates a categorical distribution
3. Samples discrete actions from this distribution

Sources: [PPO.py:57-65](), [PPO.py:114-116]()

## Summary

The ActorCritic Network in this PPO implementation combines both policy and value networks into a single model, handling both continuous and discrete action spaces. Its dual-network architecture enables efficient policy learning and value estimation, supporting the key components of the PPO algorithm including the clipped surrogate objective and advantage estimation.

The network uses a straightforward architecture with two 64-unit hidden layers, making it efficient and easy to understand while still being effective for a wide range of RL tasks.

---

# Page: RolloutBuffer

# RolloutBuffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)

</details>



## Purpose and Overview

The `RolloutBuffer` class is a key component of the PPO (Proximal Policy Optimization) implementation, responsible for storing and managing trajectory data during agent-environment interactions. This buffer temporarily holds states, actions, log probabilities, rewards, state values, and terminal flags, which are essential for calculating returns and updating the policy network.

This document explains how the RolloutBuffer functions within the PPO algorithm, its class structure, and its integration with other system components. For information about policy updates that use this buffer data, see [Policy Update Mechanism](#2.3).

Sources: [PPO.py:20-35]()

## Class Structure

The `RolloutBuffer` class is defined with a simple structure consisting of initialization and clearing functionality:

```mermaid
classDiagram
    class RolloutBuffer {
        +states[]
        +actions[]
        +logprobs[]
        +rewards[]
        +state_values[]
        +is_terminals[]
        +__init__()
        +clear()
    }
```

### Class Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `states` | list | Stores observed environment states |
| `actions` | list | Stores actions taken by the agent |
| `logprobs` | list | Stores log probabilities of the selected actions |
| `rewards` | list | Stores rewards received from the environment |
| `state_values` | list | Stores value function estimates from the critic network |
| `is_terminals` | list | Stores boolean flags indicating episode termination |

### Methods

| Method | Description |
|--------|-------------|
| `__init__()` | Initializes empty lists for each trajectory component |
| `clear()` | Removes all stored data from the buffer after policy update |

Sources: [PPO.py:20-35]()

## Data Flow Through RolloutBuffer

The following diagram illustrates how data flows through the RolloutBuffer during the training process:

```mermaid
flowchart LR
    A["Environment"] --> |"state"| B["PPO Agent"]
    B --> |"action"| A
    A --> |"reward, next_state, is_terminal"| B
    
    subgraph "RolloutBuffer"
        R1["states[]"]
        R2["actions[]"]
        R3["logprobs[]"]
        R4["rewards[]"]
        R5["state_values[]"]
        R6["is_terminals[]"]
    end
    
    B --> |"append"| R1
    B --> |"append"| R2
    B --> |"append"| R3
    B --> |"append"| R4
    B --> |"append"| R5
    B --> |"append"| R6
    
    R1 --> |"used for update"| U["Policy Update"]
    R2 --> |"used for update"| U
    R3 --> |"used for update"| U
    R4 --> |"used for update"| U
    R5 --> |"used for update"| U
    R6 --> |"used for update"| U
    
    U --> |"clear buffer"| C["buffer.clear()"]
    C --> R1
    C --> R2
    C --> R3
    C --> R4
    C --> R5
    C --> R6
```

The process follows these steps:
1. The agent interacts with the environment, collecting trajectory data
2. Trajectory components are stored in the buffer's respective lists
3. When enough data is collected, the buffer contents are used for policy updates
4. After the update, the buffer is cleared for the next collection cycle

Sources: [PPO.py:175-198](), [PPO.py:200-251]()

## Integration with PPO Algorithm

The RolloutBuffer is tightly integrated with the PPO algorithm. Here's how it fits within the overall architecture:

```mermaid
classDiagram
    class PPO {
        +policy_old: ActorCritic
        +policy: ActorCritic
        +buffer: RolloutBuffer
        +select_action()
        +update()
    }
    
    class ActorCritic {
        +actor: nn.Sequential
        +critic: nn.Sequential
        +act()
        +evaluate()
    }
    
    class RolloutBuffer {
        +states[]
        +actions[]
        +logprobs[]
        +rewards[]
        +state_values[]
        +is_terminals[]
        +clear()
    }
    
    PPO --> RolloutBuffer : contains
    PPO --> ActorCritic : contains
```

The PPO class creates and maintains an instance of RolloutBuffer during initialization:

```python
self.buffer = RolloutBuffer()
```

This buffer is then used throughout the training process.

Sources: [PPO.py:136](), [PPO.py:124-258]()

## Usage in the Training Process

During training, the RolloutBuffer operates in a cycle of collection and utilization:

```mermaid
flowchart TB
    A["Initialize RolloutBuffer"] --> B["Collect Experience"]
    B --> C["Store in Buffer"]
    C --> D{"Buffer Full?"}
    D -->|"No"| B
    D -->|"Yes"| E["Use Buffer Data for Policy Update"]
    E --> F["Clear Buffer"]
    F --> B
    
    subgraph "Collection Phase"
        B
        C
        D
    end
    
    subgraph "Update Phase"
        E
        F
    end
```

### Collection Phase

During the collection phase (`select_action` method), trajectory data is stored in the buffer:

1. For continuous action spaces:
```python
self.buffer.states.append(state)
self.buffer.actions.append(action)
self.buffer.logprobs.append(action_logprob)
self.buffer.state_values.append(state_val)
```

2. Similar process for discrete action spaces

Sources: [PPO.py:175-198]()

### Update Phase

During the update phase (`update` method), the buffer data is used to:

1. Calculate discounted returns from rewards and terminal flags
2. Convert buffer lists to tensors
3. Compute advantages from rewards and state values
4. Perform policy and value function updates
5. Clear the buffer after update

```python
# Clear buffer after update
self.buffer.clear()
```

Sources: [PPO.py:200-251]()

## Performance Considerations

The RolloutBuffer implementation uses Python lists for storage, which provides:

1. Dynamic resizing - No need to pre-allocate memory
2. Efficient appending operations for adding new trajectory components
3. Convenient conversion to PyTorch tensors via `torch.stack`

The buffer is cleared after each policy update to reclaim memory and prepare for the next collection of experiences.

Sources: [PPO.py:20-35](), [PPO.py:215-218](), [PPO.py:251]()

## Summary

The RolloutBuffer is a simple yet essential component in the PPO implementation that:

1. Temporarily stores trajectory data during agent-environment interactions
2. Provides organized access to this data for policy updates
3. Manages memory by clearing data after it's been used

Its simplicity allows for easy extension if additional trajectory information needs to be stored in the future.

Sources: [PPO.py:20-35]()

---

# Page: Policy Update Mechanism

# Policy Update Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)

</details>



## Purpose and Scope

This document explains the policy update mechanism in the PPO-PyTorch implementation. It covers how the PPO algorithm calculates advantages, performs policy optimization using the clipped objective function, and updates the policy parameters. For information about the actor-critic network architecture, see [ActorCritic Network](#2.1), and for details on experience collection, see [RolloutBuffer](#2.2).

## Overview of the Update Process

The policy update mechanism is the core component of the PPO algorithm, responsible for improving the agent's policy based on collected experiences. In this implementation, the update process follows these main steps:

1. Calculate discounted rewards
2. Normalize rewards
3. Calculate advantages
4. Optimize policy for K epochs using a clipped objective function
5. Update the old policy with new parameters
6. Clear the experience buffer

```mermaid
flowchart TD
    A["collect_experiences()"] --> B["buffer (RolloutBuffer)"]
    B --> C["update()"]
    
    subgraph "Update Process"
        C --> D["Calculate Discounted Rewards"]
        D --> E["Normalize Rewards"]
        E --> F["Calculate Advantages"]
        F --> G["For K Epochs:"]
        G --> H["Evaluate Actions"]
        H --> I["Calculate Policy Ratios"]
        I --> J["Compute Surrogate Objectives"]
        J --> K["Compute Final Loss"]
        K --> L["Gradient Step"]
        L --> M["Update Old Policy"]
    end
    
    M --> N["Clear Buffer"]
```

Sources: [PPO.py:200-251]()

## Reward Calculation and Discounting

The update process begins by calculating the discounted rewards from the collected experiences. This implementation uses a Monte Carlo approach to estimate returns.

### Discounted Reward Calculation

```mermaid
flowchart LR
    A["Reversed Rewards & Terminals"] --> B["Initialize discounted_reward = 0"]
    B --> C["For each reward, is_terminal:"]
    C --> D{"is_terminal?"}
    D -->|"Yes"| E["Reset: discounted_reward = 0"]
    E --> F["Calculate: discounted_reward = reward + gamma * discounted_reward"]
    D -->|"No"| F
    F --> G["Insert discounted_reward at beginning of rewards list"]
    G --> H["Move to next reward"]
    H --> C
```

The code calculates discounted rewards by iterating through rewards in reverse order. For each reward:
- If an episode terminates, reset the discounted reward to 0
- Calculate the discounted reward as: current reward + gamma * previous discounted reward
- Insert this value at the beginning of the rewards list

After calculating, rewards are normalized by subtracting the mean and dividing by the standard deviation (plus a small constant for numerical stability).

Sources: [PPO.py:202-212]()

## Advantage Estimation

Advantages represent how much better an action is compared to the average action in that state. This implementation uses a simple advantage estimation:

```
advantages = rewards - state_values
```

These advantages are crucial for the policy update as they indicate which actions should be reinforced or discouraged.

Sources: [PPO.py:221]()

## Clipped Objective Function

The core innovation of PPO is its clipped objective function, which prevents excessive policy updates.

```mermaid
flowchart TD
    A["Calculate Policy Ratios"] --> B["ratios = exp(logprobs - old_logprobs)"]
    B --> C["Calculate Surrogate Objectives"]
    C --> D["surr1 = ratios * advantages"]
    C --> E["surr2 = clamp(ratios, 1-eps_clip, 1+eps_clip) * advantages"]
    D --> F["Take minimum: min(surr1, surr2)"]
    E --> F
    F --> G["Add Value Loss & Entropy Bonus"]
    G --> H["Final Loss = -min(surr1, surr2) + 0.5 * MSE(state_values, rewards) - 0.01 * entropy"]
```

The objective function consists of:

1. **Policy Ratio**: The ratio between the probability of taking an action under the current policy versus the old policy.
2. **Surrogate Objectives**:
   - First surrogate: `ratios * advantages`
   - Second surrogate: `clipped_ratios * advantages` (where ratios are clipped between `1-ε` and `1+ε`)
3. **Value Function Loss**: MSE between predicted state values and actual returns
4. **Entropy Bonus**: Encourages exploration by rewarding higher entropy in the policy distribution

Sources: [PPO.py:232-240]()

## Optimization Process

The implementation optimizes the policy for `K_epochs` on each batch of collected experiences.

### Policy Training Loop

For each epoch:
1. Evaluate old actions with the current policy to get new log probabilities, state values, and entropy
2. Calculate policy ratios and clipped objectives
3. Compute the final loss
4. Perform a gradient step to update the policy parameters

This repeated optimization on the same data batch is a key feature of PPO, allowing for more efficient use of collected experiences.

Sources: [PPO.py:224-245]()

## Parameter Updates and Buffer Reset

After optimization, the implementation:

1. Copies the new weights from the current policy to the old policy
2. Clears the rollout buffer for the next collection phase

This "policy_old" is the one used for collecting new experiences, while the "policy" is updated during training.

```mermaid
flowchart LR
    A["policy (ActorCritic)"] -->|"After optimization"| B["Load state dict into policy_old"]
    B --> C["policy_old (ActorCritic)"]
    C -->|"Used for"| D["Experience Collection"]
    D --> E["New Experiences"]
    E -->|"Stored in"| F["buffer (RolloutBuffer)"]
    F -->|"Used to update"| A
```

Sources: [PPO.py:248-251]()

## Code Structure Relationships

The update process interacts with several components of the PPO implementation:

```mermaid
classDiagram
    class PPO {
        +policy: ActorCritic
        +policy_old: ActorCritic
        +buffer: RolloutBuffer
        +gamma
        +eps_clip
        +K_epochs
        +update()
        +select_action()
    }
    
    class ActorCritic {
        +actor: nn.Sequential
        +critic: nn.Sequential
        +evaluate(state, action)
        +act(state)
    }
    
    class RolloutBuffer {
        +states[]
        +actions[]
        +logprobs[]
        +rewards[]
        +state_values[]
        +is_terminals[]
        +clear()
    }
    
    PPO --> ActorCritic : "contains"
    PPO --> RolloutBuffer : "contains"
    PPO ..> ActorCritic : "updates policy"
```

Sources: [PPO.py:124-258]()

## Implementation Details

### Key Parameters

| Parameter | Description | Usage in Code |
|-----------|-------------|--------------|
| `gamma` | Discount factor for future rewards | Used in reward calculation |
| `eps_clip` | Clip parameter for policy ratio | Limits the policy update magnitude |
| `K_epochs` | Number of epochs to optimize policy | Controls optimization iterations per update |

### The Update Method

The `update()` method in the PPO class is the main entry point for the policy update mechanism:

- It computes discounted returns from the collected experiences
- Normalizes rewards for stable training
- Calculates advantages
- Performs multiple optimization iterations
- Updates the old policy with new parameters
- Clears the buffer for the next collection phase

Sources: [PPO.py:200-251]()

## Advantages of this Implementation

This implementation of PPO's policy update mechanism offers several advantages:

1. **Stability**: The clipped objective prevents large policy updates that could destabilize training
2. **Sample Efficiency**: Multiple optimization epochs on the same data allow for better utilization of experiences
3. **Balance**: The loss function balances policy improvement, value estimation accuracy, and exploration
4. **Clear Separation**: Maintaining separate "current" and "old" policies helps stabilize the learning process

The policy update mechanism is the heart of the PPO algorithm, enabling stable and efficient reinforcement learning across a variety of environments.

---

# Page: Training Guide

# Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This guide provides detailed instructions for training PPO (Proximal Policy Optimization) agents using the `train.py` script in the PPO-PyTorch repository. It covers environment configuration, hyperparameter settings, the training workflow, monitoring progress, and managing trained models. For testing trained agents, please refer to [Testing Guide](#4).

Sources: [train.py:14-254]()

## Training Workflow Overview

The training process follows a specific workflow from initialization to completion. Understanding this workflow is essential for effectively training PPO agents.

```mermaid
flowchart TD
    A["Initialize Environment"] --> B["Create PPO Agent"]
    B --> C["Begin Training Loop"]
    C --> D["Reset Environment"]
    D --> E["Episode Loop"]
    E --> F["Select Action"]
    F --> G["Step Environment"]
    G --> H["Store Experience"]
    H --> I["Episode Complete?"]
    I -->|"No"| F
    I -->|"Yes"| J["Update Episode Stats"]
    J --> K["Max Timesteps Reached?"]
    K -->|"No"| D
    K -->|"Yes"| L["End Training"]
    
    %% Policy Update
    H --> M{"Update Timestep\nReached?"}
    M -->|"Yes"| N["Update Policy"]
    N --> I
    M -->|"No"| I
    
    %% Action STD Decay
    H --> O{"Action STD Decay\nFreq Reached?"}
    O -->|"Yes"| P["Decay Action STD"]
    P --> I
    O -->|"No"| I
    
    %% Save Model
    H --> Q{"Save Model Freq\nReached?"}
    Q -->|"Yes"| R["Save Model Checkpoint"]
    R --> I
    Q -->|"No"| I
```

Sources: [train.py:142-249](), [PPO.py:175-198](), [PPO.py:200-251]()

## Environment Configuration

The first step in training is to configure the environment in which the agent will learn.

### Setting Up the Environment

```python
env_name = "RoboschoolWalker2d-v1"
has_continuous_action_space = True  # continuous action space; else discrete
```

This code initializes the environment and specifies whether it has a continuous or discrete action space. The repository supports various Gym and Roboschool environments.

Sources: [train.py:18-21]()

### Understanding Action Spaces

The repository handles both continuous and discrete action spaces:

| Action Space Type | Description | Configuration |
|-------------------|-------------|---------------|
| Continuous | Actions represented as real values within a range | `has_continuous_action_space = True` |
| Discrete | Actions represented as integers from a fixed set | `has_continuous_action_space = False` |

Sources: [train.py:19-21](), [PPO.py:38-65]()

## Hyperparameter Configuration

Proper hyperparameter configuration is crucial for successful training. The hyperparameters can be grouped into several categories:

```mermaid
classDiagram
    class TrainingHyperparameters {
        max_ep_len
        max_training_timesteps
        update_timestep
        save_model_freq
        print_freq
        log_freq
    }
    
    class PPOHyperparameters {
        K_epochs
        eps_clip
        gamma
        lr_actor
        lr_critic
    }
    
    class ActionSpaceHyperparameters {
        has_continuous_action_space
        action_std
        action_std_decay_rate
        min_action_std
        action_std_decay_freq
    }
    
    class RandomSeed {
        random_seed
    }
```

Sources: [train.py:18-48]()

### Core Training Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_ep_len` | Maximum timesteps in one episode | 1000 |
| `max_training_timesteps` | Total training timesteps | 3e6 |
| `update_timestep` | Policy update frequency (timesteps) | max_ep_len * 4 |
| `print_freq` | Frequency to print avg reward | max_ep_len * 10 |
| `log_freq` | Frequency to log avg reward | max_ep_len * 2 |
| `save_model_freq` | Frequency to save model | 1e5 |

Sources: [train.py:23-28](), [train.py:39-40]()

### PPO Algorithm Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `K_epochs` | Number of epochs to update policy | 80 |
| `eps_clip` | Clip parameter for PPO | 0.2 |
| `gamma` | Discount factor | 0.99 |
| `lr_actor` | Learning rate for actor network | 0.0003 |
| `lr_critic` | Learning rate for critic network | 0.001 |

Sources: [train.py:39-46]()

### Continuous Action Space Hyperparameters

For environments with continuous action spaces, the following hyperparameters control the exploration-exploitation balance:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `action_std` | Initial standard deviation for action distribution | 0.6 |
| `action_std_decay_rate` | Rate at which to decay action_std | 0.05 |
| `min_action_std` | Minimum value for action_std | 0.1 |
| `action_std_decay_freq` | Frequency to decay action_std (timesteps) | 2.5e5 |

Sources: [train.py:30-33]()

## Training Process

The training process consists of several key components that work together to train the PPO agent.

### Data Flow During Training

```mermaid
flowchart LR
    A["Environment"] -->|"States\nRewards\nDone signals"| B["PPO Agent"]
    B -->|"Actions"| A
    
    B -->|"Experiences"| C["RolloutBuffer"]
    C -->|"Batches for\nPolicy Update"| B
    
    B -->|"Model\nCheckpoints"| D[("PPO_preTrained/")]
    B -->|"Training\nMetrics"| E[("PPO_logs/")]
    
    subgraph "PPO Agent Components"
        F["policy_old\n(ActorCritic)"]
        G["policy\n(ActorCritic)"]
        H["Optimizer"]
    end
```

Sources: [train.py:168-238](), [PPO.py:124-146]()

### Initialization

```python
# initialize a PPO agent
ppo_agent = PPO(state_dim, action_dim, lr_actor, lr_critic, gamma, K_epochs, 
                eps_clip, has_continuous_action_space, action_std)
```

The PPO agent is initialized with the state and action dimensions determined from the environment, along with the hyperparameters specified earlier.

Sources: [train.py:144-145]()

### Training Loop

The main training loop runs until the maximum number of timesteps is reached:

1. Reset environment to get initial state
2. For each timestep in the episode:
   - Select action using current policy
   - Take action in environment
   - Store experience (state, action, reward, terminal flag)
   - Perform policy update if update frequency is reached
   - Decay action standard deviation if decay frequency is reached (continuous action space only)
   - Log/print progress if log/print frequency is reached
   - Save model if save frequency is reached
3. Update running statistics for episode reward
4. Start next episode

Sources: [train.py:168-238]()

### Policy Update

The policy update is the core of the PPO algorithm:

```python
# update PPO agent
if time_step % update_timestep == 0:
    ppo_agent.update()
```

The `update()` method in the PPO class:
1. Calculates discounted returns
2. Normalizes rewards
3. Computes advantages
4. Performs multiple epochs of policy optimization
5. Copies new policy weights to old policy
6. Clears the experience buffer

Sources: [train.py:186-188](), [PPO.py:200-251]()

### Action Standard Deviation Decay

For continuous action spaces, the standard deviation of the action distribution is decayed over time to reduce exploration:

```python
# if continuous action space; then decay action std of output action distribution
if has_continuous_action_space and time_step % action_std_decay_freq == 0:
    ppo_agent.decay_action_std(action_std_decay_rate, min_action_std)
```

Sources: [train.py:190-192](), [PPO.py:159-173]()

## Monitoring Training Progress

The training script provides several ways to monitor progress.

### Console Output

```
Episode : 42     Timestep : 10000     Average Reward : 156.78
```

The average reward for the most recent episodes is printed to the console every `print_freq` timesteps.

Sources: [train.py:207-217]()

### Logging to File

```python
log_f.write('{},{},{}\n'.format(i_episode, time_step, log_avg_reward))
```

Training metrics (episode, timestep, average reward) are logged to a CSV file in the `PPO_logs` directory. These logs can be visualized using the `plot_graph.py` script.

Sources: [train.py:194-205](), [train.py:64-84]()

## Model Saving and Loading

### Saving Models

```python
# save model weights
if time_step % save_model_freq == 0:
    ppo_agent.save(checkpoint_path)
```

Models are saved every `save_model_freq` timesteps to the `PPO_preTrained` directory.

Sources: [train.py:219-226](), [PPO.py:253-254]()

### Checkpoint Organization

```
PPO_preTrained/
└── {env_name}/
    └── PPO_{env_name}_{random_seed}_{run_num}.pth
```

Models are organized by environment name, with filenames indicating the environment, random seed, and run number.

Sources: [train.py:87-100]()

## Training Execution

To start training, simply run the `train.py` script:

```bash
python train.py
```

This will start training with the default hyperparameters. To modify hyperparameters, edit the values in the script before running.

Sources: [train.py:252-254]()

## Tips for Effective Training

1. **Hyperparameter Tuning**: Start with the default hyperparameters and adjust based on your environment's complexity and characteristics.

2. **Action Space Considerations**: 
   - For continuous action spaces, start with a higher `action_std` and decay it gradually.
   - For discrete action spaces, focus on tuning the core PPO hyperparameters.

3. **Training Duration**: More complex environments generally require longer training. Monitor the average reward trend to determine if training should continue.

4. **Resource Management**: PPO training can be computationally intensive. Consider using a GPU if available, especially for complex environments and neural network architectures.

Sources: [train.py:18-48](), [PPO.py:159-173]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to configuring hyperparameters for the PPO implementation in this repository. It covers environment settings, algorithm parameters, action space configuration, and logging options. Proper hyperparameter configuration is critical for achieving optimal agent performance across different environments.

For information about the differences between continuous and discrete action spaces, see [Continuous vs. Discrete Action Spaces](#3.2).

## Overview of Hyperparameters

The PPO implementation uses several categories of hyperparameters that control different aspects of the training process. These hyperparameters are defined in the training script and passed to the PPO agent.

```mermaid
flowchart TD
    subgraph "Hyperparameter Categories"
        A["Environment Parameters"]
        B["PPO Algorithm Parameters"]
        C["Action Space Parameters"]
        D["Logging & Checkpointing"]
    end

    A --> A1["env_name"]
    A --> A2["max_ep_len"]
    A --> A3["max_training_timesteps"]
    A --> A4["has_continuous_action_space"]

    B --> B1["update_timestep"]
    B --> B2["K_epochs"]
    B --> B3["eps_clip"]
    B --> B4["gamma"]
    B --> B5["lr_actor/lr_critic"]

    C --> C1["action_std (continuous)"]
    C --> C2["action_std_decay_rate"]
    C --> C3["min_action_std"]
    C --> C4["action_std_decay_freq"]

    D --> D1["print_freq"]
    D --> D2["log_freq"]
    D --> D3["save_model_freq"]
```

Sources: [train.py:18-48](). [PPO.py:124-147]()

## Environment Hyperparameters

These parameters define the training environment and episode structure.

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `env_name` | Name of the gym environment | "RoboschoolWalker2d-v1" | Must be a valid Gym environment |
| `has_continuous_action_space` | Type of action space | `True` | Set to `False` for discrete action environments |
| `max_ep_len` | Maximum timesteps per episode | 1000 | Environment-specific, typically set to env's default limit |
| `max_training_timesteps` | Total training timesteps | 3e6 | Higher values for complex environments |

The environment name determines the task the agent will learn, while `max_ep_len` limits episode length. The `max_training_timesteps` controls the overall training duration.

```mermaid
graph TD
    subgraph "Environment Configuration Flow"
        A["Set env_name"] --> B["Create Environment"]
        B --> C["Determine Action Space Type"]
        C --> D1["Continuous Actions"]
        C --> D2["Discrete Actions"]
        B --> E["Set max_ep_len"]
        E --> F["Configure Training Length"]
        F --> G["max_training_timesteps"]
    end
```

Sources: [train.py:18-25](). [train.py:53-62]()

## PPO Algorithm Hyperparameters

These parameters directly control the PPO algorithm's behavior and learning process.

| Parameter | Description | Default | Typical Range |
|-----------|-------------|---------|---------------|
| `update_timestep` | Policy update frequency | `max_ep_len * 4` | 1000-5000 |
| `K_epochs` | PPO update epochs | 80 | 10-100 |
| `eps_clip` | PPO clipping parameter | 0.2 | 0.1-0.3 |
| `gamma` | Discount factor | 0.99 | 0.9-0.999 |
| `lr_actor` | Learning rate for actor | 0.0003 | 1e-5 to 1e-3 |
| `lr_critic` | Learning rate for critic | 0.001 | 1e-4 to 1e-2 |
| `random_seed` | Random seed | 0 | Any integer (0 = no seed) |

### Critical Parameters and Their Effects

- **`update_timestep`**: Determines how frequently the policy is updated. Too frequent updates can lead to instability, while too infrequent updates slow down learning.
- **`K_epochs`**: Number of optimization epochs per update. Higher values lead to more aggressive policy updates but may cause instability.
- **`eps_clip`**: Controls the clipping of the policy ratio to prevent too large policy updates. Smaller values lead to more conservative updates.
- **`gamma`**: Discount factor for future rewards. Higher values (closer to 1) prioritize long-term rewards.

```mermaid
flowchart TD
    subgraph "PPO Update Cycle"
        A["Collect Experience"] --> B["Buffer Filled?"]
        B -->|"Yes (time_step % update_timestep == 0)"| C["Update Policy"]
        B -->|"No"| A
        C --> D["Optimize for K_epochs"]
        D --> E["Apply eps_clip to Constrain Updates"]
        E --> F["Update Complete"]
        F --> A
    end
```

Sources: [train.py:38-48](). [PPO.py:124-147](). [PPO.py:200-251]()

## Action Space Configuration

The PPO implementation supports both continuous and discrete action spaces, with additional hyperparameters for continuous action spaces.

### Continuous Action Space Hyperparameters

For environments with continuous action spaces, these parameters control the exploration behavior:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `action_std` | Initial standard deviation | 0.6 | Controls initial exploration |
| `action_std_decay_rate` | Decay rate for std | 0.05 | Lower for slower decay |
| `min_action_std` | Minimum std value | 0.1 | Lower bound for exploration |
| `action_std_decay_freq` | Decay frequency | 2.5e5 | How often to decay the std |

The action standard deviation controls exploration—higher values encourage more exploration, while lower values lead to more exploitation. The implementation includes a linear decay mechanism that gradually reduces exploration over time.

```mermaid
graph TD
    subgraph "Action Std Decay Mechanism"
        A["Initialize action_std"] --> B["Agent Exploration"]
        B --> C["time_step % action_std_decay_freq == 0?"]
        C -->|"Yes"| D["Decay action_std"]
        C -->|"No"| B
        D --> E["action_std <= min_action_std?"]
        E -->|"Yes"| F["Set action_std = min_action_std"]
        E -->|"No"| B
        F --> B
    end
```

Sources: [train.py:30-33](). [train.py:191-192](). [PPO.py:159-173]()

## Logging and Checkpointing

These parameters control how training progress is recorded and models are saved:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `print_freq` | Print frequency | `max_ep_len * 10` | Prints average reward |
| `log_freq` | Log frequency | `max_ep_len * 2` | Writes to CSV log file |
| `save_model_freq` | Model save frequency | 1e5 | Saves model checkpoint |

Proper logging is essential for monitoring training progress and debugging. The implementation automatically creates log directories and files based on the environment name.

Sources: [train.py:26-28](). [train.py:64-84](). [train.py:87-101]()

## Recommended Configurations

Different environments may require different hyperparameter settings. Here are some recommended configurations for common environments:

### For Locomotion Tasks (HalfCheetah, Walker, Hopper)

```
env_name = "RoboschoolHalfCheetah-v1"
has_continuous_action_space = True
max_ep_len = 1000
max_training_timesteps = 3e6
action_std = 0.6
action_std_decay_rate = 0.05
min_action_std = 0.1
K_epochs = 80
eps_clip = 0.2
gamma = 0.99
lr_actor = 0.0003
lr_critic = 0.001
```

### For Simpler Control Tasks (CartPole, Acrobot)

```
env_name = "CartPole-v1"
has_continuous_action_space = False
max_ep_len = 500
max_training_timesteps = 1e6
K_epochs = 40
eps_clip = 0.2
gamma = 0.99
lr_actor = 0.0003
lr_critic = 0.001
```

Sources: [train.py:18-48]()

## Configuration in Code

In the implementation, hyperparameters are set in the `train()` function in [train.py:15-250](). They are then passed to the PPO agent constructor:

```mermaid
classDiagram
    class "train.py" {
        +train()
        -env_name
        -has_continuous_action_space
        -max_ep_len
        -max_training_timesteps
        -action_std
        -K_epochs
        -eps_clip
        -gamma
        -lr_actor
        -lr_critic
    }
    
    class "PPO" {
        +__init__(state_dim, action_dim, lr_actor, lr_critic, gamma, K_epochs, eps_clip, has_continuous_action_space, action_std)
        +set_action_std(new_action_std)
        +decay_action_std(action_std_decay_rate, min_action_std)
        +update()
    }
    
    "train.py" --> "PPO" : initializes with hyperparameters
```

Sources: [train.py:144-145](). [PPO.py:124-147]()

## Hyperparameter Tuning Guidelines

When tuning hyperparameters for a new environment or to improve performance:

1. **Start with defaults**: Use the recommended configurations as a starting point
2. **Tune learning rates**: If learning is unstable or slow, adjust `lr_actor` and `lr_critic`
3. **Adjust exploration**: For continuous action spaces, modify `action_std` and its decay parameters
4. **Optimize PPO parameters**: Fine-tune `K_epochs` and `eps_clip` if learning plateaus
5. **Scale timesteps**: Increase `max_training_timesteps` for complex environments

The most impactful parameters to tune first are typically:
- Learning rates (`lr_actor`, `lr_critic`)
- Exploration parameters (`action_std` and related)
- PPO update frequency (`update_timestep`)

Sources: [train.py:38-48](). [PPO.py:124-147]()

---

# Page: Continuous vs. Discrete Action Spaces

# Continuous vs. Discrete Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document explains how the PPO-PyTorch implementation handles both continuous and discrete action spaces. It covers the architectural differences, configuration parameters, and training considerations specific to each action space type. Understanding these differences is essential for properly configuring and training PPO agents across various environments.

For information about general hyperparameter configuration, see [Hyperparameter Configuration](#3.1).

## Action Space Fundamentals

Reinforcement learning environments can have two primary types of action spaces:

1. **Continuous Action Spaces**: Actions are real-valued vectors within specified ranges (e.g., joint torques in robotics)
2. **Discrete Action Spaces**: Actions are selected from a finite set of possibilities (e.g., move left/right/up/down in Atari games)

This implementation supports both types through a single codebase with conditional logic.

```mermaid
flowchart TD
    A["Environment Action Space Type"] --> B{"has_continuous_action_space?"}
    B -->|"True"| C["Continuous Actions"]
    B -->|"False"| D["Discrete Actions"]
    
    C --> E["MultivariateNormal Distribution"]
    C --> F["Action Std Exploration"]
    C --> G["Tanh Output Activation"]
    
    D --> H["Categorical Distribution"]
    D --> I["Fixed Exploration (entropy)"]
    D --> J["Softmax Output Activation"]
```

**Title: Action Space Type Decision Tree**

Sources: [PPO.py:38-121]()

## Configuration Setup

When initializing training, you must first specify whether the environment has a continuous or discrete action space.

```python
# Set in train.py
has_continuous_action_space = True  # Set to False for discrete action spaces
```

The action space dimension is determined differently based on this setting:

```mermaid
flowchart LR
    A["Environment Initialization"] --> B{"has_continuous_action_space?"}
    
    B -->|"True"| C["action_dim = env.action_space.shape[0]"]
    B -->|"False"| D["action_dim = env.action_space.n"]
    
    C --> E["Creates vector of continuous actions"]
    D --> F["Creates distribution over discrete actions"]
```

**Title: Action Dimension Determination Process**

Sources: [train.py:59-62]()

### Continuous Action Space Parameters

When using continuous action spaces, several additional parameters control exploration:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `action_std` | Initial standard deviation for action distribution | 0.6 |
| `action_std_decay_rate` | Linear decay rate for action_std | 0.05 |
| `min_action_std` | Minimum std value (decay stops at this threshold) | 0.1 |
| `action_std_decay_freq` | Frequency of std decay (in timesteps) | 250,000 |

Sources: [train.py:30-33](), [PPO.py:159-173]()

## Implementation Architecture

### Neural Network Differences

The `ActorCritic` class defines different network architectures based on the action space type:

```mermaid
classDiagram
    class ActorCritic {
        +has_continuous_action_space: bool
        +actor: nn.Sequential
        +critic: nn.Sequential
        +action_var
        +act(state)
        +evaluate(state, action)
    }
    
    class ContinuousActor {
        +Linear(state_dim, 64)
        +Tanh()
        +Linear(64, 64)
        +Tanh()
        +Linear(64, action_dim)
        +Tanh()
    }
    
    class DiscreteActor {
        +Linear(state_dim, 64)
        +Tanh()
        +Linear(64, 64)
        +Tanh()
        +Linear(64, action_dim)
        +Softmax(dim=-1)
    }
    
    class Critic {
        +Linear(state_dim, 64)
        +Tanh()
        +Linear(64, 64)
        +Tanh()
        +Linear(64, 1)
    }
    
    ActorCritic *-- ContinuousActor: "if has_continuous_action_space"
    ActorCritic *-- DiscreteActor: "if not has_continuous_action_space"
    ActorCritic *-- Critic: "shared across both types"
```

**Title: Actor-Critic Network Architecture by Action Space Type**

Key differences:
- Continuous actors use Tanh for final activation, constraining outputs to [-1, 1]
- Discrete actors use Softmax for final activation, producing a probability distribution

Sources: [PPO.py:48-65]()

### Action Selection Process

The action selection process differs significantly between continuous and discrete spaces:

```mermaid
flowchart TD
    A["select_action(state)"] --> B{"has_continuous_action_space?"}
    
    B -->|"True"| C["action_mean = actor(state)"]
    B -->|"False"| D["action_probs = actor(state)"]
    
    C --> E["Create covariance matrix with self.action_var"]
    D --> F["Create Categorical distribution"]
    
    E --> G["Sample from MultivariateNormal(action_mean, cov_mat)"]
    F --> H["Sample from Categorical(action_probs)"]
    
    G --> I["Return action as numpy array"]
    H --> J["Return action as single item"]
```

**Title: Action Selection Process by Action Space Type**

Sources: [PPO.py:176-198]()

## Exploration Mechanism

### Continuous Action Spaces: Action Standard Deviation

For continuous action spaces, exploration is controlled by the action standard deviation (`action_std`):

1. Higher values encourage more exploration (actions can deviate more from the mean)
2. Lower values favor exploitation (actions stay closer to the policy's output)

The implementation includes an action standard deviation decay mechanism that gradually decreases exploration over time:

```mermaid
flowchart LR
    A["Training Loop"] -->|"Every action_std_decay_freq steps"| B["decay_action_std()"]
    B --> C["action_std = action_std - action_std_decay_rate"]
    C --> D{"action_std <= min_action_std?"}
    D -->|"Yes"| E["Set action_std = min_action_std"]
    D -->|"No"| F["Keep reduced action_std"]
    E --> G["Update policy with new action_std"]
    F --> G
```

**Title: Action Standard Deviation Decay Process**

Sources: [PPO.py:159-173](), [train.py:191-192]()

### Discrete Action Spaces: Entropy-Based Exploration

For discrete action spaces, exploration is implicitly controlled through the entropy term in the PPO loss function:

```python
loss = -torch.min(surr1, surr2) + 0.5 * self.MseLoss(state_values, rewards) - 0.01 * dist_entropy
```

The entropy coefficient (0.01) controls how much the policy is encouraged to maintain diverse action probabilities.

Sources: [PPO.py:240]()

## Training Considerations

### Continuous Action Space Considerations

1. **Initialization**: Set appropriate initial `action_std` based on environment dynamics
   - Large action spaces may need higher initial std
   - Precise control tasks may need lower initial std

2. **Decay Schedule**: Configure decay parameters based on training length
   - `action_std_decay_rate` and `action_std_decay_freq` determine exploration decrease rate
   - Too fast decay can lead to premature convergence

3. **Monitoring**: Track action distribution during training
   - If actions saturate at extremes, adjust std parameters

Sources: [train.py:30-33](), [train.py:191-192]()

### Discrete Action Space Considerations

1. **Distribution Entropy**: Monitor entropy of action distribution
   - Too low entropy early in training suggests premature convergence
   
2. **Action Space Size**: Larger discrete action spaces may need:
   - More training time
   - More complex network architecture
   - Different hyperparameters (e.g., learning rate)

Sources: [PPO.py:240]()

## Code Usage Examples

### Configuring a Continuous Action Space Environment

```python
# In train.py:
has_continuous_action_space = True
action_std = 0.6
action_std_decay_rate = 0.05
min_action_std = 0.1
action_std_decay_freq = int(2.5e5)

# When initializing PPO agent:
ppo_agent = PPO(state_dim, action_dim, lr_actor, lr_critic, gamma, 
                K_epochs, eps_clip, has_continuous_action_space, action_std)
```

### Configuring a Discrete Action Space Environment

```python
# In train.py:
has_continuous_action_space = False

# No action_std parameters needed

# When initializing PPO agent:
ppo_agent = PPO(state_dim, action_dim, lr_actor, lr_critic, gamma, 
                K_epochs, eps_clip, has_continuous_action_space)
```

Sources: [train.py:19-33](), [train.py:145]()

## Practical Implementation Details

In this implementation:

1. **Environment Compatibility**: 
   - Continuous: Works with environments like MuJoCo, PyBullet, and Roboschool physics simulators
   - Discrete: Works with environments like Atari games, GridWorld, and similar discrete-action tasks

2. **Code Structure**: 
   - A single `PPO` class handles both action space types through conditional logic
   - The flag `has_continuous_action_space` controls all relevant differences

3. **Performance Implications**:
   - Continuous action spaces typically require more exploration and training time
   - Discrete spaces may converge faster but can struggle with large action spaces

Sources: [PPO.py:127-131](), [PPO.py:38-42]()

---

# Page: Testing Guide

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [test.py](test.py)

</details>



This guide provides comprehensive instructions for evaluating trained PPO agents using the `test.py` script. It covers the testing workflow, configuration parameters, and interpretation of test results. For information about training agents, see [Training Guide](#3), and for visualizing agent behavior, see [Agent Behavior Visualization](#5.2).

## Testing Workflow

The testing process evaluates a pretrained PPO agent in a specified environment to assess its performance. This process involves loading a saved model, running it through test episodes, and calculating performance metrics.

```mermaid
flowchart TB
    A["Initialize Environment & Agent"] --> B["Load Pretrained Model"]
    B --> C["Run Test Episodes"]
    C --> D["Calculate Average Reward"]
    
    subgraph "Setup Phase"
        A
        B
    end
    
    subgraph "Execution Phase"
        C
    end
    
    subgraph "Evaluation Phase"
        D
    end
```

Sources: [test.py:15-78](), [test.py:82-107]()

## Key Components

The testing framework consists of several interconnected components that work together to evaluate agent performance.

```mermaid
classDiagram
    class TestingFramework {
        +initialize_environment()
        +load_agent()
        +run_episodes()
        +calculate_metrics()
    }
    
    class Environment {
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
    }
    
    class PPOAgent {
        +policy_old
        +buffer
        +select_action(state)
        +load(checkpoint_path)
    }
    
    TestingFramework --> Environment : uses
    TestingFramework --> PPOAgent : evaluates
    Environment --> PPOAgent : provides state to
    PPOAgent --> Environment : acts on
```

Sources: [test.py:15-116](), [PPO.py:124-258]()

## Configuration Parameters

Testing requires proper configuration to ensure accurate evaluation of agent performance. The key parameters are organized into three categories:

### Environment Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `env_name` | Name of the Gym environment to test | "RoboschoolWalker2d-v1" |
| `has_continuous_action_space` | Boolean indicating if actions are continuous | `True` |
| `max_ep_len` | Maximum timesteps in one episode | 1000 |
| `action_std` | Standard deviation for action distribution (for continuous action spaces) | 0.1 |

Sources: [test.py:19-39]()

### Testing Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `render` | Boolean to render environment on screen | `True` |
| `frame_delay` | Delay between frames (in seconds) | 0 |
| `total_test_episodes` | Number of test episodes to run | 10 |

Sources: [test.py:41-44]()

### Agent Hyperparameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `K_epochs` | Update policy for K epochs | 80 |
| `eps_clip` | Clip parameter for PPO | 0.2 |
| `gamma` | Discount factor | 0.99 |
| `lr_actor` | Learning rate for actor | 0.0003 |
| `lr_critic` | Learning rate for critic | 0.001 |

Sources: [test.py:46-51]()

## Running Tests

To test a trained agent, you need to:

1. Configure the parameters in `test.py`
2. Specify the correct path to the pretrained model
3. Run the script

The test process loads a pretrained model from the `PPO_preTrained` directory and runs it for the specified number of episodes. The average reward across all test episodes is reported at the end.

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test.py"
    participant Env as "Gym Environment"
    participant Agent as "PPO Agent"
    
    User->>TestScript: Execute
    TestScript->>Env: Initialize (env_name)
    TestScript->>Agent: Initialize (state_dim, action_dim)
    TestScript->>Agent: Load model (checkpoint_path)
    
    loop For each episode
        TestScript->>Env: Reset
        loop Until done or max_ep_len
            TestScript->>Agent: select_action(state)
            Agent->>TestScript: Return action
            TestScript->>Env: step(action)
            Env->>TestScript: Return state, reward, done
            opt If render enabled
                TestScript->>Env: render()
            end
        end
        TestScript->>TestScript: Accumulate episode reward
    end
    
    TestScript->>User: Report average test reward
```

Sources: [test.py:83-115]()

### Loading Pretrained Models

The test script loads pretrained models from the `PPO_preTrained` directory. The model path is constructed using the environment name, random seed, and run number:

```
PPO_preTrained/{env_name}/PPO_{env_name}_{random_seed}_{run_num_pretrained}.pth
```

You need to set the `random_seed` and `run_num_pretrained` variables to load a specific checkpoint.

Sources: [test.py:70-78]()

## Example Test Execution

When you run the test script, it will print progress information and results:

```
loading network from : PPO_preTrained/RoboschoolWalker2d-v1/PPO_RoboschoolWalker2d-v1_0_0.pth
--------------------------------------------------------------------------------------------
Episode: 1 		 Reward: 983.45
Episode: 2 		 Reward: 876.21
Episode: 3 		 Reward: 912.73
...
Episode: 10 		 Reward: 902.18
============================================================================================
average test reward : 923.56
============================================================================================
```

This output shows the reward for each test episode and the average reward across all episodes, which is the key performance metric.

Sources: [test.py:80-115]()

## Understanding Test Results

The primary metric for evaluating agent performance is the average reward across all test episodes. Higher values indicate better performance, though the specific interpretation depends on the environment:

- For locomotion tasks (like RoboschoolWalker2d-v1), rewards typically measure distance traveled and energy efficiency
- For balancing tasks (like CartPole-v1), rewards measure how long the agent maintains balance
- For more complex tasks, rewards may incorporate multiple objectives

The appropriate performance benchmark depends on the specific environment and task difficulty.

## Testing Different Action Spaces

The PPO implementation supports both continuous and discrete action spaces. The testing procedure differs slightly between them:

### Continuous Action Spaces

For environments with continuous action spaces (like robotic locomotion tasks):
- Set `has_continuous_action_space = True`
- Set appropriate `action_std` value (should match training value)
- The agent outputs continuous action values

Sources: [test.py:36-39](), [PPO.py:176-187]()

### Discrete Action Spaces

For environments with discrete action spaces (like CartPole-v1):
- Set `has_continuous_action_space = False`
- Set `action_std = None`
- The agent outputs discrete action indices

Sources: [test.py:21-24](), [PPO.py:188-198]()

## Customizing Test Execution

You can customize the testing process by modifying various parameters in the `test.py` file:

- To disable rendering (for faster testing): Set `render = False`
- To test more episodes: Increase `total_test_episodes`
- To test different environments: Change `env_name` and related parameters
- To add delay between frames (for better visualization): Set `frame_delay` to a positive value

Sources: [test.py:41-44]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_gif.py](make_gif.py)
- [plot_graph.py](plot_graph.py)

</details>



The PPO-PyTorch repository provides robust visualization capabilities to help users monitor training progress and visualize trained agent behavior. This page describes the visualization tools available in the repository, how they integrate with the training and testing workflows, and how to customize them for your needs.

For information about training PPO agents, see [Training Guide](#3). For testing trained agents, see [Testing Guide](#4).

## Directory Structure

The repository organizes visualization outputs in dedicated directories, keeping them separate from training logs and model checkpoints:

```mermaid
graph TD
    A["Root Directory"] --> B["PPO_logs/"]
    A --> C["PPO_figs/"]
    A --> D["PPO_gif_images/"]
    A --> E["PPO_gifs/"]
    
    B --> B1["Environment Folders"]
    C --> C1["Environment Folders"]
    D --> D1["Environment Folders"]
    E --> E1["Environment Folders"]
    
    B1 --> B2["CSV Log Files"]
    C1 --> C2["Training Progress Figures"]
    D1 --> D2["Agent Behavior Frame Images"]
    E1 --> E2["Agent Behavior GIFs"]
```

The visualization tools automatically create these directories if they don't exist:
- `PPO_figs/` - Contains training progress plots generated by `plot_graph.py`
- `PPO_gif_images/` - Contains individual frame images from agent runs
- `PPO_gifs/` - Contains GIF animations of trained agent behavior

Within each directory, files are organized by environment name, allowing for easy management of visualizations across multiple environments.

Sources: [plot_graph.py:31-39](), [make_gif.py:56-74]()

## Training Progress Visualization

The `plot_graph.py` script provides functionality to visualize training progress by plotting reward curves from training logs.

```mermaid
flowchart LR
    A["PPO_logs/{env_name}/"] -->|"Read CSV logs"| B["plot_graph.py"]
    B -->|"Process data"| C["Data Smoothing"]
    C -->|"Generate figure"| D["Matplotlib Plot"]
    D -->|"Save figure"| E["PPO_figs/{env_name}/"]
    
    subgraph "Data Processing"
        C
    end
```

### Key Features:

1. **Multiple Run Visualization**: Can visualize individual training runs or the average of multiple runs
2. **Data Smoothing**: Applies rolling window smoothing to reward data for clearer trend visualization
3. **Customizable Appearance**: Offers parameters to adjust figure dimensions, line thickness, and smoothing factors

### Usage:

To generate training progress visualizations:
1. Ensure training logs exist in `PPO_logs/{env_name}/`
2. Configure environment name and visualization parameters in `plot_graph.py`
3. Run `python plot_graph.py`

### Customization Parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env_name` | Environment to visualize | 'RoboschoolWalker2d-v1' |
| `fig_num` | Figure number to prevent overwriting | 0 |
| `plot_avg` | Plot average of all runs if True | True |
| `window_len_smooth` | Window length for main smoothing | 20 |
| `window_len_var` | Window length for variance visualization | 5 |
| `fig_width` | Width of output figure | 10 |
| `fig_height` | Height of output figure | 6 |

Sources: [plot_graph.py:6-120]()

## Agent Behavior Visualization

The `make_gif.py` script allows users to visualize the behavior of trained agents by creating GIF animations of agent performances in environments.

```mermaid
flowchart TD
    A["PPO_preTrained/{env_name}/"] -->|"Load model"| B["make_gif.py"]
    B -->|"Run agent"| C["Environment"]
    C -->|"Render frames"| D["save_gif_images()"]
    D -->|"Save frames"| E["PPO_gif_images/{env_name}/"]
    E -->|"Process frames"| F["save_gif()"]
    F -->|"Create GIF"| G["PPO_gifs/{env_name}/"]
    
    subgraph "Frame Collection"
        C
        D
    end
    
    subgraph "GIF Creation"
        F
    end
```

### Process:

1. **Frame Collection**: Loads a pre-trained agent model, runs it in the environment, and saves individual frames as JPEG images
2. **GIF Creation**: Combines the saved frames into a GIF animation with customizable parameters
3. **Size Optimization**: Provides options to control GIF file size by selecting frames and adjusting duration

### Key Functions:

1. **`save_gif_images(env_name, has_continuous_action_space, max_ep_len, action_std)`**
   - Loads a pre-trained agent
   - Runs the agent for one episode while saving each timestep as an image
   - Creates the required directory structure

2. **`save_gif(env_name)`**
   - Loads the saved images
   - Creates a GIF animation with customizable frame selection and duration
   - Saves the GIF to the appropriate directory

3. **`list_gif_size(env_name)`**
   - Lists the byte size of generated GIFs for reference

Sources: [make_gif.py:34-167]()

## Visualization Workflow

The visualization tools are designed to integrate with the training and testing workflow:

```mermaid
graph TD
    A["train.py"] -->|"Generate logs"| B["PPO_logs/"]
    B -->|"Input"| C["plot_graph.py"]
    C -->|"Output"| D["PPO_figs/"]
    
    A -->|"Save models"| E["PPO_preTrained/"]
    E -->|"Input"| F["make_gif.py"]
    F -->|"Output"| G["PPO_gifs/"]
    
    subgraph "Training Visualization"
        B
        C
        D
    end
    
    subgraph "Agent Visualization"
        E
        F
        G
    end
```

This workflow allows for comprehensive visualization of both training progress and trained agent behavior, providing valuable insights into the performance and behavior of PPO agents.

Sources: [plot_graph.py:1-143](), [make_gif.py:1-220]()

## Customization Guide

### Training Progress Visualization Customization

To customize the training progress plots in `plot_graph.py`:

1. **Change the environment**: Modify the `env_name` variable (line 11)
2. **Plot individual runs or average**: Set `plot_avg` to `True` or `False` (line 14)
3. **Change figure dimensions**: Adjust `fig_width` and `fig_height` (lines 15-16)
4. **Adjust smoothing parameters**:
   - `window_len_smooth` and `min_window_len_smooth` for main trend line (lines 19-20)
   - `window_len_var` and `min_window_len_var` for variance visualization (lines 24-25)

Sources: [plot_graph.py:6-20]()

### Agent Behavior Visualization Customization

To customize GIF generation in `make_gif.py`:

1. **Change the environment**: Uncomment the appropriate environment configuration (lines 183-211)
2. **Adjust GIF parameters**:
   - `total_timesteps` - maximum number of frames to include (line 136)
   - `step` - sampling frequency of frames (every nth frame) (line 137)
   - `frame_duration` - milliseconds per frame (line 138)
3. **Modify GIF numbering**: Change `gif_num` to prevent overwriting existing GIFs (line 133)

Sources: [make_gif.py:129-139](), [make_gif.py:183-211]()

## Use Cases

1. **Training Monitoring**: Use `plot_graph.py` to monitor the training progress of agents, identify convergence trends, and compare performance across different hyperparameter settings.

2. **Algorithm Comparison**: Generate and compare reward plots from different algorithm implementations or hyperparameter configurations.

3. **Agent Demonstration**: Create GIF animations with `make_gif.py` to visually demonstrate the behavior of trained agents in different environments.

4. **Documentation and Sharing**: Use the generated visualizations for documentation, presentations, or sharing results with collaborators.

Sources: [plot_graph.py:1-143](), [make_gif.py:1-220]()

## Integration with Colab

The visualization tools can be used within Google Colab by importing the appropriate scripts. For more details on using the PPO implementation in Google Colab, see [Google Colab Integration](#6).

Sources: [plot_graph.py:1-143](), [make_gif.py:1-220]()

---

# Page: Training Progress Visualization

# Training Progress Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plot_graph.py](plot_graph.py)

</details>



## Purpose and Scope

This document details the training progress visualization system implemented in the PPO-PyTorch repository. It focuses on how to visualize and interpret the performance metrics collected during agent training. The system allows users to monitor reward accumulation over time and compare different training runs.

For information about visualizing trained agent behavior, see [Agent Behavior Visualization](#5.2).

## Overview of the Visualization System

The training progress visualization is primarily handled by the `plot_graph.py` script, which processes training logs stored in the `PPO_logs` directory and generates visual representations saved to the `PPO_figs` directory.

```mermaid
flowchart LR
    A["Training Process"] -->|"Generates CSV logs"| B["PPO_logs/"]
    B -->|"Input"| C["plot_graph.py"]
    C -->|"Generates"| D["PPO_figs/"]
    
    subgraph "Input"
        B
    end
    
    subgraph "Processing"
        C
    end
    
    subgraph "Output"
        D
    end
```

Sources: [plot_graph.py:31-45]()

## Data Flow and Organization

The visualization system follows a structured organization of files and directories to maintain clarity across different environments and runs.

```mermaid
flowchart TD
    A["PPO_logs/"] -->|"Environment specific"| B["env_name/"]
    B -->|"Contains"| C["PPO_env_name_log_0.csv"]
    B -->|"Contains"| D["PPO_env_name_log_1.csv"]
    B -->|"..."| E["..."]
    
    F["plot_graph.py"] -->|"Reads"| A
    F -->|"Processes"| G["Data aggregation and smoothing"]
    G -->|"Creates"| H["PPO_figs/"]
    H -->|"Environment specific"| I["env_name/"]
    I -->|"Contains"| J["PPO_env_name_fig_N.png"]
```

Sources: [plot_graph.py:31-45](), [plot_graph.py:43-61]()

## Log Processing Workflow

The visualization script employs a systematic approach to process training logs and generate informative visualizations:

1. **Log Collection**: Reads all CSV log files for a specified environment
2. **Data Processing**: Aggregates data from multiple runs (optional)
3. **Smoothing**: Applies rolling window smoothing to reduce noise
4. **Visualization**: Plots reward trends over training timesteps
5. **Output**: Saves the generated figure to the appropriate directory

Sources: [plot_graph.py:51-61](), [plot_graph.py:65-101]()

## Configuration Options

The `plot_graph.py` script provides several configuration parameters to customize the visualization:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env_name` | Target environment to visualize | 'RoboschoolWalker2d-v1' |
| `fig_num` | Figure number (to prevent overwriting) | 0 |
| `plot_avg` | Plot average of all runs or individual runs | True |
| `fig_width` | Figure width in inches | 10 |
| `fig_height` | Figure height in inches | 6 |
| `window_len_smooth` | Window length for main smoothing | 20 |
| `window_len_var` | Window length for variance smoothing | 5 |

Sources: [plot_graph.py:6-27]()

## Smoothing Mechanism

The visualization system implements dual smoothing techniques to provide both a clear trend line and a representation of variance:

```mermaid
flowchart TD
    A["Raw reward data"] -->|"Primary smoothing"| B["reward_smooth"]
    A -->|"Secondary smoothing"| C["reward_var"]
    
    subgraph "Smoothing Parameters"
        D["window_len_smooth: 20"]
        E["min_window_len_smooth: 1"]
        F["window_len_var: 5"]
        G["min_window_len_var: 1"]
    end
    
    D -->|"Controls"| B
    E -->|"Controls"| B
    F -->|"Controls"| C
    G -->|"Controls"| C
    
    B -->|"Displayed as"| H["Solid line"]
    C -->|"Displayed as"| I["Transparent line"]
```

The system uses a triangular rolling window to smooth the reward data in two ways:
1. A longer window (`window_len_smooth`) for the main trend line
2. A shorter window (`window_len_var`) for showing local variance

Sources: [plot_graph.py:18-27](), [plot_graph.py:72-76](), [plot_graph.py:85-86]()

## Visualization Modes

The system supports two primary visualization modes controlled by the `plot_avg` parameter:

### Average Mode (plot_avg = True)

When `plot_avg` is set to True, the script:
1. Concatenates all run data
2. Groups by timestep index
3. Calculates the mean value at each timestep
4. Applies smoothing to the averaged data
5. Displays a single line representing the average performance

Sources: [plot_graph.py:65-80]()

### Individual Mode (plot_avg = False)

When `plot_avg` is set to False, the script:
1. Processes each run separately
2. Applies smoothing to each run's data
3. Uses different colors for each run
4. Displays multiple lines showing performance across all runs

Sources: [plot_graph.py:82-100]()

## Graph Formatting

The visualization applies consistent formatting to enhance readability:

```
Axes Configuration:
- X-axis: Timesteps
- Y-axis: Rewards
- Title: Environment name
- Grid: Light gray for better readability
- Legend: Either average across runs or individual run identifiers
```

Sources: [plot_graph.py:105-110]()

## Usage Example

To visualize training progress:

1. Ensure training logs exist in the `PPO_logs/{env_name}/` directory
2. Modify the environment name in `plot_graph.py` (line 11)
3. Adjust visualization parameters as needed
4. Run the script with `python plot_graph.py`
5. The resulting figure will be saved to `PPO_figs/{env_name}/PPO_{env_name}_fig_{fig_num}.png`

Sources: [plot_graph.py:123-125]()

## Integration with Training Pipeline

The training progress visualization fits into the broader PPO training workflow:

```mermaid
flowchart LR
    A["train.py"] -->|"Generates"| B["Training logs"]
    B -->|"Stored in"| C["PPO_logs/"]
    C -->|"Input for"| D["plot_graph.py"]
    D -->|"Creates"| E["Performance visualizations"]
    E -->|"Stored in"| F["PPO_figs/"]
    
    subgraph "Training Process"
        A
        B
    end
    
    subgraph "Visualization Process"
        D
        E
    end
    
    subgraph "Storage"
        C
        F
    end
```

The visualization system is independent from but complementary to the training process, allowing for retrospective analysis of completed training runs.

Sources: [plot_graph.py:31-45](), [plot_graph.py:43-61]()

## Output Interpretation

The generated visualizations provide key insights:

1. **Reward Trends**: The overall direction indicates if the agent is improving
2. **Learning Speed**: The slope of the curve shows how quickly the agent learns
3. **Stability**: The variance band around the smoothed line indicates training stability
4. **Convergence**: Plateauing of rewards suggests the policy has converged

When comparing multiple runs or environments, these visualizations help identify the most effective configurations and hyperparameters.

Sources: [plot_graph.py:72-76](), [plot_graph.py:85-86]()

---

# Page: Agent Behavior Visualization

# Agent Behavior Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_gif.py](make_gif.py)

</details>



## Purpose and Scope

This document explains how to visualize the behavior of trained PPO agents in the PPO-PyTorch implementation. It covers the process of creating GIF animations that show how agents interact with their environments after training. For information about visualizing training metrics and learning progress, see [Training Progress Visualization](#5.1).

## Visualization Overview

The agent behavior visualization system allows users to:
- Load a previously trained PPO agent model
- Run the agent in its environment
- Capture individual frames of the agent's behavior
- Compile these frames into a smooth GIF animation
- Manage the resulting visualization files

This functionality is primarily implemented in the `make_gif.py` script, which handles everything from loading models to generating the final GIF.

```mermaid
flowchart LR
    A["Trained PPO\nModel"] --> B["Agent Execution\nin Environment"]
    B --> C["Frame\nCapture"]
    C --> D["JPG\nImages"]
    D --> E["GIF\nCompilation"]
    E --> F["Final GIF\nAnimation"]
```

Sources: [make_gif.py:33-123](), [make_gif.py:129-167]()

## Visualization Workflow

The visualization process follows these steps:

```mermaid
graph TD
    A["Load Trained PPO Agent"] --> B["Run Agent in Environment"] 
    B --> C["Select Action & Step Environment"]
    C --> D["Render Frame & Save as JPG"]
    D --> E{"Episode\nComplete?"}
    E -->|"No"| C
    E -->|"Yes"| F["Compile JPGs into GIF"]
    F --> G["Display GIF Size Info"]
    
    subgraph "save_gif_images function"
        A
        B
        C
        D
        E
    end
    
    subgraph "save_gif function"
        F
    end
    
    subgraph "list_gif_size function"
        G
    end
```

Sources: [make_gif.py:34-123](), [make_gif.py:129-167](), [make_gif.py:171-178]()

## Directory Structure

The visualization system organizes files in the following structure:

```mermaid
graph TD
    A["Root Directory"] --> B["PPO_preTrained/"]
    A --> C["PPO_gif_images/"]
    A --> D["PPO_gifs/"]
    
    B --> B1["env_name/"]
    B1 --> B2["PPO_env_name_random_seed_run_num.pth"]
    
    C --> C1["env_name/"]
    C1 --> C2["000001.jpg, 000002.jpg, ..."]
    
    D --> D1["env_name/"]
    D1 --> D2["PPO_env_name_gif_0.gif"]
```

- **PPO_preTrained/**: Contains saved model weights organized by environment
- **PPO_gif_images/**: Stores individual frames as JPG images
- **PPO_gifs/**: Contains the final compiled GIF animations

Sources: [make_gif.py:57-74](), [make_gif.py:82-83](), [make_gif.py:141-152]()

## Key Functions

The visualization system consists of three primary functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `save_gif_images()` | Loads a trained agent, runs it in the environment, and saves frames | `env_name`, `has_continuous_action_space`, `max_ep_len`, `action_std` |
| `save_gif()` | Compiles saved JPG images into a GIF animation | `env_name` |
| `list_gif_size()` | Lists the size of created GIFs | `env_name` |

Sources: [make_gif.py:34-123](), [make_gif.py:129-167](), [make_gif.py:171-178]()

## Using the make_gif.py Script

### Configuration Parameters

Before running the script, you need to configure several key parameters:

```python
env_name = "RoboschoolHalfCheetah-v1"  # Name of the environment
has_continuous_action_space = True     # Whether the action space is continuous
max_ep_len = 1000                      # Maximum episode length
action_std = 0.1                       # Action standard deviation (for continuous action spaces)
```

These parameters must match the environment and configuration used during training. The `action_std` parameter is particularly important for continuous action spaces as it must match the value used during training for proper behavior reproduction.

Sources: [make_gif.py:203-206](), [make_gif.py:188-211]()

### GIF Generation Parameters

You can customize the GIF generation process with these parameters:

```python
total_timesteps = 300  # Maximum number of frames to include
step = 10              # Frame sampling rate (use every Nth frame)
frame_duration = 150   # Duration of each frame in milliseconds
```

Adjusting these parameters allows you to control:
- The total length of the GIF
- The smoothness of the animation
- The file size of the resulting GIF

Sources: [make_gif.py:136-138]()

### Loading Trained Models

The script automatically loads a trained model from the `PPO_preTrained` directory based on the environment name, random seed, and run number:

```python
random_seed = 0        # Set this to load a particular checkpoint trained on random seed
run_num_pretrained = 0 # Set this to load a particular checkpoint number
```

The checkpoint path follows this pattern:
```
PPO_preTrained/{env_name}/PPO_{env_name}_{random_seed}_{run_num_pretrained}.pth
```

Sources: [make_gif.py:79-86]()

### Running the Script

The main script executes these three functions in sequence:

```python
# Save JPG images in PPO_gif_images folder
save_gif_images(env_name, has_continuous_action_space, max_ep_len, action_std)

# Save GIF in PPO_gifs folder using JPG images
save_gif(env_name)

# List byte size (in MB) of GIFs
list_gif_size(env_name)
```

Sources: [make_gif.py:214-220]()

## Execution Process Details

### Frame Capture

During execution, the trained agent selects actions for each state, and the environment is rendered in RGB array mode. These frames are converted to images and saved:

```python
for t in range(1, max_ep_len+1):
    action = ppo_agent.select_action(state)
    state, reward, done, _ = env.step(action)
    ep_reward += reward

    img = env.render(mode = 'rgb_array')
    img = Image.fromarray(img)
    img.save(gif_images_dir + '/' + str(t).zfill(6) + '.jpg')

    if done:
        break
```

Each frame is saved with a zero-padded number (e.g., 000001.jpg, 000002.jpg) to maintain proper sequence.

Sources: [make_gif.py:96-107]()

### GIF Compilation

The GIF compilation process:
1. Collects all JPG images from the directory
2. Limits the total frames based on `total_timesteps`
3. Samples frames according to the `step` parameter
4. Compiles the frames into a GIF with the specified `frame_duration`

```python
img_paths = sorted(glob.glob(gif_images_dir))
img_paths = img_paths[:total_timesteps]
img_paths = img_paths[::step]

# save gif
img, *imgs = [Image.open(f) for f in img_paths]
img.save(fp=gif_path, format='GIF', append_images=imgs, save_all=True, 
         optimize=True, duration=frame_duration, loop=0)
```

Sources: [make_gif.py:154-163]()

## Example Environments

The script includes commented-out configurations for multiple environments:

| Environment | Continuous? | Max Episode Length | Action STD |
|-------------|-------------|-------------------|------------|
| CartPole-v1 | No | 400 | N/A |
| LunarLander-v2 | No | 500 | N/A |
| BipedalWalker-v2 | Yes | 1500 | 0.1 |
| RoboschoolWalker2d-v1 | Yes | 1000 | 0.1 |
| RoboschoolHalfCheetah-v1 | Yes | 1000 | 0.1 |
| RoboschoolHopper-v1 | Yes | 1000 | 0.1 |

To use a different environment, uncomment the appropriate section and comment out the others.

Sources: [make_gif.py:183-211]()

## Tips for Effective Visualizations

1. **Match training parameters**: Ensure that `action_std` and other parameters match those used during training
2. **Adjust GIF parameters**: Modify `step` and `frame_duration` to balance smoothness versus file size
3. **Multiple episodes**: By default, only one episode is rendered; modify `total_test_episodes` if needed
4. **Prevent overwriting**: Change `gif_num` to avoid overwriting existing GIFs
5. **File size management**: Use `list_gif_size()` to monitor GIF sizes and adjust parameters accordingly

Sources: [make_gif.py:37](), [make_gif.py:133](), [make_gif.py:136-138]()

## Integration with Other Components

The agent visualization system connects with other components of the PPO-PyTorch implementation:

```mermaid
flowchart TD
    A["train.py"] --> B["PPO.py"] --> C["Trained Model\nSaved to PPO_preTrained/"]
    C --> D["make_gif.py"]
    D --> E["Visualizations\nin PPO_gifs/"]
    
    subgraph "Training Process"
        A
        B
        C
    end
    
    subgraph "Visualization Process"
        D
        E
    end
```

The visualization system relies on properly trained models from the training process. After visualization, the GIFs can be used for:
- Qualitative evaluation of agent performance
- Presentation and demonstration purposes
- Comparison between different training runs or hyperparameters

Sources: [make_gif.py:76-86]()

---

# Page: Google Colab Integration

# Google Colab Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO_colab.ipynb](PPO_colab.ipynb)

</details>



This page provides a comprehensive guide for running the PPO-PyTorch implementation in Google Colab. Google Colab offers a free cloud-based Jupyter notebook environment with GPU support, making it ideal for training and testing reinforcement learning models without requiring local computing resources.

## Purpose and Scope

This document covers:
- Setting up the PPO implementation in Google Colab
- Understanding the notebook structure
- Training agents in Colab
- Testing pre-trained agents
- Visualizing training results
- Generating GIFs of trained agents

For information about the core PPO implementation itself, see [Core PPO Implementation](#2).

## Setting Up the Environment

The `PPO_colab.ipynb` notebook is organized to make setup straightforward. The first step is to clone the repository and set up the required dependencies.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Copy Files to Working Directory"]
    B --> C["Install Dependencies"]
    C --> D["Setup Complete"]
    
    subgraph "Initial Setup"
        A
        B
        C
        D
    end
```

Sources: [PPO_colab.ipynb:14-109]()

### Cloning the Repository

The first section of the notebook handles cloning the repository from GitHub:

```python
!git clone https://github.com/nikhilbarhate99/PPO-PyTorch
```

After cloning, you can copy the files to your current working directory to make them more accessible:

```python
!cp -rv ./PPO-PyTorch/* ./
```

Optionally, you can delete the original cloned folder to save space:

```python
!rm -r ./PPO-PyTorch
!rm ./PPO_colab.ipynb
```

Sources: [PPO_colab.ipynb:21-107]()

### Installing Dependencies

The notebook includes commands to install the necessary Python packages:

```python
!pip install swig
# Uncomment the lines below as needed
# !pip install roboschool==1.0.7 gym==0.15.4
# !pip install box2d-py
# !pip install Box2D
# !pip install pybullet
# !pip install gym[box2d]
```

Depending on the environment you wish to use, you may need to uncomment and run specific installation commands.

Sources: [PPO_colab.ipynb:124-144]()

## Notebook Structure

The notebook is organized into five distinct parts, each handling a specific aspect of the PPO implementation.

```mermaid
graph TD
    A["Part I: Define Actor-Critic Network & PPO Algorithm"] --> B["Part II: Train PPO Algorithm"]
    B --> C["Part III: Test Trained Networks"]
    B --> D["Part IV: Plot Training Results"]
    C --> E["Part V: Generate GIFs"]

    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [PPO_colab.ipynb:152-164]()

### Part I: Defining the PPO Algorithm

This section contains the core implementation of the PPO algorithm and the actor-critic network. It imports necessary libraries and defines the following classes:

- `RolloutBuffer`: Stores transitions (states, actions, rewards, etc.) for updating the policy
- `ActorCritic`: Implements the neural network architecture for both actor and critic
- `PPO`: Implements the PPO algorithm with methods for training and inference

```mermaid
classDiagram
    class PPO {
        +buffer: RolloutBuffer
        +policy: ActorCritic
        +policy_old: ActorCritic
        +select_action(state)
        +update()
        +save(checkpoint_path)
        +load(checkpoint_path)
    }
    
    class ActorCritic {
        +actor: nn.Sequential
        +critic: nn.Sequential
        +act(state)
        +evaluate(state, action)
    }
    
    class RolloutBuffer {
        +states[]
        +actions[]
        +logprobs[]
        +rewards[]
        +state_values[]
        +is_terminals[]
        +clear()
    }
    
    PPO --> ActorCritic : contains
    PPO --> RolloutBuffer : contains
```

Sources: [PPO_colab.ipynb:204-512]()

### Part II: Training PPO Agents

This section allows you to train PPO agents on various reinforcement learning environments. It includes:

- Setting hyperparameters
- Creating and configuring the environment
- Setting up logging and checkpointing
- The training loop

The trained models are saved to the `PPO_preTrained/` directory, and logs are saved to `PPO_logs/`.

```mermaid
flowchart TD
    A["Initialize Environment & PPO Agent"] --> B["Start Training Loop"]
    B --> C["Collect Experience"]
    C --> D["Update Policy"]
    D --> E{"Training\nComplete?"}
    E -->|"No"| C
    E -->|"Yes"| F["Save Model"]
    
    subgraph "Training Process"
        B
        C
        D
        E
    end
```

Sources: [PPO_colab.ipynb:547-836]()

### Part III: Testing Trained Agents

This section allows you to load a pretrained model and test its performance:

- Load a pretrained model from `PPO_preTrained/`
- Run the agent for a specified number of episodes
- Calculate and display the average reward

Example usage:

```python
env_name = "CartPole-v1"
has_continuous_action_space = False
max_ep_len = 400
action_std = None

# Load model and test
ppo_agent.load(checkpoint_path)
```

Sources: [PPO_colab.ipynb:877-1017]()

### Part IV: Visualization

This section enables visualizing training progress by plotting reward curves:

- Load training logs from `PPO_logs/`
- Process and smooth the data
- Generate and save plots to `PPO_figs/`

```mermaid
flowchart LR
    A["Load Log Files"] --> B["Process & Smooth Data"]
    B --> C["Generate Plot"]
    C --> D["Save Plot to PPO_figs/"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [PPO_colab.ipynb:1052-1237]()

### Part V: Generating GIFs

This section allows you to create visual demonstrations of trained agents:

1. Set up virtual display for rendering in Colab
2. Load a pretrained model
3. Run the agent and save individual frames
4. Compile the frames into a GIF
5. Save the GIF to `PPO_gifs/`

```mermaid
flowchart TD
    A["Setup Virtual Display"] --> B["Load Pretrained Model"]
    B --> C["Run Agent & Capture Frames"]
    C --> D["Save Frames to PPO_gif_images/"]
    D --> E["Compile Frames into GIF"]
    E --> F["Save GIF to PPO_gifs/"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [PPO_colab.ipynb:1282-1617]()

## Data Flow Between Notebook Sections

The following diagram illustrates how data flows between different parts of the notebook:

```mermaid
flowchart TD
    A["Part I: Define Models"] --> B["Part II: Training"]
    B -->|"Trained Models"| C["PPO_preTrained/"]
    B -->|"Training Logs"| D["PPO_logs/"]
    C --> E["Part III: Testing"]
    D --> F["Part IV: Visualization"]
    F -->|"Plots"| G["PPO_figs/"]
    C --> H["Part V: GIF Generation"]
    H -->|"Frames"| I["PPO_gif_images/"]
    I --> H
    H -->|"GIFs"| J["PPO_gifs/"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

Sources: [PPO_colab.ipynb:14-1636]()

## Environment Support

The notebook supports various reinforcement learning environments. Here's a list of environments that are explicitly mentioned and supported:

| Environment | Action Space | Default Episode Length | Notes |
|-------------|-------------|------------------------|-------|
| CartPole-v1 | Discrete | 400 steps | Simple balancing task |
| LunarLander-v2 | Discrete | 300 steps | Requires Box2D |
| BipedalWalker-v2 | Continuous | 1500 steps | Requires Box2D |
| RoboschoolWalker2d-v1 | Continuous | 1000 steps | Requires Roboschool |

To use different environments, you'll need to adjust the hyperparameters and potentially install additional dependencies.

Sources: [PPO_colab.ipynb:566-587](), [PPO_colab.ipynb:913-935]()

## Tips and Best Practices

### Managing Colab Sessions

- Google Colab sessions expire after idle time or extended usage
- Save trained models to Google Drive to avoid losing progress
- Use smaller environments when learning to use the notebook

### Hyperparameter Tuning

When training new environments, consider adjusting these key hyperparameters:

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `max_training_timesteps` | Total training iterations | 1e5 - 1e7 |
| `lr_actor` | Actor learning rate | 1e-4 - 1e-3 |
| `lr_critic` | Critic learning rate | 1e-3 - 1e-2 |
| `gamma` | Discount factor | 0.95 - 0.99 |
| `K_epochs` | PPO update iterations | 10 - 80 |
| `eps_clip` | PPO clip parameter | 0.1 - 0.3 |
| `action_std` | Initial action std (continuous actions) | 0.1 - 0.6 |

Sources: [PPO_colab.ipynb:566-603](), [PPO_colab.ipynb:913-946]()

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce batch size or maximum training timesteps |
| Slow training | Enable GPU in Colab (Runtime > Change runtime type) |
| Environment not found | Ensure the environment package is installed correctly |
| Poor agent performance | Adjust hyperparameters, especially learning rates and update frequency |

## Conclusion

The PPO Colab integration provides a convenient way to train, test, and visualize reinforcement learning agents using the PPO algorithm without requiring local computing resources. By following the structured approach in the notebook, you can effectively work with various environments and create visual demonstrations of your trained agents.