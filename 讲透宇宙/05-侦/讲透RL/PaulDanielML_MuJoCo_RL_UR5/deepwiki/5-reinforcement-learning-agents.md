<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 5 Reinforcement Learning Agents · fetched 2026-12-07 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose

This page provides an overview of the reinforcement learning (RL) agents implemented in the MuJoCo_RL_UR5 repository. These agents are designed to learn robotic pick and place tasks using purely visual observations in a simulated environment. For detailed explanations of specific agents, see [DQN Grasping Agent](#5.1), and for practical usage instructions, see [Using the Agents](#5.2).

## Agent Architecture Overview

The repository implements several types of reinforcement learning agents to tackle the challenging grasping task. The agents share a common approach of processing RGB-D image data to make grasping decisions but differ in their action space representation and learning algorithms.

```mermaid
graph TD
    subgraph "Agent Types"
        DQN["DQN_Agent"]
        REINFORCE["REINFORCE_Agent"]
        Multidiscrete["Multidiscrete_Agent"]
    end

    subgraph "Common Components"
        ReplayBuffer["ReplayBuffer"]
        EpsilonGreedy["epsilon_greedy"]
        Transform["transform_observation"]
    end

    subgraph "Neural Networks"
        RESNET["RESNET"]
        MULTIDISCRETE_RESNET["MULTIDISCRETE_RESNET"]
    end

    subgraph "Environment Interface"
        GraspEnv["GraspEnv"]
        Observation["RGB-D Images (200x200)"]
        Action["Pixel Coordinates + Rotation"]
        Reward["Binary Reward (0/1)"]
    end

    GraspEnv --> Observation
    Observation --> Transform
    Transform --> RESNET
    Transform --> MULTIDISCRETE_RESNET
    RESNET --> DQN
    RESNET --> REINFORCE
    MULTIDISCRETE_RESNET --> Multidiscrete
    
    DQN --> Action
    REINFORCE --> Action
    Multidiscrete --> Action
    Action --> GraspEnv
    GraspEnv --> Reward
    Reward --> ReplayBuffer
    ReplayBuffer --> DQN
    
    DQN --> EpsilonGreedy
    Multidiscrete --> EpsilonGreedy
```

Sources: README.md

## Key Agent Types

The repository implements three main types of reinforcement learning agents:

| Agent Type | Action Space | Learning Algorithm | Network Architecture |
|------------|--------------|-------------------|---------------------|
| DQN | Discrete pixel selection | Deep Q-Learning with experience replay | RESNET |
| REINFORCE | Discrete pixel selection | Policy gradient with REINFORCE algorithm | RESNET |
| Multidiscrete | Discrete pixel selection + discrete rotation | Deep Q-Learning with factorized action space | MULTIDISCRETE_RESNET |

### DQN Agent

The Deep Q-Network (DQN) agent treats the grasping problem as a value-based reinforcement learning task. It learns to predict the expected reward (grasp success probability) for each possible pixel location in the image.

Key characteristics:
- Uses experience replay to break correlations between consecutive samples
- Employs epsilon-greedy exploration strategy
- Learns to estimate Q-values (expected future rewards) for each action
- Outputs a dense pixel-wise "grasp quality map"

### REINFORCE Agent

The REINFORCE agent applies policy gradient methods to directly learn a policy that maps observations to actions.

Key characteristics:
- Policy-based approach rather than value-based
- Updates policy parameters using gradient ascent on expected rewards
- No replay buffer (typically uses on-policy learning)
- Often requires more samples than DQN but can learn stochastic policies

### Multidiscrete Agent

The Multidiscrete agent extends the action space to include both position (x,y pixel coordinates) and rotation angle. This allows for more complex grasping strategies.

Key characteristics:
- Handles factorized action space (position × rotation)
- Uses specialized MULTIDISCRETE_RESNET architecture
- Supports multiple discrete action dimensions
- Can learn orientation-specific grasping strategies

Sources: README.md

## Observation and Action Spaces

```mermaid
graph TD
    subgraph "Observation Space"
        RGB["RGB Image (200x200x3)"]
        Depth["Depth Image (200x200x1)"]
    end
    
    subgraph "Processing"
        Normalization["normalize.py"]
        ResNet["ResNet Backbone"]
        FeatureExtraction["Feature Extraction"]
    end
    
    subgraph "Action Space"
        PixelSpace["Pixel Space (200x200)"]
        Rotation["Rotation Angle (IT5+)"]
    end
    
    subgraph "Execution"
        PixelToWorld["pixel_2_world"]
        MoveAndGrasp["move_and_grasp"]
    end
    
    RGB --> Normalization
    Depth --> Normalization
    Normalization --> ResNet
    ResNet --> FeatureExtraction
    FeatureExtraction --> PixelSpace
    FeatureExtraction --> Rotation
    PixelSpace --> PixelToWorld
    Rotation --> MoveAndGrasp
    PixelToWorld --> MoveAndGrasp
```

### Observation Space

All agents receive RGB-D visual data as observations:
- RGB image (200×200×3)
- Depth image (200×200×1)

Before processing, images are normalized using channel-specific mean and standard deviation values calculated by the `normalize.py` script. This ensures consistent input ranges for the neural networks.

### Action Space

The action space has evolved through several iterations:
- **IT1-IT4**: Discrete pixel space (200×200), representing a grasp position on the table
- **IT5+**: Multi-discrete action space combining pixel position and rotation angle

With a 200×200 pixel resolution, there are 40,000 possible pixel positions to choose from, corresponding to a picking accuracy of approximately 4mm in the simulated environment.

Sources: README.md:68-72

## Neural Network Architectures

The agents use two primary neural network architectures:

### RESNET

Used by DQN and REINFORCE agents, this architecture processes RGB-D images and outputs a pixel-wise "grasp quality map" indicating the predicted success probability for grasping at each pixel location.

### MULTIDISCRETE_RESNET

An extension of the RESNET architecture designed for the multidiscrete action space, it outputs both position and rotation predictions. This architecture enables the agent to learn rotation-specific grasping strategies.

Both architectures follow a similar structure with perception and grasping modules:

```mermaid
graph TD
    subgraph "Neural Network Components"
        Input["Input: RGB-D Images"]
        
        subgraph "Perception_Module"
            Conv1["Convolutional Layers"]
            ResBlocks["Residual Blocks"]
            Features["Feature Maps"]
        end
        
        subgraph "Grasping_Module"
            Upsample["Upsampling Layers"]
            PolicyHead["Policy Head"]
            ValueHead["Value Head (DQN only)"]
        end
        
        Output["Output: Pixel-wise Grasp Quality / Action Probabilities"]
    end
    
    Input --> Conv1
    Conv1 --> ResBlocks
    ResBlocks --> Features
    Features --> Upsample
    Upsample --> PolicyHead
    Upsample --> ValueHead
    PolicyHead --> Output
    ValueHead --> Output
```

Sources: README.md

## Agent Learning Flow

The learning process for the agents follows this general pattern:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "GraspEnv"
    participant Memory as "ReplayBuffer"
    participant NN as "Neural Network"
    
    Agent->>Env: reset()
    Env->>Agent: initial observation (RGB-D)
    
    loop Training Loop
        Agent->>NN: forward(observation)
        NN->>Agent: action probabilities/values
        Agent->>Agent: select action (e.g., epsilon-greedy)
        Agent->>Env: step(action)
        Env->>Env: move_and_grasp(pixel_coords, rotation)
        Env->>Agent: next_observation, reward, done, info
        Agent->>Memory: store(observation, action, reward, next_observation, done)
        
        alt DQN Agent
            Agent->>Memory: sample batch
            Agent->>NN: update using TD learning
        else REINFORCE Agent
            alt Episode Ended
                Agent->>Agent: calculate returns
                Agent->>NN: update using policy gradient
            end
        end
        
        Agent->>Agent: observation = next_observation
        
        alt done
            Agent->>Env: reset()
            Env->>Agent: new initial observation
        end
    end
```

Sources: README.md:65-66

## Exploration Strategies

The agents implement exploration strategies to balance exploration and exploitation:

### Epsilon-Greedy

Used primarily by the DQN and Multidiscrete agents, this strategy:
- Selects a random action with probability ε
- Selects the best action according to the current policy with probability 1-ε
- Gradually decreases ε over time (annealing)

### Policy Entropy

Used by the REINFORCE agent, this approach:
- Maintains stochasticity in the policy
- Adds an entropy bonus to encourage exploration
- Gradually decreases the entropy weight during training

Sources: README.md

## Reward Structure

All agents operate with a binary reward structure:
- **0** for choosing a pixel that does not lead to a successful grasp
- **+1** for choosing a pixel that leads to a successful grasp

This sparse reward structure makes the learning task particularly challenging as the agent receives meaningful feedback only upon successful grasps, which are rare especially early in training.

Sources: README.md:70-72

## Offline Reinforcement Learning

The repository also supports offline reinforcement learning, where agents learn from pre-collected datasets rather than direct environment interaction. This approach can be more sample-efficient in high-cost environments like robotic grasping.

```mermaid
graph LR
    subgraph "Data Collection"
        RandomAgent["Random/Heuristic Agent"]
        GraspEnv["GraspEnv"]
        DataStorage["generate_data.py"]
    end
    
    subgraph "Dataset Processing"
        RawData["Raw Transitions"]
        FilterPositives["extract_positives.py"]
        CombineDatasets["unite_data.py"]
        FinalDataset["Grasping_Dataset"]
    end
    
    subgraph "Offline Training"
        TrainScript["train.py"]
        TrainedPolicy["Trained Policy"]
    end
    
    RandomAgent -->|"Interacts with"| GraspEnv
    GraspEnv -->|"Transitions"| DataStorage
    DataStorage --> RawData
    RawData --> FilterPositives
    FilterPositives -->|"Success Examples"| CombineDatasets
    RawData -->|"All Examples"| CombineDatasets
    CombineDatasets --> FinalDataset
    FinalDataset --> TrainScript
    TrainScript --> TrainedPolicy
```

For more detailed information about offline reinforcement learning in this repository, see [Offline Reinforcement Learning](#6).

Sources: README.md:96-97

## Key Implementation Considerations

When working with these agents, several important considerations should be kept in mind:

1. **High-dimensional action space**: With 40,000 possible positions (and additional rotation options in IT5+), the action space is extraordinarily large for RL problems.

2. **Sample efficiency**: Real-world robotic control has high sample costs, so the agents and training procedures are designed to be sample-efficient.

3. **Visual observations**: Unlike many RL benchmarks that use low-dimensional state vectors, these agents work directly with high-dimensional visual observations.

4. **Binary rewards**: The sparse, binary reward structure makes exploration and credit assignment particularly challenging.

5. **Evaluation metrics**: Success rate (percentage of successful grasps) is the primary metric for evaluating agent performance.

Sources: README.md:6, README.md:70-72

For detailed implementation of the DQN agent, see [DQN Grasping Agent](#5.1). For practical usage examples, see [Using the Agents](#5.2).

---

