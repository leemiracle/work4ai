<!-- source: DeepWiki mcp.deepwiki.com · repo navneet-nmk/Pytorch-RL-CPP · page 7 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [ExperienceReplay.cpp](ExperienceReplay.cpp)
- [ExperienceReplay.h](ExperienceReplay.h)
- [PrioritizedExperienceReplay.cpp](PrioritizedExperienceReplay.cpp)
- [PrioritizedExperienceReplay.h](PrioritizedExperienceReplay.h)
- [README.md](README.md)
- [Trainer.cpp](Trainer.cpp)
- [Trainer.h](Trainer.h)
- [categorical_dqn.h](categorical_dqn.h)
- [dqn.h](dqn.h)
- [main.cpp](main.cpp)
- [noisy.h](noisy.h)

</details>



This page provides definitions for codebase-specific terms, Reinforcement Learning (RL) jargon, and domain concepts utilized throughout the **Pytorch-RL-CPP** framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Reinforcement Learning Concepts

### Experience Replay
A mechanism to store and reuse past transitions to break the correlation between consecutive samples in a temporal sequence.
*   **Implementation**: Handled by `ExperienceReplay` using a `std::deque` as a circular buffer [ExperienceReplay.h:16-19]().
*   **Data Flow**: Transitions consisting of `(state, new_state, action, reward, done)` are pushed into the buffer during the training loop [Trainer.cpp:151-151]().
*   **Sampling**: Random batches are retrieved using `std::sample` to train the neural networks [ExperienceReplay.cpp:39-45]().

### Prioritized Experience Replay (PER)
An evolution of experience replay that prioritizes transitions with higher Temporal Difference (TD) error, suggesting the agent has more to learn from them.
*   **Implementation**: Uses a `std::priority_queue` containing `element` structs [PrioritizedExperienceReplay.h:39-43]().
*   **Ordering**: The `element` struct implements `operator<` to ensure the max-heap is ordered by `td_error` [PrioritizedExperienceReplay.h:30-37]().
*   **Sampling**: Unlike the uniform buffer, sampling from this implementation is destructive; it pops the top elements from the priority queue [PrioritizedExperienceReplay.cpp:46-57]().

### Double DQN (DDQN)
An algorithm that reduces overestimation of Q-values by decoupling the action selection from the action evaluation.
*   **Code Entity**: Managed within `Trainer::compute_td_loss` [Trainer.cpp:19-69]().
*   **Logic**: The "online" `network` selects the best action for the next state, while the `target_network` evaluates that action to provide the target Q-value [Trainer.cpp:58-59]().

### Distributional RL (C51)
An RL approach that learns the distribution of returns rather than just the expected mean value.
*   **Implementation**: Defined in the `CategoricalDQN` struct [categorical_dqn.h:12-51]().
*   **Atoms**: The range of possible returns is discretized into a fixed set of "atoms" (`num_atoms`) [categorical_dqn.h:15-15]().
*   **Projection**: The `act()` function calculates the expected value by performing a dot product between the probability distribution and a `linspace` support [categorical_dqn.h:36-41]().

---

## Codebase Entities and Data Structures

### Network Architectures to Code Mapping
The following diagram bridges the mathematical concepts of RL layers to the specific C++ structs and LibTorch modules implemented in the codebase.

**RL Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Convolutional Q-Network"]
        B["Distributional Q-Network"]
        C["Noisy Exploration Layer"]
    end

    subgraph "Code Entity Space"
        A --> D["struct DQN (dqn.h)"]
        B --> E["struct CategoricalDQN (categorical_dqn.h)"]
        C --> F["struct NoisyLinear (noisy.h)"]
        
        D --> D1["conv1, conv2, conv3 (torch::nn::Conv2d)"]
        D --> D2["linear1, output (torch::nn::Linear)"]
        
        E --> E1["linear1, linear2"]
        E --> E2["noisy1, noisy2 (NoisyLinear)"]
        
        F --> F1["W_mu, W_sigma (Parameters)"]
        F --> F2["W_epsilon (Buffer)"]
    end
```
Sources: [dqn.h:10-45](), [categorical_dqn.h:12-51](), [noisy.h:11-65]()

### Training Lifecycle Entities
The `Trainer` class orchestrates the interaction between the environment (ALE) and the learning components.

**Trainer Data Flow and Interaction**
```mermaid
graph LR
    subgraph "Environment Interaction"
        ALE["ALEInterface (ale)"]
        OBS["get_tensor_observation()"]
    end

    subgraph "Optimization Loop"
        TR["Trainer::train()"]
        LOSS["compute_td_loss()"]
        BUFF["ExperienceReplay (buffer)"]
    end

    subgraph "Model Management"
        NET["network (DQN)"]
        TNET["target_network (DQN)"]
        SYNC["loadstatedict()"]
    end

    ALE -- "Raw RGB" --> OBS
    OBS -- "torch::Tensor" --> TR
    TR -- "Push Transition" --> BUFF
    BUFF -- "Sample Batch" --> LOSS
    LOSS -- "Update" --> NET
    NET -- "Sync every N frames" --> SYNC
    SYNC -- "Copy Weights" --> TNET
```
Sources: [Trainer.h:14-40](), [Trainer.cpp:114-179](), [Trainer.cpp:19-69](), [Trainer.cpp:94-112]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ALE** | Arcade Learning Environment. The C++ interface used to interact with Atari 2600 ROMs. | [Trainer.h:19](), [main.cpp:4]() |
| **Epsilon Greedy** | An exploration strategy where the agent chooses a random action with probability $\epsilon$ and the best-known action otherwise. | [Trainer.cpp:78-80](), [Trainer.cpp:125-137]() |
| **Target Network** | A copy of the Q-network used to provide stable targets during the TD-loss calculation. | [Trainer.h:17](), [Trainer.cpp:169-170]() |
| **TD Error** | Temporal Difference Error. The difference between the estimated Q-value and the target Q-value. | [PrioritizedExperienceReplay.h:19](), [Trainer.cpp:61-61]() |
| **NoisyLinear** | A linear layer that adds learnable Gaussian noise to the weights for parameter-space exploration. | [noisy.h:11-12]() |
| **loadstatedict** | A custom function to copy parameters and buffers from one `torch::nn::Module` to another, mimicking Python's `load_state_dict`. | [Trainer.cpp:94-112]() |
| **Vmin / Vmax** | The boundaries of the support for the value distribution in Distributional RL. | [categorical_dqn.h:45-46]() |

---

## Domain Concepts

### Factorized Gaussian Noise
Used in `NoisyLinear` to reduce the number of random variables needed. Instead of generating noise for every weight ($I \times O$), it generates noise for inputs ($I$) and outputs ($O$) and uses their outer product.
*   **Logic**: The noise is scaled using the `scale_noise` function: $f(x) = sgn(x)\sqrt{|x|}$ [noisy.h:58-62]().
*   **Reset**: Noise is regenerated at specific intervals using `reset_noise()` [noisy.h:49-56]().

### State Observation
In this codebase, Atari frames are converted from raw RGB vectors into 4D Tensors for PyTorch.
*   **Dimensions**: `{1, 3, 210, 160}` representing `[Batch, Channels, Height, Width]` [Trainer.cpp:90-91]().
*   **Type Conversion**: Raw `unsigned char` data from ALE is cast to `int64_t` before tensor creation [Trainer.cpp:82-92]().

Sources: [noisy.h:11-65](), [Trainer.cpp:82-92](), [categorical_dqn.h:12-51](), [ExperienceReplay.h:16-29](), [PrioritizedExperienceReplay.h:18-37]()