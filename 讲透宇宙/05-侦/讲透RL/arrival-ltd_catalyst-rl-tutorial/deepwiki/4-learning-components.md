<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 4 Learning Components · fetched 2026-12-07 -->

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

