# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces the Autonomous Driving in CARLA using Deep Reinforcement Learning repository, a comprehensive implementation that combines state-of-the-art deep reinforcement learning algorithms with the CARLA urban driving simulator to create end-to-end autonomous driving capabilities.

## Purpose and Scope

This repository implements an end-to-end solution for autonomous driving that can:
- Process visual observations from a simulated environment
- Make driving decisions using reinforcement learning algorithms
- Control a vehicle within the CARLA simulator
- Avoid obstacles and navigate roads safely

The system supports two primary approaches:
- Continuous action space control using Variational Autoencoder (VAE) + Proximal Policy Optimization (PPO)
- Discrete action space control using Dueling Deep Q-Network (DDQN)

For detailed information about system architecture, see [System Architecture](#2). For installation instructions, see [Installation and Setup](#3).

Sources: [README.md:1-19]()

## System Overview

The system consists of several integrated components working together to enable autonomous driving capabilities:

```mermaid
flowchart TD
    subgraph "Core Components"
        VAE["Variational Autoencoder (VAE)"]
        PPO["Proximal Policy Optimization (PPO)"]
        DDQN["Dueling Deep Q-Network (DDQN)"]
        Env["CARLA Environment"]
    end
    
    subgraph "Driver Scripts"
        ContinuousDriver["continuous_driver.py"]
        DiscreteDriver["discrete_driver.py"]
    end
    
    subgraph "CARLA Simulator"
        World["Virtual World"]
        Vehicle["Agent Vehicle"]
        Sensors["Cameras & Sensors"]
    end
    
    ContinuousDriver --> VAE
    ContinuousDriver --> PPO
    ContinuousDriver --> Env
    
    DiscreteDriver --> VAE
    DiscreteDriver --> DDQN
    DiscreteDriver --> Env
    
    Env --> World
    Env --> Vehicle
    Env --> Sensors
    
    Sensors --> VAE
    VAE --> PPO
    VAE --> DDQN
    
    PPO --> Vehicle
    DDQN --> Vehicle
```

**Diagram: High-level system architecture showing main components and their interactions**

Sources: [README.md:43-52](), [README.md:107-112]()

## Key Components

### 1. CARLA Simulation Environment

The system uses CARLA (version 0.9.8), an open-source urban driving simulator, to create a realistic environment for training and testing autonomous driving agents. The environment provides:

- Realistic urban settings (primarily Town02 and Town07)
- Various sensors (cameras, collision detectors)
- Vehicle physics
- Traffic and pedestrians

### 2. Variational Autoencoder (VAE)

The VAE processes high-dimensional visual input (160x80 semantically segmented images) from the CARLA environment and compresses them into a lower-dimensional latent space representation. This compression helps the reinforcement learning algorithms learn more efficiently by reducing the input dimensionality.

```mermaid
flowchart LR
    subgraph "VAE Architecture"
        direction LR
        Input["Input Image\n(160x80x3)"] --> Encoder
        Encoder --> LatentSpace["Latent Space\n(Low Dimension)"]
        LatentSpace --> Decoder
        Decoder --> Output["Reconstructed Image\n(160x80x3)"]
    end
    
    subgraph "Training Process"
        direction TB
        DriveData["Collected Images\n(12,000 samples)"] --> VAETrain["VAE Training"]
        VAETrain --> FrozenVAE["Frozen VAE Weights\nfor RL Training"]
    end
```

**Diagram: VAE architecture and training process**

Sources: [README.md:91-104]()

### 3. Reinforcement Learning Agents

The system implements two types of reinforcement learning agents:

#### a. Proximal Policy Optimization (PPO)

- Used for continuous action spaces
- On-policy algorithm
- Learns to navigate routes and avoid obstacles
- Receives encoded state representations from the VAE

#### b. Dueling Deep Q-Network (DDQN)

- Used for discrete action spaces
- Off-policy algorithm
- Currently marked as "work in progress" in the repository

Sources: [README.md:56-80](), [README.md:115-136]()

## Training and Inference Pipeline

The following diagram illustrates how data flows through the system during training and inference:

```mermaid
flowchart LR
    subgraph "CARLA Simulator"
        CarlaSim["CARLA Server"]
        Sensors["Camera Sensors"]
        Vehicle["Agent Vehicle"]
    end
    
    subgraph "Data Processing"
        Images["Raw Images\n(160x80x3)"]
        VAEEncoder["VAE Encoder\n(vae.py)"]
        LatentRep["Latent Representation"]
    end
    
    subgraph "Decision Making"
        PPOAgent["PPO Agent\n(agent.py)"]
        Actions["Continuous Actions\n(Steering, Throttle, Brake)"]
    end
    
    subgraph "Environment Feedback"
        Reward["Reward Calculation"]
        NewState["New State"]
        CollisionData["Collision Data"]
    end
    
    CarlaSim --> Sensors
    Sensors --> Images
    Images --> VAEEncoder
    VAEEncoder --> LatentRep
    LatentRep --> PPOAgent
    PPOAgent --> Actions
    Actions --> Vehicle
    Vehicle --> Reward
    Vehicle --> NewState
    Vehicle --> CollisionData
    Reward --> PPOAgent
    NewState --> Images
    CollisionData --> Reward
```

**Diagram: Training and inference pipeline showing data flow between components**

Sources: [README.md:107-112](), [simulation/environment.py](), [simulation/sensors.py]()

## Repository Structure

The repository is organized into several key directories and files:

| Component | File/Directory | Description |
|-----------|----------------|-------------|
| Driver Scripts | `continuous_driver.py` | Main entry point for training/testing PPO agent (continuous actions) |
| | `discrete_driver.py` | Main entry point for training/testing DDQN agent (discrete actions) |
| Environment | `simulation/environment.py` | Core environment class with gym-inspired structure |
| | `simulation/connection.py` | Handles connection to CARLA server |
| | `simulation/sensors.py` | Implements sensor classes (camera, collision) |
| | `simulation/settings.py` | Environment configuration settings |
| VAE | `autoencoder/` | VAE implementation for state representation |
| | `encoder_init.py` | Script to use the trained encoder for latent space conversion |
| PPO | `networks/on_policy/agent.py` | PPO agent implementation |
| | `networks/on_policy/ppo.py` | PPO network architecture |
| DDQN | `networks/off_policy/ddqn/` | DDQN implementation (work in progress) |
| Configuration | `parameters.py` | Hyperparameters for all components |
| Models | `preTrained_models/` | Pre-trained model weights |
| | `checkpoints/` | Training checkpoints |
| Logs | `runs/` | Tensorboard logs |
| | `logs/` | Training metrics |

Sources: [README.md:115-136]()

## Getting Started

To use this repository, you need to:

1. Install CARLA simulator (v0.9.8) with additional maps
2. Set up the Python environment with required dependencies
3. Run the driver scripts to train or test models

For detailed setup instructions, see [Installation and Setup](#3).

For information on training new agents or using pre-trained models, see [Training and Evaluation](#10).

Sources: [README.md:22-42](), [README.md:56-80]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)

</details>



This document describes the high-level architecture of the autonomous driving system implemented in this repository. The system leverages deep reinforcement learning to control a vehicle in the CARLA simulator, with a focus on autonomous navigation and collision avoidance through semantically segmented image processing.

For specific details on individual pipeline implementations, see [VAE + PPO Pipeline](#2.1) for continuous control and [DDQN Pipeline](#2.2) for discrete control.

## Core Architecture Overview

```mermaid
graph TD
    subgraph "Entry Points"
        CD["continuous_driver.py"]
        DD["discrete_driver.py"]
    end
    
    subgraph "Simulation Layer"
        CE["CarlaEnvironment"]
        CC["ClientConnection"]
        CS["Sensors"]
        SS["Settings"]
    end
    
    subgraph "Perception"
        ES["EncodeState"]
        VAE["VariationalAutoencoder"]
    end
    
    subgraph "RL Agents"
        PPO["PPOAgent"]
        DDQN["DQNAgent"]
    end
    
    subgraph "External"
        CARLA["CARLA Simulator"]
    end
    
    CD --> CE
    CD --> ES
    CD --> PPO
    
    DD --> CE
    DD --> ES
    DD --> DDQN
    
    CE --> CC
    CE --> CS
    CE --> SS
    
    CC --> CARLA
    CS --> CARLA
    
    ES --> VAE
    
    PPO --> CE
    DDQN --> CE
```

The system architecture consists of four main components:

1. **Entry Points**: Driver scripts that serve as entry points for training or testing the autonomous agent with either continuous or discrete action spaces
2. **Simulation Layer**: Interfaces with the CARLA simulator, manages sensors, and provides a gym-like API
3. **Perception**: Processes raw sensor data into a compact latent representation
4. **RL Agents**: Implements reinforcement learning algorithms to control the vehicle

Sources: [continuous_driver.py:20-119](), [discrete_driver.py:21-107]()

## Component Details

### Driver Scripts

The driver scripts serve as the entry points to the system:

- **continuous_driver.py**: Orchestrates training and testing for the continuous action space using PPO
- **discrete_driver.py**: Orchestrates training and testing for the discrete action space using DDQN

Both driver scripts follow a similar structure:
1. Parse command line arguments
2. Set up logging and connections to the CARLA simulator
3. Initialize the environment, encoder, and agent
4. Run the training or testing loop

```mermaid
flowchart TD
    subgraph "CommandLine"
        Args["parse_args()"]
    end
    
    subgraph "Initialization"
        Connect["ClientConnection.setup()"]
        EnvSetup["CarlaEnvironment()"]
        EncodeSetup["EncodeState(LATENT_DIM)"]
        AgentSetup["PPOAgent/DQNAgent"]
    end
    
    subgraph "MainLoop"
        Reset["env.reset()"]
        Process["encode.process(observation)"]
        GetAction["agent.get_action()"]
        Step["env.step(action)"]
        Learn["agent.learn()"]
    end
    
    Args --> Connect
    Connect --> EnvSetup
    EnvSetup --> EncodeSetup
    EncodeSetup --> AgentSetup
    
    AgentSetup --> Reset
    Reset --> Process
    Process --> GetAction
    GetAction --> Step
    Step --> Process
    Process --> Learn
```

Sources: [continuous_driver.py:47-201](), [discrete_driver.py:40-178]()

### Simulation Environment

The simulation environment provides an interface to the CARLA simulator:

```mermaid
classDiagram
    class CarlaEnvironment {
        +reset()
        +step(action)
        +create_pedestrians()
        +set_other_vehicles()
    }
    
    class ClientConnection {
        +setup()
    }
    
    class CameraSensor {
        +front_camera
    }
    
    class CollisionSensor {
        +collision_data
    }
    
    CarlaEnvironment --> ClientConnection: uses
    CarlaEnvironment --> CameraSensor: uses
    CarlaEnvironment --> CollisionSensor: uses
```

- **CarlaEnvironment**: Main environment class that provides a gym-like interface for the RL agents
- **ClientConnection**: Handles connection to the CARLA server
- **Sensors**: Manages sensors (camera, collision) for perceiving the environment
- **Settings**: Configures the simulation parameters

The environment follows the OpenAI Gym interface with `reset()` and `step()` methods, making it compatible with standard RL algorithms.

Sources: [simulation/environment.py](), [simulation/connection.py](), [simulation/sensors.py](), [simulation/settings.py]()

### Perception System

The perception system processes raw sensor data into a format suitable for the RL agents:

```mermaid
flowchart TD
    RawImage["Raw Camera Image\n(160x80x3)"]
    EncodeState["EncodeState.process()"]
    VAEEncoder["VAE Encoder"]
    LatentVector["Latent Vector\n(LATENT_DIM=32)"]
    
    RawImage --> EncodeState
    EncodeState --> VAEEncoder
    VAEEncoder --> LatentVector
```

- **EncodeState**: Processes raw camera images before encoding
- **VariationalAutoencoder**: Compresses high-dimensional visual inputs into a low-dimensional latent space

The VAE is a critical component that enables efficient learning by reducing the input dimensionality from 38,400 (160×80×3) to just 32 features.

Sources: [encoder_init.py](), [autoencoder/vae.py](), [README.md:91-104]()

### Reinforcement Learning Agents

Two different reinforcement learning approaches are implemented:

```mermaid
classDiagram
    class PPOAgent {
        +get_action()
        +learn()
        +save()
        +load()
        +decay_action_std()
    }
    
    class DQNAgent {
        +get_action()
        +learn()
        +save_model()
        +load_model()
        +save_transition()
    }
    
    class ActorCritic {
        +forward()
        +get_action_and_log_prob()
        +evaluate()
    }
    
    class DuelingDQNetwork {
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    PPOAgent --> ActorCritic: uses
    DQNAgent --> DuelingDQNetwork: uses
```

- **PPOAgent**: Implements Proximal Policy Optimization for continuous action spaces
- **DQNAgent**: Implements Dueling Deep Q-Network for discrete action spaces

Sources: [networks/on_policy/ppo/agent.py](), [networks/off_policy/ddqn/agent.py]()

## Training Data Flow

The following diagram illustrates the data flow through the system during training:

```mermaid
flowchart TD
    subgraph "CARLA"
        Vehicle["Agent Vehicle"]
        Sensors["Camera & Collision Sensors"]
    end
    
    subgraph "Environment"
        Step["env.step(action)"]
        Reset["env.reset()"]
        Reward["Reward Calculation"]
    end
    
    subgraph "Perception"
        RawObs["Raw RGB Image"]
        Encode["encode.process()"]
        Latent["Latent State (32-dim)"]
    end
    
    subgraph "Agent"
        GetAction["agent.get_action()"]
        Action["Vehicle Control Actions"]
        Learn["agent.learn()"]
        Memory["Experience Memory"]
    end
    
    Sensors --> RawObs
    RawObs --> Encode
    Encode --> Latent
    
    Latent --> GetAction
    GetAction --> Action
    Action --> Step
    Step --> Vehicle
    
    Vehicle --> Sensors
    Step --> Reward
    
    Latent --> Memory
    Action --> Memory
    Reward --> Memory
    
    Memory --> Learn
    Learn --> GetAction
```

The data flow follows these steps:

1. The CARLA simulator provides raw sensor data (RGB images) through sensors
2. The `EncodeState.process()` method passes this data to the VAE encoder
3. The VAE encoder compresses the data into a latent representation
4. The RL agent processes this latent representation to select actions
5. Actions are sent back to the simulator to control the vehicle
6. The environment calculates rewards based on driving performance
7. The agent stores experiences and periodically updates its policy

Sources: [continuous_driver.py:147-201](), [discrete_driver.py:130-178]()

## Algorithm-Specific Pipelines

### Continuous Action Pipeline (PPO)

```mermaid
flowchart TD
    subgraph "Input"
        CameraInput["Camera RGB Input"]
        EncodedState["VAE Encoded State"]
    end
    
    subgraph "PPOAgent"
        Policy["Actor Network"]
        Value["Critic Network"]
        ActionDist["Action Distribution"]
    end
    
    subgraph "Control"
        ContActions["Continuous Actions\n(Steering, Throttle, Brake)"]
    end
    
    subgraph "Training"
        PPOMemory["agent.memory"]
        PolicyUpdate["PPO Policy Update"]
    end
    
    CameraInput --> EncodedState
    EncodedState --> Policy
    EncodedState --> Value
    
    Policy --> ActionDist
    ActionDist --> ContActions
    
    Value --> PPOMemory
    ContActions --> PPOMemory
    
    PPOMemory --> PolicyUpdate
    PolicyUpdate --> Policy
    PolicyUpdate --> Value
```

The PPO pipeline uses continuous action spaces for fine-grained vehicle control:

1. The VAE encoder produces a latent state representation from camera input
2. The PPO agent's actor network outputs parameters of a probability distribution over actions
3. Actions are sampled from this distribution and applied to control the vehicle
4. Experiences are stored and used for batch updates with the PPO objective

Sources: [continuous_driver.py:147-201](), [networks/on_policy/ppo/agent.py]()

### Discrete Action Pipeline (DDQN)

```mermaid
flowchart TD
    subgraph "Input"
        CameraInput["Camera RGB Input"]
        EncodedState["VAE Encoded State"]
    end
    
    subgraph "DQNAgent"
        QNetwork["Dueling Q-Network"]
        EpsGreedy["Epsilon-Greedy Selection"]
    end
    
    subgraph "Control"
        DiscActions["Discrete Actions\n(7 Predefined Commands)"]
    end
    
    subgraph "Training"
        Buffer["Replay Buffer"]
        TargetNet["Target Network"]
        QUpdate["Q-Learning Update"]
    end
    
    CameraInput --> EncodedState
    EncodedState --> QNetwork
    QNetwork --> EpsGreedy
    EpsGreedy --> DiscActions
    
    EncodedState --> Buffer
    DiscActions --> Buffer
    
    Buffer --> QUpdate
    QUpdate --> QNetwork
    QUpdate --> TargetNet
```

The DDQN pipeline uses discrete action spaces with 7 predefined commands:

1. The VAE encoder produces a latent state representation from camera input
2. The DQN agent's Q-network estimates action values for each discrete action
3. Actions are selected using an epsilon-greedy policy with decaying exploration
4. Experiences are stored in a replay buffer for off-policy learning
5. Network updates are performed using the dueling DQN architecture

Sources: [discrete_driver.py:117-178](), [networks/off_policy/ddqn/agent.py]()

## System-Environment Interaction

The following sequence diagram illustrates how components interact during a typical training episode:

```mermaid
sequenceDiagram
    participant Driver as "Driver Script"
    participant Env as "CarlaEnvironment"
    participant Encoder as "EncodeState"
    participant Agent as "RL Agent"
    
    Driver->>Env: reset()
    Env-->>Driver: initial_observation
    
    Driver->>Encoder: process(observation)
    Encoder-->>Driver: latent_state
    
    loop Until episode ends
        Driver->>Agent: get_action(latent_state)
        Agent-->>Driver: action
        
        Driver->>Env: step(action)
        Env-->>Driver: next_observation, reward, done, info
        
        Driver->>Encoder: process(next_observation)
        Encoder-->>Driver: next_latent_state
        
        Driver->>Agent: store experience
        
        alt done == True
            break
        end
    end
    
    Driver->>Agent: learn()
```

This sequence shows the interaction flow for both continuous and discrete action spaces:
1. The driver script initializes an episode by resetting the environment
2. Observations are processed through the EncodeState/VAE pipeline
3. The agent selects actions based on the latent state
4. Actions are applied to the environment, which returns the next state and reward
5. The process repeats until the episode ends
6. The agent periodically learns from collected experiences

Sources: [continuous_driver.py:154-166](), [discrete_driver.py:148-158]()

## Key Files and Their Roles

| File | Description |
|------|-------------|
| continuous_driver.py | Entry point for continuous action space (PPO) |
| discrete_driver.py | Entry point for discrete action space (DDQN) |
| encoder_init.py | Initializes the VAE encoder for state representation |
| parameters.py | Defines hyperparameters for all components |
| simulation/connection.py | Handles connection to CARLA server |
| simulation/environment.py | Implements the main environment class |
| simulation/sensors.py | Manages sensors for perception |
| simulation/settings.py | Configures simulation settings |
| networks/on_policy/ppo/agent.py | Implements the PPO agent |
| networks/off_policy/ddqn/agent.py | Implements the DDQN agent |
| autoencoder/vae.py | Implements the variational autoencoder |

Sources: [README.md:117-136]()

---

# Page: VAE + PPO Pipeline

# VAE + PPO Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoencoder/vae.py](autoencoder/vae.py)
- [networks/on_policy/ppo/agent.py](networks/on_policy/ppo/agent.py)

</details>



## Purpose and Scope

This document describes the Variational Autoencoder (VAE) and Proximal Policy Optimization (PPO) pipeline implemented in the autonomous driving system. This pipeline combines perception capabilities of a VAE with reinforcement learning decision-making via PPO to create an end-to-end solution for autonomous driving in the CARLA simulator. For information about the alternative DDQN approach, see [DDQN Pipeline](#2.2).

The VAE + PPO pipeline addresses two key challenges in autonomous driving:
1. Dimensionality reduction of high-dimensional visual inputs (using VAE)
2. Continuous control policy learning in complex environments (using PPO)

Sources: [README.md:42-53]()

## Overall Pipeline Architecture

The diagram below shows the architecture of the VAE + PPO pipeline:

```mermaid
flowchart LR
    subgraph "Perception"
        RawObs["Raw Semantic\nSegmentation Image\n(160×80×3)"] --> VAE["VariationalAutoencoder\n(vae.py)"]
        VAE --> LatentState["Latent State\n(Dimension: 100)"]
    end
    
    subgraph "Decision Making"
        LatentState --> PPOAgent["PPOAgent\n(agent.py)"]
        PPOAgent --> ActorCritic["ActorCritic\n(actor-critic network)"]
        ActorCritic --> ActionDist["Action\nDistribution"]
        ActionDist --> Action["Selected Action\n(Steering, Throttle)"]
    end
    
    subgraph "Environment Interaction"
        Action --> CARLA["CARLA\nSimulator"]
        CARLA --> Reward["Reward\nCalculation"]
        CARLA --> RawObs
        Reward --> PPOAgent
    end
```

Sources: [README.md:107-112](), [networks/on_policy/ppo/agent.py:28-149](), [autoencoder/vae.py:25-45]()

## Variational Autoencoder (VAE)

The VAE serves as the perception component of the pipeline, compressing high-dimensional semantic segmentation images from CARLA into a low-dimensional latent space that can be more easily processed by the reinforcement learning algorithm.

### VAE Architecture

```mermaid
flowchart LR
    subgraph "VariationalAutoencoder (vae.py)"
        Input["Input\n(160×80×3)"] --> Encoder["VariationalEncoder"]
        Encoder --> Latent["Latent Space\n(z ~ N(μ,σ))"]
        Latent --> Decoder["Decoder"]
        Decoder --> Output["Reconstructed\nImage (160×80×3)"]
    end
    
    subgraph "Training"
        Output --> LossFunction["Loss = Reconstruction Loss + KL Divergence"]
        LossFunction --> BackProp["Backpropagation"]
        BackProp --> Encoder
    end
    
    subgraph "Inference"
        EncodeState["EncodeState\n(encoder_init.py)"] --> Encoder
        Latent --> PPO["PPO Agent"]
    end
```

The VAE is implemented in `autoencoder/vae.py` and consists of:

1. **Encoder**: Compresses the input image into the latent space
2. **Latent Space**: A compressed representation (dimension: 95-100) of the input
3. **Decoder**: Reconstructs the original image from the latent space

During training, the VAE minimizes a loss function that includes:
- Reconstruction loss (how well the output matches the input)
- KL divergence (ensures the latent space follows a normal distribution)

During inference, only the encoder is used to create the latent space representation for the PPO agent.

Sources: [autoencoder/vae.py:25-45](), [README.md:91-104]()

## Proximal Policy Optimization (PPO) Agent

The PPO agent is responsible for learning the driving policy using the compressed state representation from the VAE.

### PPO Architecture and Components

```mermaid
classDiagram
    class PPOAgent {
        +Buffer memory
        +ActorCritic policy
        +ActorCritic old_policy
        +get_action(obs, train)
        +learn()
        +save()
        +load()
    }
    
    class Buffer {
        +List observation
        +List actions
        +List log_probs
        +List rewards
        +List dones
        +clear()
    }
    
    class ActorCritic {
        +Actor actor
        +Critic critic
        +get_action_and_log_prob(state)
        +evaluate(state, action)
    }
    
    PPOAgent --> Buffer : uses
    PPOAgent --> ActorCritic : contains
    PPOAgent ..> EncodeState : uses
```

The PPO implementation includes:

1. **Buffer**: Stores experiences (observations, actions, log probabilities, rewards, dones) for batch updates
2. **ActorCritic**: Contains both actor and critic networks
   - Actor: Outputs action distribution (policy)
   - Critic: Estimates value function (V(s))
3. **Optimization**: Updates policy using clipped objective function

Sources: [networks/on_policy/ppo/agent.py:12-27](), [networks/on_policy/ppo/agent.py:28-149]()

### PPO Training Process

```mermaid
flowchart TD
    subgraph "Collect Experiences"
        State["State\n(Latent Vector)"] --> GetAction["get_action()"]
        GetAction --> Action["Action\n(Steering, Throttle)"]
        Action --> Env["CARLA Environment"]
        Env --> Reward["Reward"]
        Env --> NextState["Next State"]
        Reward --> Buffer["Experience Buffer"]
        Action --> Buffer
        State --> Buffer
    end
    
    subgraph "Policy Update"
        Buffer --> CalculateReturns["Calculate Returns\n(with discount factor γ)"]
        CalculateReturns --> NormalizeReturns["Normalize Returns"]
        NormalizeReturns --> ComputeAdvantage["Compute Advantage\n(Returns - Value)"]
        ComputeAdvantage --> ClippedObjective["Clipped Objective\nFunction"]
        ClippedObjective --> OptimizePolicy["Optimize Policy\n(multiple epochs)"]
        OptimizePolicy --> UpdateOldPolicy["Update Old Policy"]
        UpdateOldPolicy --> ClearBuffer["Clear Buffer"]
    end
```

The PPO training process consists of two main phases:
1. **Experience Collection**: The agent interacts with the environment to collect experiences
2. **Policy Update**: The agent updates its policy based on the collected experiences

The policy update uses a clipped objective function to prevent large policy updates, making the training more stable.

Sources: [networks/on_policy/ppo/agent.py:82-130]()

## Integration of VAE and PPO

The VAE and PPO are integrated through the `EncodeState` class, which uses the pre-trained VAE encoder to transform raw observations into latent representations for the PPO agent.

```mermaid
sequenceDiagram
    participant CARLA as "CARLA Simulator"
    participant VAE as "VAE Encoder"
    participant PPO as "PPO Agent"
    participant Vehicle as "Vehicle Control"
    
    CARLA->>VAE: Raw Semantic Segmentation Image
    VAE->>PPO: Encoded Latent State
    PPO->>PPO: Select Action using Policy
    PPO->>Vehicle: Apply Action (Steering, Throttle)
    Vehicle->>CARLA: Vehicle Movement
    CARLA->>PPO: Reward Signal
    PPO->>PPO: Update Policy (if training)
```

Key integration points:
1. The `PPOAgent` initializes an `EncodeState` instance with the specified latent dimension
2. During action selection, the raw observation is first encoded into a latent vector
3. The PPO agent uses this latent vector to select actions based on its policy
4. During training, the latent vectors are stored in the buffer along with actions, rewards, etc.

Sources: [networks/on_policy/ppo/agent.py:39](), [README.md:107-112]()

## Implementation Details

### Key Classes and Components

| Component | File | Description |
|-----------|------|-------------|
| `VariationalAutoencoder` | `autoencoder/vae.py` | Main VAE class that combines encoder and decoder |
| `VariationalEncoder` | Referenced in `vae.py` | Encodes images into latent space |
| `Decoder` | Referenced in `vae.py` | Reconstructs images from latent space |
| `EncodeState` | `encoder_init.py` | Uses trained encoder during RL training/inference |
| `PPOAgent` | `networks/on_policy/ppo/agent.py` | Implements the PPO algorithm |
| `Buffer` | `networks/on_policy/ppo/agent.py` | Stores experiences for batch updates |
| `ActorCritic` | Referenced in `agent.py` | Policy network for PPO |

Sources: [autoencoder/vae.py:25-45](), [networks/on_policy/ppo/agent.py:12-27](), [networks/on_policy/ppo/agent.py:28-149]()

### Hyperparameters

The pipeline uses various hyperparameters that can be configured:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `LATENT_DIM` | 100 | Dimension of the latent space |
| `POLICY_CLIP` | Referenced as `self.clip` | Clipping parameter for PPO |
| `GAMMA` | Referenced as `self.gamma` | Discount factor for future rewards |
| `PPO_LEARNING_RATE` | Referenced as `self.lr` | Learning rate for PPO optimizer |
| `action_std_init` | 0.4 (default) | Initial standard deviation for action distribution |

Sources: [networks/on_policy/ppo/agent.py:34-38](), [autoencoder/vae.py:18-19]()

### Training Process

1. The VAE is pre-trained on a dataset of semantic segmentation images collected from the CARLA environment
2. The VAE's weights are frozen during RL training
3. The PPO agent is trained using the encoded states from the VAE
4. During training, the agent collects experiences and periodically updates its policy
5. The agent saves checkpoints that can be loaded for continued training or evaluation

Sources: [README.md:91-104](), [networks/on_policy/ppo/agent.py:132-149]()

## Performance Considerations

- The VAE significantly reduces the dimensionality of the input (from 160×80×3 = 38,400 to ~100 dimensions)
- Pre-training the VAE separately allows for more stable and efficient RL training
- The PPO algorithm provides good sample efficiency and training stability compared to other RL algorithms
- The action standard deviation can be decayed during training to encourage more precise control as training progresses

Sources: [networks/on_policy/ppo/agent.py:74-79](), [README.md:91-104]()

---

# Page: DDQN Pipeline

# DDQN Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [networks/off_policy/ddqn/agent.py](networks/off_policy/ddqn/agent.py)
- [networks/off_policy/ddqn/dueling_dqn.py](networks/off_policy/ddqn/dueling_dqn.py)
- [networks/off_policy/replay_buffer.py](networks/off_policy/replay_buffer.py)

</details>



This document explains the Dueling Deep Q-Network (DDQN) pipeline implemented for autonomous driving in the CARLA simulator. The DDQN implementation handles discrete action spaces, in contrast to the continuous action approach used by PPO (see [VAE + PPO Pipeline](#2.1)). This pipeline combines a Variational Autoencoder (VAE) for state encoding with a Dueling DQN architecture for reinforcement learning.

## 1. Overview

The DDQN pipeline uses a discrete action space approach for autonomous driving, where the agent selects from a fixed set of predefined actions rather than outputting continuous control values. This section explains how the pipeline is structured, how training proceeds, and the key components involved.

```mermaid
flowchart TD
    subgraph "CARLA Simulator"
        Vehicle["Agent Vehicle"]
        Sensors["Camera Sensors"]
    end
    
    subgraph "State Processing"
        RawImage["Raw Camera Input"]
        VAE["VAE Encoder"]
        LatentRep["Latent Representation"]
    end
    
    subgraph "DDQN Agent"
        EvalNetwork["Q-Network (Evaluation)"]
        TargetNetwork["Q-Network (Target)"]
        ReplayBuffer["Experience Replay Buffer"]
        ActionSelection["Action Selection"]
    end
    
    subgraph "Learning Process"
        BatchSampling["Batch Sampling"]
        LossCalculation["TD Error Calculation"]
        NetworkUpdate["Gradient Update"]
        TargetUpdate["Target Network Update"]
    end
    
    subgraph "Discrete Actions"
        Action["Selected Action (0-6)"]
        VehicleControl["Vehicle Control Commands"]
    end
    
    Sensors --> RawImage
    RawImage --> VAE
    VAE --> LatentRep
    LatentRep --> EvalNetwork
    EvalNetwork --> ActionSelection
    ActionSelection --> Action
    Action --> VehicleControl
    VehicleControl --> Vehicle
    
    Vehicle --> Sensors
    
    LatentRep --> ReplayBuffer
    Action --> ReplayBuffer
    ReplayBuffer --> BatchSampling
    BatchSampling --> LossCalculation
    LossCalculation --> NetworkUpdate
    NetworkUpdate --> EvalNetwork
    EvalNetwork -.-> TargetNetwork
    TargetNetwork --> LossCalculation
```

Sources: [discrete_driver.py:107-155](), [networks/off_policy/ddqn/agent.py:9-37]()

## 2. Dueling DQN Architecture

The DDQN pipeline uses a specialized neural network architecture called Dueling DQN that separates the representation of state values from the advantages of actions.

```mermaid
classDiagram
    class DuelingDQnetwork {
        +n_actions: int
        +checkpoint_file: string
        +Linear1: Sequential
        +V: Linear
        +A: Linear
        +optimizer: Adam
        +loss: MSELoss
        +device: torch.device
        +forward(x)
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class Sequential {
        +Linear(100, 256)
        +ReLU()
        +Linear(256, 128)
        +ReLU()
        +Linear(128, 64)
        +ReLU()
    }
    
    class ValueStream {
        +Linear(64, 1)
    }
    
    class AdvantageStream {
        +Linear(64, n_actions)
    }
    
    DuelingDQnetwork --> Sequential : "Shared Layers"
    DuelingDQnetwork --> ValueStream : "V"
    DuelingDQnetwork --> AdvantageStream : "A"
```

### 2.1 Network Structure

The Dueling DQN network consists of:

1. **Input Layer**: Accepts a 100-dimensional vector (95 from VAE encoding + 5 additional features)
2. **Shared Representation Layers**: A sequence of fully connected layers that extract features from the input
3. **Value Stream (V)**: A separate branch that estimates the value of being in a state
4. **Advantage Stream (A)**: A separate branch that estimates the advantage of each action

The forward pass combines these two streams to produce Q-values for each action:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s)))
```

This architecture allows the network to learn which states are valuable without having to learn the effect of each action for each state.

Sources: [networks/off_policy/ddqn/dueling_dqn.py:8-42]()

## 3. Agent Implementation

The `DQNAgent` class is the central component of the DDQN pipeline, responsible for:
- Selecting actions
- Storing experiences
- Managing the learning process
- Handling exploration/exploitation balance

```mermaid
classDiagram
    class DQNAgent {
        +gamma: float
        +alpha: float
        +epsilon: float
        +epsilon_end: float
        +action_space: list
        +mem_size: int
        +batch_size: int
        +train_step: int
        +replay_buffer: ReplayBuffer
        +q_network_eval: DuelingDQnetwork
        +q_network_target: DuelingDQnetwork
        +save_transition()
        +get_action()
        +decrese_epsilon()
        +save_model()
        +load_model()
        +learn()
    }
    
    class ReplayBuffer {
        +buffer_size: int
        +counter: int
        +state_memory: tensor
        +new_state_memory: tensor
        +action_memory: tensor
        +reward_memory: tensor
        +terminal_memory: tensor
        +save_transition()
        +sample_buffer()
    }
    
    class DuelingDQnetwork {
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    DQNAgent --> ReplayBuffer : "contains"
    DQNAgent --> DuelingDQnetwork : "contains eval network"
    DQNAgent --> DuelingDQnetwork : "contains target network"
```

### 3.1 Key Components

1. **Dual Network Architecture**: 
   - Evaluation Network (`q_network_eval`): Used for action selection and updated directly
   - Target Network (`q_network_target`): Used for stable target value calculation, updated periodically

2. **Epsilon-Greedy Exploration**:
   - Starts with high epsilon value (high exploration)
   - Gradually decreases to epsilon_end (more exploitation)
   - Balances exploring new actions vs. exploiting known good actions

3. **Replay Buffer**:
   - Stores transitions (state, action, reward, next_state, done)
   - Enables random sampling for training
   - Breaks temporal correlations in the data

Sources: [networks/off_policy/ddqn/agent.py](), [networks/off_policy/replay_buffer.py]()

## 4. Training Process

The training process for the DDQN pipeline is implemented in `discrete_driver.py` and follows these steps:

1. **Initialization**:
   - Set up hyperparameters and environment
   - Initialize the agent with networks and replay buffer
   - Load checkpoint if resuming training

2. **Episode Loop**:
   - Reset environment at the start of each episode
   - Encode raw observation using VAE
   - Select actions using epsilon-greedy policy
   - Execute action in environment
   - Store transition in replay buffer
   - Learn from sampled batch
   - Repeat until episode termination
   - Occasionally save model checkpoints

```mermaid
flowchart TD
    Start["Start Training"] --> Initialize["Initialize Agent & Environment"]
    Initialize --> ResetEnv["Reset Environment"]
    ResetEnv --> Observe["Get Observation"]
    Observe --> Encode["Encode State (VAE)"]
    Encode --> SelectAction["Select Action (ε-greedy)"]
    SelectAction --> ExecuteAction["Execute Action in CARLA"]
    ExecuteAction --> GetReward["Get Reward & Next State"]
    GetReward --> StoreTransition["Store in Replay Buffer"]
    StoreTransition --> CheckBufferSize["Buffer Size > Batch Size?"]
    CheckBufferSize -- "Yes" --> SampleBatch["Sample Random Batch"]
    CheckBufferSize -- "No" --> CheckDone["Episode Done?"]
    SampleBatch --> ComputeTargets["Compute Target Q-values"]
    ComputeTargets --> UpdateNetwork["Update Evaluation Network"]
    UpdateNetwork --> DecreaseEpsilon["Decrease Epsilon"]
    DecreaseEpsilon --> CheckUpdateTarget["Time to Update Target?"]
    CheckUpdateTarget -- "Yes" --> UpdateTarget["Update Target Network"]
    CheckUpdateTarget -- "No" --> CheckDone
    UpdateTarget --> CheckDone
    CheckDone -- "Yes" --> SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> NextEpisode["Next Episode"]
    NextEpisode --> ResetEnv
    CheckDone -- "No" --> Observe
```

### 4.1 Learning Algorithm

The learning process implemented in the `learn()` method:

1. Sample a batch of transitions from the replay buffer
2. Calculate current Q-values from the evaluation network
3. Calculate next-state Q-values from the target network
4. Compute target Q-values using the Bellman equation:
   ```
   Q_target = reward + gamma * max(Q_next)
   ```
5. Calculate loss between current and target Q-values
6. Update the evaluation network using gradient descent
7. Periodically copy weights from evaluation to target network

Sources: [networks/off_policy/ddqn/agent.py:52-81](), [discrete_driver.py:130-200]()

## 5. Discrete Action Space

The DDQN implementation uses a discrete action space with 7 possible actions, defined in `discrete_driver.py`:

```
n_actions = 7  # Car can only make 7 actions
```

These discrete actions are mapped to vehicle control commands in the `CarlaEnvironment` class when `continuous_action=False`.

The discrete action space provides several advantages:
- Simplifies the action selection problem
- Allows for easier exploration
- Can be more stable to train than continuous control

Sources: [discrete_driver.py:74]()

## 6. Integration with CARLA Environment

The DDQN pipeline interfaces with the CARLA simulator through the `CarlaEnvironment` class, with specific configuration for discrete actions:

```
env = CarlaEnvironment(client, world, town, continuous_action=False)
```

### 6.1 Observation Processing

Raw images from CARLA are processed through several steps:
1. Captured by camera sensors
2. Passed to the VAE encoder via `encode.process(observation)`
3. Transformed into a 95-dimensional latent vector
4. Combined with additional features for the DDQN input

### 6.2 Training Loop Integration

The main training loop in `discrete_driver.py` handles:
- Environment reset at episode start
- VAE encoding of observations
- Action selection and execution
- Experience collection
- Agent learning
- Logging and checkpointing

Sources: [discrete_driver.py:106-107](), [discrete_driver.py:141-142]()

## 7. Comparison with PPO Pipeline

The DDQN pipeline differs from the PPO pipeline ([VAE + PPO Pipeline](#2.1)) in several key ways:

| Feature | DDQN Pipeline | PPO Pipeline |
|---------|--------------|--------------|
| Action Space | Discrete (7 actions) | Continuous |
| Network Architecture | Dueling Q-networks | Actor-Critic |
| Learning Method | Off-policy with replay buffer | On-policy with trajectory collection |
| Exploration | Epsilon-greedy | Action distribution sampling |
| Memory Usage | Experience replay buffer | Trajectory memory |
| Update Frequency | Every step (if buffer has enough samples) | After collecting multiple trajectories |

The DDQN approach is well-suited for problems where the action space can be effectively discretized, as is the case with autonomous driving in a simplified control scheme.

Sources: [discrete_driver.py](), [continuous_driver.py]()

## 8. Conclusion

The DDQN pipeline provides a discrete-action approach to autonomous driving in CARLA. It combines a VAE encoder for state representation with a Dueling DQN architecture for reinforcement learning. The system uses epsilon-greedy exploration, experience replay, and periodic target network updates to enable stable and effective learning.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the autonomous driving system built on CARLA using deep reinforcement learning. You'll learn how to install all necessary components, configure your environment, and prepare the system for training and running autonomous agents.

For information about running the system once installed, see [Driver Scripts](#4). For details on CARLA simulation configuration, see [Simulation Environment](#5).

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

- **Operating System**: Windows or Linux (macOS is not officially supported by CARLA)
- **Python**: Version 3.7 or higher (64-bit)
- **Graphics Card**: NVIDIA GPU with at least 4GB VRAM (recommended for optimal performance)
- **RAM**: Minimum 8GB, 16GB or higher recommended
- **Storage**: At least 30GB of free disk space (CARLA + project)

Sources: [README.md:25-26]()

## Installation Overview

The installation process involves several key components that need to be set up in the correct order:

```mermaid
flowchart TD
    A["System Requirements Check"] --> B["CARLA Simulator Installation"]
    B --> C["Repository Setup"]
    C --> D["Virtual Environment Creation"]
    D --> E["Dependency Installation"]
    E --> F["Verification"]
    
    subgraph "CARLA Setup"
        B1["Download CARLA 0.9.8"] --> B2["Download Additional Maps"]
        B2 --> B3["Merge Map Files"]
    end
    
    subgraph "Dependency Management"
        E1["Install from requirements.txt"] --> E2["Install Poetry dependencies"]
    end
    
    B --> B1
    E --> E1
```

Sources: [README.md:28-32]()

## CARLA Simulator Installation

The system is built on CARLA 0.9.8, which needs to be installed before setting up the repository.

1. **Download CARLA 0.9.8** from the [official CARLA releases page](https://github.com/carla-simulator/carla/releases/tag/0.9.8).

2. **Download Additional Maps** package from the same release page.

3. **Merge map files**: Copy the contents from the Additional Maps directory to the main CARLA directory to ensure all required maps are available.

   ```
   # Directory structure should look like:
   CARLA_0.9.8/
   ├── CarlaUE4/
   ├── Engine/
   ├── Import/
   ├── PythonAPI/
   └── ... other files and directories
   ```

4. **Verify installation** by running the CARLA server:
   - On Windows: Double-click `CarlaUE4.exe`
   - On Linux: Run `./CarlaUE4.sh`

> **Important**: The project specifically uses Town02 and Town07 maps, so ensure these are properly installed with the Additional Maps package.

Sources: [README.md:22-26]()

## Repository Setup

After installing CARLA, set up the project repository:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning.git
   cd Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On Linux:
     ```bash
     source venv/bin/activate
     ```

Sources: [README.md:28-30]()

## Dependency Installation

The project uses both pip and Poetry for dependency management:

```mermaid
graph LR
    subgraph "Project Dependencies"
        A["Core Dependencies<br>(requirements.txt)"]
        B["Poetry Dependencies<br>(poetry/)"]
    end
    
    subgraph "Key Packages"
        C1["PyTorch"]
        C2["NumPy"]
        C3["CARLA Python API"]
        C4["Pygame"]
        C5["Pillow"]
        C6["Tensorboard"]
    end
    
    A --> C1
    A --> C2
    A --> C3
    A --> C4
    A --> C5
    B --> C6
```

1. **Install requirements.txt dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Poetry dependencies**:
   ```bash
   cd poetry/
   poetry update
   cd ..
   ```

Sources: [README.md:30-32](), [requirements.txt:1-5]()

## Project Structure

After installation, your project directory should have the following structure:

```mermaid
graph TD
    Root["Project Root"] --> A["autoencoder/"]
    Root --> B["carla/"]
    Root --> C["checkpoints/"]
    Root --> D["info/"]
    Root --> E["logs/"]
    Root --> F["networks/"]
    Root --> G["poetry/"]
    Root --> H["preTrained_models/"]
    Root --> I["runs/"]
    Root --> J["simulation/"]
    
    J --> J1["connection.py"]
    J --> J2["environment.py"]
    J --> J3["sensors.py"]
    J --> J4["settings.py"]
    
    Root --> K["continuous_driver.py"]
    Root --> L["discrete_driver.py"]
    Root --> M["encoder_init.py"]
    Root --> N["parameters.py"]
```

Sources: [README.md:115-135]()

## Configuration Verification

After completing the installation, verify that everything is working correctly:

1. **Start the CARLA server** first:
   - Navigate to your CARLA installation directory
   - Run `CarlaUE4.exe` (Windows) or `./CarlaUE4.sh` (Linux)

2. **Run a pre-trained agent** to verify the setup:
   ```bash
   python continuous_driver.py --exp-name=ppo --train=False
   ```

If the agent loads and begins navigating in the CARLA environment, your installation is successful.

Sources: [README.md:57-64]()

## Troubleshooting Common Issues

### CARLA Connection Errors

If you encounter connection errors with CARLA:

1. Ensure the CARLA server is running before launching any client scripts
2. Check if the correct CARLA version (0.9.8) is installed
3. Verify that the port settings in `simulation/connection.py` match your CARLA server configuration

### Python Version Conflicts

If you encounter Python version conflicts:

1. Verify you're using Python 3.7+ (64-bit)
2. Ensure your virtual environment is activated
3. Reinstall dependencies within the activated environment

### GPU/CUDA Issues

If you encounter GPU-related errors:

1. Verify your CUDA installation matches the PyTorch version requirements
2. Update your GPU drivers to the latest version
3. Set environment variable `FORCE_CPU=True` to run on CPU if GPU is unavailable

Sources: [README.md:30](), [simulation/connection.py]()

## Additional Setup

### Tensorboard for Monitoring

To monitor training progress:

1. Install Tensorboard (included in Poetry dependencies)
2. Run:
   ```bash
   tensorboard --logdir runs/
   ```
3. Open the displayed URL (typically http://localhost:6006) in your browser

### Testing Variational Autoencoder

To verify the VAE component is working correctly:

```bash
cd autoencoder
python reconstructor.py
```

This will generate reconstructed images from the VAE to verify its functionality.

Sources: [README.md:98-104](), [README.md:138-142]()

## Next Steps

After completing the installation and setup:

1. Explore the pre-trained models by running them with the `--train=False` flag
2. Learn about training your own agent by reviewing [Training and Evaluation](#10)
3. Review the [System Architecture](#2) to understand how the components work together

Sources: [README.md:57-80]()

---

# Page: Driver Scripts

# Driver Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



The Driver Scripts are the entry points to the autonomous driving system, providing command-line interfaces to train and test reinforcement learning agents in the CARLA simulator. This document explains how these scripts work, their command-line parameters, and their execution flows.

For specific details about the autonomous driving pipeline configurations, see [VAE + PPO Pipeline](#2.1) and [DDQN Pipeline](#2.2). For information about the simulation environment configuration, see [Simulation Environment](#5).

## Overview

The codebase contains two main driver scripts:

1. `continuous_driver.py` - For training/testing agents with continuous action spaces using Proximal Policy Optimization (PPO)
2. `discrete_driver.py` - For training/testing agents with discrete action spaces using Dueling Deep Q-Network (DDQN)

These scripts handle:
- Parsing command-line arguments
- Setting up the CARLA simulation environment
- Initializing the reinforcement learning agents
- Running the training/testing loops
- Logging metrics via TensorBoard
- Saving model checkpoints

## Command-Line Arguments

Both driver scripts use `argparse` to provide a flexible command-line interface with similar parameters. Below is a table of the common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--exp-name` | Name of the experiment (`ppo` or `ddqn`) | - |
| `--env-name` | Name of the simulation environment | `carla` |
| `--learning-rate` | Learning rate for the optimizer | PPO: 1e-4, DDQN: 1e-4 |
| `--seed` | Random seed for reproducibility | 0 |
| `--town` | CARLA town to use | `Town07` |
| `--train` | Whether to train or test | `True` |
| `--load-checkpoint` | Whether to load a pretrained model | `False` |
| `--cuda` | Whether to use CUDA for GPU acceleration | `True` |

Additional script-specific parameters:

**continuous_driver.py:**
- `--total-timesteps` - Total timesteps for training (default: 2e6)
- `--action-std-init` - Initial exploration noise (default: 0.2)
- `--test-timesteps` - Timesteps for testing (default: 5e4)
- `--episode-length` - Maximum timesteps in an episode (default: 7500)

**discrete_driver.py:**
- `--total-episodes` - Total episodes for training (default: 1000)

Sources: [continuous_driver.py:20-38](), [discrete_driver.py:21-36](), [parameters.py:31-37]()

## Driver Scripts Workflow

### Common Workflow

Both driver scripts follow a similar high-level workflow:

```mermaid
flowchart TB
    Start["Start"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> SetupEnv["Setup Environment<br>(Seeding, Logging)"]
    SetupEnv --> Connect["Connect to CARLA Simulator"]
    Connect --> InitEnv["Initialize CarlaEnvironment"]
    InitEnv --> InitEncoder["Initialize VAE Encoder"]
    
    subgraph TrainingLoop["Training/Testing Loop"]
        Reset["Reset Environment"] --> GetState["Get State Observation"]
        GetState --> EncodeState["Encode State with VAE"]
        EncodeState --> SelectAction["Select Action<br>(Agent Policy)"]
        SelectAction --> Step["Take Step in Environment"]
        Step --> GetReward["Get Reward & Next State"]
        GetReward --> UpdateAgent["Update Agent<br>(if training)"]
        UpdateAgent --> LogMetrics["Log Metrics<br>(every N episodes)"]
        LogMetrics --> SaveCheckpoint["Save Checkpoint<br>(every M episodes)"]
        SaveCheckpoint --> CheckDone{"Episode Done?"}
        CheckDone -->|No| EncodeState
        CheckDone -->|Yes| Reset
    end
    
    InitEncoder --> TrainingChoice{"Training or Testing?"}
    TrainingChoice -->|Training| InitAgent["Initialize Agent<br>(PPO or DDQN)"]
    TrainingChoice -->|Testing| LoadAgent["Load Pretrained Agent"]
    
    InitAgent --> TrainingLoop
    LoadAgent --> TrainingLoop
    
    TrainingLoop --> Exit["Exit"]
```

Sources: [continuous_driver.py:47-292](), [discrete_driver.py:40-207]()

## Continuous Action Space (PPO)

The `continuous_driver.py` script manages the training and testing of an autonomous driving agent that uses continuous action spaces through the PPO algorithm. This approach is better suited for control tasks requiring precise, continuous adjustments like steering angles and acceleration values.

### PPO Driver Architecture

```mermaid
graph TB
    subgraph "PPO Driver Components"
        Runner["runner()"] --> ParseArgs["parse_args()"]
        Runner --> Setup["Setup environments and logging"]
        Runner --> Connection["Client connection to CARLA"]
        Runner --> Environment["Initialize CarlaEnvironment"]
        Runner --> Encoder["Initialize VAE Encoder"]
        Runner --> PPOAgent["Initialize PPO agent with parameters:
        - learning_rate
        - action_std_init"]
        
        subgraph "Training Loop"
            Reset["env.reset()"] --> Obs["Get observation"]
            Obs --> Encode["encode.process(observation)"]
            Encode --> GetAction["agent.get_action(observation)"]
            GetAction --> Step["env.step(action)"]
            Step --> RewardCalc["Calculate rewards"]
            RewardCalc --> Memory["Store in agent memory"]
            Memory --> Learn["agent.learn() (every 10 episodes)"]
            Learn --> Checkpoint["Save checkpoint (every 10 episodes)"]
            Checkpoint --> TensorBoard["Write metrics to TensorBoard"]
            TensorBoard --> DecayNoise["Decay exploration noise"]
            DecayNoise --> NextEpisode["Next episode"]
            NextEpisode --> Reset
        end
        
        PPOAgent --> Training{"Train or Test?"}
        Training -->|Train| "Training Loop"
        Training -->|Test| TestLoop["Test Loop (similar to train but without learning)"]
    end
```

### Key Components in Continuous Driver

1. **Runner Function**: Entry point that orchestrates the entire training/testing process 
2. **PPO Agent**: Implements the PPO algorithm with continuous action space
3. **Action Standard Deviation**: Decays over time to transition from exploration to exploitation
4. **Checkpointing**: Saves model state and training progress regularly
5. **TensorBoard Logging**: Records performance metrics like rewards, episode lengths, and deviations

### Execution Flow

The continuous driver execution follows this flow:
1. Parse command-line arguments
2. Set up the environment (seeding, logging)
3. Connect to CARLA and initialize the environment
4. Initialize the VAE encoder for state representation
5. Initialize or load the PPO agent
6. Enter the training or testing loop
7. During training:
   - Reset the environment
   - For each timestep in an episode:
     - Get the observation and encode it
     - Select an action using the policy
     - Take a step in the environment
     - Store the reward and done signal
     - Update the timestep counter
   - Update the policy periodically (every 10 episodes)
   - Save checkpoints periodically
   - Log metrics to TensorBoard

Sources: [continuous_driver.py:47-292]()

## Discrete Action Space (DDQN)

The `discrete_driver.py` script manages the training and testing of an autonomous driving agent that uses discrete action spaces through the DDQN algorithm. This approach simplifies the action selection to a finite set of possible actions, making it suitable for tasks that can be effectively solved with discretized controls.

### DDQN Driver Architecture

```mermaid
graph TB
    subgraph "DDQN Driver Components"
        Runner["runner()"] --> ParseArgs["parse_args()"]
        Runner --> Setup["Setup environments and logging"]
        Runner --> Agent["Initialize DQNAgent with n_actions=7"]
        Runner --> Connection["Client connection to CARLA"]
        Runner --> Environment["Initialize CarlaEnvironment<br>(continuous_action=False)"]
        Runner --> Encoder["Initialize VAE Encoder"]
        
        subgraph "Memory Initialization"
            MemCheck["Check if memory needs initialization"]
            MemCheck -->|Yes| FillMem["Fill replay buffer with random actions"]
            MemCheck -->|No| SkipFill["Skip memory filling"]
        end
        
        subgraph "Training Loop"
            Reset["env.reset()"] --> Obs["Get observation"]
            Obs --> Encode["encode.process(observation)"]
            Encode --> GetAction["agent.get_action(observation)"]
            GetAction --> Step["env.step(action)"]
            Step --> RewardCalc["Calculate rewards"]
            RewardCalc --> Memory["Save transition to replay buffer"]
            Memory --> Learn["agent.learn()"]
            Learn --> NextStep["Next step"]
            NextStep --> CheckDone{"Episode done?"}
            CheckDone -->|No| Encode
            CheckDone -->|Yes| NextEpisode["Next episode"]
            NextEpisode --> SaveModel["Save model (every 10 episodes)"]
            SaveModel --> TensorBoard["Write metrics to TensorBoard"]
            TensorBoard --> Reset
        end
        
        Agent --> LoadCheck{"Load checkpoint?"}
        LoadCheck -->|Yes| LoadModel["Load pretrained model"]
        LoadCheck -->|No| SkipLoad["Use new model"]
        
        LoadModel --> MemCheck
        SkipLoad --> MemCheck
        
        MemCheck --> TrainCheck{"Train or Test?"}
        TrainCheck -->|Train| "Training Loop"
        TrainCheck -->|Test| Exit["Exit (test not implemented in code)"]
    end
```

### Key Components in Discrete Driver

1. **Runner Function**: Entry point that orchestrates the entire training/testing process
2. **DQN Agent**: Implements the DDQN algorithm with 7 discrete actions
3. **Replay Buffer**: Stores transitions for experience replay
4. **Epsilon Decay**: Exploration parameter that decreases over time
5. **TensorBoard Logging**: Records performance metrics

### Execution Flow

The discrete driver execution follows this flow:
1. Parse command-line arguments
2. Set up the environment (seeding, logging)
3. Initialize the DDQN agent
4. Connect to CARLA and initialize the environment
5. Initialize the VAE encoder for state representation
6. If loading a checkpoint, fill the replay buffer with random transitions
7. Enter the training loop
8. During training:
   - Reset the environment
   - While the episode is not done:
     - Get the observation and encode it
     - Select an action using epsilon-greedy policy
     - Take a step in the environment
     - Store the transition in the replay buffer
     - Update the Q-network
   - Save model periodically (every 10 episodes)
   - Log metrics to TensorBoard

Sources: [discrete_driver.py:40-207]()

## Parameters Configuration

The system's hyperparameters are defined in `parameters.py` and can be overridden via command-line arguments. Below are the key parameters for both PPO and DDQN implementations:

### PPO Parameters
```
EPISODE_LENGTH = 7500
TOTAL_TIMESTEPS = 2e6
ACTION_STD_INIT = 0.2
TEST_TIMESTEPS = 5e4
PPO_LEARNING_RATE = 1e-4
POLICY_CLIP = 0.2
```

### DDQN Parameters
```
DQN_LEARNING_RATE = 0.0001
EPSILON = 1.00
EPSILON_END = 0.05
EPSILON_DECREMENT = 0.00001
REPLACE_NETWORK = 5
```

### Common Parameters
```
MODEL_LOAD = False
SEED = 0
BATCH_SIZE = 1
IM_WIDTH = 160
IM_HEIGHT = 80
GAMMA = 0.99
MEMORY_SIZE = 5000
EPISODES = 1000
LATENT_DIM = 95
```

Sources: [parameters.py:1-38]()

## TensorBoard Integration

Both drivers extensively use TensorBoard for tracking metrics. The logged metrics include:

1. **Episodic Reward**: Reward earned in each episode
2. **Cumulative Reward**: Average reward across all episodes
3. **Episode Length**: Duration of each episode in seconds
4. **Deviation from Center**: How far the vehicle deviates from the center of the lane
5. **Distance Covered**: Distance traveled during episodes in meters

For DDQN, additional metrics include:
- **Epsilon**: The current value of the exploration parameter

For PPO, additional metrics include:
- **Action Standard Deviation**: The current exploration noise value

The TensorBoard logs are saved in the `runs/` directory with experiment-specific subdirectories.

Sources: [continuous_driver.py:210-226](), [discrete_driver.py:189-195]()

## Running the Driver Scripts

To start training with PPO (continuous action space):
```
python continuous_driver.py --exp-name ppo --town Town07 --train True
```

To test a pre-trained PPO model:
```
python continuous_driver.py --exp-name ppo --town Town07 --train False --load-checkpoint True
```

To start training with DDQN (discrete action space):
```
python discrete_driver.py --exp-name ddqn --town Town07
```

Note that the discrete driver doesn't fully implement the testing functionality in the provided code.

Sources: [continuous_driver.py:295-301](), [discrete_driver.py:210-217]()

---

# Page: Continuous Action Space (PPO)

# Continuous Action Space (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [networks/on_policy/ppo/agent.py](networks/on_policy/ppo/agent.py)
- [networks/on_policy/ppo/ppo.py](networks/on_policy/ppo/ppo.py)

</details>



## Purpose

This document explains how to use `continuous_driver.py` to train and evaluate autonomous driving agents using the Proximal Policy Optimization (PPO) algorithm with continuous action spaces. PPO enables the vehicle to output precise, continuous control signals for steering and throttle, allowing for smoother and more nuanced driving behavior compared to discrete approaches. For information about discrete action implementations, see [Discrete Action Space (DDQN)](#4.2).

## System Overview

The continuous action space implementation uses PPO, an on-policy reinforcement learning algorithm, to train an autonomous driving agent within the CARLA simulator. This approach directly outputs continuous control values (steering and throttle) rather than selecting from predefined discrete actions.

```mermaid
flowchart TD
    subgraph "PPO Driver Architecture"
        A["parse_args()"] --> B["runner()"]
        B --> C["Environment Setup"]
        B --> D["PPO Agent Initialization"]
        B --> E["VAE Encoder Setup"]
        
        C --> F["CarlaEnvironment"]
        D --> G["PPOAgent"]
        E --> H["EncodeState"]
        
        F --> I["Training/Testing Loop"]
        G --> I
        H --> I
        
        I --> J["get_action()"]
        J --> K["env.step()"]
        K --> L["encode.process()"]
        L --> M["agent.memory (Buffer)"]
        
        M --> N["agent.learn()"]
        N --> O["Model Saving"]
    end
```

Sources: [continuous_driver.py:47-238](), [networks/on_policy/ppo/agent.py:28-149]()

## PPO Agent Implementation

The PPO agent implementation follows the standard PPO algorithm with an actor-critic architecture. It outputs continuous actions for precise vehicle control.

```mermaid
classDiagram
    class PPOAgent {
        +Buffer memory
        +ActorCritic policy
        +ActorCritic old_policy
        +get_action(obs, train)
        +learn()
        +set_action_std(new_action_std)
        +decay_action_std(action_std_decay_rate, min_action_std)
        +save()
        +load()
    }
    
    class Buffer {
        +observation[]
        +actions[]
        +log_probs[]
        +rewards[]
        +dones[]
        +clear()
    }
    
    class ActorCritic {
        +actor: Sequential NN
        +critic: Sequential NN
        +get_action_and_log_prob(obs)
        +evaluate(obs, action)
    }
    
    PPOAgent --> Buffer: "uses"
    PPOAgent --> ActorCritic: "contains current policy"
    PPOAgent --> ActorCritic: "contains old policy"
```

Sources: [networks/on_policy/ppo/agent.py:12-27](), [networks/on_policy/ppo/agent.py:28-149](), [networks/on_policy/ppo/ppo.py:10-91]()

### Action Space

The continuous action space consists of two dimensions:
1. Steering angle: Range [-1, 1] where -1 is full left and 1 is full right
2. Throttle/brake: Combined value where positive values represent acceleration and negative values represent braking

Actions are sampled from a multivariate normal distribution with a mean determined by the actor network and a diagonal covariance matrix controlled by an action standard deviation parameter.

Sources: [networks/on_policy/ppo/ppo.py:59-78](), [networks/on_policy/ppo/agent.py:54-66]()

### Buffer Mechanism

The `Buffer` class stores experiences from the environment interaction:
- Observations
- Actions
- Log probabilities
- Rewards
- Done flags

These experiences are used during the learning phase and cleared after each policy update.

Sources: [networks/on_policy/ppo/agent.py:12-27]()

## Neural Network Architecture

The PPO implementation uses an actor-critic architecture where:

1. **Actor Network**: Outputs the mean action values for the multivariate normal distribution
2. **Critic Network**: Estimates the value function for the current state

Both networks share a similar structure with 4 layers:

| Layer | Actor Network | Critic Network |
|-------|---------------|----------------|
| Input | Latent state (100) | Latent state (100) |
| Hidden 1 | 500 units with Tanh | 500 units with Tanh |
| Hidden 2 | 300 units with Tanh | 300 units with Tanh |
| Hidden 3 | 100 units with Tanh | 100 units with Tanh |
| Output | 2 units with Tanh | 1 unit (no activation) |

Sources: [networks/on_policy/ppo/ppo.py:24-45]()

## Training Process

### Running Training

To train a PPO agent with continuous actions:

```bash
python continuous_driver.py --exp-name ppo --train True --town Town07
```

Key configurable parameters include:
- `--exp-name`: Set to "ppo" for PPO algorithm
- `--learning-rate`: Learning rate for the optimizer (default from parameters.py)
- `--total-timesteps`: Total timesteps for training
- `--action-std-init`: Initial exploration noise (standard deviation)
- `--town`: CARLA town to use for training
- `--load-checkpoint`: Whether to resume training from a checkpoint

Sources: [continuous_driver.py:20-38](), [continuous_driver.py:144-238]()

### Key Training Components

The training process follows these steps:

1. **Environment Reset**: Initialize a new episode
2. **Action Selection**: The agent selects actions based on the current policy
3. **Environment Step**: Actions are applied in the CARLA environment
4. **Observation Processing**: Raw observations are encoded via VAE
5. **Experience Storage**: Experiences are stored in the buffer
6. **Periodic Learning**: Every 10 episodes, the agent updates its policy
7. **Checkpoint Saving**: Every 10 episodes, model checkpoints are saved

```mermaid
sequenceDiagram
    participant D as "continuous_driver.py"
    participant E as "CarlaEnvironment"
    participant V as "VAE Encoder"
    participant A as "PPOAgent"
    
    D->>E: reset()
    E-->>D: observation
    D->>V: process(observation)
    V-->>D: encoded_state
    
    loop For each step in episode
        D->>A: get_action(encoded_state, train=True)
        A-->>D: action
        D->>E: step(action)
        E-->>D: observation, reward, done, info
        D->>V: process(observation)
        V-->>D: encoded_state
        D->>A: store experience
    end
    
    alt Every 10 episodes
        D->>A: learn()
        D->>A: save()
    end
```

Sources: [continuous_driver.py:144-238]()

### Learning Process

The PPO learning algorithm:

1. Calculates discounted rewards
2. Normalizes rewards
3. For multiple update iterations:
   - Evaluates actions using the current policy
   - Computes policy ratios
   - Calculates surrogate objectives with clipping
   - Updates both actor and critic networks
4. Copies updated policy to old policy
5. Clears the buffer

Sources: [networks/on_policy/ppo/agent.py:82-129]()

## Testing Process

### Running Testing

To test a pre-trained PPO agent:

```bash
python continuous_driver.py --exp-name ppo --train False --town Town07
```

The testing process:
1. Loads a pre-trained model
2. Disables gradient computation for the actor network
3. Runs the agent in the environment without exploration noise
4. Logs performance metrics

Sources: [continuous_driver.py:239-287]()

## Action Exploration and Adaptation

The PPO implementation includes mechanisms to control exploration:

1. **Action Standard Deviation Initialization**: Controls initial exploration noise
2. **Action Standard Deviation Decay**: Reduces exploration over time:
   ```python
   action_std = action_std - action_std_decay_rate
   if (action_std <= min_action_std):
       action_std = min_action_std
   ```
3. **Action Distribution**: Uses a multivariate normal distribution for sampling actions

This allows the agent to explore broadly at the beginning of training and focus on exploitation as it learns.

Sources: [continuous_driver.py:91-93](), [networks/on_policy/ppo/agent.py:68-79]()

## Performance Monitoring

During training and testing, the following metrics are recorded:

- Episodic reward
- Cumulative reward
- Episode length
- Deviation from center of lane
- Distance covered
- Action standard deviation (exploration parameter)

These metrics are logged to TensorBoard for visualization and analysis.

Sources: [continuous_driver.py:210-226](), [continuous_driver.py:274-282]()

---

# Page: Discrete Action Space (DDQN)

# Discrete Action Space (DDQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [networks/off_policy/ddqn/agent.py](networks/off_policy/ddqn/agent.py)
- [networks/off_policy/ddqn/dueling_dqn.py](networks/off_policy/ddqn/dueling_dqn.py)
- [networks/off_policy/replay_buffer.py](networks/off_policy/replay_buffer.py)

</details>



## Purpose and Scope

This document describes the discrete action space implementation using Dueling Deep Q-Networks (DDQN) for autonomous driving in the CARLA simulator. It explains how to use the `discrete_driver.py` script, the architecture of the DDQN agent, and the training process. For information about the continuous action space implementation using PPO, see [Continuous Action Space (PPO)](#4.1).

## Discrete Action Space Overview

In this implementation, the autonomous vehicle uses a discrete set of predefined actions rather than continuous control values. This approach simplifies the action space by limiting the agent's choices to 7 distinct actions.

```mermaid
graph TD
    A["DQNAgent"] --> B["Action Space (n_actions=7)"]
    B --> C["Discrete Control Actions"]
    C --> D1["Acceleration"]
    C --> D2["Braking"]
    C --> D3["Left Turn"]
    C --> D4["Right Turn"]
    C --> D5["Straight"]
    C --> D6["Straight+Acceleration"]
    C --> D7["No Operation"]
```

Sources: [discrete_driver.py:74](), [networks/off_policy/ddqn/agent.py:16]()

## DDQN Architecture

The system uses a Dueling DQN architecture which separates the representation of state values from action advantages, allowing for better policy evaluation.

```mermaid
classDiagram
    class DuelingDQnetwork {
        +n_actions: int
        +Linear1: Sequential
        +V: Linear(64, 1)
        +A: Linear(64, n_actions)
        +forward(x)
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class DQNAgent {
        +gamma: float
        +epsilon: float
        +action_space: list
        +replay_buffer: ReplayBuffer
        +q_network_eval: DuelingDQnetwork
        +q_network_target: DuelingDQnetwork
        +get_action(observation)
        +learn()
        +save_model()
        +load_model()
    }
    
    class ReplayBuffer {
        +buffer_size: int
        +counter: int
        +state_memory: tensor
        +action_memory: tensor
        +reward_memory: tensor
        +save_transition()
        +sample_buffer()
    }
    
    DQNAgent --> DuelingDQnetwork: uses
    DQNAgent --> ReplayBuffer: uses
```

The neural network architecture consists of:
1. An input layer accepting the 100-dimensional state representation (95-dimensional latent vector + 5 additional features)
2. Three fully connected layers with ReLU activations
3. Separate value (V) and advantage (A) streams
4. Q-value computation combining V and A

```mermaid
graph TD
    A["Input (100-dim state)"] --> B["Linear1 (256 units, ReLU)"]
    B --> C["Linear1 (128 units, ReLU)"]
    C --> D["Linear1 (64 units, ReLU)"]
    D --> E1["V (Value Stream)"]
    D --> E2["A (Advantage Stream)"]
    E1 --> F["V(s): scalar"]
    E2 --> G["A(s,a): vector of length n_actions"]
    F --> H["Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))"]
    G --> H
```

Sources: [networks/off_policy/ddqn/dueling_dqn.py:8-42](), [networks/off_policy/ddqn/agent.py:9-24]()

## Training Pipeline

The training process follows the standard off-policy reinforcement learning approach with experience replay:

```mermaid
flowchart TD
    subgraph Environment["CARLA Environment"]
        A["CarlaEnvironment.reset()"] --> B["Raw Observation"]
        B --> C["EncodeState.process()"]
        C --> D["Latent State Vector"]
    end
    
    subgraph ActionSelection["Action Selection"]
        D --> E["DQNAgent.get_action()"]
        E --> F1{"Random Action?"}
        F1 -->|"Yes (ε probability)"| G1["Random Action"]
        F1 -->|"No (1-ε probability)"| G2["Network-selected Action"]
        G1 --> H["Selected Action"]
        G2 --> H
    end
    
    subgraph Execution["Environment Interaction"]
        H --> I["CarlaEnvironment.step()"]
        I --> J["New Observation"]
        I --> K["Reward"]
        I --> L["Done"]
        I --> M["Info"]
    end
    
    subgraph Learning["Learning Process"]
        J --> N["EncodeState.process()"]
        N --> O["New Latent State"]
        D --> P["ReplayBuffer.save_transition()"]
        H --> P
        K --> P
        O --> P
        L --> P
        P --> Q["DQNAgent.learn()"]
        Q --> R["Sample Batch from Buffer"]
        R --> S["Compute Q-targets"]
        S --> T["Update Network Weights"]
        T --> U["Decrease Epsilon"]
        U --> V["Periodically Update Target Network"]
    end
    
    J --> A
```

Key features of the training pipeline:
- Epsilon-greedy action selection (initially high exploration, gradually decreasing)
- Experience replay buffer for more efficient learning
- Periodic updates from evaluation network to target network
- Gradual decrease of the exploration rate (epsilon)

Sources: [discrete_driver.py:130-201](), [networks/off_policy/ddqn/agent.py:28-81](), [networks/off_policy/replay_buffer.py:7-43]()

## Using the Discrete Driver

The `discrete_driver.py` script is the entry point for training and testing the DDQN-based autonomous driving system:

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--exp-name` | Name of the experiment (use "ddqn") | - |
| `--env-name` | Name of the simulation environment | "carla" |
| `--learning-rate` | Learning rate for the DQN optimizer | DQN_LEARNING_RATE from parameters.py |
| `--seed` | Random seed for reproducibility | SEED from parameters.py |
| `--total-episodes` | Total episodes for training | EPISODES from parameters.py |
| `--train` | Whether to train the agent or just test | True |
| `--town` | CARLA town to use for simulation | "Town07" |
| `--load-checkpoint` | Whether to load existing model | MODEL_LOAD from parameters.py |

Example usage:
```
python discrete_driver.py --exp-name ddqn --town Town07 --train True
```

Sources: [discrete_driver.py:21-36]()

## Training Process

The training process follows these steps:

1. Initialize the DDQN agent with 7 possible actions
2. Set up the CARLA environment with discrete action space
3. Initialize the replay buffer (if loading a checkpoint and buffer is empty)
4. For each episode:
   - Reset the environment and get initial observation
   - Encode the observation using the VAE encoder
   - Take actions according to the epsilon-greedy policy
   - Store transitions in the replay buffer
   - Learn from sampled batches from the replay buffer
   - Log metrics and save checkpoints periodically

```mermaid
graph TB
    A["Initialize DDQN Agent"] --> B["Set up CARLA Environment"]
    B --> C{"Load Checkpoint?"}
    C -->|"Yes"| D["Fill Replay Buffer if Empty"]
    C -->|"No"| E["Start Training Loop"]
    D --> E
    E --> F["Reset Environment"]
    F --> G["Get and Encode Observation"]
    G --> H["Select Action (ε-greedy)"]
    H --> I["Execute Action in Environment"]
    I --> J["Store Transition in Replay Buffer"]
    J --> K["Learn from Batch of Experiences"]
    K --> L{"Episode End?"}
    L -->|"No"| G
    L -->|"Yes"| M["Log Metrics"]
    M --> N{"Training Complete?"}
    N -->|"No"| F
    N -->|"Yes"| O["Save Final Model"]
```

Performance metrics tracked during training:
- Episodic reward
- Cumulative reward
- Epsilon value
- Episode length
- Deviation from center of lane
- Distance covered

Sources: [discrete_driver.py:130-201](), [networks/off_policy/ddqn/agent.py:52-81]()

## Implementation Details

### Dueling Architecture

The dueling architecture separates the state value function V(s) and advantage function A(s,a) to improve learning efficiency:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))
```

This helps the network focus on important state-action pairs even when the action selection doesn't significantly impact the state value.

### Exploration Strategy

The agent uses epsilon-greedy exploration:
- With probability epsilon: select a random action
- With probability (1-epsilon): select the action with the highest Q-value
- Epsilon starts high (e.g., 1.0) and gradually decreases to EPSILON_END

### Experience Replay

The replay buffer stores transitions (state, action, reward, next_state, done) and randomly samples batches for learning, which:
- Breaks correlations between consecutive samples
- Makes more efficient use of experiences
- Stabilizes learning by providing diverse training data

Sources: [networks/off_policy/ddqn/dueling_dqn.py:31-35](), [networks/off_policy/ddqn/agent.py:28-81](), [networks/off_policy/replay_buffer.py:7-43]()

---

# Page: Simulation Environment

# Simulation Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/connection.py](simulation/connection.py)
- [simulation/environment.py](simulation/environment.py)
- [simulation/sensors.py](simulation/sensors.py)

</details>



The Simulation Environment serves as the interface between the autonomous driving agents and the CARLA simulator. This page documents how the simulation environment is structured, configured, and interacts with both the CARLA simulator and the reinforcement learning agents. For information about specific RL algorithms used with this environment, see [Reinforcement Learning Agents](#6).

## Overview of the Simulation Environment

The simulation environment provides a standardized interface for reinforcement learning agents to interact with the CARLA simulator. It handles vehicle spawning, sensor data processing, navigation through waypoints, and reward calculation, while exposing an OpenAI Gym-like interface (observation, reward, done, info).

```mermaid
graph TD
    subgraph "Core Components"
        CarlaEnv["CarlaEnvironment Class"]
        ClientConn["ClientConnection Class"]
    end
    
    subgraph "CARLA Simulator"
        World["CARLA World"]
        Vehicle["Agent Vehicle"]
        OtherActors["Pedestrians & Vehicles"]
    end
    
    subgraph "Sensor Systems"
        Camera["CameraSensor"]
        EnvCamera["CameraSensorEnv"]
        Collision["CollisionSensor"]
    end
    
    CarlaEnv --> World
    ClientConn --> World
    CarlaEnv --> Vehicle
    CarlaEnv --> OtherActors
    
    Camera --> Vehicle
    EnvCamera --> Vehicle
    Collision --> Vehicle
    
    Camera --> CarlaEnv
    EnvCamera --> CarlaEnv
    Collision --> CarlaEnv
```

Sources: [simulation/environment.py:10-485](), [simulation/sensors.py:13-126](), [simulation/connection.py:16-46]()

## Components

### CarlaEnvironment Class

The `CarlaEnvironment` class is the central component that facilitates interaction with the CARLA simulator. It implements the main reinforcement learning environment interface with methods for resetting the environment and stepping through it with actions.

Key responsibilities:
- Managing the connection to CARLA
- Creating and controlling the agent vehicle
- Setting up and processing sensor data
- Calculating rewards based on driving performance
- Determining episode termination conditions
- Handling navigation through waypoints

```mermaid
classDiagram
    class CarlaEnvironment {
        +__init__(client, world, town, checkpoint_frequency, continuous_action)
        +reset()
        +step(action_idx)
        +create_pedestrians()
        +set_other_vehicles()
        +change_town(new_town)
        +get_world()
        +get_blueprint_library()
        +get_discrete_action_space()
        +get_vehicle(vehicle_name)
        +set_vehicle(vehicle_bp, spawn_points)
        +remove_sensors()
    }
```

Sources: [simulation/environment.py:10-12](), [simulation/environment.py:46-157](), [simulation/environment.py:165-316]()

### Connection Management

The `ClientConnection` class handles connecting to the CARLA server and setting up the simulation world:

```mermaid
classDiagram
    class ClientConnection {
        +__init__(town)
        +setup()
        +error()
    }
```

The connection process:
1. Create a client connection to the CARLA server
2. Set the connection timeout
3. Load the specified town
4. Configure the weather conditions

Sources: [simulation/connection.py:16-46]()

### Sensor Configuration

The simulation environment uses three main sensor types:

1. **CameraSensor**: Provides front-view camera images (160x80 pixels) that serve as visual input for the RL agent
2. **CameraSensorEnv**: Provides a third-person view for visualization purposes (when display is enabled)
3. **CollisionSensor**: Detects collisions with other objects in the environment

```mermaid
classDiagram
    class CameraSensor {
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_front_camera_data(weak_self, image)
        +front_camera
    }
    
    class CameraSensorEnv {
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_third_person_camera(weak_self, image)
        +display
        +surface
    }
    
    class CollisionSensor {
        +__init__(vehicle)
        -_set_collision_sensor(world)
        -_on_collision(weak_self, event)
        +collision_data
    }
```

Sources: [simulation/sensors.py:13-45](), [simulation/sensors.py:51-87](), [simulation/sensors.py:97-126]()

## Environment-Agent Interaction Cycle

The interaction between the reinforcement learning agent and the simulation environment follows this cycle:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CarlaEnvironment"
    participant CARLA as "CARLA Simulator"
    
    Env->>CARLA: Initialize (reset())
    CARLA-->>Env: Initial State
    
    loop Training/Inference
        Env->>Agent: [Image, Navigation] Observations
        Agent->>Agent: Process Observations
        Agent->>Env: Action (step(action))
        Env->>CARLA: Apply Vehicle Control
        CARLA-->>Env: New State
        Env->>Env: Calculate Reward
        Env->>Agent: [New Observations, Reward, Done, Info]
        
        alt Episode Done
            Env->>CARLA: Cleanup actors and sensors
            Env->>Env: Reset environment
        end
    end
```

Sources: [simulation/environment.py:46-157](), [simulation/environment.py:165-316]()

## Observation and Action Space

### Observation Space

The environment provides a multi-modal observation space:

1. **Image Observation**: Front camera view (160x80x3 pixels)
2. **Navigation Observation**: 5-element vector containing:
   - Current throttle value
   - Raw velocity (km/h)
   - Normalized velocity (relative to target speed)
   - Normalized distance from lane center
   - Normalized angle with road

```mermaid
graph TD
    subgraph "Observation Space"
        Image["Image Observation (160x80x3)"]
        NavData["Navigation Observation Vector"]
    end
    
    subgraph "Navigation Features"
        Throttle["self.throttle"]
        Velocity["self.velocity"]
        NormVelocity["normalized_velocity"]
        DistFromCenter["normalized_distance_from_center"]
        Angle["normalized_angle"]
    end
    
    NavData --> Throttle
    NavData --> Velocity
    NavData --> NormVelocity
    NavData --> DistFromCenter
    NavData --> Angle
```

Sources: [simulation/environment.py:287-291]()

### Action Space

The environment supports both continuous and discrete action spaces, controlled by the `continuous_action` parameter:

```mermaid
graph TD
    subgraph "Action Space"
        Continuous["Continuous Actions:\n[steer (-1 to 1), throttle (0 to 1)]"]
        Discrete["Discrete Actions:\nSteer from [-0.5, -0.3, -0.1, 0, 0.1, 0.3, 0.5]"]
    end
    
    ActionChoice{"self.continous_action_space"}
    ActionChoice -->|True| Continuous
    ActionChoice -->|False| Discrete
    
    Continuous --> Control1["Apply steer and throttle directly"]
    Discrete --> Control2["Apply steer with automatic throttle\nthrottle=1.0 if velocity < 20.0"]
```

Sources: [simulation/environment.py:176-191](), [simulation/environment.py:445-456]()

## Navigation and Waypoint System

The environment uses a waypoint system for vehicle navigation and reward calculation:

```mermaid
graph TD
    subgraph "Waypoint System"
        Init["Initialize route_waypoints list\nduring environment reset"]
        Follow["Track current_waypoint_index\nduring environment steps"]
        Checkpoint["Maintain checkpoint_waypoint_index\nfor recovery"]
    end
    
    subgraph "Route Creation"
        Start["Get initial waypoint at vehicle location"]
        Build["Build route by following waypoints\nfor total_distance steps"]
        Store["Store waypoints in route_waypoints list"]
    end
    
    subgraph "During Step"
        Track["Track closest waypoint on route"]
        Measure["Measure distance_from_center"]
        Angle["Calculate angle with road"]
    end
    
    Init --> Start
    Start --> Build
    Build --> Store
    Follow --> Track
    Track --> Measure
    Track --> Angle
    Follow --> Checkpoint
```

Sources: [simulation/environment.py:110-132](), [simulation/environment.py:208-231]()

## Reward System

The reward function is designed to encourage:
1. Staying centered in the lane
2. Maintaining proper alignment with the road
3. Driving at the target speed

```mermaid
graph TD
    subgraph "Reward Calculation"
        Center["centering_factor = max(1.0 - distance_from_center / max_distance_from_center, 0.0)"]
        Align["angle_factor = max(1.0 - |angle| / 20°, 0.0)"]
        Speed["Speed-based factor:\n- Below min_speed: velocity / min_speed\n- Above target_speed: decreases linearly\n- Otherwise: 1.0"]
        
        Center --> Multiply["Multiply factors"]
        Align --> Multiply
        Speed --> Multiply
        Multiply --> Reward["Final Reward"]
    end
    
    subgraph "Penalties"
        Collision["Collision: reward = -10"]
        OffRoad["Off Road: reward = -10"]
        Stuck["Stuck (low velocity): reward = -10"]
        TooFast["Too Fast: reward = -10"]
    end
    
    Collision --> Penalty["Apply Penalty"]
    OffRoad --> Penalty
    Stuck --> Penalty
    TooFast --> Penalty
```

Sources: [simulation/environment.py:240-270]()

## Episode Termination Conditions

An episode can terminate under several conditions:

| Condition | Implementation |
|-----------|----------------|
| Collision | `len(self.collision_history) != 0` |
| Off Road | `self.distance_from_center > self.max_distance_from_center` |
| Stuck | `self.episode_start_time + 10 < time.time() and self.velocity < 1.0` |
| Too Fast | `self.velocity > self.max_speed` |
| Max Steps | `self.timesteps >= 7500` |
| Route Complete | `self.current_waypoint_index >= len(self.route_waypoints) - 2` |

Sources: [simulation/environment.py:243-282]()

## Configuration Parameters

The environment can be configured with various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `town` | CARLA town to use | Configurable ("Town02", "Town07", etc.) |
| `checkpoint_frequency` | Frequency of saving checkpoints | 100 |
| `continuous_action` | Use continuous or discrete actions | True |
| `CAR_NAME` | Vehicle model to use | From settings |
| `target_speed` | Target speed in km/h | 22 |
| `max_speed` | Maximum allowed speed | 25.0 |
| `min_speed` | Minimum desired speed | 15.0 |
| `max_distance_from_center` | Max allowed lane deviation | 3 |
| `NUMBER_OF_PEDESTRIAN` | Number of pedestrians to spawn | From settings |
| `NUMBER_OF_VEHICLES` | Number of vehicles to spawn | From settings |

Sources: [simulation/environment.py:12-41](), [simulation/environment.py:98-101]()

## Additional Features

### Pedestrian Creation

The environment can populate the world with pedestrians using the `create_pedestrians()` method:
1. Generate random spawn locations
2. Create walker actors and AI controllers
3. Start walker movement to random destinations

Sources: [simulation/environment.py:325-376]()

### Other Vehicles

The environment can add other vehicles to the simulation using the `set_other_vehicles()` method:
1. Select random spawn points
2. Create vehicle actors
3. Set vehicles to autopilot mode

Sources: [simulation/environment.py:384-399]()

## Conclusion

The Simulation Environment acts as a bridge between the CARLA simulator and the reinforcement learning agents. It provides a standardized interface for training and testing autonomous driving agents, handling all the complexities of communicating with CARLA, managing sensors, calculating rewards, and determining episode termination.

For details on how to use this environment with specific RL algorithms, see [VAE + PPO Pipeline](#2.1) or [DDQN Pipeline](#2.2).

---

# Page: CarlaEnvironment Class

# CarlaEnvironment Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/environment.py](simulation/environment.py)

</details>



The `CarlaEnvironment` class serves as the primary interface between the CARLA simulator and the reinforcement learning agents. This class handles the initialization of the simulation environment, manages vehicle control, and provides the observation and reward mechanisms necessary for reinforcement learning.

For information about sensor configurations, see [Sensors Configuration](#5.2), and for connection details to the CARLA simulator, see [Connection and Settings](#5.3).

Sources: [simulation/environment.py:10-12]()

## Class Overview

The `CarlaEnvironment` class implements a standard reinforcement learning environment interface with `reset()` and `step()` methods, making it compatible with both the PPO (continuous action space) and DDQN (discrete action space) agents. It manages the vehicle, sensors, and environment state, while providing appropriate observations and rewards based on driving performance.

```mermaid
classDiagram
    class CarlaEnvironment{
        +client
        +world
        +vehicle
        +camera_obj
        +collision_obj
        +sensor_list
        +actor_list
        +walker_list
        +route_waypoints
        +reset()
        +step(action_idx)
        +create_pedestrians()
        +set_other_vehicles()
        +change_town()
    }
    
    class CarlaSimulator{
        +apply_batch()
        +load_world()
    }
    
    class CameraSensor{
        +front_camera
        +sensor
    }
    
    class CollisionSensor{
        +collision_data
        +sensor
    }
    
    class CameraSensorEnv{
        +sensor
    }
    
    CarlaEnvironment --> CarlaSimulator : "connects to"
    CarlaEnvironment *-- CameraSensor : "creates"
    CarlaEnvironment *-- CollisionSensor : "creates"
    CarlaEnvironment *-- CameraSensorEnv : "creates (if display enabled)"
```

Sources: [simulation/environment.py:10-43](), [simulation/environment.py:76-90]()

## Initialization

The `CarlaEnvironment` class is initialized with the following parameters:

- `client`: CARLA client connection
- `world`: CARLA world object
- `town`: Name of the town to use
- `checkpoint_frequency`: Frequency of creating checkpoints during training
- `continuous_action`: Boolean indicating whether to use continuous or discrete action space

During initialization, the class:
1. Stores the client and world references
2. Gets the blueprint library and map
3. Initializes the action space
4. Sets up empty lists for sensors and actors
5. Creates pedestrians in the environment

```mermaid
sequenceDiagram
    participant Driver as "Driver Script"
    participant Env as "CarlaEnvironment"
    participant CARLA as "CARLA Simulator"
    participant Sensors as "Sensor Objects"
    
    Driver->>Env: "Create with client, world, town parameters"
    Env->>CARLA: "Get blueprint library"
    Env->>CARLA: "Get map"
    Env->>Env: "Initialize action space"
    Env->>Env: "Setup empty lists for sensors and actors"
    Env->>CARLA: "create_pedestrians()"
    
    note over Env: "Ready for reset() to spawn vehicle and sensors"
```

Sources: [simulation/environment.py:12-41](), [simulation/environment.py:325-376]()

## Core Methods

### Reset Method

The `reset()` method prepares the environment for a new episode by:

1. Cleaning up any existing actors and sensors
2. Spawning a new vehicle at a specified location
3. Attaching camera and collision sensors
4. Setting up waypoints for navigation
5. Initializing state variables (speed, steering, location, etc.)
6. Returning the initial observations

```mermaid
flowchart TD
    Start["reset() called"] --> Cleanup["Clean up existing actors and sensors"]
    Cleanup --> SpawnVehicle["Spawn vehicle at predetermined spawn point"]
    SpawnVehicle --> AttachSensors["Attach camera and collision sensors"]
    AttachSensors --> SetupWaypoints["Setup waypoints for navigation route"]
    SetupWaypoints --> InitializeState["Initialize state variables"]
    InitializeState --> Return["Return initial observations"]
```

Sources: [simulation/environment.py:46-147]()

### Step Method

The `step(action_idx)` method is called to advance the simulation by applying the action selected by the agent. It:

1. Applies the control action to the vehicle (steering, throttle)
2. Updates the environment state (location, speed, collision status)
3. Calculates the reward based on driving performance
4. Determines if the episode has terminated
5. Returns the new observation, reward, done flag, and additional info

```mermaid
flowchart TD
    Start["step(action_idx) called"] --> ApplyAction["Apply action to vehicle control"]
    ApplyAction --> UpdateState["Update vehicle state (position, velocity, etc.)"]
    UpdateState --> ProcessWaypoints["Process waypoints and calculate deviation"]
    ProcessWaypoints --> CheckCollision["Check for collision or lane deviation"]
    CheckCollision --> CalculateReward["Calculate reward based on performance"]
    CalculateReward --> GetObservation["Get new observation from sensors"]
    GetObservation --> CheckTermination["Check for episode termination"]
    CheckTermination --> Return["Return observation, reward, done, info"]
```

Sources: [simulation/environment.py:165-316]()

## Environment Setup

### Vehicle Spawning and Configuration

The environment spawns the main vehicle at a predefined spawn point based on the selected town. The vehicle is controlled by the agent through actions applied in the `step()` method.

Different spawn points are used for different towns:
- Town02: Spawn point 1
- Town07: Spawn point 38
- Other towns: Random spawn point

The vehicle is equipped with:
- Front camera sensor for visual input
- Third-person camera for visualization (if display is enabled)
- Collision sensor for detecting accidents

Sources: [simulation/environment.py:58-90]()

### Waypoint System

The environment creates a route of waypoints that the vehicle should follow. These waypoints are used to:
1. Guide the vehicle along a predetermined path
2. Calculate the vehicle's deviation from the center of the lane
3. Determine the angle between the vehicle's direction and the road direction

The total number of waypoints and route length depends on the selected town:
- Town02: 780 waypoints
- Town07: 750 waypoints
- Other towns: 250 waypoints

Sources: [simulation/environment.py:111-132]()

### Pedestrians and Other Vehicles

The environment can populate the world with pedestrians and other vehicles to create a more realistic driving scenario:

- `create_pedestrians()`: Spawns a specified number of pedestrians that walk randomly through the environment
- `set_other_vehicles()`: Spawns other vehicles with autopilot enabled

```mermaid
flowchart TD
    subgraph "CarlaEnvironment Setup"
        Vehicle["Main Vehicle<br/>(Agent-controlled)"]
        Waypoints["Route Waypoints<br/>(Navigation Path)"]
        Pedestrians["Pedestrians<br/>(Random Movement)"]
        OtherVehicles["Other Vehicles<br/>(Autopilot)"]
        Sensors["Sensors<br/>(Camera, Collision)"]
    end
    
    Vehicle --- Sensors
    Vehicle --- Waypoints
    Vehicle -.-> Pedestrians
    Vehicle -.-> OtherVehicles
```

Sources: [simulation/environment.py:325-399]()

## Action and Observation Space

### Action Space

The `CarlaEnvironment` class supports both continuous and discrete action spaces:

**Continuous Action Space**:
- Two-dimensional continuous action vector: `[steer, throttle]`
- Steering ranges from -1.0 to 1.0
- Throttle is normalized to range from 0.0 to 1.0

**Discrete Action Space**:
- Seven discrete steering values: `-0.50, -0.30, -0.10, 0.0, 0.10, 0.30, 0.50`
- Throttle is automatically set to 1.0 if speed is below 20 km/h, otherwise 0.0

The class applies action smoothing by blending the new action with the previous action (90% previous, 10% new) to prevent jerky movements.

Sources: [simulation/environment.py:176-191](), [simulation/environment.py:445-456]()

### Observation Space

The environment provides a combined observation consisting of:

1. **Visual Observation**: Image from the front camera
2. **Navigation Observation**: A 5-element vector containing:
   - Current throttle value
   - Current velocity
   - Normalized velocity (velocity/target_speed)
   - Normalized distance from center of lane
   - Normalized angle to road direction

The navigation observation provides crucial information about the vehicle's state relative to the road, which is difficult to infer from visual information alone.

Sources: [simulation/environment.py:288-291]()

## Reward System

The reward function is designed to encourage the agent to:
1. Stay centered in the lane
2. Maintain alignment with the road direction
3. Maintain an appropriate speed (not too fast or too slow)

### Reward Calculation

The reward is calculated based on three main factors:

1. **Centering Factor**: Decreases linearly from 1.0 to 0.0 as the vehicle moves from the center to the edge of the lane
2. **Angle Factor**: Decreases linearly from 1.0 to 0.0 as the angle between the vehicle and road direction increases
3. **Speed Factor**: Varies based on the current velocity relative to target speed

```mermaid
flowchart TD
    Start["Calculate Reward"] --> CheckTermination{Termination<br/>Condition?}
    
    CheckTermination -->|"Yes (Collision/Off-road/Timeout)"| NegativeReward["Negative Reward (-10)"]
    
    CheckTermination -->|"No"| CalculateFactors["Calculate Factors:<br/>1. Centering Factor<br/>2. Angle Factor<br/>3. Speed Factor"]
    
    CalculateFactors --> CheckActionSpace{Continuous<br/>Action Space?}
    
    CheckActionSpace -->|Yes| SpeedCheck{Current<br/>Speed?}
    CheckActionSpace -->|No| SimpleReward["Reward = Centering × Angle"]
    
    SpeedCheck -->|"< Min Speed"| LowSpeedReward["(Speed/Min Speed) × Centering × Angle"]
    SpeedCheck -->|"> Target Speed"| HighSpeedReward["(1 - (Speed-Target)/(Max-Target)) × Centering × Angle"]
    SpeedCheck -->|"Ideal Range"| IdealReward["1.0 × Centering × Angle"]
```

### Termination Conditions

An episode terminates if any of the following conditions are met:

1. Collision detected
2. Vehicle deviates more than the maximum allowed distance from the center of the lane
3. Vehicle is stationary for too long (more than 10 seconds)
4. Vehicle exceeds the maximum allowed speed
5. Maximum number of timesteps reached (7500)
6. End of route reached

Sources: [simulation/environment.py:240-276](), [simulation/environment.py:256-270]()

## Utility Methods

The `CarlaEnvironment` class includes several utility methods for various purposes:

| Method | Purpose |
|--------|---------|
| `angle_diff(v0, v1)` | Calculates the angle difference between two vectors |
| `distance_to_line(A, B, p)` | Calculates the perpendicular distance from point p to line AB |
| `vector(v)` | Converts a CARLA location, vector, or rotation to a numpy array |
| `get_discrete_action_space()` | Returns the discrete action space values |
| `get_vehicle(vehicle_name)` | Returns a vehicle blueprint with random color |
| `set_vehicle(vehicle_bp, spawn_points)` | Spawns a vehicle at a specified spawn point |
| `remove_sensors()` | Cleans up all sensor objects |
| `change_town(new_town)` | Changes the current town in the CARLA simulator |

Sources: [simulation/environment.py:423-485]()

## Integration with Reinforcement Learning

The `CarlaEnvironment` class follows the standard reinforcement learning environment interface, making it compatible with both on-policy algorithms like PPO and off-policy algorithms like DDQN. The class is designed to work with both continuous and discrete action spaces, allowing flexibility in the choice of reinforcement learning algorithm.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent<br/>(PPO/DDQN)"
    participant Env as "CarlaEnvironment"
    participant CARLA as "CARLA Simulator"
    
    Agent->>Env: "reset()"
    Env->>CARLA: "Spawn vehicle and sensors"
    CARLA->>Env: "Initial state"
    Env->>Agent: "Initial observation"
    
    loop Training Loop
        Agent->>Agent: "Select action based on observation"
        Agent->>Env: "step(action)"
        Env->>CARLA: "Apply vehicle control"
        CARLA->>Env: "New state"
        Env->>Env: "Calculate reward"
        Env->>Agent: "Observation, reward, done, info"
        Agent->>Agent: "Update policy"
        
        alt Episode Terminated
            Agent->>Env: "reset()"
            Env->>CARLA: "Spawn new vehicle and sensors"
            CARLA->>Env: "Initial state"
            Env->>Agent: "Initial observation"
        end
    end
```

Sources: [simulation/environment.py:46-147](), [simulation/environment.py:165-316]()

## Conclusions

The `CarlaEnvironment` class provides a comprehensive interface between the CARLA simulator and reinforcement learning agents. It handles environment setup, action application, state observation, and reward calculation, making it the core component that enables autonomous driving using reinforcement learning in this system.

The class is designed to be flexible, supporting both continuous and discrete action spaces, and providing rich observation data that combines visual and navigation information. The reward system encourages the agent to follow the road safely while maintaining an appropriate speed.

---

# Page: Sensors Configuration

# Sensors Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/__pycache__/sensors.cpython-37.pyc](simulation/__pycache__/sensors.cpython-37.pyc)
- [simulation/connection.py](simulation/connection.py)
- [simulation/sensors.py](simulation/sensors.py)

</details>



This document describes the sensor configuration within the autonomous driving system implemented in CARLA. It covers the types of sensors used, their configuration parameters, and how they interact with the simulation environment to provide observations for the reinforcement learning agents. For information about how these sensors connect to the broader CARLA environment, see [Connection and Settings](#5.3).

## Sensor System Overview

The system employs multiple sensors to perceive the virtual environment. These sensors provide the necessary input data for the reinforcement learning algorithms to make driving decisions.

```mermaid
flowchart TD
    subgraph "CARLA_Environment"
        Vehicle["Vehicle Actor"]
    end

    subgraph "Sensor_System"
        FrontCamera["CameraSensor\n(Front Camera)"]
        EnvCamera["CameraSensorEnv\n(Third-Person Camera)"]
        CollSensor["CollisionSensor\n(Detects Impacts)"]
    end

    subgraph "Data_Processing"
        FrontCameraData["front_camera (list)\nRaw Image Data"]
        EnvDisplay["PyGame Display\n(Visual Feedback)"]
        CollisionData["collision_data (list)\nImpact Intensities"]
    end

    Vehicle -->|"attach_to"| FrontCamera
    Vehicle -->|"attach_to"| EnvCamera
    Vehicle -->|"attach_to"| CollSensor

    FrontCamera -->|"_get_front_camera_data()"| FrontCameraData
    EnvCamera -->|"_get_third_person_camera()"| EnvDisplay
    CollSensor -->|"_on_collision()"| CollisionData

    FrontCameraData -->|"Feeds into"| VAE["VAE Encoder\n(State Representation)"]
    CollisionData -->|"Contributes to"| Reward["Reward Calculation"]
```

Sources: [simulation/sensors.py:13-126](). 

## Camera Sensors

The system uses two types of camera sensors:

1. **Front Camera** (`CameraSensor`): Provides the main visual observations used by the reinforcement learning algorithms
2. **Environment Camera** (`CameraSensorEnv`): Provides a third-person view for visualization and debugging

### Front Camera (CameraSensor)

The front camera is the primary sensor that captures visual data from the vehicle's perspective. This data is processed and fed into the neural networks for decision-making.

```mermaid
classDiagram
    class CameraSensor {
        +sensor_name
        +parent
        +front_camera: list
        +sensor
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_front_camera_data(weak_self, image)
    }
    
    class Vehicle {
        +get_world()
    }
    
    Vehicle --> CameraSensor: parent
```

Key configuration parameters:
- **Sensor Type**: `SSC_CAMERA` (Semantic Segmentation Camera)
- **Image Dimensions**: 160x80 pixels
- **Field of View (FOV)**: 125 degrees
- **Position**: 2.4 units forward, 1.5 units up from the vehicle center
- **Rotation**: -10 degrees pitch (slightly downward)
- **Output Format**: CityScapesPalette (semantic segmentation coloring)

The camera data is processed in the `_get_front_camera_data` method, which converts the raw image data to a numpy array that can be used by the neural networks.

Sources: [simulation/sensors.py:13-45]()

### Environment Camera (CameraSensorEnv)

The environment camera provides a third-person view of the vehicle for visualization purposes. It's not used for training but helps in monitoring the vehicle's behavior during training and testing.

```mermaid
classDiagram
    class CameraSensorEnv {
        +display: pygame.display
        +sensor_name
        +parent
        +surface
        +sensor
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_third_person_camera(weak_self, image)
    }
    
    class Vehicle {
        +get_world()
    }
    
    Vehicle --> CameraSensorEnv: parent
```

Key configuration parameters:
- **Sensor Type**: `RGB_CAMERA`
- **Image Dimensions**: 720x720 pixels
- **Position**: 4 units behind, 2 units up from the vehicle center
- **Rotation**: -12 degrees pitch (slightly downward)
- **Output Format**: RGB (standard color)
- **Display**: PyGame window for real-time visualization

The camera data is rendered to a PyGame surface in the `_get_third_person_camera` method, providing a visual representation of the simulation environment.

Sources: [simulation/sensors.py:51-88]()

## Collision Sensor

The collision sensor detects any impacts between the vehicle and other objects in the environment. This information is crucial for determining when the vehicle has crashed and needs to be reset, as well as for calculating rewards during training.

```mermaid
classDiagram
    class CollisionSensor {
        +sensor_name
        +parent
        +collision_data: list
        +sensor
        +__init__(vehicle)
        -_set_collision_sensor(world): object
        -_on_collision(weak_self, event)
    }
    
    class Vehicle {
        +get_world()
    }
    
    Vehicle --> CollisionSensor: parent
```

Key configuration parameters:
- **Sensor Type**: `sensor.other.collision`
- **Position**: 1.3 units forward, 0.5 units up from the vehicle center
- **Data Storage**: List of collision intensities

The collision data is processed in the `_on_collision` method, which calculates the intensity of each collision based on the impulse vector and appends it to the `collision_data` list.

Sources: [simulation/sensors.py:95-126]()

## Sensor Initialization and Data Flow

The sensors are initialized when the `CarlaEnvironment` class creates a new vehicle instance. The lifecycle of sensor data follows this pattern:

```mermaid
sequenceDiagram
    participant Environment as "CarlaEnvironment"
    participant Vehicle as "CARLA Vehicle Actor"
    participant CamSensor as "CameraSensor"
    participant CollSensor as "CollisionSensor"
    participant RL as "RL Agent"
    
    Environment->>Vehicle: Create vehicle actor
    Environment->>CamSensor: Initialize(vehicle)
    Environment->>CollSensor: Initialize(vehicle)
    
    CamSensor->>Vehicle: attach_to(vehicle)
    CollSensor->>Vehicle: attach_to(vehicle)
    
    loop Each simulation step
        Vehicle->>CamSensor: Generate image data
        CamSensor-->>CamSensor: _get_front_camera_data()
        CamSensor-->>Environment: Update front_camera list
        
        Environment->>RL: Provide state representation
        RL->>Environment: Return action
        Environment->>Vehicle: Apply action
        
        opt On collision
            Vehicle->>CollSensor: Collision event
            CollSensor-->>CollSensor: _on_collision()
            CollSensor-->>Environment: Update collision_data list
            Environment-->>Environment: Calculate reward penalty
        end
    end
```

Sources: [simulation/sensors.py:13-126]()

## Integration with CARLA

The sensors are created using CARLA's blueprint system and attached to the vehicle actor in the simulation world. The blueprint system allows for configuring various parameters of the sensors.

```mermaid
flowchart LR
    subgraph "CARLA_API"
        BP["Blueprint Library"]
        World["World Object"]
        Transform["Transform (Location, Rotation)"]
    end
    
    subgraph "Sensor_Creation"
        FindBP["find(sensor_name)"]
        SetAttrs["set_attribute()"]
        SpawnActor["spawn_actor()"]
        Attach["attach_to=vehicle"]
    end
    
    BP -->|"get_blueprint_library().find()"| FindBP
    FindBP -->|"Configure"| SetAttrs
    SetAttrs --> SpawnActor
    World -->|"world.spawn_actor()"| SpawnActor
    Transform -->|"Define position"| SpawnActor
    SpawnActor -->|"Attach to vehicle"| Attach
```

The integration process follows these steps:
1. Get the blueprint for the desired sensor from CARLA's blueprint library
2. Configure the sensor's attributes (image size, FOV, etc.)
3. Define the sensor's position and orientation relative to the vehicle
4. Spawn the sensor actor and attach it to the vehicle
5. Set up a callback function to process the sensor data

Sources: [simulation/sensors.py:26-33](), [simulation/sensors.py:67-74](), [simulation/sensors.py:110-116]()

## Sensor Data Processing

Each sensor type processes data differently:

| Sensor Type | Raw Data Format | Processing Method | Output Format | Used For |
|-------------|----------------|-------------------|--------------|----------|
| Front Camera | RGBA image | Conversion to CityScapesPalette, reshape to numpy array | 160x80x3 RGB array | RL state representation |
| Environment Camera | RGBA image | Reshape to numpy array, flip channels, create PyGame surface | 720x720 PyGame surface | Visual feedback |
| Collision Sensor | Impact vector | Calculate impact intensity | Scalar intensity value | Reward calculation, episode termination |

Sources: [simulation/sensors.py:35-44](), [simulation/sensors.py:76-87](), [simulation/sensors.py:118-125]()

## Configuration Constants

The sensor types are defined as constants in the `simulation/settings.py` file:

- `RGB_CAMERA`: Standard RGB camera used for the environment view
- `SSC_CAMERA`: Semantic Segmentation Camera used for the front view that feeds into the neural networks

These constants ensure consistent sensor types throughout the system.

Sources: [simulation/sensors.py:6]()

## Weak References and Garbage Collection

The sensors use Python's `weakref` module to create weak references to sensor objects. This is important for proper garbage collection in CARLA:

```mermaid
flowchart TD
    subgraph "Memory_Management"
        Strong["Strong Reference\nSensor Object"]
        Weak["Weak Reference\nweak_self"]
        Callback["Lambda Callback\nProcesses Sensor Data"]
        GC["Garbage Collector"]
    end
    
    Strong -->|"weakref.ref()"| Weak
    Weak -->|"Used in"| Callback
    Strong -->|"Can be collected if\nno other references"| GC
    Weak -->|"Doesn't prevent\ncollection"| GC
```

When sensors are no longer needed (e.g., when a vehicle is destroyed), the weak references allow the Python garbage collector to clean up the sensor objects properly, preventing memory leaks.

Sources: [simulation/sensors.py:21-23](), [simulation/sensors.py:62-63](), [simulation/sensors.py:105-107]()

---

# Page: Connection and Settings

# Connection and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/__pycache__/connection.cpython-37.pyc](simulation/__pycache__/connection.cpython-37.pyc)
- [simulation/__pycache__/settings.cpython-37.pyc](simulation/__pycache__/settings.cpython-37.pyc)
- [simulation/connection.py](simulation/connection.py)
- [simulation/sensors.py](simulation/sensors.py)

</details>



## Purpose and Scope

This page documents the connection mechanism to the CARLA simulator and the configuration settings that control the simulation environment. It covers the technical details of establishing a client-server connection with CARLA, setting up the simulation world, and configuring various simulation parameters. For information about the sensors used in the simulation, see [Sensors Configuration](#5.2).

## Connection Architecture

The connection to the CARLA simulator is managed through a dedicated module that handles client initialization, world loading, and error handling. This architecture ensures a stable interface between the reinforcement learning agents and the simulation environment.

```mermaid
flowchart TD
    subgraph "Connection Flow"
        A["Driver Script"] --> B["ClientConnection.setup()"]
        B --> C["carla.Client(HOST, PORT)"]
        C --> D["client.set_timeout(TIMEOUT)"]
        D --> E["client.load_world(town)"]
        E --> F["world.set_weather()"]
        F --> G["Return client, world"]
        G --> H["CarlaEnvironment"]
    end
    
    subgraph "Error Handling"
        B --> X["Exception"]
        X --> Y["error()"]
        Y --> Z["Version check"]
    end
```

Sources: [simulation/connection.py:16-46]()

## ClientConnection Class

The `ClientConnection` class is responsible for establishing and managing the connection to the CARLA simulator. It provides a clean interface for creating a client, loading a world, and handling any connection errors.

```mermaid
classDiagram
    class ClientConnection {
        -client
        -town
        -world
        +__init__(town)
        +setup()
        +error()
    }
    
    class carla.Client {
        +set_timeout()
        +load_world()
        +get_client_version()
        +get_server_version()
    }
    
    class carla.World {
        +set_weather()
    }
    
    ClientConnection --> carla.Client : creates
    carla.Client --> carla.World : loads
```

Sources: [simulation/connection.py:16-46]()

### Initialization

The connection requires a town parameter that specifies which CARLA map to load:

```python
def __init__(self, town):
    self.client = None
    self.town = town
```

Sources: [simulation/connection.py:17-19]()

### Setup Process

The setup method establishes the connection to the CARLA server:

1. Creates a `carla.Client` instance with the host and port
2. Sets a timeout for operations
3. Loads the specified town/world
4. Configures weather settings
5. Returns the client and world objects for further use

Sources: [simulation/connection.py:21-34]()

### Error Handling

The `error` method provides diagnostic information when a connection fails, including:

1. Client version
2. Server version
3. Version mismatch warning

This helps diagnose compatibility issues between the client and server versions.

Sources: [simulation/connection.py:37-46]()

## Simulation Settings

The system uses a centralized settings module that defines various parameters used throughout the simulation. These settings control everything from connection details to vehicle configuration and sensor parameters.

```mermaid
flowchart TD
    subgraph "Settings Categories"
        A["Connection Settings"]
        B["Simulation Parameters"]
        C["Vehicle Settings"]
        D["Sensor Configuration"]
        E["Environment Settings"]
    end
    
    A --- A1["HOST = 'localhost'"]
    A --- A2["PORT = 2000"]
    A --- A3["TIMEOUT = 2.0"]
    
    B --- B1["EPISODE_LENGTH = 600"]
    
    C --- C1["CAR_NAME = 'model3'"]
    
    D --- D1["RGB_CAMERA = 'sensor.camera.rgb'"]
    D --- D2["SSC_CAMERA = 'sensor.camera.semantic_segmentation'"]
    
    E --- E1["NUMBER_OF_VEHICLES"]
    E --- E2["NUMBER_OF_PEDESTRIANS"]
    E --- E3["CONTINUOUS_ACTION = True"]
    E --- E4["VISUAL_DISPLAY = True"]
```

Sources: [simulation/settings.py]()

### Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| HOST | CARLA server hostname | 'localhost' |
| PORT | CARLA server port | 2000 |
| TIMEOUT | Connection timeout in seconds | 2.0 |
| CAR_NAME | Vehicle model to use | 'model3' |
| EPISODE_LENGTH | Duration of simulation episodes | 600 |
| CONTINUOUS_ACTION | Whether to use continuous action space | True |
| VISUAL_DISPLAY | Whether to show visual rendering | True |
| RGB_CAMERA | Blueprint name for RGB camera | 'sensor.camera.rgb' |
| SSC_CAMERA | Blueprint name for semantic segmentation camera | 'sensor.camera.semantic_segmentation' |

Sources: [simulation/settings.py](), [simulation/sensors.py:6]()

## Connection Flow in System Context

The connection module serves as a bridge between the high-level reinforcement learning components and the low-level CARLA simulation. The following diagram illustrates how the connection fits into the overall system architecture:

```mermaid
sequenceDiagram
    participant Driver as "Driver Script"
    participant Env as "CarlaEnvironment"
    participant Connection as "ClientConnection"
    participant CARLA as "CARLA Simulator"
    participant Settings as "simulation.settings"
    
    Driver->>Env: create environment
    Env->>Connection: __init__(town)
    Connection->>Settings: import HOST, PORT, TIMEOUT
    Env->>Connection: setup()
    Connection->>CARLA: carla.Client(HOST, PORT)
    CARLA-->>Connection: client
    Connection->>CARLA: client.set_timeout(TIMEOUT)
    Connection->>CARLA: client.load_world(town)
    CARLA-->>Connection: world
    Connection->>CARLA: world.set_weather()
    Connection-->>Env: client, world
    Env->>Driver: environment ready
```

Sources: [simulation/connection.py:16-46]()

## Integration with Sensors

The connection component works closely with the sensor system. After establishing a connection and loading a world, the environment creates various sensors attached to the vehicle. The following diagram shows this relationship:

```mermaid
flowchart LR
    subgraph "Connection Layer"
        A["ClientConnection"]
        B["carla.Client"]
        C["carla.World"]
    end
    
    subgraph "Sensor Layer"
        D["CameraSensor"]
        E["CameraSensorEnv"]
        F["CollisionSensor"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    C --> F
    
    D --> G["world.spawn_actor(camera_bp)"]
    E --> H["world.spawn_actor(camera_bp)"]
    F --> I["world.spawn_actor(collision_bp)"]
```

Sources: [simulation/connection.py:16-46](), [simulation/sensors.py:13-126]()

## Usage Examples

### Establishing a Connection

To establish a connection to the CARLA simulator, the system typically follows this pattern:

```python
# Create a client connection with a specific town
connection = ClientConnection("Town05")

# Setup the connection and get client and world objects
client, world = connection.setup()

# These objects can then be used to interact with the CARLA simulator
```

Sources: [simulation/connection.py:16-46]()

### Configuring Settings

The settings are imported and used throughout the codebase. The centralized approach allows for easy modification of simulation parameters:

```python
# Import specific settings as needed
from simulation.settings import PORT, TIMEOUT, HOST, CAR_NAME

# Use settings in code
client = carla.Client(HOST, PORT)
client.set_timeout(TIMEOUT)
```

Sources: [simulation/connection.py:14](), [simulation/sensors.py:6]()

## Best Practices

1. **Error Handling**: Always check for connection errors and version mismatches between client and server.
2. **Timeout Configuration**: Set appropriate timeouts based on network conditions and load.
3. **Version Compatibility**: Ensure the CARLA client and server versions match.
4. **Settings Management**: Use the centralized settings module for configuration rather than hardcoding values.

## Related Components

The connection and settings components interact with several other parts of the system:

- **Environment**: Uses the connection to create and manage the simulation world.
- **Sensors**: Depend on the connection to spawn and attach sensors to vehicles.
- **Driver Scripts**: Configure the environment including connections and settings.

For more details on these components, refer to the respective wiki pages.

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/off_policy/ddqn/agent.py](networks/off_policy/ddqn/agent.py)
- [networks/off_policy/ddqn/dueling_dqn.py](networks/off_policy/ddqn/dueling_dqn.py)
- [networks/off_policy/replay_buffer.py](networks/off_policy/replay_buffer.py)
- [networks/on_policy/ppo/agent.py](networks/on_policy/ppo/agent.py)

</details>



This page provides an overview of the reinforcement learning (RL) agents implemented in this autonomous driving system. We'll examine the architecture and implementation of both the continuous and discrete control agents, their components, and how they interact with the CARLA environment. For detailed information about the specific implementations of PPO and DDQN, see [PPO Implementation](#6.1) and [DDQN Implementation](#6.2) respectively.

## Overview

The system implements two different reinforcement learning algorithms for autonomous driving:

1. **Proximal Policy Optimization (PPO)** - For continuous action spaces
2. **Dueling Deep Q-Network (DDQN)** - For discrete action spaces

Each agent is designed to learn optimal driving behaviors through interactions with the CARLA environment, using preprocessed visual inputs from the VAE encoder to make driving decisions.

```mermaid
graph TD
    subgraph "RL Agents Architecture Overview"
        CarlaEnv[("CARLA Environment")]
        
        subgraph "Agent Selection"
            ActionType{"Action Type?"}
            ActionType -->|"Continuous (steering, throttle)"| PPO
            ActionType -->|"Discrete (predefined actions)"| DDQN
        end
        
        subgraph "PPO Components"
            PPO["PPOAgent Class"] --> ActorCritic["ActorCritic Network"]
            PPO --> PPOBuffer["Buffer Class"]
        end
        
        subgraph "DDQN Components"
            DDQN["DQNAgent Class"] --> DuelingDQN["DuelingDQnetwork Class"]
            DDQN --> ReplayBuffer["ReplayBuffer Class"]
        end
        
        VAE["Variational Autoencoder"] --> PPO
        VAE --> DDQN
        
        PPO --> CarlaEnv
        DDQN --> CarlaEnv
    end
```

Sources: [networks/on_policy/ppo/agent.py:28-52](), [networks/off_policy/ddqn/agent.py:9-24]()

## Agent Components

Both reinforcement learning implementations consist of multiple components that work together to enable learning and decision-making:

```mermaid
classDiagram
    class PPOAgent {
        +Buffer memory
        +ActorCritic policy
        +ActorCritic old_policy
        +get_action()
        +learn()
        +save()
        +load()
    }
    
    class Buffer {
        +observation[]
        +actions[]
        +log_probs[]
        +rewards[]
        +dones[]
        +clear()
    }
    
    class DQNAgent {
        +ReplayBuffer replay_buffer
        +DuelingDQnetwork q_network_eval
        +DuelingDQnetwork q_network_target
        +get_action()
        +learn()
        +save_model()
        +load_model()
    }
    
    class ReplayBuffer {
        +state_memory
        +new_state_memory
        +action_memory
        +reward_memory
        +terminal_memory
        +save_transition()
        +sample_buffer()
    }
    
    class DuelingDQnetwork {
        +Linear1
        +V (value stream)
        +A (advantage stream)
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    PPOAgent --> Buffer: contains
    DQNAgent --> ReplayBuffer: contains
    DQNAgent --> DuelingDQnetwork: contains 2 instances
```

Sources: [networks/on_policy/ppo/agent.py:12-26](), [networks/on_policy/ppo/agent.py:28-52](), [networks/off_policy/ddqn/agent.py:9-24](), [networks/off_policy/replay_buffer.py:7-43](), [networks/off_policy/ddqn/dueling_dqn.py:8-42]()

## PPO Agent

The Proximal Policy Optimization agent is designed for continuous control tasks, allowing precise management of steering and throttle. PPO is an on-policy algorithm that directly learns a policy (mapping from states to actions).

### Architecture

The PPO implementation consists of:

1. **PPOAgent class** - Main class that handles agent interactions and learning
2. **Buffer class** - Stores trajectories for on-policy learning
3. **ActorCritic network** - Neural network that outputs both action distributions and value estimates

### Key Features

- Maintains two policy networks: current policy and old policy
- Uses a clipped objective function to prevent too large policy updates
- Employs action standard deviation decay to balance exploration and exploitation
- Stores complete trajectories in memory for on-policy updates

### Data Flow

```mermaid
sequenceDiagram
    participant Env as "CARLA Environment"
    participant VAE as "VAE Encoder"
    participant Agent as "PPOAgent"
    participant Buffer as "Memory Buffer"
    participant ActorCritic as "ActorCritic Network"
    
    Env->>VAE: Raw observation
    VAE->>Agent: Encoded state
    Agent->>ActorCritic: Forward encoded state
    ActorCritic->>Agent: Action distribution
    Agent->>Buffer: Store (state, action, log_prob)
    Agent->>Env: Execute action
    Env->>Agent: Reward, next state, done
    Agent->>Buffer: Store reward, done
    
    loop For each update iteration
        Agent->>Buffer: Get stored trajectories
        Agent->>ActorCritic: Update policy
        Agent->>ActorCritic: Copy updated weights to old policy
    end
    
    Agent->>Buffer: Clear memory
```

Sources: [networks/on_policy/ppo/agent.py:28-148]()

## DDQN Agent

The Dueling Deep Q-Network agent is designed for discrete action spaces, where the vehicle chooses from predefined actions. DDQN is an off-policy algorithm that learns a value function to determine the best action.

### Architecture

The DDQN implementation consists of:

1. **DQNAgent class** - Main class that manages action selection and learning
2. **ReplayBuffer class** - Stores experiences for off-policy learning
3. **DuelingDQnetwork class** - Neural network with separate value and advantage streams

### Key Features

- Employs dueling architecture with separate value and advantage streams
- Uses epsilon-greedy exploration strategy with decaying epsilon
- Maintains two networks: evaluation and target networks
- Periodically copies weights from evaluation to target network
- Stores transitions in replay buffer for experience replay

### Data Flow

```mermaid
sequenceDiagram
    participant Env as "CARLA Environment"
    participant VAE as "VAE Encoder"
    participant Agent as "DQNAgent"
    participant EvalNet as "Evaluation Network"
    participant TargetNet as "Target Network"
    participant Buffer as "Replay Buffer"
    
    Env->>VAE: Raw observation
    VAE->>Agent: Encoded state
    
    alt Exploration (random action)
        Agent->>Agent: Select random action with probability ε
    else Exploitation
        Agent->>EvalNet: Forward encoded state
        EvalNet->>Agent: Q-values
        Agent->>Agent: Select action with highest Q-value
    end
    
    Agent->>Env: Execute action
    Env->>Agent: Reward, next state, done
    Agent->>Buffer: Store (state, action, reward, next_state, done)
    
    loop Every learning step
        Agent->>Buffer: Sample batch of transitions
        Agent->>EvalNet: Compute current Q-values
        Agent->>TargetNet: Compute target Q-values
        Agent->>EvalNet: Update weights via backpropagation
    end
    
    loop Every REPLACE_NETWORK steps
        Agent->>TargetNet: Copy weights from evaluation network
    end
```

Sources: [networks/off_policy/ddqn/agent.py:9-81](), [networks/off_policy/replay_buffer.py:7-43](), [networks/off_policy/ddqn/dueling_dqn.py:8-42]()

## Agent Integration with Environment

Both agents are designed to work with the encoded state representation from the Variational Autoencoder. This integration allows the agents to process high-dimensional image data in a compact latent space representation.

```mermaid
graph TD
    subgraph "Agent Integration"
        CarlaEnv["CARLA Environment"] -->|"Raw Sensory Data"| VAE["Variational Autoencoder"]
        VAE -->|"Encoded State"| Agent["RL Agent (PPO/DDQN)"]
        Agent -->|"Action"| CarlaEnv
        CarlaEnv -->|"Reward, Next State"| Agent
        
        subgraph "State Processing"
            RawInput["Camera Image"] -->|"Encoding"| LatentVector["Latent Vector"]
            SpeedInfo["Vehicle Speed"] --> StateVector["Combined State Vector"]
            LatentVector --> StateVector
        end
        
        subgraph "Action Processing"
            Agent -->|"PPO: Continuous"| ContinuousAction["Steering, Throttle"]
            Agent -->|"DDQN: Discrete"| DiscreteAction["Predefined Actions"]
        end
    end
```

Sources: [networks/on_policy/ppo/agent.py:39-46](), [networks/off_policy/ddqn/agent.py:15-23]()

## Key Differences Between Agents

| Feature | PPO Agent | DDQN Agent |
|---------|----------|------------|
| Action Space | Continuous (steering, throttle) | Discrete (predefined actions) |
| Algorithm Type | On-policy | Off-policy |
| Memory Structure | Trajectory Buffer | Replay Buffer with random sampling |
| Network Architecture | Actor-Critic with shared features | Dueling network with value and advantage streams |
| Exploration Strategy | Action standard deviation | Epsilon-greedy with decay |
| Update Mechanism | Multiple iterations on collected trajectories | Single update per step with target network |

Sources: [networks/on_policy/ppo/agent.py:28-148](), [networks/off_policy/ddqn/agent.py:9-81]()

## Saving and Loading Models

Both agents provide mechanisms to save and load trained models, allowing for continued training and deployment of pretrained policies:

### PPO Agent

```python
# Saving a model
agent.save()  # Saves to checkpoint directory with incrementing number

# Loading a model
agent.load()  # Loads the latest checkpoint
```

Sources: [networks/on_policy/ppo/agent.py:132-148]()

### DDQN Agent

```python
# Saving a model
agent.save_model()  # Saves both evaluation and target networks

# Loading a model
agent.load_model()  # Loads both networks from checkpoints
```

Sources: [networks/off_policy/ddqn/agent.py:44-50](), [networks/off_policy/ddqn/dueling_dqn.py:37-41]()

## Common Hyperparameters

Both agents utilize several hyperparameters defined in the parameters.py file:

- **GAMMA** - Discount factor for future rewards
- **LEARNING_RATE** - Learning rate for optimization
- **BATCH_SIZE** - Batch size for training
- **MEMORY_SIZE** - Size of memory/buffer for storing experiences
- **EPSILON** - Initial exploration rate (DDQN)
- **EPSILON_DECAY** - Rate of exploration decay (DDQN)
- **POLICY_CLIP** - Clipping parameter for PPO

These parameters can be adjusted to optimize agent performance for different driving scenarios.

Sources: [networks/on_policy/ppo/agent.py:34-37](), [networks/off_policy/ddqn/agent.py:12-16]()

---

# Page: PPO Implementation

# PPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/on_policy/ppo/__pycache__/agent.cpython-37.pyc](networks/on_policy/ppo/__pycache__/agent.cpython-37.pyc)
- [networks/on_policy/ppo/__pycache__/ppo.cpython-37.pyc](networks/on_policy/ppo/__pycache__/ppo.cpython-37.pyc)
- [networks/on_policy/ppo/agent.py](networks/on_policy/ppo/agent.py)
- [networks/on_policy/ppo/ppo.py](networks/on_policy/ppo/ppo.py)

</details>



This page documents the Proximal Policy Optimization (PPO) implementation used for continuous control in the autonomous driving system. PPO is an on-policy reinforcement learning algorithm that offers stability and sample efficiency advantages when training agents in continuous action spaces, such as steering and throttle control in autonomous vehicles.

For information about discrete action space implementation, see [DDQN Implementation](#6.2).

## PPO Overview and Architecture

PPO is a policy gradient method that uses a "clipped" objective function to constrain policy updates, preventing too large policy changes that could destabilize training. The implementation in this repository follows the standard PPO approach with an actor-critic architecture.

```mermaid
flowchart TD
    subgraph "PPO Components"
        direction TB
        PPOAgent["PPOAgent Class"]
        ActorCritic["ActorCritic Class"]
        Buffer["Buffer Class"]
        
        subgraph "Neural Networks"
            Actor["Actor Network"]
            Critic["Critic Network"]
        end
        
        PPOAgent -->|"uses"| ActorCritic
        PPOAgent -->|"stores experiences in"| Buffer
        ActorCritic -->|"contains"| Actor
        ActorCritic -->|"contains"| Critic
    end
    
    subgraph "Training Process"
        Observation["Observation"]
        Action["Action"]
        Reward["Reward"]
        Update["Policy Update"]
    end
    
    Observation -->|"input to"| PPOAgent
    PPOAgent -->|"outputs"| Action
    Action -->|"results in"| Reward
    Reward -->|"used for"| Update
    Update -->|"modifies"| PPOAgent
```

Sources: [networks/on_policy/ppo/agent.py:28-148](), [networks/on_policy/ppo/ppo.py:10-91]()

## System Components

### Buffer Class

The `Buffer` class is a simple data structure that stores trajectory information during training:

```mermaid
classDiagram
    class Buffer {
        +observation: list
        +actions: list
        +log_probs: list
        +rewards: list
        +dones: list
        +__init__()
        +clear()
    }
```

This buffer is used to collect experiences as the agent interacts with the environment. After each update, the buffer is cleared to make room for new experiences.

Sources: [networks/on_policy/ppo/agent.py:12-26]()

### ActorCritic Network

The `ActorCritic` class implements a neural network that contains both policy (actor) and value function (critic) networks:

```mermaid
classDiagram
    class ActorCritic {
        +obs_dim: int
        +action_dim: int
        +device: torch.device
        +cov_var: torch.Tensor
        +cov_mat: torch.Tensor
        +actor: nn.Sequential
        +critic: nn.Sequential
        +__init__(obs_dim, action_dim, action_std_init)
        +forward()
        +set_action_std(new_action_std)
        +get_value(obs)
        +get_action_and_log_prob(obs)
        +evaluate(obs, action)
    }
```

The architecture of the actor and critic networks is as follows:

```mermaid
flowchart LR
    subgraph "Actor Network"
        A_Input["Input (obs_dim)"] --> A_FC1["FC(obs_dim, 500)"] 
        A_FC1 --> A_Tanh1["Tanh"] 
        A_Tanh1 --> A_FC2["FC(500, 300)"] 
        A_FC2 --> A_Tanh2["Tanh"] 
        A_Tanh2 --> A_FC3["FC(300, 100)"] 
        A_FC3 --> A_Tanh3["Tanh"] 
        A_FC3 --> A_FC4["FC(100, action_dim)"] 
        A_FC4 --> A_Tanh4["Tanh"] 
        A_Tanh4 --> A_Output["Output (action_dim)"]
    end

    subgraph "Critic Network"
        C_Input["Input (obs_dim)"] --> C_FC1["FC(obs_dim, 500)"] 
        C_FC1 --> C_Tanh1["Tanh"] 
        C_Tanh1 --> C_FC2["FC(500, 300)"] 
        C_FC2 --> C_Tanh2["Tanh"] 
        C_Tanh2 --> C_FC3["FC(300, 100)"] 
        C_FC3 --> C_Tanh3["Tanh"] 
        C_Tanh3 --> C_FC4["FC(100, 1)"]
        C_FC4 --> C_Output["Output (1)"]
    end
```

Key functions:
- `get_action_and_log_prob`: Samples an action from a multivariate normal distribution based on the actor's output and returns both the action and its log probability
- `evaluate`: Evaluates a batch of observations and actions, returning log probabilities, values, and entropy
- `set_action_std`: Sets the standard deviation for the action distribution, controlling exploration

Sources: [networks/on_policy/ppo/ppo.py:10-91]()

### PPO Agent

The `PPOAgent` class implements the PPO algorithm and manages the training process:

```mermaid
classDiagram
    class PPOAgent {
        +obs_dim: int
        +action_dim: int
        +clip: float
        +gamma: float
        +n_updates_per_iteration: int
        +lr: float
        +action_std: float
        +encode: EncodeState
        +memory: Buffer
        +town: string
        +checkpoint_file_no: int
        +policy: ActorCritic
        +optimizer: torch.optim.Adam
        +old_policy: ActorCritic
        +MseLoss: nn.MSELoss
        +__init__(town, action_std_init)
        +get_action(obs, train)
        +set_action_std(new_action_std)
        +decay_action_std(action_std_decay_rate, min_action_std)
        +learn()
        +save()
        +chkpt_save()
        +load()
    }
```

Sources: [networks/on_policy/ppo/agent.py:28-148]()

## PPO Training Process

The PPO training process follows these steps:

```mermaid
sequenceDiagram
    participant Environment
    participant PPOAgent
    participant Buffer
    participant ActorCritic as "Actor-Critic Networks"
    
    Note over Environment,ActorCritic: Interaction Phase
    
    loop For each step in an episode
        Environment->>PPOAgent: Observation
        PPOAgent->>ActorCritic: Forward observation through old_policy
        ActorCritic->>PPOAgent: Return action and log probability
        
        alt Training mode
            PPOAgent->>Buffer: Store observation, action, log_prob
        end
        
        PPOAgent->>Environment: Execute action
        Environment->>PPOAgent: Return reward, next observation, done flag
        PPOAgent->>Buffer: Store reward, done flag
    end
    
    Note over Environment,ActorCritic: Learning Phase
    
    PPOAgent->>PPOAgent: Calculate discounted returns
    
    loop For n_updates_per_iteration
        PPOAgent->>ActorCritic: Evaluate collected states and actions
        ActorCritic->>PPOAgent: Return new log_probs, values, entropy
        PPOAgent->>PPOAgent: Calculate PPO loss with clipped objective
        PPOAgent->>ActorCritic: Update policy networks via optimizer
    end
    
    PPOAgent->>ActorCritic: Copy updated policy to old_policy
    PPOAgent->>Buffer: Clear buffer
```

The core learning algorithm in the `learn` method performs these key operations:

1. Calculate discounted rewards (Monte Carlo returns)
2. Normalize rewards for stable training
3. Retrieve stored experiences from the buffer
4. Perform multiple optimization iterations:
   - Evaluate current observations and actions with the updated policy
   - Calculate advantages (rewards - values)
   - Compute the PPO clipped surrogate loss
   - Update the policy network using gradient descent
5. Copy the updated policy to the "old policy" used for action selection
6. Clear the experience buffer

Sources: [networks/on_policy/ppo/agent.py:82-129]()

## PPO Objective Function

The core of PPO is its objective function, implemented in the `learn` method:

```
loss = -torch.min(surr1, surr2) + 0.5*self.MseLoss(values, rewards) - 0.01*dist_entropy
```

Where:
- `surr1 = ratios * advantages`
- `surr2 = torch.clamp(ratios, 1-self.clip, 1+self.clip) * advantages`
- `ratios = torch.exp(logprobs - old_logprobs.detach())`

This objective:
1. Limits the policy update size through clipping to maintain stability
2. Includes a value function loss term to train the critic
3. Adds an entropy bonus to encourage exploration

Sources: [networks/on_policy/ppo/agent.py:120-121]()

## Exploration Control

The PPO implementation includes mechanisms to control exploration through the action standard deviation:

```mermaid
flowchart TB
    Init["Initialize action_std"]
    GetAction["Sample action from<br>multivariate normal distribution"]
    Decay["Decay action_std over time"]
    Learning["Policy learning"]
    
    Init -->|"Starting value"| GetAction
    GetAction -->|"Exploration vs exploitation trade-off"| Learning
    Learning --> Decay
    Decay -->|"Reduced value"| GetAction
```

The functions `set_action_std` and `decay_action_std` allow controlling the exploration-exploitation trade-off during training.

Sources: [networks/on_policy/ppo/agent.py:68-79](), [networks/on_policy/ppo/ppo.py:50-52]()

## Model Persistence

The PPO implementation includes methods to save and load trained models:

1. `save()`: Saves the current policy to a checkpoint file
2. `chkpt_save()`: Saves the policy, updating the current checkpoint if it exists
3. `load()`: Loads the policy from the latest checkpoint

Checkpoints are stored in the directory specified by `PPO_CHECKPOINT_DIR` with town-specific subdirectories.

Sources: [networks/on_policy/ppo/agent.py:132-148]()

## Key Hyperparameters

The main hyperparameters that control the PPO algorithm:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `clip` | Clipping parameter for PPO (from POLICY_CLIP) | Set from parameters.py |
| `gamma` | Discount factor for rewards | Set from parameters.py |
| `n_updates_per_iteration` | Number of optimization epochs per batch | 7 |
| `lr` | Learning rate | Set from PPO_LEARNING_RATE |
| `action_std_init` | Initial standard deviation for action distribution | 0.4 |

Sources: [networks/on_policy/ppo/agent.py:34-38]()

## Integration with the System

The PPO implementation integrates with the rest of the system through the driver scripts and environment:

```mermaid
flowchart LR
    subgraph "System Integration"
        Driver["continuous_driver.py"]
        CarlaEnv["CarlaEnvironment"]
        VAE["VAE Encoder"]
        PPOAgent["PPOAgent"]
        CARLA["CARLA Simulator"]
    end
    
    Driver -->|"Initializes"| PPOAgent
    Driver -->|"Initializes"| CarlaEnv
    Driver -->|"Initializes"| VAE
    
    CarlaEnv -->|"Interfaces with"| CARLA
    CarlaEnv -->|"Provides observations to"| VAE
    VAE -->|"Encodes observations for"| PPOAgent
    PPOAgent -->|"Provides actions to"| CarlaEnv
    CarlaEnv -->|"Provides rewards to"| PPOAgent
```

The PPO implementation is specifically designed for continuous control tasks, making it suitable for the autonomous driving problem where precise control over steering angle and throttle is required.

Sources: [networks/on_policy/ppo/agent.py:28-148]()

---

# Page: DDQN Implementation

# DDQN Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/off_policy/ddqn/agent.py](networks/off_policy/ddqn/agent.py)
- [networks/off_policy/ddqn/dueling_dqn.py](networks/off_policy/ddqn/dueling_dqn.py)
- [networks/off_policy/replay_buffer.py](networks/off_policy/replay_buffer.py)

</details>



## Purpose and Scope

This document details the implementation of the Dueling Double Deep Q-Network (DDQN) in the autonomous driving system. The DDQN is used for discrete action space control, allowing the vehicle to navigate through the CARLA environment using a finite set of predefined actions. This page focuses on the technical implementation of the DDQN agent and its components, including network architecture, replay buffer, and training algorithm.

For information about the continuous action space approach using PPO, see [PPO Implementation](#6.1).

## DDQN Algorithm Overview

The DDQN implementation combines two key improvements over standard DQN:

1. **Double Q-learning**: Utilizes separate evaluation and target networks to reduce value overestimation bias
2. **Dueling architecture**: Splits the network into value and advantage streams, enabling better performance in states where actions don't affect outcomes significantly

```mermaid
flowchart TD
    subgraph "DDQN Architecture"
        Input["Input State<br>(Latent Representation)"] --> Linear["Neural Network Layers"]
        Linear --> Fork
        Fork --> ValueStream["Value Stream<br>(State Value Estimation)"]
        Fork --> AdvStream["Advantage Stream<br>(Action Advantage Estimation)"]
        ValueStream --> V["V(s)"]
        AdvStream --> A["A(s,a)"]
        V --> Q["Q-Value Calculation<br>Q(s,a) = V(s) + (A(s,a) - mean(A(s)))"]
        A --> Q
        Q --> Action["Action Selection"]
    end
```

Sources: [networks/off_policy/ddqn/dueling_dqn.py:8-35](), [networks/off_policy/ddqn/agent.py:28-36]()

## Core Components

The DDQN implementation consists of three primary components:

```mermaid
classDiagram
    class DQNAgent {
      -gamma
      -epsilon
      -action_space
      -ReplayBuffer replay_buffer
      -DuelingDQnetwork q_network_eval
      -DuelingDQnetwork q_network_target
      +get_action()
      +save_transition()
      +learn()
      +decrease_epsilon()
      +save_model()
      +load_model()
    }
    
    class DuelingDQnetwork {
      -n_actions
      -checkpoint_file
      -Linear1
      -V
      -A
      -optimizer
      -loss
      -device
      +forward()
      +save_checkpoint()
      +load_checkpoint()
    }
    
    class ReplayBuffer {
      -buffer_size
      -counter
      -state_memory
      -action_memory
      -reward_memory
      -new_state_memory
      -terminal_memory
      +save_transition()
      +sample_buffer()
    }
    
    DQNAgent --> DuelingDQnetwork : "uses evaluation network"
    DQNAgent --> DuelingDQnetwork : "uses target network"
    DQNAgent --> ReplayBuffer : "stores experiences"
```

Sources: [networks/off_policy/ddqn/agent.py:9-81](), [networks/off_policy/ddqn/dueling_dqn.py:8-43](), [networks/off_policy/replay_buffer.py:7-43]()

### DuelingDQnetwork

The `DuelingDQnetwork` class implements the neural network architecture for the dueling DDQN algorithm.

```mermaid
flowchart TD
    subgraph "DuelingDQnetwork Architecture"
        Input["Input (100-dim)"] --> Linear1["Linear1 Layers<br>100 → 256 → 128 → 64"]
        Linear1 --> ValueHead["Value Head (V)<br>64 → 1"]
        Linear1 --> AdvHead["Advantage Head (A)<br>64 → n_actions"]
        ValueHead --> QValue["Q-Value Computation"]
        AdvHead --> QValue
    end
```

Key implementation details:
- Implemented in `networks/off_policy/ddqn/dueling_dqn.py`
- Takes a 100-dimensional input (95-dim latent representation + 5 additional features)
- Uses a shared feature extraction network followed by separate value and advantage heads
- The value stream estimates the state value V(s)
- The advantage stream estimates the advantage of each action A(s,a)
- Combines V and A to produce Q-values: Q(s,a) = V(s) + (A(s,a) - mean(A(s)))
- Uses Adam optimizer with a configurable learning rate
- Supports saving and loading model checkpoints

Sources: [networks/off_policy/ddqn/dueling_dqn.py:8-43]()

### ReplayBuffer

The `ReplayBuffer` class provides experience storage and sampling for the DDQN agent.

Key implementation details:
- Implemented in `networks/off_policy/replay_buffer.py`
- Stores transitions as (state, action, reward, next_state, done) tuples
- Uses fixed-size tensor-based storage for efficient memory usage
- Implements circular buffer behavior when maximum size is reached
- Supports random batch sampling for experience replay

Sources: [networks/off_policy/replay_buffer.py:7-43]()

### DQNAgent

The `DQNAgent` class orchestrates the learning process using the dueling network and replay buffer.

Key implementation details:
- Implemented in `networks/off_policy/ddqn/agent.py`
- Maintains two network instances (evaluation and target) for double Q-learning
- Implements epsilon-greedy exploration with annealing
- Handles saving and loading of both networks
- Implements the DDQN learning algorithm with dueling architecture

Sources: [networks/off_policy/ddqn/agent.py:9-81]()

## Training Process

The DDQN training process follows a standard reinforcement learning loop with experience replay:

```mermaid
flowchart TD
    subgraph "DDQN Training Process"
        Start["Initialize Agent"] --> Observe["Observe State"]
        Observe --> SelectAction["Select Action<br>(Epsilon-Greedy)"]
        SelectAction --> ExecuteAction["Execute Action<br>in Environment"]
        ExecuteAction --> StoreTransition["Store Transition<br>in ReplayBuffer"]
        StoreTransition --> CheckBatch{"Buffer has<br>enough samples?"}
        CheckBatch -- "No" --> Observe
        CheckBatch -- "Yes" --> BatchLearn["Sample Batch and<br>Update Network"]
        BatchLearn --> CheckSync{"Time to update<br>target network?"}
        CheckSync -- "Yes" --> SyncNetworks["Copy Eval Network<br>to Target Network"]
        CheckSync -- "No" --> DecreaseEpsilon["Decrease Epsilon"]
        SyncNetworks --> DecreaseEpsilon
        DecreaseEpsilon --> Observe
    end
```

The key aspects of the training algorithm are:

1. **Experience Collection**:
   - Agent observes the current state
   - Selects an action using epsilon-greedy policy
   - Executes the action and observes reward and next state
   - Stores the transition in the replay buffer

2. **Network Update**:
   - Sample random batch of transitions from the replay buffer
   - Compute target Q-values using the target network
   - Compute current Q-values using the evaluation network
   - Calculate loss and update the evaluation network

3. **Target Network Synchronization**:
   - Periodically copy weights from evaluation network to target network
   - This frequency is controlled by the `REPLACE_NETWORK` parameter

4. **Exploration Control**:
   - Gradually decrease epsilon from initial value to final value
   - This process is governed by `EPSILON_DECREMENT`

Sources: [networks/off_policy/ddqn/agent.py:52-81]()

## Integration with CARLA Environment

The DDQN agent integrates with the CARLA environment through the following pipeline:

```mermaid
flowchart LR
    subgraph "CARLA Simulator"
        World["Virtual World"]
        Sensors["Camera Sensors"]
    end
    
    subgraph "Processing Pipeline"
        RawImage["Raw Camera Input"] --> VAE["VAE Encoder"]
        VAE --> LatentState["Latent State<br>Representation"]
        LatentState --> AuxFeatures["Auxiliary Features<br>Concatenation"]
        AuxFeatures --> DDQNState["DDQN Input State<br>(100-dim)"]
    end
    
    subgraph "DDQN Agent"
        DDQNState --> EvalNetwork["Evaluation Network<br>(DuelingDQnetwork)"]
        EvalNetwork --> ActionSelection["Action Selection<br>(Epsilon-Greedy)"]
        ActionSelection --> DiscreteAction["Discrete Action<br>(Control Command)"]
    end
    
    World --> Sensors
    Sensors --> RawImage
    DiscreteAction --> World
```

The agent receives a processed state representation (latent encoding of visual input plus auxiliary features) and outputs discrete control commands that are executed in the CARLA simulator.

Sources: [networks/off_policy/ddqn/agent.py:28-36](), [networks/off_policy/ddqn/dueling_dqn.py:14-21]()

## Configuration Parameters

The DDQN implementation is configured through several hyperparameters defined in `parameters.py`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `GAMMA` | Discount factor for future rewards | Defined in parameters.py |
| `DQN_LEARNING_RATE` | Learning rate for network optimization | Defined in parameters.py |
| `EPSILON` | Initial exploration rate | Defined in parameters.py |
| `EPSILON_END` | Final exploration rate | Defined in parameters.py |
| `EPSILON_DECREMENT` | Rate of epsilon decay | Defined in parameters.py |
| `MEMORY_SIZE` | Replay buffer capacity | Defined in parameters.py |
| `BATCH_SIZE` | Batch size for training | Defined in parameters.py |
| `REPLACE_NETWORK` | Update frequency for target network | Defined in parameters.py |
| `DQN_CHECKPOINT_DIR` | Directory for saving model checkpoints | Defined in parameters.py |
| `MODEL_ONLINE` | Filename for evaluation network | Defined in parameters.py |
| `MODEL_TARGET` | Filename for target network | Defined in parameters.py |

Sources: [networks/off_policy/ddqn/agent.py:12-17](), [networks/off_policy/ddqn/dueling_dqn.py:5-26]()

## Learning Algorithm Details

The core DDQN learning algorithm is implemented in the `learn()` method of the `DQNAgent` class. The algorithm follows these key steps:

1. **Sample batch** from replay buffer
2. **Forward pass** through evaluation network to get current Q-values
3. **Forward pass** through target network to get next state Q-values
4. **Calculate target Q-values** using the Bellman equation: Q(s,a) = r + γ·max Q(s',a')
5. **Calculate loss** between current and target Q-values
6. **Update evaluation network** through backpropagation
7. **Periodically update target network** with evaluation network weights

A critical component is the computation of Q-values from the dueling network outputs:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s)))
```

This formulation helps in stabilizing learning by separately estimating the state value and the relative advantage of each action.

Sources: [networks/off_policy/ddqn/agent.py:52-81](), [networks/off_policy/ddqn/dueling_dqn.py:31-35]()

## Usage in the Autonomous Driving System

The DDQN agent is primarily used with the discrete action space for autonomous driving in CARLA. For details on how to run experiments using the DDQN implementation, see [Discrete Action Space (DDQN)](#4.2).

The discrete action space provides a simplified control mechanism where the agent selects from predefined control commands (such as "turn left", "accelerate", "brake") rather than continuous control values.

---

# Page: Variational Autoencoder

# Variational Autoencoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoencoder/vae.py](autoencoder/vae.py)

</details>



## Purpose and Overview

This document describes the Variational Autoencoder (VAE) component used in the autonomous driving system. The VAE serves as a dimensionality reduction tool that compresses high-dimensional visual inputs from the CARLA simulator into a more manageable latent representation. This compression makes learning more efficient for the reinforcement learning agents by providing a compact state representation.

For information about how the VAE integrates with the PPO agent, see [VAE + PPO Pipeline](#2.1). For details on the reinforcement learning agents, see [Reinforcement Learning Agents](#6).

Sources: [README.md:91-97](), [README.md:107-112]()

## VAE in the System Architecture

```mermaid
flowchart TD
    subgraph "CARLA Simulator"
        Camera["Camera Sensor"]
    end

    subgraph "Preprocessing"
        SemanticSeg["Semantic Segmentation\n160x80 pixels\n38,400 dimensions"]
    end

    subgraph "VAE Components"
        Encoder["VariationalEncoder\n(encoder.py)"]
        Decoder["Decoder\n(decoder.py)"]
    end

    subgraph "Reinforcement Learning"
        LatentSpace["Latent Space\n(95 dimensions)"]
        RLAgent["RL Agent\n(PPO/DDQN)"]
    end

    Camera --> SemanticSeg
    SemanticSeg --> Encoder
    Encoder --> LatentSpace
    LatentSpace -- "During Training" --> Decoder
    LatentSpace --> RLAgent
    Decoder -- "Image Reconstruction" --> SemanticSeg
```

The VAE operates as a bridge between the raw visual input from the CARLA simulator and the reinforcement learning agents. The diagram above illustrates how the VAE processes semantically segmented images and produces a low-dimensional latent representation that is then used by the RL agents.

Sources: [README.md:91-97](), [autoencoder/vae.py:1-46]()

## Implementation Architecture

```mermaid
classDiagram
    class VariationalAutoencoder {
        +encoder: VariationalEncoder
        +decoder: Decoder
        +forward(x)
        +save()
        +load()
    }

    class VariationalEncoder {
        -encoder_layers: nn.Sequential
        -fc_mu: nn.Linear
        -fc_var: nn.Linear
        +kl: Tensor
        +forward(x)
        +reparameterize(mu, log_var)
        +save()
        +load()
    }

    class Decoder {
        -decoder_input: nn.Linear
        -decoder_layers: nn.Sequential
        +forward(z)
        +save()
        +load()
    }

    VariationalAutoencoder --> VariationalEncoder : contains
    VariationalAutoencoder --> Decoder : contains
```

The VAE consists of two main components:

1. **VariationalEncoder**: Compresses the input image into a latent representation with two outputs - mean (μ) and log-variance (log σ²) vectors, which are used to sample the latent vector z.

2. **Decoder**: Reconstructs the original image from the latent vector z.

The `VariationalAutoencoder` class wraps both components and provides methods for forward pass, saving, and loading the model.

Sources: [autoencoder/vae.py:25-45]()

## Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| Latent Space Dimension | 95 | The size of the latent vector that represents the compressed state |
| Input Dimensions | 160x80x3 | The dimensions of the input image (height x width x channels) |
| Batch Size | 32 | Number of samples processed in each training batch |
| Learning Rate | 1e-4 | The learning rate used for the Adam optimizer |
| Number of Epochs | 50 | The number of complete passes through the training dataset |

Sources: [autoencoder/vae.py:15-19]()

## Data Flow and Processing

```mermaid
flowchart LR
    subgraph "Input"
        RawImage["Raw Camera Image\n(RGB)"]
    end

    subgraph "Preprocessing"
        SemanticImage["Semantic Segmentation\n(160x80)"]
    end

    subgraph "VAE Processing"
        Encoding["Encoder Network"]
        MuVar["μ and log σ²\nVectors"]
        Sampling["Reparameterization\nTrick"]
        LatentZ["Latent Vector z\n(95 dimensions)"]
        Decoding["Decoder Network"]
        Reconstruction["Reconstructed Image\n(160x80)"]
    end

    subgraph "RL Integration"
        FrozenEncoder["Frozen Encoder"]
        RLInput["Input to RL Agent"]
    end

    RawImage --> SemanticImage
    SemanticImage --> Encoding
    Encoding --> MuVar
    MuVar --> Sampling
    Sampling --> LatentZ
    LatentZ --> Decoding
    Decoding --> Reconstruction
    
    LatentZ -- "During Training" --> FrozenEncoder
    FrozenEncoder --> RLInput
```

During training of the VAE:
1. Semantically segmented images are fed into the encoder
2. The encoder produces mean (μ) and log-variance (log σ²) vectors
3. The reparameterization trick is used to sample a latent vector z
4. The decoder reconstructs the image from z
5. Loss is computed as the sum of reconstruction loss and KL divergence

During RL training:
1. The VAE encoder (with frozen weights) processes new images
2. The latent vector z is passed to the RL agent as state representation

Sources: [README.md:91-97](), [autoencoder/vae.py:47-77]()

## Training Process

The VAE is trained separately from the reinforcement learning agents. The training process involves:

1. Collecting 12,000 semantically segmented images by driving in the CARLA environment
2. Splitting the dataset into training, validation, and test sets
3. Training the VAE to minimize both reconstruction error and KL divergence
4. Saving the trained model for later use with RL agents

The loss function combines two components:
- Reconstruction loss: Mean squared error between input and reconstructed images
- KL divergence: Regularization term that keeps the latent space distribution close to a standard normal distribution

Sources: [autoencoder/vae.py:47-77](), [autoencoder/vae.py:80-115]()

## Integration with RL Agents

Once trained, the VAE encoder is used to process visual inputs before they are fed to the reinforcement learning agents (PPO or DDQN). During this phase:

1. The VAE's weights are frozen, meaning they are not updated during RL training
2. Each new image from the CARLA environment is processed by the encoder to produce a latent vector
3. This latent vector (95 dimensions) serves as the state representation for the RL agent
4. The RL agent learns to map this compressed state to actions

This integration significantly reduces the dimensionality of the state space from 38,400 (160x80x3) to 95, making the learning task more manageable for the RL agents.

Sources: [README.md:91-97](), [README.md:107-112]()

## Visualizing Reconstructions

The system provides a way to visualize the reconstructed images to evaluate the quality of the VAE:

```
cd autoencoder && python reconstructor.py
```

This command runs a script that takes sample images, passes them through the VAE, and displays the original and reconstructed images side by side.

Sources: [README.md:98-104]()

## Conclusion

The Variational Autoencoder serves as a critical component in the autonomous driving system by providing an efficient state representation for the reinforcement learning agents. By compressing high-dimensional visual inputs into a compact latent space, it enables more efficient learning and better performance of the RL agents in the CARLA environment.

---

# Page: Hyperparameters

# Hyperparameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



This page documents all configurable hyperparameters in the autonomous driving system and explains their effects on training and performance. These parameters control the behavior of the reinforcement learning algorithms, neural network architectures, and simulation settings. For information about the system architecture, see [System Architecture](#2).

## Overview of Hyperparameter Organization

The system's hyperparameters are centralized in a single file for easy configuration and are organized into logical groups based on their functionality.

```mermaid
graph TD
    subgraph "General Parameters"
        MODEL_LOAD["MODEL_LOAD<br>Load pre-trained model?"]
        SEED["SEED<br>Random seed"]
        BATCH_SIZE["BATCH_SIZE<br>Training batch size"]
        IM_WIDTH["IM_WIDTH<br>Image width"]
        IM_HEIGHT["IM_HEIGHT<br>Image height"]
        GAMMA["GAMMA<br>Discount factor"]
        MEMORY_SIZE["MEMORY_SIZE<br>Replay buffer size"]
        EPISODES["EPISODES<br>Number of episodes"]
    end

    subgraph "VAE Parameters"
        LATENT_DIM["LATENT_DIM<br>Dimension of latent space"]
    end

    subgraph "Dueling DQN Parameters"
        DQN_LEARNING_RATE["DQN_LEARNING_RATE<br>Learning rate"]
        EPSILON["EPSILON<br>Starting exploration rate"]
        EPSILON_END["EPSILON_END<br>Final exploration rate"]
        EPSILON_DECREMENT["EPSILON_DECREMENT<br>Exploration decay rate"]
        REPLACE_NETWORK["REPLACE_NETWORK<br>Target network update frequency"]
        DQN_CHECKPOINT_DIR["DQN_CHECKPOINT_DIR<br>Model checkpoint directory"]
        MODEL_ONLINE["MODEL_ONLINE<br>Online network filename"]
        MODEL_TARGET["MODEL_TARGET<br>Target network filename"]
    end

    subgraph "PPO Parameters"
        EPISODE_LENGTH["EPISODE_LENGTH<br>Max steps per episode"]
        TOTAL_TIMESTEPS["TOTAL_TIMESTEPS<br>Total training steps"]
        ACTION_STD_INIT["ACTION_STD_INIT<br>Initial action std dev"]
        TEST_TIMESTEPS["TEST_TIMESTEPS<br>Test environment steps"]
        PPO_LEARNING_RATE["PPO_LEARNING_RATE<br>Learning rate"]
        PPO_CHECKPOINT_DIR["PPO_CHECKPOINT_DIR<br>Model checkpoint directory"]
        POLICY_CLIP["POLICY_CLIP<br>Policy clipping parameter"]
    end

    ALGO_SELECTION["Algorithm Selection"]
    ALGO_SELECTION --> DQN_PARAMS
    ALGO_SELECTION --> PPO_PARAMS
    
    subgraph "Parameter Categories"
        GEN_PARAMS["General Parameters"]
        VAE_PARAMS["VAE Parameters"]
        DQN_PARAMS["DDQN Parameters"]
        PPO_PARAMS["PPO Parameters"]
    end
```

Sources: [parameters.py:1-38]()

## Parameter Relationships with System Components

The following diagram illustrates how hyperparameters connect to different components of the system:

```mermaid
flowchart TD
    subgraph "Hyperparameters"
        direction TB
        GP["General Parameters"]
        VP["VAE Parameters"]
        DP["DDQN Parameters"]
        PP["PPO Parameters"]
    end

    subgraph "System Components"
        direction TB
        VAE["Variational Autoencoder<br>(autoencoder/vae.py)"]
        DQN["Dueling DQN<br>(networks/off_policy/ddqn/)"]
        PPO["PPO Agent<br>(networks/on_policy/ppo/)"]
        SIM["Simulation Environment<br>(simulation/environment.py)"]
    end

    GP -->|"IM_WIDTH, IM_HEIGHT"| VAE
    GP -->|"GAMMA, MEMORY_SIZE"| DQN
    GP -->|"GAMMA, BATCH_SIZE"| PPO
    GP -->|"EPISODES"| SIM
    
    VP -->|"LATENT_DIM"| VAE
    
    DP -->|"EPSILON, LEARNING_RATE"| DQN
    
    PP -->|"ACTION_STD_INIT, POLICY_CLIP"| PPO
    
    VAE --> SIM
    DQN --> SIM
    PPO --> SIM
```

Sources: [parameters.py:1-38]()

## General Hyperparameters

These parameters affect the overall system behavior regardless of the specific reinforcement learning algorithm being used.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `MODEL_LOAD` | `False` | Whether to load a pre-trained model or train from scratch |
| `SEED` | `0` | Random seed for reproducibility |
| `BATCH_SIZE` | `1` | Number of samples processed in one forward/backward pass |
| `IM_WIDTH` | `160` | Width of input images in pixels |
| `IM_HEIGHT` | `80` | Height of input images in pixels |
| `GAMMA` | `0.99` | Discount factor for future rewards |
| `MEMORY_SIZE` | `5000` | Size of experience replay buffer |
| `EPISODES` | `1000` | Total number of training episodes |

Sources: [parameters.py:7-14]()

### Input Image Dimensions

The `IM_WIDTH` and `IM_HEIGHT` parameters define the size of images captured from the CARLA simulator that are fed into the VAE. These dimensions represent a balance between computational efficiency and sufficient visual information. A larger image provides more detailed information but requires more processing time and memory.

Sources: [parameters.py:10-11]()

### Reinforcement Learning Common Parameters

The `GAMMA` parameter (discount factor) determines how much the agent values future rewards compared to immediate rewards. A value closer to 1 means the agent considers long-term rewards more important. The `EPISODES` parameter sets the total number of training episodes to run.

Sources: [parameters.py:12-14]()

## VAE Hyperparameters

The Variational Autoencoder (VAE) is used to encode high-dimensional visual inputs into a lower-dimensional latent representation that can be processed more efficiently by the reinforcement learning algorithms.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `LATENT_DIM` | `95` | Dimension of the bottleneck in the VAE |

Sources: [parameters.py:16-17]()

The `LATENT_DIM` parameter controls the size of the latent space in the VAE. This represents a compressed representation of the input images and directly affects:

1. The amount of information preserved from the original images
2. The computational complexity of downstream processing
3. The learning capacity of the reinforcement learning algorithms

A larger latent dimension preserves more information but increases computational requirements.

## Dueling DQN Hyperparameters

These parameters specifically control the behavior of the Dueling Deep Q-Network algorithm, which is used for discrete action spaces.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `DQN_LEARNING_RATE` | `0.0001` | Learning rate for the DQN optimizer |
| `EPSILON` | `1.00` | Initial exploration rate for epsilon-greedy policy |
| `EPSILON_END` | `0.05` | Final exploration rate after decay |
| `EPSILON_DECREMENT` | `0.00001` | Rate at which epsilon decays |
| `REPLACE_NETWORK` | `5` | Frequency of target network updates (episodes) |
| `DQN_CHECKPOINT_DIR` | `'preTrained_models/ddqn'` | Directory for model checkpoints |
| `MODEL_ONLINE` | `'carla_dueling_dqn_online.pth'` | Filename for online network |
| `MODEL_TARGET` | `'carla_dueling_dqn_target.pth'` | Filename for target network |

Sources: [parameters.py:19-28]()

### Exploration vs. Exploitation

The exploration parameters control how the agent balances exploring new actions versus exploiting known good actions:

```mermaid
graph LR
    START["Start Training<br>EPSILON = 1.0"]
    MID["Mid Training<br>EPSILON decreasing"]
    END["End Training<br>EPSILON = 0.05"]
    
    START -->|"Mostly random actions<br>High exploration"| MID
    MID -->|"Gradually rely more on<br>learned values"| END
    END -->|"Mostly exploit learned policy<br>Limited exploration"| TRAINED["Trained Agent"]
    
    DECREMENT["EPSILON_DECREMENT<br>controls decay speed"]
    DECREMENT -.- MID
```

Sources: [parameters.py:21-23]()

### Network Update Mechanism

The `REPLACE_NETWORK` parameter determines how often the target network is updated with the weights from the online network. This plays a critical role in stabilizing the training process.

Sources: [parameters.py:25]()

## PPO Hyperparameters

These parameters control the Proximal Policy Optimization algorithm, which is used for continuous action spaces.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `EPISODE_LENGTH` | `7500` | Maximum steps per training episode |
| `TOTAL_TIMESTEPS` | `2e6` | Total environment steps for training |
| `ACTION_STD_INIT` | `0.2` | Initial standard deviation for action distribution |
| `TEST_TIMESTEPS` | `5e4` | Number of steps for testing |
| `PPO_LEARNING_RATE` | `1e-4` | Learning rate for PPO optimizer |
| `PPO_CHECKPOINT_DIR` | `'preTrained_models/ppo/'` | Directory for model checkpoints |
| `POLICY_CLIP` | `0.2` | Clipping parameter for PPO objective |

Sources: [parameters.py:31-38]()

### PPO-Specific Mechanisms

```mermaid
flowchart LR
    subgraph "PPO Training Loop"
        direction LR
        COLLECT["Collect Experience<br>EPISODE_LENGTH steps"]
        OPTIMIZE["Optimize Policy<br>using PPO objective"]
        UPDATE["Update Policy<br>with new parameters"]
    end
    
    COLLECT --> OPTIMIZE
    OPTIMIZE --> UPDATE
    UPDATE --> COLLECT
    
    CLIP["POLICY_CLIP = 0.2<br>Limits policy updates"]
    STD["ACTION_STD_INIT = 0.2<br>Controls exploration"]
    
    CLIP -.- OPTIMIZE
    STD -.- COLLECT
```

Sources: [parameters.py:31-38]()

The `POLICY_CLIP` parameter is central to the PPO algorithm as it limits how much the policy can change in a single update, preventing destabilizing large policy shifts. The `ACTION_STD_INIT` parameter controls the initial standard deviation of the action distribution, affecting how exploratory the agent is at the beginning of training.

## Relationships Between Algorithms and Their Hyperparameters

The following diagram shows how the choice of algorithm (DDQN or PPO) determines which set of hyperparameters is used:

```mermaid
flowchart TD
    START["Start Training"] --> CHOICE{"Action Space Type?"}
    
    CHOICE -->|"Discrete Actions"| DDQN["Dueling DQN"]
    CHOICE -->|"Continuous Actions"| PPO["Proximal Policy Optimization"]
    
    subgraph "DDQN Parameters"
        DQN_LR["DQN_LEARNING_RATE = 0.0001"]
        EPSILON_START["EPSILON = 1.0"]
        EPSILON_END_VAL["EPSILON_END = 0.05"]
        EPSILON_DEC["EPSILON_DECREMENT = 0.00001"]
        REPLACE["REPLACE_NETWORK = 5"]
    end
    
    subgraph "PPO Parameters"
        PPO_LR["PPO_LEARNING_RATE = 1e-4"]
        EP_LEN["EPISODE_LENGTH = 7500"]
        TOTAL["TOTAL_TIMESTEPS = 2e6"]
        ACTION_STD["ACTION_STD_INIT = 0.2"]
        POLICY_CLIP_VAL["POLICY_CLIP = 0.2"]
    end
    
    DDQN --> DQN_LR
    DDQN --> EPSILON_START
    DDQN --> EPSILON_END_VAL
    DDQN --> EPSILON_DEC
    DDQN --> REPLACE
    
    PPO --> PPO_LR
    PPO --> EP_LEN
    PPO --> TOTAL
    PPO --> ACTION_STD
    PPO --> POLICY_CLIP_VAL
    
    VAE["VAE<br>LATENT_DIM = 95"]
    
    DDQN --> VAE
    PPO --> VAE
```

Sources: [parameters.py:1-38]()

## Parameter Tuning Guidelines

When modifying hyperparameters to improve performance, consider the following guidelines:

### General Guidelines

- **Start with defaults**: Begin with the default values provided in the repository as they've been tested in the CARLA environment
- **Change one at a time**: Modify only one parameter at a time to understand its effect
- **Monitor performance**: Use tensorboard logs to track changes in performance

### For Image Dimensions (`IM_WIDTH`, `IM_HEIGHT`)

- Increasing dimensions may improve perception capabilities but will increase computational load
- Try maintaining the aspect ratio when modifying these values

### For VAE Latent Dimension (`LATENT_DIM`)

- A larger latent dimension preserves more information but increases computational requirements
- Too small: may lose important visual features
- Too large: may increase training time without significant performance gains

### For DQN Parameters

- **Learning Rate**: Start with small changes (e.g., factors of 2 or 0.5)
- **Epsilon Decay**: Slower decay (smaller `EPSILON_DECREMENT`) means more exploration
- **Network Update Frequency**: More frequent updates (smaller `REPLACE_NETWORK`) can lead to instability; less frequent updates may slow learning

### For PPO Parameters

- **Policy Clip**: Values between 0.1 and 0.3 work well for most cases
- **Action Standard Deviation**: Higher values increase exploration but may make learning more difficult
- **Episode Length**: Should be sufficient to complete meaningful tasks in the environment

## Conclusion

The hyperparameters in this system provide extensive control over the training process and agent behavior. They are organized to clearly separate general parameters from algorithm-specific ones. When modifying these parameters, it's important to understand their effects on the system and to make changes systematically while monitoring performance.

For more information about the specific reinforcement learning algorithms, see [Reinforcement Learning Agents](#6).

Sources: [parameters.py:1-38]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [checkpoints/PPO/Town07/checkpoint_ppo_8.pickle](checkpoints/PPO/Town07/checkpoint_ppo_8.pickle)
- [checkpoints/PPO/Town07/checkpoint_ppo_9.pickle](checkpoints/PPO/Town07/checkpoint_ppo_9.pickle)
- [preTrained_models/ppo/Town07/ppo_policy_10_.pth](preTrained_models/ppo/Town07/ppo_policy_10_.pth)
- [preTrained_models/ppo/Town07/ppo_policy_4_.pth](preTrained_models/ppo/Town07/ppo_policy_4_.pth)
- [preTrained_models/ppo/Town07/ppo_policy_9_.pth](preTrained_models/ppo/Town07/ppo_policy_9_.pth)

</details>



This document outlines the pre-trained reinforcement learning models available in this repository, their locations, loading procedures, and usage guidelines. These models can be used directly for autonomous driving in CARLA without additional training.

For information about implementing new models, see [Reinforcement Learning Agents](#6), and for extending or further training these models, refer to [Training and Evaluation](#10).

## Model Overview

The repository includes pre-trained models for autonomous driving using both PPO (Proximal Policy Optimization) and DDQN (Dueling Deep Q-Network) approaches. These models have been trained on specific CARLA town environments and have learned to navigate while avoiding obstacles.

### Model Hierarchy

```mermaid
flowchart TD
    subgraph "Pre-Trained Models"
        PPO["PPO Models"] --> PPO_Town07["Town07 Models"]
        PPO_Town07 --> PPO_Policy["ppo_policy_9_.pth"]
        
        DDQN["DDQN Models"] --> DDQN_Town07["Town07 Models"]
        DDQN_Town07 --> DDQN_Policy["ddqn_policy.pth"]
    end
    
    subgraph "Checkpoints"
        PPO_CK["PPO Checkpoints"] --> PPO_CK_Town07["Town07 Checkpoints"]
        PPO_CK_Town07 --> CK8["checkpoint_ppo_8.pickle"]
        PPO_CK_Town07 --> CK9["checkpoint_ppo_9.pickle"]
        
        DDQN_CK["DDQN Checkpoints"] --> DDQN_CK_Town07["Town07 Checkpoints"]
    end
    
    PPO_Policy -.-> CK9
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`, `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle`, `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model File Locations

The pre-trained models are stored in two main directories:

1. **Pre-Trained Models Directory**: Contains production-ready models that have completed training
   - PPO models: `preTrained_models/ppo/{town_name}/{model_file}`
   - DDQN models: `preTrained_models/ddqn/{town_name}/{model_file}`

2. **Checkpoints Directory**: Contains intermediate models saved during training
   - PPO checkpoints: `checkpoints/PPO/{town_name}/checkpoint_ppo_{epoch}.pickle`
   - DDQN checkpoints: `checkpoints/DDQN/{town_name}/checkpoint_ddqn_{epoch}.pickle`

| Algorithm | Type | Path | Description |
|-----------|------|------|-------------|
| PPO | Pre-Trained | `preTrained_models/ppo/Town07/ppo_policy_9_.pth` | Fully trained PPO policy for Town07 |
| PPO | Checkpoint | `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle` | Training state from epoch 9 |
| PPO | Checkpoint | `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle` | Training state from epoch 8 |

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`, `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle`, `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model Architecture and Integration

The pre-trained models are part of a broader autonomous driving pipeline that combines perception and decision-making. Here's how the models integrate with the rest of the system:

```mermaid
flowchart LR
    subgraph "Perception"
        Camera["Camera Input"] --> VAE["VAE Encoder"]
        VAE --> LatentState["Latent State"]
    end
    
    subgraph "Decision Making"
        LatentState --> PreTrainedModel["Pre-Trained Model\n(PPO or DDQN)"]
        PreTrainedModel --> Action["Driving Actions"]
    end
    
    subgraph "Execution"
        Action --> Vehicle["CARLA Vehicle"]
        Vehicle --> Camera
    end
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Loading Pre-trained Models

The system provides mechanisms to load pre-trained models in both the continuous action space (PPO) and discrete action space (DDQN) driver scripts.

### Loading PPO Models

For continuous action models, the PPO agent loads the pre-trained weights as follows:

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Agent as "PPOAgent"
    participant Policy as "ActorCritic"
    participant File as "ppo_policy_9_.pth"
    
    Driver->>Agent: create_agent(args)
    Note over Agent: If load_model=True
    Agent->>Policy: Initialize model
    Agent->>File: Load weights
    File-->>Policy: Transfer weights
    Policy-->>Agent: Model ready
    Agent-->>Driver: Agent initialized
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

### Loading DDQN Models

For discrete action models, the DDQN agent loads the pre-trained weights in a similar manner:

```mermaid
sequenceDiagram
    participant Driver as "discrete_driver.py"
    participant Agent as "DQNAgent"
    participant Network as "DuelingDQNetwork"
    participant File as "ddqn_policy.pth"
    
    Driver->>Agent: create_agent(args)
    Note over Agent: If load_model=True
    Agent->>Network: Initialize model
    Agent->>File: Load weights
    File-->>Network: Transfer weights
    Network-->>Agent: Model ready
    Agent-->>Driver: Agent initialized
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Using Pre-trained Models

To use the pre-trained models, you need to specify the model path when running the driver scripts. The following command-line arguments are relevant:

### For PPO (Continuous Action Space):

```
python continuous_driver.py \
  --load_model True \
  --model_path preTrained_models/ppo/Town07/ppo_policy_9_.pth \
  --test True
```

### For DDQN (Discrete Action Space):

```
python discrete_driver.py \
  --load_model True \
  --model_path preTrained_models/ddqn/Town07/ddqn_policy.pth \
  --test True
```

The `--test True` flag puts the system in evaluation mode, which disables exploration and uses the model purely for inference.

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Checkpoint Information

The checkpoint files (`.pickle`) contain training state information alongside the model weights. These can be used to resume training from a specific point.

For PPO, checkpoints store:
- Cumulative reward score
- Episode number
- Total timesteps
- Action standard deviation

Example from `checkpoint_ppo_9.pickle`:

| Parameter | Value |
|-----------|-------|
| Cumulative Score | ~2200 (approximate) |
| Episode | 136 |
| Timestep | 2,170,968 |
| Action Standard Deviation | 0.1 |

Sources: `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model Performance Characteristics

The pre-trained PPO model for Town07 (`ppo_policy_9_.pth`) has the following characteristics:

1. **Neural Network Structure**: Actor-Critic architecture with multiple layers
   - Actor network: Maps observations to continuous actions
   - Critic network: Evaluates state values

2. **Performance Metrics**:
   - Successfully navigates Town07 with minimal collisions
   - Can handle various traffic situations and road layouts
   - Performs best in conditions similar to its training environment

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Guidelines for Using Pre-trained Models

When using the pre-trained models, consider the following best practices:

1. **Environment Compatibility**: Models are most effective in environments similar to their training environment (e.g., Town07)

2. **VAE Compatibility**: Ensure you're using the same VAE encoder as was used during training

3. **Hyperparameter Consistency**: When testing, use the same hyperparameters that were used during training (see [Hyperparameters](#8))

4. **Extending Models**: To improve model performance in new environments, consider fine-tuning existing models rather than training from scratch (see [Training and Evaluation](#10))

5. **Evaluation**: Systematically evaluate model performance before deployment

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Conclusion

Pre-trained models provide a starting point for autonomous driving in CARLA without the need to train from scratch. They encapsulate learned driving behaviors that can be immediately deployed or further refined through additional training.

By using these models, you can quickly set up a working autonomous driving system and then focus on improving specific aspects of the driving behavior to suit your particular requirements.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



This document provides a comprehensive guide on how to train new autonomous driving agents and evaluate their performance within the Carla simulation environment. This page focuses on the practical aspects of model training, performance assessment, and result analysis for both continuous action (PPO) and discrete action (DDQN) reinforcement learning approaches.

For information about the system architecture and components, see [System Architecture](#2). For details on available pre-trained models, see [Pre-trained Models](#9).

## Training Process Overview

The codebase supports training two types of reinforcement learning agents:

1. **Continuous Action Agent (PPO)**: Controls vehicle with continuous steering and throttle values
2. **Discrete Action Agent (DDQN)**: Controls vehicle with discrete action choices

Below is a diagram showing the training pipeline:

```mermaid
flowchart TD
    subgraph "CARLA Environment"
        CARLA["CARLA Simulator"]
        CameraData["Camera Data"]
        RewardData["Reward & Done Signal"]
    end
    
    subgraph "Agent Training Loop"
        VAE["Variational Autoencoder\n(encoder_init.py)"]
        State["Encoded State\n(Latent Vector)"]
        PPOAgent["PPO Agent\n(networks/on_policy/agent.py)"]
        DQNAgent["DQN Agent\n(networks/off_policy/ddqn/agent.py)"]
        ActionSelection["Action Selection"]
        Memory["Experience Memory"]
        PolicyUpdate["Policy Update"]
    end
    
    subgraph "Storage"
        Logs["TensorBoard Logs\n(runs/)"]
        Checkpoints["Checkpoints\n(checkpoints/)"]
    end
    
    CameraData --> VAE
    VAE --> State
    State --> PPOAgent
    State --> DQNAgent
    PPOAgent --> ActionSelection
    DQNAgent --> ActionSelection
    ActionSelection --> CARLA
    CARLA --> CameraData
    CARLA --> RewardData
    RewardData --> Memory
    State --> Memory
    ActionSelection --> Memory
    Memory --> PolicyUpdate
    PolicyUpdate --> PPOAgent
    PolicyUpdate --> DQNAgent
    Memory --> Logs
    PPOAgent --> Checkpoints
    DQNAgent --> Checkpoints
```

Sources: [continuous_driver.py:126-236](), [discrete_driver.py:134-200](), [README.md:52-112]()

## Training a Continuous Action Agent (PPO)

To train a new PPO agent:

1. Start the CARLA simulation server first.
2. Run the training script:
   ```
   python continuous_driver.py --exp-name ppo
   ```
3. This will train a PPO agent with default parameters in Town07. To train in Town02, use:
   ```
   python continuous_driver.py --exp-name ppo --town Town02
   ```

The PPO training process follows these steps:

1. The agent starts with exploration parameters defined in `parameters.py`
2. For each episode:
   - The environment is reset to the starting point
   - The VAE encodes the camera observations into a latent vector
   - The agent selects actions based on its policy
   - The environment executes actions and returns rewards
   - Experiences are collected in memory
   - Every 10 episodes, the agent learns from collected experiences
   - Every 100 episodes, model checkpoints are saved

### Code Flow for PPO Training

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant PPO as "PPOAgent"
    participant TensorBoard as "TensorBoard"
    participant Checkpoint as "Checkpoints"
    
    Driver->>Environment: reset()
    Environment-->>Driver: initial_observation
    Driver->>Encoder: process(observation)
    Encoder-->>Driver: encoded_state
    loop For each step in episode
        Driver->>PPO: get_action(encoded_state, train=True)
        PPO-->>Driver: action
        Driver->>Environment: step(action)
        Environment-->>Driver: new_observation, reward, done, info
        Driver->>Encoder: process(new_observation)
        Encoder-->>Driver: encoded_new_state
        Driver->>PPO: store in memory (state, action, reward, done)
        
        alt episode is done
            Driver->>Driver: record metrics (reward, deviation, distance)
        end
    end
    
    alt episode % 10 == 0
        Driver->>PPO: learn()
        PPO-->>PPO: update policy networks
        Driver->>Checkpoint: save checkpoint
    end
    
    alt episode % 5 == 0
        Driver->>TensorBoard: log metrics
    end
```

Sources: [continuous_driver.py:144-226]()

## Training a Discrete Action Agent (DDQN)

To train a DDQN agent:

1. Start the CARLA simulation server.
2. Run the training script:
   ```
   python discrete_driver.py --exp-name ddqn
   ```

DDQN uses a different training approach based on experience replay:

1. First, the replay buffer is filled with random experiences if loading from a checkpoint
2. During training, the agent follows an epsilon-greedy policy
3. Experiences are stored in the replay buffer
4. The network is updated continuously during each step
5. The target network is updated periodically to stabilize learning

### Code Flow for DDQN Training

```mermaid
sequenceDiagram
    participant Driver as "discrete_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant DDQN as "DQNAgent"
    participant TensorBoard as "TensorBoard"
    participant Checkpoint as "Checkpoints"
    
    Driver->>Environment: reset()
    Environment-->>Driver: initial_observation
    Driver->>Encoder: process(observation)
    Encoder-->>Driver: encoded_state
    loop For each step in episode
        Driver->>DDQN: get_action(encoded_state)
        DDQN-->>Driver: action
        Driver->>Environment: step(action)
        Environment-->>Driver: new_observation, reward, done, info
        Driver->>Encoder: process(new_observation)
        Encoder-->>Driver: encoded_new_state
        Driver->>DDQN: save_transition(state, action, reward, new_state, done)
        Driver->>DDQN: learn()
        DDQN-->>DDQN: update Q-networks
        
        alt episode is done
            Driver->>Driver: record metrics (reward, deviation, distance)
        end
    end
    
    alt step % 10 == 0
        Driver->>Checkpoint: save_model()
        Driver->>TensorBoard: log metrics
    end
```

Sources: [discrete_driver.py:117-200]()

## Key Training Parameters

The following parameters significantly impact training and can be configured in `parameters.py` or via command line arguments:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `TOTAL_TIMESTEPS` | 2e6 | Total number of timesteps to train for |
| `EPISODE_LENGTH` | 7500 | Maximum length of an episode |
| `ACTION_STD_INIT` | 0.2 | Initial action noise for exploration in PPO |
| `PPO_LEARNING_RATE` | 1e-4 | Learning rate for the PPO algorithm |
| `DQN_LEARNING_RATE` | 1e-4 | Learning rate for the DQN algorithm |
| `EPSILON` | 1.0 | Initial exploration rate for DDQN |
| `EPSILON_DECREMENT` | 1e-5 | Rate at which exploration decreases |
| `GAMMA` | 0.99 | Discount factor for future rewards |
| `POLICY_CLIP` | 0.2 | Clipping parameter for PPO algorithm |
| `LATENT_DIM` | 95 | Dimension of VAE's latent space |

Sources: [parameters.py:1-38](), [continuous_driver.py:20-38](), [discrete_driver.py:21-36]()

## Evaluating Trained Models

### Evaluating a PPO Agent

To evaluate a pre-trained PPO agent:

1. Start the CARLA simulation server.
2. Run the evaluation script:
   ```
   python continuous_driver.py --exp-name ppo --train False
   ```
3. For Town02, add the town parameter:
   ```
   python continuous_driver.py --exp-name ppo --train False --town Town02
   ```

During evaluation:
- The policy network is loaded from saved models
- The agent runs in inference mode (no gradient updates)
- Performance metrics are collected and logged
- No learning occurs during this phase

### Code Flow for PPO Evaluation

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant PPO as "PPOAgent"
    participant TensorBoard as "TensorBoard"
    
    Driver->>PPO: load()
    loop For each episode
        Driver->>Environment: reset()
        Environment-->>Driver: initial_observation
        Driver->>Encoder: process(observation)
        Encoder-->>Driver: encoded_state
        loop For each step in episode
            Driver->>PPO: get_action(encoded_state, train=False)
            PPO-->>Driver: action
            Driver->>Environment: step(action)
            Environment-->>Driver: new_observation, reward, done, info
            Driver->>Encoder: process(new_observation)
            Encoder-->>Driver: encoded_new_state
            
            alt episode is done
                break
            end
        end
        Driver->>Driver: record metrics (reward, deviation, distance)
        Driver->>TensorBoard: log metrics
    end
```

Sources: [continuous_driver.py:239-288]()

### Evaluating a DDQN Agent

The DDQN evaluation process follows a similar pattern but is currently in development phase:

1. Start the CARLA simulation server.
2. Run the evaluation script:
   ```
   python discrete_driver.py --exp-name ddqn --train False
   ```

Sources: [discrete_driver.py:202-204]()

## Metrics Collection and Visualization

The system tracks several key metrics during both training and evaluation:

1. **Episodic Reward**: Total reward obtained in each episode
2. **Cumulative Reward**: Running average of rewards across episodes
3. **Episode Length**: Duration of episodes in seconds
4. **Deviation from Center**: Distance the vehicle drifts from lane center
5. **Distance Covered**: Total distance traveled in meters

### Metrics Collection Process

```mermaid
flowchart TD
    subgraph "Environment Interactions"
        Action["Agent Action"]
        Step["Environment Step\n(environment.py)"]
        Reward["Reward Calculation"]
        NextState["Next State"]
    end
    
    subgraph "Metrics Collection"
        EpisodeReward["Episode Reward\nAccumulation"]
        DeviationMetric["Lane Deviation\nCalculation"]
        DistanceMetric["Distance Covered\nCalculation"]
        EpisodeLength["Episode Length\nTracking"]
    end
    
    subgraph "Metrics Storage"
        MemoryBuffer["In-Memory Buffers\n(scores, episodic_length)"]
        TensorBoard["TensorBoard\nLogging"]
        CheckpointMetadata["Checkpoint\nMetadata"]
    end
    
    Action --> Step
    Step --> Reward
    Step --> NextState
    
    Reward --> EpisodeReward
    Step --> DeviationMetric
    Step --> DistanceMetric
    Step --> EpisodeLength
    
    EpisodeReward --> MemoryBuffer
    DeviationMetric --> MemoryBuffer
    DistanceMetric --> MemoryBuffer
    EpisodeLength --> MemoryBuffer
    
    MemoryBuffer --> TensorBoard
    MemoryBuffer --> CheckpointMetadata
```

Sources: [continuous_driver.py:185-226](), [discrete_driver.py:168-199]()

### Visualizing Training Progress

To view training progress:

1. Navigate to the project directory
2. Run TensorBoard:
   ```
   tensorboard --logdir runs/
   ```
3. Open your browser at `http://localhost:6006/`

TensorBoard provides visualizations of all tracked metrics, allowing you to compare different training runs and parameter settings.

Sources: [README.md:138-142](), [continuous_driver.py:210-222](), [discrete_driver.py:189-195]()

## Checkpoint Management

During training, the system creates checkpoints to save progress and allow for resuming training later.

### PPO Checkpoints

PPO checkpoints are saved in two forms:
1. Model weights at `checkpoints/PPO/<town>/`
2. Metadata at `checkpoints/PPO/<town>/checkpoint_ppo_<number>.pickle`

The metadata includes:
- Cumulative score
- Current episode number
- Current timestep
- Current action standard deviation

### DDQN Checkpoints

DDQN checkpoints are saved in:
1. Model weights at `checkpoints/DDQN/<town>/`
2. Metadata at `checkpoints/DDQN/<town>/checkpoint_ddqn.pickle`

The metadata includes:
- Cumulative score
- Current epsilon value
- Current epoch number

### Resuming Training from Checkpoints

To resume training from the latest checkpoint:

1. For PPO:
   ```
   python continuous_driver.py --exp-name ppo --load-checkpoint True
   ```

2. For DDQN:
   ```
   python discrete_driver.py --exp-name ddqn --load-checkpoint True
   ```

Sources: [continuous_driver.py:125-143](), [continuous_driver.py:198-207](), [continuous_driver.py:228-235](), [discrete_driver.py:84-92](), [discrete_driver.py:184-187]()

## Training and Evaluation Code Architecture

The following diagram shows the relationships between key code components involved in training and evaluation:

```mermaid
classDiagram
    class continuous_driver{
        +parse_args()
        +runner()
        +boolean_string()
    }
    
    class discrete_driver{
        +parse_args()
        +runner()
    }
    
    class encoder_init{
        +EncodeState.process()
    }
    
    class PPOAgent{
        +get_action()
        +learn()
        +save()
        +load()
        +chkpt_save()
        +decay_action_std()
    }
    
    class DQNAgent{
        +get_action()
        +learn()
        +save_model()
        +load_model()
        +save_transition()
    }
    
    class CarlaEnvironment{
        +reset()
        +step()
        +create_pedestrians()
        +set_other_vehicles()
    }
    
    class parameters{
        +TOTAL_TIMESTEPS
        +EPISODE_LENGTH
        +ACTION_STD_INIT
        +PPO_LEARNING_RATE
        +GAMMA
        +EPSILON
    }
    
    continuous_driver --> PPOAgent : uses
    continuous_driver --> encoder_init : uses
    continuous_driver --> CarlaEnvironment : uses
    continuous_driver --> parameters : imports
    
    discrete_driver --> DQNAgent : uses
    discrete_driver --> encoder_init : uses
    discrete_driver --> CarlaEnvironment : uses
    discrete_driver --> parameters : imports
```

Sources: [continuous_driver.py:1-302](), [discrete_driver.py:1-218](), [parameters.py:1-38]()

## Performance Considerations

When training models, consider the following factors that may affect performance:

1. **Hardware Requirements**: 
   - The CARLA simulator is computationally intensive
   - A dedicated GPU is recommended for reasonable training times
   - For PPO training, at least 8GB of GPU memory is recommended

2. **Training Duration**:
   - The default setting trains for 2 million timesteps
   - This can take several days depending on hardware
   - Progress can be monitored in real-time via TensorBoard

3. **Hyperparameter Tuning**:
   - `ACTION_STD_INIT`: Higher values encourage more exploration
   - `EPSILON` and `EPSILON_DECREMENT`: Control exploration in DDQN
   - `PPO_LEARNING_RATE` and `DQN_LEARNING_RATE`: Adjust based on convergence behavior

Sources: [parameters.py:1-38](), [continuous_driver.py:91-94](), [continuous_driver.py:57-58]()

## Common Issues and Troubleshooting

1. **CARLA Connection Issues**:
   - Ensure CARLA server is running before launching training scripts
   - Check port settings if you're running multiple CARLA instances

2. **Memory Errors**:
   - If you encounter out-of-memory errors, try reducing batch sizes
   - For extended training sessions, monitor GPU memory usage

3. **Training Instability**:
   - If rewards are highly variable, consider adjusting reward scaling
   - For PPO, reducing `ACTION_STD_INIT` may help stabilize learning
   - For DDQN, a slower epsilon decay (smaller `EPSILON_DECREMENT`) might help

Sources: [continuous_driver.py:105-111](), [continuous_driver.py:170-171]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the Autonomous Driving in CARLA using Deep Reinforcement Learning project. Whether you're interested in enhancing the reinforcement learning algorithms, improving the simulation environment, or adding new features, this guide will help you understand how to contribute effectively. For information about installation and setup for general use, see the [Installation and Setup](#3) page.

## Project Structure and Contribution Workflow

Understanding the project architecture is essential for making effective contributions:

```mermaid
graph TD
    subgraph "Driver Scripts"
        CD["continuous_driver.py<br/>(PPO Interface)"]
        DD["discrete_driver.py<br/>(DDQN Interface)"]
    end
    
    subgraph "Environment"
        CE["CarlaEnvironment<br/>(simulation/environment.py)"]
        CC["ClientConnection<br/>(simulation/connection.py)"]
        CS["Sensors<br/>(simulation/sensors.py)"]
        SS["Settings<br/>(simulation/settings.py)"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPOAgent<br/>(networks/on_policy/agent.py)"]
        PPOM["PPO Network<br/>(networks/on_policy/ppo.py)"]
        DDQN["DQNAgent<br/>(networks/off_policy/)"]
    end
    
    subgraph "Perception"
        VAE["VariationalAutoencoder<br/>(autoencoder/vae.py)"]
    end
    
    subgraph "Configuration"
        P["Hyperparameters<br/>(parameters.py)"]
    end
    
    CD --> CE
    CD --> PPO
    CD --> VAE
    CD --> P
    
    DD --> CE
    DD --> DDQN
    DD --> VAE
    DD --> P
    
    PPO --> PPOM
    
    CE --> CC
    CE --> CS
    CE --> SS
```

Sources: [continuous_driver.py](), [discrete_driver.py](), [simulation/environment.py](), [networks/on_policy/agent.py](), [autoencoder/vae.py](), [parameters.py]()

The contribution workflow follows these main steps:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Install Dependencies"]
    C --> D["Setup CARLA"]
    D --> E["Create Feature Branch"]
    E --> F["Implement Changes"]
    F --> G["Test Changes"]
    G --> H["Submit Pull Request"]
    
    subgraph "Testing Process"
        T1["Run with PPO"]
        T2["Run with DDQN if applicable"]
        T3["Test in multiple towns"]
        T4["Document performance"]
    end
    
    G --> T1
    G --> T2
    G --> T3
    T1 --> T4
    T2 --> T4
    T3 --> T4
    T4 --> H
```

Sources: [README.md:28-32]()

## Setting Up Development Environment

1. **Fork and Clone**:
   - Fork the repository on GitHub
   - Clone your fork locally

2. **Environment Setup**:
   ```bash
   # Create and activate virtual environment
   python -m venv venv
   source venv/Scripts/activate  # Windows
   # OR
   source venv/bin/activate  # Linux/Mac
   
   # Install dependencies
   pip install -r requirements.txt
   cd poetry/ && poetry update
   ```

3. **CARLA Setup**:
   - Download CARLA 0.9.8 and Additional Maps (especially Town02 and Town07)
   - Copy maps from the Additional Maps directory to the main CARLA directory
   - Start the CARLA server before running the project

4. **Verify Setup**:
   - Run: `python continuous_driver.py --exp-name=test --train=False`

Sources: [README.md:22-32]()

## Specific Contribution Areas

### 1. Reinforcement Learning Algorithms

The core RL implementations are located in the `networks` directory:

```mermaid
classDiagram
    class PPOAgent{
        +learn()
        +get_action()
        +save()
        +load()
    }
    
    class ActorCritic{
        +get_action_and_log_prob()
        +evaluate()
    }
    
    class DQNAgent{
        +get_action()
        +learn()
        +save_model()
        +load_model()
    }
    
    class DuelingDQNetwork{
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    PPOAgent --> ActorCritic
    DQNAgent --> DuelingDQNetwork
```

Sources: [networks/on_policy/agent.py](), [networks/on_policy/ppo.py](), [networks/off_policy/ddqn/]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| PPO Enhancements | Improve actor-critic architecture, implement PPO-CMA, add curiosity-driven exploration | `networks/on_policy/ppo/`, `networks/on_policy/agent.py` |
| DDQN Improvements | Complete implementation, add prioritized experience replay, implement Rainbow DQN features | `networks/off_policy/ddqn/` |
| New Algorithms | Implement SAC, TD3, or hybrid model-based/model-free approaches | Create new directories under `networks/` |

### 2. Simulation Environment Improvements

The CARLA environment is defined in `simulation/environment.py`:

```mermaid
classDiagram
    class CarlaEnvironment{
        +reset()
        +step(action)
        +create_pedestrians()
        +set_other_vehicles()
        +_get_reward()
    }
    
    class ClientConnection{
        +setup()
    }
    
    class CameraSensor{
        +front_camera
    }
    
    class CollisionSensor{
        +collision_data
    }
    
    CarlaEnvironment --> ClientConnection
    CarlaEnvironment --> CameraSensor
    CarlaEnvironment --> CollisionSensor
```

Sources: [simulation/environment.py](), [simulation/connection.py](), [simulation/sensors.py]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Scenario Enhancements | Add diverse traffic scenarios, implement weather variations, create complex navigation tasks | `simulation/environment.py` |
| Sensor Improvements | Add LiDAR or radar sensors, implement depth cameras, create multi-modal sensor fusion | `simulation/sensors.py` |
| Reward Function Development | Enhance reward calculation, implement shaped rewards, create curriculum learning approaches | `simulation/environment.py` |

### 3. Perception Improvements

The perception system is primarily based on the VAE in `autoencoder/vae.py`:

```mermaid
classDiagram
    class VariationalAutoencoder{
        +encoder
        +decoder
        +forward()
        +save()
        +load()
    }
    
    class Encoder{
        +forward()
    }
    
    class Decoder{
        +forward()
    }
    
    VariationalAutoencoder --> Encoder
    VariationalAutoencoder --> Decoder
```

Sources: [autoencoder/vae.py](), [encoder_init.py]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Architecture Improvements | Enhance VAE architecture, implement attention mechanisms, add self-supervised learning techniques | `autoencoder/vae.py` |
| Feature Extraction | Develop better latent space representations, create semantic understanding features, implement predictive models | `autoencoder/vae.py`, `encoder_init.py` |

### 4. System Performance Optimization

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Training Efficiency | Optimize training loop, implement parallel environment sampling, add experience replay for on-policy methods | `continuous_driver.py`, `discrete_driver.py` |
| Runtime Performance | Optimize inference pipeline, improve CARLA-Python interface, enhance sensor data processing | `simulation/environment.py`, `simulation/sensors.py` |

Sources: [continuous_driver.py](), [simulation/environment.py]()

### 5. Documentation and Usability

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Code Documentation | Add comprehensive docstrings, create annotated examples, document hyperparameter effects | All source files |
| Tutorials and Guides | Create step-by-step tutorials, develop benchmark scenarios, write extension guides | `README.md`, Wiki pages |

Sources: [README.md]()

## Contribution Guidelines

### Code Style and Standards

- Follow PEP 8 guidelines for Python code
- Use meaningful variable and function names
- Write docstrings for all functions and classes
- Keep functions focused on single responsibilities
- Add type hints where appropriate

### Testing Requirements

For algorithm improvements:
- Include training curves showing performance improvements
- Compare with baseline implementation
- Document hyperparameter changes

For environment or perception enhancements:
- Demonstrate the effect on training success
- Show example outputs or visualizations
- Measure impact on training speed or final performance

### Pull Request Process

1. **Create a Branch**:
   - Use a descriptive branch name (e.g., `feature/improved-ppo` or `fix/collision-detection`)

2. **Make Your Changes**:
   - Implement your changes following the code style guidelines
   - Add tests and documentation

3. **Test Thoroughly**:
   - Ensure your changes work with both towns (Town02 and Town07)
   - Test with different hyperparameters if relevant
   - Run existing test cases if available

4. **Submit a Pull Request**:
   - Provide a clear description of your changes
   - Reference any related issues
   - Include performance metrics or visualizations if applicable

5. **Address Feedback**:
   - Be responsive to review comments
   - Make requested changes promptly
   - Keep the discussion focused and constructive

## License and Acknowledgments

This project is licensed under the MIT License. By contributing, you agree to license your contributions under the same license. When contributing, please acknowledge the original authors and any sources or papers that influenced your implementation.

Sources: [README.md:144-154](), [.github/FUNDING.yml]()