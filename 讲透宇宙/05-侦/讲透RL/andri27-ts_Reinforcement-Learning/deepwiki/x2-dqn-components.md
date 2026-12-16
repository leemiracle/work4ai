<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · extra page DQN Components · fetched 2026-12-07 -->

# DQN Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/atari_wrappers.py](Week3/atari_wrappers.py)
- [Week3/buffers.py](Week3/buffers.py)

</details>



## Purpose and Scope

This page details the key components of the Deep Q-Network (DQN) implementation in the repository. It focuses on the architectural elements that enable DQN to function effectively, specifically highlighting the Replay Buffer and Environment Wrappers. For information about DQN variants such as Double DQN, Dueling Networks, and Noisy Nets, see [DQN Variants](#2.2.2).

## High-Level Architecture

The DQN implementation is structured with several interconnected components. Below is a diagram showing how these components interact:

```mermaid
flowchart TB
    subgraph "DQN System Components"
        Agent["Agent Class"]
        CC["CentralControl"]
        RB["ReplayBuffer"]
        NN["Neural Networks<br>(DQN/DuelingDQN/NoisyNets)"]
        Env["Environment"]
        EW["Atari Wrappers"]
        
        Agent -->|"controls"| CC
        Agent -->|"stores experience in"| RB
        CC -->|"uses/updates"| NN
        CC -->|"samples from"| RB
        Agent -->|"interacts with"| Env
        Env -->|"wrapped by"| EW
        EW -->|"processed observations"| Agent
    end
```

Sources: [Week3/README.md:85-92]()

The DQN implementation is divided into six main Python files:
- **main.py**: Creates the agent and environment, controls the game loop
- **agents.py**: Contains the Agent class that interfaces with other components
- **central_control.py**: Manages DQN instantiation, optimization, and loss calculation
- **buffers.py**: Implements the ReplayBuffer for experience storage and retrieval
- **neural_net.py**: Defines the neural network architectures
- **atari_wrappers.py**: Contains environment wrappers for preprocessing observations

## Environment Wrappers

Environment wrappers are crucial for transforming raw game observations into a format suitable for neural network processing. The implementation includes several wrappers adapted from OpenAI Baselines.

### Wrapper Pipeline

```mermaid
flowchart LR
    RawEnv["Raw Atari Environment"]
    MaxSkip["MaxAndSkipEnv<br>(4-frame skip)"]
    Fire["FireResetEnv<br>(Auto-fire on reset)"]
    Warp["WarpFrame<br>(84x84 grayscale)"]
    PyTorch["ImageToPyTorch<br>(CHW format)"]
    Stack["FrameStack<br>(4 frames stacked)"]
    Scale["ScaledFloatFrame<br>(0-1 normalization)"]
    
    RawEnv --> MaxSkip
    MaxSkip --> Fire
    Fire --> Warp
    Warp --> PyTorch
    PyTorch --> Stack
    Stack --> Scale
    
    Style["Processed Observation<br>4x84x84 float tensor"]
    
    Scale --> Style
```

Sources: [Week3/atari_wrappers.py:160-169]()

### Key Wrappers

1. **MaxAndSkipEnv**: Returns only every 4th frame and takes the maximum pixel values between the last two frames to handle flickering objects.
   
2. **FireResetEnv**: Automatically presses the FIRE button at the beginning of episodes for games that require it.
   
3. **WarpFrame**: Converts RGB images to 84x84 grayscale format.
   
4. **ImageToPyTorch**: Reorders dimensions from HWC (height, width, channel) format to CHW (channel, height, width) format used by PyTorch.
   
5. **FrameStack**: Stacks the last 4 frames together to provide temporal information.
   
6. **ScaledFloatFrame**: Normalizes pixel values from 0-255 to 0-1 range.

The combined wrappers efficiently transform complex visual inputs into a standardized format suitable for neural network processing.

Sources: [Week3/atari_wrappers.py:42-169]()

## Replay Buffer

The Replay Buffer is a critical component that stores the agent's experiences and enables efficient learning from past interactions. The implementation supports standard experience replay as well as multi-step learning.

### Implementation Details

```mermaid
classDiagram
    class ReplayBuffer {
        -buffer: collections.deque
        -n_multi_step: int
        -gamma: float
        +append(memory)
        +sample(batch_size)
        +__len__()
    }
    
    class Memory {
        +obs: np.array
        +action: int
        +reward: float
        +new_obs: np.array
        +done: bool
    }
    
    ReplayBuffer --o Memory : "stores"
```

Sources: [Week3/buffers.py:6-64]()

The ReplayBuffer class uses a double-ended queue (deque) with a fixed maximum length to store experiences. Each experience (memory) contains:
- Current observation
- Action taken
- Reward received
- Next observation
- Done flag (whether the episode ended)

### Multi-Step Learning Support

The buffer supports n-step returns for improved learning efficiency:

1. When sampling experiences, the buffer computes n-step rewards by summing discounted rewards across multiple timesteps.
2. It also correctly handles episode terminations within the n-step window.
3. The future state is taken from the nth step rather than the immediate next state.

This implementation calculates the n-step return as:

R_t + γR_{t+1} + γ²R_{t+2} + ... + γ^{n-1}R_{t+n-1}

Sources: [Week3/buffers.py:24-64](), [Week3/README.md:65-76]()

## Agent and Central Control

The DQN agent implementation follows a clear separation of responsibilities:

```mermaid
flowchart LR
    subgraph "Agent Components"
        Agent["Agent Class<br>(agents.py)"]
        CC["CentralControl<br>(central_control.py)"]
        
        Agent -->|"1. Select actions<br>2. Store experiences<br>3. Manage training"| CC
        CC -->|"1. Optimize network<br>2. Calculate loss<br>3. Handle target updates"| NN["Neural Networks<br>(neural_net.py)"]
    end
```

Sources: [Week3/README.md:85-89]()

The Agent class handles high-level operations:
- Interacting with the environment
- Storing experiences in the replay buffer
- Deciding when to train the network

The CentralControl class manages network-specific operations:
- Instantiating the appropriate network architecture
- Performing optimization steps
- Computing loss values
- Handling target network updates

This separation creates a modular design that allows for easy swapping of different DQN variants.

## Neural Network Architectures

The implementation supports several neural network architectures for DQN:

1. **Basic DQN**: Standard convolutional network that outputs Q-values for each action.

2. **Dueling DQN**: Separates value and advantage streams:
   - One stream estimates state value V(s)
   - Another stream estimates advantage values A(s,a)
   - Combines these to produce Q-values: Q(s,a) = V(s) + A(s,a) - mean(A(s))

3. **Noisy Networks**: Replaces standard linear layers with noisy layers that add parameterized noise for exploration.

These networks share a common convolutional backbone for processing visual inputs from Atari environments.

Sources: [Week3/README.md:31-60]()

## Summary

The DQN implementation is organized into modular components that work together to enable effective reinforcement learning:
- **Environment Wrappers** transform raw observations into suitable network inputs
- **Replay Buffer** stores experiences and supports multi-step learning
- **Agent and Central Control** manage the interaction and training process
- **Neural Networks** approximate the Q-function with various architectural improvements

This modular design allows for easy experimentation with different DQN variants while maintaining a common framework.

---

