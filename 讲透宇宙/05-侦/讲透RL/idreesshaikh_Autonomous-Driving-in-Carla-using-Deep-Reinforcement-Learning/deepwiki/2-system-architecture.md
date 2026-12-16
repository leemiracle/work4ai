<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 2 System Architecture · fetched 2026-12-07 -->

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

