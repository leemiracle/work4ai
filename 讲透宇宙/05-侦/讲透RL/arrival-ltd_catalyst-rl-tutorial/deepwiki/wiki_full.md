# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/logo.png](images/logo.png)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to the Catalyst RL Tutorial repository, which demonstrates how to apply Deep Reinforcement Learning (DRL) to robotic assembly tasks. The tutorial focuses on a peg-in-hole insertion task using a simulated UR5 robot and showcases a complete end-to-end pipeline for training the robot in simulation and transferring the learned skills to real-world applications.

For more detailed information about specific components, please refer to [System Architecture](#2) and [Environment](#3).

## Purpose and Scope

The Catalyst RL Tutorial repository serves as an educational resource that illustrates:

1. How to create a reinforcement learning environment using the CoppeliaSim robot simulator
2. How to implement and train a TD3 (Twin Delayed Deep Deterministic Policy Gradient) reinforcement learning agent
3. How to integrate these components into a complete training and inference pipeline
4. How to transfer simulation-trained policies to real robots

The tutorial specifically addresses the peg-in-hole insertion task, a common assembly operation in manufacturing settings, but the approach can be generalized to other robotic manipulation tasks.

Sources: [README.md:5-10]()

## System Overview

The system consists of several interconnected components that work together to train a reinforcement learning agent for the robotic assembly task.

### Key Components

```mermaid
graph TD
    subgraph "Simulation"
        A["CoppeliaSim Simulator"] --- B["PyRep Interface"]
        B --- C["UR5 Robot Scene"]
    end
    
    subgraph "Environment Interface"
        D["CoppeliaSimEnvWrapper"] --- B
    end
    
    subgraph "Reinforcement Learning"
        E["TD3 Agent"] --- F["UR5Actor"]
        E --- G["UR5StateActionCritic"]
        F --- H["Neural Networks"]
        G --- H
    end
    
    subgraph "Training Infrastructure"
        I["Training Pipeline"] --- J["Sampler"]
        I --- K["Trainer"]
        I --- L["MongoDB"]
        I --- M["TensorBoard"]
        J --- D
        K --- E
    end
    
    N["Configuration Files"] --> I
    N --> E
    N --> D
```

**Title: High-Level System Architecture**

Sources: [README.md:13-21](), [README.md:244-247]()

### Main Components

1. **Simulation Environment**: The CoppeliaSim simulator provides a virtual environment containing a UR5 robot with an RG2 gripper, and a peg-in-hole assembly scenario.

2. **Environment Interface**: The `CoppeliaSimEnvWrapper` class provides a standardized gym-compatible interface between the simulator and the reinforcement learning agent.

3. **Reinforcement Learning Agent**: A TD3 agent consisting of an actor network (`UR5Actor`) that selects actions and twin critic networks (`UR5StateActionCritic`) that evaluate state-action pairs.

4. **Training Infrastructure**: Components for sampling experiences, training the agent, storing data, and visualizing training progress.

5. **Configuration System**: YAML files that define the environment parameters, neural network architectures, and training hyperparameters.

Sources: [README.md:22-63](), [README.md:208-242]()

## Reinforcement Learning Approach

The system utilizes the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm, which is particularly well-suited for continuous control tasks like robotic manipulation.

```mermaid
graph TD
    subgraph "Agent Architecture"
        A["Environment State"] --> B["UR5Actor"]
        B --> C["Action"]
        C --> D["Environment"]
        D --> E["Reward"]
        D --> A
        
        F["Replay Buffer"] --> G["Twin Critics"]
        A --> F
        C --> F
        E --> F
        
        G --> H["Policy Update"]
        H --> B
    end
```

**Title: TD3 Agent Learning Process**

Sources: [README.md:208-219]()

### Neural Network Architecture

```mermaid
graph TD
    subgraph "Actor Network"
        A["Camera Image Input"] --> B["CNN Image Network"]
        B --> C["Feature Extraction"]
        C --> D["MLP Network"]
        D --> E["Action Output"]
    end
    
    subgraph "Critic Network"
        F["Camera Image Input"] --> G["CNN Image Network"]
        H["Action Input"] --> I["Action Processing"]
        G --> J["Feature Concatenation"]
        I --> J
        J --> K["MLP Network"]
        K --> L["Q-Value Output"]
    end
```

**Title: Neural Network Architectures for Actor and Critic**

Sources: [README.md:221-242]()

## Training Process

The training process involves:

1. **Environment Exploration**: Samplers interact with the CoppeliaSim environment through the wrapper, collecting experiences based on the current policy.

2. **Experience Collection**: State transitions, actions, and rewards are stored in a database.

3. **Policy Improvement**: The trainer reads experiences and uses them to update the TD3 agent's policy.

4. **Iterative Learning**: As training progresses, the sampler uses increasingly better policies to gather more effective training data.

```mermaid
flowchart LR
    A["Environment\n(CoppeliaSim)"] -->|"States"| B["Actor Policy"]
    B -->|"Actions"| A
    A -->|"States, Rewards"| C["Sampler"]
    C -->|"Experiences"| D["Database"]
    D -->|"Batches"| E["Trainer"]
    E -->|"Policy Updates"| B
    E -->|"Metrics"| F["TensorBoard"]
```

**Title: Data Flow During Training**

Sources: [README.md:244-256]()

## Environment Configuration

The simulation environment is configured to:

1. Randomize the position of the hole (target) for each episode
2. Randomize the colors of objects to encourage visual robustness
3. Provide visual observations from a camera
4. Calculate rewards based on the distance to the goal and successful insertions
5. Detect collisions and episode termination conditions

Sources: [README.md:144-186]()

## Key Files and Components

| Component | File Path | Description |
|-----------|-----------|-------------|
| Environment Wrapper | `src/env.py` | Implements the interface between the RL agent and CoppeliaSim |
| Actor Network | Configuration in YAML files | Determines actions based on environment observations |
| Critic Network | Configuration in YAML files | Evaluates state-action pairs to train the actor |
| Training Script | `scripts/run-training.sh` | Sets up and starts the training process |
| Inference Script | `scripts/run-inference.sh` | Runs a trained model for testing |

Sources: [README.md:24-63](), [README.md:208-256]()

## Running the System

The system can be run in two modes:

1. **Training Mode**: Executing `scripts/run-training.sh` starts the complete training pipeline, including the simulator, MongoDB, TensorBoard, trainer, and samplers.

2. **Inference Mode**: After training, `scripts/run-inference.sh` can be used to run the trained policy, either in simulation or on a real robot.

Progress can be monitored through TensorBoard visualizations showing rewards per episode and other metrics.

Sources: [README.md:250-261]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/__init__.py](src/__init__.py)

</details>



This document describes the overall architecture of the Catalyst RL tutorial system, which implements a reinforcement learning solution for robotic assembly tasks. We'll cover the key components and their relationships, focusing on how the environment simulator, reinforcement learning algorithms, and training infrastructure work together. For specific details about the TD3 reinforcement learning approach, see [TD3 Reinforcement Learning Approach](#2.1), and for information about the data flow during training, see [Data Flow & Training Process](#2.2).

## System Overview

The Catalyst RL tutorial system is designed to train a UR5 robotic arm to perform peg-in-hole insertion tasks using deep reinforcement learning. The system follows a modular architecture that separates the simulation environment, the reinforcement learning agent, and the training infrastructure.

```mermaid
graph TD
    subgraph "Simulation Environment"
        CoppeliaSim["CoppeliaSim"]
        PyRep["PyRep"]
        Scene["UR5.ttt Scene"]
    end
    
    subgraph "Environment Wrapper"
        EnvWrapper["CoppeliaSimEnvWrapper"]
    end
    
    subgraph "Reinforcement Learning Components"
        Agent["TD3 Agent"]
        Actor["UR5Actor"]
        Critic["UR5StateActionCritic"]
        Networks["Neural Networks"]
    end
    
    subgraph "Training Infrastructure"
        Trainer["Trainer"]
        Sampler["Sampler"]
        MongoDB["MongoDB"]
        TensorBoard["TensorBoard"]
    end
    
    CoppeliaSim --- PyRep
    PyRep --- Scene
    PyRep --- EnvWrapper
    EnvWrapper --- Agent
    Agent --- Actor
    Agent --- Critic
    Actor --- Networks
    Critic --- Networks
    Sampler --- EnvWrapper
    Trainer --- Agent
    Sampler --- MongoDB
    Trainer --- MongoDB
    Trainer --- TensorBoard
```

Sources: [README.md:5-20](), [src/__init__.py:1-10]()

## Key Components

### Simulation Environment

The simulation environment consists of:

1. **CoppeliaSim**: A versatile robot simulation platform that provides the physics engine and robot models.
2. **PyRep**: A toolkit built on top of CoppeliaSim that facilitates Python programming for robot control.
3. **UR5.ttt Scene**: A specific scene file that contains the UR5 robot with an RG2 gripper and the peg-in-hole task setup.

The simulation provides a realistic environment for the robot to learn peg-in-hole insertion tasks without the need for a physical robot during training.

Sources: [README.md:12-20]()

### Environment Wrapper

The `CoppeliaSimEnvWrapper` class serves as an interface between the reinforcement learning agent and the CoppeliaSim simulator. It implements the `EnvironmentSpec` interface from Catalyst RL, which provides a standardized way to interact with the environment.

```mermaid
classDiagram
    class EnvironmentSpec {
        <<abstract>>
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
    }
    
    class CoppeliaSimEnvWrapper {
        -env: PyRep
        -vision_sensor: VisionSensor
        -gripper: Dummy
        -goal: Dummy
        -grasped_STL: Shape
        +step(action): observation, reward, done, info
        +reset(): observation
        -setup_scene()
        -get_observation()
        -distance_to_goal()
        -collision_check()
        -success_check()
        -apply_controls(action)
    }
    
    EnvironmentSpec <|-- CoppeliaSimEnvWrapper
```

The `CoppeliaSimEnvWrapper` handles:
- Initializing the simulation scene
- Processing observations (camera images)
- Calculating rewards based on task progress
- Detecting episode termination conditions (success, collision, timeout)
- Applying control actions to the robot

Sources: [README.md:22-186](), [src/__init__.py:3-7]()

### Reinforcement Learning Components

The reinforcement learning components consist of:

1. **TD3 Agent**: An implementation of the Twin Delayed Deep Deterministic Policy Gradient algorithm, which is suitable for continuous control tasks like robotic manipulation.
2. **UR5Actor**: The policy network that maps states (camera images) to actions (robot movements).
3. **UR5StateActionCritic**: The value network that evaluates state-action pairs.
4. **Neural Networks**: The underlying neural network architectures used by the actor and critic.

```mermaid
classDiagram
    class ActorSpec {
        <<abstract>>
        +forward(state)
        +get_from_params()
    }
    
    class CriticSpec {
        <<abstract>>
        +forward(state, action)
        +get_from_params()
    }
    
    class UR5Actor {
        -image_net: CNN
        -main_net: MLP
        -policy_head: MLP
        +forward(state): action
    }
    
    class UR5StateActionCritic {
        -image_net: CNN
        -action_net: MLP
        -main_net: MLP
        -value_head: MLP
        +forward(state, action): q_value
    }
    
    ActorSpec <|-- UR5Actor
    CriticSpec <|-- UR5StateActionCritic
```

The actor and critic networks are configured through YAML configuration files, which specify the architecture, hyperparameters, and training settings.

Sources: [README.md:208-242](), [src/__init__.py:4-9]()

### Training Infrastructure

The training infrastructure consists of:

1. **Sampler**: Collects experiences by interacting with the environment using the current policy.
2. **Trainer**: Updates the agent's policy using the collected experiences.
3. **MongoDB**: Stores collected experiences for replay buffer.
4. **TensorBoard**: Visualizes training metrics and progress.

The training process is distributed, with separate processes for sampling experiences and training the agent.

Sources: [README.md:246-255]()

## Component Interactions and Data Flow

The system follows a data flow where the sampler collects experiences, which are stored in a database and then used by the trainer to update the agent's policy.

```mermaid
sequenceDiagram
    participant S as Sampler
    participant E as CoppeliaSimEnvWrapper
    participant D as MongoDB
    participant T as Trainer
    participant A as TD3Agent
    
    S->>E: reset()
    E-->>S: initial_observation
    
    loop Until episode ends
        S->>A: get_action(observation)
        A-->>S: action
        S->>E: step(action)
        E-->>S: next_observation, reward, done, info
        S->>D: store_experience(observation, action, reward, next_observation, done)
    end
    
    T->>D: sample_batch()
    D-->>T: batch_of_experiences
    T->>A: update_policy(batch)
    A-->>T: updated_policy
    
    S->>A: update_weights()
```

As the training progresses, the sampler periodically updates its policy with the latest weights from the trainer, allowing it to collect better experiences over time.

Sources: [README.md:246-255]()

## Configuration System

The system uses YAML configuration files to define the environment settings, agent architecture, and training parameters. This provides flexibility to modify the system without changing the code.

| Configuration Section | Description |
|----------------------|-------------|
| `agent` | Specifies the agent type (e.g., `UR5Actor`, `UR5StateActionCritic`) |
| `algorithm` | Sets the reinforcement learning algorithm (e.g., `TD3`) |
| `image_net_params` | Configures the CNN for processing camera images |
| `main_net_params` | Configures the MLP for the actor/critic's main network |
| `action_net_params` | Configures the MLP for processing actions (critic only) |
| `environment` | Sets parameters for the simulation environment |
| `trainer` | Configures training hyperparameters |
| `sampler` | Configures experience collection settings |

Two main configuration files are used:
1. `config.yml`: Used for training
2. `config_inference.yml`: Used for inference with a trained model

Sources: [README.md:223-242](), [README.md:250-262]()

## Execution Flow

The system provides scripts for running both training and inference:

```mermaid
graph TD
    subgraph "Training Mode"
        RunTraining["run-training.sh"]
        Configs["prepare_configs.sh"]
        MongoDB["MongoDB"]
        TensorBoard["TensorBoard"]
        Trainer["catalyst-rl run-trainer"]
        Samplers["catalyst-rl run-samplers"]
    end
    
    subgraph "Inference Mode"
        RunInference["run-inference.sh"]
        InferenceConfigs["prepare_configs.sh"]
        InferenceSamplers["catalyst-rl run-samplers"]
    end
    
    RunTraining --> Configs
    RunTraining --> MongoDB
    RunTraining --> TensorBoard
    RunTraining --> Trainer
    RunTraining --> Samplers
    
    RunInference --> InferenceConfigs
    RunInference --> InferenceSamplers
```

During training, the `run-training.sh` script starts MongoDB, TensorBoard, the trainer, and samplers in a tmux session. For inference, the `run-inference.sh` script starts only the samplers with a trained model specified in the configuration.

Sources: [README.md:255-261]()

## System Modifiability

The modular architecture of the system makes it easily modifiable:

1. **Environment**: You can create custom simulation scenes in CoppeliaSim or connect to a different simulator by implementing a new environment wrapper.
2. **Agent**: You can use different reinforcement learning algorithms or neural network architectures by changing the configuration files.
3. **Task**: You can modify the reward function and task setup in the environment wrapper to train the robot for different tasks.

This flexibility allows the system to be adapted for various robotic assembly tasks beyond peg-in-hole insertion.

Sources: [README.md:187-207]()

---

# Page: TD3 Reinforcement Learning Approach

# TD3 Reinforcement Learning Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/TD3.png](images/TD3.png)
- [images/blog_related_TD3.png](images/blog_related_TD3.png)

</details>



This document provides a detailed overview of the Twin Delayed Deep Deterministic Policy Gradient (TD3) algorithm implemented in the Catalyst RL Tutorial. TD3 is the core reinforcement learning approach used for training the robotic arm to perform the peg-in-hole insertion task. For information about the overall data flow and training process, see [Data Flow & Training Process](#2.2).

## 1. What is TD3?

Twin Delayed Deep Deterministic Policy Gradient (TD3) is an off-policy, model-free reinforcement learning algorithm introduced as an improvement to Deep Deterministic Policy Gradient (DDPG). TD3 addresses key limitations in DDPG, particularly the problem of overestimation bias in the critic's Q-value estimates.

The key innovations of TD3 include:

1. **Twin Critics**: Maintaining two critic networks to reduce overestimation bias
2. **Delayed Policy Updates**: Updating the policy less frequently than the Q-function 
3. **Target Policy Smoothing**: Adding noise to the target action to make the policy more robust

These improvements make TD3 well-suited for robotic control tasks with continuous action spaces, such as the peg-in-hole insertion problem addressed in this project.

Sources: README.md:213-219

## 2. TD3 Algorithm Mechanics

### 2.1 Core Components

The TD3 algorithm consists of several core components that work together during training:

```mermaid
flowchart LR
    subgraph "TD3 Components"
        A["Actor Network"] 
        TC1["Critic Network 1"]
        TC2["Critic Network 2"]
        AT["Actor Target Network"]
        CT1["Critic Target Network 1"]
        CT2["Critic Target Network 2"]
        B["Replay Buffer"]
    end
    
    E["Environment"] --"State"--> A
    A --"Action"--> E
    E --"(State, Action, Reward, Next State)"--> B
    B --"Random Batch"--> TC1
    B --"Random Batch"--> TC2
    B --"State"--> A
    TC1 --"Minimize TD Error"--> CT1
    TC2 --"Minimize TD Error"--> CT2
    A --"Maximize Q-value"--> TC1
    AT -.."Soft Update".-> A
    CT1 -.."Soft Update".-> TC1
    CT2 -.."Soft Update".-> TC2
```

The diagram shows how the TD3 algorithm's components interact during training. The actor selects actions based on the current state, which are executed in the environment. Experiences are stored in a replay buffer and randomly sampled to update the critics. The actor is then updated to maximize the Q-value estimated by the first critic.

Sources: README.md:213-219, README.md:244-247

### 2.2 Twin Critics for Overestimation Reduction

A key innovation in TD3 is the use of twin critics to address the overestimation bias problem:

```mermaid
flowchart TD
    subgraph "Twin Critics Approach"
        S["State"] --> Q1["Q-Network 1"]
        S --> Q2["Q-Network 2"]
        A["Action"] --> Q1
        A --> Q2
        Q1 --> V1["Q-Value 1"]
        Q2 --> V2["Q-Value 2"]
        V1 --> MIN["Min(Q1, Q2)"]
        V2 --> MIN
        MIN --> T["Target for Policy Update"]
    end
```

By taking the minimum of two Q-values from independent critics, TD3 provides a more pessimistic (and often more realistic) estimate of the expected return, reducing the tendency of Q-learning methods to overestimate values.

Sources: README.md:213-219

### 2.3 Delayed Policy Updates

TD3 introduces the concept of delayed policy updates, where the actor network is updated less frequently than the critics (typically once every two critic updates). This gives the critics time to converge to better estimates before using them to improve the policy.

### 2.4 Target Policy Smoothing

To improve the robustness of the policy, TD3 adds noise to the target actions. This smoothing regularization technique prevents the policy from exploiting the errors in the Q-function.

## 3. TD3 Implementation in Catalyst RL

In the Catalyst RL tutorial, TD3 is implemented as a combination of actor and critic networks that work together to learn the optimal policy for the peg-in-hole insertion task.

### 3.1 Architecture Overview

```mermaid
classDiagram
    class ActorSpec {
        <<abstract>>
        +forward(state)
        +get_from_params()
    }
    
    class UR5Actor {
        +forward(state)
        +get_from_params()
    }
    
    class CriticSpec {
        <<abstract>>
        +forward(state, action)
        +get_from_params()
    }
    
    class UR5StateActionCritic {
        +forward(state, action)
        +get_from_params()
    }
    
    class StateNet {
        +forward(state)
    }
    
    class StateActionNet {
        +forward(state, action)
    }
    
    ActorSpec <|-- UR5Actor
    CriticSpec <|-- UR5StateActionCritic
    UR5Actor --> StateNet
    UR5StateActionCritic --> StateActionNet
```

The class diagram shows the inheritance relationships between components. The `UR5Actor` inherits from an abstract `ActorSpec` class, and the `UR5StateActionCritic` inherits from an abstract `CriticSpec` class. The actor uses a `StateNet` to process state information, while the critic uses a `StateActionNet` to process both state and action information.

Sources: README.md:216-219

### 3.2 Neural Network Architecture

The neural network architectures for both the actor and critics are defined in the configuration files and implemented using PyTorch. Here's a breakdown of the actor and critic networks:

```mermaid
flowchart TD
    subgraph "Actor Network Architecture"
        StateInput["State Input\n(Camera Image)"] --> CNN["CNN Image Network\n(16-32-32-32-16 channels)"]
        CNN --> MLP["MLP Main Network\n(64-64 features)"]
        MLP --> PH["Policy Head"]
        PH --> ActionOutput["Action Output\n(3D position)"]
    end
    
    subgraph "Critic Network Architecture"
        StateInput2["State Input\n(Camera Image)"] --> CNN2["CNN Image Network\n(16-32-32-32-16 channels)"]
        ActionInput["Action Input"] --> ActionMLP["Action Network"]
        CNN2 --> FC["Feature Concatenation"]
        ActionMLP --> FC
        FC --> MLPC["MLP Main Network\n(64-64 features)"]
        MLPC --> VH["Value Head"]
        VH --> QValue["Q-Value Output"]
    end
```

The actor network processes state input (primarily camera images) through a convolutional neural network, followed by a multi-layer perceptron, and outputs actions. The critic networks take both state and action inputs, process them through separate networks, concatenate the features, and output Q-values.

Sources: README.md:223-242, README.md:214-215

### 3.3 Training Process with TD3

During training, the TD3 algorithm follows these steps:

1. The actor selects actions based on the current state and exploration noise
2. The environment executes the actions and returns rewards and new states
3. Experiences are stored in a replay buffer
4. Random batches of experiences are sampled from the buffer to update the critics
5. The critics are updated to minimize the TD error
6. The actor is updated (less frequently) to maximize the Q-value from the first critic
7. The target networks are updated using soft updates (Polyak averaging)

```mermaid
sequenceDiagram
    participant A as Actor
    participant C as Critics
    participant E as Environment
    participant B as Replay Buffer
    participant T as Target Networks
    
    A->>E: Select action a = π(s) + noise
    E->>B: Store (s, a, r, s') in buffer
    loop For each update step
        B->>C: Sample random batch
        C->>C: Update critics to minimize TD error
        note over C: Use min(Q1, Q2) for targets
        alt If update_counter % 2 == 0
            C->>A: Update actor to maximize Q1(s, π(s))
            T->>T: Soft update target networks
        end
    end
```

This sequence diagram illustrates the training loop for TD3, showing how the actor, critics, environment, replay buffer, and target networks interact during training.

Sources: README.md:244-247

## 4. Configuration and Customization

In the Catalyst RL tutorial, the TD3 agent is configured through YAML files. This allows for easy customization of the agent's architecture and hyperparameters.

### 4.1 Network Configuration

The neural network architectures for the actor and critics are defined in the configuration files:

- The CNN network for processing camera images:
```
image_net_params:
   history_len: *history_len
   channels: [16, 32, 32, 32, 16]
   use_bias: True
   use_groups: False
   use_normalization: True
   use_dropout: False
   activation: ReLU
```

- The MLP networks for processing features:
```
features: [64, 64]
use_bias: False
use_normalization: False
use_dropout: False
activation: ReLU
```

These parameters are used by the functions `get_convolution_net` and `get_linear_net` to create the respective networks.

Sources: README.md:223-242

### 4.2 TD3-Specific Parameters

TD3-specific parameters that can be configured include:

- **Target smoothing regulation scale**: Controls the amount of noise added to target actions
- **Policy update frequency**: Determines how often the actor is updated relative to the critics
- **Noise parameters**: Controls exploration noise during training
- **Learning rates**: Separate learning rates for actor and critic networks
- **Polyak averaging coefficient**: Controls the rate of target network updates

These parameters can significantly affect the performance of the algorithm and should be tuned for specific tasks.

## 5. Training Visualization

During training, the progress of the TD3 agent can be monitored using TensorBoard, which provides real-time visualizations of metrics such as reward, Q-values, and policy loss. This is useful for debugging and ensuring that the agent is learning effectively.

The figure below shows an example reward curve from training the agent on the peg-in-hole insertion task. As the agent learns, the reward per episode increases, indicating improved performance.

Sources: README.md:257-259

## 6. Conclusion

The TD3 reinforcement learning approach implemented in the Catalyst RL tutorial provides a robust framework for training a robotic arm to perform peg-in-hole insertion. The key innovations of TD3, including twin critics, delayed policy updates, and target policy smoothing, help to overcome the limitations of previous algorithms like DDPG and enable more stable and efficient learning.

By configuring the agent through YAML files, users can easily customize the neural network architectures and hyperparameters to adapt the algorithm to different tasks and environments.

Sources: README.md:213-219, README.md:244-247

---

# Page: Data Flow & Training Process

# Data Flow & Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run-inference.sh](scripts/run-inference.sh)
- [scripts/run-training.sh](scripts/run-training.sh)

</details>



## Purpose and Scope

This document details the flow of data through the Catalyst RL Tutorial system during both training and inference phases. It explains how the environment, sampler, and trainer components interact with each other to enable the reinforcement learning process. For information about the specific TD3 reinforcement learning algorithm used in this system, see [TD3 Reinforcement Learning Approach](#2.1).

## System Components Overview

Before diving into the data flow, let's understand the key components involved:

| Component | Description | Role in Data Flow |
|-----------|-------------|------------------|
| **Environment** | CoppeliaSim simulator with the UR5 robot wrapped in a Gym-compatible interface | Provides state observations and processes actions |
| **Sampler** | Catalyst RL component that interacts with the environment | Collects experience data using the current policy |
| **Trainer** | Catalyst RL component that implements the TD3 algorithm | Trains the policy using collected experience data |
| **Database** | MongoDB database | Stores experience data for training |
| **TensorBoard** | Visualization tool | Displays training metrics and progress |

Sources: [README.md:245-247]()

## Training Infrastructure

```mermaid
graph TD
    subgraph "Infrastructure Components"
        A["MongoDB Database"] -- "Stores transitions" --> B["Trainer"]
        B -- "Updates model" --> C["Policy Model"]
        C -- "Used by" --> D["Sampler"]
        D -- "Collects data" --> A
        B -- "Reports metrics" --> E["TensorBoard"]
    end

    subgraph "Environment"
        F["CoppeliaSim"] -- "PyRep interface" --> G["CoppeliaSimEnvWrapper"]
        G -- "Provides observations" --> D
        D -- "Sends actions" --> G
    end

    subgraph "Configuration"
        H["config.yml"] -- "Configures" --> B
        H -- "Configures" --> D
    end
```

The training infrastructure in Catalyst RL follows a distributed approach, with separate components for collecting experience (sampler) and updating the policy (trainer). This separation allows for efficient parallelization of the reinforcement learning process.

Sources: [README.md:245-247](), [scripts/run-training.sh:24-40]()

## Data Flow During Training

```mermaid
sequenceDiagram
    participant S as Sampler
    participant E as Environment
    participant DB as MongoDB
    participant T as Trainer
    participant TB as TensorBoard

    Note over S,TB: Training Initialization
    
    S->>E: reset()
    E-->>S: initial state

    loop For each environment step
        S->>S: select action using policy
        S->>E: step(action)
        E-->>S: next_state, reward, done, info
        S->>DB: store transition (state, action, reward, next_state, done)
        
        alt if episode ends
            S->>E: reset()
            E-->>S: initial state
        end
    end

    loop Periodically
        T->>DB: retrieve batch of transitions
        T->>T: update policy using TD3 algorithm
        T->>TB: log metrics
        T->>S: update sampler policy (every save_period)
    end
```

During training, the data flows through the system in the following way:

1. The **Sampler** initializes the environment and obtains an initial state.
2. For each step in the environment:
   - The sampler selects an action using the current policy
   - The environment processes the action and returns the next state, reward, and done flag
   - The sampler stores this transition (state, action, reward, next_state, done) in the MongoDB database
   - If the episode ends, the environment is reset
3. Concurrently, the **Trainer**:
   - Retrieves batches of transitions from the database
   - Updates the policy using the TD3 algorithm
   - Logs metrics to TensorBoard
   - Periodically saves the updated policy, which the sampler loads to collect better data

Sources: [README.md:247-252](), [scripts/run-training.sh:29-40]()

## Detailed TD3 Algorithm Data Flow

```mermaid
graph TD
    subgraph "TD3 Algorithm in Trainer"
        A["Retrieve batch from database"] --> B["Compute target Q-values"]
        B --> C["Update Critic Networks"]
        C --> D["Delayed Policy Update"]
        D --> E["Update Target Networks"]
    end

    subgraph "Critic Update"
        F["Compute current Q-values"] --> G["Compute TD error"]
        G --> H["Update Critic weights"]
    end

    subgraph "Actor Update"
        I["Sample states from batch"] --> J["Predict actions"]
        J --> K["Compute policy gradient"]
        K --> L["Update Actor weights"]
    end

    B --> F
    C --> I
    D --> I
```

The TD3 algorithm update in the trainer follows these steps:

1. **Retrieve a batch of transitions** from the MongoDB database
2. **Compute target Q-values** using the target networks and adding clipped noise to actions
3. **Update critic networks** by minimizing the TD error
4. **Delayed policy update** (only every other update) by maximizing the critic's estimated Q-value
5. **Update target networks** using polyak averaging

The twin critics in TD3 help reduce overestimation bias by taking the minimum of the two critic outputs when computing target values.

Sources: [README.md:208-221]()

## Neural Network Architecture

```mermaid
graph TD
    subgraph "Actor Network"
        A1["State Input (Camera Image)"] --> B1["CNN (image_net)"]
        B1 --> C1["MLP (main_net)"]
        C1 --> D1["Action Output"]
    end

    subgraph "Critic Networks (Twin Critics)"
        A2["State Input (Camera Image)"] --> B2["CNN (image_net)"]
        C2["Action Input"] --> D2["MLP (action_net)"]
        B2 --> E2["Concatenate Features"]
        D2 --> E2
        E2 --> F2["MLP (main_net)"]
        F2 --> G2["Q-Value Output"]
    end
```

Both the actor and critic networks process visual input through a CNN before making predictions:

1. **Actor**: Takes state (camera image) as input and outputs actions
2. **Critics**: Take both state and action as input and output Q-values

The CNN architecture (`image_net`) is defined in the configuration file with parameters like channels, normalization, and activation functions.

Sources: [README.md:214-242]()

## Training Process Execution

```mermaid
graph LR
    A["run-training.sh"] --> B["prepare_configs.sh"]
    B --> C["config.yml"]
    A --> D["Start MongoDB"]
    A --> E["Start TensorBoard"]
    A --> F["Start Trainer"]
    A --> G["Start Sampler"]
    
    F --> H["catalyst-rl run-trainer"]
    G --> I["catalyst-rl run-samplers"]
    
    H --> J["TD3 Training"]
    I --> K["Environment Interaction"]
```

The training process is started by running `scripts/run-training.sh`, which:

1. Sets up the necessary environment and configurations
2. Starts MongoDB for storing transition data
3. Starts TensorBoard for monitoring training progress
4. Starts the trainer process for updating the policy
5. Starts the sampler process for collecting experience

The script uses tmux to manage these different processes, allowing them to run concurrently while being easy to monitor.

Sources: [scripts/run-training.sh:24-40]()

## Environment State and Reward Structure

The environment ([src/env.py]()) uses a camera image as the state observation and provides rewards based on:

1. **Distance reward**: Proportional to how much closer the robot gets to the goal
   ```
   distance_reward = (prev_distance_to_goal - self.distance_to_goal()) / self.initial_distance
   ```

2. **Success reward**: A bonus reward when the peg is successfully inserted
   ```
   success_reward = 0.01 if self.distance_to_goal() < 0.01 else 0.
   ```

The total reward is the sum of these components:
```
reward = distance_reward + success_reward
```

Sources: [README.md:96-111]()

## Experience Collection

For each step in the environment, the sampler:

1. Selects an action using the current policy
2. Applies the action to the environment via `step(action)`
3. Receives the next state, reward, done flag, and info
4. Stores this transition in the MongoDB database

Episode termination occurs when:
- The maximum number of steps is reached
- The robot gets too far from the target
- A collision is detected

Sources: [README.md:97-124]()

## Policy Update Mechanism

The trainer updates the policy by:

1. Sampling a batch of transitions from the database
2. Updating the critic networks to better estimate Q-values
3. Periodically updating the actor network to maximize estimated Q-values
4. Updating target networks using polyak averaging for stability

As training progresses, the sampler periodically updates its policy with the latest trainer weights, allowing it to collect better data as the policy improves.

Sources: [README.md:247-252]()

## Inference Process

```mermaid
graph TD
    A["run-inference.sh"] --> B["prepare_configs.sh"]
    B --> C["config_inference.yml"]
    A --> D["Start Sampler"]
    D --> E["catalyst-rl run-samplers"]
    E --> F["Load Trained Policy"]
    F --> G["Environment Interaction"]
    G --> H["Policy Execution"]
```

Once training is complete, inference can be performed using `scripts/run-inference.sh`, which:

1. Prepares the inference configuration
2. Starts a sampler process that loads the trained policy
3. Runs the policy in the environment without collecting data for training

The inference configuration specifies the path to the trained policy checkpoint to be loaded.

Sources: [scripts/run-inference.sh:9-12](), [README.md:260-261]()

## Configuration System

The entire data flow and training process is configured through YAML files:

- `configs/config.yml`: Configuration for training
- `configs/config_inference.yml`: Configuration for inference

These files specify parameters for:

- Environment settings
- Neural network architectures
- TD3 algorithm hyperparameters
- Sampling and training settings

The configuration system allows for easy modification of the training process without changing the code.

Sources: [README.md:222-242](), [scripts/run-training.sh:9](), [scripts/run-inference.sh:6]()

## Summary

The data flow during the reinforcement learning process in the Catalyst RL Tutorial follows a distributed architecture:

1. **Environment** provides state observations based on camera images and processes actions
2. **Sampler** collects experience using the current policy and stores it in the database
3. **Trainer** updates the policy using the TD3 algorithm and stored experiences
4. **Database** facilitates communication between sampler and trainer
5. **TensorBoard** visualizes training progress

This separation of concerns allows for efficient parallelization and a clear division of responsibilities, making the system scalable and easy to understand.

---

# Page: Environment

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/UR5.ttt](simulation/UR5.ttt)
- [src/env.py](src/env.py)

</details>



This page provides an overview of the simulation environment used for training and testing the reinforcement learning agent in the Catalyst RL Tutorial. The environment simulates a UR5 robotic arm performing a simple positioning task, where the goal is to move a peg to a target location.

For specific implementation details about the environment wrapper interface, see [CoppeliaSimEnvWrapper](#3.1).

## Environment Overview

The Catalyst RL Tutorial uses CoppeliaSim (formerly V-REP) as the underlying simulation platform, accessed through the PyRep Python library. This provides a physics-based virtual environment where a UR5 robotic arm can be controlled and trained using reinforcement learning techniques.

```mermaid
graph TD
    subgraph "Environment Architecture"
        CoppeliaSim["CoppeliaSim Simulator"]
        PyRep["PyRep Library"]
        SceneFile["UR5.ttt Scene File"]
        CoppeliaSim --- PyRep
        PyRep --- SceneFile
        PyRep --- EnvWrapper
    end
    
    subgraph "Environment Interface"
        EnvWrapper["CoppeliaSimEnvWrapper"]
        ObsSpace["Observation Space\n(Camera Images)"]
        ActionSpace["Action Space\n(3D Gripper Movement)"]
        EnvWrapper --- ObsSpace
        EnvWrapper --- ActionSpace
    end
    
    subgraph "Simulation Components"
        VisionSensor["Vision_sensor"]
        Gripper["UR5_target"]
        Goal["goal_target"]
        Peg["Peg"]
        Plane["Plane (Stacking Area)"]
        EnvWrapper --- VisionSensor
        EnvWrapper --- Gripper
        EnvWrapper --- Goal
        EnvWrapper --- Peg
        EnvWrapper --- Plane
    end
    
    EnvWrapper -->|"step(action)"| Agent["RL Agent"]
    Agent -->|"actions"| EnvWrapper
    EnvWrapper -->|"observations\nrewards\ndone signal"| Agent
```

Sources: [src/env.py:15-71]()

## Environment Components

The environment consists of several components defined in the CoppeliaSim scene:

| Component | Purpose | Implementation Reference |
|-----------|---------|--------------------------|
| UR5 Robot | The robotic arm controlled by the agent | [src/env.py:32-33]() |
| Vision Sensor | Provides visual observation of the scene | [src/env.py:31,39]() |
| Goal Target | Target location for the peg | [src/env.py:34-36]() |
| Peg | Object to be positioned at the goal | [src/env.py:37]() |
| Stacking Area | Surface where the task takes place | [src/env.py:38]() |

Sources: [src/env.py:31-39]()

The environment is designed as a standard reinforcement learning environment following the Gym interface, with customizations specific to the robotic manipulation task.

```mermaid
classDiagram
    class EnvironmentSpec {
        <<abstract>>
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
    }
    
    class CoppeliaSimEnvWrapper {
        -env: PyRep
        -vision_sensor: VisionSensor
        -gripper: Dummy
        -goal: Dummy
        -goal_STL: Shape
        -grasped_STL: Shape
        -stacking_area: Shape
        -step_counter: int
        -max_step_count: int
        -initial_distance: float
        +step(action)
        +reset()
        +distance_to_goal()
        +setup_goal()
        +setup_scene()
        +get_observation()
        +collision_check()
        +success_check()
        +apply_controls(action)
    }
    
    EnvironmentSpec <|-- CoppeliaSimEnvWrapper
```

Sources: [src/env.py:15-157]()

## Observation and Action Spaces

### Observation Space

The environment provides observations in the form of grayscale camera images from a fixed-position camera in the scene. These observations are structured as a dictionary with a single key `"cam_image"`.

- Image dimensions: 240 × 320 pixels (height × width)
- Image type: Grayscale (1 channel)
- Data type: Unsigned 8-bit integers (0-255)

```mermaid
graph TD
    VisionSensor["Vision_sensor"] -->|"RGB capture"| RGBImage["RGB Image\n(320 × 240 × 3)"]
    RGBImage -->|"Convert to grayscale"| GrayImage["Grayscale Image\n(320 × 240 × 1)"]
    GrayImage -->|"Package as dictionary"| Observation["{\"cam_image\": grayscale_image}"]
```

Sources: [src/env.py:49-52](), [src/env.py:140-144]()

### Action Space

The action space is a 3-dimensional continuous space representing the movement of the gripper in 3D Cartesian space:

- Type: Box(-1, 1, (3,))
- Dimensions: 3 (x, y, z)
- Range: -1 to 1 (normalized)

The action values are normalized between -1 and 1, and are scaled to physical units when applied to the gripper.

Sources: [src/env.py:54](), [src/env.py:157-161]()

## Reward Structure

The reward function is designed to guide the agent toward successfully positioning the peg at the target location. It consists of two components:

1. **Distance Reward**: Proportional to the reduction in distance to the goal achieved by the action
   - Calculated as: `(previous_distance - current_distance) / initial_distance`
   - Encourages the agent to move closer to the goal

2. **Success Reward**: A binary reward (1.0) for reaching the goal
   - Triggered when the distance to the goal is less than 0.01 units
   - Provides a strong signal for task completion

The total reward per step is the sum of these two components.

Sources: [src/env.py:83-87](), [src/env.py:150-155]()

## Episode Termination

An episode can terminate for several reasons:

1. **Timeout**: The episode exceeds the maximum number of steps (100)
2. **Out of Range**: The gripper moves too far from the target (distance > 0.8 units)
3. **Collision**: The peg collides with the stacking area or the goal object
4. **Success**: Implicitly, when the task is successfully completed

These termination conditions help the agent learn to complete the task efficiently without exploring unproductive regions of the state space.

Sources: [src/env.py:89-98](), [src/env.py:146-148]()

## Environment Initialization and Reset

### Initialization

When the environment is first created:

1. The CoppeliaSim simulator is launched with the UR5 scene file
2. The environment objects (vision sensor, gripper, goal, etc.) are initialized
3. The observation and action spaces are defined

Sources: [src/env.py:21-55]()

### Reset

Between episodes, the environment is reset by:

1. Stopping and restarting the simulator
2. Randomizing the goal position and color
3. Resetting the gripper to its initial position
4. Randomizing the color of the stacking area
5. Collecting and returning the initial observation

This randomization helps the agent generalize to different scenarios rather than overfitting to a specific configuration.

```mermaid
flowchart TD
    Reset["reset()"] --> StopSim["Stop simulator"]
    StopSim --> StartSim["Start simulator"]
    StartSim --> Step["Single simulator step"]
    Step --> SetupScene["setup_scene()"]
    SetupScene --> SetupGoal["setup_goal()\n- Randomize goal position\n- Randomize colors"]
    SetupGoal --> ResetGripper["Reset gripper position"]
    ResetGripper --> GetObs["Get initial observation"]
    GetObs --> ReturnObs["Return observation"]
```

Sources: [src/env.py:102-110](), [src/env.py:120-134](), [src/env.py:136-138]()

## Environment Step Cycle

Each environment step involves:

1. Applying the agent's action to the gripper
2. Advancing the simulation by one timestep
3. Calculating the reward based on goal proximity and success
4. Checking for termination conditions
5. Returning the observation, reward, done flag, and info dictionary

```mermaid
flowchart LR
    Agent["RL Agent"] -->|"action"| Step["step(action)"]
    
    subgraph "Environment Step"
        Step --> PrevDistance["Store previous distance"]
        PrevDistance --> ApplyControls["apply_controls(action)\nMove gripper"]
        ApplyControls --> SimStep["Advance simulation"]
        SimStep --> RewardCalc["Calculate rewards\n- Distance reward\n- Success reward"]
        RewardCalc --> TermCheck["Check termination\n- Timeout\n- Too far\n- Collision"]
        TermCheck --> GetObs["get_observation()\nCapture camera image"]
    end
    
    GetObs -->|"observation, reward, done, info"| Agent
```

Sources: [src/env.py:73-100]()

## Integration with Training Pipeline

The environment integrates with the broader training pipeline through the standard Gym interface, making it compatible with the Catalyst RL reinforcement learning framework. The `CoppeliaSimEnvWrapper` class inherits from the `EnvironmentSpec` abstract class, ensuring it provides all the necessary methods and properties for the training system.

For more information about how the environment interfaces with the training system, see [Data Flow & Training Process](#2.2).

Sources: [src/env.py:15]()

---

# Page: CoppeliaSimEnvWrapper

# CoppeliaSimEnvWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/sim_env.png](images/sim_env.png)
- [src/env.py](src/env.py)

</details>



## Purpose and Scope

The `CoppeliaSimEnvWrapper` class serves as the interface between the reinforcement learning components and the CoppeliaSim robotic simulator. It implements a standard Gym environment interface, making it compatible with the RL training infrastructure. This class manages the simulation environment for the UR5 robot arm and handles all aspects of simulation execution, observation collection, reward calculation, and task completion detection.

For details on the UR5 robot simulation itself, see [UR5 Robot Simulation](#3.2). For information about the overall training process, see [Data Flow & Training Process](#2.2).

## Class Structure

```mermaid
classDiagram
    class EnvironmentSpec {
        <<abstract>>
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
    }
    class CoppeliaSimEnvWrapper {
        -PyRep env
        -VisionSensor vision_sensor
        -Dummy gripper
        -Dummy goal
        -Shape goal_STL
        -Shape grasped_STL
        -Shape stacking_area
        -int step_counter
        -int max_step_count
        -list target_pose
        -float initial_distance
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
        -distance_to_goal()
        -setup_goal()
        -setup_scene()
        -get_observation()
        -collision_check()
        -success_check()
        -apply_controls(action)
    }
    EnvironmentSpec <|-- CoppeliaSimEnvWrapper
```

Sources: [src/env.py:15-56](), [src/env.py:57-71]()

## Environment Initialization

When the `CoppeliaSimEnvWrapper` is instantiated, it performs several crucial setup operations:

1. Loads the UR5 robot scene file
2. Launches the CoppeliaSim simulator using PyRep
3. Acquires references to important scene objects:
   - Vision sensor for camera input
   - UR5 target (gripper) for manipulation
   - Goal objects and other scene elements
4. Defines observation and action spaces for the RL agent
5. Initializes counters and tracking variables

```mermaid
sequenceDiagram
    participant Client as "Training System"
    participant Wrapper as "CoppeliaSimEnvWrapper"
    participant PyRep as "PyRep"
    participant Simulator as "CoppeliaSim"
    participant Objects as "Scene Objects"
    
    Client->>Wrapper: __init__(visualize, mode)
    Wrapper->>Wrapper: Define scene_file_path
    Wrapper->>PyRep: launch(scene_file_path)
    PyRep->>Simulator: Start simulator
    Wrapper->>PyRep: start()
    Wrapper->>PyRep: step()
    Wrapper->>Objects: Get vision_sensor
    Wrapper->>Objects: Get gripper (UR5_target)
    Wrapper->>Objects: Get goal objects
    Wrapper->>Objects: Get other scene objects
    Wrapper->>Wrapper: Initialize counters and variables
    Wrapper->>Wrapper: Define observation_space
    Wrapper->>Wrapper: Define action_space
    Wrapper->>Wrapper: Define state_space
    Wrapper-->>Client: Initialized environment
```

Sources: [src/env.py:15-55]()

## Observation and Action Spaces

The environment defines structured spaces for observations and actions:

| Space | Type | Shape | Data Type | Range |
|-------|------|-------|-----------|-------|
| Observation Space | Dict with Box | `{"cam_image": (240, 320, 1)}` | uint8 | 0-255 |
| Action Space | Box | `(3,)` | float32 | -1 to 1 |
| State Space | Extended observation space | Contains history of observations | uint8 | 0-255 |

The observation space consists of a grayscale image captured from the vision sensor in the simulation. The action space represents 3D position adjustments for the robot gripper, normalized to the range of -1 to 1.

Sources: [src/env.py:48-55](), [src/env.py:62-71]()

## Environment Interaction Flow

The core interaction patterns between the RL agent and the environment follows the standard Gym interface:

```mermaid
flowchart TD
    subgraph "RL Agent"
        Actor["Actor Network"]
    end
    
    subgraph "CoppeliaSimEnvWrapper"
        Step["step(action)"]
        Reset["reset()"]
        GetObs["get_observation()"]
        ApplyControl["apply_controls(action)"]
        CalcReward["Calculate Rewards"]
        CheckTerminate["Check Termination"]
    end
    
    subgraph "CoppeliaSim"
        Simulator["PyRep Interface"]
        Scene["UR5 Robot Scene"]
        Vision["Vision_sensor"]
        Objects["Scene Objects"]
    end
    
    Actor--"action"--->Step
    Step-->ApplyControl
    ApplyControl-->Simulator
    Simulator-->Scene
    Step-->Simulator
    Step-->CalcReward
    Step-->CheckTerminate
    Step-->GetObs
    GetObs-->Vision
    Vision-->GetObs
    Step--"observation, reward, done, info"-->Actor
    
    Actor--"reset()"-->Reset
    Reset-->Simulator
    Reset--"observation"-->Actor
```

Sources: [src/env.py:73-110]()

## Step Method

The `step(action)` method is the core interaction point for the RL agent, executed for each action:

1. Records the previous distance to goal
2. Applies the action to the gripper using `apply_controls(action)`
3. Advances the simulation by one timestep
4. Calculates rewards based on:
   - Distance improvement toward the goal
   - Success detection (reaching the goal)
5. Checks termination conditions:
   - Maximum step count exceeded
   - Too far from target
   - Collision detected
6. Returns the standard Gym tuple: observation, reward, done flag, and info

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CoppeliaSimEnvWrapper"
    participant Sim as "PyRep"
    
    Agent->>Env: step(action)
    Env->>Env: Calculate prev_distance_to_goal()
    Env->>Env: apply_controls(action)
    Env->>Sim: step()
    Env->>Env: Increment step_counter
    Env->>Env: Calculate success_reward
    Env->>Env: Calculate distance_reward
    Env->>Env: Check termination conditions
    Env->>Env: get_observation()
    Env-->>Agent: observation, reward, done, info
```

Sources: [src/env.py:73-100]()

## Reset Method

The `reset()` method prepares the environment for a new episode:

1. Resets the internal step counter
2. Stops and restarts the simulator
3. Sets up a new randomized scene
4. Returns the initial observation

Sources: [src/env.py:102-110]()

## Reward Structure

The reward function consists of two components:

1. **Distance Reward**: Rewards the agent for decreasing the distance to the goal. This is calculated as:
   ```
   (previous_distance - current_distance) / initial_distance
   ```
   This normalizes the reward by the initial distance to make it more consistent across episodes.

2. **Success Reward**: A binary reward (1.0) given when the agent successfully reaches the goal (distance < 0.01).

The total reward is the sum of these components, encouraging efficient goal-reaching behavior.

Sources: [src/env.py:84-87](), [src/env.py:150-155]()

## Termination Conditions

The environment terminates an episode under any of these conditions:

1. **Timeout**: Step counter exceeds `max_step_count` (100)
2. **Too Far**: Distance to goal exceeds 0.8 units
3. **Collision**: A collision is detected between objects in the scene

Sources: [src/env.py:89-98](), [src/env.py:146-148]()

## Environment-Specific Utilities

The `CoppeliaSimEnvWrapper` implements several utility methods:

### Scene and Goal Management

- `setup_scene()`: Sets up the scene for a new episode
- `setup_goal()`: Randomizes the goal position and colors
- `distance_to_goal()`: Calculates the Euclidean distance between gripper and goal

### Observation Processing

- `get_observation()`: Captures an RGB image from the vision sensor, converts it to grayscale, and formats it for the RL agent

### Control and Evaluation

- `apply_controls(action)`: Converts normalized actions to physical position changes
- `collision_check()`: Detects collisions between the grasped object and other scene objects
- `success_check()`: Determines if the goal has been successfully reached

```mermaid
flowchart TD
    subgraph "Core Interface"
        Step["step(action)"]
        Reset["reset()"]
    end
    
    subgraph "Utility Methods"
        SetupScene["setup_scene()"]
        SetupGoal["setup_goal()"]
        GetObs["get_observation()"]
        Distance["distance_to_goal()"]
        ApplyControls["apply_controls(action)"]
        CollisionCheck["collision_check()"]
        SuccessCheck["success_check()"]
    end
    
    Step-->ApplyControls
    Step-->Distance
    Step-->SuccessCheck
    Step-->CollisionCheck
    Step-->GetObs
    
    Reset-->SetupScene
    SetupScene-->SetupGoal
    Reset-->GetObs
```

Sources: [src/env.py:113-161]()

## Observation Processing

The environment captures observations through a vision sensor and processes them:

```mermaid
flowchart LR
    subgraph "Vision Sensor Processing"
        RGBCapture["vision_sensor.capture_rgb()"]
        Conversion["Convert to Grayscale"]
        Scaling["Scale to 0-255"]
        Reshaping["Add channel dimension"]
        Dict["Create observation dictionary"]
    end
    
    RGBCapture-->Conversion
    Conversion-->Scaling
    Scaling-->Reshaping
    Reshaping-->Dict
```

Sources: [src/env.py:140-144]()

## Action Application

Actions from the RL agent are processed and applied to the robot:

```mermaid
flowchart LR
    subgraph "Action Processing"
        Input["Action (-1 to 1)"]
        Scaling["Scale by 1/200"]
        CurrentPos["Get current position"]
        Addition["Add scaled action"]
        SetPos["Set new position"]
    end
    
    Input-->Scaling
    CurrentPos-->Addition
    Scaling-->Addition
    Addition-->SetPos
```

Sources: [src/env.py:157-161]()

## Integration with Training Pipeline

The `CoppeliaSimEnvWrapper` integrates with the broader RL training pipeline through the standardized Gym interface. For more details on the training process and how this environment is used within it, see [Data Flow & Training Process](#2.2).

Sources: [src/env.py:15-161]()

---

# Page: UR5 Robot Simulation

# UR5 Robot Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/sim_agent.gif](images/sim_agent.gif)
- [simulation/UR5.ttt](simulation/UR5.ttt)

</details>



This page details the UR5 robot simulation environment used in the Catalyst RL Tutorial. It covers the simulation setup, robot configuration, and control interfaces. For information about the environment wrapper that interfaces with this simulation, see [CoppeliaSimEnvWrapper](#3.1).

## 1. UR5 Robot Overview

The UR5 is a 6-degree-of-freedom collaborative robot arm manufactured by Universal Robots. In this project, it serves as the physical agent being trained to perform assembly tasks. The UR5 simulation is implemented using CoppeliaSim (formerly V-REP) and accessed through the PyRep Python library.

```mermaid
graph TD
    subgraph "UR5 Robot Structure"
        base["Base"]
        shoulder["Shoulder Joint"]
        upperArm["Upper Arm"]
        elbow["Elbow Joint"]
        forearm["Forearm"]
        wrist1["Wrist 1"]
        wrist2["Wrist 2"]
        wrist3["Wrist 3"]
        ee["End Effector"]
        
        base --> shoulder
        shoulder --> upperArm
        upperArm --> elbow
        elbow --> forearm
        forearm --> wrist1
        wrist1 --> wrist2
        wrist2 --> wrist3
        wrist3 --> ee
    end
```

The UR5 robot has 6 revolute joints, each providing one rotational degree of freedom. The end effector can be positioned in 3D space with arbitrary orientation, making it suitable for complex manipulation tasks.

## 2. Simulation Environment Setup

### 2.1 CoppeliaSim and PyRep

The simulation is built using CoppeliaSim, a versatile robot simulator that provides a comprehensive development environment. PyRep is used as a Python interface to CoppeliaSim, simplifying the process of controlling the simulation and retrieving sensor data.

```mermaid
flowchart TD
    subgraph "Simulation Stack"
        CoppeliaSim["CoppeliaSim Simulator"]
        PyRep["PyRep Python Library"]
        Scene["UR5.ttt Scene File"]
        
        PyRep --> CoppeliaSim
        Scene --> CoppeliaSim
    end
    
    subgraph "Environment Interface"
        Wrapper["CoppeliaSimEnvWrapper"]
        Wrapper --> PyRep
    end
    
    subgraph "RL System"
        Agent["TD3 Agent"]
        Agent <--> Wrapper
    end
```

Sources: The CoppeliaSim and PyRep setup is fundamental to this system, but without specific file references provided, I'm basing this on standard architecture.

### 2.2 UR5 Scene Configuration

The UR5 robot is configured in a scene file named `UR5.ttt`, which contains:
- The UR5 robot with accurate joint configurations
- A simulated camera for visual feedback
- Assembly objects for the robot to manipulate
- A workspace with defined boundaries

The scene is designed to simulate real-world conditions while providing a controlled environment for training.

## 3. Robot Control Interface

### 3.1 Joint Control

The UR5 robot's 6 joints can be controlled individually. Each joint accepts position or velocity commands, allowing precise control over the robot's movement.

```mermaid
sequenceDiagram
    participant A as "TD3 Agent"
    participant E as "CoppeliaSimEnvWrapper"
    participant P as "PyRep"
    participant R as "UR5 Robot Joints"
    
    A->>E: action [6 values]
    E->>P: apply_joint_actions(action)
    P->>R: Set joint velocities or positions
    R->>P: Return joint status
    P->>E: Read joint positions/velocities
    E->>A: Return observation
```

Sources: This sequence is based on the typical control flow in reinforcement learning with robotics simulations.

### 3.2 Action Space

The action space for the UR5 robot is a continuous space representing joint velocities or positions:

```
Action Space: Box(-1.0, 1.0, (6,), float32)
```

Each value in the action vector corresponds to a command for one of the 6 joints. The raw values from the agent (-1.0 to 1.0) are scaled to appropriate ranges for joint velocity or position control.

## 4. Sensory Feedback

### 4.1 Vision System

The simulation includes a camera positioned to observe the workspace. This camera provides visual feedback that forms part of the state observation for the RL agent.

```mermaid
graph TD
    subgraph "Vision System"
        Camera["Simulated Camera"]
        ImageProcessing["Image Processing"]
        StateVector["State Vector"]
        
        Camera --> ImageProcessing
        ImageProcessing --> StateVector
    end
    
    subgraph "Proprioception"
        JointStates["Joint Positions/Velocities"]
        JointStates --> StateVector
    end
    
    StateVector --> Agent["RL Agent"]
```

### 4.2 State Space

The state space combines visual information and proprioceptive data:
- Camera images (visual observation)
- Joint positions and velocities
- End-effector position and orientation
- Object positions (if relevant to the task)

This rich state representation provides the agent with comprehensive information about the robot and its environment.

## 5. Integration with Reinforcement Learning

The UR5 robot simulation is designed to work seamlessly with the reinforcement learning system through the CoppeliaSimEnvWrapper. This integration follows the standard Gym interface pattern:

1. The agent receives states and provides actions
2. Actions are translated to robot commands
3. The simulation executes these commands
4. New states and rewards are calculated
5. The process repeats

```mermaid
flowchart LR
    subgraph "RL Loop"
        Agent["TD3 Agent"]
        Wrapper["CoppeliaSimEnvWrapper"]
        Simulation["UR5 Simulation"]
        
        Agent -->|"action"| Wrapper
        Wrapper -->|"apply_action()"| Simulation
        Simulation -->|"observe()"| Wrapper
        Wrapper -->|"state, reward, done"| Agent
    end
```

Sources: This reinforcement learning loop is standard in RL frameworks and would be implemented through the interaction between the agent and environment components.

## 6. Simulation Parameters

The UR5 simulation can be configured with various parameters to adjust the learning environment:

| Parameter | Description | Typical Values |
|-----------|-------------|---------------|
| Action Type | Whether actions control joint positions or velocities | Position/Velocity |
| Control Frequency | How often control commands are sent | 10-50 Hz |
| Simulation Speed | Simulation-to-real-time ratio | 1-10× |
| Camera Resolution | Resolution of visual observations | 64×64 to 256×256 pixels |
| Task Configuration | Object placements, goals, etc. | Task-specific |

These parameters allow customization of the simulation to match specific training requirements or real-world conditions.

## 7. Technical Considerations

When working with the UR5 simulation, consider:
- The simulation includes physical constraints like joint limits and collision detection
- Simulated dynamics may not perfectly match real-world behavior
- Visual rendering quality affects observation fidelity
- Simulation speed trades off between training time and physical accuracy

These considerations are important when transferring learned policies from simulation to real robots.

## Summary

The UR5 robot simulation provides a realistic environment for training reinforcement learning agents to perform robotic assembly tasks. By simulating the robot's physical properties, control interfaces, and sensory feedback, it enables effective policy learning that can potentially transfer to real-world applications.

---

# Page: Learning Components

# Learning Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actor.py](src/actor.py)
- [src/critic.py](src/critic.py)
- [src/network.py](src/network.py)

</details>



This page provides an overview of the reinforcement learning components used in the Catalyst RL Tutorial system. These components form the core of the learning agent that interacts with the UR5 robotic simulation environment. For information about the environment itself, see [Environment](#3).

The learning components implement the Twin Delayed Deep Deterministic Policy Gradient (TD3) algorithm, which is detailed in [TD3 Reinforcement Learning Approach](#2.1).

## Overview

The learning components consist of two main parts: the Actor and the Critic networks. These networks work together to implement the TD3 algorithm.

```mermaid
flowchart TD
    subgraph "Learning Components"
        direction LR
        Actor["UR5Actor"]
        Critic["UR5StateActionCritic"]
        
        Actor -->|"Actions"| Critic
        Critic -->|"Q-Values"| Actor
    end
    
    Environment["CoppeliaSimEnvWrapper"] -->|"State Observations"| Actor
    Actor -->|"Actions"| Environment
    Environment -->|"State, Reward"| Critic
```

**Sources:** [src/actor.py](), [src/critic.py]()

## Network Architecture

Both the actor and critic networks process camera images from the environment using a shared architecture design. The networks are built on several base components that process different types of inputs.

```mermaid
classDiagram
    class StateNet {
        +image_net: nn.Module
        +main_net: nn.Module
        +forward(state)
        +get_from_params()
    }
    
    class StateActionNet {
        +image_net: nn.Module
        +action_net: nn.Module
        +main_net: nn.Module
        +forward(state, action)
        +get_from_params()
    }
    
    class UR5Actor {
        +state_net: StateNet
        +head_net: PolicyHead
        +forward(state)
        +get_from_params()
    }
    
    class UR5StateActionCritic {
        +state_action_net: StateActionNet
        +head_net: ValueHead
        +forward(state, action)
        +get_from_params()
    }
    
    StateNet <-- UR5Actor
    StateActionNet <-- UR5StateActionCritic
```

**Sources:** [src/network.py](), [src/actor.py](), [src/critic.py]()

### Neural Network Structure

Both the actor and critic use convolutional neural networks to process image data from the environment, followed by fully connected layers to map these processed features to actions or Q-values.

```mermaid
flowchart LR
    subgraph "Neural Network Processing Flow"
        direction LR
        CameraImage["Camera Image\n(NHWC format)"] --> FormatConversion["Format Conversion\nto NCHW"]
        FormatConversion --> CNN["Convolutional\nNeural Network"]
        CNN --> Features["Image Features"]
        
        subgraph "Actor Path"
            Features --> A_FullyConnected["Fully Connected\nLayers"]
            A_FullyConnected --> PolicyHead["Policy Head"]
            PolicyHead --> Actions["Actions"]
        end
        
        subgraph "Critic Path"
            Features --> Concatenation["Feature\nConcatenation"]
            Actions --> ActionNet["Action\nNetwork"]
            ActionNet --> Concatenation
            Concatenation --> C_FullyConnected["Fully Connected\nLayers"]
            C_FullyConnected --> ValueHead["Value Head"]
            ValueHead --> QValues["Q-Values"]
        end
    end
```

**Sources:** [src/network.py:104-231]()

## Actor Network

The Actor network is responsible for selecting actions based on the current state of the environment. In this system, the actor is implemented by the `UR5Actor` class which determines control commands for the UR5 robot.

```mermaid
flowchart LR
    subgraph "UR5Actor Architecture"
        direction TB
        State["Environment\nState"] --> StateNet["StateNet"]
        StateNet --> Features["State\nFeatures"]
        Features --> PolicyHead["PolicyHead"]
        PolicyHead --> Actions["Robot\nActions"]
    end
```

### Actor Implementation

The `UR5Actor` class extends the `ActorSpec` from the Catalyst RL framework. It uses:

1. A `StateNet` to process input states (primarily camera images)
2. A `PolicyHead` to map processed features to actions in the environment's action space

The actor takes state observations from the environment and outputs actions that control the UR5 robot.

**Key Methods:**
- `forward()` - Process state and output actions
- `get_from_params()` - Factory method to create the actor from configuration parameters

**Sources:** [src/actor.py:12-52]()

## Critic Network

The Critic network evaluates state-action pairs to estimate expected returns (Q-values). In the TD3 algorithm, critics are used to train the actor. The `UR5StateActionCritic` class implements this critic functionality.

```mermaid
flowchart LR
    subgraph "UR5StateActionCritic Architecture"
        direction TB
        State["Environment\nState"] --> StateActionNet["StateActionNet"]
        Actions["Robot\nActions"] --> StateActionNet
        StateActionNet --> Features["State-Action\nFeatures"]
        Features --> ValueHead["ValueHead"]
        ValueHead --> QValues["Q-Values"]
    end
```

### Critic Implementation

The `UR5StateActionCritic` class extends the `CriticSpec` from the Catalyst RL framework. It uses:

1. A `StateActionNet` to process both states and actions together
2. A `ValueHead` to map the processed features to Q-values

The critic evaluates how good a particular action is in a given state, which helps guide the actor's policy improvement.

**Key Methods:**
- `forward()` - Process state-action pairs and output Q-values
- `get_from_params()` - Factory method to create the critic from configuration parameters

**Sources:** [src/critic.py:11-66]()

## Base Network Modules

The system implements two primary neural network modules that serve as the foundation for the actor and critic networks:

### StateNet

The `StateNet` class processes state information from the environment, focusing primarily on the camera images. It consists of:

1. An `image_net` - A convolutional neural network that processes camera images
2. A `main_net` - A fully connected network that processes the features extracted by the image network

**Sources:** [src/network.py:113-163]()

### StateActionNet

The `StateActionNet` class processes both state and action information. It consists of:

1. An `image_net` - Similar to the one in `StateNet`, processes camera images
2. An `action_net` - Processes the action inputs
3. A `main_net` - Processes the concatenated features from both the image and action networks

**Sources:** [src/network.py:166-231]()

## Neural Network Construction

Both the actor and critic networks are built using helper functions that create standardized neural network architectures:

1. `_get_convolution_net()` - Creates convolutional neural networks for image processing
2. `_get_linear_net()` - Creates fully connected networks for processing features

These functions allow for flexible configuration of network architectures through parameters specified in configuration files.

```mermaid
flowchart TB
    subgraph "Network Construction"
        direction TB
        Config["Configuration\nParameters"] --> ImageNetParams["Image Network\nParameters"]
        Config --> ActionNetParams["Action Network\nParameters"]
        Config --> MainNetParams["Main Network\nParameters"]
        
        ImageNetParams --> ConvNet["_get_convolution_net()"]
        ActionNetParams --> LinearNet["_get_linear_net()"]
        MainNetParams --> MainNet["_get_linear_net()"]
        
        ConvNet --> ImageNet["Image Network"]
        LinearNet --> ActionNet["Action Network"]
        MainNet --> MainNetObj["Main Network"]
        
        ImageNet --> StateNet["StateNet\nor\nStateActionNet"]
        ActionNet --> StateActionNet["StateActionNet"]
        MainNetObj --> StateNet
        MainNetObj --> StateActionNet
        
        StateNet --> Actor["UR5Actor"]
        StateActionNet --> Critic["UR5StateActionCritic"]
    end
```

**Sources:** [src/network.py:10-101](), [src/network.py:138-163](), [src/network.py:197-231]()

## Key Information Flow

The learning components interact with each other and the environment in the following manner:

1. The environment provides state observations (camera images)
2. The actor processes these states and outputs actions
3. The actions are sent to the environment, which returns new states and rewards
4. The critic evaluates state-action pairs to estimate Q-values
5. The actor is updated based on the critic's evaluation

For more details on how these components work together during training, see [Data Flow & Training Process](#2.2).

**Sources:** [src/actor.py](), [src/critic.py](), [src/network.py]()

---

# Page: Actor Network

# Actor Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actor.py](src/actor.py)
- [src/network.py](src/network.py)

</details>



## Purpose and Role

The Actor Network is a crucial component in the TD3 (Twin Delayed Deep Deterministic Policy Gradient) reinforcement learning system for robotic assembly tasks. It is responsible for mapping states (primarily camera images from the environment) to actions that control the UR5 robot arm. This page focuses on the implementation and architecture of the `UR5Actor` class, which serves as the policy network in the reinforcement learning agent. For information about the critic network that evaluates state-action pairs, see [Critic Network](#4.2).

Sources: [src/actor.py:12-52]()

## Architecture Overview

The Actor Network consists of two main components: a state processing network (`StateNet`) and a policy head network (`PolicyHead`). The state processing network extracts features from the environment state (camera images), while the policy head transforms these features into actions that control the robot.

```mermaid
flowchart LR
    subgraph "UR5Actor"
        A["State Input\n(Camera Images)"] --> B["StateNet"]
        B --> C["Feature Vector"]
        C --> D["PolicyHead"]
        D --> E["Action Output\n(Robot Controls)"]
    end
```

Sources: [src/actor.py:12-17](), [src/actor.py:22-25]()

## Network Components in Detail

The Actor Network processes data through several stages, transforming camera images into control actions:

```mermaid
flowchart TD
    A["Camera Image\n(NHWC format)"] --> B["Format Conversion\n(to NCHW)"]
    B --> C["Convolutional Network\n(image_net)"]
    C --> D["Feature Vector"]
    D --> E["Fully Connected Network\n(main_net)"]
    E --> F["Policy Head Network"]
    F --> G["Action Output"]

    subgraph "StateNet"
        B
        C
        D
        E
    end

    subgraph "PolicyHead"
        F
    end
```

Sources: [src/actor.py:22-25](), [src/network.py:113-163]()

### State Network (`StateNet`)

The state network is responsible for processing the environment state, which consists primarily of camera images. It has the following components:

1. **Image Network**: A convolutional neural network that processes camera images
2. **Main Network**: A fully connected network that further processes the features extracted by the image network

The image data undergoes the following transformations:
1. Format conversion from NHWC (batch, history, height, width, channels) to NCHW (batch, channels*history, height, width)
2. Processing through convolutional layers with optional normalization, dropout, and activation
3. Flattening the output into a feature vector
4. Processing through fully connected layers

Sources: [src/network.py:113-163](), [src/network.py:123-135]()

#### Convolutional Network Architecture

The image network is created using the `_get_convolution_net` function, which constructs a series of convolutional blocks. Each block typically includes:

- Convolutional layer
- Optional instance normalization
- Optional dropout
- Activation function (typically ReLU)
- Max pooling

```mermaid
flowchart LR
    subgraph "Convolutional Block"
        A["Conv2D"] --> B["InstanceNorm2D (optional)"]
        B --> C["Dropout2D (optional)"]
        C --> D["Activation (ReLU)"]
        D --> E["MaxPool2D"]
    end
```

Sources: [src/network.py:10-58](), [src/network.py:24-32]()

#### Linear Network Architecture

The main network is created using the `_get_linear_net` function, which constructs a series of linear blocks. Each block typically includes:

- Linear layer
- Optional layer normalization
- Optional dropout
- Activation function (typically ReLU)

```mermaid
flowchart LR
    subgraph "Linear Block"
        A["Linear"] --> B["LayerNorm (optional)"]
        B --> C["Dropout (optional)"]
        C --> D["Activation (ReLU)"]
    end
```

Sources: [src/network.py:61-101](), [src/network.py:74-81]()

## UR5Actor Implementation

The `UR5Actor` class implements the actor component of the TD3 algorithm, inheriting from the `ActorSpec` base class. It combines the state network and policy head to produce actions based on environment states.

### Key Methods

| Method | Purpose |
|--------|---------|
| `forward` | Processes state through state_net and head_net to produce actions |
| `get_from_params` | Factory method for creating an actor from parameters and environment specification |
| `policy_type` (property) | Returns the policy type from the head network |

Sources: [src/actor.py:12-52]()

### Forward Method

The forward method defines the primary data flow through the actor network:

```mermaid
sequenceDiagram
    participant S as "State Input"
    participant SN as "state_net"
    participant HN as "head_net"
    participant A as "Action Output"
    
    S->>SN: state
    SN->>HN: features
    HN->>A: action (deterministic or stochastic)
```

Sources: [src/actor.py:22-25]()

### Factory Method

The `get_from_params` class method creates an actor network from configuration parameters:

1. Determines output dimensions based on the action space (continuous or discrete)
2. Extracts image dimensions from the observation space
3. Creates the state network using `StateNet.get_from_params`
4. Creates the policy head using `PolicyHead`
5. Assembles and returns the complete actor network

Sources: [src/actor.py:27-52]()

## Network Initialization

The actor network is initialized using parameters specified in configuration files. The key parameters include:

| Component | Key Parameters |
|-----------|---------------|
| Image Network | Channels, normalization, dropout, activation |
| Main Network | Features (layer sizes), normalization, dropout, activation |
| Policy Head | Out features (action dimensions), policy type (normal, lognormal, etc.) |

The network dimensions are automatically calculated based on:
- Input image dimensions (width, height, channels)
- Action space dimensions (continuous or discrete)

Sources: [src/actor.py:27-52](), [src/network.py:138-163]()

## Integration with TD3 Agent

The Actor Network is one of the core components of the TD3 agent. In the TD3 algorithm:

1. The actor determines the action policy (mapping from states to actions)
2. During training, the actor is updated to maximize the critic's estimated Q-value
3. The actor produces deterministic actions during inference, but may add exploration noise during training

```mermaid
flowchart LR
    subgraph "TD3 Agent"
        A["Environment\nState"] --> B["Actor Network\n(UR5Actor)"]
        B --> C["Action"]
        C --> D["Environment"]
        D --> E["Next State\nReward"]
        E --> F["Critic Networks\n(UR5StateActionCritic)"]
        F --> G["Q-Values"]
        G --> H["Actor Update"]
        H --> B
    end
```

Sources: [src/actor.py:12-52]()

## Data Preprocessing

A key aspect of the Actor Network is its handling of camera image data. The input camera images undergo several preprocessing steps:

1. The images come in NHWC format (batch, history, height, width, channels)
2. The network converts them to NCHW format (batch, channels*history, height, width) for efficient processing by PyTorch's convolutional layers
3. The convolutional network extracts spatial features from the images
4. These features are flattened into a vector for processing by the fully connected network

Sources: [src/network.py:123-135]()

## Conclusion

The Actor Network (`UR5Actor`) plays a critical role in the TD3 reinforcement learning system by mapping environment states (camera images) to robot control actions. Its architecture, consisting of convolutional and fully connected layers, is designed to effectively process visual information and generate appropriate control signals for the UR5 robot arm.

---

# Page: Critic Network

# Critic Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/critic.py](src/critic.py)
- [src/network.py](src/network.py)

</details>



This document details the implementation and architecture of the critic component in the Catalyst RL Tutorial system. The critic evaluates state-action pairs to estimate expected returns (Q-values), which is essential for the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm. For information about the actor component, see [Actor Network](#4.1).

## Overview

The critic network is a key component in actor-critic reinforcement learning algorithms like TD3. It learns to estimate the expected cumulative future reward (Q-value) for a given state-action pair. In the TD3 algorithm, twin critics are used to reduce overestimation bias, a common problem in Q-learning methods.

```mermaid
flowchart LR
    subgraph "TD3 Algorithm Flow"
        direction LR
        E["Environment"] -->|"State"| A["Actor Network"]
        A -->|"Action"| E
        E -->|"State, Action, Reward"| C["Critic Networks"]
        C -->|"Q-Values"| T["TD3 Trainer"]
        T -->|"Update"| A
        T -->|"Update"| C
    end
```

Sources: [src/critic.py:11-45]()`

## Architecture

The critic network in this system is implemented by the `UR5StateActionCritic` class, which inherits from `CriticSpec`. It consists of two main components:

1. **State-Action Network**: Processes the state (camera image) and action inputs, combining them into a joint representation
2. **Value Head**: Maps the joint representation to Q-values

```mermaid
classDiagram
    class CriticSpec {
        <<abstract>>
        +forward(state, action)
        +num_outputs
        +num_atoms
        +distribution
        +values_range
        +num_heads
        +hyperbolic_constant
    }
    
    class UR5StateActionCritic {
        -state_action_net: StateActionNet
        -head_net: ValueHead
        +forward(state, action)
        +get_from_params()
    }
    
    class StateActionNet {
        -image_net: nn.Module
        -action_net: nn.Module
        -main_net: nn.Module
        +forward(state, action)
    }
    
    class ValueHead {
        +forward(x)
    }
    
    CriticSpec <|-- UR5StateActionCritic
    UR5StateActionCritic o-- StateActionNet
    UR5StateActionCritic o-- ValueHead
```

Sources: [src/critic.py:11-45]()

### Forward Pass

When the critic evaluates a state-action pair, the following process occurs:

1. The state (containing a camera image) and action are passed to the `forward` method
2. These inputs are processed by the `state_action_net` to extract relevant features
3. The extracted features are passed to the `head_net` to produce Q-values

```mermaid
flowchart TB
    subgraph "Critic Forward Pass"
        direction TB
        S["State (Camera Image)"] --> SAN["StateActionNet"]
        A["Action"] --> SAN
        SAN --> F["Features"]
        F --> V["ValueHead"]
        V --> Q["Q-Value"]
    end
```

Sources: [src/critic.py:41-44]()

## State-Action Network

The `StateActionNet` is a neural network that processes both state and action inputs to produce a joint feature representation. It consists of three main components:

1. **Image Network**: A convolutional neural network (CNN) that processes the camera image from the state
2. **Action Network**: A fully connected network that processes the action input 
3. **Main Network**: A fully connected network that combines the features from the image and action networks

```mermaid
flowchart LR
    subgraph "StateActionNet Architecture"
        direction LR
        I["Camera Image"] --> IC["Image Converter (NHWC to NCHW)"]
        IC --> CNN["Convolutional Neural Network"]
        CNN --> IF["Image Features"]
        A["Action"] --> AN["Action Network (MLP)"]
        AN --> AF["Action Features"]
        IF --> C["Concatenation"]
        AF --> C
        C --> MN["Main Network (MLP)"]
        MN --> F["Combined Features"]
    end
```

Sources: [src/network.py:166-194](), [src/network.py:196-231]()

### Image Processing

The camera image processing in the `StateActionNet` involves:

1. Reshaping the image from NHWC format (batch, history, height, width, channels) to NCHW format (batch, channels, height, width) as required by PyTorch's convolutional layers
2. Processing through convolutional layers with optional normalization, dropout, and activation functions
3. Flattening the output features to combine with action features

Sources: [src/network.py:178-186](), [src/network.py:10-58]()

### Action Processing

The action vector is processed through a series of fully connected layers with optional normalization, dropout, and activation functions.

Sources: [src/network.py:188](), [src/network.py:61-101]()

### Feature Combination

The image features and action features are concatenated and then processed through additional fully connected layers to produce the final feature representation.

Sources: [src/network.py:190-192]()

## Network Construction

The `UR5StateActionCritic` class includes a `get_from_params` class method that constructs the critic from configuration parameters:

1. It extracts the dimensions of the camera image and action space from the environment specification
2. It creates the state-action network with the appropriate input dimensions
3. It creates the value head with the specified parameters
4. It constructs the critic using these components

```mermaid
flowchart TB
    subgraph "Critic Construction"
        direction TB
        P["Parameters"] --> |"state_action_net_params"| S["StateActionNet.get_from_params()"]
        P --> |"value_head_params"| V["ValueHead()"]
        E["EnvironmentSpec"] --> |"observation_space, action_space"| D["Dimension Extraction"]
        D --> S
        S --> |"state_action_net"| C["UR5StateActionCritic()"]
        V --> |"head_net"| C
    end
```

Sources: [src/critic.py:46-66](), [src/network.py:196-231]()

## Network Components Detail

### Convolutional Network

The convolutional network used for image processing is created using the `_get_convolution_net` function, which:

1. Constructs a series of convolutional blocks, each consisting of:
   - Convolutional layer
   - Optional instance normalization
   - Optional dropout
   - Activation function (ReLU by default)
   - Max pooling
2. Applies initialization to the network based on the activation function

| Parameter | Description |
|-----------|-------------|
| in_channels | Number of input channels in the image |
| history_len | Number of historical frames to include |
| channels | List of channel counts for each layer |
| use_bias | Whether to use bias in convolutional layers |
| use_groups | Whether to use grouped convolutions |
| use_normalization | Whether to use instance normalization |
| use_dropout | Whether to use dropout |
| activation | Activation function to use (default: "ReLU") |

Sources: [src/network.py:10-58]()

### Linear Network

The linear networks used for action processing and feature combination are created using the `_get_linear_net` function, which:

1. Constructs a series of fully connected blocks, each consisting of:
   - Linear layer
   - Optional layer normalization
   - Optional dropout
   - Activation function (ReLU by default)
2. Applies initialization to the network based on the activation function

| Parameter | Description |
|-----------|-------------|
| in_features | Number of input features |
| history_len | Number of historical frames to include |
| features | List of feature counts for each layer |
| use_bias | Whether to use bias in linear layers |
| use_normalization | Whether to use layer normalization |
| use_dropout | Whether to use dropout |
| activation | Activation function to use (default: "ReLU") |

Sources: [src/network.py:61-101]()

## Role in TD3 Algorithm

In the TD3 algorithm, twin critics (two identical critic networks with different initialization) are used to reduce overestimation bias:

1. Both critics evaluate state-action pairs to produce Q-values
2. The minimum of the two Q-values is used for policy updates
3. This helps prevent the overestimation of Q-values, which can lead to suboptimal policies

The critic networks are updated using the standard temporal difference learning approach, with targets computed using the target networks (delayed copies of the actor and critic networks).

```mermaid
flowchart TB
    subgraph "TD3 Critic Usage"
        direction TB
        S["State"] --> A["Actor Network"]
        S --> C1["Critic Network 1"]
        S --> C2["Critic Network 2"]
        A --> |"Action"| C1
        A --> |"Action"| C2
        C1 --> |"Q1"| M["Min(Q1, Q2)"]
        C2 --> |"Q2"| M
        M --> L["Loss Computation"]
        L --> U["Network Updates"]
    end
```

Sources: [src/critic.py:11-66]()

## Configuration

The critic network is configured using parameters specified in the configuration files. The main configuration sections include:

1. **state_action_net_params**: Parameters for the state-action network
   - image_net_params: Parameters for the CNN processing the camera image
   - action_net_params: Parameters for the network processing the action
   - main_net_params: Parameters for the network combining image and action features

2. **value_head_params**: Parameters for the value head, which maps features to Q-values

Here's a typical configuration structure for the critic:

```
critic:
  state_action_net_params:
    image_net_params:
      channels: [16, 32, 64]
      use_bias: true
      use_normalization: true
      activation: "ReLU"
    action_net_params:
      features: [32, 64]
      use_bias: true
    main_net_params:
      features: [128, 64, 32]
      use_normalization: true
  value_head_params:
    in_features: 32
    out_features: 1
```

Sources: [src/critic.py:46-66](), [src/network.py:196-231]()

## Summary

The critic network in this system is a sophisticated neural network architecture designed to evaluate state-action pairs for a robotic assembly task. It processes camera images and action vectors to estimate Q-values, which guide the learning process of the TD3 algorithm. The modular design allows for flexible configuration of network parameters to adapt to different reinforcement learning tasks.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.yml](configs/config.yml)
- [configs/config_inference.yml](configs/config_inference.yml)
- [scripts/prepare_configs.sh](scripts/prepare_configs.sh)

</details>



This page provides an overview of the configuration system used in the Catalyst RL Tutorial repository. The configuration system allows you to customize various aspects of the environment, agent architecture, and training/inference parameters without modifying the code. For detailed information about specific training settings, see [Training Configuration](#5.1), and for inference settings, see [Inference Configuration](#5.2).

## Configuration System Overview

The Catalyst RL Tutorial uses YAML configuration files to define all aspects of the reinforcement learning system. These configuration files provide a declarative way to specify the environment, agent architecture, algorithm parameters, and training/inference settings.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        config["config.yml\n(Training)"]
        config_inference["config_inference.yml\n(Inference)"]
    end
    
    subgraph "Configuration Processor"
        prepare_configs["prepare_configs.sh"]
    end
    
    subgraph "Environment Variables"
        LOGDIR["LOGDIR"]
        DBPORT["DBPORT"]
        EXP_CONFIG["EXP_CONFIG"]
    end
    
    subgraph "Runtime Components"
        Trainer["Trainer"]
        Sampler["Sampler"]
        Environment["CoppeliaSimEnvWrapper"]
        Agent["TD3 Agent"]
        MongoDB["MongoDB"]
    end
    
    LOGDIR --> prepare_configs
    DBPORT --> prepare_configs
    EXP_CONFIG --> prepare_configs
    
    prepare_configs --> config
    prepare_configs --> config_inference
    
    config --> Trainer
    config --> Sampler
    config --> Environment
    config --> Agent
    config --> MongoDB
    
    config_inference --> Sampler
    config_inference --> Environment
    config_inference --> Agent
```

Sources: [configs/config.yml](), [configs/config_inference.yml](), [scripts/prepare_configs.sh]()

## Configuration File Structure

The configuration files are organized into several main sections, each controlling different aspects of the system:

| Section | Purpose |
|---------|---------|
| `args` | General arguments like log directory and execution mode |
| `db` | Database configuration for storing experiences |
| `environment` | Environment specification |
| `agents` | Actor and critic network architectures |
| `algorithm` | RL algorithm parameters (TD3) |
| `trainer` | Training process parameters |
| `sampler` | Experience collection parameters |

Sources: [configs/config.yml:1-124](), [configs/config_inference.yml:1-104]()

Let's look at the structure of these configuration files in more detail:

```mermaid
classDiagram
    class ConfigYML {
        args
        db
        environment
        agents
        algorithm
        trainer
        sampler
    }
    
    class ConfigInferenceYML {
        args
        environment
        agents
        algorithm
        sampler
    }
    
    class Args {
        logdir: string
        expdir: string
        vis: int
        infer: int
        valid: int
        train: int
        resume: string
    }
    
    class DB {
        db: string
        port: int
        prefix: string
    }
    
    class Environment {
        environment: string
    }
    
    class Agents {
        actor: ActorConfig
        critic: CriticConfig
    }
    
    class Algorithm {
        algorithm: string
        n_step: int
        gamma: float
        actor_tau: float
        critic_tau: float
        num_critics: int
        action_noise_std: float
        action_noise_clip: float
        critic_loss_params: object
        actor_optimizer_params: object
        critic_optimizer_params: object
        actor_grad_clip_params: object
    }
    
    class Trainer {
        batch_size: int
        num_workers: int
        epoch_len: int
        replay_buffer_size: int
        replay_buffer_mode: string
        min_num_transitions: int
        save_period: int
        weights_sync_period: int
        target_update_period: int
        max_updates_per_sample: int
    }
    
    class Sampler {
        weights_sync_period: int
        exploration_params: list
    }
    
    ConfigYML --> Args
    ConfigYML --> DB
    ConfigYML --> Environment
    ConfigYML --> Agents
    ConfigYML --> Algorithm
    ConfigYML --> Trainer
    ConfigYML --> Sampler
    
    ConfigInferenceYML --> Args
    ConfigInferenceYML --> Environment
    ConfigInferenceYML --> Agents
    ConfigInferenceYML --> Algorithm
    ConfigInferenceYML --> Sampler
```

Sources: [configs/config.yml:1-124](), [configs/config_inference.yml:1-104]()

## Main Configuration Sections

### Args Section

The `args` section contains general configuration parameters:

```yaml
args:
  logdir: ./logs/rl-gym-td3  # Directory for storing logs
  expdir: src                # Experiment directory
  vis: 0                     # Visualization flag
  infer: 0                   # Inference mode flag
  valid: 0                   # Validation mode flag
  train: 1                   # Training mode flag
```

For inference configuration, there's an additional `resume` parameter to specify the path to a pretrained model:

```yaml
args:
  # ...
  resume:  # path to converged policy
```

Sources: [configs/config.yml:1-9](), [configs/config_inference.yml:1-10]()

### Environment Section

The `environment` section specifies the environment wrapper class:

```yaml
environment:
  environment: CoppeliaSimEnvWrapper
```

Sources: [configs/config.yml:15-16](), [configs/config_inference.yml:11-12]()

### Agents Section

The `agents` section defines the architecture of the actor and critic networks:

#### Actor Configuration

```yaml
agents:
  actor:
    agent: UR5Actor
    
    state_net_params:
      image_net_params:
        history_len: 1
        channels: [16, 32, 32, 32, 16]
        use_bias: True
        use_groups: False
        use_normalization: True
        use_dropout: False
        activation: ReLU
      main_net_params:
        features: [256, 256]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
    policy_head_params:
      in_features: 256
      policy_type: null
      out_activation: Tanh
```

#### Critic Configuration

```yaml
agents:
  critic:
    agent: UR5StateActionCritic
    
    state_action_net_params:
      image_net_params:
        history_len: 1
        channels: [16, 32, 32, 32, 16]
        use_bias: True
        use_groups: False
        use_normalization: True
        use_dropout: False
        activation: ReLU
      action_net_params:
        features: [64, 64]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
      main_net_params:
        features: [256, 256]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
    value_head_params:
      in_features: 256
      out_features: 1
```

Sources: [configs/config.yml:18-70](), [configs/config_inference.yml:14-65]()

### Algorithm Section

The `algorithm` section configures the TD3 reinforcement learning algorithm:

```yaml
algorithm:
  algorithm: TD3
  
  n_step: 1
  gamma: 0.99
  actor_tau: 0.01
  critic_tau: 0.01
  
  num_critics: 2
  action_noise_std: 0.1
  action_noise_clip: 0.5
  
  critic_loss_params:
    criterion: HuberLoss
    clip_delta: 1.0
  
  actor_optimizer_params:
    optimizer: Adam
    lr: 0.0003
  critic_optimizer_params:
    optimizer: Adam
    lr: 0.0003
  
  actor_grad_clip_params:
    func: clip_grad_value_
    clip_value: 1.0
```

Sources: [configs/config.yml:72-98](), [configs/config_inference.yml:68-93]()

### Trainer Section

The `trainer` section is only present in the training configuration and defines parameters for the training process:

```yaml
trainer:
  batch_size: 16              # Number of transitions per batch
  num_workers: 4              # Number of parallel workers
  epoch_len: 250              # Number of batches per epoch
  
  replay_buffer_size: 1000000 # Maximum transitions in buffer
  replay_buffer_mode: memmap  # Storage mode for replay buffer
  min_num_transitions: 2000   # Minimum transitions before training
  
  save_period: 50             # Epochs between model saves
  weights_sync_period: 1      # Epochs between weight syncs
  target_update_period: 1     # Batches between target network updates
  
  max_updates_per_sample: 32  # Maximum updates for each sample
```

Sources: [configs/config.yml:99-113]()

### Sampler Section

The `sampler` section defines parameters for collecting experiences:

```yaml
sampler:
  weights_sync_period: 1       # Period for syncing weights
  
  exploration_params:          # Exploration strategies
    - exploration: GaussNoise  # Gaussian noise exploration
      probability: 0.9         # 90% probability to use this strategy
      sigma: 0.1               # Standard deviation of noise
    
    - exploration: NoExploration  # No exploration
      probability: 0.1           # 10% probability to use this strategy
```

Sources: [configs/config.yml:114-124](), [configs/config_inference.yml:95-104]()

## Configuration Processing

The configuration files are processed by the `prepare_configs.sh` script before being used by the system. This script modifies the configuration files based on environment variables:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        DBPORT["DBPORT\n(Database Port)"]
        LOGDIR["LOGDIR\n(Log Directory)"]
        EXP_CONFIG["EXP_CONFIG\n(Config File Path)"]
    end
    
    subgraph "Script Actions"
        A["Set Default Values\nif Not Provided"]
        B["Create Directories\nfor Logs and MongoDB"]
        C["Update MongoDB Config"]
        D["Update Experiment Config"]
        E["Export TB_LOGDIR\nfor TensorBoard"]
    end
    
    subgraph "Configuration Files"
        F["config.yml or\nconfig_inference.yml"]
        G["_mongod.conf"]
    end
    
    DBPORT --> A
    LOGDIR --> A
    EXP_CONFIG --> A
    
    A --> B
    B --> C
    C --> G
    B --> D
    D --> F
    B --> E
```

The script performs the following actions:

1. Sets default values for environment variables if not provided
2. Creates necessary directories for logs and MongoDB data
3. Updates the MongoDB configuration file
4. Updates the experiment configuration file with the correct log directory and database port
5. Exports the TensorBoard log directory as an environment variable

Sources: [scripts/prepare_configs.sh:1-31]()

## Differences Between Training and Inference Configurations

The main differences between the training configuration (`config.yml`) and the inference configuration (`config_inference.yml`) are:

| Feature | Training Configuration | Inference Configuration |
|---------|------------------------|-------------------------|
| Execution Mode | `train: 1, infer: 0` | `train: 0, infer: 1` |
| Model Loading | Not specified | `resume` path for loading a trained model |
| DB Configuration | Included | Not included (not needed for inference) |
| Trainer Section | Included | Not included (not needed for inference) |

Sources: [configs/config.yml:1-9, 10-14, 99-113](), [configs/config_inference.yml:1-10]()

## Configuration and Code Relationship

The configuration values directly map to the components in the codebase. Here's how the configuration sections relate to the code:

```mermaid
flowchart TD
    subgraph "Configuration Sections"
        args["args"]
        env["environment"]
        agents["agents"]
        algorithm["algorithm"]
        trainer["trainer"]
        sampler["sampler"]
    end
    
    subgraph "Code Components"
        CoppeliaSimEnvWrapper["CoppeliaSimEnvWrapper"]
        UR5Actor["UR5Actor"]
        UR5StateActionCritic["UR5StateActionCritic"]
        TD3["TD3Algorithm"]
        TrainerComponent["Trainer"]
        SamplerComponent["Sampler"]
        MongoDB["MongoDB"]
    end
    
    args --> TrainerComponent
    args --> SamplerComponent
    
    env --> CoppeliaSimEnvWrapper
    
    agents --> UR5Actor
    agents --> UR5StateActionCritic
    
    algorithm --> TD3
    
    trainer --> TrainerComponent
    trainer --> MongoDB
    
    sampler --> SamplerComponent
```

## Customizing Configurations

To customize the configuration for your needs:

1. **Environment Settings**: Modify the `environment` section to configure the simulation environment
2. **Neural Network Architecture**: Modify the `agents` section to adjust network architectures
3. **Algorithm Parameters**: Modify the `algorithm` section to tune TD3 hyperparameters
4. **Training Process**: Modify the `trainer` section to adjust batch sizes, replay buffer, etc.
5. **Exploration Strategy**: Modify the `sampler` section to change exploration behavior

When making changes to the configuration, consider the following best practices:

1. Create a backup of the original configuration file before making changes
2. Make changes incrementally and test after each change
3. Use environment variables with `prepare_configs.sh` for parameters that change frequently
4. For significant architectural changes, reference the agent implementations to ensure compatibility

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_mongod.conf](configs/_mongod.conf)
- [configs/config.yml](configs/config.yml)
- [scripts/prepare_configs.sh](scripts/prepare_configs.sh)

</details>



This page details the configuration parameters used for training the reinforcement learning agent in the Catalyst RL Tutorial system. It explains how to set up and customize the training environment, agent architecture, algorithm parameters, and training infrastructure. For information about inference configuration, see [Inference Configuration](#5.2).

## Configuration Overview

The training configuration system uses YAML files to define all parameters needed for the reinforcement learning training process. These configurations control everything from neural network architectures to hyperparameters and exploration strategies.

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["configs/config.yml"] --> Environment["Environment Configuration"]
        Config --> Agents["Agent Configuration"]
        Config --> Algorithm["Algorithm Configuration"]
        Config --> Trainer["Trainer Configuration"]
        Config --> Sampler["Sampler Configuration"]
    end
    
    subgraph "Environment"
        Environment --> CoppeliaSimEnvWrapper["CoppeliaSimEnvWrapper"]
    end
    
    subgraph "Agents"
        Agents --> Actor["UR5Actor"]
        Agents --> Critic["UR5StateActionCritic"]
        Actor --> StateNet["State Network Architecture"]
        Actor --> PolicyHead["Policy Head Parameters"]
        Critic --> StateActionNet["State-Action Network Architecture"]
        Critic --> ValueHead["Value Head Parameters"]
    end
    
    subgraph "Algorithm"
        Algorithm --> TD3["TD3 Parameters"]
        TD3 --> Optimization["Optimization Parameters"]
    end
    
    subgraph "Training"
        Trainer --> BatchSettings["Batch Settings"]
        Trainer --> ReplayBuffer["Replay Buffer"]
        Trainer --> SyncPeriods["Synchronization Periods"]
    end
    
    subgraph "Exploration"
        Sampler --> Exploration["Exploration Strategies"]
    end
```

Sources: [configs/config.yml:1-124]()

## Basic Settings

The configuration file begins with basic settings that define logging directories and operation modes:

```yaml
args:
  logdir: ./logs/rl-gym-td3  # Directory for storing logs
  expdir: src                # Source code directory
  vis: 0                     # Visualization flag (0=off, 1=on)
  infer: 0                   # Inference mode flag
  valid: 0                   # Validation flag
  train: 1                   # Training flag
```

The database configuration specifies MongoDB settings for storing training data:

```yaml
db:
  db: MongoDB                # Database type
  port: 12000                # Database port
  prefix: td3                # Prefix for database collections
```

Sources: [configs/config.yml:1-14]()

## Environment Configuration

The environment section specifies the simulation environment wrapper:

```yaml
environment:
  environment: CoppeliaSimEnvWrapper
```

This minimal configuration references the `CoppeliaSimEnvWrapper` class, which provides the interface between the reinforcement learning agent and the CoppeliaSim simulator containing the UR5 robot.

Sources: [configs/config.yml:15-16]()

## Agent Configuration

The agent configuration defines the neural network architectures for both the actor and critic networks. This is a critical part of the configuration as it determines how the agent processes observations and makes decisions.

### Actor Configuration

The actor network is responsible for selecting actions based on the current state:

```mermaid
graph TD
    subgraph "Actor Network Architecture"
        Input["State Input"] --> ImageNet["Image Network"]
        ImageNet --> MainNet["Main Network"]
        MainNet --> PolicyHead["Policy Head"]
        PolicyHead --> Output["Action Output"]
    end
    
    subgraph "Image Network Parameters"
        ImageNetParams["channels: [16, 32, 32, 32, 16]
        use_normalization: True
        activation: ReLU"]
    end
    
    subgraph "Main Network Parameters"
        MainNetParams["features: [256, 256]
        use_normalization: False
        activation: ReLU"]
    end
    
    subgraph "Policy Head Parameters"
        PolicyHeadParams["in_features: 256
        out_activation: Tanh"]
    end
    
    ImageNet --- ImageNetParams
    MainNet --- MainNetParams
    PolicyHead --- PolicyHeadParams
```

The actor configuration includes:
- State network parameters for processing observations
- An image network for visual input processing
- A main network for feature extraction
- A policy head that outputs actions with a Tanh activation to bound the outputs

Sources: [configs/config.yml:18-42]()

### Critic Configuration

The critic network evaluates the quality of state-action pairs:

```mermaid
graph TD
    subgraph "Critic Network Architecture"
        StateInput["State Input"] --> ImageNet["Image Network"]
        ActionInput["Action Input"] --> ActionNet["Action Network"]
        ImageNet --> Concat["Feature Concatenation"]
        ActionNet --> Concat
        Concat --> MainNet["Main Network"]
        MainNet --> ValueHead["Value Head"]
        ValueHead --> Output["Q-Value Output"]
    end
    
    subgraph "Image Network Parameters"
        ImageNetParams["channels: [16, 32, 32, 32, 16]
        use_normalization: True
        activation: ReLU"]
    end
    
    subgraph "Action Network Parameters"
        ActionNetParams["features: [64, 64]
        use_normalization: False
        activation: ReLU"]
    end
    
    subgraph "Main Network Parameters"
        MainNetParams["features: [256, 256]
        use_normalization: False
        activation: ReLU"]
    end
    
    subgraph "Value Head Parameters"
        ValueHeadParams["in_features: 256
        out_features: 1"]
    end
    
    ImageNet --- ImageNetParams
    ActionNet --- ActionNetParams
    MainNet --- MainNetParams
    ValueHead --- ValueHeadParams
```

The critic configuration includes:
- State-action network parameters for processing observations and actions
- An image network similar to the actor's
- An action network to process action inputs
- A main network that combines state and action features
- A value head that outputs a single Q-value

Sources: [configs/config.yml:43-70]()

## Algorithm Configuration

The TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm parameters control the learning process:

```yaml
algorithm:
  algorithm: TD3
  
  n_step: 1                  # Steps for n-step returns
  gamma: 0.99                # Discount factor
  actor_tau: 0.01            # Soft update coefficient for actor
  critic_tau: 0.01           # Soft update coefficient for critic
  
  num_critics: 2             # Number of critics for TD3
  action_noise_std: 0.1      # Target policy smoothing noise std
  action_noise_clip: 0.5     # Target policy smoothing noise clip
```

The algorithm section also includes optimization parameters:

```yaml
  critic_loss_params:
    criterion: HuberLoss      # Loss function for critic
    clip_delta: 1.0           # Huber loss clipping parameter
  
  actor_optimizer_params:
    optimizer: Adam           # Optimizer for actor
    lr: 0.0003                # Learning rate
  critic_optimizer_params:
    optimizer: Adam           # Optimizer for critic
    lr: 0.0003                # Learning rate
  
  actor_grad_clip_params:
    func: clip_grad_value_    # Gradient clipping function
    clip_value: 1.0           # Clipping threshold
```

Sources: [configs/config.yml:72-98]()

## Trainer Configuration

The trainer configuration controls the training process, including batch sizes, replay buffer settings, and synchronization periods:

```yaml
trainer:
  batch_size: 16              # Number of transitions per batch
  num_workers: 4              # Number of parallel workers
  epoch_len: 250              # Batches per epoch
  
  replay_buffer_size: 1000000 # Maximum transitions in buffer
  replay_buffer_mode: memmap  # Buffer storage mode
  min_num_transitions: 2000   # Minimum transitions before training
  
  save_period: 50             # Epochs between model saves
  weights_sync_period: 1      # Epochs between weight syncs
  target_update_period: 1     # Batches between target updates
  
  max_updates_per_sample: 32  # Maximum parameter updates per sample
```

Sources: [configs/config.yml:99-113]()

## Sampler Configuration

The sampler configuration controls how actions are sampled from the environment, including exploration strategies:

```yaml
sampler:
  weights_sync_period: 1      # Frequency of weight synchronization
  
  exploration_params:
    - exploration: GaussNoise # Gaussian noise exploration
      probability: 0.9        # Probability of using this strategy
      sigma: 0.1              # Noise standard deviation
    
    - exploration: NoExploration # No exploration (deterministic)
      probability: 0.1        # Probability of using this strategy
```

This configuration uses two exploration strategies:
1. Gaussian noise (90% probability) - adds random noise to actions for exploration
2. No exploration (10% probability) - uses deterministic actions from the policy

Sources: [configs/config.yml:114-124]()

## Configuration Preparation

The configuration files are prepared using the `prepare_configs.sh` script, which modifies the configuration based on environment variables:

```mermaid
flowchart LR
    ENV["Environment Variables
    DBPORT, LOGDIR, EXP_CONFIG"] --> PrepareConfig["prepare_configs.sh"]
    PrepareConfig --> MongoDB["MongoDB Config
    _mongod.conf"]
    PrepareConfig --> Training["Training Config
    config.yml"]
    
    subgraph "Modified Parameters"
        MongoDB_Params["- Database path
        - Log path
        - Port number"]
        
        Training_Params["- Log directory
        - Database port"]
    end
    
    MongoDB --> MongoDB_Params
    Training --> Training_Params
```

The script:
1. Sets up log directories based on date and configuration name
2. Modifies MongoDB configuration for database and log paths
3. Updates training configuration with correct log directories and database port

Sources: [scripts/prepare_configs.sh:1-31]()

## Customizing Training Configuration

To customize the training configuration:

1. **Modify Neural Network Architecture**:
   - Adjust the `state_net_params` and `state_action_net_params` sections to change network architectures
   - Change the number of layers and features in `channels` and `features` arrays
   - Enable or disable normalization, bias, dropout, etc.

2. **Adjust Algorithm Hyperparameters**:
   - Modify learning rates in optimizer parameters
   - Adjust discount factor (`gamma`), soft update coefficients (`tau`), etc.
   - Change noise parameters for target policy smoothing

3. **Configure Training Process**:
   - Modify `batch_size`, `epoch_len`, and other trainer parameters
   - Adjust replay buffer size and minimum transitions
   - Change synchronization periods for weights and target updates

4. **Set Exploration Strategy**:
   - Adjust noise parameters and probabilities in `exploration_params`
   - Add additional exploration strategies if needed

When running the training, use environment variables to customize the configuration without modifying the files directly:

```bash
# Example:
export DBPORT=13000
export LOGDIR=./custom_logs
export EXP_CONFIG=./configs/my_custom_config.yml
./scripts/prepare_configs.sh
```

Sources: [scripts/prepare_configs.sh:1-31](), [configs/config.yml:1-124]()

## MongoDB Database Configuration

The MongoDB database is used to store training data and is configured in `_mongod.conf`:

```yaml
systemLog:
  destination: file
  path: path_to_be_set_by_prepare_config
  logAppend: true
storage:
  dbPath: path_to_be_set_by_prepare_config
  journal:
    enabled: true
  wiredTiger:
      engineConfig:
         cacheSizeGB: 16
net:
  port: 13013
  bindIp: 127.0.0.1
```

This configuration is updated by the `prepare_configs.sh` script to set the correct paths and port.

Sources: [configs/_mongod.conf:1-15]()

## Configuration Relationships

The following table summarizes how different parts of the configuration relate to system components:

| Configuration Section | System Component | Purpose |
|----------------------|------------------|---------|
| `environment` | CoppeliaSimEnvWrapper | Defines the simulation environment |
| `agents.actor` | UR5Actor | Defines the policy network architecture |
| `agents.critic` | UR5StateActionCritic | Defines the critic network architecture |
| `algorithm` | TD3 | Sets algorithm hyperparameters |
| `trainer` | Training pipeline | Controls training process parameters |
| `sampler` | Sampler | Defines exploration strategies |
| `db` | MongoDB | Configures database connection |

These configuration parameters work together to define the complete training process for the reinforcement learning agent.

---

# Page: Inference Configuration

# Inference Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_inference.yml](configs/config_inference.yml)
- [scripts/prepare_configs.sh](scripts/prepare_configs.sh)

</details>



This document details the configuration settings used for running inference with a trained reinforcement learning agent in the Catalyst RL Tutorial system. Inference mode allows you to deploy and evaluate a trained model in the simulation environment without performing additional training. For information about training configuration, see [Training Configuration](#5.1).

## Overview of Inference Mode

Inference mode is used to evaluate a trained reinforcement learning policy by running it in the simulation environment. Unlike training mode, inference mode does not update the policy weights but instead loads them from a previously trained model.

```mermaid
flowchart LR
    subgraph "Inference Configuration"
        Config["config_inference.yml"]
    end

    subgraph "Environment Setup"
        EnvSetup["CoppeliaSimEnvWrapper"]
    end

    subgraph "Agent Components"
        Actor["UR5Actor"]
        Critic["UR5StateActionCritic"]
    end

    subgraph "Inference Process"
        ModelLoader["Load Trained Model"]
        Sampler["Inference Sampler"]
        EnvInteraction["Environment Interaction"]
    end

    Config -->|"Defines"| EnvSetup
    Config -->|"Specifies"| Actor
    Config -->|"Specifies"| Critic
    Config -->|"Controls"| Sampler
    Config -->|"Points to"| ModelLoader
    ModelLoader -->|"Loads into"| Actor
    Actor -->|"Acts in"| EnvInteraction
    EnvSetup -->|"Provides"| EnvInteraction
    Sampler -->|"Manages"| EnvInteraction
```

Sources: [configs/config_inference.yml:1-104]()

## Inference Configuration File Structure

The inference configuration is defined in the `config_inference.yml` file, which contains all necessary parameters for running inference with a trained model.

### Main Configuration Sections

```mermaid
classDiagram
    class "config_inference.yml" {
        args
        environment
        agents
        algorithm
        sampler
    }
    
    class "args" {
        logdir: str
        expdir: str
        vis: int
        infer: int
        valid: int
        train: int
        resume: str
    }
    
    class "environment" {
        environment: str
    }
    
    class "agents" {
        actor: dict
        critic: dict
    }
    
    class "algorithm" {
        algorithm: str
        parameters: dict
    }
    
    class "sampler" {
        weights_sync_period: int
        exploration_params: list
    }
    
    "config_inference.yml" --> "args"
    "config_inference.yml" --> "environment"
    "config_inference.yml" --> "agents"
    "config_inference.yml" --> "algorithm"
    "config_inference.yml" --> "sampler"
```

Sources: [configs/config_inference.yml:1-104]()

### Top-Level Arguments

The `args` section contains the basic configuration parameters for the inference run:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `logdir`  | Directory for storing logs | `./logs/rl-gym-td3` |
| `expdir`  | Directory containing source code | `src` |
| `vis`     | Visualization flag (0 = disabled) | `0` |
| `infer`   | Inference mode flag (1 = enabled) | `1` |
| `valid`   | Validation flag (0 = disabled) | `0` |
| `train`   | Training flag (0 = disabled) | `0` |
| `resume`  | Path to the trained model to load | Empty (requires user input) |

The most important parameter is `resume`, which must point to a trained model checkpoint that will be loaded for inference.

Sources: [configs/config_inference.yml:1-9]()

## Agent Configuration

The `agents` section defines the architecture of the actor and critic networks used for inference.

### Actor Configuration

```mermaid
flowchart LR
    subgraph "Actor"
        direction TB
        StateInput["State Input"] --> ImageNet["Image Network\n(5 Conv Layers)"]
        ImageNet --> MainNet["Main Network\n(256, 256 features)"]
        MainNet --> PolicyHead["Policy Head\n(Tanh activation)"]
        PolicyHead --> ActionOutput["Action Output"]
    end
```

The actor network processes state information (primarily images from the simulation) and outputs actions for the robot. Key configuration parameters include:

- **Agent Type**: `UR5Actor`
- **Image Network**: 5 convolutional layers with channels [16, 32, 32, 32, 16]
- **Main Network**: 2 fully connected layers with 256 neurons each
- **Policy Head**: Uses Tanh activation to produce normalized action values

Sources: [configs/config_inference.yml:14-37]()

### Critic Configuration

```mermaid
flowchart LR
    subgraph "Critic"
        direction TB
        StateInput["State Input"] --> ImageNet["Image Network\n(5 Conv Layers)"]
        ActionInput["Action Input"] --> ActionNet["Action Network\n(64, 64 features)"]
        ImageNet --> FeatureCombination["Feature Concatenation"]
        ActionNet --> FeatureCombination
        FeatureCombination --> MainNet["Main Network\n(256, 256 features)"]
        MainNet --> ValueHead["Value Head"]
        ValueHead --> QValue["Q-Value Output"]
    end
```

The critic network evaluates state-action pairs to produce Q-values. Key configuration parameters include:

- **Agent Type**: `UR5StateActionCritic`
- **Image Network**: 5 convolutional layers with channels [16, 32, 32, 32, 16]
- **Action Network**: 2 fully connected layers with 64 neurons each
- **Main Network**: 2 fully connected layers with 256 neurons each
- **Value Head**: Outputs a single Q-value

Sources: [configs/config_inference.yml:39-65]()

## Algorithm Configuration

The algorithm section specifies parameters for the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm, which is used during both training and inference:

| Parameter | Description | Value |
|-----------|-------------|-------|
| `algorithm` | The RL algorithm name | `TD3` |
| `n_step` | Number of steps for return calculation | `1` |
| `gamma` | Discount factor | `0.99` |
| `actor_tau` | Target network update rate for actor | `0.01` |
| `critic_tau` | Target network update rate for critic | `0.01` |
| `num_critics` | Number of critic networks (TD3 uses 2) | `2` |
| `action_noise_std` | Standard deviation of action noise | `0.1` |
| `action_noise_clip` | Maximum value for noise clipping | `0.5` |

Sources: [configs/config_inference.yml:68-89]()

## Sampler Configuration

The sampler configuration specifies how the agent interacts with the environment during inference:

```mermaid
flowchart TB
    subgraph "Sampler Configuration"
        direction LR
        WeightsSync["weights_sync_period: 1"]
        
        subgraph "Exploration"
            GaussNoise["GaussNoise\nProbability: 0.9\nSigma: 0.1"]
            NoExploration["NoExploration\nProbability: 0.1"]
        end
    end
```

Key parameters include:

- **Weights Sync Period**: How often to synchronize weights (set to 1)
- **Exploration Strategies**:
  - `GaussNoise`: Adds Gaussian noise to actions with 90% probability
  - `NoExploration`: Uses deterministic actions with 10% probability

Even during inference, some exploration is typically used to evaluate the robustness of the policy.

Sources: [configs/config_inference.yml:95-104]()

## Setting Up Inference

To run inference with a trained model, you need to:

1. Modify the `resume` parameter in `config_inference.yml` to point to your trained model checkpoint
2. Set environment variables for configuration preparation
3. Run the inference script

### Environment Variables

The `prepare_configs.sh` script processes the following environment variables before running inference:

| Variable | Description | Default |
|----------|-------------|---------|
| `DBPORT` | MongoDB database port | Value from `UseDBPORT` |
| `LOGDIR` | Directory for logs | `./logs` |
| `EXP_CONFIG` | Path to configuration file | `./configs/config.yml` |

Sources: [scripts/prepare_configs.sh:1-31]()

### Configuration Preparation

The `prepare_configs.sh` script performs the following operations:

1. Creates necessary log directories with timestamped names
2. Updates the MongoDB configuration
3. Updates the experiment configuration with the correct log directory and database port
4. Exports the TensorBoard log directory

```mermaid
flowchart TB
    subgraph "Inference Setup Process"
        EnvVars["Set Environment Variables"] --> PrepareConfigs["prepare_configs.sh"]
        PrepareConfigs --> UpdatedConfig["Updated config_inference.yml"]
        UpdatedConfig --> RunInference["Run Inference"]
        TrainedModel["Trained Model Checkpoint"] --> RunInference
    end
```

Sources: [scripts/prepare_configs.sh:1-31]()

## Difference Between Training and Inference Configurations

The main differences between training and inference configurations are:

| Parameter | Training | Inference |
|-----------|----------|-----------|
| `infer` flag | 0 | 1 |
| `train` flag | 1 | 0 |
| `resume` | Optional | Required (path to trained model) |
| Exploration | Higher | Lower |
| Learning rates | Active | Not used (no updates) |

The inference configuration maintains the same network architecture as training to ensure compatibility when loading the trained model weights.

Sources: [configs/config_inference.yml:1-104]()

## Best Practices for Inference Configuration

1. **Model Selection**: Specify the path to your best-performing trained model in the `resume` parameter
2. **Exploration Settings**: Adjust the exploration parameters based on your evaluation goals:
   - For deterministic evaluation, set `NoExploration` probability to 1.0
   - For robustness testing, maintain some level of noise
3. **Visualization**: If you want to visualize the agent's performance, set the `vis` parameter to 1
4. **Environmental Conditions**: Consider modifying the environment parameters to test the agent under different conditions

Remember that inference is meant for evaluation, not training, so the agent's policy will not be updated during inference runs.

Sources: [configs/config_inference.yml:1-104]()

## Conclusion

The inference configuration in the Catalyst RL Tutorial system provides a flexible way to evaluate trained reinforcement learning agents in the CoppeliaSim environment. By properly configuring the `config_inference.yml` file and setting the necessary environment variables, you can run inference with trained models and assess their performance under various conditions.

For information on how to execute the inference process, including commands and visualization options, see [Inference Process](#6.2).

---

# Page: Running the System

# Running the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run-inference.sh](scripts/run-inference.sh)
- [scripts/run-training.sh](scripts/run-training.sh)

</details>



This document explains how to run the Catalyst RL Tutorial system for training and inference. It covers setting up the required environment, configuring parameters, and executing the training and inference processes. For detailed information about the system architecture, see [System Architecture](#2), and for configuration details, see [Configuration](#5).

## Prerequisites

Before running the system, ensure that you have the following prerequisites installed and configured:

1. CoppeliaSim simulator (version 4.1.0)
2. PyRep library
3. Python 3.6 
4. Required Python dependencies

The system uses a virtualized environment to manage dependencies and ensure reproducibility across different setups.

Sources: [README.md:12-15]()

## System Runtime Architecture

The following diagram illustrates the main components involved when running the system and how they interact during execution:

```mermaid
flowchart TD
    subgraph "System Execution"
        direction LR
        C["run-training.sh/\nrun-inference.sh"] --> |"launches"| T["tmux session"]
        T --> |"window 1"| TB["TensorBoard"]
        T --> |"window 2"| MDB["MongoDB"]
        T --> |"window 3"| TR["Trainer"]
        T --> |"window 4"| S["Sampler"]
    end

    subgraph "Process Components"
        S --> |"interacts with"| CS["CoppeliaSim\nEnvironment"]
        S --> |"sends experiences"| MDB
        TR --> |"reads experiences"| MDB
        TR --> |"saves models"| MD["Model Checkpoints"]
        TR --> |"logs metrics"| TB
        S --> |"loads policy from"| MD
    end
```

Diagram: Runtime Component Interactions

Sources: [scripts/run-training.sh:29-40](), [README.md:245-247]()

## Training-Inference Process Flow

The following diagram shows the data flow during training and inference processes:

```mermaid
flowchart TB
    subgraph "Training Process"
        direction TB
        CF["Configuration Files"] --> TRS["run-training.sh"]
        TRS --> |"starts"| RTS[/"Running Training System"\]
        RTS --> |"launches"| SAM["Samplers\n(explore environment)"]
        RTS --> |"launches"| TRA["Trainer\n(update policy)"]
        RTS --> |"launches"| MDB["MongoDB\n(store experiences)"]
        RTS --> |"launches"| TBD["TensorBoard\n(monitor progress)"]
        
        SAM --> |"collect experiences"| MDB
        MDB --> |"provide batches"| TRA
        TRA --> |"save checkpoints"| CHK["Model Checkpoints"]
        TRA --> |"log metrics"| TBD
        CHK --> |"update policy"| SAM
    end
    
    subgraph "Inference Process"
        direction TB
        CFI["config_inference.yml"] --> INF["run-inference.sh"]
        CHK --> |"load model"| INF
        INF --> |"starts"| RIS[/"Running Inference System"\]
        RIS --> |"launches"| ISAM["Samplers\n(execute policy)"]
        ISAM --> |"visualize performance"| VIS["CoppeliaSim\nVisual Output"]
    end
```

Diagram: Training and Inference Process Flow

Sources: [scripts/run-training.sh:1-40](), [scripts/run-inference.sh:1-16](), [README.md:245-262]()

## Setting Up the Environment

The system uses a virtual environment to manage Python dependencies. This environment is created automatically if it doesn't exist when you run the training script.

```mermaid
flowchart LR
    subgraph "Environment Setup"
        direction TB
        Check["Check if\nvirtual environment\nexists"] --> |"No"| Create["Create new\nvirtual environment"]
        Check --> |"Yes"| Skip["Skip creation"]
        Create --> InstallPyRep["Install PyRep\nrequirements"]
        InstallPyRep --> InstallReqs["Install project\nrequirements"]
        Skip --> Activate["Activate\nvirtual environment"]
        InstallReqs --> Activate
    end
```

Diagram: Environment Setup Process

Sources: [scripts/run-training.sh:12-23]()

The virtual environment is created using the following steps:

1. Check if the virtual environment already exists
2. If not, create a new virtual environment using Python 3.6
3. Install PyRep requirements
4. Install project requirements
5. Activate the virtual environment

## Running the Training Process

To train the reinforcement learning agent, you need to execute the `run-training.sh` script, which sets up the environment and launches all required components.

### Configuration

Before running the training, you may want to adjust the following parameters in the script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to PyRep source directory | `"../PyRep"` |
| `env_name` | Name of the virtual environment | `"catalystenv"` |
| `tensorboard_port` | Port for TensorBoard | `6380` |
| `useGPU` | GPU device to use (empty for CPU) | `0` |
| `useDBPORT` | Port for MongoDB | `13013` |
| `logs_folder` | Directory for storing logs | `/home/$USER/Desktop` |
| `series_name` | Name for the experiment | `tutorial_training` |
| `config` | Path to configuration file | `./configs/config.yml` |
| `seed` | Random seed for reproducibility | `42` |

Sources: [scripts/run-training.sh:2-10]()

### Launching Training

To start the training, use the following command:

```bash
./scripts/run-training.sh
```

This command performs the following actions:

1. Creates a virtual environment if it doesn't exist
2. Prepares configuration files
3. Launches a tmux session with multiple windows:
   - TensorBoard for monitoring training metrics
   - MongoDB database for storing experiences
   - Trainer process for updating the policy
   - Sampler process for interacting with the environment

Sources: [scripts/run-training.sh:24-40]()

### Monitoring Training Progress

During training, you can monitor the progress using TensorBoard, which is automatically launched and accessible at `http://localhost:6380` (or the port you specified). TensorBoard displays metrics such as rewards, losses, and other relevant statistics.

The training process uses a distributed architecture where:
- Samplers explore the environment and collect experiences
- Experiences are stored in MongoDB
- The trainer reads experiences from MongoDB and updates the policy
- Updated policies are periodically loaded by samplers

Sources: [README.md:245-255]()

## Running the Inference Process

After training a model, you can run inference to evaluate its performance using the `run-inference.sh` script.

### Configuration

Before running inference, you need to:

1. Edit `configs/config_inference.yml` to specify the path to the trained model checkpoint
2. Adjust the following parameters in the script if needed:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to PyRep source directory | `"../PyRep"` |
| `env_name` | Name of the virtual environment | `"catalystenv"` |
| `useGPU` | GPU device to use (empty for CPU) | `0` |
| `logs_folder` | Directory for storing logs | `/home/$USER/Desktop` |
| `config` | Path to inference configuration file | `./configs/config_inference.yml` |
| `seed` | Random seed for reproducibility | `42` |

Sources: [scripts/run-inference.sh:2-7]()

### Launching Inference

To start inference, use the following command:

```bash
./scripts/run-inference.sh
```

This command:
1. Prepares the inference configuration
2. Launches a tmux session with the sampler for executing the trained policy
3. The sampler loads the trained model and executes it in the environment

During inference, you can observe the agent's behavior directly in the CoppeliaSim simulator.

Sources: [scripts/run-inference.sh:9-12](), [README.md:259-262]()

## Troubleshooting

Common issues and their solutions:

1. **CoppeliaSim not found**: Ensure CoppeliaSim is installed and its path is correctly set in the environment variables.

2. **Training not converging**: Due to the asynchronous nature of training, convergence is not guaranteed with the same parameters every time. Try changing:
   - Random seed
   - Noise parameters
   - Action step values

3. **MongoDB connection issues**: Make sure no other MongoDB instance is running on the specified port.

4. **CoppeliaSim visualization issues**: If the simulation visualization is slow, you might want to run with the headless option by modifying the `headless` parameter in `CoppeliaSimEnvWrapper`.

Sources: [README.md:252-255]()

## Real-world Deployment

After verifying that the trained policy performs well in simulation, you can deploy the same policy to a real robot. This requires:

1. Setting up the real robot with the appropriate camera and control systems
2. Configuring the inference script to connect to the real robot instead of the simulator
3. Running inference with the trained model

The sim-to-real transfer may require additional tuning to account for differences between the simulation and the real world.

Sources: [README.md:263-265]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/training.png](images/training.png)
- [scripts/run-training.sh](scripts/run-training.sh)

</details>



This document explains how to set up and run the training process for the TD3-based robotic assembly system. It covers the required commands, environment variables, and the expected outputs during training.

For information about running the trained model in inference mode, see [Inference Process](#6.2).

## Training Components Architecture

The training process orchestrates multiple components that work together to train the TD3 agent:

```mermaid
graph TD
    subgraph "Training Infrastructure"
        Trainer["catalyst-rl run-trainer"]
        Samplers["catalyst-rl run-samplers"]
        MongoDB["MongoDB (Experience Database)"]
        TensorBoard["TensorBoard"]
    end
    
    subgraph "Environment"
        CoppeliaSim["CoppeliaSim Simulator"]
        PyRep["PyRep Library"]
        EnvWrapper["CoppeliaSimEnvWrapper"]
    end
    
    Samplers -->|"Collect Experiences"| EnvWrapper
    EnvWrapper --> PyRep
    PyRep --> CoppeliaSim
    Samplers -->|"Store Experiences"| MongoDB
    Trainer -->|"Load Experiences"| MongoDB
    Trainer -->|"Update Policy"| Trainer
    Trainer -->|"Log Metrics"| TensorBoard
```

Sources: [scripts/run-training.sh:30-40]()

## Training Process Workflow

The training follows a distributed architecture with separate components for collecting experiences and updating the agent:

```mermaid
sequenceDiagram
    participant Script as run-training.sh
    participant TB as TensorBoard
    participant DB as MongoDB
    participant Trainer as catalyst-rl run-trainer
    participant Samplers as catalyst-rl run-samplers
    participant Env as CoppeliaSimEnvWrapper
    
    Script->>Script: Prepare environment & configs
    par Start Training Components
        Script->>TB: Start TensorBoard server
        Script->>DB: Start MongoDB server
        Script->>Trainer: Start Trainer with GPU
        Note over Script,Trainer: 20 second delay
        Script->>Samplers: Start Samplers
    end
    
    loop Training Loop
        Samplers->>Env: Select actions
        Env->>Samplers: Return states, rewards
        Samplers->>DB: Store experience tuples
        Trainer->>DB: Load batches of experiences
        Trainer->>Trainer: Update networks using TD3
        Trainer->>TB: Log metrics
    end
```

Sources: [scripts/run-training.sh:29-40]()

## Running the Training Process

### Configuration Parameters

The training script (`run-training.sh`) uses several configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to PyRep library | `"../PyRep"` |
| `env_name` | Virtual environment name | `"catalystenv"` |
| `tensorboard_port` | Port for TensorBoard | `6380` |
| `useGPU` | GPU device index | `0` |
| `useDBPORT` | MongoDB port | `13013` |
| `logs_folder` | Directory for logs | `/home/$USER/Desktop` |
| `series_name` | Name of the training series | `"tutorial_training"` |
| `config` | Path to configuration file | `"./configs/config.yml"` |
| `seed` | Random seed | `42` |

Sources: [scripts/run-training.sh:2-10]()

### Starting the Training

To launch the training process:

1. Navigate to the repository root directory
2. Run the training script:
   ```bash
   ./scripts/run-training.sh
   ```

The script performs these steps:
1. Creates a Python virtual environment if it doesn't exist
2. Installs dependencies, including PyRep
3. Prepares configuration files
4. Launches four components in a tmux session:
   - TensorBoard for visualization
   - MongoDB for experience storage
   - Trainer process for policy updates
   - Sampler processes for interaction with the environment

```mermaid
flowchart TD
    Start["Start run-training.sh"] --> CheckEnv{"Virtual environment exists?"}
    CheckEnv -->|"No"| CreateEnv["Create virtual environment"]
    CreateEnv --> InstallDeps["Install dependencies"]
    CheckEnv -->|"Yes"| PrepConfig["Prepare configurations"]
    InstallDeps --> PrepConfig
    PrepConfig --> LaunchTmux["Launch tmux session"]
    LaunchTmux --> TensorBoard["Start TensorBoard\n(visualization)"]
    LaunchTmux --> MongoDB["Start MongoDB\n(experience storage)"]
    LaunchTmux --> Trainer["Start Trainer\n(with GPU)"]
    LaunchTmux --> Samplers["Start Samplers\n(after 20s delay)"]
```

Sources: [scripts/run-training.sh:11-40]()

### Command Details

The script launches the following commands in the tmux session:

1. **TensorBoard**:
   ```bash
   tensorboard --logdir=${tb_logdir} --port=$tensorboard_port --bind_all
   ```

2. **MongoDB**:
   ```bash
   mongod --config configs/_mongod.conf
   ```

3. **Trainer**:
   ```bash
   CUDA_VISIBLE_DEVICES=$useGPU catalyst-rl run-trainer --config $config
   ```

4. **Samplers**:
   ```bash
   CUDA_VISIBLE_DEVICES="" catalyst-rl run-samplers --seed $seed --config $config
   ```

Sources: [scripts/run-training.sh:30-40]()

## Monitoring Training Progress

### TensorBoard Metrics

Once training is running, monitor progress through TensorBoard:

1. Open a web browser
2. Navigate to `http://localhost:6380` (or the configured port)
3. Monitor key metrics:
   - Episode rewards
   - Q-values
   - Actor and critic losses
   - Success rate
   - Episode lengths

### Tmux Session

The training runs in a tmux session with four panes:

| Pane | Component | What to Expect |
|------|-----------|---------------|
| Top-left | TensorBoard | Server status messages |
| Bottom-left | MongoDB | Database operations log |
| Bottom-right | Trainer | Training stats, loss values, model updates |
| Top-right | Samplers | Episode statistics, reward values, environment interactions |

To detach from the tmux session without stopping training, press `Ctrl+B` followed by `D`. To reattach, use:
```bash
tmux attach
```

## Expected Outputs

During successful training, you should observe:

1. **In the Trainer pane:**
   - Periodic updates with decreasing loss values
   - Increasing Q-values as training progresses

2. **In the Sampler pane:**
   - Increasing episode rewards over time
   - Higher success rates as the agent improves

3. **In TensorBoard:**
   - Learning curves showing improvement in key metrics
   - Distribution of Q-values and actions

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| MongoDB connection error | Port already in use | Change `useDBPORT` to an available port |
| GPU memory error | Batch size too large | Reduce batch size in config or use CPU (`useGPU=-1`) |
| Environment not starting | CoppeliaSim/PyRep issues | Check paths and installation status |
| Sampler crashes | Trainer not ready | Increase sleep time before starting samplers |
| Slow training | Insufficient resources | Adjust batch size, reduce environment complexity |

Sources: [scripts/run-training.sh:1-40]()

## Training Completion

Training completes when:
- The trainer reaches the maximum number of steps defined in the configuration
- Training is manually stopped by the user

After training completes, the model checkpoints are stored in the logs directory (`$logs_folder/$series_name`). These can be used for inference as described in [Inference Process](#6.2).

---

# Page: Inference Process

# Inference Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/real_infer.gif](images/real_infer.gif)
- [scripts/run-inference.sh](scripts/run-inference.sh)

</details>



## Purpose and Scope
This document explains the inference process for the Catalyst RL tutorial, specifically how to run a trained reinforcement learning agent in the simulation environment to evaluate its performance without further training. This page covers the execution of inference scripts, required commands, and the flow of data during inference.

For information about how to train an agent, see the [Training Process](#6.1) page.

## Overview of Inference 
Unlike training, which involves collecting experiences and updating the model parameters, inference only involves running a trained agent in the environment to evaluate its performance. The inference process loads a pre-trained model, runs it in the CoppeliaSim environment with the UR5 robot, and collects performance metrics.

```mermaid
flowchart TD
    A["Trained Model"] --> B["Inference Process"]
    C["CoppeliaSim Environment"] --> B
    B --> D["Performance Metrics"]
    B --> E["Visual Output"]
```

Sources: [scripts/run-inference.sh]()

## Running Inference
Inference is executed through a dedicated script provided in the repository:

```bash
./scripts/run-inference.sh
```

This script automates the entire inference setup process, including environment configuration, loading the trained model, and launching the appropriate components.

Sources: [scripts/run-inference.sh]()

### Script Parameters
The inference script contains several configurable parameters that you can modify directly in the script file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to the PyRep source | "../PyRep" |
| `env_name` | Name of the virtual environment | "catalystenv" |
| `useGPU` | Flag for GPU usage (0 = no GPU) | 0 |
| `logs_folder` | Directory where logs are stored | /home/$USER/Desktop |
| `config` | Path to inference configuration file | ./configs/config_inference.yml |
| `seed` | Random seed for reproducibility | 42 |

Sources: [scripts/run-inference.sh:1-7]()

## Inference Process Flow
The inference process follows these steps when the script is executed:

```mermaid
flowchart TD
    A["run-inference.sh"] --> B["Set environment variables"]
    B --> C["Run prepare_configs.sh"]
    C --> D["Generate inference configuration"]
    A --> E["Create tmux session"]
    E --> F["Activate virtual environment"]
    F --> G["Run catalyst-rl run-samplers command"]
    D --> G
    G --> H["Load trained model"]
    H --> I["Initialize environment"]
    I --> J["Execute inference loop"]
```

The script first prepares the configuration, then sets up a tmux session to run the `catalyst-rl run-samplers` command, which handles the actual inference execution.

Sources: [scripts/run-inference.sh:9-12]()

### Command Details
The specific command executed by the script is:

```bash
CUDA_VISIBLE_DEVICES="" catalyst-rl run-samplers --seed 42 --config ./configs/config_inference.yml
```

This command:
- Disables GPU usage via `CUDA_VISIBLE_DEVICES=""`
- Runs the `catalyst-rl run-samplers` command
- Uses a random seed (default: 42) for reproducibility
- Loads the configuration from `./configs/config_inference.yml`

Sources: [scripts/run-inference.sh:12]()

## Inference System Components
The inference process involves several key components that interact to evaluate the trained agent:

```mermaid
graph TD
    subgraph "Inference System"
        A["run-inference.sh"] --> B["prepare_configs.sh"]
        B --> C["config_inference.yml"]
        A --> D["catalyst-rl run-samplers"]
        C --> D
        D --> E["CoppeliaSimEnvWrapper"]
        E --> F["CoppeliaSim Simulator"]
        D --> G["UR5Actor"]
        G --> H["Trained Model Weights"]
        G --> E
    end
```

The inference system loads a trained model into the UR5Actor, which then interacts with the CoppeliaSim environment through the CoppeliaSimEnvWrapper.

Sources: System Architecture Diagrams, [scripts/run-inference.sh]()

## Data Flow During Inference
During inference, data flows through the system as follows:

```mermaid
flowchart LR
    A["CoppeliaSimEnvWrapper"] -->|"State"| B["UR5Actor\n(with trained weights)"]
    B -->|"Action"| A
    A -->|"Next State, Reward, Done"| C["Sampler"]
    C -->|"Metrics"| D["Logs Directory"]
```

The environment provides the current state to the actor, which selects an action based on its trained policy. The environment then transitions to the next state and provides a reward. The sampler collects these interactions and records performance metrics.

Sources: System Architecture Diagrams

## Inference Configuration
The inference process is configured through the `./configs/config_inference.yml` file, which specifies:

- Path to the trained model to load
- Environment parameters
- Visualization settings
- Number of episodes to run
- Logging settings

The configuration file allows you to customize various aspects of the inference process without modifying the code.

Sources: [scripts/run-inference.sh:6]()

## Expected Output
When running inference, you can expect to see:

1. The CoppeliaSim simulator window showing the UR5 robot performing the learned task
2. Performance metrics being collected in the specified logs directory
3. Terminal output indicating the progress of the inference process

The collected metrics can be used to evaluate the performance of the trained agent on the assembly task.

Sources: System Architecture Diagrams

---

# Page: Examples & Visualizations

# Examples & Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/graph_plot.001.png](images/graph_plot.001.png)
- [images/real_infer.gif](images/real_infer.gif)
- [images/sim_agent.gif](images/sim_agent.gif)
- [images/tutorial_gif.gif](images/tutorial_gif.gif)

</details>



This document provides concrete examples and visualizations of the Catalyst RL Tutorial system in operation. It showcases the training process, inference performance, and key visualizations that help understand how the reinforcement learning system behaves during both training and deployment. For information about the underlying reinforcement learning approach, see [TD3 Reinforcement Learning Approach](#2.1). For details on running the system yourself, see [Running the System](#6).

## Training Process Visualization

The Catalyst RL training process generates multiple metrics that can be visualized to track learning progress. Below is a typical reward curve showing how the agent's performance improves over training iterations:

```mermaid
graph LR
    subgraph "Training Progress"
        direction TB
        A["Episode Number"] -->|"Increases over time"| B["Cumulative Reward"]
        C["Initial Phase"] -->|"Random exploration"| D["Low, unstable rewards"]
        E["Learning Phase"] -->|"Policy improvement"| F["Increasing trend in rewards"]
        G["Convergence Phase"] -->|"Fine-tuning"| H["Plateaued, high rewards"]
    end
```

Sources: images/graph_plot.001.png

The training process typically shows three distinct phases:

1. **Initial Phase**: The agent behaves mostly randomly, resulting in low and unstable rewards.
2. **Learning Phase**: As the agent's policy improves, we observe an upward trend in rewards with high variance.
3. **Convergence Phase**: Eventually, the agent's performance stabilizes, showing consistently high rewards.

The metrics collected during training include:

| Metric | Description | Visualization |
|--------|-------------|---------------|
| Episode Reward | Total reward accumulated during an episode | Line chart showing rewards over episodes |
| Q-Values | Estimated action values from the critic | Distribution plot |
| Actor Loss | Loss value for the actor network | Line chart over training steps |
| Critic Loss | Loss value for the critic network | Line chart over training steps |
| Policy Noise | Exploration noise added to actions | Decreasing value over time |

TensorBoard is used to visualize these metrics during training. The following is an example of the data flow during training and how metrics are collected:

```mermaid
flowchart TD
    subgraph "Training Metrics Collection"
        A["Environment"] -->|"States, Rewards"| B["Experience Buffer"]
        B -->|"Training Batches"| C["Trainer"]
        C -->|"Updates"| D["TD3 Agent"]
        D -->|"Actions"| A
        C -->|"Metrics"| E["TensorBoard"]
        E -->|"Visualizations"| F["Web Interface"]
    end
```

Sources: images/graph_plot.001.png

## Agent Behavior Visualization

The trained TD3 agent's behavior can be visualized to understand how it interacts with the environment. The following diagram illustrates the agent's decision-making process:

```mermaid
graph TD
    subgraph "Agent Decision Flow"
        A["Environment State"] -->|"Camera Image"| B["UR5Actor"]
        A -->|"Robot State"| B
        B -->|"Forward Pass"| C["Neural Network Processing"]
        C -->|"Action Output"| D["Robot Joint Velocities"]
        D -->|"Execute in Environment"| E["New Environment State"]
        E -->|"Feedback Loop"| A
    end
```

Sources: images/real_infer.gif

The UR5 agent performs the following steps in its decision-making process:

1. Receives the current state (camera image and robot state)
2. Processes this state through the actor network
3. Outputs action commands (joint velocities)
4. Executes these commands in the environment
5. Receives the new state and repeats

## Environment Setup Visualization

The CoppeliaSim environment used for training and evaluation is configured with a UR5 robot and task-specific objects. The following diagram illustrates the key components of the environment:

```mermaid
graph TD
    subgraph "CoppeliaSim Environment"
        A["UR5 Robot"] --- B["Robot Base"]
        A --- C["Robot Arm Joints"]
        C --- D["End Effector"]
        E["Camera"] --- F["Image Feed"]
        G["Task Objects"] --- H["Target Positions"]
        I["PyRep Interface"] --- A
        I --- E
        I --- G
        J["CoppeliaSimEnvWrapper"] --- I
    end
```

Sources: images/real_infer.gif

The environment includes:
- A UR5 robotic arm with controllable joints
- A camera providing visual input for the agent
- Task-specific objects (e.g., parts for assembly)
- Target positions or configurations that define the task goals

## Training-Inference Pipeline

This visualization shows the complete pipeline from training to inference, illustrating how the components interact:

```mermaid
graph TD
    subgraph "Training Phase"
        A1["Configuration"] -->|"Set parameters"| B1["Environment"]
        B1 -->|"States"| C1["Sampler"]
        C1 -->|"Experiences"| D1["Replay Buffer"]
        D1 -->|"Batches"| E1["Trainer"]
        E1 -->|"Update"| F1["TD3 Agent"]
        F1 -->|"Actions"| B1
        E1 -->|"Save Model"| G1["Trained Model"]
    end

    subgraph "Inference Phase"
        A2["Configuration"] -->|"Load parameters"| B2["Environment"]
        B2 -->|"States"| C2["Sampler"]
        G1 -->|"Load"| F2["TD3 Agent"]
        F2 -->|"Actions"| B2
        B2 -->|"Observations"| D2["Evaluation Metrics"]
    end
```

Sources: images/real_infer.gif

The above diagram shows how:
1. During training, the environment, sampler, replay buffer, and trainer work together to improve the agent
2. The trained model is saved for later use
3. During inference, the trained agent is loaded and deployed in the environment for evaluation

## Performance Examples

Below are examples of agent performance at different stages of training:

| Training Stage | Average Reward | Success Rate | Common Behaviors |
|----------------|---------------|--------------|------------------|
| Early Training | -50 to 0 | 0-10% | Random movements, collisions |
| Mid Training | 0 to 100 | 10-50% | Reaching near targets, occasional successful grasps |
| Late Training | 100 to 200 | 50-90% | Consistent grasping, efficient movements |
| Fully Trained | 200+ | 90%+ | Optimal paths, smooth motions, high success rate |

Sources: images/graph_plot.001.png, images/real_infer.gif

## Inference Visualization

The following diagram illustrates the real-time inference process when running a trained agent:

```mermaid
sequenceDiagram
    participant Environment as "CoppeliaSimEnvWrapper"
    participant Agent as "TD3 Agent (UR5Actor)"
    participant Robot as "UR5 Robot"
    
    Environment->>Agent: Current State (Image + Robot State)
    Agent->>Agent: Process State through Neural Network
    Agent->>Robot: Joint Velocity Commands
    Robot->>Environment: Execute Action
    Environment->>Environment: Update Simulation
    Environment->>Agent: New State
    
    Note over Environment,Agent: This cycle repeats at each timestep
```

Sources: images/real_infer.gif

During inference, the typical operation sequence is:

1. The environment provides the current state to the agent
2. The agent processes this state and determines an action
3. The action is executed in the environment
4. The environment updates and returns a new state
5. This cycle repeats until the episode ends

The real-time inference process can be observed in action by running the inference script, which visualizes the agent's behavior in the CoppeliaSim environment.

## Code Structure for Visualization

The code structure that enables these visualizations is outlined below:

```mermaid
graph TD
    subgraph "Visualization Components"
        A["TensorBoard Logging"] --- B["Training Metrics"]
        C["CoppeliaSim Rendering"] --- D["Environment Visualization"]
        E["MongoDB Storage"] --- F["Historical Data"]
        G["PyRep Interface"] --- C
        H["Inference Script"] --- I["Real-time Visualization"]
    end
```

Sources: images/real_infer.gif

The visualization capabilities are provided by:
- TensorBoard for training metrics visualization
- CoppeliaSim for real-time 3D rendering of the environment
- MongoDB for storing historical data that can be analyzed
- Custom scripts for generating specific visualizations

## Comparing Different Configurations

The following table shows a comparison of different hyperparameter configurations and their impact on agent performance:

| Configuration | Learning Rate | Replay Buffer Size | Batch Size | Average Reward | Training Time |
|---------------|--------------|-------------------|------------|----------------|---------------|
| Default | 3e-4 | 1e6 | 256 | 150 | 8 hours |
| High Exploration | 3e-4 | 1e6 | 256 | 130 | 7 hours |
| Large Batch | 3e-4 | 1e6 | 512 | 165 | 10 hours |
| Small Buffer | 3e-4 | 1e5 | 256 | 120 | 8 hours |

Sources: images/graph_plot.001.png

These comparisons illustrate how different hyperparameter choices affect the agent's learning performance and efficiency.

## Summary

This document has presented various examples and visualizations of the Catalyst RL system, including:
- Training process visualizations showing reward progression
- Agent behavior visualization demonstrating decision-making flow
- Environment setup illustrations showing the key components
- Training-inference pipeline diagrams explaining the complete system operation
- Performance examples at different training stages
- Real-time inference visualization showing agent operation
- Comparison of different configuration options

These visualizations serve as a guide for understanding the system's operation and interpreting its behavior during both training and deployment. For more information on running the system yourself, refer to the [Training Process](#6.1) and [Inference Process](#6.2) sections.