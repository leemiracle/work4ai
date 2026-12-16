<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 2 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [trainer.py](trainer.py)
- [transformer.py](transformer.py)

</details>



The system implements a Proximal Policy Optimization (PPO) algorithm enhanced with **Transformer-XL (TrXL)** or **Gated Transformer-XL (GTrXL)** to serve as episodic memory. This architecture allows the agent to maintain a sliding window of past hidden states, enabling it to solve partially observable Markov decision processes (POMDPs) that require long-term temporal dependencies.

## System Overview

The architecture is composed of five primary components that interact in a synchronous training loop managed by the `PPOTrainer`.

1.  **Parallel Workers**: Multiple environment instances running in separate processes to gather diverse experience.
2.  **Actor-Critic Model**: A neural network featuring a visual/vector encoder, a Transformer memory module, and decoupled policy/value heads.
3.  **Experience Buffer**: A specialized storage system that handles tensor alignment for observations, rewards, and the sliding memory window.
4.  **Transformer Memory**: The core module providing temporal context via self-attention and episodic state reuse.
5.  **PPO Trainer**: The central orchestrator that manages the data-flow from sampling to gradient updates.

### Data Flow Diagram

The following diagram illustrates the interaction between code entities during a single training iteration.

```mermaid
graph TD
    subgraph "Data Collection Phase"
        Trainer["PPOTrainer (trainer.py)"] -- "step()" --> Workers["Worker (worker.py)"]
        Workers -- "obs, reward, done" --> Trainer
        Trainer -- "store" --> Buf["Buffer (buffer.py)"]
    end

    subgraph "Model Inference"
        Trainer -- "obs, memory" --> ACModel["ActorCriticModel (model.py)"]
        ACModel -- "transformer_forward" --> Tr["Transformer (transformer.py)"]
        Tr -- "hidden_state" --> ACModel
        ACModel -- "pi, value" --> Trainer
    end

    subgraph "Optimization Phase"
        Buf -- "mini_batch_generator()" --> Batch["Training Batch"]
        Batch -- "compute_loss" --> Trainer
        Trainer -- "backward/step" --> Opt["AdamW Optimizer"]
        Opt -- "update_weights" --> ACModel
    end
```
**Sources:** [trainer.py:107-125](), [model.py:71-112](), [worker.py:12-30](), [buffer.py:120-145]()

---

## Component Breakdown

### [Actor-Critic Model](#2.1)
The `ActorCriticModel` in `model.py` serves as the agent's brain. It processes raw observations (visual or vector) through an encoder before passing the features into the `Transformer` module. The architecture uses orthogonal initialization for all layers to ensure stable training dynamics.
*   **Visual Encoder**: 3 convolutional layers for pixel-based inputs.
*   **Heads**: Decoupled linear layers for the policy (Multi-discrete) and the value function.
*   **Integration**: Bridges the observation space to the Transformer's embedding dimension.

For details, see [Actor-Critic Model](#2.1).

**Sources:** [model.py:10-70](), [model.py:84-112]()

### [Transformer Memory Module](#2.2)
The `Transformer` class in `transformer.py` implements the episodic memory. Unlike standard Transformers, it utilizes a sliding window mechanism where the model attends to a fixed-length history of its own previous hidden states.
*   **GTrXL**: Optional gating mechanism (`GRUGate`) that replaces standard residual connections for improved stability in RL.
*   **Positional Encoding**: Supports both sinusoidal relative and learned positional encodings.

For details, see [Transformer Memory Module](#2.2).

**Sources:** [transformer.py:223-264](), [transformer.py:88-172]()

### [PPO Trainer](#2.3)
The `PPOTrainer` in `trainer.py` implements the training lifecycle. It coordinates the `Worker` processes to sample data, populates the `Buffer`, and executes the PPO optimization epochs. It also manages hyperparameter schedules for learning rate, entropy bonus (`beta`), and the PPO clip range.

For details, see [PPO Trainer](#2.3).

**Sources:** [trainer.py:101-155](), [trainer.py:228-285]()

### [Experience Buffer](#2.4)
The `Buffer` class in `buffer.py` is responsible for storing transitions and computing Generalized Advantage Estimation (GAE). A critical role of the buffer in this architecture is managing `memory_index` mapping, which ensures that during training, the Transformer can retrieve the correct temporal context for any given transition.

For details, see [Experience Buffer](#2.4).

**Sources:** [buffer.py:12-65](), [buffer.py:147-195]()

### [Parallel Workers](#2.5)
To accelerate data collection, `worker.py` implements a multiprocessing wrapper. Each `Worker` communicates with a `worker_process` via a `multiprocessing.Pipe`. This allows the trainer to step multiple environments in parallel, significantly reducing the bottleneck of environment simulation.

For details, see [Parallel Workers](#2.5).

**Sources:** [worker.py:32-68](), [trainer.py:62-74]()

---

## Architectural Mapping

This diagram maps high-level system responsibilities to specific classes and functions within the codebase.

```mermaid
classDiagram
    class PPOTrainer {
        +_sample_training_data()
        +_train_epochs()
        +run_training()
    }
    class ActorCriticModel {
        +forward(obs, memory, mask, indices)
        +get_grad_norm()
    }
    class Transformer {
        +forward(h, memory, mask, indices)
    }
    class Buffer {
        +calc_advantages(last_value, done)
        +prepare_batch_dict()
        +mini_batch_generator()
    }
    class Worker {
        +child.send(command)
        +child.recv()
    }

    PPOTrainer --> ActorCriticModel : Uses for inference
    PPOTrainer --> Buffer : Stores experiences
    PPOTrainer --> Worker : Manages n_workers
    ActorCriticModel --> Transformer : Processes memory
    Buffer ..> PPOTrainer : Provides mini-batches
```
**Sources:** [trainer.py:16-100](), [model.py:10-112](), [transformer.py:223-238](), [buffer.py:12-145](), [worker.py:12-30]()

---

