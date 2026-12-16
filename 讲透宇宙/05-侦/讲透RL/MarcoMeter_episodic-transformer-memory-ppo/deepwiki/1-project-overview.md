<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 1 Project Overview · fetched 2026-12-07 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



The `episodic-transformer-memory-ppo` repository provides a clean, PyTorch-based reference implementation of **Proximal Policy Optimization (PPO)** integrated with **Transformer-XL (TrXL)** and **Gated Transformer-XL (GTrXL)** to serve as episodic memory for reinforcement learning agents [README.md:1-3]().

The project is designed to solve partially observable tasks where an agent must rely on long-term temporal dependencies. It supports a variety of environments ranging from simple proof-of-concept grids to complex visual tasks like MemoryGym [README.md:10-21]().

### Key Design Goals

*   **Episodic Memory:** Utilizing a sliding window approach to provide agents with access to past observations and actions [README.md:7-9, 122-124]().
*   **Stability:** Implementing GTrXL with identity-map re-ordering and gating mechanisms to improve training stability in deep RL [README.md:130-140]().
*   **Performance:** Supporting parallel environment execution via multiprocessing to accelerate data collection [README.md:161-163]().
*   **Flexibility:** A YAML-based configuration system allows for easy tuning of both the PPO algorithm and the Transformer architecture [README.md:79-82, 97-142]().

### System Workflow

The system operates in a loop where a central trainer coordinates multiple parallel workers. Each worker runs an instance of the environment and uses the `ActorCriticModel` to generate actions based on current observations and the retrieved episodic memory.

**High-Level System Interaction**
```mermaid
graph TD
    subgraph TrainingLoop ["Training Loop (train.py)"]
        [PPOTrainer] -- "coordinates" --> [WorkerPool]
        [PPOTrainer] -- "updates" --> [ActorCriticModel]
        [PPOTrainer] -- "stores/retrieves" --> [Buffer]
    end

    subgraph EnvironmentExecution ["Environment Execution"]
        [WorkerPool] -- "step(action)" --> [Environments]
        [Environments] -- "obs, reward, done" --> [WorkerPool]
    end

    subgraph MemoryMechanism ["Memory Mechanism"]
        [ActorCriticModel] -- "attends to" --> [TransformerXL]
        [TransformerXL] -- "sliding window" --> [EpisodicMemory]
    end

    [Buffer] -- "mini-batches" --> [PPOTrainer]
```
**Sources:** [README.md:1-24](), [README.md:93-95]()

### Major Components

The codebase is structured into several functional blocks that handle environment interaction, neural network processing, and the PPO optimization logic.

| Component | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Model** | Encapsulates the CNN/Linear encoder and the Transformer-based policy/value heads. | `ActorCriticModel`, `Transformer` |
| **Trainer** | Manages the PPO update cycles, including loss calculation and gradient descent. | `PPOTrainer` |
| **Memory** | Implements the Transformer-XL architecture with optional GTrXL gating. | `TransformerBlock`, `GRUGate` |
| **Data Handling** | Stores transitions and prepares mini-batches with temporal alignment. | `Buffer` |
| **Execution** | Handles CLI entry points for training and visualizing agents. | `train.py`, `enjoy.py` |

**Code Entity Mapping: Inference and Training**
```mermaid
graph LR
    subgraph CLI ["CLI Entry Points"]
        [train.py]
        [enjoy.py]
    end

    subgraph Core ["Core Logic"]
        [train.py] --> [PPOTrainer]
        [enjoy.py] --> [ActorCriticModel]
        [PPOTrainer] --> [ActorCriticModel]
        [PPOTrainer] --> [Buffer]
        [PPOTrainer] --> [Worker]
    end

    subgraph Modules ["Neural Modules"]
        [ActorCriticModel] --> [Transformer]
        [Transformer] --> [TransformerBlock]
        [TransformerBlock] --> [GRUGate]
    end
```
**Sources:** [README.md:77-92](), [README.md:99-142]()

### Child Pages

For detailed information on specific aspects of the project, refer to the following pages:

*   **[Getting Started](#1.1)**: Instructions for setting up the Python environment, installing dependencies (PyTorch, Gym, etc.), and running your first training session using `train.py` [README.md:51-84]().
*   **[Pre-trained Models](#1.2)**: Details on the available pre-trained `.nn` files in the `models/` directory and how to use `enjoy.py` to observe their behavior [README.md:85-92]().

### License and Citation

This project is licensed under the MIT License [LICENSE:1-21](). If you use this work in your research, please cite it as follows:

```bibtex
@article{pleines2023trxlppo,
  title = {TransformerXL as Episodic Memory in Proximal Policy Optimization},
  author = {Pleines, Marco and Pallasch, Matthias and Zimmer, Frank and Preuss, Mike},
  journal= {Github Repository},
  year = {2023},
  url = {https://github.com/MarcoMeter/episodic-transformer-memory-ppo}
}
```
**Sources:** [README.md:25-35](), [LICENSE:1-21]()

---

