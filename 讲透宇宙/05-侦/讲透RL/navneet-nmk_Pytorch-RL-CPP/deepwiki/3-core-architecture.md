<!-- source: DeepWiki mcp.deepwiki.com · repo navneet-nmk/Pytorch-RL-CPP · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [Trainer.h](Trainer.h)

</details>



The Pytorch-RL-CPP system is designed with a modular approach to Reinforcement Learning, separating environment interaction, neural network modeling, and experience storage. At the center of this architecture is the `Trainer` class, which orchestrates the data flow between the Arcade Learning Environment (ALE), the LibTorch-based neural networks, and the replay buffers.

### System Overview Diagram

This diagram illustrates how the primary code entities interact during a training step, bridging the gap between high-level RL concepts and the specific classes implemented in the codebase.

**Component Interaction Map**
```mermaid
graph TD
    subgraph "Entrypoint"
        [main.cpp] -- "instantiates" --> [Trainer]
    end

    subgraph "Trainer Orchestration (Trainer.h)"
        [Trainer] -- "manages" --> [ALEInterface]
        [Trainer] -- "updates" --> [DQN_online]
        [Trainer] -- "syncs to" --> [DQN_target]
        [Trainer] -- "pushes to" --> [ExperienceReplay]
    end

    subgraph "Neural Networks"
        [DQN_online] -- "inherits" --> [torch::nn::Module]
        [DQN_target] -- "inherits" --> [torch::nn::Module]
    end

    subgraph "Memory"
        [ExperienceReplay] -- "stores" --> [Transition_Tuples]
    end

    [Trainer] -- "calls train()" --> [ALEInterface]
    [ALEInterface] -- "returns raw pixels" --> [get_tensor_observation]
    [get_tensor_observation] -- "returns torch::Tensor" --> [Trainer]
```
**Sources:** [Trainer.h:14-40](), [main.cpp:1-11](), [dqn.h:10-15]()

---

## [Application Entrypoint (main.cpp)](#3.1)

The `main.cpp` file serves as the bootstrap for the entire application. It handles the initial configuration of hyperparameters, such as the replay buffer `capacity` and the environment's `num_actions`. Crucially, it manages the specific include order required to prevent namespace collisions between the Arcade Learning Environment and LibTorch.

For details, see [Application Entrypoint (main.cpp)](#3.1).

**Sources:** [main.cpp:1-11]()

---

## [Trainer: Training Loop Orchestration](#3.2)

The `Trainer` class is the central engine of the repository. Defined in `Trainer.h` and implemented in `Trainer.cpp`, it holds the `ALEInterface` for Atari emulation and two instances of the `DQN` class: the online network for action selection and the target network for stable Q-value estimation.

**Key Responsibilities:**
*   **Observation Processing:** Converting raw pixel data from ALE into `torch::Tensor` format via `get_tensor_observation()`.
*   **Action Selection:** Implementing epsilon-greedy exploration using `epsilon_by_frame()`.
*   **Network Synchronization:** Periodically updating the target network weights using the `loadstatedict()` utility.

**Trainer Architecture Diagram**
```mermaid
graph LR
    subgraph "Trainer::train()"
        A["ale.act()"] --> B["get_tensor_observation()"]
        B --> C["buffer.push()"]
        C --> D["compute_td_loss()"]
        D --> E["dqn_optimizer.step()"]
    end
    
    subgraph "Trainer State"
        F["ALEInterface ale"]
        G["DQN network"]
        H["DQN target_network"]
        I["ExperienceReplay buffer"]
    end
```
For details, see [Trainer: Training Loop Orchestration](#3.2).

**Sources:** [Trainer.h:14-34](), [Trainer.cpp:1-128]()

---

## [Double DQN Optimization (compute_td_loss)](#3.3)

The optimization logic is encapsulated within the `compute_td_loss()` method of the `Trainer` class. This method implements the Double DQN algorithm to mitigate overestimation bias. It samples batches from the `ExperienceReplay` buffer and uses both the online and target networks to calculate the temporal difference (TD) error.

**Core Logic Flow:**
1.  **Sampling:** Retrieve a random batch of transitions from the buffer.
2.  **Selection:** The online `network` chooses the best action for the next state.
3.  **Evaluation:** The `target_network` evaluates the Q-value of that chosen action.
4.  **Backpropagation:** Compute Mean Squared Error (MSE) loss and update the online network parameters via the `dqn_optimizer`.

For details, see [Double DQN Optimization (compute_td_loss)](#3.3).

**Sources:** [Trainer.h:28-28](), [Trainer.cpp:8-25]()

---

## System Components Table

| Component | File(s) | Role |
| :--- | :--- | :--- |
| **Trainer** | `Trainer.h`, `Trainer.cpp` | Orchestrates training loop and loss computation. |
| **DQN** | `dqn.h` | Defines the Convolutional Neural Network architecture. |
| **ExperienceReplay** | `ExperienceReplay.h`, `.cpp` | Circular buffer for storing and sampling transitions. |
| **ALE Interface** | `ale_interface.hpp` | External dependency providing the Atari environment. |
| **Optimizer** | `Trainer.h` | `torch::optim::Adam` used for weight updates. |

**Sources:** [Trainer.h:16-19](), [dqn.h:10-15](), [ExperienceReplay.h:13-20]()

---

