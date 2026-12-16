<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Neural Network Architectures · fetched 2026-12-07 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This page provides a comprehensive explanation of the neural network architectures used throughout the reinforcement learning codebase. We examine network designs across different environments and algorithms, from simple dense networks for CartPole to complex convolutional architectures for Atari games. For information about training methods and algorithm implementations, see [Training and Evaluation](#9).

## Overview of Neural Networks in Reinforcement Learning

Neural networks in reinforcement learning serve as function approximators that map states to either action values (in value-based methods) or action probabilities (in policy-based methods). The codebase implements several network architectures optimized for different environments:

```mermaid
flowchart TD
    subgraph "Network Types by Environment Complexity"
        A["Simple Environments (CartPole)"] --> B["Dense Networks"]
        C["Visual Environments (Atari)"] --> D["Convolutional Networks"]
        E["Any Environment"] --> F["Actor-Critic Architectures"]
        E --> G["Specialized Architectures (Dueling Networks)"]
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [3-atari/1-breakout/breakout_dqn.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

## Dense Networks for Low-Dimensional State Spaces

For environments with low-dimensional state representations (like CartPole with 4 state variables), the codebase uses simple feed-forward neural networks with fully connected layers.

### DQN Architecture for CartPole

```mermaid
flowchart LR
    subgraph "CartPole DQN Network"
        I["Input Layer (4 neurons)"] --> H1["Hidden Layer 1 (24 neurons, ReLU)"]
        H1 --> H2["Hidden Layer 2 (24 neurons, ReLU)"]
        H2 --> O["Output Layer (2 neurons, Linear)"]
    end
```

The CartPole DQN network is implemented with the following structure:

```
Model: Sequential
_________________________________________________________________
Layer (type)                 Output Shape              Param #   
=================================================================
dense_1 (Dense)              (None, 24)                120       
_________________________________________________________________
dense_2 (Dense)              (None, 24)                600       
_________________________________________________________________
dense_3 (Dense)              (None, 2)                 50        
=================================================================
Total params: 770
Trainable params: 770
Non-trainable params: 0
```

Key implementation details:
- 'he_uniform' kernel initializer is used for robust initial weights
- ReLU activation for hidden layers and linear activation for output layer
- MSE loss function with Adam optimizer
- Target network for stabilizing learning in DQN

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:49-60]()

### MountainCar Dense Network

For the MountainCar environment, a slightly modified dense architecture is used:

```mermaid
flowchart LR
    subgraph "MountainCar DQN Network"
        I["Input Layer (2 neurons)"] --> H1["Hidden Layer 1 (32 neurons, ReLU)"]
        H1 --> H2["Hidden Layer 2 (16 neurons, ReLU)"]
        H2 --> O["Output Layer (2 neurons, Linear)"]
    end
```

Sources: [4-gym/1-mountaincar/mountaincar_dqn.py:41-48]()

## Convolutional Networks for Visual Inputs

For environments with visual inputs like Atari games, the codebase implements convolutional neural networks to process image frames.

### DQN Architecture for Atari Games

```mermaid
flowchart TD
    subgraph "Atari DQN Network"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (32 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (64 filters, 4x4, stride 2, ReLU)"]
        C2 --> C3["Conv2D (64 filters, 3x3, stride 1, ReLU)"]
        C3 --> F["Flatten Layer"]
        F --> D["Dense Layer (512 neurons, ReLU)"]
        D --> O["Output Layer (action_size neurons, Linear)"]
    end
```

The DQN network for Atari games consists of:
- Input layer that accepts 4 stacked frames of 84×84 pixels (representing game state)
- Three convolutional layers to extract spatial features
- A dense layer with 512 neurons
- Output layer with one neuron per valid action

Sources: [3-atari/1-breakout/breakout_dqn.py:79-91]()

### REINFORCE Architecture for Pong

```mermaid
flowchart TD
    subgraph "Pong REINFORCE Network"
        I["Input Layer (80x80)"] --> R["Reshape (1x80x80)"]
        R --> C1["Conv2D (32 filters, 6x6, stride 3, ReLU)"]
        C1 --> F["Flatten Layer"]
        F --> D1["Dense Layer (64 neurons, ReLU)"]
        D1 --> D2["Dense Layer (32 neurons, ReLU)"]
        D2 --> O["Output Layer (action_size neurons, Softmax)"]
    end
```

Sources: [3-atari/2-pong/pong_reinforce.py:22-34]()

## Actor-Critic Architectures

The Actor-Critic architecture uses two network components: the actor (policy network) and the critic (value network). The codebase implements two variants:

1. Separate networks for actor and critic
2. Networks with shared feature extraction layers

### Separate Actor-Critic for CartPole

```mermaid
flowchart TD
    subgraph "Actor Network"
        AI["Input Layer (4 neurons)"] --> AH1["Hidden Layer (24 neurons, ReLU)"]
        AH1 --> AO["Output Layer (2 neurons, Softmax)"]
    end
    
    subgraph "Critic Network"
        CI["Input Layer (4 neurons)"] --> CH1["Hidden Layer (24 neurons, ReLU)"]
        CH1 --> CO["Output Layer (1 neuron, Linear)"]
    end
```

For the CartPole A2C implementation, separate actor and critic networks are created with similar architectures but different output layers. The actor outputs action probabilities while the critic estimates state values.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:36-59]()

### Shared Network for A3C (Atari)

```mermaid
flowchart TD
    subgraph "A3C Architecture with Shared Layers"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (16 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (32 filters, 4x4, stride 2, ReLU)"]
        C2 --> F["Flatten Layer"]
        F --> D["Dense Layer (256 neurons, ReLU)"]
        
        D --> P["Policy Output (action_size neurons, Softmax)"]
        D --> V["Value Output (1 neuron, Linear)"]
    end
```

The A3C implementation for Atari uses a shared convolutional feature extractor followed by separate heads for the actor and critic functions. This approach is more efficient in terms of parameters and allows feature extraction to benefit from both policy and value updates.

Sources: [3-atari/1-breakout/breakout_a3c.py:67-88]()

## Specialized Architectures

### Dueling DQN Architecture

The Dueling DQN architecture separates the estimation of state value and action advantages, which can lead to better policy evaluation.

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (32 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (64 filters, 4x4, stride 2, ReLU)"]
        C2 --> C3["Conv2D (64 filters, 3x3, stride 1, ReLU)"]
        C3 --> F["Flatten Layer"]
        
        F --> AD["Advantage Stream (Dense 512, ReLU)"]
        F --> VD["Value Stream (Dense 512, ReLU)"]
        
        AD --> A["Advantage Output (action_size)"]
        VD --> V["Value Output (1)"]
        
        A --> AG["Advantage - Mean(Advantage)"]
        V --> VE["Value Expanded"]
        
        AG --> Q["Q Value"]
        VE --> Q
    end
```

Key implementation details:
- Shared convolutional layers for feature extraction
- Separate streams for value and advantage estimation
- Special aggregation layer that combines value and advantages to produce Q-values
- The advantage stream is normalized by subtracting its mean to improve stability

Sources: [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105]()

## Network Architecture Comparison

This table summarizes the key network architectures across different environments and algorithms:

| Environment | Algorithm | Architecture Type | Input Shape | Hidden Layers | Output | Activation |
|-------------|-----------|------------------|-------------|---------------|--------|------------|
| CartPole | DQN | Dense | (4,) | 2x24 | 2 (Q-values) | ReLU → Linear |
| CartPole | A2C Actor | Dense | (4,) | 24 | 2 (Probabilities) | ReLU → Softmax |
| CartPole | A2C Critic | Dense | (4,) | 24 | 1 (Value) | ReLU → Linear |
| Atari | DQN | CNN | (84,84,4) | Conv→Dense | action_size | ReLU → Linear |
| Atari | Dueling DQN | CNN+Dueling | (84,84,4) | Conv→Dual Streams | action_size | ReLU → Linear |
| Atari | A3C | CNN+Shared | (84,84,4) | Conv→Dense→Dual Heads | action_size + 1 | ReLU → Softmax/Linear |
| Pong | REINFORCE | CNN | (80*80,) | Conv→Dense | action_size | ReLU → Softmax |
| MountainCar | DQN | Dense | (2,) | 32→16 | 2 (Q-values) | ReLU → Linear |

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py](), [3-atari/1-breakout/breakout_a3c.py](), [3-atari/2-pong/pong_reinforce.py](), [4-gym/1-mountaincar/mountaincar_dqn.py]()

## Network Initialization and Optimizer Settings

Different initialization strategies and optimizers are used across the implementations:

```mermaid
flowchart LR
    subgraph "Initializer and Optimizer Patterns"
        A["Value-Based Networks"] --> B["he_uniform Initializer"]
        A --> C["Adam/RMSprop Optimizer"]
        
        D["Policy-Based Networks"] --> E["glorot_uniform Initializer"]
        D --> F["Adam Optimizer"]
    end
```

Common optimizer settings:
- DQN for CartPole: Adam with lr=0.001
- DQN for Atari: RMSprop with lr=0.00025, epsilon=0.01
- A2C for CartPole: Actor with lr=0.001, Critic with lr=0.005
- A3C for Atari: RMSprop with lr=2.5e-4

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:59](), [3-atari/1-breakout/breakout_dqn.py:73](), [2-cartpole/4-actor-critic/cartpole_a2c.py:25-26](), [3-atari/1-breakout/breakout_a3c.py:35-36]()

## Pre-processing for Visual Inputs

```mermaid
flowchart LR
    subgraph "Atari Image Processing Pipeline"
        I["RGB Image (210x160x3)"] --> G["Grayscale Conversion"]
        G --> R["Resize to 84x84"]
        R --> S["Stack 4 Frames"]
        S --> N["Normalize (Divide by 255)"]
    end
```

For Atari environments, a consistent pre-processing pattern is used across implementations:
1. Convert RGB images to grayscale
2. Resize to 84×84 pixels
3. Stack 4 consecutive frames to provide temporal information
4. Normalize pixel values to [0,1] range by dividing by 255

This pre-processing reduces input dimensionality while preserving essential visual information, making the network more efficient to train.

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_a3c.py:342-346]()

## Summary

The neural network architectures in the reinforcement learning codebase follow these key design principles:

1. **Appropriate architecture for the task**:
   - Dense networks for low-dimensional state spaces
   - Convolutional networks for visual inputs

2. **Specialized architectures for improved learning**:
   - Actor-Critic architectures with separate or shared networks
   - Dueling architecture for better advantage estimation

3. **Consistent initialization and optimization**:
   - Appropriate weight initializers (he_uniform, glorot_uniform)
   - Suitable optimizers and learning rates for each task

These network architectures provide a foundation for implementing various reinforcement learning algorithms across different environments, balancing representational power with computational efficiency.

---

