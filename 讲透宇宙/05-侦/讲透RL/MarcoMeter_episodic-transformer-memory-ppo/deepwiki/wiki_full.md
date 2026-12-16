# Page: Project Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [enjoy.py](enjoy.py)
- [requirements.txt](requirements.txt)
- [train.py](train.py)
- [yaml_parser.py](yaml_parser.py)

</details>



This page provides a step-by-step guide for setting up the environment, installing dependencies, and executing training or inference using the Episodic Transformer Memory PPO implementation.

## Installation

The project requires **Python 3.7** and **PyTorch 1.12.1**. It is recommended to use [Anaconda](https://www.anaconda.com/) for environment management [README.md:53-55]().

### 1. Create Environment
```bash
conda create -n transformer-ppo python=3.7 --yes
conda activate transformer-ppo
```
[README.md:56-59]()

### 2. Install PyTorch
Choose the installation command based on your hardware:

*   **CPU:**
    ```bash
    conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cpuonly -c pytorch
    ```
*   **CUDA (NVIDIA GPU):**
    ```bash
    conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.6 -c pytorch -c conda-forge
    ```
[README.md:61-69]()

### 3. Install Remaining Dependencies
Install the required packages via `pip`:
```bash
pip install -r requirements.txt
```
[README.md:71-75]()

The `requirements.txt` file includes essential libraries such as `gym`, `gym-minigrid`, `memory-gym`, and `ruamel.yaml` for configuration parsing [requirements.txt:1-11]().

---

## Configuration System

The repository uses a YAML-based configuration system to manage hyperparameters for the environment, the TransformerXL architecture, and the PPO trainer.

### YAML Loading Process
The `YamlParser` class in `yaml_parser.py` is responsible for loading these files into a nested dictionary [yaml_parser.py:3-9]().

### Configuration Structure
| Block | Key Examples | Purpose |
| :--- | :--- | :--- |
| **environment** | `type`, `name` | Specifies which environment wrapper to instantiate [README.md:218](). |
| **transformer** | `num_blocks`, `embed_dim`, `memory_length` | Defines the TrXL/GTrXL architecture and memory window [README.md:101-124](). |
| **ppo** | `gamma`, `n_workers`, `worker_steps` | PPO algorithm and parallelization settings [README.md:144-167](). |

**Sources:** [yaml_parser.py:3-34](), [README.md:99-210]()

---

## Training a Model

Training is initiated via `train.py`. This script orchestrates the setup of the device, the parsing of the configuration, and the initialization of the `PPOTrainer` [train.py:18-36]().

### Execution Command
```bash
python train.py --config configs/minigrid.yaml --run-id=my-trxl-training
```
[README.md:82]()

### CLI Arguments
*   `--config`: Path to the YAML file containing hyperparameters (Default: `./configs/poc_memory_env.yaml`) [train.py:14]().
*   `--run-id`: A unique string used for naming the saved model and Tensorboard logs (Default: `run`) [train.py:15]().
*   `--cpu`: Forces training on the CPU even if CUDA is available [train.py:16]().

### Training Data Flow
The `PPOTrainer` coordinates data collection from parallel workers and performs optimization epochs.

**Training Initialization Flow**
```mermaid
graph TD
    A["train.py (main)"] --> B["YamlParser.get_config()"]
    B --> C{"Device Selection"}
    C -->|GPU| D["torch.set_default_tensor_type('torch.cuda.FloatTensor')"]
    C -->|CPU| E["torch.set_default_tensor_type('torch.FloatTensor')"]
    D --> F["PPOTrainer.__init__"]
    E --> F
    F --> G["PPOTrainer.run_training()"]
    G --> H["trainer._sample_training_data()"]
    G --> I["trainer._train_epochs()"]
    I --> J["Save model to ./models/$run-id$.nn"]
```
**Sources:** [train.py:6-39](), [README.md:79]()

---

## Visualizing a Trained Agent

The `enjoy.py` script allows you to watch a trained agent interact with its environment. It loads a serialized model and uses a sliding memory window to provide context to the Transformer [enjoy.py:62-83]().

### Execution Command
```bash
python enjoy.py --model=models/mortar_mayhem_grid_trxl.nn
```
[README.md:90]()

### Key Logic: The Sliding Memory Window
Unlike standard RNNs, the TransformerXL requires a specific memory management strategy during inference. The `init_transformer_memory` function pre-allocates tensors for the episodic memory and creates a `memory_indices` tensor to manage the sliding window over `max_episode_steps` [enjoy.py:9-28]().

**Inference Loop Logic**
```mermaid
graph TD
    subgraph "Inference Loop (enjoy.py)"
    L1["env.reset()"] --> L2["init_transformer_memory()"]
    L2 --> L3["Prepare obs & in_memory context"]
    L3 --> L4["model.forward(obs, in_memory, mask, indices)"]
    L4 --> L5["Update memory[:, t] with new_memory"]
    L5 --> L6["Sample action from policy branches"]
    L6 --> L7["env.step(action)"]
    L7 --> L8{"done?"}
    L8 -- "No" --> L3
    L8 -- "Yes" --> L9["env.close()"]
    end
```
**Sources:** [enjoy.py:9-93]()

---

## Monitoring with Tensorboard

During training, the `PPOTrainer` logs metrics to the `summaries/` directory. Each run is organized by its `run-id` and a timestamp [README.md:224]().

### Launching Tensorboard
```bash
tensorboard --logdir=summaries
```
[README.md:226]()

### Key Metrics
*   **Environment**: Episode rewards and lengths.
*   **Losses**: Policy loss, value loss, and entropy.
*   **Training**: Learning rate, clip range, and beta (entropy coefficient) schedules.
*   **Gradients**: L2 norms of gradients per layer.

**Sources:** [README.md:222-226]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enjoy.py](enjoy.py)
- [models/minigrid.nn](models/minigrid.nn)
- [models/mortar_mayhem_grid_trxl.nn](models/mortar_mayhem_grid_trxl.nn)
- [models/mystery_path_grid.nn](models/mystery_path_grid.nn)

</details>



This page documents the pre-trained model files bundled within the `models/` directory. These files allow for immediate inference and visualization of agent behavior across different environment types without requiring a full training run.

## Overview of Bundled Models

The repository includes three `.nn` files, each representing a saved state of the `ActorCriticModel` [model.py:16-18]() after training on specific tasks. These models utilize the Gated Transformer-XL (GTrXL) architecture to solve partially observable tasks requiring episodic memory.

| Model File | Target Environment | Key Characteristics |
| :--- | :--- | :--- |
| `minigrid.nn` | `MiniGrid-MemoryS9-v0` | Egocentric vision, discrete actions, navigation with memory. |
| `mortar_mayhem_grid_trxl.nn` | `MortarMayhem-Grid-v0` | Sequence memorization and timed execution on a grid. |
| `mystery_path_grid.nn` | `MysteryPath-Grid-v0` | Path reconstruction and traversal under partial observability. |

Sources: [models/minigrid.nn:1-11](), [models/mortar_mayhem_grid_trxl.nn:1-11](), [models/mystery_path_grid.nn:1-11]()

## Model Production and Format

The models are produced by the `PPOTrainer` [trainer.py:11-13]() and saved using Python's `pickle` module. Each `.nn` file is a serialized tuple containing:
1.  **State Dict**: The `OrderedDict` of the model's weights (tensors).
2.  **Config**: The YAML-derived configuration dictionary used during training, ensuring that the architecture can be perfectly reconstructed during inference.

### Data Flow: From Training to .nn File

The following diagram illustrates how the `PPOTrainer` exports the trained weights and architecture metadata.

**Model Serialization Process**
```mermaid
graph TD
    subgraph "Training Phase (trainer.py)"
        A["PPOTrainer"] --> B["ActorCriticModel (model.py)"]
        A --> C["Config (YAML)"]
        B -- "model.state_dict()" --> D["Weights Tensor Map"]
    end

    subgraph "Storage (models/)"
        D --> E["pickle.dump((state_dict, config))"]
        C --> E
        E --> F[".nn File"]
    end

    subgraph "Inference Phase (enjoy.py)"
        F --> G["pickle.load()"]
        G --> H["ActorCriticModel.load_state_dict()"]
    end
```
Sources: [enjoy.py:48-55](), [model.py:16-18]()

## Loading and Inference with enjoy.py

The `enjoy.py` script serves as the primary inference engine. It reconstructs the model architecture from the bundled configuration and initializes the necessary episodic memory tensors.

### Memory Initialization
Because the models rely on GTrXL, they require a persistent memory buffer during inference. The function `init_transformer_memory` [enjoy.py:9-19]() prepares three critical components:
*   **Memory Tensor**: A zero-initialized tensor of shape `(1, max_episode_steps, num_blocks, embed_dim)` [enjoy.py:23]().
*   **Memory Mask**: A causal lower-triangular mask ensuring the attention mechanism only attends to past states [enjoy.py:21]().
*   **Memory Indices**: A sliding window of indices used to retrieve the correct temporal context for the transformer [enjoy.py:25-27]().

### Inference Loop Logic
The inference loop manages the interaction between the environment and the model's memory-augmented forward pass.

**Inference Execution Flow**
```mermaid
sequenceDiagram
    participant E as Environment
    participant J as enjoy.py
    participant M as ActorCriticModel
    
    J->>J: pickle.load(model_path)
    J->>M: load_state_dict(state_dict)
    J->>J: init_transformer_memory()
    
    loop Episode
        J->>E: obs = env.reset()
        J->>J: Retrieve in_memory using memory_indices[t]
        J->>M: forward(obs, in_memory, mask, indices)
        M-->>J: policy, value, new_memory
        J->>J: Update memory[t] = new_memory
        J->>E: step(action)
        E-->>J: obs, reward, done
    end
```
Sources: [enjoy.py:62-85](), [model.py:97-108]()

## Technical Implementation Details

### Model Reconstruction
The model is instantiated by passing the `config` loaded from the `.nn` file directly into the `ActorCriticModel` constructor [enjoy.py:54](). This ensures the CNN encoder layers, hidden layer sizes, and transformer hyperparameters (e.g., `num_blocks`, `embed_dim`) match the saved weights [model.py:16-52]().

### Action Sampling
The `policy` returned by the model is a list of categorical distributions (for multi-discrete action spaces). In `enjoy.py`, the script iterates through these branches to sample discrete actions for the environment [enjoy.py:79-81]().

### Execution Command
To run the pre-trained MiniGrid model:
```bash
python enjoy.py --model ./models/minigrid.nn
```
Sources: [enjoy.py:32-41]()

## Key Entities and Relationships

| Entity | Code Reference | Role in Pre-trained Models |
| :--- | :--- | :--- |
| `state_dict` | `torch.nn.Module.state_dict` | Contains the learned weights for the CNN and GTrXL blocks. |
| `config` | `YamlParser` / `dict` | Defines `memory_length`, `embed_dim`, and `num_blocks` for reconstruction. |
| `in_memory` | [enjoy.py:69]() | The temporal context slice passed to the model at step `t`. |
| `new_memory` | [enjoy.py:76-77]() | The updated hidden state generated by the GTrXL to be stored for future steps. |

Sources: [enjoy.py:48-77](), [model.py:16-52]()

---

# Page: Core Architecture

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

# Page: Actor-Critic Model

# Actor-Critic Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [transformer.py](transformer.py)

</details>



The `ActorCriticModel` is the central neural network architecture of the repository. It is designed to process both visual and vector-based observations, integrate episodic memory via a Transformer, and produce decoupled policy and value outputs for Proximal Policy Optimization (PPO).

## Architecture Overview

The model follows a modular design where raw observations are first encoded into a latent space, processed through a Transformer-based memory module, and finally branched into separate policy (actor) and value (critic) heads.

### Model Data Flow
The following diagram illustrates the transformation of data from environment observations to the final PPO outputs.

**Data Flow: Observation to Action/Value**
```mermaid
graph TD
    subgraph "Encoder Space"
    OBS["obs (Tensor)"] --> CNN["conv1, conv2, conv3 (CNN)"]
    CNN --> FLAT["Flatten (reshape)"]
    OBS --> VEC["Vector Input"]
    FLAT --> LIN["lin_hidden (Linear)"]
    VEC --> LIN
    end

    subgraph "Memory Space"
    LIN --> TRANS["Transformer (transformer.py)"]
    MEM["memory (Tensor)"] --> TRANS
    MASK["memory_mask"] --> TRANS
    IND["memory_indices"] --> TRANS
    TRANS --> H_OUT["h (Latent State)"]
    end

    subgraph "Head Space"
    H_OUT --> L_POL["lin_policy (Linear)"]
    H_OUT --> L_VAL["lin_value (Linear)"]
    L_POL --> BRANCHES["policy_branches (ModuleList)"]
    L_VAL --> VAL_HEAD["value (Linear)"]
    BRANCHES --> PI["pi (Categorical)"]
    VAL_HEAD --> V_OUT["value (Tensor)"]
    end
```
**Sources:** [model.py:10-112](), [model.py:85-112]()

---

## Component Details

### 1. Visual CNN Encoder
When the environment provides visual observations (rank > 1), the model utilizes a three-layer Convolutional Neural Network (CNN) to extract spatial features.

*   **Layer 1:** 32 filters, 8x8 kernel, stride 4 [model.py:30]().
*   **Layer 2:** 64 filters, 4x4 kernel, stride 2 [model.py:31]().
*   **Layer 3:** 64 filters, 3x3 kernel, stride 1 [model.py:32]().

The output size of these layers is automatically calculated using `get_conv_output()` by passing a dummy tensor through the network [model.py:114-126](). The resulting feature map is flattened and passed to a linear hidden layer [model.py:94-97]().

### 2. Transformer Integration
The latent representation is passed into the `Transformer` class defined in `transformer.py`. This module handles the integration of episodic memory, allowing the agent to attend to previous states within a sliding window.

*   **Input Embedding:** The output of `lin_hidden` matches the `embed_dim` required by the Transformer [model.py:44]().
*   **Contextual Inputs:** The forward pass requires the current observation, the existing `memory` tensor, a `memory_mask` for causal/padding attention, and `memory_indices` for positional encoding [model.py:71-83](), [model.py:100]().

### 3. Decoupled Policy and Value Heads
To improve training stability, the model decouples the policy and value functions after the Transformer block. Each head has its own linear layer (`lin_policy` and `lin_value`) before reaching the final output layers [model.py:50-57]().

*   **Value Head:** A single linear layer mapping to a scalar value [model.py:68]().
*   **Policy Head:** Implemented as a `nn.ModuleList` of `policy_branches`. This supports **multi-discrete action spaces**, where each branch produces logits for a specific action dimension [model.py:60-65]().

---

## Weight Initialization and Optimization

The model employs specific orthogonal initialization schemes to ensure stable gradient flow during the early stages of training:

| Layer Type | Initialization Gain | Code Reference |
| :--- | :--- | :--- |
| CNN Layers | $\sqrt{2}$ (ReLU) | [model.py:33-35]() |
| Linear Hidden | $\sqrt{2}$ (ReLU) | [model.py:45]() |
| Policy Branches | $0.01$ (Exploration) | [model.py:64]() |
| Value Head | $1.0$ | [model.py:69]() |

### Gradient Monitoring
The `get_grad_norm()` function allows the trainer to track the health of the network by calculating the Frobenius norm of gradients for specific sub-modules, including the encoder, transformer blocks, and individual policy branches [model.py:128-151]().

---

## Implementation Reference

**Class Association: Code Entities to Logic**
```mermaid
classDiagram
    class ActorCriticModel {
        +conv1, conv2, conv3
        +lin_hidden
        +transformer: Transformer
        +policy_branches: ModuleList
        +value: Linear
        +forward(obs, memory, mask, indices)
        +get_grad_norm()
    }
    class Transformer {
        +transformer_blocks: ModuleList
        +forward(h, memory, mask, indices)
    }
    class MultiHeadAttention {
        +values, keys, queries
        +forward(v, k, q, mask)
    }
    
    ActorCriticModel --|> Transformer : "uses"
    Transformer --|> TransformerBlock : "contains N"
    TransformerBlock --|> MultiHeadAttention : "contains"
```
**Sources:** [model.py:10-11]() , [transformer.py:8-11](), [transformer.py:88-89]()

### Key Methods

| Method | Purpose |
| :--- | :--- |
| `__init__` | Initializes the CNN or vector encoder, Transformer, and decoupled heads based on the `config` and `observation_space` [model.py:11-70](). |
| `forward` | Orchestrates the flow: Encoding -> Transformer/Memory -> Decoupling -> Heads. Returns a list of `Categorical` distributions and the state value [model.py:71-112](). |
| `get_conv_output` | Utility to dynamically determine the flattening size for visual inputs [model.py:114-126](). |
| `_calc_grad_norm` | Internal helper to compute the norm of gradients for a list of modules [model.py:153-166](). |

**Sources:** [model.py:1-166](), [transformer.py:1-173]()

---

# Page: Transformer Memory Module

# Transformer Memory Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/trxl_architecture.png](docs/assets/trxl_architecture.png)
- [transformer.py](transformer.py)

</details>



The **Transformer Memory Module** is the core sequential processing component of the architecture, responsible for maintaining and querying episodic history. Unlike standard Transformers that process fixed-length sequences, this module utilizes a sliding episodic memory window and a gated architecture (GTrXL) to stabilize reinforcement learning training.

The module is primarily implemented in `transformer.py` and integrated into the agent's policy via the `ActorCriticModel` in `model.py`.

## Architectural Overview

The memory module transforms a sequence of latent observations into a context-aware representation. It consists of an embedding layer, a stack of gated transformer blocks, and a specialized positional encoding scheme.

### High-Level Data Flow

The following diagram illustrates how the `Transformer` class [transformer.py:207-220]() processes observations and memory:

```mermaid
graph TD
    subgraph "Input Space"
        Obs["h (Latent Observation)"]
        Mem["Memory (Episodic History)"]
    end

    subgraph "transformer.py: Transformer Class"
        PE["Positional Encoding"]
        Blocks["TransformerBlock Stack (N blocks)"]
        Gate["GTrXL Gating Logic"]
    end

    Obs --> PE
    Mem --> PE
    PE --> Blocks
    Blocks --> Gate
    Gate --> Out["Context-Aware Embedding"]

    Sources["[transformer.py:255-298](), [model.py:108-118]()"]
```

### Core Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Multi-Head Attention** | `MultiHeadAttention` | Computes scaled dot-product attention across the memory window [transformer.py:8-86](). |
| **Transformer Block** | `TransformerBlock` | Orchestrates attention, layer normalization, and feed-forward projections [transformer.py:88-172](). |
| **Gating Mechanism** | `GRUGate` | Replaces standard residual connections with a GRU-style gate for improved stability [transformer.py:189-205](). |
| **Positional Encoding** | `SinusoidalPosition` | Injects temporal information using relative or learned encodings [transformer.py:174-187](). |

---

## Sliding Episodic Memory Window

The module maintains a "sliding window" of past hidden states, defined by the `memory_length` parameter in the configuration [transformer.py:214-215](). During training, the `Buffer` class prepares these sequences, while during inference (`enjoy.py`), a rolling tensor stores the history.

*   **Memory Retrieval:** The system retrieves the last $L$ states (where $L$ is memory length) to serve as Keys and Values for the attention mechanism.
*   **Causal Masking:** A `memory_mask` is applied to ensure the agent only attends to past states and the current observation, preventing information leakage from the future [transformer.py:284-288]().

**Sources:** [transformer.py:269-278](), [buffer.py:108-125]()

---

## GTrXL Gating Logic

The implementation follows the **Gated Transformer-XL (GTrXL)** architecture. Instead of the standard `x + Sublayer(x)` residual connection, it uses a `GRUGate` to combine the input with the sublayer output. This allows the model to perform an identity map at initialization, significantly easing the training of deep RL agents.

*   **Gate 1:** Applied after the Multi-Head Attention layer [transformer.py:140-143]().
*   **Gate 2:** Applied after the Feed-Forward projection [transformer.py:161-164]().

For a detailed breakdown of the gate equations and the `gtrxl_bias` initialization, see **[GTrXL Gating Mechanism](#2.2.1)**.

**Sources:** [transformer.py:102-106](), [transformer.py:189-205]()

---

## Positional Encodings

To understand the temporal order of episodic events, the module supports two types of positional encodings:
1.  **Sinusoidal Relative Encodings:** Uses sine and cosine functions of different frequencies [transformer.py:174-187]().
2.  **Learned Encodings:** A set of trainable parameters added to the embeddings based on their index in the memory window.

The choice of encoding and the construction of the temporal indices are managed during the forward pass. For details on how indices are mapped to the memory window, see **[Positional Encoding and Memory Indexing](#2.2.2)**.

**Sources:** [transformer.py:216-228](), [transformer.py:263-267]()

---

## Child Pages

- **[GTrXL Gating Mechanism](#2.2.1)**: Detailed explanation of the `GRUGate` implementation, reset/update gates, and identity-map initialization.
- **[Positional Encoding and Memory Indexing](#2.2.2)**: Covers `SinusoidalPosition`, memory window construction, and the causal `memory_mask`.

---

# Page: GTrXL Gating Mechanism

# GTrXL Gating Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [transformer.py](transformer.py)

</details>



The Gated Transformer-XL (GTrXL) gating mechanism is a modification to the standard Transformer architecture designed to stabilize training and improve the flow of information in reinforcement learning tasks. Instead of standard residual skip connections, GTrXL employs a Gated Recurrent Unit (GRU) inspired gating mechanism to combine sub-layer outputs with their inputs. This allows the model to initially behave as an identity map, significantly easing the optimization process in deep RL architectures.

### GRUGate Implementation

The core of the gating mechanism is the `GRUGate` class. It implements a simplified version of the GRU cell tailored for high-dimensional feature blending within the `TransformerBlock`.

#### Data Flow and Logic
The `GRUGate` takes two inputs: the original input $x$ and the processed signal $y$ (e.g., the output of the attention layer or the feed-forward network). It computes three internal components:
1.  **Reset Gate ($r$):** Determines how much of the previous state to forget.
2.  **Update Gate ($z$):** Determines the balance between the old state and the new candidate.
3.  **Candidate State ($\hat{h}$):** The proposed new information, modulated by the reset gate.

The final output is a convex combination of the input and the candidate state, governed by the update gate.

#### Code Reference
- **Class Definition:** `GRUGate` is defined in [transformer.py:214-225]().
- **Forward Pass:** The gating logic is implemented in [transformer.py:237-259]().
- **Initialization:** Linear layers for gates are initialized in [transformer.py:227-235]().

### Identity-Map Initialization via gtrxl_bias

A critical feature of GTrXL is its ability to start training as an identity function. This is achieved through the `gtrxl_bias` parameter. By applying a negative bias to the update gate during initialization, the gate is pushed towards zero (via the sigmoid function).

In the `GRUGate` implementation, this is handled by:
1.  Initializing the `gate_z` (update gate) bias with the value provided in the configuration [transformer.py:233-234]().
2.  When `gtrxl_bias` is a high positive value (e.g., 2.0), the sigmoid output for the update gate $z$ starts near 1 (or 0 depending on implementation specifics), effectively making the output $h = (1-z) \cdot x + z \cdot \hat{h}$ favor the input $x$ [transformer.py:258-259]().

Sources: [transformer.py:214-259](), [transformer.py:102-105]()

### Integration in TransformerBlock

The `TransformerBlock` replaces standard residual connections (`out = x + y`) with two separate `GRUGate` instances if `gtrxl` is enabled in the configuration.

| Component | Standard Transformer | GTrXL Variant |
| :--- | :--- | :--- |
| **Connection 1** | `attention + query` | `gate1(query, attention)` |
| **Connection 2** | `forward + h` | `gate2(h, forward)` |

#### Gating Pipeline
The following diagram illustrates how the `GRUGate` entities integrate into the `TransformerBlock` data flow.

**TransformerBlock Internal Gating Flow**
```mermaid
graph TD
    subgraph "TransformerBlock::forward"
        Input["query (N, L, D)"] --> Gate1["gate1 (GRUGate)"]
        Input --> MHA["MultiHeadAttention"]
        MHA --> Gate1
        
        Gate1 --> Gate2["gate2 (GRUGate)"]
        Gate1 --> FFN["fc (Feed Forward)"]
        FFN --> Gate2
        
        Gate2 --> Output["Output (N, L, D)"]
    end

    subgraph "GRUGate Logic"
        direction LR
        X["Input x"] --> R["Reset Gate"]
        X --> Z["Update Gate"]
        Y["Signal y"] --> R
        Y --> Z
        R --> Candidate["Candidate State"]
        Z --> Blend["Linear Interpolation"]
    end
```
Sources: [transformer.py:88-172](), [transformer.py:214-259]()

### Detailed GRU Logic Mapping

The implementation in `transformer.py` maps mathematical GRU operations to specific code entities.

| Mathematical Operation | Code Entity | File Location |
| :--- | :--- | :--- |
| $r = \sigma(W_r y + U_r x)$ | `r = torch.sigmoid(self.gate_r(y) + self.w_r(x))` | [transformer.py:250]() |
| $z = \sigma(W_z y + U_z x - b_{bias})$ | `z = torch.sigmoid(self.gate_z(y) + self.w_z(x))` | [transformer.py:251]() |
| $\hat{h} = \tanh(W_{\hat{h}} y + U_{\hat{h}} (r \odot x))$ | `h_hat = torch.tanh(self.gate_h(y) + self.w_h(r * x))` | [transformer.py:254]() |
| $h = (1-z) \odot x + z \odot \hat{h}$ | `h = (1 - z) * x + z * h_hat` | [transformer.py:258]() |

**Code Entity Interaction Map**
```mermaid
graph LR
    subgraph "transformer.py"
        TB["TransformerBlock"] -- "initializes" --> G1["gate1: GRUGate"]
        TB -- "initializes" --> G2["gate2: GRUGate"]
        
        G1 -- "calls" --> L1["gate_r: nn.Linear"]
        G1 -- "calls" --> L2["gate_z: nn.Linear"]
        G1 -- "calls" --> L3["gate_h: nn.Linear"]
        
        TB -- "executes" --> MHA["MultiHeadAttention::forward"]
        TB -- "executes" --> FC["nn.Sequential (fc)"]
    end
    
    MHA_Out["attention output"] -.-> G1
    Query_In["query input"] -.-> G1
    G1_Out["h (intermediate)"] -.-> FC
    FC_Out["forward (FFN output)"] -.-> G2
```
Sources: [transformer.py:104-105](), [transformer.py:142](), [transformer.py:163](), [transformer.py:221-235]()

---

# Page: Positional Encoding and Memory Indexing

# Positional Encoding and Memory Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buffer.py](buffer.py)
- [enjoy.py](enjoy.py)
- [transformer.py](transformer.py)

</details>



This page details how the Episodic Transformer provides temporal context to its attention mechanism and how it manages the sliding window of past experiences (memories) during both training and inference.

## Positional Encoding

To allow the Transformer to distinguish between different time steps within its memory window, the system supports two types of positional encodings: Sinusoidal (relative) and Learned (absolute).

### Sinusoidal Position
The `SinusoidalPosition` class implements relative positional encoding. It generates a fixed pattern of sine and cosine waves at different frequencies, which are added to the input embeddings. This allows the model to attend to tokens based on their relative distance.

- **Implementation**: It pre-calculates inverse frequencies and registers them as a buffer [transformer.py:174-180]().
- **Forward Pass**: It generates a grid of positions and computes the sin/cos components, which are then added to the input tensor `x` [transformer.py:182-192]().

### Learned Positional Embeddings
Alternatively, the `Transformer` class can use learned embeddings via `nn.Embedding`. This treats each position in the memory window as a unique index that the model learns to represent during training [transformer.py:214-216]().

### Entity Mapping: Positional Logic
The following diagram maps the mathematical concept of positional encoding to the specific classes and logic in the codebase.

**Positional Encoding Data Flow**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Relative Temporal Context"]
        B["Absolute Temporal Context"]
    end

    subgraph "Code Entity Space (transformer.py)"
        C["SinusoidalPosition Class"]
        D["nn.Embedding (learned)"]
        E["Transformer.forward()"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E -- "Add to" --> F["Input Embeddings"]
```
Sources: [transformer.py:174-192](), [transformer.py:214-216](), [transformer.py:255-263]()

---

## Memory Indexing and Sliding Window

The Transformer maintains an "episodic memory" that grows with the episode length. However, the attention mechanism only looks at a fixed-size window defined by `memory_length`.

### Sliding Window Construction
The `memory_indices` tensor is responsible for selecting the correct slice of the past for any given time step $t$.

1.  **Initial Repetitions**: For the first few steps (where $t < \text{memory\_length}$), the window is padded or repeated to maintain a consistent shape [enjoy.py:25-27]().
2.  **Sliding Logic**: As $t$ increases, the window shifts. The `memory_indices` are pre-calculated to provide a range from $[t - \text{memory\_length} + 1, t]$ [enjoy.py:26]().
3.  **Buffer Storage**: During training, these indices are stored in the `Buffer` to allow for efficient mini-batch sampling [buffer.py:47]().

### Memory Masking
To prevent the model from "looking into the future" during training (causality) and to handle the padding of the sliding window, a `memory_mask` is used.

- **Causal Mask**: A lower-triangular mask created using `torch.tril` with a diagonal offset of -1 [enjoy.py:21]().
- **Attention Integration**: In `MultiHeadAttention`, this mask is used to fill future or invalid indices with a very low value (`-1e20`), effectively zeroing out the attention weights after the softmax [transformer.py:65-66]().

### Data Flow: Memory Retrieval
This diagram illustrates how indices and masks are used to retrieve context from the episodic memory during inference.

**Memory Retrieval Mechanism**
```mermaid
graph LR
    subgraph "Inference Loop (enjoy.py)"
        T["Time step t"]
        MI["memory_indices[t]"]
        MM["memory_mask[t]"]
    end

    subgraph "Storage (Buffer / Memory Tensor)"
        MEM["Episodic Memory Tensor"]
    end

    subgraph "Model Forward (transformer.py)"
        ATT["MultiHeadAttention"]
    end

    T --> MI
    T --> MM
    MI -- "Slice" --> MEM
    MEM -- "in_memory" --> ATT
    MM -- "mask" --> ATT
```
Sources: [enjoy.py:21-28](), [enjoy.py:69-71](), [transformer.py:31-44](), [buffer.py:42-47]()

---

## Technical Summary Table

| Component | Logic Reference | Primary Purpose |
| :--- | :--- | :--- |
| **SinusoidalPosition** | [transformer.py:174]() | Provides relative temporal distance information. |
| **memory_indices** | [enjoy.py:26](), [buffer.py:47]() | Pre-calculated indices for the sliding window slice. |
| **memory_mask** | [enjoy.py:21](), [buffer.py:43]() | Causal lower-triangular mask to ensure temporal consistency. |
| **memory_length** | [buffer.py:25]() | Configurable hyperparameter defining the Transformer's context window. |
| **init_transformer_memory** | [enjoy.py:9]() | Helper function to pre-allocate memory and indexing tensors. |

Sources: [transformer.py:174-192](), [enjoy.py:9-28](), [buffer.py:25-47]()

---

# Page: PPO Trainer

# PPO Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer.py](trainer.py)
- [utils.py](utils.py)

</details>



The `PPOTrainer` class, defined in `trainer.py`, manages the complete reinforcement learning lifecycle. It orchestrates parallel data collection, manages the episodic memory buffer, computes Proximal Policy Optimization (PPO) losses, and updates the Actor-Critic model.

## Training Lifecycle Overview

The training process is governed by the `run_training` method [trainer.py:101-140](), which executes a fixed number of updates. Each update consists of hyperparameter decay, data sampling, and multiple optimization epochs.

### 1. Initialization
During `__init__`, the trainer sets up the following components:
*   **Environment Workers**: Initializes `n_workers` using the `Worker` class [trainer.py:63]().
*   **Model & Optimizer**: Instantiates the `ActorCriticModel` and the `AdamW` optimizer [trainer.py:57-59]().
*   **Experience Buffer**: A `Buffer` object is created to store transitions, rewards, and transformer memory states [trainer.py:53]().
*   **Memory Indexing**: Pre-calculates `memory_indices` and `memory_mask` to handle the sliding window mechanism for the Transformer memory [trainer.py:78-99]().

### 2. Data Sampling (`_sample_training_data`)
The trainer collects transitions from parallel environments. In each step:
1.  **Memory Retrieval**: It selects the relevant memory window for each worker using `batched_index_select` [trainer.py:169-170]().
2.  **Inference**: The model performs a forward pass to produce action distributions and value estimates [trainer.py:173]().
3.  **Environment Step**: Workers execute actions and return new observations and rewards [trainer.py:180-184]().
4.  **Storage**: Transitions are stored in the `Buffer` [trainer.py:195-204]().

### 3. Optimization (`_train_epochs` & `_train_mini_batch`)
After sampling, the trainer updates the model over several epochs:
1.  **GAE Calculation**: The buffer computes Generalized Advantage Estimation (GAE) [trainer.py:117]().
2.  **Mini-batch Generation**: Data is shuffled and split into mini-batches [trainer.py:255]().
3.  **Loss Computation**: For each mini-batch, the trainer calculates the clipped policy loss, value loss, and entropy bonus [trainer.py:284-301]().
4.  **Gradient Step**: Gradients are clipped to `max_grad_norm` before the optimizer step [trainer.py:307-308]().

## System Entity Map: Trainer Components

The following diagram maps the high-level PPO concepts to the specific classes and methods in the codebase.

Title: Trainer Entity Mapping
```mermaid
graph TD
    subgraph "Training Loop (PPOTrainer.run_training)"
        A["PPOTrainer"] -- "manages" --> B["Worker (worker.py)"]
        A -- "manages" --> C["Buffer (buffer.py)"]
        A -- "updates" --> D["ActorCriticModel (model.py)"]
    end

    subgraph "Data Flow"
        B -- "Step Results" --> E["_sample_training_data()"]
        E -- "Store" --> C
        C -- "Mini-batches" --> F["_train_mini_batch()"]
        F -- "Gradients" --> D
    end

    subgraph "Optimization"
        D -- "Logits/Values" --> G["PPO Loss Logic"]
        G -- "AdamW" --> H["optimizer (trainer.py)"]
    end
```
Sources: [trainer.py:16-100](), [trainer.py:101-140](), [trainer.py:155-218](), [trainer.py:270-316]()

## PPO Loss Computation

The core of the update logic resides in `_train_mini_batch` [trainer.py:270-316](). The total loss is a weighted sum of three components:

| Loss Component | Implementation Logic | Purpose |
| :--- | :--- | :--- |
| **Clipped Policy Loss** | `torch.min(surrogate1, surrogate2)` [trainer.py:287-289]() | Prevents large, destabilizing policy updates by clipping the probability ratio. |
| **Value Function Loss** | `0.5 * (sampled_return - value)**2` [trainer.py:294-297]() | Minimizes the error between predicted state values and actual returns (MSE). |
| **Entropy Bonus** | `torch.mean(entropy)` [trainer.py:291]() | Encourages exploration by penalizing overly deterministic policies. |

The final objective is:
`Loss = Policy_Loss + (Value_Loss * value_loss_coefficient) - (Entropy * beta)` [trainer.py:301]()

Sources: [trainer.py:284-301]()

## Memory Windowing and Data Flow

The `PPOTrainer` maintains a global `memory` tensor [trainer.py:76]() that stores the hidden states produced by the Transformer for every step of the current episodes across all workers.

Title: Memory Data Flow during Sampling
```mermaid
graph LR
    subgraph "PPOTrainer Storage"
        MEM["self.memory (Tensor)"]
        IDX["self.memory_indices"]
    end

    subgraph "Step Logic (_sample_training_data)"
        SELECT["batched_index_select()"]
        MODEL["ActorCriticModel.forward()"]
    end

    IDX -- "Provides Indices" --> SELECT
    MEM -- "Full Episode Memory" --> SELECT
    SELECT -- "Windowed Context" --> MODEL
    MODEL -- "New Hidden State" --> MEM
```
Sources: [trainer.py:76-99](), [trainer.py:169-178](), [utils.py:52-75]()

## Logging and Monitoring

The trainer uses `torch.utils.tensorboard.SummaryWriter` [trainer.py:41]() to log metrics to the `summaries/` directory.

*   **Training Summaries**: Logged via `_write_training_summary` [trainer.py:318-348](). Includes mean rewards, episode lengths, and the various loss components.
*   **Gradient Summaries**: Logged via `_write_gradient_summary` [trainer.py:350-362](). This records the gradient norms and means for different modules (e.g., policy head, value head, transformer blocks) to monitor for vanishing or exploding gradients.
*   **Model Saving**: The trainer pickles the model's `state_dict` along with the configuration to a `.nn` file upon completion [trainer.py:144-153]().

Sources: [trainer.py:318-362](), [trainer.py:144-153]()

---

# Page: Experience Buffer

# Experience Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buffer.py](buffer.py)

</details>



The `Buffer` class, defined in `buffer.py`, is responsible for storing transition data collected from parallel environments and preparing it for the PPO optimization step. Unlike standard reinforcement learning buffers, this implementation is specialized for **Episodic Transformer Memory**, managing high-dimensional memory tensors and temporal indices required for the GTrXL architecture.

## Buffer Storage Layout

The buffer initializes several tensors to store agent experiences across `n_workers` and `worker_steps`. The storage is organized to support multi-discrete action spaces and episodic memory retrieval.

| Data Entity | Type | Shape | Description |
| :--- | :--- | :--- | :--- |
| `rewards` | `np.float32` | `(n_workers, worker_steps)` | Scalar rewards from the environment. |
| `actions` | `torch.long` | `(n_workers, worker_steps, action_shape)` | Multi-discrete actions taken by the agent. |
| `dones` | `np.bool` | `(n_workers, worker_steps)` | Termination flags for GAE masking. |
| `obs` | `torch.float` | `(n_workers, worker_steps, *obs_shape)` | Visual or vector observations. |
| `values` | `torch.float` | `(n_workers, worker_steps)` | Value function estimates from the critic. |
| `memories` | `list` / `torch.tensor` | `(N, max_episode_length, blocks, embed)` | Full episodic memory sequences. |
| `memory_mask` | `torch.bool` | `(n_workers, worker_steps, memory_length)` | Causal mask for transformer attention. |
| `memory_index` | `torch.long` | `(n_workers, worker_steps)` | Pointer to the specific episode in `memories`. |
| `memory_indices` | `torch.long` | `(n_workers, worker_steps, memory_length)` | Sliding window indices for memory retrieval. |

Sources: [buffer.py:8-47]()

## Memory Indexing Logic

The buffer manages memory by storing full episodes in a list `self.memories` [buffer.py:41](). To avoid massive memory overhead during training, it uses `memory_index` to map a specific transition back to its parent episode.

### Code-to-Entity Mapping: Memory Retrieval
The following diagram illustrates how the `Buffer` class associates flat training samples with their corresponding episodic memory context.

```mermaid
graph TD
    subgraph "Code Entities (buffer.py)"
        S_FLAT["self.samples_flat"]
        M_LIST["self.memories (Tensor)"]
        M_IDX["memory_index"]
        M_IDXS["memory_indices"]
    end

    subgraph "Data Flow"
        BATCH_GEN["mini_batch_generator()"]
        RETRIEVE["memories[value[mini_batch_indices]]"]
    end

    S_FLAT -->|Contains| M_IDX
    M_IDX -->|Used by| BATCH_GEN
    BATCH_GEN -->|Index into| M_LIST
    M_LIST -->|Produces| RETRIEVE
    M_IDXS -->|Slices| RETRIEVE
```
Sources: [buffer.py:41-47](), [buffer.py:87-93]()

## Generalized Advantage Estimation (GAE)

The `calc_advantages` function implements GAE to compute the training targets for the policy and value heads. It operates in reverse temporal order to recursively calculate the advantage for each step.

1.  **Masking**: Terminal states (`dones`) are used to zero out future value expectations [buffer.py:105-109]().
2.  **Delta Calculation**: The TD error is calculated as $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ [buffer.py:110]().
3.  **Advantage Update**: The advantage is updated using the GAE $(\gamma \lambda)$ formula: $A_t = \delta_t + (\gamma \lambda) A_{t+1}$ [buffer.py:111]().

Sources: [buffer.py:95-113]()

## Batch Processing and Flattening

Before training begins, `prepare_batch_dict` flattens the worker-step dimensions into a single batch dimension.

*   **Flattening**: Tensors of shape `(n_workers, worker_steps, ...)` are reshaped to `(n_workers * worker_steps, ...)` [buffer.py:68-70]().
*   **Memory Stacking**: The list of episodic memories is stacked into a single tensor of shape `(num_episodes, max_episode_length, num_blocks, embed_dim)` [buffer.py:65]().

### Data Flow: Buffer to Trainer
This diagram shows the transition from the multi-worker storage layout to the flattened mini-batches consumed by `PPOTrainer`.

```mermaid
graph LR
    subgraph "Storage (Buffer.__init__)"
        RAW_OBS["obs (W, S, C, H, W)"]
        RAW_MEM["memories (List)"]
    end

    subgraph "Transformation (prepare_batch_dict)"
        FLAT_OBS["samples_flat['obs'] (W*S, C, H, W)"]
        STACK_MEM["self.memories (N, L, B, E)"]
    end

    subgraph "Output (mini_batch_generator)"
        MB_DICT["mini_batch (Dict)"]
    end

    RAW_OBS --> FLAT_OBS
    RAW_MEM --> STACK_MEM
    FLAT_OBS --> MB_DICT
    STACK_MEM --> MB_DICT
```
Sources: [buffer.py:49-71](), [buffer.py:72-93]()

## Mini-Batch Generation

The `mini_batch_generator` is a Python generator that yields shuffled slices of the flattened data.

1.  **Shuffling**: It generates a random permutation of indices for the entire batch size [buffer.py:80]().
2.  **Device Transfer**: Most tensors (observations, actions, log-probs) are moved to the target `device` (e.g., CUDA) during yield [buffer.py:92]().
3.  **Memory Retrieval**: For the `memory_index` key, the generator uses the index to pull the specific episode's memory sequence from the `self.memories` tensor [buffer.py:88-90](). This allows the Transformer to look back into its episodic history during the gradient update.

Sources: [buffer.py:72-93]()

---

# Page: Parallel Workers

# Parallel Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)
- [worker.py](worker.py)

</details>



The **Parallel Workers** module facilitates high-throughput data collection by executing multiple reinforcement learning environments in parallel across separate CPU processes. This implementation leverages Python's `multiprocessing` module and a `Pipe`-based communication protocol to ensure that the main training loop is not bottlenecked by the execution time of a single environment.

## Architecture Overview

The system splits environment interaction into two distinct roles: the **Worker** (running in the main process) and the **worker_process** (running in a child process). This decoupling allows the `PPOTrainer` to command multiple environments simultaneously.

### Data Flow and Coordination
The following diagram illustrates the relationship between the Trainer, the Worker abstraction, and the underlying OS processes.

**Parallel Worker Process Mapping**
```mermaid
graph TD
    subgraph "Main Process (PPOTrainer)"
        A["PPOTrainer"] -- "manages list of" --> B["Worker 1"]
        A -- "manages list of" --> C["Worker 2"]
        A -- "manages list of" --> D["Worker N"]
    end

    subgraph "Child Process 1"
        B -- "Pipe (Connection)" --> E["worker_process 1"]
        E -- "calls" --> F["Environment 1"]
    end

    subgraph "Child Process 2"
        C -- "Pipe (Connection)" --> G["worker_process 2"]
        G -- "calls" --> H["Environment 2"]
    end

    subgraph "Child Process N"
        D -- "Pipe (Connection)" --> I["worker_process N"]
        I -- "calls" --> J["Environment N"]
    end
```
Sources: [worker.py:6-34](), [worker.py:36-49]()

## The worker_process Function

The `worker_process` function is the entry point for every child process. It is responsible for instantiating the environment and entering an infinite loop to listen for commands from the parent process.

### Command Protocol
The worker communicates via a `multiprocessing.connection.Connection` object using a simple `(cmd, data)` tuple format.

| Command | Data | Action | Return Value |
| :--- | :--- | :--- | :--- |
| `step` | `action` | Executes one step in the environment. | `(obs, reward, done, info)` |
| `reset` | `None` | Resets the environment to its initial state. | `initial_obs` |
| `close` | `None` | Shuts down the environment and closes the pipe. | `None` |

**Implementation Details:**
- **Environment Creation**: The process uses `create_env(config)` to instantiate the specific environment type (e.g., MiniGrid, MemoryGym) based on the YAML configuration [worker.py:15]().
- **Blocking Receive**: The process remains idle at `remote.recv()` until the trainer sends a command, minimizing CPU usage when the model is performing backpropagation [worker.py:22]().

Sources: [worker.py:6-34](), [utils.py:11-31]()

## The Worker Class

The `Worker` class acts as the parent-side handle for a child process. Upon initialization, it creates a duplex `multiprocessing.Pipe` and spawns the process.

- **Initialization**: It stores the `child` end of the pipe and the `multiprocessing.Process` object [worker.py:46-48]().
- **Process Management**: By wrapping the process in a class, the `PPOTrainer` can maintain a list of workers and iterate through them to send batched actions and collect batched observations.

Sources: [worker.py:36-49]()

## Exception Handling and Propagation

A common challenge in multiprocessing is debugging errors that occur in child processes. This codebase uses `tblib` to ensure that stack traces from the environment (e.g., a crash in a physics engine or a configuration error) are preserved and re-raised in the main process.

### WorkerException
The `WorkerException` class captures the exception type and the traceback (`sys.exc_info()`) from the child process [worker.py:54-59](). 

- **Pickling Support**: By calling `tblib.pickling_support.install()`, the system allows complex traceback objects to be serialized and sent across the pipe [worker.py:50-51]().
- **Re-raising**: When an error occurs in the `worker_process` loop, it is caught, wrapped in `WorkerException`, and sent back to the parent where `re_raise()` can be called to halt training and provide the developer with the original error context [worker.py:33-34](), [worker.py:61-62]().

**Exception Flow**
```mermaid
sequenceDiagram
    participant P as Main Process
    participant C as worker_process
    participant E as Environment

    C->>E: env.step(action)
    Note over E: Error Occurs
    E-->>C: raise Exception
    C->>C: wrap in WorkerException(e)
    C->>P: send(WorkerException)
    Note over P: WorkerException.re_raise()
    P-->>P: Crash with original Traceback
```
Sources: [worker.py:33-34](), [worker.py:54-62]()

## Integration with PPOTrainer

The `PPOTrainer` (found in `trainer.py`) coordinates these workers to fill the `Buffer`.

1. **Initialization**: The trainer reads `n_workers` from the configuration and instantiates that many `Worker` objects.
2. **Sampling**: During the `_sample_training_data` phase, the trainer loops through workers to send actions sampled from the `ActorCriticModel`.
3. **Collection**: It then loops through the workers again to call `recv()`, gathering the results into tensors for the `Experience Buffer`.

Sources: [worker.py:20-30](), [worker.py:41-49]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environments/__init__.py](environments/__init__.py)
- [utils.py](utils.py)

</details>



The `episodic-transformer-memory-ppo` repository supports a variety of environments ranging from simple vector-based control tasks to complex visual memory challenges. All environments are integrated into the training pipeline through a standardized interface, allowing the `PPOTrainer` and `Worker` systems to interact with them uniformly.

## Environment Interface

To be compatible with the codebase, any environment must implement a common interface. This ensures that the parallel `Worker` processes can execute steps and collect transitions regardless of the underlying task.

### Required Properties and Methods
*   **`observation_space`**: Defines the format of observations (Visual `Box` or Vector `Box`). [README.md:212-221]()
*   **`action_space`**: Supports `Discrete` or `MultiDiscrete` action spaces. [README.md:212-221]()
*   **`max_episode_steps`**: Defines the horizon of a single episode. [README.md:212-221]()
*   **`reset()`**: Resets the environment state and returns the initial observation. [README.md:212-221]()
*   **`step(action)`**: Executes an action and returns `(observation, reward, done, info)`. [README.md:212-221]()
*   **`render()`**: Visualizes the environment state (used primarily in `enjoy.py`). [README.md:212-221]()

### Environment Factory
The instantiation of these environments is centralized in `utils.py`. The `create_env` function uses the configuration's `type` and `name` keys to return the appropriate wrapped environment instance.

**Environment Selection Logic**
```mermaid
graph TD
    A["utils.create_env(config)"] --> B{"config['type']"}
    B -- "PocMemoryEnv" --> C["PocMemoryEnv"]
    B -- "CartPole / CartPoleMasked" --> D["CartPole"]
    B -- "Minigrid" --> E["Minigrid Wrapper"]
    B -- "MemoryGym Tasks" --> F["MemoryGymWrapper"]
```
Sources: [utils.py:11-31]()

---

## Supported Environment Families

### PocMemoryEnv and CartPole
These environments serve as baseline benchmarks for the agent. `PocMemoryEnv` is a 1D grid task specifically designed to test an agent's ability to remember a goal that becomes invisible (masked) after the first step. `CartPole` and its masked variant provide classic control challenges, where masking the velocity forces the agent to rely on temporal context (memory) to determine the pole's momentum.

For details, see [PocMemoryEnv and CartPole](#3.1).

### MiniGrid Environment
The MiniGrid integration uses a specialized wrapper to provide 3x84x84 visual observations. It simplifies the standard MiniGrid complexity by providing an egocentric 3x3 view of the agent's surroundings and reducing the action space to three essential movements: forward, rotate left, and rotate right. This environment is ideal for testing spatial memory in a discrete grid world.

For details, see [MiniGrid Environment](#3.2).

### MemoryGym Environments
MemoryGym provides high-fidelity 2D tasks specifically designed to challenge long-term episodic memory. The `MemoryGymWrapper` integrates several tasks including `MortarMayhem` (sequence memorization) and `MysteryPath` (path persistence). It handles the conversion of observations to the `CHW` format required by the visual CNN encoder and manages environment-specific seeds for reproducible training.

For details, see [MemoryGym Environments](#3.3).

---

## System Mapping

The following diagram bridges the high-level environment categories to their specific implementation classes and the factory function that manages them.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Factory Logic"
        U["utils.py"] -- "calls" --> CE["create_env()"]
    end

    subgraph "Environment Classes"
        CE -- "instantiates" --> P["PocMemoryEnv"]
        CE -- "instantiates" --> CP["CartPole"]
        CE -- "instantiates" --> MG["Minigrid"]
        CE -- "instantiates" --> MGW["MemoryGymWrapper"]
    end

    subgraph "Files"
        P --- F1["environments/poc_memory_env.py"]
        CP --- F2["environments/cartpole_env.py"]
        MG --- F3["environments/minigrid_env.py"]
        MGW --- F4["environments/memory_gym_env.py"]
    end
```

Sources: [utils.py:6-9](), [utils.py:11-31](), [README.md:10-21]()

---

# Page: PocMemoryEnv and CartPole

# PocMemoryEnv and CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cartpole.yaml](configs/cartpole.yaml)
- [configs/poc_memory_env.yaml](configs/poc_memory_env.yaml)
- [environments/cartpole_env.py](environments/cartpole_env.py)
- [environments/poc_memory_env.py](environments/poc_memory_env.py)

</details>



This page documents the vector-observation environments used for initial validation and sanity checking of the Transformer-based PPO agent. These environments are computationally inexpensive and designed to test specific capabilities: `PocMemoryEnv` evaluates long-term memory retrieval in a controlled 1D setting, while `CartPoleMasked` tests the agent's ability to infer hidden state (velocity) from temporal context.

## PocMemoryEnv

The **Proof of Concept (PoC) Memory Environment** is a custom 1D grid world [environments/poc_memory_env.py:8-20](). It is specifically designed to fail if the agent cannot store and retrieve information from its episodic memory.

### Task Mechanics
The agent starts at a random position on a 1D line [environments/poc_memory_env.py:52](). Two goals are spawned at the extreme ends (-1.0 and 1.0) [environments/poc_memory_env.py:55-57](). One goal is rewarding (+1.0), and the other is punishing (-1.0).

1.  **Observation Phase**: For the first two steps (`_num_show_steps = 2`), the observation includes the values of both goals [environments/poc_memory_env.py:33-58]().
2.  **Memory Phase**: After two steps, the goal values in the observation are masked to `0.0` [environments/poc_memory_env.py:114](). The agent must remember which direction leads to the positive reward.
3.  **Freeze Mode**: If `freeze=True` is set in the constructor [environments/poc_memory_env.py:28](), the agent's movement is disabled during the Observation Phase [environments/poc_memory_env.py:101-109](). This forces the agent to wait and observe before it can act, preventing it from "guessing" a direction early.

### Data Flow and Observation Space
The observation is a 3-element vector [environments/poc_memory_env.py:67](): `[LeftGoalValue, AgentPosition, RightGoalValue]`.

**PocMemoryEnv Logic Flow**
```mermaid
graph TD
    subgraph "Reset Phase"
        START["reset()"] --> POS["Sample Position from possible_positions"]
        POS --> GOAL["Permute Goals [-1.0, 1.0]"]
    end

    subgraph "Step Phase"
        STEP["step(action)"] --> CHECK_SHOW{"step_count < num_show_steps?"}
        CHECK_SHOW -- "Yes" --> SHOW["Obs: [G0, Pos, G1]"]
        CHECK_SHOW -- "No" --> MASK["Obs: [0.0, Pos, 0.0]"]
        
        SHOW --> MOVE_LOGIC{"freeze == True?"}
        MOVE_LOGIC -- "Yes" --> NO_MOVE["Pos remains static"]
        MOVE_LOGIC -- "No" --> DO_MOVE["Pos += step_size * action"]
        MASK --> DO_MOVE
    end

    subgraph "Reward & Termination"
        DO_MOVE --> TERM{"Pos == -1.0 or 1.0?"}
        TERM -- "Yes" --> R_CALC["Reward based on Goal value + time_penalty"]
        TERM -- "No" --> PENALTY["Reward = -time_penalty"]
    end
```
Sources: [environments/poc_memory_env.py:49-60](), [environments/poc_memory_env.py:99-132]()

### Configuration
The environment is typically configured with a small embedding dimension and hidden layer size due to the simple input space.

| Parameter | Value in `poc_memory_env.yaml` | Description |
| :--- | :--- | :--- |
| `type` | `PocMemoryEnv` | Environment class identifier [configs/poc_memory_env.yaml:2]() |
| `embed_dim` | 64 | Transformer embedding size [configs/poc_memory_env.yaml:15]() |
| `memory_length` | 32 | Number of past steps the agent can attend to [configs/poc_memory_env.yaml:17]() |
| `worker_steps` | 128 | Steps collected per worker per update [configs/poc_memory_env.yaml:8]() |

Sources: [configs/poc_memory_env.yaml:1-21]()

---

## CartPole and CartPoleMasked

The repository includes a wrapper for the standard OpenAI Gym `CartPole-v0` environment [environments/cartpole_env.py:5-7](). 

### Partial Observability (Masking)
To transform CartPole into a memory-dependent task, the `CartPole` class supports a `mask_velocity` mode [environments/cartpole_env.py:6](). 

*   **Full Observability**: Observation is `[cart_pos, cart_vel, pole_angle, pole_ang_vel]` [environments/cartpole_env.py:11]().
*   **Partial Observability**: The velocity components (indices 1 and 3) are multiplied by 0, resulting in `[cart_pos, 0, pole_angle, 0]` [environments/cartpole_env.py:13]().

To solve the masked version, the Transformer must integrate temporal information across multiple frames to estimate the missing velocity signals.

### Implementation Details
The wrapper handles the standard Gym interface while scaling rewards for training stability.

**CartPole Class Entity Mapping**
```mermaid
graph LR
    subgraph "environments/cartpole_env.py"
        CP["class CartPole"] -- "wraps" --> GYM["gym.make('CartPole-v0')"]
        CP -- "defines" --> OBS_M["_obs_mask"]
        CP -- "implements" --> STEP["step(action)"]
        CP -- "implements" --> RESET["reset()"]
    end

    STEP -- "1. Execute" --> GYM_STEP["self._env.step()"]
    GYM_STEP -- "2. Apply Mask" --> MASK_OP["obs * self._obs_mask"]
    MASK_OP -- "3. Scale Reward" --> REWARD["reward / 100.0"]
```
Sources: [environments/cartpole_env.py:6-36]()

### Reward and Info
*   **Reward Scaling**: The standard reward is divided by 100.0 (`reward / 100.0`) [environments/cartpole_env.py:36]().
*   **Info Dictionary**: On episode termination (`done=True`), the `info` dict contains the total unscaled episode reward and the episode length [environments/cartpole_env.py:31-33]().

### Configuration
The `CartPoleMasked` configuration uses a larger memory length and worker step count to ensure sufficient temporal context is available for velocity estimation.

| Parameter | Value in `cartpole.yaml` | File Reference |
| :--- | :--- | :--- |
| `type` | `CartPoleMasked` | [configs/cartpole.yaml:2]() |
| `n_workers` | 16 | [configs/cartpole.yaml:7]() |
| `memory_length` | 32 | [configs/cartpole.yaml:17]() |
| `hidden_layer_size` | 128 | [configs/cartpole.yaml:11]() |

Sources: [configs/cartpole.yaml:1-21]()

---

# Page: MiniGrid Environment

# MiniGrid Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/minigrid.yaml](configs/minigrid.yaml)
- [environments/minigrid_env.py](environments/minigrid_env.py)

</details>



The `Minigrid` class acts as a specialized wrapper around the `gym-minigrid` library, specifically tailored to increase the difficulty of memory-based tasks. It transforms the standard MiniGrid observations into a format suitable for convolutional neural networks in PyTorch and restricts the action space to focus on navigation efficiency.

## Overview and Task Setup

The primary task supported and configured in this repository is `MiniGrid-MemoryS9-v0` [configs/minigrid.yaml:3](). This task requires an agent to observe a toggle object in a starting room and then navigate to a matching object in a distant room. To make this challenging for a Transformer-based agent, the wrapper significantly reduces the default visibility, forcing the model to rely on its episodic memory rather than immediate perception.

### Key Environment Parameters
| Parameter | Memory Tasks (e.g., MemoryS9) | Other Tasks |
| :--- | :--- | :--- |
| **View Size** | 3x3 tiles | 7x7 tiles |
| **Tile Size** | 28 pixels | 8 pixels |
| **Resolution** | 84x84 (3 * 28) | 56x56 (7 * 8) |
| **Max Steps** | 96 | 64 |
| **Action Space** | Discrete(3) | Original Gym Space |

**Sources:** [environments/minigrid_env.py:13-29]()

---

## Observation Processing Pipeline

The `Minigrid` wrapper applies several standard `gym_minigrid` wrappers and custom transformations to convert symbolic grid data into image-based tensors.

### Wrapper Stack Logic
The following diagram illustrates the transformation of data from the base MiniGrid environment through the `Minigrid` wrapper:

**MiniGrid Observation Data Flow**
```mermaid
graph TD
    subgraph "Base Gym Environment"
        A["gym.make(name)"] --> B["ViewSizeWrapper"]
    end

    subgraph "Visual Transformation"
        B --> C["RGBImgPartialObsWrapper"]
        C --> D["ImgObsWrapper"]
    end

    subgraph "Minigrid Class (Custom Processing)"
        D --> E["obs.astype(np.float32) / 255.0"]
        E --> F["np.swapaxes (HWC to CHW)"]
        F --> G["Final Observation Tensor (3, HW, HW)"]
    end

    style G stroke-width:2px
```
**Sources:** [environments/minigrid_env.py:10-30](), [environments/minigrid_env.py:53-57]()

### CHW Format Conversion
PyTorch convolutional layers expect the channel dimension to be the first index (Channels, Height, Width). Since `gym-minigrid` provides RGB images in HWC format, the `reset()` and `step()` functions perform axis swapping:

1.  **Normalization:** Pixel values are cast to `float32` and divided by 255.0 [environments/minigrid_env.py:53]().
2.  **Axis Swap 1:** Swaps axis 0 and 2 [environments/minigrid_env.py:56]().
3.  **Axis Swap 2:** Swaps axis 2 and 1 [environments/minigrid_env.py:57]().

This results in an observation space defined as a `Box` with shape `(3, hw, hw)` [environments/minigrid_env.py:32-36]().

---

## Action Space Reduction

For memory-specific tasks, the action space is restricted to three relevant navigation actions [environments/minigrid_env.py:18](). This simplifies the policy's exploration phase by removing actions that are irrelevant to solving the memory corridor (such as "Pick Up", "Drop", or "Toggle").

| Action Index | Mapping in MiniGrid |
| :--- | :--- |
| 0 | Turn Left |
| 1 | Turn Right |
| 2 | Move Forward |

**Sources:** [environments/minigrid_env.py:44-46](), [environments/minigrid_env.py:61]()

---

## Implementation Details

### Initialization and Configuration
The class determines the challenge level based on whether the string "Memory" is present in the environment name [environments/minigrid_env.py:13](). If present, it applies a `ViewSizeWrapper` with a `view_size` of 3, meaning the agent only sees a 3x3 grid centered in front of it [environments/minigrid_env.py:14-19]().

### Episode Lifecycle
*   **Reset:** The environment is seeded with a random integer between 0 and 999 at the start of every episode to ensure variety in procedural generation [environments/minigrid_env.py:49]().
*   **Step:** The wrapper tracks the current time step `self.t`. If `self.t` reaches `max_episode_steps - 1`, the `done` flag is manually set to `True` [environments/minigrid_env.py:65-66]().
*   **Info Dict:** Upon episode completion, the `info` dictionary is populated with the total accumulated reward and the episode length [environments/minigrid_env.py:68-70]().

### Code Entity Mapping
The following diagram maps the logical components of the environment to the specific code entities within `environments/minigrid_env.py`.

**Environment Class Architecture**
```mermaid
classDiagram
    class Minigrid {
        +__init__(name)
        +reset() obs
        +step(action) obs, reward, done, info
        +render() img
        +observation_space
        +action_space
        -gym.Env _env
        -int t
        -list _rewards
    }

    class gym_minigrid_wrappers {
        <<external>>
        ViewSizeWrapper
        RGBImgPartialObsWrapper
        ImgObsWrapper
    }

    Minigrid o-- gym_minigrid_wrappers : uses
    Minigrid ..> ViewSizeWrapper : initializes in __init__
    Minigrid ..> ImgObsWrapper : wraps _env
```
**Sources:** [environments/minigrid_env.py:8-30](), [environments/minigrid_env.py:38-46]()

---

# Page: MemoryGym Environments

# MemoryGym Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/mortar_mayhem_grid.yaml](configs/mortar_mayhem_grid.yaml)
- [configs/mystery_path_grid.yaml](configs/mystery_path_grid.yaml)
- [docs/assets/mmg_10.png](docs/assets/mmg_10.png)
- [docs/assets/mpg_off.png](docs/assets/mpg_off.png)
- [environments/memory_gym_env.py](environments/memory_gym_env.py)

</details>



The `MemoryGymWrapper` acts as the interface between the training pipeline and the **MemoryGym** benchmark suite. This suite provides various tasks specifically designed to test the long-term memory capabilities of reinforcement learning agents. The wrapper handles observation preprocessing (normalization and axis-swapping), seed management for procedural generation, and integration with the project's rendering system.

## Supported Tasks

The wrapper supports several environments from the `memory_gym` library [environments/memory_gym_env.py:12-20](). These tasks range from grid-based navigation to 2D continuous space survival.

| Environment Name | Type | Description |
| :--- | :--- | :--- |
| `SearingSpotlights-v0` | 2D | Agent must navigate to a goal while dodging spotlights that reset progress. |
| `MortarMayhem-v0` | 2D | Agent must remember a sequence of mortar alerts and move to safe zones in order. |
| `MortarMayhem-Grid-v0` | Grid | Grid-based version of Mortar Mayhem with discrete movement. |
| `MysteryPath-v0` | 2D | Agent must traverse an invisible path that is only briefly revealed at the start. |
| `MysteryPath-Grid-v0` | Grid | Grid-based version of Mystery Path. |

**Sources:** [environments/memory_gym_env.py:12-20](), [configs/mortar_mayhem_grid.yaml:1-3](), [configs/mystery_path_grid.yaml:1-3]()

## Implementation Details

### Observation Preprocessing
MemoryGym environments natively return observations in `(Width, Height, Channels)` format with pixel values ranging from 0 to 255. The `MemoryGymWrapper` transforms these into a PyTorch-friendly format:
1.  **Axis Swapping:** The wrapper uses `np.swapaxes` to convert the observation to `(Channels, Height, Width)` [environments/memory_gym_env.py:87-88]().
2.  **Normalization:** Pixel values are cast to `np.float32` and divided by `255.0` to scale them between `[0.0, 1.0]` [environments/memory_gym_env.py:90]().

### Seed and Reset Management
To ensure variety during training and reproducibility during evaluation, the wrapper implements a seed sampling mechanism:
*   **start-seed / num-seeds:** On every `reset()`, a random seed is sampled from the range `[start-seed, start-seed + num-seeds - 1]` [environments/memory_gym_env.py:77]().
*   **Procedural Generation:** The sampled seed is passed to the underlying `_env.reset(seed=self._seed)` to control the generation of the environment layout (e.g., mortar positions or path shapes) [environments/memory_gym_env.py:86]().

### Rendering
The wrapper supports a `realtime_mode` flag. If set to `True`, the underlying Gymnasium environment is initialized with `render_mode="human"`, enabling visual inspection of the agent's behavior [environments/memory_gym_env.py:34-35]().

**Sources:** [environments/memory_gym_env.py:10-119]()

## Data Flow and Structure

The following diagrams illustrate how the `MemoryGymWrapper` mediates between the raw `memory_gym` library and the `PPOTrainer`.

### System Entity Mapping
This diagram maps the conceptual environment roles to the specific classes and variables in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Definition"]
        B["Visual Input"]
        C["Randomness Control"]
    end

    subgraph "Code Entity Space"
        A --- MMG["MortarMayhem-Grid-v0"]
        MMG --- CFG["configs/mortar_mayhem_grid.yaml"]
        
        B --- OBS["vis_obs"]
        OBS --- WRAP["MemoryGymWrapper.reset() / .step()"]
        
        C --- SEED["start-seed / num-seeds"]
        SEED --- WRAP
    end
```
**Sources:** [environments/memory_gym_env.py:10-119](), [configs/mortar_mayhem_grid.yaml:1-15]()

### Observation Transformation Pipeline
The flow of data from the environment to the agent's CNN encoder.

```mermaid
graph LR
    subgraph "memory_gym library"
        RAW["Raw Obs (H, W, C)<br/>[0, 255]"]
    end

    subgraph "MemoryGymWrapper"
        SWAP["np.swapaxes(obs, 0, 2)<br/>np.swapaxes(obs, 2, 1)"]
        NORM["vis_obs / 255.0"]
    end

    subgraph "Agent / Trainer"
        FINAL["Processed Obs (C, H, W)<br/>[0.0, 1.0]"]
    end

    RAW --> SWAP
    SWAP --> NORM
    NORM --> FINAL
```
**Sources:** [environments/memory_gym_env.py:85-90](), [environments/memory_gym_env.py:107-111]()

## Key Functions

### `__init__(self, env_name, reset_params, realtime_mode)`
Initializes the wrapper. It defines the `_observation_space` using `spaces.Box` to reflect the transposed `(C, H, W)` shape and normalized float range [environments/memory_gym_env.py:39-43]().

### `reset(self, reset_params)`
Handles the environment reset logic. It extracts `start-seed` and `num-seeds` from the parameters, samples a new seed, and resets the underlying environment with the appropriate `options` dictionary [environments/memory_gym_env.py:61-90]().

### `step(self, action)`
Executes an action. It handles the conversion of multi-discrete action lists (common in Transformer-PPO outputs) into a format compatible with the environment, processes the resulting observation, and returns the standard RL tuple [environments/memory_gym_env.py:92-111]().

**Sources:** [environments/memory_gym_env.py:10-119]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [yaml_parser.py](yaml_parser.py)

</details>



The episodic-transformer-memory-ppo repository utilizes a centralized, YAML-based configuration system to manage the complexities of Transformer-based reinforcement learning. This system allows for fine-grained control over environment wrappers, Transformer-XL architecture variants (including GTrXL), PPO optimization hyperparameters, and dynamic hyperparameter schedules.

The configuration is parsed by the `YamlParser` [yaml_parser.py:3-9]() and serves as the primary input for initializing the `PPOTrainer` and the `ActorCriticModel`.

### Configuration Lifecycle

The configuration process follows a linear path from file loading to component instantiation:

1.  **Loading**: The `YamlParser` uses the `ruamel.yaml` library to load a YAML file into a nested Python dictionary [yaml_parser.py:18-27]().
2.  **Injection**: The resulting dictionary is passed to the `PPOTrainer` during initialization in `train.py`.
3.  **Consumption**: 
    *   The `environment` block is used by `create_env()` in `utils.py` to instantiate parallel workers.
    *   The `transformer` block defines the architecture of the `ActorCriticModel`.
    *   The `ppo` and `schedules` blocks control the optimization loop and learning rate decay.

#### Data Flow Diagram: Configuration to Code Entities

The following diagram illustrates how specific YAML keys map to the initialization of core system components.

**Configuration Mapping**
```mermaid
graph TD
    subgraph "YAML Config File"
        ENV["'environment' block"]
        TRXL["'transformer' block"]
        PPO["'ppo' block"]
        SCHED["'schedules' block"]
    end

    subgraph "Code Entity Space"
        UP["YamlParser.get_config()"]
        AC["ActorCriticModel"]
        TRAINER["PPOTrainer"]
        WORKER["Worker / worker_process"]
        DECAY["polynomial_decay()"]
    end

    ENV -->|type, name| WORKER
    TRXL -->|num_blocks, embed_dim, gtrxl| AC
    PPO -->|gamma, lamda, epochs| TRAINER
    SCHED -->|learning_rate_schedule| DECAY
    UP --> TRAINER
    TRAINER --> AC
    TRAINER --> WORKER
```
Sources: [yaml_parser.py:3-34](), [train.py:1-40]()

---

### Top-Level Config Schema

The configuration is organized into four primary logical blocks. Each block targets a specific subsystem of the training pipeline.

| Block | Responsibility | Key Code Consumers |
| :--- | :--- | :--- |
| `environment` | Defines the task, observation type, and reset parameters. | `utils.create_env`, `Worker` |
| `transformer` | Configures the TrXL/GTrXL memory depth, width, and gating. | `ActorCriticModel`, `Transformer` |
| `ppo` | Sets the optimization constraints and hardware utilization. | `PPOTrainer`, `Buffer` |
| `schedules` | Defines temporal decay for learning rate, entropy, and clipping. | `PPOTrainer`, `polynomial_decay` |

For a full list of all available keys and their default behaviors, see the [Config Schema Reference](#4.1).

Sources: [README.md:99-210](), [yaml_parser.py:29-34]()

---

### Hyperparameter Schedules

A critical feature of the configuration system is the ability to define schedules for sensitive hyperparameters. Instead of static values, the `learning_rate_schedule`, `beta_schedule` (entropy), and `clip_range_schedule` utilize a polynomial decay function.

This allows the agent to start with high exploration (high beta) and a large learning rate, gradually narrowing its focus as training progresses. The schedules are defined with four parameters:
*   `initial`: Starting value.
*   `final`: Target value at the end of the schedule.
*   `power`: Degree of the polynomial (1.0 for linear decay).
*   `max_decay_steps`: The training step at which the `final` value is reached.

For implementation details and examples of linear vs. non-linear decay, see [Hyperparameter Schedules](#4.2).

Sources: [README.md:191-210]()

---

### Component Integration

The configuration system bridges the "Natural Language" requirements of a researcher (e.g., "I want a 4-layer Gated Transformer") to the "Code Entity" requirements of the engine.

**System Integration Diagram**
```mermaid
graph LR
    subgraph "Natural Language Config"
        NC1["'gtrxl: True'"]
        NC2["'n_workers: 16'"]
        NC3["'memory_length: 128'"]
    end

    subgraph "System Code Entities"
        CE1["TransformerBlock.gtrxl_gate"]
        CE2["PPOTrainer.workers"]
        CE3["Buffer.memories"]
    end

    NC1 -.->|Configures| CE1
    NC2 -.->|Instantiates| CE2
    NC3 -.->|Allocates| CE3
```
Sources: [README.md:99-142](), [yaml_parser.py:3-9]()

---

### Child Pages

*   **[Config Schema Reference](#4.1)**: Complete reference for all YAML configuration keys across environment, transformer, PPO, and schedule blocks.
*   **[Hyperparameter Schedules](#4.2)**: Detailed explanation of the `polynomial_decay` function and how schedules are applied per update step.

---

# Page: Config Schema Reference

# Config Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cartpole.yaml](configs/cartpole.yaml)
- [configs/minigrid.yaml](configs/minigrid.yaml)
- [configs/mortar_mayhem_grid.yaml](configs/mortar_mayhem_grid.yaml)
- [configs/mystery_path_grid.yaml](configs/mystery_path_grid.yaml)
- [configs/poc_memory_env.yaml](configs/poc_memory_env.yaml)

</details>



This page provides a comprehensive reference for the YAML configuration schema used to initialize the training pipeline, environment wrappers, and the Transformer-XL model architecture. The configuration is parsed by the `YamlParser` and distributed to the `PPOTrainer` and `ActorCriticModel`.

## Overview

The configuration system uses a nested YAML structure to decouple environment specifications, architectural hyperparameters, and optimization schedules. This allows for reproducible experiments across diverse task suites like MiniGrid and MemoryGym.

### Configuration to Code Mapping

The following diagram illustrates how YAML blocks map to specific classes and components within the codebase.

**Config Entity Mapping**
```mermaid
graph TD
    subgraph "YAML Config Space"
        ENV["environment block"]
        TRA["transformer block"]
        PPO["PPO hyperparameters"]
        SCHED["schedule blocks"]
    end

    subgraph "Code Entity Space"
        WP["YamlParser"]
        AC["ActorCriticModel"]
        TR["Transformer"]
        PT["PPOTrainer"]
        BUF["Buffer"]
    end

    WP -->|parses| ENV
    WP -->|parses| TRA
    WP -->|parses| PPO
    
    ENV -->|init| AC
    TRA -->|init| TR
    PPO -->|controls| PT
    PPO -->|configures| BUF
    SCHED -->|updates| PT
```
**Sources:** [configs/minigrid.yaml:1-37](), [configs/mortar_mayhem_grid.yaml:1-49]()

---

## Environment Block

The `environment` block defines which task the agent will learn and provides optional parameters for environment randomization and reward shaping.

| Key | Type | Description |
| :--- | :--- | :--- |
| `type` | String | The environment class or wrapper type (e.g., `Minigrid`, `CartPoleMasked`, `PocMemoryEnv`, `MortarMayhem-Grid`). |
| `name` | String | (Optional) The specific Gym registration ID (e.g., `MiniGrid-MemoryS9-v0`). |
| `reset_params` | Dictionary | (Optional) Parameters passed to the environment's `reset()` method, common in MemoryGym tasks. |

### Reset Parameters Example
For complex tasks like `MortarMayhem-Grid`, `reset_params` allows fine-grained control over the procedural generation:
* `start-seed` / `num-seeds`: Range for procedural generation.
* `command_count`: Number of commands the agent must remember.
* `reward_command_success`: Sparse reward signal for task completion.

**Sources:** [configs/mortar_mayhem_grid.yaml:1-15](), [configs/minigrid.yaml:1-3]()

---

## Transformer Block

The `transformer` block configures the `Transformer` class and its constituent `TransformerBlock` layers. These settings directly impact the agent's memory capacity and computational cost.

| Key | Type | Default/Options | Description |
| :--- | :--- | :--- | :--- |
| `num_blocks` | Int | e.g., 2, 3, 4 | Number of stacked `TransformerBlock` layers. |
| `embed_dim` | Int | e.g., 128, 256, 384 | Dimensionality of the latent space (must match `hidden_layer_size`). |
| `num_heads` | Int | e.g., 1, 4, 8 | Number of attention heads in `MultiHeadAttention`. |
| `memory_length` | Int | e.g., 32, 64, 118 | Size of the sliding episodic memory window ($L$). |
| `positional_encoding` | String | `""`, `"relative"`, `"learned"` | Method for injecting temporal information. |
| `layer_norm` | String | `"pre"`, `"post"`, `""` | Placement of `LayerNorm` relative to attention/MLP. |
| `gtrxl` | Boolean | `True`, `False` | If `True`, uses `GRUGate` instead of standard residuals. |
| `gtrxl_bias` | Float | e.g., 0.0, 2.0 | Initial bias for the GTrXL gate to favor the identity path. |

**Sources:** [configs/cartpole.yaml:13-21](), [configs/minigrid.yaml:14-22]()

---

## PPO Hyperparameters

These keys are top-level entries in the YAML file and configure the `PPOTrainer` and `Buffer`.

| Key | Type | Description |
| :--- | :--- | :--- |
| `gamma` | Float | Discount factor for future rewards. |
| `lamda` | Float | GAE (Generalized Advantage Estimation) parameter. |
| `updates` | Int | Total number of training iterations (policy updates). |
| `epochs` | Int | Number of optimization epochs per update. |
| `n_workers` | Int | Number of parallel environment instances (via `Worker`). |
| `worker_steps` | Int | Steps collected by each worker per update ($T$). |
| `n_mini_batch` | Int | Number of mini-batches to split the experience buffer into. |
| `value_loss_coefficient`| Float | Scaling factor for the value function loss term. |
| `hidden_layer_size` | Int | Size of the linear layer after the CNN encoder. |
| `max_grad_norm` | Float | Threshold for global gradient clipping. |

### Data Flow and Batching
The interaction between `n_workers`, `worker_steps`, and `n_mini_batch` determines the training throughput:
* **Total Samples per Update:** `n_workers` * `worker_steps`.
* **Mini-batch Size:** (`n_workers` * `worker_steps`) / `n_mini_batch`.

**Sources:** [configs/minigrid.yaml:4-13](), [configs/mystery_path_grid.yaml:15-24]()

---

## Schedule Blocks

The repository supports polynomial decay for critical hyperparameters. Each schedule block (`learning_rate_schedule`, `beta_schedule`, `clip_range_schedule`) shares the same schema.

| Key | Type | Description |
| :--- | :--- | :--- |
| `initial` | Float | Starting value at update 0. |
| `final` | Float | Target value after `max_decay_steps`. |
| `power` | Float | Polynomial power (1.0 for linear decay). |
| `max_decay_steps` | Int | Number of updates over which to apply the decay. |

### Configuration Logic
```mermaid
graph LR
    subgraph "Hyperparameter Schedules"
        LR["learning_rate_schedule"]
        BETA["beta_schedule (Entropy)"]
        CLIP["clip_range_schedule"]
    end

    subgraph "PPOTrainer Logic"
        STEP["_train_epochs()"]
        OPT["AdamW Optimizer"]
        LOSS["PPO Clipped Loss"]
    end

    LR -->|sets lr| OPT
    BETA -->|scales entropy| LOSS
    CLIP -->|sets epsilon| LOSS
    STEP -->|increments update count| LR
```

**Sources:** [configs/cartpole.yaml:22-36](), [configs/mystery_path_grid.yaml:34-48]()

---

# Page: Hyperparameter Schedules

# Hyperparameter Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cartpole.yaml](configs/cartpole.yaml)
- [trainer.py](trainer.py)
- [utils.py](utils.py)

</details>



The training stability and performance of the Proximal Policy Optimization (PPO) algorithm are highly dependent on the dynamic adjustment of hyperparameters over time. This codebase implements a flexible polynomial decay mechanism to schedule the learning rate, entropy coefficient (beta), and PPO clipping range. These schedules allow the agent to transition from aggressive exploration and large updates to fine-tuned exploitation as training progresses.

## Polynomial Decay Implementation

The core logic for hyperparameter scheduling is encapsulated in the `polynomial_decay` function within `utils.py`. This function computes a decayed value based on the current training update step, following a polynomial curve defined by a power parameter.

### Mathematical Formulation
The decayed value is calculated as:
$Value_{current} = (Initial - Final) \times (1 - \frac{Step_{current}}{Step_{max}})^{Power} + Final$

If the `current_step` exceeds `max_decay_steps`, or if the `initial` and `final` values are identical, the function returns the `final` value [utils.py:46-47]().

### Schedule Parameters
Each schedule is defined by four parameters in the YAML configuration [configs/cartpole.yaml:22-36]():

| Parameter | Description |
| :--- | :--- |
| `initial` | The starting value of the hyperparameter at update 0. |
| `final` | The terminal value of the hyperparameter after decay. |
| `power` | The degree of the polynomial. `1.0` results in linear decay. |
| `max_decay_steps` | The update step at which the hyperparameter reaches its `final` value. |

**Code-to-Logic Mapping: Polynomial Decay**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Linear Decay"]
        B["Polynomial Decay"]
        C["Constant Value"]
    end

    subgraph "Code Entity Space (utils.py)"
        F1["polynomial_decay(initial, final, max_decay_steps, power, current_step)"]
    end

    A -->| "power = 1.0" | F1
    B -->| "power != 1.0" | F1
    C -->| "initial = final" | F1
    F1 --> D{"current_step > max_decay_steps?"}
    D -- "Yes" --> E["Return final"]
    D -- "No" --> G["Apply Polynomial Formula"]
```

Sources: [utils.py:32-50](), [configs/cartpole.yaml:22-36]()

## Scheduled Hyperparameters

Three primary hyperparameters are scheduled during the training loop in `PPOTrainer.run_training()` [trainer.py:107-111]():

1.  **Learning Rate (`learning_rate_schedule`)**: Controls the step size of the AdamW optimizer. Typically decayed to ensure convergence in later stages of training [trainer.py:109]().
2.  **Entropy Coefficient (`beta_schedule`)**: Weights the entropy bonus in the PPO loss function. Decaying `beta` reduces the pressure for exploration as the policy matures [trainer.py:110]().
3.  **Clip Range (`clip_range_schedule`)**: Determines the epsilon parameter in the clipped surrogate objective of PPO. This limits how much the policy can change in a single update [trainer.py:111]().

### Application in Training Loop
The `PPOTrainer` retrieves these values at the start of every update step before sampling data and performing optimization.

**Data Flow: Schedule Application**

```mermaid
graph LR
    subgraph "Config (YAML)"
        LR["learning_rate_schedule"]
        BS["beta_schedule"]
        CR["clip_range_schedule"]
    end

    subgraph "PPOTrainer (trainer.py)"
        U["update_step"]
        PD["utils.polynomial_decay"]
        TE["_train_epochs"]
    end

    LR --> PD
    BS --> PD
    CR --> PD
    U --> PD
    
    PD -->|"learning_rate"| TE
    PD -->|"beta"| TE
    PD -->|"clip_range"| TE
```

Sources: [trainer.py:107-120](), [trainer.py:29-32]()

## Integration with Trainer and Optimizer

During initialization, the `PPOTrainer` stores the schedule configurations from the global config object [trainer.py:29-32](). The AdamW optimizer is initially seeded with the `initial` learning rate [trainer.py:59]().

In every training update:
1.  **Decay Calculation**: The trainer calculates the current `learning_rate`, `beta`, and `clip_range` using the current update index [trainer.py:108-111]().
2.  **Epoch Execution**: These values are passed into `_train_epochs` [trainer.py:120]().
3.  **Optimizer Update**: Inside the training epochs, the optimizer's learning rate is updated to the newly calculated value before the gradients are applied.

This ensures that the hyperparameters are synchronized with the training progress as measured by the number of global updates performed.

Sources: [trainer.py:16-120](), [utils.py:32-50]()

---

# Page: Inference and Visualization

# Inference and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/mmg_10.png](docs/assets/mmg_10.png)
- [docs/assets/mpg_off.png](docs/assets/mpg_off.png)
- [docs/assets/trxl_architecture.png](docs/assets/trxl_architecture.png)
- [enjoy.py](enjoy.py)

</details>



The inference and visualization pipeline provides the tools necessary to evaluate trained agents, visualize their behavior in real-time, and monitor training progress through quantitative metrics. This system bridges the gap between raw model weights and observable agent intelligence.

## Overview

The primary entry point for inference is `enjoy.py`, a standalone script that reconstructs the agent's architecture from a saved checkpoint and executes an agent-environment loop. This process involves sophisticated memory management to maintain the transformer's episodic context across time steps.

### Key Components
*   **Model Loading**: Deserialization of `.nn` files containing both the `state_dict` and the original training configuration [enjoy.py:47-55]().
*   **Memory Management**: Initialization of sliding window indices and causal masks to support the transformer's temporal reasoning [enjoy.py:9-28]().
*   **Action Sampling**: Multi-discrete action selection where the agent samples from independent policy branches [enjoy.py:79-81]().
*   **Visualization**: Real-time rendering of environments (e.g., MiniGrid, MemoryGym) and performance logging via Tensorboard [enjoy.py:73-74](), [trainer.py:102-104]().

## Inference Pipeline Architecture

The following diagram illustrates the data flow from a pickled model file to a rendered environment step.

### Inference Data Flow
```mermaid
graph TD
    A[".nn Pickle File"] -->|Load| B["state_dict & Config"]
    B --> C["ActorCriticModel"]
    B --> D["init_transformer_memory"]
    
    subgraph "Step Loop"
        E["Environment Observation"] --> F["Model Forward Pass"]
        D -->|memory_indices| F
        D -->|memory_mask| F
        F --> G["Policy Branches"]
        G -->|sample| H["Action"]
        H --> I["env.step()"]
        I -->|new_obs| E
        F -->|new_memory| J["Memory Update"]
        J -->|Update Index t| D
    end
    
    I --> K["env.render()"]
```
**Sources:** [enjoy.py:47-85](), [model.py:15-28]()

## Memory Initialization and Sliding Window

The `init_transformer_memory` function prepares the tensors required for the GTrXL episodic memory. Unlike training, where memories are processed in batches, inference requires managing a growing memory buffer that the agent "slides" over using `memory_indices`.

| Entity | Purpose | Shape |
| :--- | :--- | :--- |
| `memory` | Stores hidden states for all blocks across the episode | `(1, max_steps, num_blocks, embed_dim)` |
| `memory_mask` | Causal mask ensuring attention only looks at the past | `(mem_length, mem_length)` |
| `memory_indices` | Pre-computed indices for the sliding context window | `(max_steps, mem_length)` |

**Sources:** [enjoy.py:9-28](), [enjoy.py:69-72]()

## Visual Documentation

The repository includes visual assets in `docs/assets/` that document the internal architecture and expected environment behaviors.

### System Entity Mapping
The following diagram maps high-level conceptual components to their specific implementation entities in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        PI["Policy Inference"]
        EM["Episodic Memory"]
        TM["Training Monitor"]
    end

    subgraph "Code Entity Space"
        PI -->|implemented by| AC["ActorCriticModel (model.py)"]
        EM -->|initialized by| ITM["init_transformer_memory (enjoy.py)"]
        EM -->|processed by| TR["Transformer (transformer.py)"]
        TM -->|managed by| PT["PPOTrainer (trainer.py)"]
        TM -->|outputs to| TB["SummaryWriter (Tensorboard)"]
    end
```
**Sources:** [enjoy.py:9-28](), [model.py:15-28](), [trainer.py:35-50]()

## Child Pages

For detailed technical breakdowns of the inference mechanics and monitoring tools, refer to the following sub-pages:

### [Inference Engine (enjoy.py)](#5.1)
A step-by-step walkthrough of the `enjoy.py` script. Covers CLI arguments via `docopt`, the logic for `memory_indices` concatenation, and the specifics of the `while not done` loop that drives the agent's interaction with the environment.

### [Monitoring and Tensorboard](#5.2)
Documentation on the `PPOTrainer`'s logging capabilities. Details the `_write_training_summary` and `_write_gradient_summary` methods, explaining how reward curves, loss components (policy, value, entropy), and gradient norms are recorded for analysis.

---
**Sources:**
*   [enjoy.py:1-96]()
*   [trainer.py:350-410]()
*   [docs/assets/trxl_architecture.png]()

---

# Page: Inference Engine (enjoy.py)

# Inference Engine (enjoy.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enjoy.py](enjoy.py)
- [model.py](model.py)

</details>



The `enjoy.py` script serves as the inference engine for the Episodic Transformer Memory PPO system. It is responsible for loading trained model checkpoints, reconstructing the agent's architecture, managing the sliding episodic memory window, and executing the agent-environment loop with real-time rendering.

## System Initialization and Deserialization

The inference process begins by parsing CLI arguments via `docopt` [enjoy.py:31-41]() and setting the execution device (defaulting to CPU) [enjoy.py:44-45](). The core of the agent is restored from a pickled `.nn` file which contains two primary components: the `state_dict` (model weights) and the `config` (hyperparameters and environment settings) [enjoy.py:48]().

### Model Reconstruction
The `ActorCriticModel` is instantiated using the configuration retrieved from the pickle file, the environment's observation space, and action space dimensions [enjoy.py:54](). The weights are then mapped to the architecture via `load_state_dict` and the model is set to evaluation mode (`eval()`) to disable training-specific behaviors like dropout or batch normalization [enjoy.py:55-57]().

### Environment Setup
The environment is created using the `create_env` utility, passing the `render=True` flag to enable visualization [enjoy.py:51](). This wrapper handles specific environment logic for MiniGrid or MemoryGym as defined in the loaded configuration.

**Sources:**
- [enjoy.py:31-57]()
- [model.py:10-70]()

---

## Memory Tensor Management

Unlike standard RNN-based agents that maintain a hidden state vector, the Transformer-based agent requires pre-allocated tensors to manage temporal context over the course of an episode. The function `init_transformer_memory` prepares these structures [enjoy.py:9-28]().

### Data Structures for Episodic Memory
| Entity | Shape | Purpose |
| :--- | :--- | :--- |
| `memory` | `(1, max_steps, n_blocks, embed_dim)` | Stores the output of each Transformer block for every timestep in the episode [enjoy.py:23](). |
| `memory_mask` | `(mem_len, mem_len)` | A lower-triangular matrix used for causal attention, preventing the model from looking "into the future" [enjoy.py:21](). |
| `memory_indices` | `(max_steps, mem_len)` | A matrix of indices used to slice the `memory` tensor to provide the correct sliding window context for the current timestep `t` [enjoy.py:24-27](). |

### Sliding Window Logic
The `memory_indices` are constructed to handle the transition from the beginning of an episode (where context is padded/repeated) to the steady-state sliding window [enjoy.py:25-27](). For any timestep `t`, `memory_indices[t]` provides the exact range of previous keys and values the Transformer should attend to.

**Sources:**
- [enjoy.py:9-28]()
- [enjoy.py:62-63]()

---

## The Episode Loop

The engine executes a `while not done` loop that coordinates data flow between the environment, the memory buffers, and the neural network [enjoy.py:66-85]().

### Inference Data Flow
The following diagram maps the logical inference steps to the specific code entities in `enjoy.py` and `model.py`.

**Inference Execution Flow**
```mermaid
graph TD
    subgraph "Environment Space"
        ENV_RESET["env.reset()"]
        ENV_STEP["env.step(action)"]
        RENDER["env.render()"]
    end

    subgraph "Inference Engine (enjoy.py)"
        OBS_PREP["torch.tensor(obs)"]
        MEM_SLICE["memory_indices[t]"]
        MASK_SEL["memory_mask[t_]"]
        FWD["model.forward()"]
        SAMPLE["action_branch.sample()"]
        UPDATE["memory[:, t] = new_memory"]
    end

    subgraph "Model Space (model.py)"
        AC_MODEL["ActorCriticModel"]
        TRANS["Transformer"]
        POLICY["policy_branches"]
    end

    ENV_RESET --> OBS_PREP
    OBS_PREP --> FWD
    MEM_SLICE --> FWD
    MASK_SEL --> FWD
    FWD --> AC_MODEL
    AC_MODEL --> TRANS
    TRANS --> AC_MODEL
    AC_MODEL --> POLICY
    POLICY --> SAMPLE
    SAMPLE --> ENV_STEP
    FWD --> UPDATE
    ENV_STEP --> RENDER
    RENDER --> OBS_PREP
```

### Step-by-Step Execution
1.  **Context Retrieval**: The engine slices the global `memory` tensor using `memory_indices[t]` to extract the local context window (`in_memory`) [enjoy.py:69]().
2.  **Mask Selection**: A causal mask is selected. For $t < \text{memory\_length}$, a specific sub-mask is used; otherwise, the full sliding window mask is applied [enjoy.py:70-71]().
3.  **Forward Pass**: The `ActorCriticModel.forward()` method receives the current observation and the memory context [enjoy.py:76]().
    *   The observation is encoded via CNN or Linear layers [model.py:87-97]().
    *   The `Transformer` processes the encoding relative to the retrieved `in_memory` [model.py:100]().
    *   The model returns the `policy` (action distributions), `value` estimate, and the `new_memory` (the updated embedding for the current timestep) [model.py:112]().
4.  **Memory Update**: The `new_memory` is stored back into the global `memory` tensor at index `t`, making it available for future timesteps [enjoy.py:77]().
5.  **Action Sampling**: Actions are sampled from the `policy_branches`. Since the model supports multi-discrete action spaces, it iterates through each branch to produce a final action vector [enjoy.py:79-81]().
6.  **Environment Transition**: The environment processes the action, returning the next observation and reward [enjoy.py:83]().

**Sources:**
- [enjoy.py:64-85]()
- [model.py:71-112]()

---

## Teardown and Output

Once the environment returns `done=True`, the loop terminates. The engine performs a final render of the terminal state [enjoy.py:88](). It then extracts episode statistics (total length and cumulative reward) from the environment's `info` dictionary and prints them to the console [enjoy.py:90-91](). Finally, `env.close()` is called to release environment resources [enjoy.py:93]().

### Data Flow Architecture
This diagram illustrates how the `enjoy.py` script bridges the `ActorCriticModel` and the physical environment.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Storage"
        PKL[".nn Pickle File"]
    end

    subgraph "Logic: enjoy.py"
        MAIN["main()"]
        INIT_MEM["init_transformer_memory()"]
    end

    subgraph "Logic: model.py"
        ACM["ActorCriticModel"]
        TR["Transformer"]
    end

    subgraph "External"
        ENV["Environment"]
    end

    PKL -- "state_dict / config" --> MAIN
    MAIN -- "instantiates" --> ACM
    MAIN -- "calls" --> INIT_MEM
    INIT_MEM -- "allocates" --> MEM_TENSORS["memory / mask / indices"]
    MAIN -- "obs" --> ACM
    MEM_TENSORS -- "context" --> ACM
    ACM -- "transformer(h, memory, ...)" --> TR
    ACM -- "action" --> ENV
    ENV -- "obs / reward" --> MAIN
```

**Sources:**
- [enjoy.py:48-57]()
- [enjoy.py:87-93]()
- [model.py:100]()

---

# Page: Monitoring and Tensorboard

# Monitoring and Tensorboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [trainer.py](trainer.py)

</details>



This page documents the monitoring infrastructure integrated into the `PPOTrainer`. The system utilizes PyTorch's `SummaryWriter` to log training progress, model performance, and gradient health to Tensorboard. Monitoring is essential for diagnosing training instability, verifying hyperparameter schedules, and assessing agent performance across parallel environments.

## Implementation Overview

The `PPOTrainer` class initializes the logging environment during construction. It creates a `summaries/` directory if it does not exist and organizes logs by `run_id` and a timestamp to prevent overwriting previous experiments [trainer.py:38-41]().

### Data Flow for Logging

The logging process occurs at the end of every training update cycle within `run_training()` [trainer.py:107-152](). Data flows from three primary sources into the `SummaryWriter`:
1.  **Environment Workers**: Episodic rewards and lengths collected during `_sample_training_data` [trainer.py:114]().
2.  **Buffer Statistics**: Mean values and advantages calculated during GAE (Generalized Advantage Estimation) [trainer.py:131-135]().
3.  **Optimization Loop**: Loss values and gradient norms computed during `_train_epochs` [trainer.py:120-121]().

### Code Entity Mapping: Logging Infrastructure

The following diagram illustrates how the `PPOTrainer` methods interact with the `SummaryWriter` and the filesystem.

**Diagram: Logging Data Flow**
```mermaid
graph TD
    subgraph "PPOTrainer Class"
        A["run_training()"] --> B["_sample_training_data()"]
        A --> C["_train_epochs()"]
        B --> D["process_episode_info()"]
        C --> E["_train_mini_batch()"]
        E --> F["_write_gradient_summary()"]
        A --> G["_write_training_summary()"]
    end

    subgraph "External Storage"
        H[".summaries/run_id/timestamp/"]
    end

    D -- "episode_result" --> G
    F -- "grad_info" --> H
    G -- "scalars" --> H
```
Sources: [trainer.py:16-42](), [trainer.py:101-152](), [trainer.py:270-324]()

## Training Summary Metrics

The method `_write_training_summary` is responsible for logging the primary scalars that define the training state. These are categorized into four namespaces in Tensorboard: `episode`, `losses`, `training`, and `other` [trainer.py:270-300]().

### Logged Metrics Table

| Namespace | Metric | Description |
| :--- | :--- | :--- |
| **episode** | `reward`, `length` | Mean episodic reward and steps taken by agents [trainer.py:273-274](). |
| **episode** | `success` | Success rate (if provided by the environment) [trainer.py:276](). |
| **losses** | `loss`, `policy_loss` | Total PPO loss and the clipped surrogate objective [trainer.py:280-281](). |
| **losses** | `value_loss`, `entropy` | MSE of value function and policy entropy bonus [trainer.py:282-283](). |
| **training** | `value`, `advantage` | Mean predicted state value and GAE advantage [trainer.py:287-288](). |
| **training** | `learning_rate` | Current LR from the `polynomial_decay` schedule [trainer.py:289](). |
| **training** | `beta`, `clip_range` | Entropy coefficient and PPO clipping parameter [trainer.py:290-291](). |
| **other** | `update_step_time` | Wall-clock time taken for one full update cycle [trainer.py:295](). |

Sources: [trainer.py:270-300](), [trainer.py:109-111]()

## Gradient Monitoring

To ensure numerical stability and detect vanishing or exploding gradients, the `PPOTrainer` implements `_write_gradient_summary`. This function iterates through all named parameters of the `ActorCriticModel` and logs the L2 norm of their gradients [trainer.py:311-324]().

### Gradient Log Flow

**Diagram: Gradient Extraction and Logging**
```mermaid
graph LR
    subgraph "ActorCriticModel (model.py)"
        M["model.parameters()"]
    end

    subgraph "Optimization Step"
        L["loss.backward()"]
        C["nn.utils.clip_grad_norm_()"]
    end

    subgraph "Logging (trainer.py)"
        GS["_write_gradient_summary()"]
        SW["SummaryWriter.add_scalar()"]
    end

    M --> L
    L --> C
    C --> GS
    GS -->|"per-layer grad norm"| SW
```
Sources: [trainer.py:254-257](), [trainer.py:311-324](), [model.py:16-35]()

## Interpreting Metrics

Effective monitoring of an Episodic Transformer Memory agent requires looking for specific trends:

1.  **Entropy (`losses/entropy`)**: Should gradually decrease as the agent becomes more certain of its actions. A sudden drop to zero suggests premature convergence to a sub-optimal deterministic policy.
2.  **Value Loss (`losses/value_loss`)**: High value loss indicates the critic is struggling to predict the discounted returns, often due to high variance in the environment or insufficient memory length for the task.
3.  **Gradient Norms (`gradients/*`)**: If the norms for the Transformer blocks (e.g., `transformer.layers.*`) are significantly smaller than the CNN encoder layers, the `gtrxl_bias` or learning rate might need adjustment to help gradients flow through the memory module [trainer.py:311-324]().
4.  **Success Rate (`episode/success`)**: In sparse reward environments like MiniGrid or MemoryGym, this is the most reliable metric for actual task completion [trainer.py:276]().

## Configuration and Output

The logging behavior is influenced by the following configuration parameters:
*   `updates`: Determines the total number of points on the X-axis (global steps) [trainer.py:107]().
*   `run_id`: The prefix for the directory name in `./summaries/` [trainer.py:41]().

Users can view the logs by running:
```bash
tensorboard --logdir=summaries
```

Sources: [trainer.py:17-42](), [trainer.py:107-152]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [buffer.py](buffer.py)
- [enjoy.py](enjoy.py)
- [environments/memory_gym_env.py](environments/memory_gym_env.py)
- [environments/poc_memory_env.py](environments/poc_memory_env.py)
- [model.py](model.py)
- [trainer.py](trainer.py)
- [transformer.py](transformer.py)
- [utils.py](utils.py)
- [worker.py](worker.py)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `episodic-transformer-memory-ppo` codebase. It serves as a reference for onboarding engineers to understand how Reinforcement Learning (RL) concepts are mapped to specific software implementations.

## Architectural Concepts

### Episodic Transformer Memory
A mechanism that allows the agent to store and retrieve information from previous steps within the current episode using a Transformer architecture. Unlike standard RNNs (like LSTMs), it uses a sliding window of past hidden states to provide temporal context [README.md:93-95]().

### GTrXL (Gated Transformer-XL)
An architectural variant of the Transformer-XL that replaces standard residual connections with GRU-style gating [transformer.py:102-105](). This stabilizes training in RL by allowing the model to more easily learn identity mappings via a learnable `gtrxl_bias` [transformer.py:214-220]().

### Generalized Advantage Estimation (GAE)
An algorithm used to estimate the "advantage" of taking a specific action. It balances the variance of Monte Carlo returns with the bias of Temporal Difference (TD) targets using the $\lambda$ (lamda) and $\gamma$ (gamma) hyperparameters [buffer.py:95-113]().

## Code Entity Space Mapping

The following diagrams bridge the gap between abstract RL concepts and the specific classes/functions implemented in this repository.

### Data Flow: Environment to Trainer
This diagram shows how observations move from the environment through workers into the training buffer.

```mermaid
graph TD
    subgraph "Environment Space"
        A["worker_process (worker.py)"] -->|cmd: step| B["Environment (utils.py)"]
        B -->|obs, reward, done| A
    end

    subgraph "Worker Space"
        C["Worker (worker.py)"] ---|Pipe| A
    end

    subgraph "Trainer Space"
        D["PPOTrainer (trainer.py)"] -->|_sample_training_data| C
        D -->|store| E["Buffer (buffer.py)"]
        E -->|mini_batch_generator| F["_train_mini_batch (trainer.py)"]
    end
```
**Sources:** [worker.py:6-35](), [trainer.py:114-118](), [buffer.py:72-94]()

### Model Components: Actor-Critic with Memory
This diagram maps the neural network architecture to specific class members and logic in `model.py`.

```mermaid
graph LR
    subgraph "model.py: ActorCriticModel"
        Obs["obs (Tensor)"] --> Encoder["conv1, conv2, conv3 (CNN)"]
        Encoder --> Hidden["lin_hidden (Linear)"]
        
        subgraph "transformer.py: Transformer"
            Hidden --> Blocks["transformer_blocks (ModuleList)"]
            Mem["memory (Tensor)"] --> Blocks
        end
        
        Blocks --> PolicyHead["lin_policy -> policy_branches"]
        Blocks --> ValueHead["lin_value -> value"]
        
        PolicyHead --> Pi["pi (Categorical)"]
        ValueHead --> Val["value (Tensor)"]
    end
```
**Sources:** [model.py:27-70](), [model.py:85-112](), [transformer.py:236-258]()

## Terminology Table

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Advantage** | The relative benefit of an action compared to the average action in a state. | `self.advantages` in [buffer.py:36]() |
| **Beta** | The entropy bonus coefficient used to encourage exploration by penalizing deterministic policies. | `beta_schedule` in [trainer.py:31]() |
| **Causal Mask** | A lower-triangular matrix used in attention to prevent the model from "looking into the future." | `memory_mask` in [enjoy.py:21]() |
| **Embed Dim** | The size of the vector representation for each token/step within the Transformer. | `embed_dim` in [transformer.py:18]() |
| **Memory Length** | The size of the sliding window (number of past steps) the Transformer can attend to. | `memory_length` in [buffer.py:25]() |
| **Multi-Discrete** | An action space consisting of multiple categorical branches (e.g., move and rotate). | `policy_branches` in [model.py:61-65]() |
| **Orthogonal Init** | A weight initialization technique used to maintain the variance of signals through deep networks. | `nn.init.orthogonal_` in [model.py:33-35]() |
| **Polynomial Decay** | A schedule that reduces hyperparameters (like learning rate) over time based on a power function. | `polynomial_decay` in [utils.py:32-50]() |
| **Relative Positional Encoding** | Encoding the distance between steps rather than their absolute position in the episode. | `SinusoidalPosition` in [transformer.py:174]() |
| **Worker** | A separate process running an environment instance to parallelize data collection. | `class Worker` in [worker.py:36-48]() |

## Implementation Details

### Memory Indexing Logic
The `memory_indices` tensor is a critical component for the sliding window mechanism. It maps the current timestep `t` to a sequence of indices that slice the `memory` tensor.

*   **Initialization:** During setup, a matrix of indices is pre-calculated to handle both the initial steps (where memory is padded) and the sliding window for later steps [trainer.py:88-99]().
*   **Usage:** During the forward pass, `batched_index_select` uses these indices to retrieve the correct temporal context from the global episodic memory [model.py:100](), [utils.py:52-75]().

### Gating Mechanism
The `GRUGate` class implements the gating logic for GTrXL. It uses a reset gate and an update gate to combine the input identity with the transformed signal.
*   **Reset Gate:** Determines how much of the previous state to forget.
*   **Update Gate:** Determines how much of the new candidate state to incorporate.
*   **Code Pointer:** [transformer.py:214-234]()

**Sources:** [transformer.py:174-234](), [trainer.py:88-99](), [model.py:100](), [utils.py:52-75]()