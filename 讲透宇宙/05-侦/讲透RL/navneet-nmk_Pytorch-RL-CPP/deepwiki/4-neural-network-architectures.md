<!-- source: DeepWiki mcp.deepwiki.com · repo navneet-nmk/Pytorch-RL-CPP · page 4 Neural Network Architectures · fetched 2026-12-07 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categorical_dqn.h](categorical_dqn.h)
- [dqn.h](dqn.h)
- [noisy.h](noisy.h)

</details>



This page provides an overview of the neural network architectures implemented in the Pytorch-RL-CPP library. These modules define how agents process environment observations—ranging from raw pixel data to abstract state vectors—and how they determine the optimal actions or value distributions.

The architectures are implemented as `torch::nn::Module` structs, leveraging the Libtorch C++ frontend to provide high-performance forward passes and gradient computations.

### Architectural Overview

The library supports three primary architectural components that can be composed to form various Reinforcement Learning agents:

1.  **Convolutional Q-Networks**: Standard architectures for processing spatial data (Atari frames).
2.  **Distributional Networks**: Networks that output a probability distribution over possible return values rather than a single scalar mean.
3.  **Noisy Layers**: Specialized linear layers that inject learnable noise to facilitate exploration.

The following diagram illustrates the relationship between these architectural components and the core RL entities in the codebase:

**Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Neural Network Modules"
        DQN["struct DQN (dqn.h)"]
        CDQN["struct CategoricalDQN (categorical_dqn.h)"]
        NL["struct NoisyLinear (noisy.h)"]
    end

    subgraph "Core Components"
        TR["Trainer (Trainer.h)"]
        OPT["torch::optim::Adam"]
    end

    TR -->|"instantiates"| DQN
    TR -->|"instantiates"| CDQN
    CDQN -->|"uses"| NL
    DQN -.->|"gradient descent"| OPT
    CDQN -.->|"gradient descent"| OPT
```
Sources: [dqn.h:10-10](), [categorical_dqn.h:12-12](), [noisy.h:11-11](), [Trainer.h:1-20]()

---

### DQN: Convolutional Q-Network
The `DQN` struct implements the classic architecture used for Atari games. It utilizes three convolutional layers to extract spatial features from input frames, followed by fully connected layers to map these features to action-specific Q-values.

*   **Feature Extraction**: Three `torch::nn::Conv2d` layers with decreasing kernel sizes and varying strides.
*   **Decision Making**: A large hidden linear layer (`64*22*16` to `512`) followed by an output layer representing `num_actions`.
*   **Action Selection**: The `act()` method performs a greedy selection by taking the `argmax` of the forward pass results.

For details, see [DQN: Convolutional Q-Network](#4.1).

Sources: [dqn.h:11-24](), [dqn.h:37-41]()

---

### CategoricalDQN: Distributional RL (C51)
The `CategoricalDQN` struct implements the C51 algorithm's architecture. Instead of predicting a single expected value for each action, it predicts a categorical distribution across a fixed set of "atoms" representing different possible reward outcomes.

*   **Hybrid Layers**: Combines standard `torch::nn::Linear` layers with `NoisyLinear` layers for exploration.
*   **Distributional Output**: The final output is reshaped and normalized via `torch::softmax` to produce probabilities across the support defined by `Vmin`, `Vmax`, and `num_atoms`.
*   **Projection**: The `act()` method calculates the expected value by performing a dot product between the predicted distribution and a `linspace` of the support atoms.

For details, see [CategoricalDQN: Distributional Reinforcement Learning (C51)](#4.2).

Sources: [categorical_dqn.h:13-24](), [categorical_dqn.h:32-34](), [categorical_dqn.h:36-41]()

---

### NoisyLinear: Factorized Gaussian Noise
`NoisyLinear` is a drop-in replacement for standard linear layers designed to replace $\epsilon$-greedy exploration with parameter-space noise. It maintains both "mean" and "sigma" weights, allowing the agent to learn the appropriate level of exploration for different states.

*   **Noise Buffers**: Uses `W_epsilon` and `b_epsilon` buffers to store stochastic noise generated via `scale_noise()`.
*   **Training vs. Eval**: In training mode, noise is added to the weights; in evaluation mode, the layer acts deterministically using only the learned means.
*   **Parameter Initialization**: Uses specialized `reset_params` and `reset_noise` methods to maintain stability during training.

For details, see [NoisyLinear: Factorized Gaussian Noise for Exploration](#4.3).

Sources: [noisy.h:11-23](), [noisy.h:25-38](), [noisy.h:49-56]()

---

### Data Flow and Layer Interactions

The following diagram demonstrates how data flows through a complex architecture like the `CategoricalDQN`, which incorporates both standard and noisy components.

**CategoricalDQN Data Flow**
```mermaid
sequenceDiagram
    participant I as Input Tensor
    participant L as Linear1/2 (ReLU)
    participant N as NoisyLinear1 (ReLU)
    participant O as NoisyLinear2 (Output)
    participant S as Softmax/View
    
    I->>L: [batch, num_inputs]
    L->>N: [batch, 128]
    Note over N: reset_noise() called per step
    N->>O: [batch, 512]
    O->>S: [batch, num_actions * num_atoms]
    S->>S: view({-1, num_atoms})
    Note right of S: Distributional mapping
    S->>I: [batch, num_actions, num_atoms]
```
Sources: [categorical_dqn.h:26-34](), [noisy.h:25-38]()

---

