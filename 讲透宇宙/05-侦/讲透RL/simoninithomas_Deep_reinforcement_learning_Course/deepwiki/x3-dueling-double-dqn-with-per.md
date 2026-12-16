<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Dueling Double DQN with PER · fetched 2026-12-07 -->

# Dueling Double DQN with PER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb](Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb)
- [Dueling Double DQN with PER and fixed-q targets/assets/Preview.png](Dueling Double DQN with PER and fixed-q targets/assets/Preview.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.gif](Dueling Double DQN with PER and fixed-q targets/assets/doom.gif)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.png](Dueling Double DQN with PER and fixed-q targets/assets/doom.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/model.png](Dueling Double DQN with PER and fixed-q targets/assets/model.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)

</details>



This page documents the implementation of a Dueling Double Deep Q Network (DDDQN) with Prioritized Experience Replay (PER) for the Doom video game environment. This advanced reinforcement learning algorithm combines several enhancements to the basic DQN algorithm to achieve improved learning efficiency and performance.

## Algorithm Overview

Dueling Double DQN with PER integrates three key improvements to the standard DQN algorithm:

1. **Dueling Network Architecture**: Separates the estimation of state values and action advantages
2. **Double Q-learning**: Reduces overestimation bias by decoupling action selection and evaluation 
3. **Prioritized Experience Replay**: Samples important transitions more frequently for improved learning

The implementation is applied to the "deadly corridor" scenario in the Doom environment, where an agent must navigate a corridor with enemies to reach a vest at the end.

```mermaid
graph TD
    subgraph "Algorithm Components"
        DQN["DQN (Base Algorithm)"]
        Dueling["Dueling Architecture"]
        Double["Double Q-learning"]
        PER["Prioritized Experience Replay"]
        
        DQN --> Dueling
        DQN --> Double
        DQN --> PER
        
        Dueling & Double & PER --> DDDQN["Dueling Double DQN with PER"]
    end
    
    subgraph "Environment"
        DDDQN --> Doom["Doom (deadly_corridor)"]
    end
    
    subgraph "Pipeline"
        State["Game State"] --> Preprocess["Frame Preprocessing"]
        Preprocess --> Stack["Frame Stacking"]
        Stack --> Network["DDDQN Network"]
        Network --> Action["Action Selection"]
        Action --> Env["Environment Step"]
        Env --> Reward["Reward"]
        Env --> NextState["Next State"]
        
        Experience["Experience (s,a,r,s')"] --> Memory["PER Memory"]
        State & Action & Reward & NextState --> Experience
        
        Memory --> Sampling["Sample Batch"]
        Sampling --> Update["Network Update"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:1-98]()

## Architecture Components

### Dueling Network Architecture

The Dueling architecture splits the traditional Q-network into two separate streams:

1. **Value Stream**: Estimates the value of being in a particular state (V(s))
2. **Advantage Stream**: Estimates the advantage of taking a specific action in that state (A(s,a))

These streams are then combined to produce Q-values using the formula:

Q(s,a) = V(s) + (A(s,a) - 1/|A| * sum(A(s,a')))

This aggregation helps the network learn which states are valuable regardless of the actions taken.

```mermaid
graph TD
    Input["Input (100x120x4)"] --> Conv1["Conv2D (32 filters, 8x8 kernel, stride 4)"]
    Conv1 --> ELU1["ELU Activation"]
    ELU1 --> Conv2["Conv2D (64 filters, 4x4 kernel, stride 2)"]
    Conv2 --> ELU2["ELU Activation"]
    ELU2 --> Conv3["Conv2D (128 filters, 4x4 kernel, stride 2)"]
    Conv3 --> ELU3["ELU Activation"]
    ELU3 --> Flatten["Flatten Layer"]
    
    Flatten --> ValueFC["Value Stream: Dense(512)"]
    Flatten --> AdvFC["Advantage Stream: Dense(512)"]
    
    ValueFC --> ValueOut["Value Output: Dense(1)"]
    AdvFC --> AdvOut["Advantage Output: Dense(action_size)"]
    
    ValueOut --> Aggregation["Aggregation Layer"]
    AdvOut --> Aggregation
    
    Aggregation --> QValues["Q-Values Output"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:376-499]()

### Double Q-Learning

Double Q-learning addresses the overestimation bias in standard Q-learning by using two separate networks:

1. **DQNetwork**: The primary network for action selection
2. **TargetNetwork**: A secondary network for action evaluation

The target network parameters are periodically updated to match the primary network (every `max_tau` steps). This separation helps provide more stable target values during training.

```mermaid
graph LR
    subgraph "Double Q-Learning"
        DQN["DQNetwork"] --> Select["Action Selection"]
        Target["TargetNetwork"] --> Evaluate["Action Evaluation"]
        
        Evaluate --> TDTarget["TD Target"]
        Select --> Action["Selected Action"]
        
        DQN --> Update["Update Network"]
        Update --> DQN
        
        DQN -- "Copy weights every max_tau steps" --> Target
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:508-516](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:338-340]()

### Prioritized Experience Replay (PER)

PER improves the learning efficiency by sampling transitions with higher expected learning progress more frequently. It uses a SumTree data structure to efficiently store and sample experiences based on their priority.

```mermaid
graph TD
    subgraph "SumTree Structure"
        Root["Root (Sum of all priorities)"] --> L1_1["Parent Node 1"]
        Root --> L1_2["Parent Node 2"]
        
        L1_1 --> L2_1["Leaf Node 1 (Priority)"]
        L1_1 --> L2_2["Leaf Node 2 (Priority)"]
        L1_2 --> L2_3["Leaf Node 3 (Priority)"]
        L1_2 --> L2_4["Leaf Node 4 (Priority)"]
        
        L2_1 --- D1["Experience 1"]
        L2_2 --- D2["Experience 2"]
        L2_3 --- D3["Experience 3"]
        L2_4 --- D4["Experience 4"]
    end
    
    subgraph "PER Process"
        Store["Store Experience"] --> MaxP["Assign max priority"]
        MaxP --> AddTree["Add to SumTree"]
        
        Sample["Sample Batch"] --> Segment["Divide priority range into segments"]
        Segment --> SampleV["Sample value from each segment"]
        SampleV --> Retrieve["Retrieve experiences"]
        Retrieve --> ISWeights["Calculate IS weights"]
        
        Train["Train Network"] --> CalculateTD["Calculate TD error"]
        CalculateTD --> UpdateP["Update priorities"]
    end
```

The key components of PER are:

1. **SumTree**: A binary tree data structure where:
   - Leaf nodes store experience priorities
   - Parent nodes store the sum of their children's priorities
   - The root node contains the sum of all priorities

2. **Importance Sampling Weights**: Corrects the bias introduced by non-uniform sampling

3. **Priority Update**: After learning from a batch, the priorities are updated based on the TD error

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-699](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:707-812]()

## Implementation Details

### Network Definition

The network is implemented as the `DDDQNNet` class with TensorFlow, containing:
- Three convolutional layers with ELU activations
- Two separate streams for value and advantage
- An aggregation layer combining the streams
- Loss calculation with importance sampling weights for PER

```python
class DDDQNNet:
    def __init__(self, state_size, action_size, learning_rate, name):
        # Network structure 
        # Input -> Conv layers -> Split into Value and Advantage streams -> Aggregate
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499]()

### Frame Preprocessing

Before being fed into the network, frames from the Doom environment undergo several preprocessing steps:

1. **Cropping**: Remove uninformative parts of the frame
2. **Normalization**: Scale pixel values to [0,1]
3. **Resizing**: Resize to 100x120 pixels
4. **Frame Stacking**: Stack 4 consecutive frames to capture motion

```mermaid
graph LR
    Frame["Raw Frame"] --> Crop["Crop Frame"]
    Crop --> Normalize["Normalize Pixels"]
    Normalize --> Resize["Resize to 100x120"]
    Resize --> Stack["Stack 4 Frames"]
    Stack --> Input["Network Input (100x120x4)"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:235-247](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:278-307]()

### Training Process

The training process follows these steps:

1. **Initialization**:
   - Create the primary and target networks
   - Initialize the PER memory
   - Preload memory with random experiences

2. **Training Loop**:
   - Choose action using epsilon-greedy policy
   - Execute action in environment
   - Store experience in PER memory
   - Sample batch from memory (prioritized)
   - Calculate TD targets using Double Q-learning
   - Update network weights
   - Periodically update target network
   - Decay exploration rate (epsilon)

3. **Evaluation**:
   - Test the trained model on the environment
   - Calculate average reward

```mermaid
graph TD
    Start["Initialize Networks & Memory"] --> Preload["Preload Memory"]
    Preload --> Loop["Training Loop"]
    
    subgraph "Episode Loop"
        Loop --> NewEp["New Episode"]
        NewEp --> ActionLoop["Action Loop"]
        
        subgraph "Action Selection"
            ActionLoop --> State["Process State"]
            State --> EpsilonGreedy["Epsilon-Greedy Policy"]
            EpsilonGreedy --> RandomAct["Random Action (Prob: epsilon)"]
            EpsilonGreedy --> PredictAct["Predicted Action (Prob: 1-epsilon)"]
            RandomAct --> Action["Selected Action"]
            PredictAct --> Action
        end
        
        Action --> Step["Execute in Environment"]
        Step --> Store["Store Experience in PER"]
        Store --> Learn["Learn from Batch"]
        
        subgraph "Learning Step"
            Learn --> Sample["Sample Batch from PER"]
            Sample --> TDTarget["Calculate TD Targets"]
            TDTarget --> UpdateWeights["Update Network Weights"]
            UpdateWeights --> UpdatePriorities["Update Priorities in PER"]
        end
        
        Learn --> UpdateTarget["Update Target Network (every tau steps)"]
        UpdateTarget --> DecayEpsilon["Decay Epsilon"]
        DecayEpsilon --> NextStep["Next Step or End Episode"]
        NextStep --> ActionLoop
        NextStep -- "End of Episode" --> NewEp
    end
    
    Loop -- "End of Training" --> Test["Test Model"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:832-1021]()

### Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| state_size | [100,120,4] | Input dimensions (width, height, channels) |
| action_size | 7 | Number of possible actions |
| learning_rate | 0.00025 | Learning rate for RMSProp optimizer |
| total_episodes | 5000 | Total episodes for training |
| max_steps | 5000 | Maximum steps per episode |
| batch_size | 64 | Batch size for training |
| max_tau | 10000 | Steps before target network update |
| explore_start | 1.0 | Initial exploration rate |
| explore_stop | 0.01 | Minimum exploration rate |
| decay_rate | 0.00005 | Exponential decay rate for exploration |
| gamma | 0.95 | Discount factor |
| memory_size | 100000 | Size of replay memory |
| pretrain_length | 100000 | Initial experiences to collect before training |
| PER_e | 0.01 | Small constant to ensure non-zero priority |
| PER_a | 0.6 | Priority exponent (controls how much prioritization is used) |
| PER_b | 0.4 | Importance sampling weight initial value |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:712-716]()

## Doom Environment

The implementation uses the "deadly_corridor" scenario from the VizDoom environment, where:

1. The agent navigates a corridor with enemies on both sides
2. A green vest (the goal) is placed at the opposite end
3. The agent must learn to kill the enemies while navigating to the vest

```mermaid
graph LR
    subgraph "Doom Environment"
        Start["Start Position"] --> Corridor["Corridor with Enemies"]
        Corridor --> Vest["Green Vest (Goal)"]
    end
    
    subgraph "Available Actions"
        Actions["Available Actions:"]
        Action1["Move Left"]
        Action2["Move Right"]
        Action3["Attack"]
        Action4["Move Forward"]
        Action5["Move Backward"]
        Action6["Turn Left"]
        Action7["Turn Right"]
    end
    
    subgraph "Reward Structure"
        Rewards["Rewards:"]
        Reward1["+dX for getting closer to vest"]
        Reward2["-dX for getting further"]
        Reward3["-100 death penalty"]
    end
```

The environment configuration is specified in `deadly_corridor.cfg`, which includes:

- Screen resolution and format
- Available buttons
- Rewards structure
- Episode timeout

Sources: [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:131-154](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:162-181]()

## Results and Model Performance

After training, the agent learns to navigate the corridor, kill enemies, and reach the vest. The performance of the model shows:

1. The agent understands it needs to kill enemies before moving forward
2. The agent can successfully navigate to the vest while surviving enemy encounters
3. Optimal performance requires extensive training (approximately 2 days on GPU)

The trained models are available for download from the link in [Dueling Double DQN with PER and fixed-q targets/models/models link.txt:1]()

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:7-14](), [Dueling Double DQN with PER and fixed-q targets/models/models link.txt:1]()

## Conclusion

The Dueling Double DQN with PER implementation demonstrates the effectiveness of combining multiple DQN improvements for complex environments like Doom. The integration of dueling architecture, double Q-learning, and prioritized experience replay helps the agent learn more efficiently by:

1. Separating state value estimation from action advantages
2. Reducing overestimation bias in Q-value targets
3. Focusing learning on the most informative experiences

This implementation serves as a comprehensive example of modern deep reinforcement learning techniques applied to a challenging 3D navigation and combat task.

---

